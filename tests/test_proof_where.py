"""Where a video's maker drew its own subtitles (tarjim/proof/where.py, 2026-12-27)."""
from pathlib import Path

import numpy as np
import pytest

from tarjim.models import Cue
from tarjim.proof import where
from tarjim.proof.strokes import bright

HIGH, WIDE = 540, 960


def letters(picture: np.ndarray, top: int, seed: int, wide: int = 90) -> np.ndarray:
    """A short line of text: upright strokes, other ones for another seed."""
    rng = np.random.default_rng(seed)
    x = (WIDE - wide) // 2 + int(rng.integers(8))
    for _stroke in range(wide // 7):
        picture[top:top + 20, x:x + 3] = 230
        x += int(rng.integers(5, 10))
    return picture


def night() -> np.ndarray:
    return np.full((HIGH, WIDE), 40, np.uint8)


def test_the_moments_come_from_what_was_heard_before_there_is_a_translation() -> None:
    cues = [Cue(n * 10, n * 10 + 2) for n in range(8)]
    assert where.moments(cues, 500) == [n * 10 + 1 for n in range(8)]
    assert len(where.moments(cues[:2], 500)) == where.MOMENTS


def test_one_word_subtitles_in_a_quarter_of_the_looks_are_found() -> None:
    looks = [letters(night(), 460, n) if n % 4 == 0 else night() for n in range(24)]
    (top, bottom), = where.found_in(looks)
    assert 0.84 < top < 0.86 and 0.88 < bottom < 0.9


def test_a_logo_that_never_changes_is_no_subtitle() -> None:
    assert where.found_in([letters(night(), 30, 1) for _ in range(12)]) == []


def test_the_subtitle_is_taken_and_the_logo_left(monkeypatch: pytest.MonkeyPatch) -> None:
    looks = [letters(letters(night(), 30, 1), 460, n) for n in range(12)]
    monkeypatch.setattr(where, "looks", lambda *_: looks)
    band = where.where(Path("film.mp4"), [], 100)
    assert band is not None and band[0] > 0.75 and band[1] < 0.95


def test_a_video_with_nothing_written_has_no_band(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(where, "looks", lambda *_: [night() for _ in range(12)])
    assert where.where(Path("film.mp4"), [], 100) is None


@pytest.mark.parametrize("colour", [(230, 20, 20), (30, 30, 235), (240, 220, 40)])
def test_coloured_letters_are_as_bright_as_white_ones(colour: tuple[int, int, int]) -> None:
    row = np.array([colour, (20, 20, 20)], np.uint8)
    assert bright(row.tobytes(), 2).tolist() == [[max(colour), 20]]
