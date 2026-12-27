"""This computer's listener at work while the chosen one is asked (2026-12-27). It ran only after
the other's answer, though it needs nothing from it: 164 of the 335 seconds a film of 1:48 took to
be timed, with the computer doing nothing all the while the network was awaited. Its words are
taken where they always were (hearing.second_opinion), waiting for what is left of the work."""
from collections.abc import Callable
from contextvars import ContextVar
from pathlib import Path
from typing import TypeVar

from tarjim.meanwhile import Working

T = TypeVar("T")
BEGUN: ContextVar[dict[Path, Working[object]] | None] = ContextVar("begun", default=None)


def begin(audio: Path, work: Callable[[], object]) -> None:
    """Once for each sound, however many listeners are tried on it."""
    begun = BEGUN.get()
    if begun is None:
        BEGUN.set(begun := {})
    if audio not in begun:
        begun[audio] = Working(work)


def taken(audio: Path, work: Callable[[], T]) -> T:
    """What was begun on this sound, or the work done now; taken once."""
    begun = (BEGUN.get() or {}).pop(audio, None)
    return work() if begun is None else begun.result()  # type: ignore[return-value]
