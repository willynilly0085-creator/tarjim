"""A long clip's pieces are heard several at a time with a paid key (2026-12-02): a two-hour
clip heard one piece after another took over an hour before its translation began."""
import threading
import time

import pytest

from tarjim import config
from tarjim.listen import chunks, sized
from tarjim.listen.gemini_listen import Utterance
from tarjim.listen.merge import Heard


def hearing(log: list[tuple[float, float]], busy: list[int], peak: list[int]):  # type: ignore[no-untyped-def]
    lock = threading.Lock()

    def listen_span(start: float, end: float) -> Heard:
        with lock:
            busy[0] += 1
            peak[0] = max(peak[0], busy[0])
        time.sleep(0.05)
        with lock:
            busy[0] -= 1
            log.append((start, end))
        line = Utterance(end - start - 20, end - start - 19, "S1", f"piece at {start:.0f}")
        return Heard("English", [line], [[line]])

    return listen_span


@pytest.mark.parametrize("at_once", [1, 4])
def test_pieces_come_back_in_order_however_many_are_asked_at_once(at_once: int) -> None:
    log: list[tuple[float, float]] = []
    busy, peak = [0], [0]
    asked = [(float(k * 75), float(k * 75 + 75)) for k in range(9)]
    heard = chunks.heard_together(asked, hearing(log, busy, peak), at_once)
    assert [h.utterances[0].text for h in heard] == [f"piece at {k * 75}" for k in range(9)]
    assert peak[0] == at_once and len(log) == 9


def test_a_long_clip_is_heard_with_several_pieces_at_once() -> None:
    log: list[tuple[float, float]] = []
    busy, peak = [0], [0]
    token = sized.PIECES_AT_ONCE.set(4)
    try:
        heard = chunks.listen_in_chunks(900.0, [], hearing(log, busy, peak), target=75.0)
    finally:
        sized.PIECES_AT_ONCE.reset(token)
    assert peak[0] == 4 and len(log) == 12
    starts = [u.start for u in heard.utterances]
    assert len(starts) == 12 and starts == sorted(starts)


def test_a_failed_piece_fails_the_hearing() -> None:
    def listen_span(start: float, end: float) -> Heard:
        if start > 100:
            raise RuntimeError("every listening pass failed")
        return Heard("English", [], [[]])

    with pytest.raises(RuntimeError):
        chunks.heard_together([(0.0, 75.0), (70.0, 150.0), (145.0, 225.0)], listen_span, 4)


@pytest.mark.parametrize(("provider", "key", "expected"), [
    ("gemini", "AQ.vertex-key-with-credit", sized.AT_ONCE),
    ("gemini", "AIza-free-key-on-the-page", 1),
    ("openai", "", sized.AT_ONCE),
    ("antigravity", "AQ.vertex-key-with-credit", 1),
])
def test_only_a_paid_key_hears_several_pieces_at_once(
        monkeypatch: pytest.MonkeyPatch, provider: str, key: str, expected: int) -> None:
    monkeypatch.setattr(config, "api_key", lambda name: key if name == config.GEMINI else "")
    assert sized.pieces_at_once(provider) == expected


def test_the_listener_sets_how_many_pieces_go_at_once(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(config, "api_key", lambda name: "AQ.vertex-key-with-credit")
    with sized.heard_by("gemini"):
        assert sized.PIECES_AT_ONCE.get() == sized.AT_ONCE
    assert sized.PIECES_AT_ONCE.get() == 1
