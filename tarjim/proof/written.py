"""The subtitles a video already carries on its picture, as strips of it: each one once, with when
it was up. Nothing is read here; what is drawn is only told from what was there before by its
strokes, light with sharp edges (render/text_bands.py finds where they stand)."""
import os
import subprocess
from collections.abc import Iterator
from concurrent.futures import ThreadPoolExecutor
from contextvars import copy_context
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from tarjim.job import checkpoint
from tarjim.meanwhile import HALT
from tarjim.media import source, tool
from tarjim.models import Cue
from tarjim.render import frames
from tarjim.render.text_bands import LIGHT, STEP, Band, text_bands

A_SECOND = 2  # looks: a subtitle is up for longer than half a second
WIDTH = 960  # read easily by eye, and by a model, at the size subtitles are drawn
MIDDLE = 0.5
TALLEST = 0.4  # of the picture: more is a wall of text, not a subtitle
SPARE = 0.012  # of the picture, above and below the text
# A row holds letters when this share of some LETTERS pixels beside each other is at an edge, and
# ROWS such rows are a line of text. Told on 70 one-word subtitles of a film and 120 pictures of it
# with none: 96% of the first are found, 1% of the others.
LETTERS = 40
WRITTEN = 0.2
ROWS = 7
PART = 240.0  # seconds of the video read by one ffmpeg
CORES = 6  # of the computer, for each ffmpeg at work: one uses about that many
MOST = 6
# Of the edges of the lesser of two looks, how many are in the other. On 74 pairs of looks at one
# subtitle the least was 0.82, on 31 pairs across a change from one to the next the most was 0.40.
# The edges counted by cells of 8 pixels, as first written, could not tell two short lines in the
# middle of the picture apart (0.89 and 0.92), and 22 lines of a film were taken for the one before.
ALIKE = 0.6
Strokes = np.ndarray  # which pixels are at the edge of a letter


@dataclass
class Strip:
    start: float
    end: float
    picture: np.ndarray


def where(video: Path, cues: list[Cue], duration: float) -> Band | None:
    """The part of the picture its own subtitles stand in; None when it has none. Text in its
    lower half comes first. A second line grows upward, so room for one is left above."""
    try:
        bands = text_bands(frames.sample(video, frames.sample_times(cues, duration)))
    except (ValueError, OSError):
        return None
    chosen = [b for b in bands if b[0] >= MIDDLE] or bands
    if not chosen:
        return None
    top, bottom = min(b[0] for b in chosen), max(b[1] for b in chosen)
    line = max(b[1] - b[0] for b in chosen)
    top = max(0.0, top - line - SPARE)
    return (top, min(1.0, bottom + SPARE)) if bottom - top <= TALLEST else None


def strokes(picture: np.ndarray) -> Strokes | None:
    """Where the letters' edges are; None for a strip with no line of text."""
    pixels = picture.astype(np.int16)
    left, right = pixels[:, :-1], pixels[:, 1:]
    sharp = (np.abs(left - right) >= STEP) & (np.maximum(left, right) >= LIGHT)
    along = np.cumsum(np.pad(sharp.astype(np.int32), ((0, 0), (1, 0))), axis=1)
    fullest = (along[:, LETTERS:] - along[:, :-LETTERS]).max(axis=1) / LETTERS
    return sharp if int((fullest >= WRITTEN).sum()) >= ROWS else None


def alike(one: Strokes, other: Strokes) -> bool:
    return int((one & other).sum()) >= ALIKE * min(int(one.sum()), int(other.sum()))


def halted() -> bool:
    """The step this one runs beside has ended without it (meanwhile.py)."""
    over = HALT.get()
    return over is not None and over.is_set()


def looks(video: Path, band: Band, start: float) -> Iterator[np.ndarray]:
    """The strip of the picture, A_SECOND times a second, for one part of the video."""
    top, bottom = band
    drawn = (f"fps={A_SECOND},crop=iw:trunc(ih*{bottom - top:.4f}/2)*2:0:ih*{top:.4f},"
             f"scale={WIDTH}:-2:flags=area,format=gray")
    going = subprocess.Popen(
        [tool("ffmpeg"), "-hide_banner", "-loglevel", "error", "-ss", f"{start:.3f}",
         "-t", f"{PART:.3f}", *source(video), "-an", "-vf", drawn, "-f", "image2pipe",
         "-c:v", "pgm", "-"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    out = going.stdout
    assert out is not None
    try:
        while not halted() and out.readline().strip() == b"P5":
            wide, high = (int(n) for n in out.readline().split())
            out.readline()  # the brightest value
            yield np.frombuffer(out.read(wide * high), np.uint8).reshape(high, wide)
            checkpoint()
    finally:
        going.kill()
        going.wait()


def part(video: Path, band: Band, start: float) -> list[Strip]:
    found: list[Strip] = []
    before: Strokes | None = None
    for number, picture in enumerate(looks(video, band, start)):
        now, at = strokes(picture), start + number / A_SECOND
        if now is not None and before is not None and alike(now, before):
            found[-1].end = at + 1 / A_SECOND
        elif now is not None:
            found.append(Strip(at, at + 1 / A_SECOND, picture.copy()))
        before = now
    return found


def strips(video: Path, band: Band, duration: float) -> list[Strip]:
    """Every subtitle drawn on the video, in its order; one up where two parts meet is in both,
    and is one again once read (sheets.py)."""
    starts = [n * PART for n in range(int(duration // PART) + 1)]
    at_once = min(MOST, max(1, (os.cpu_count() or 1) // CORES))
    with ThreadPoolExecutor(at_once) as pool:
        done = [pool.submit(copy_context().run, part, video, band, start) for start in starts]
        return [strip for one in done for strip in one.result()]
