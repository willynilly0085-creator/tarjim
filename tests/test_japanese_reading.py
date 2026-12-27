"""Japanese is looked for in the sound as it is said, and its words are kept whole."""
import pytest

from tarjim.asr.gathered import gathered
from tarjim.asr.numbers import heard_as, said
from tarjim.japanese import reader
from tarjim.models import Word
from tarjim.phrases import phrases
from tarjim.scripts import split_words
from tarjim.segment import build_cues

needs_reader = pytest.mark.skipif(reader() is None, reason="no Japanese reader installed")


def sounds(text: str, language: str = "Japanese") -> str:
    return "".join(sound for _, sound in heard_as(text, language))


@needs_reader
@pytest.mark.parametrize(("written", "spoken"), [
    ("俺のだ。", "オレノダ"),
    ("女神", "メガミ"),
    ("二人で走った。", "フタリデハシッタ"),
    ("四つ。九つ。", "ヨッツココノツ"),
    ("三百", "サンヒャク"),
    ("母は海へ", "ハハワウミエ"),
])
def test_a_line_is_read_the_japanese_way(written: str, spoken: str) -> None:
    from tarjim.japanese import katakana

    assert katakana(sounds(written)) == spoken


@needs_reader
def test_a_number_in_characters_is_said_character_by_character() -> None:
    assert said(["二", "十", "二！"], "Japanese") == ["ニ", "ジュウ", "ニ"]
    assert said(["300", "歩。"], "Japanese") == ["サンヒャク", "ホ"]


def test_chinese_numbers_have_letters_to_hear() -> None:
    assert said(["十", "二", "个"], "Chinese") == ["shi", "er", "个"]
    assert said(["还", "有", "35", "个"], "Chinese")[2] == "sanshiwu"


def test_other_languages_are_left_as_they_are() -> None:
    words = ["never", "mind"]
    assert said(words, "English") is words


def timed(text: str, starts: list[float]) -> list[Word]:
    return [Word(c, s, s + 0.2, "S1", score=0.5)
            for c, s in zip(split_words(text), starts, strict=True)]


@needs_reader
def test_a_sound_found_seconds_away_goes_back_to_its_word() -> None:
    words = gathered(timed("俺がやった。弟だ。", [0, 0.3, 0.6, 0.8, 9.0, 11.0, 11.3]))
    assert words[4].start == words[3].end and words[4].end < 2
    assert [w.start for w in words[5:]] == [11.0, 11.3]


@needs_reader
def test_no_subtitle_begins_inside_a_word() -> None:
    words = timed("逃げろアガメムノン", [0, 0.3, 0.6, 3.0, 3.3, 3.6, 3.9, 4.2, 6.5])
    assert ["".join(w.text for w in words[a:b]) for a, b in phrases(words)] == [
        "逃げろ", "アガメムノン"]
    assert "アガメムノン" in [cue.source for cue in build_cues(words, cuts=[4.3])]


def test_words_of_other_languages_may_be_cut_anywhere() -> None:
    words = [Word("one", 0, 1), Word("two", 1, 2)]
    assert phrases(words) == [(0, 1), (1, 2)]
