"""A cry is left out, what was said beside it is not, and neither is shown in its own language."""
from pathlib import Path

import pytest

from tarjim import pipeline
from tarjim.findings import Findings
from tarjim.models import Cue, Word
from tarjim.translate.gemini import Translator
from tarjim.translate.slots import as_said, without_sounds
from tests.test_translation_slots import Answers, brief, engines, found, job, said, sound

__all__ = ["found"]
SAID, CRY = "もういい。役立たずめ。", "あっ、うっ！"


def with_a_cry() -> Cue:
    one, two = [Word(SAID, 0.0, 1.0, "S1")], [Word(CRY, 1.1, 1.5, "S2")]
    return Cue(0.0, 1.5, one + two, parts=[one, two])


def test_what_was_said_beside_a_cry_is_kept(found: Findings, tmp_path: Path,
                                            monkeypatch: pytest.MonkeyPatch) -> None:
    """The line of 2026-12-27, answered as the engine answered it."""
    chosen = Answers([{"id": 1, "text": "[A] Assez, bon à rien. || [B] "}],
                     [{"id": 1, "text": "[A] Assez, bon à rien. || [B] [sound]"}])
    engines(monkeypatch, gemini=chosen)
    done = pipeline.translate(job(tmp_path), [with_a_cry()])
    assert done[0].text == "Assez, bon à rien." and not done[0].is_dialogue
    assert done[0].source == SAID and found.in_source == []
    assert "[sound]" not in chosen.prompts[0] and "[sound]" in chosen.prompts[1]


def test_a_cry_named_as_a_sound_is_left_out_and_counted(found: Findings, tmp_path: Path,
                                                        monkeypatch: pytest.MonkeyPatch) -> None:
    lines = [said(0.0, "伝令！"), said(2.0, "うわああああ！")]
    chosen = Answers([{"id": 1, "text": "Message !"}, {"id": 2, "text": ""}],
                     [{"id": 1, "text": "[Sound]"}])
    backup = Answers()
    engines(monkeypatch, gemini=chosen, local=backup)
    done = pipeline.translate(job(tmp_path), lines)
    assert [c.text for c in done] == ["Message !", ""] and backup.prompts == []
    assert found.sounds == [2] and found.in_source == []


def test_a_part_no_engine_translated_is_shown_beside_the_one_it_did(
        found: Findings, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    half = [{"id": 1, "text": "Assez. || "}]
    engines(monkeypatch, gemini=Answers(half, half))
    done = pipeline.translate(job(tmp_path), [with_a_cry()])
    assert done[0].text == f"Assez. || {CRY}" and found.in_source == [1]


def test_the_mark_never_reaches_the_screen() -> None:
    line = said(0.0, "Hey")
    Translator(Answers([{"id": 1, "text": "[sound] Hé !"}])).translate([line], sound, brief())
    assert line.text == "Hé !"
    assert without_sounds(with_a_cry(), "[sound]") is None
    assert without_sounds(with_a_cry(), "[sound] || [sound]") is None
    assert without_sounds(with_a_cry(), "") == ""
    assert as_said(with_a_cry()) == f"{SAID} || {CRY}"
