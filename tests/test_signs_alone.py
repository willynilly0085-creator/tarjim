"""A clip of music with a story written on it (2026-12-28): its captions are its subtitles."""
from dataclasses import replace
from pathlib import Path
from typing import Any

import pytest

from tarjim import pipeline
from tarjim.languages import language
from tarjim.render.ass import render_ass
from tarjim.render.mark import Mark
from tarjim.signs import alone, place, run, spans, tiles, when
from tarjim.signs.find import Sign
from tarjim.signs.place import Pen
from tarjim.signs.when import Box, Scene
from tarjim.translate.prompt import Brief
from tests.test_signs import CANVAS, INFO, RULES, Sees, job_with, one_sheet

PEN = Pen(CANVAS, RULES, alone=True)
SHORT = replace(INFO, duration=116.0)
CAPTION = Sign(5.0, 8.0, "The cartons are made of recycled cardboard...", "caption",
               "تُصنع العلب من الورق المقوى المعاد تدويره...")
LOW = Box(0.62, 0.05, 0.85, 0.9)  # the maker's caption, where the subtitle would be


def test_a_short_clip_is_looked_at_only_when_nothing_is_said(tmp_path: Path) -> None:
    job = job_with(tmp_path)
    assert run.wanted(job, SHORT, silent=True) and not run.wanted(job, SHORT)
    assert run.wanted(replace(job, burn=False), SHORT, silent=True)  # its .srt holds them too
    assert not run.wanted(job_with(tmp_path, picture_text=False), SHORT, silent=True)
    assert not run.wanted(job, replace(SHORT, width=0, height=0), silent=True)


def test_every_caption_is_asked_for_and_translated(
        tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    rows = [{"frame": n, "text": text, "what": "caption", "needed": True}
            for n, text in ((1, "e cartons are made ycled cardboard..."), (2, CAPTION.text))]
    client = Sees(rows, [{"id": 1, "show": True, "text": CAPTION.shown}])
    paces = list[tiles.Pace]()
    monkeypatch.setattr(run, "sheets_of", lambda _video, _shape, pace: paces.append(pace) or [
        one_sheet(4.0, 5.0)])
    monkeypatch.setattr(run, "reader", lambda: client)
    monkeypatch.setattr(run, "looked_at", lambda _video, sign, _client, _most: (sign, []))
    cues, found = run.beside(job_with(tmp_path), SHORT, [], lambda: [])
    assert cues == [] and [one.shown for one, _shots in found] == [CAPTION.shown]
    assert paces == [tiles.CLOSE] and "Nothing is said" in client.asked[0][0]
    assert "id: 1" in client.asked[1][0] and "id: 2" not in client.asked[1][0]


def test_a_caption_half_wiped_in_is_no_caption_of_its_own() -> None:
    part = replace(CAPTION, start=4.0, text="e cartons are made ycled cardboard...")
    other = replace(CAPTION, start=9.0, text="Are packed with nutrients, fungi...")
    assert alone.entire([part, CAPTION, other]) == [CAPTION, other]
    assert alone.entire([replace(part, start=60.0, end=62.0), CAPTION])[0].start == 60.0


def test_all_of_them_are_translated_a_part_at_a_time(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(alone, "A_REQUEST", 1)
    client = Sees([{"id": 1, "show": True, "text": "أ"}], [{"id": 1, "show": False, "text": ""}],
                  [{"id": 1, "show": True, "text": "أ"}])
    shown = alone.translated([CAPTION] * 3, Brief(language("ar"), "", RULES), client)
    assert [one.shown for one in shown] == ["أ", "أ"]  # one seen again is translated again


def test_one_caption_waits_for_the_one_before() -> None:
    first, second = replace(CAPTION, end=8.5), replace(CAPTION, start=8.0, end=12.0)
    found = alone.apart([(second, [Scene(8.0, 12.0, [])]), (first, [Scene(5.0, 8.5, [])])])
    assert [(one.start, one.end, shots[0].start, shots[0].end) for one, shots in found] == [
        (5.0, 8.5, 5.0, 8.5), (8.5, 12.0, 8.5, 12.0)]
    apart = [(CAPTION, [Scene(5.0, 8.0, [])]), (replace(CAPTION, start=6.0), [])]
    assert alone.apart(apart) == apart  # two up together stay so


def test_a_frame_named_by_mistake_moves_no_edge() -> None:
    assert when.unbroken([59.0, 60.25, 60.5], last=True) == [60.25, 60.5]
    assert when.unbroken([60.25, 60.5, 62.0], last=False) == [60.25, 60.5]
    assert when.unbroken([60.0, 60.5], last=True) == [60.0, 60.5]


def box_of(sign: Sign) -> Box:
    return place.room_of(sign, PEN)


def test_it_is_where_a_subtitle_is_and_moves_off_the_writing() -> None:
    free, moved = (place.placed(CAPTION, taken, PEN) for taken in ([], [LOW]))
    assert free is not None and box_of(free).bottom > 0.9 and abs(free.middle[0] - 960) < 30
    assert moved is not None and box_of(moved).bottom < LOW.top
    assert place.drawn_already(PEN, None) == []


def test_a_long_one_is_drawn_smaller_rather_than_left_out() -> None:
    band = [Box(0.0, 0.0, 0.4, 1.0), Box(0.6, 0.0, 1.0, 1.0)]
    long = replace(CAPTION, shown=" ".join([CAPTION.shown] * 3))
    found = place.placed(long, band, PEN)
    assert found is not None and found.size < 1
    drawn = run.drawn(render_ass([], CANVAS, RULES), [(long, [Scene(5.0, 8.0, band)])], None, PEN)
    assert f"\\fs{round(CANVAS.font_size * found.size)}" in drawn


def test_it_looks_like_a_subtitle_and_stays_as_long_as_the_caption() -> None:
    brief = replace(CAPTION, end=5.5)
    drawn = run.drawn(render_ass([], CANVAS, RULES), [(brief, [Scene(5.0, 5.5, [])])], None, PEN)
    line = drawn.strip().splitlines()[-1]
    assert "Style: Sign" not in drawn and "0:00:05.00,0:00:05.50,Default," in line


def test_a_face_is_covered_only_when_nothing_else_is_free_and_writing_never() -> None:
    face, page = Box(0.0, 0.0, 0.5, 1.0), Box(0.5, 0.0, 1.0, 1.0)
    over = spans.cards(CAPTION, spans.Room([Scene(5, 8, [face, page], (), [face])], [], [], PEN))
    assert len(over) == 1 and box_of(over[0]).bottom <= page.top
    assert not spans.cards(CAPTION, spans.Room([Scene(5, 8, [face, page])], [], [], PEN))


def test_the_mark_leaves_the_corner_that_is_written_in() -> None:
    mark = Mark(30, 1000, 48)
    source = Box(0.9, 0.0, 1.0, 0.4)
    found = [(CAPTION, [Scene(5.0, 8.0, [source])])]
    moved = run.marked(mark, found, PEN)
    assert moved is not None and moved.right and moved.y == mark.y
    assert run.marked(mark, [], PEN) == mark
    assert run.marked(mark, found, PEN._replace(alone=False)) == mark


def test_the_subtitle_file_holds_them(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(pipeline, "write_picture", lambda *_: None)
    job = replace(job_with(tmp_path), burn=False)
    made: Any = pipeline.Made([], [], SHORT, RULES, [(CAPTION, [])])
    pipeline.write_outputs(job, made, print)
    text = job.output(".srt").read_text(encoding="utf-8-sig")
    assert "00:00:05,000 --> 00:00:08,000" in text and "تدويره" in text
