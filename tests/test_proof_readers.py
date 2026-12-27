"""The second reader of a long video's lines, beside the engine that translates
(proof/readers.py, 2026-12-27)."""
import json
from dataclasses import replace
from pathlib import Path
from typing import Any

import pytest

from tarjim import config
from tarjim.engines import choice, subscription
from tarjim.engines.web import TimedOut
from tarjim.languages import language
from tarjim.models import Cue, Word
from tarjim.prefs.active import plain, using
from tarjim.proof import readers
from tarjim.proof.ask import Answers, Material, Missing
from tarjim.proof.sheets import Written
from tarjim.translate.prompt import Brief


class Engine:
    def __init__(self, hears: bool, rows: list[dict[str, Any]] | Exception) -> None:
        self.hears, self.rows, self.models = hears, rows, []

    def ask(self, _prompt: str, audio: bytes | None, _schema: dict[str, Any]) -> Any:
        assert bool(audio) is self.hears
        self.models.append(config.setting("codex_model"))
        if isinstance(self.rows, Exception):
            raise self.rows
        given, self.rows = self.rows, []  # what it passed over once it passes over again
        return given


CUES = [Cue(float(n), n + 0.9, [Word("said", float(n), n + 0.9)], "نص") for n in range(3)]
SEEN = [{"id": 1}, {"id": 2}, {"id": 3}]


def read(monkeypatch: pytest.MonkeyPatch, checker: str, **engines: Engine) -> Answers:
    monkeypatch.setattr(choice, "chain", lambda _role: ["gemini"])
    monkeypatch.setattr(choice, "asker", lambda provider: engines[provider])
    monkeypatch.setattr(readers, "codex_offered", lambda: ["strong", "light"])
    given = Material([], {}, lambda _a, _b: b"sound", Brief(language("ar"), "msa"))
    prefs = plain("ar")
    with using(replace(prefs, translate=replace(prefs.translate, checker=checker))):
        return readers.answers_for(CUES, given)


def test_by_default_only_the_translating_engine_reads(monkeypatch: pytest.MonkeyPatch) -> None:
    other = Engine(False, SEEN)
    found = read(monkeypatch, "translator", gemini=Engine(True, SEEN), codex=other)
    assert found.listened == {0, 1, 2} and not other.models
    assert plain("ar").translate.checker == "translator"


def test_the_second_reads_with_its_strongest_and_the_first_keeps_the_times(
        monkeypatch: pytest.MonkeyPatch) -> None:
    ear = Engine(True, [{"id": 1, "unsaid": True}, {"id": 2, "doubt": "الوقت"}, {"id": 3}])
    eye = Engine(False, [{"id": 1}, {"id": 2, "text": "المعنى"}, {"id": 3, "text": "أصح"}])
    found = read(monkeypatch, "codex", gemini=ear, codex=eye)
    assert set(eye.models) == {"strong"} and "strong" not in ear.models
    assert found.texts == {1: "المعنى", 2: "أصح"}
    assert found.unsaid == {0} and found.doubts == {1: "الوقت"}
    assert found.listened == {0, 1, 2}


def test_the_second_adds_words_only_where_no_line_is_up(monkeypatch: pytest.MonkeyPatch) -> None:
    more = [{"id": 0, "start": start, "end": start + 0.5, "said": "w", "text": "ك"}
            for start in (2.0, 9.0)]  # the third line is up at 2.0
    eye = Engine(False, [*SEEN, *more])
    found = read(monkeypatch, "codex", gemini=Engine(True, SEEN), codex=eye)
    assert len(found.missing) == 1 and found.missing[0].start > CUES[-1].end


def test_a_second_reader_that_fails_leaves_the_first_ones_answers(
        monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    found = read(monkeypatch, "codex", gemini=Engine(True, SEEN),
                 codex=Engine(False, RuntimeError("not signed in")))
    assert found.seen == {0, 1, 2} and "codex did not read the lines" in capsys.readouterr().out


def test_a_part_that_ran_out_of_time_is_asked_once_more(monkeypatch: pytest.MonkeyPatch) -> None:
    class Slow(Engine):
        def ask(self, prompt: str, audio: bytes | None, schema: dict[str, Any]) -> Any:
            self.models.append(str(subscription.PATIENCE.get()))
            if len(self.models) == 1:
                raise TimedOut("codex", 0, "90 s")
            return SEEN

    slow = Slow(False, SEEN)
    found = read(monkeypatch, "codex", gemini=Engine(True, [{"id": 1}]), codex=slow)
    assert found.seen == {0, 1, 2} and slow.models == ["75.0", "75.0"]
    assert subscription.PATIENCE.get() == subscription.TIMEOUT  # the translation's own is as it was


def test_lines_only_the_second_read_are_checked_but_not_heard(
        monkeypatch: pytest.MonkeyPatch) -> None:
    found = read(monkeypatch, "codex", gemini=Engine(True, [{"id": 1}]), codex=Engine(False, SEEN))
    assert found.seen == {0, 1, 2} and found.listened == {0}


def test_the_makers_words_put_the_second_readers_correction_first() -> None:
    first = Answers(seen={0}, texts={0: "سمع"}, missing=[Missing(1.0, 2.0, "a", "أ")])
    second = Answers(seen={0}, texts={0: "قرأ"}, written={0: [Written(0.0, 1.0, "w")]},
                     missing=[Missing(1.5, 2.5, "a", "أ"), Missing(8.0, 9.0, "b", "ب")])
    assert readers.joined(first, second, True).texts == {0: "قرأ"}
    both = readers.joined(first, second, False)
    assert both.texts == {0: "سمع"} and [m.start for m in both.missing] == [1.0, 8.0]
    assert both.written == second.written


def test_a_lent_model_is_never_kept_as_the_persons_own(
        monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    kept: list[str] = []
    monkeypatch.setattr(subscription, "save", lambda _name, model: kept.append(model))
    monkeypatch.setattr(subscription, "codex_offered", lambda: ["strong", "light"])

    def once(_self: Any, _prompt: str, _schema: Any, model: str) -> tuple[Any, str]:
        refused = model == "strong"
        done = subscription.subprocess.CompletedProcess([], int(refused), "", subscription.REFUSED)
        return done, "" if refused else json.dumps({"items": [1]})

    monkeypatch.setattr(subscription.CodexAsker, "once", once)
    with config.using({"codex_model": "strong"}):
        subscription.CodexAsker().ask("x", None, {"type": "array"})
    assert kept == []
