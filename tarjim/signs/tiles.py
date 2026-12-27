"""Frames of the video, several on one sheet, each beside its number, for a model that sees."""
import subprocess
from collections.abc import Iterator
from pathlib import Path
from typing import NamedTuple

import numpy as np

from tarjim.job import checkpoint
from tarjim.media import source, tool
from tarjim.proof.sheets import jpeg, numbered
from tarjim.render.frames import command, raw_from

EVERY = 2.0  # seconds between two frames looked at: a title is up for longer
WIDE = 640  # enough to read a letter held up to the camera
SAME = 2.0  # of 255: a frame this close to the last one kept shows the same
COLUMNS = 3
A_SHEET = 9
LIMIT = 20.0  # seconds for one frame
TALLEST = 1600  # rows: a picture narrower than any phone's is made no larger than this
MOST = 9000  # frames, five hours of them: what is past that is not looked at


class Shot(NamedTuple):
    at: float
    until: float  # when the next that differs was taken
    picture: np.ndarray


def rows_for(shape: tuple[int, int]) -> int:
    width, height = shape
    return min(TALLEST, max(2, 2 * round(WIDE * height / width / 2)))


def taken(video: Path, rows: int) -> Iterator[np.ndarray]:
    child = subprocess.Popen(
        [tool("ffmpeg"), "-hide_banner", "-loglevel", "error", *source(video), "-an", "-sn", "-vf",
         f"fps=1/{EVERY:g}:round=down,scale={WIDE}:{rows}:flags=area,format=gray", "-f",
         "rawvideo", "-"], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE)
    assert child.stdout is not None
    try:
        for _one in range(MOST):
            checkpoint()
            chunk = child.stdout.read(WIDE * rows)
            if len(chunk) < WIDE * rows:
                break
            yield np.frombuffer(chunk, np.uint8).reshape(rows, WIDE)
    finally:
        child.kill()
        child.wait()


def shots(video: Path, shape: tuple[int, int]) -> list[Shot]:
    """A frame every EVERY seconds, one that shows the same as the last left out. None of a
    strip too narrow to be a video: every later frame of it would be as large (2026-12-28)."""
    kept: list[Shot] = []
    if rows_for(shape) >= TALLEST:
        return kept
    for n, picture in enumerate(taken(video, rows_for(shape))):
        at = n * EVERY
        if kept and np.abs(picture.astype(np.int16) - kept[-1].picture).mean() < SAME:
            kept[-1] = kept[-1]._replace(until=at + EVERY)
        else:
            kept.append(Shot(at, at + EVERY, picture))
    return kept


def frame(video: Path, at: float) -> np.ndarray | None:
    raw = raw_from(command(video, max(0.0, at), [], (WIDE, "gray")), LIMIT)
    return np.frombuffer(raw, np.uint8).reshape(-1, WIDE) if raw else None


def sheet(pictures: list[np.ndarray], columns: int = COLUMNS) -> bytes:
    """Numbered from one, row by row."""
    drawn = [numbered(n, one) for n, one in enumerate(pictures, start=1)]
    blank = np.zeros_like(drawn[0])
    drawn += [blank] * (-len(drawn) % columns)
    return jpeg(np.vstack([np.hstack(drawn[n:n + columns])
                           for n in range(0, len(drawn), columns)]))
