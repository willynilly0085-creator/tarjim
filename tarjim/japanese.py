"""How Japanese is read and where its words begin (2026-12-27).

Japanese is written without spaces and mostly in characters it shares with Chinese. The aligner's
letters come from uroman, which reads every such character the Chinese way: 俺のだ ("ore no da")
was looked for in the sound as "an no da", 女神 ("megami") as "nushen", and a number written in
characters as the digit it means, which has no letters at all. So correct words were not found
where they were said, and went to whatever stretch was near. SudachiPy (Apache 2.0) reads a line
the way it is said, 二人 as "futari", and tells where each word begins, so that no word is cut in
two between subtitles. Without it installed everything is done as before.
"""
import re
from functools import lru_cache
from itertools import pairwise
from typing import Any, NamedTuple

KANA = re.compile("[぀-ヿ]")
HAN = re.compile("[㐀-䶿一-鿿豈-﫿々〇]")
SMALL = "ャュョァィゥェォヮー"  # said with the one before it
DOUBLED = "ッ"  # doubles the letter after it
SAID_AS = {"は": "ワ", "へ": "エ", "を": "オ"}  # these particles are not said as they are written
PARTICLE = "助詞"
TIED = (PARTICLE, "助動詞", "接尾辞", "補助記号")  # goes on with the word before it


class Piece(NamedTuple):
    start: int
    end: int
    reading: str  # katakana; the text itself where it has no reading
    tied: bool


@lru_cache(maxsize=1)
def reader() -> Any | None:
    try:
        from sudachipy import Dictionary

        return Dictionary(dict="small").tokenizer()
    except Exception as error:  # not installed, or no build for this computer: read as before
        print(f"japanese: no reader on this computer ({str(error)[:120]})", flush=True)
        return None


NUMBER = re.compile("[〇零一二三四五六七八九十百千万]+")
SINGLE = {
    "〇": "ゼロ", "零": "ゼロ", "一": "イチ", "二": "ニ", "三": "サン", "四": "ヨン", "五": "ゴ",
    "六": "ロク", "七": "ナナ", "八": "ハチ", "九": "キュウ", "十": "ジュウ", "百": "ヒャク",
    "千": "セン", "万": "マン"}
THINGS = {"一": "ヒト", "二": "フタ", "三": "ミッ", "四": "ヨッ", "五": "イツ", "六": "ムッ",
          "七": "ナナ", "八": "ヤッ", "九": "ココノ"}  # before つ
COUNTED = {"本": "ホン", "匹": "ヒキ", "個": "コ", "回": "カイ", "階": "カイ", "歩": "ホ",
           "杯": "ハイ"}
DAYS_AND_PEOPLE = "日人"  # 九日 "kokonoka", 二人 "futari": the reader knows these


def is_japanese(text: str, code: str) -> bool:
    return bool(KANA.search(text)) or (code == "ja" and bool(HAN.search(text)))


def piece(found: Any) -> Piece:
    kind, text = found.part_of_speech(), found.surface()
    read = SAID_AS.get(text) if kind[0] == PARTICLE else None
    tied = kind[0] in TIED or kind[1] == "非自立可能"
    return Piece(found.begin(), found.end(), read or found.reading_form() or text, tied)


@lru_cache(maxsize=4096)
def pieces(text: str) -> tuple[Piece, ...]:
    """The line's words in order; none without a reader."""
    from sudachipy import SplitMode

    read = reader()
    return tuple(piece(m) for m in read.tokenize(text, SplitMode.C)) if read else ()


def counted(text: str) -> dict[int, str]:
    """The numbers in the line, by the character each part stands at. The reader takes a number on
    its own for a name (三百 as "Mitsuo", 三本 as "Mimoto") and reads 四つ as "yon tsu"."""
    out: dict[int, str] = {}
    for run in NUMBER.finditer(text):
        after, alone = text[run.end():run.end() + 1], len(run.group()) == 1
        if alone and after and after in DAYS_AND_PEOPLE:
            continue
        table = THINGS if alone and after == "つ" else SINGLE
        out |= {i: table.get(text[i], SINGLE[text[i]]) for i in range(*run.span())}
        if after in COUNTED:
            out[run.end()] = COUNTED[after]
    return out


def known_as_one(word: Piece, numbers: dict[int, str]) -> bool:
    """二人, 九日, 一緒: a word that is more than a number and what it counts, read as itself."""
    return any(i not in numbers for i in range(word.start, word.end))


def phrase_starts(text: str) -> set[int]:
    """Where a subtitle may begin: at a word, with the endings and particles kept on it."""
    return {p.start for p in pieces(text) if not p.tied}


def katakana(text: str) -> str:
    return "".join(chr(ord(c) + 0x60) if "ぁ" <= c <= "ゖ" else c for c in text)


def by_script(surface: str) -> list[str]:
    """The word in runs of characters that are read and of kana that say themselves."""
    return re.findall(f"(?:{KANA.pattern})+|(?:(?!{KANA.pattern}).)+", surface, re.DOTALL)


def split_evenly(reading: str, count: int) -> list[str]:
    """The reading shared among `count` characters, a sound never cut in two."""
    sounds = re.findall(f"{DOUBLED}?.[{SMALL}]*", reading)
    cuts = [round(k * len(sounds) / count) for k in range(count + 1)]
    return ["".join(sounds[a:b]) for a, b in pairwise(cuts)]


def over_characters(surface: str, reading: str) -> list[str]:
    """What each character of a word says: kana say themselves, the rest share what is left."""
    runs = by_script(surface)
    pattern = "".join(f"({re.escape(katakana(r))})" if KANA.match(r) else "(.+?)" for r in runs)
    match = re.fullmatch(pattern, reading)
    if match is None:
        return split_evenly(reading, len(surface))
    return [said for run, part in zip(runs, match.groups(), strict=True)
            for said in split_evenly(part, len(run))]


def doubled_ahead(sounds: list[str]) -> list[str]:
    """A doubling at a character's end goes to the one after it, whose letter it doubles."""
    out, carried = [], ""
    for sound in sounds:
        whole = carried + sound if sound else ""
        carried = DOUBLED if whole.endswith(DOUBLED) else "" if sound else carried
        out.append(whole.removesuffix(DOUBLED))
    return out


def read_aloud(text: str) -> list[str]:
    """For each character of the line, the kana it is said with; "" when it is said with another.
    An empty list without a reader."""
    out, words, numbers = [""] * len(text), pieces(text), counted(text)
    for word in words:
        surface = text[word.start:word.end]
        if not any(c.isalnum() for c in surface):
            continue
        out[word.start:word.end] = over_characters(surface, word.reading) if known_as_one(
            word, numbers) else [numbers[i] for i in range(word.start, word.end)]
    return doubled_ahead(out) if words else []
