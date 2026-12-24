"""A long clip's parts are asked for at the same time (translate/together.py)."""
import re
import threading
from collections.abc import Callable
from typing import Any

import pytest

from tarjim.gemini_client import QuotaExhausted
from tarjim.job import CHECKPOINT
from tarjim.languages import language
from tarjim.listen import sized
from tarjim.models import Cue, Word
from tarjim.render.ass import Canvas, render_ass
from tarjim.rules import DEFAULT_RULES
from tarjim.server.jobs import Stopped
from tarjim.translate import together
from tarjim.translate.gemini import Translator
from tarjim.translate.prompt import Brief

NUMBER = re.compile(r"number (\d+)")
WAIT = 5


def clip(parts: int) -> list[Cue]:
    """One line in each five minutes, so each is a part of its own."""
    return [Cue(at, at + 1.0, [Word(f"number {n}", at, at + 1.0)])
            for n, at in enumerate(range(0, parts * 400, 400))]


def sound(_start: float, _end: float) -> bytes:
    return b""


def brief() -> Brief:
    return Brief(language("fr"), "", DEFAULT_RULES)


class Engine:
    """Answers each part with its own number, once `answer` lets it."""
    hears = False

    def __init__(self, answer: Callable[[int], None] = lambda _part: None) -> None:
        self.answer, self.prompts, self.lock = answer, [], threading.Lock()

    def ask(self, prompt: str, _audio: bytes | None, _schema: dict[str, Any]) -> Any:
        with self.lock:
            self.prompts.append(prompt)
        part = int(NUMBER.findall(prompt)[-1])
        self.answer(part)
        return [{"id": 1, "text": f"numéro {part}"}]


def test_the_parts_wait_for_no_other_and_each_line_gets_its_own_answer() -> None:
    together_now = threading.Barrier(4)  # broken unless four are asked at the same time
    engine, cues = Engine(lambda _part: together_now.wait(WAIT) and None), clip(4)
    Translator(engine, at_once=4).translate(cues, sound, brief())
    assert [c.text for c in cues] == [f"numéro {n}" for n in range(4)]


def test_the_questions_are_the_same_as_one_by_one() -> None:
    alone, side = Engine(), Engine()
    Translator(alone).translate(clip(6), sound, brief())
    Translator(side, at_once=4).translate(clip(6), sound, brief())
    assert sorted(alone.prompts) == sorted(side.prompts) and len(side.prompts) == 6


def talk(parts: int) -> list[Cue]:
    """Three people, a line each in turn, and in every part an exchange between two of them."""
    cues = clip(parts)
    for n, cue in enumerate(cues):
        cue.words = [Word(f"number {n}", cue.start, cue.start + 0.4, f"S{n % 3 + 1}"),
                     Word("Yes.", cue.start + 0.5, cue.end, f"S{(n + 1) % 3 + 1}")]
        cue.parts = [cue.words[:1], cue.words[1:]] if n % 2 else [cue.words]
    return cues


def test_each_speaker_keeps_their_lines_and_colour() -> None:
    """The owner, 2026-12-24: who speaks, and each speaker's colour, must not be lost."""
    drawn = []
    for at_once in (1, 4):
        cues = talk(8)
        before = [[w.speaker for w in c.words] for c in cues]
        Translator(Engine(), at_once=at_once).translate(cues, sound, brief())
        assert [[w.speaker for w in c.words] for c in cues] == before
        drawn.append(render_ass(cues, Canvas(1920, 1080), DEFAULT_RULES))
    assert drawn[0] == drawn[1] and len(set(re.findall(r"\\1?c&H\w+", drawn[0]))) >= 3


def test_one_failed_part_leaves_the_others_whole() -> None:
    def answer(part: int) -> None:
        if part == 1:
            raise RuntimeError("503 busy")

    cues = clip(5)
    translator = Translator(Engine(answer), at_once=2)
    translator.translate(cues, sound, brief())
    assert [bool(c.text) for c in cues] == [True, False, True, True, True]
    assert len(translator.failures) == 1


def test_a_dead_engine_is_given_up_before_every_part_is_asked() -> None:
    def answer(_part: int) -> None:
        raise RuntimeError("503 busy")

    engine = Engine(answer)
    Translator(engine, at_once=2).translate(clip(20), sound, brief())
    assert len(engine.prompts) <= 8  # two asks a part, and at most two parts past the limit


def test_a_used_up_quota_stops_the_parts_not_yet_asked() -> None:
    def answer(_part: int) -> None:
        raise QuotaExhausted("used up")

    engine = Engine(answer)
    with pytest.raises(QuotaExhausted):
        Translator(engine, at_once=2).translate(clip(30), sound, brief())
    assert len(engine.prompts) < 30


def test_a_cancel_reaches_the_parts() -> None:
    cancelled = threading.Event()

    def check() -> None:
        if cancelled.is_set():
            raise Stopped

    engine = Engine(lambda _part: cancelled.set())
    token = CHECKPOINT.set(check)
    try:
        with pytest.raises(Stopped):
            Translator(engine, at_once=2).translate(clip(20), sound, brief())
    finally:
        CHECKPOINT.reset(token)
    assert len(engine.prompts) <= 4


@pytest.mark.parametrize(("allowed", "parts"), [(4, together.PARTS), (1, 1)])
def test_only_a_key_with_a_high_limit_is_asked_several(
        monkeypatch: pytest.MonkeyPatch, allowed: int, parts: int) -> None:
    monkeypatch.setattr(together, "pieces_at_once", lambda _provider: allowed)
    assert together.parts_at_once("gemini") == parts
    assert sized.AT_ONCE > 1
