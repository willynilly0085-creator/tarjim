"""Each word of a subtitle lights as the person reaches it (look.word_by_word, 2026-12-02): the
light sweeps the translation in reading order and moves only while the person speaks."""
import re
from dataclasses import replace
from pathlib import Path

import pytest

from tarjim import pipeline
from tarjim.job import Job
from tarjim.lines import SEPARATOR
from tarjim.media import VideoInfo
from tarjim.models import Cue, Word
from tarjim.prefs.active import active
from tarjim.render import lit
from tarjim.render.ass import paint_for, render_ass
from tarjim.render.canvas import Canvas
from tarjim.rules import DEFAULT_RULES

MOMENTS = re.compile(r"\\kt(\d+)")


def canvas(on: bool) -> Canvas:
    look = replace(active().look, word_by_word=on)
    return Canvas.drawn((1280, 720), look, "Dubai")


def test_the_light_waits_while_the_person_pauses() -> None:
    words = [Word("one", 0.0, 1.0), Word("two", 3.0, 4.0)]
    spans = lit.spoken(words, 0.0, 4.0)
    assert spans == [(0.0, 1.0), (3.0, 4.0)]
    at = lit.clock(spans)
    assert at(0.25) == 0.5 and at(0.5) == 1.0 and at(0.75) == 3.5


def test_a_line_with_no_words_inside_is_timed_on_its_whole_span() -> None:
    assert lit.spoken([Word("x", 9.0, 10.0)], 0.0, 2.0) == [(0.0, 2.0)]


def test_words_are_reached_in_reading_order_at_growing_moments() -> None:
    [line] = lit.paced(["نحن نصنع بالوت محشياً"], [(10.0, 12.0)], 10.0)
    moments = [int(m) for m in MOMENTS.findall(line)]
    assert moments[0] == 0 and moments == sorted(moments) and len(moments) == 4
    assert moments[-1] < 200


def test_a_language_without_spaces_lights_letter_by_letter() -> None:
    [line] = lit.paced(["你好"], [(0.0, 1.0)], 0.0, spaced=False)
    assert MOMENTS.findall(line) == ["0", "50"]


def test_off_the_file_is_as_before() -> None:
    cue = Cue(0.0, 2.0, [Word("hello", 0.0, 1.0)], "مرحبا يا صديقي")
    text = render_ass([cue], canvas(False))
    assert "\\kt" not in text and "\\2a" not in text


def test_on_each_word_has_its_moment_and_the_rest_is_faded() -> None:
    cue = Cue(0.0, 2.0, [Word("hello", 0.0, 1.0), Word("friend", 1.5, 2.0)], "مرحبا يا صديقي")
    text = render_ass([cue], canvas(True))
    assert len(MOMENTS.findall(text)) == 3 and f"\\2a{lit.DIM}" in text


def test_a_reply_that_waits_is_hidden_then_lit_after_the_first_line() -> None:
    first = [Word("Is", 0.0, 0.4, "S1"), Word("there", 0.4, 0.8, "S1"),
             Word("gravy?", 0.8, 1.2, "S1")]
    second = [Word("Great.", 1.6, 2.2, "S2")]
    cue = Cue(0.0, 2.4, first + second, f"فيه مرق؟{SEPARATOR}رائع.", [first, second])
    paint = paint_for([cue], canvas(True))
    assert paint.alphas[0].endswith("\\2a&HFF&")
    text = render_ass([cue], canvas(True), replace(DEFAULT_RULES, rtl=True))
    events = [line for line in text.splitlines() if line.startswith("Dialogue")]
    assert len(events) == 2  # the reply waits for its speaker
    assert "\\2a&HFF&" in events[0] and "{\\kt0\\k0}" in events[1]
    assert [int(m) for m in MOMENTS.findall(events[1])] == [0, 0]  # "رائع" as Great. begins


def test_a_speakers_dash_is_not_a_word() -> None:
    [line] = lit.paced(["- نعم"], [(0.0, 1.0)], 0.0)
    assert line == "- {\\kt0\\k1}نعم"


def test_from_ten_minutes_a_line_is_shown_whole_and_below_it_nothing_changes() -> None:
    look = active().look
    assert look.word_by_word and look.whole_line_minutes == 10
    assert lit.suited(look, 599.9) is look
    for seconds in (600.0, 6480.0):
        assert lit.suited(look, seconds) == replace(
            look, word_by_word=False, speaker_colours=False)


def test_the_length_is_the_persons_to_choose_and_zero_leaves_every_video_lit() -> None:
    look = active().look
    assert not lit.suited(replace(look, whole_line_minutes=3), 180.0).word_by_word
    assert lit.suited(replace(look, whole_line_minutes=0), 9999.0).word_by_word


def test_words_turned_off_stay_off_in_a_short_video() -> None:
    assert not lit.suited(replace(active().look, word_by_word=False), 30.0).word_by_word


@pytest.mark.parametrize(("seconds", "lights"), [(590.0, True), (610.0, False)])
def test_the_subtitle_file_of_a_job_goes_by_its_videos_length(
        seconds: float, lights: bool, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(pipeline, "placed", lambda _job, _cues, canvas, _length: canvas)
    monkeypatch.setattr(pipeline, "moved", lambda _job, _cues, canvas, _mark: canvas)
    drawn: list[str] = []
    monkeypatch.setattr(pipeline, "burn", lambda _video, text, *_rest: drawn.append(text))
    job = Job(tmp_path / "clip.mp4", burn=True)
    cues = [Cue(0.0, 2.0, [Word("hello", 0.0, 1.9, "S1")], "مرحبا يا صديقي"),
            Cue(2.0, 3.0, [Word("hi", 2.0, 2.5, "S2")], "أهلا")]
    made = pipeline.Made(cues, [], VideoInfo(1280, 720, seconds))
    pipeline.write_picture(job, made, lambda _step: None)
    assert ("\\kt" in drawn[0]) is lights
    assert ("\\c&H66E0FF&" in drawn[0]) is lights  # the second speaker's own colour
