"""What a number in a line sounds like, so the aligner can find it in the sound.

The aligner hears letters only, and a "2" has none: on 2026-10-31 a Russian countdown,
"Осталось 3 секунды, 2, 1, 0!", came out with "2" on screen for six seconds and "1, 0!" glued
to the next sentence, because none of the three could be placed. So a number is spelled out in
the language that was heard ("два"), and "4 000" is one number ("четыре тысячи"), not "four
zero". A language num2words does not know keeps its digits, and fill_gaps shares their time.

Since 2026-12-27 numbers written in Chinese characters too: the aligner's romaniser turns 八 into
"8" and 十一 into "10" and "1", with no letters to hear, so a count from eight to twenty-two at the
start of a film was shown up to 28 seconds from where it was said. In Japanese they are read with
the rest of the line (tarjim/japanese.py); in Chinese each is given its own sound.
"""
import re
from collections.abc import Callable

from tarjim.japanese import HAN, is_japanese, read_aloud
from tarjim.scripts import split_words
from tarjim.translate.glossary import language_code

GROUPED = re.compile(r"\d{1,3}(?:[ ,.  ]\d{3})+")  # 4,000 · 4 000 · 4.000
DIGITS = re.compile(r"\d+")
THOUSANDS = re.compile(r"\d{3}\W*")  # a word of its own that goes on the number before it

IN_CHINESE = {
    "〇": "ling", "零": "ling", "一": "yi", "二": "er", "三": "san", "四": "si", "五": "wu",
    "六": "liu", "七": "qi", "八": "ba", "九": "jiu", "十": "shi", "百": "bai", "千": "qian",
    "兩": "liang", "两": "liang"}
WRITTEN_IN = "ja"  # num2words has no Chinese; Japanese writes a number in the same characters


def spell(text: str, code: str) -> str:
    from num2words import num2words

    def one(match: re.Match[str]) -> str:
        try:
            return str(num2words(int(match.group()), lang=code))
        except (NotImplementedError, OverflowError, ValueError):
            return match.group()

    joined = GROUPED.sub(lambda m: re.sub(r"\D", "", m.group()), text)
    return DIGITS.sub(one, joined)


def joined(texts: list[str]) -> list[str]:
    """Each word, with a group of three digits moved onto the number it belongs to."""
    out, owner = list(texts), -1
    for k, text in enumerate(texts):
        if owner >= 0 and THOUSANDS.fullmatch(text) and out[owner][-1:].isdigit():
            out[owner], out[k] = out[owner] + text, ""
        else:
            owner = k
    return out


def spelled(texts: list[str], code: str) -> list[str]:
    if not any(DIGITS.search(text) for text in texts):
        return texts
    try:
        import num2words  # noqa: F401  # installed with tarjim; an older install may lack it
    except ImportError:
        return texts
    return [spell(text, code) for text in joined(texts)]


def in_japanese(texts: list[str]) -> list[str]:
    """Each word as it is said in its line; the words as they are without a reader."""
    sounds = read_aloud("".join(texts))
    if not sounds:
        return texts
    out, first = [], 0
    for text in texts:
        out.append("".join(sounds[first:first + len(text)]))
        first += len(text)
    return out


def said(texts: list[str], language: str) -> list[str]:
    """What each word of a line sounds like; "" for a word said as part of the one before it."""
    code = language_code(language)
    texts = spelled(texts, WRITTEN_IN if HAN.search("".join(texts)) else code)
    if is_japanese("".join(texts), code):
        return in_japanese(texts)
    if not any(c in IN_CHINESE for text in texts for c in text):
        return texts
    return ["".join(IN_CHINESE.get(c, c) for c in text) for text in texts]


def heard_as(text: str, language: str) -> list[tuple[str, str]]:
    """A line's words, each with what it sounds like."""
    words = split_words(text)
    return list(zip(words, said(words, language), strict=True))


def aloud(tokens: Callable[[str], list[int]], language: str) -> Callable[[str], list[int]]:
    """The letters a text is heard by, its numbers and characters read as they are said, for
    whoever checks words that are timed already."""
    return lambda text: [t for _, sound in heard_as(text, language) for t in tokens(sound)]
