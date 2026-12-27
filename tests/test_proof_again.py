"""Lines heard a second time, and the characters told from the whole video (2026-12-27)."""
from dataclasses import replace
from pathlib import Path
from typing import Any

import pytest

from tarjim.findings import FINDINGS, Findings
from tarjim.job import Job
from tarjim.languages import language
from tarjim.models import Cue, Word
from tarjim.proof import cast, ears, run, twice
from tarjim.proof.again import Again, Ear, Heard, begun_early, listen, of_line, same, silences
from tarjim.proof.ask import Answers, Material, Missing, Part, prompt
from tarjim.proof.film import Film
from tarjim.proof.maker import Maker
from tarjim.proof.mend import held, made_up
from tarjim.proof.sheets import Written
from tarjim.proof.times import timed
from tarjim.translate.prompt import Brief

BRIEF = Brief(language("ar"), "msa")


@pytest.fixture(autouse=True)
def record() -> None:
    FINDINGS.set(Findings())


def cue(start: float, end: float, said: str = "said", text: str = "نص") -> Cue:
    return Cue(start, end, [Word(said, start, end)], text)


def material(**more: Any) -> Material:
    return Material([], {}, lambda _a, _b: b"", BRIEF, **more)


class Listener:
    longest_ms = 1

    def __init__(self, *answers: Any) -> None:
        self.answers, self.asked = list(answers), []

    def ask(self, text: str, _audio: bytes, _schema: dict[str, Any]) -> Any:
        self.asked.append(text)
        answer = self.answers.pop(0)
        if isinstance(answer, Exception):
            raise answer
        return answer


def ear(listener: Listener, at_once: int = 1) -> Ear:
    return Ear(lambda: listener, lambda _a, _b: b"", "Japanese", at_once)


def test_a_line_is_heard_without_its_neighbours() -> None:
    cues = [cue(0, 2), cue(2.5, 4), cue(4.1, 6)]
    piece = of_line(cues, 1)
    assert (piece.start, piece.place) == (2, 1) and 4 < piece.end <= 4.2


def test_only_silences_long_enough_are_heard() -> None:
    found = silences([cue(2, 4), cue(4.5, 6)], 50)
    assert [(p.start, p.end) for p in found] == [(0, 2), (6, 36), (36, 50)]


def test_words_at_the_edge_of_a_silence_are_a_lines_own() -> None:
    row = {"start": 1.0, "end": 1.6, "said": "レン！"}
    listener, found = Listener([row, {"start": 3.8, "end": 4.0, "said": "お"}]), Again()
    listen(ear(listener), silences([cue(0, 10), cue(14, 15)], 15), found)
    assert found.between == [Heard(11.0, 11.6, "レン！")]


def test_a_piece_nobody_answers_for_leaves_the_first_hearing() -> None:
    found = Again()
    listen(ear(Listener(RuntimeError("busy"), RuntimeError("busy"))), [of_line([cue(1, 2)], 0)],
           found)
    assert found.lines == {}


@pytest.mark.parametrize(("one", "other", "alike"), [
    ("立って！来る！", "立って くる", True), ("レン！立って！くれ！", "立って！来る！", False),
    ("Get up!", "get up", True), ("wait for me", "weight four mean", True),
    ("いち", "はち", False)])
def test_two_hearings_are_compared_by_their_sounds(one: str, other: str, alike: bool) -> None:
    assert same(one, other, ("レン",)) is alike


def test_a_line_comes_up_with_its_own_first_words() -> None:
    cues, found = [cue(10, 12, "wait for me")], Again(between=[Heard(8.9, 9.4, "Wait")])
    assert begun_early(cues, found) == 1 and cues[0].start == 8.9 and found.between == []


def test_a_key_with_a_daily_limit_hears_a_few_lines_only() -> None:
    listener = Listener(*[[] for _ in range(100)])
    ears.more(ear(listener), [cue(n, n + 0.5) for n in range(90)], range(90), Again())
    assert len(listener.asked) == ears.FEW


def test_the_names_are_told_only_to_the_last_hearing() -> None:
    listener = Listener([{"start": 0, "end": 1, "said": "レン！"}], [])
    found = Again(between=[Heard(5, 5.6, "ねえ！")])
    ears.calls(replace(ear(listener), names=("レン",)), found)
    ears.calls(ear(listener), found)
    assert found.between[0].said == "ねえ！ / レン！"
    assert "レン" in listener.asked[0] and "レン" not in listener.asked[1]


def test_the_characters_are_told_from_every_line() -> None:
    listener = Listener([{"heard": ["レン", "ねえ"], "name": "رين", "who": "man"}, "x",
                         {"heard": None, "name": "", "who": ""}])
    people = cast.of(lambda: listener, [cue(1, 2, "レン！")], Again({0: "ねえ"}), BRIEF)
    assert [one.name for one in people] == ["رين"] and cast.names(people) == ("レン",)
    assert "[1] レン！ | ねえ" in listener.asked[0]


def test_no_list_of_characters_does_not_stop_the_check() -> None:
    assert cast.of(lambda: Listener(RuntimeError("busy")), [cue(1, 2)], Again(), BRIEF) == ()


def test_the_second_hearing_and_the_people_are_shown_beside_the_line() -> None:
    given = material(again=Again({0: "来る"}, [Heard(3, 3.5, "レン！")]),
                     cast=(cast.Character(("レン",), "رين", "a man"),))
    asked = prompt(range(1), [cue(1, 2, "くれ"), cue(9, 10)], given, [])
    assert "くれ | again: 来る => نص" in asked and "رين (レン): a man" in asked
    assert "[3.0-3.5] レン！" not in asked  # after this part's lines
    assert "<maker>" not in asked


def test_a_line_whose_hearings_differ_is_heard_once_more_and_listed() -> None:
    cues, second = [cue(1, 2, "くれ", "أرجوك!"), cue(3, 4)], Again({0: "来る", 1: "said"})
    turns = [Answers(seen={0, 1}, texts={1: "أبقِه"}, apart={0, 1}),
             Answers(seen={0, 1}, texts={0: "إنه قادم!", 1: "غيره"})]
    asked: list[Any] = []

    def ask(_cues: list[Cue], given: Material) -> Answers:
        asked.append(given.only)
        return turns.pop(0)

    listener = Listener([{"start": 0, "end": 1, "said": "来るぞ"}])
    found = twice.looked_at(cues, material(again=second), ear(listener), ask)
    assert asked == [None, frozenset({0, 1})] and second.lines[0] == "来る / 来るぞ"
    assert found.texts == {0: "إنه قادم!", 1: "أبقِه"} and found.apart == {0}


def test_a_second_hearing_is_a_witness_for_words_and_for_none() -> None:
    cues = [cue(1, 2), cue(9, 10)]
    assert held(Missing(4, 5, "wait", "انتظر"), cues, [(4.1, 4.9)])
    assert made_up(cues, Answers(unsaid={0, 1}), [], {0: "", 1: "said"}) == {0}


def test_a_line_moves_to_the_makers_time_only_when_it_is_heard_there() -> None:
    maker = {0: [Written(10, 12, "x")]}
    cues = [cue(1, 2)]
    assert timed(cues, maker, lambda _spans: set()).late == [0] and cues[0].start == 1
    assert timed(cues, maker, set).moved == [0] and cues[0].start == 10


def test_nothing_differs_from_a_maker_who_wrote_nothing() -> None:
    row = {"id": 1, "differs": True, "apart": True}
    bare, beside = Answers(), Answers()
    Part(range(1), [], 0).take([row], bare)
    Part(range(1), [Written(1, 2, "x")], 0).take([row], beside)
    assert (bare.differs, bare.apart, beside.differs) == (set(), {0}, {0})


def test_words_in_no_line_are_shown_as_a_line_and_go_when_they_get_no_subtitle(
        monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setattr(run.ears, "ear_for", lambda _film: None)
    monkeypatch.setattr(run, "looked_at", lambda *_: Answers(seen={0, 1, 2}, texts={1: "رين!"}))
    cues = [cue(1, 2)]
    again = Again(between=[Heard(3, 3.4, "レン！"), Heard(8, 8.4, "ああ")])
    film = Film(Job(tmp_path / "film.mp4", out_dir=tmp_path), 400)
    run.proof(film, cues, run.Known(Maker([]), again))
    assert [(one.start, one.text) for one in cues] == [(1, "نص"), (3, "رين!")]
