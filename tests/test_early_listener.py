"""This computer's listener works while the chosen one is asked; its words are asked for once."""
from pathlib import Path
from threading import Event

import pytest

from tarjim import hearing, media
from tarjim.asr.base import Transcript
from tarjim.listen import chunks
from tarjim.listen.early import begin, taken
from tarjim.listen.gemini_listen import Utterance
from tarjim.listen.merge import Heard
from tarjim.models import Word

SAID = [Utterance(0.0, 1.0, "S1", "hello")]


def test_both_listen_at_the_same_time(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    here, runs = Event(), list[str]()

    def local(audio: Path) -> Transcript:
        runs.append(audio.name)
        here.set()
        return Transcript("English", "hello", [Word("hello", 0.0, 1.0)])

    def cloud(*_args: object) -> Heard:
        assert here.wait(5), "the listener on this computer waited for the other one"
        return Heard("English", SAID, [SAID])

    monkeypatch.setattr(hearing, "qwen_transcript", local)
    monkeypatch.setattr(media, "wav_seconds", lambda _audio: 5.0)
    monkeypatch.setattr(chunks, "listen_in_chunks", cloud)
    audio = tmp_path / "audio.wav"
    hearing.listen_with("gemini", tmp_path / "clip.mp4", audio)
    assert [w.text for w in hearing.second_opinion(audio, "English")] == ["hello"]
    assert runs == ["audio.wav"]


def test_a_second_listener_tried_does_not_begin_it_again(tmp_path: Path) -> None:
    runs = list[int]()
    for _ in range(2):
        begin(tmp_path, lambda: runs.append(1))
    taken(tmp_path, lambda: runs.append(2))
    assert runs == [1]
    taken(tmp_path, lambda: runs.append(2))  # taken once: the next is done afresh
    assert runs == [1, 2]


def test_its_failure_is_told_where_the_words_are_asked_for(tmp_path: Path) -> None:
    def fails() -> None:
        raise MemoryError("too small a card")

    begin(tmp_path, fails)
    with pytest.raises(MemoryError):
        taken(tmp_path, lambda: None)
