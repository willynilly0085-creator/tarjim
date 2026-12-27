"""The look of letters drawn on a picture: light strokes with sharp edges, whatever their colour.
Told on 70 one-word subtitles of a film and 120 pictures of it with none: 96% of the first are
found, 1% of the others."""
import numpy as np

from tarjim.render.text_bands import LIGHT, STEP

WIDTH = 960  # read easily by eye, and by a model, at the size subtitles are drawn
# A row holds letters when this share of some LETTERS pixels beside each other is at an edge, and
# ROWS such rows are a line of text.
LETTERS = 40
WRITTEN = 0.2
ROWS = 7
# Of the edges of the lesser of two looks, how many are in the other. On 74 pairs of looks at one
# subtitle the least was 0.82, on 31 pairs across a change from one to the next the most was 0.40.
# The edges counted by cells of 8 pixels, as first written, could not tell two short lines in the
# middle of the picture apart (0.89 and 0.92), and 22 lines of a film were taken for the one before.
ALIKE = 0.6
Strokes = np.ndarray  # which pixels are at the edge of a letter


def bright(raw: bytes, width: int) -> np.ndarray:
    """An RGB picture by the strongest of its three colours. In grey a red letter is as dark as
    its outline, and a blue one darker than the night behind it."""
    return np.asarray(np.frombuffer(raw, np.uint8).reshape(-1, width, 3).max(axis=2))


def edges(picture: np.ndarray) -> Strokes:
    pixels = picture.astype(np.int16)
    left, right = pixels[:, :-1], pixels[:, 1:]
    return np.asarray((np.abs(left - right) >= STEP) & (np.maximum(left, right) >= LIGHT))


def lettered(sharp: Strokes) -> np.ndarray:
    """The rows some part of which is letters."""
    along = np.cumsum(np.pad(sharp.astype(np.int32), ((0, 0), (1, 0))), axis=1)
    fullest = (along[:, LETTERS:] - along[:, :-LETTERS]).max(axis=1) / LETTERS
    return np.asarray(fullest >= WRITTEN)


def text_rows(picture: np.ndarray) -> np.ndarray:
    return lettered(edges(picture))


def strokes(picture: np.ndarray) -> Strokes | None:
    """Where the letters' edges are; None for a strip with no line of text."""
    sharp = edges(picture)
    return sharp if int(lettered(sharp).sum()) >= ROWS else None


def alike(one: Strokes, other: Strokes) -> bool:
    return int((one & other).sum()) >= ALIKE * min(int(one.sum()), int(other.sum()))
