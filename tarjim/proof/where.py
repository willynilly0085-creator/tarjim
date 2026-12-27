"""Where on the picture its maker's subtitles stand (2026-12-27).

The check first took this from the steady text bands tarjim's own subtitle keeps off
(render/text_bands.py), and found nothing on a film of short lines in small yellow letters:

- it looks while the lines are still being translated, and their moments were taken from their
  translation, still empty: 16 frames were spread evenly instead, many with nobody speaking;
- each was the key frame before its moment, often before the subtitle came up;
- a row counted by its share of the whole width, which a word or two do not reach. The subtitles
  were in 25% of the frames, under the 30% asked for, and the studio's logo was read instead.

So the moments come from what was heard, the frames are the exact ones, a row counts when some
part of it holds letters, whatever their colour, and text that never changes is no subtitle."""
import time
from itertools import pairwise
from pathlib import Path

import numpy as np

from tarjim.models import Cue
from tarjim.proof.strokes import WIDTH, alike, bright, strokes, text_rows
from tarjim.render import frames
from tarjim.render.text_bands import Band, runs

MOMENTS = 48  # a line of few words is easily missed: three times what a steady band needs
BUDGET = 30.0  # seconds; the lines are being translated meanwhile
MIDDLE = 0.5
SHARE = 0.15  # of the moments: a maker who writes some lines only is still found
LINE = 0.12  # of the picture: taller is no line of text
TALLEST = 0.4  # of the picture: more is a wall of text, not a subtitle
SPARE = 0.012  # of the picture, above and below the text
STILL = 0.5  # of the looks at a place: when more show the same letters, it is a logo
Look = np.ndarray


def moments(cues: list[Cue], duration: float) -> list[float]:
    """The middle of the lines heard, spread over the video; evenly spread without enough."""
    middles = [(cue.start + cue.end) / 2 for cue in cues if cue.end > cue.start]
    if len(middles) < frames.FEWEST_SPOKEN:
        return [duration * (n + 0.5) / MOMENTS for n in range(MOMENTS)]
    step = max(1.0, len(middles) / MOMENTS)
    return [middles[int(n * step)] for n in range(min(MOMENTS, len(middles)))]


def look(video: Path, at: float, limit: float) -> Look | None:
    raw = frames.raw_from(frames.command(video, at, [], (WIDTH, "rgb24")), limit)
    return bright(raw, WIDTH) if raw and len(raw) % (WIDTH * 3) == 0 else None


def looks(video: Path, times: list[float]) -> list[Look]:
    """In the order of time, those that could be had within BUDGET seconds."""
    order = frames.spread(times)
    began = time.monotonic()
    taken = frames.within_budget(order, lambda at, limit: look(video, at, limit), BUDGET)
    print(f"check: {sum(p is not None for p in taken)} of {len(order)} looks for the maker's "
          f"subtitles in {time.monotonic() - began:.0f} s", flush=True)
    return [picture for _at, picture in
            sorted(zip(order, taken, strict=True), key=lambda one: one[0]) if picture is not None]


def lines(picture: Look) -> np.ndarray:
    """The rows of this picture that are in a line of text."""
    rows = text_rows(picture)
    kept = np.zeros(len(rows), bool)
    for start, end in runs(rows):
        if end - start <= LINE * len(rows):
            kept[start:end] = True
    return kept


def changing(pictures: list[Look], start: int, end: int) -> bool:
    """Whether the text at these rows is another one from look to look: a logo never is."""
    seen = [s for p in pictures if (s := strokes(p[start:end])) is not None]
    same = [alike(one, other) for one, other in pairwise(seen)]
    return bool(seen) and sum(same) <= STILL * len(same)


def found_in(pictures: list[Look]) -> list[Band]:
    """Each place with text that comes and goes, the one seen most often first."""
    share = np.mean([lines(picture) for picture in pictures], axis=0)
    height = len(share)
    places = [(float(share[a:b].max()), a, b) for a, b in runs(share >= SHARE)
              if changing(pictures, a, b)]
    return [(a / height, b / height) for _share, a, b in sorted(places, reverse=True)]


def room(bands: list[Band]) -> Band:
    """The strip that holds them. A second line grows upward, so one more is left above."""
    top, bottom = min(b[0] for b in bands), max(b[1] for b in bands)
    line = min(LINE, max(b[1] - b[0] for b in bands))
    return max(0.0, top - line - SPARE), min(1.0, bottom + SPARE)


def where(video: Path, cues: list[Cue], duration: float) -> Band | None:
    """The part of the picture its own subtitles stand in; None when it has none. Text in its
    lower half comes first."""
    try:
        pictures = looks(video, moments(cues, duration))
    except (ValueError, OSError):
        return None
    if len(pictures) < frames.FEWEST_SPOKEN:
        return None
    bands = found_in(pictures)
    chosen = [band for band in bands if band[0] >= MIDDLE] or bands
    if not chosen:
        return None
    if max(b[1] for b in chosen) - min(b[0] for b in chosen) > TALLEST:
        chosen = chosen[:1]
    return room(chosen)
