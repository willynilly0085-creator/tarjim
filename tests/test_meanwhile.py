"""The picture's cuts are found while the sound is heard, and stop with it."""
import sys
import threading
import time

import pytest

from tarjim import media, pipeline
from tarjim.job import CHECKPOINT, PROGRESS
from tarjim.listen import chunks
from tarjim.meanwhile import meanwhile

SLEEPS = [sys.executable, "-c", "import time; time.sleep(30)"]


def test_the_cuts_are_found_while_the_sound_is_heard(monkeypatch: pytest.MonkeyPatch) -> None:
    begun = threading.Event()
    monkeypatch.setattr(pipeline, "cuts_for", lambda _job: begun.set() or [1.0])

    def hear(*_: object) -> object:
        assert begun.wait(5)  # it waits for nothing the listening gives
        return type("T", (), {"words": ["w"]})()

    monkeypatch.setattr(pipeline, "transcript_for", hear)
    assert pipeline.heard(None, print) == (["w"], [1.0])  # type: ignore[arg-type]


def test_a_failure_beside_it_stops_its_program() -> None:
    began, codes = time.monotonic(), []
    with pytest.raises(ValueError, match="heard"), \
            meanwhile(lambda: codes.append(media.run(SLEEPS).returncode)):
        time.sleep(0.3)
        raise ValueError("heard nothing")
    assert time.monotonic() - began < 5 and codes and codes[0] != 0


def test_its_own_failure_is_raised_where_the_result_is_asked_for() -> None:
    def fails() -> None:
        raise RuntimeError("no picture")

    with meanwhile(fails) as result, pytest.raises(RuntimeError, match="no picture"):
        result()


def test_a_cancel_is_heard_while_it_is_waited_for() -> None:
    def cancelled() -> None:
        raise KeyboardInterrupt

    token = CHECKPOINT.set(cancelled)
    try:
        with pytest.raises(KeyboardInterrupt), meanwhile(lambda: media.run(SLEEPS)) as result:
            result()
    finally:
        CHECKPOINT.reset(token)


@pytest.mark.parametrize("at_once", [1, 4])
def test_the_pieces_heard_are_counted(monkeypatch: pytest.MonkeyPatch, at_once: int) -> None:
    told: list[tuple[int, int]] = []
    token = PROGRESS.set(lambda *count: told.append(count))
    try:
        chunks.heard_together([(0.0, 1.0)] * 3, lambda *_: None, at_once)  # type: ignore[arg-type,return-value]
    finally:
        PROGRESS.reset(token)
    assert told == [(1, 3), (2, 3), (3, 3)]
