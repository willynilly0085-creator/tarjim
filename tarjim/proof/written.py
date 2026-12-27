"""The subtitles a video already carries on its picture, as strips of it: each one once, with when
it was up. Nothing is read here; what is drawn is only told from what was there before by its
strokes, light with sharp edges (strokes.py); where.py finds where they stand."""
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
from tarjim.proof.strokes import WIDTH, Strokes, alike, bright, strokes
from tarjim.render.text_bands import Band

A_SECOND = 2  # looks: a subtitle is up for longer than half a second
PART = 240.0  # seconds of the video read by one ffmpeg
CORES = 6  # of the computer, for each ffmpeg at work: one uses about that many
MOST = 6


@dataclass
class Strip:
    start: float
    end: float
    picture: np.ndarray


def halted() -> bool:
    """The step this one runs beside has ended without it (meanwhile.py)."""
    over = HALT.get()
    return over is not None and over.is_set()


def looks(video: Path, band: Band, start: float) -> Iterator[np.ndarray]:
    """The strip of the picture, A_SECOND times a second, for one part of the video."""
    top, bottom = band
    drawn = (f"fps={A_SECOND},crop=iw:trunc(ih*{bottom - top:.4f}/2)*2:0:ih*{top:.4f},"
             f"scale={WIDTH}:-2:flags=area,format=rgb24")
    going = subprocess.Popen(
        [tool("ffmpeg"), "-hide_banner", "-loglevel", "error", "-ss", f"{start:.3f}",
         "-t", f"{PART:.3f}", *source(video), "-an", "-vf", drawn, "-f", "image2pipe",
         "-c:v", "ppm", "-"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    out = going.stdout
    assert out is not None
    try:
        while not halted() and out.readline().strip() == b"P6":
            wide, high = (int(n) for n in out.readline().split())
            out.readline()  # the brightest value
            yield bright(out.read(wide * high * 3), wide)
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
