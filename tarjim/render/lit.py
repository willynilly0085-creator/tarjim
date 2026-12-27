"""Each word of a subtitle lights as the person reaches it (look.word_by_word, 2026-12-02).

The owner saw a sample and asked for it. A translation does not keep the order of the words it
was made from ("I really love this car" ends in "مرة"), so a word is not lit when its own source
word is said: the light sweeps the translation in reading order, and moves only while the person
is speaking inside the line. When they pause, it stops; with the last word they say, the line is
all lit. A word not yet reached is drawn in its own colour, faded (DIM), so nothing is added to
the picture. libass reads \\kt as the moment, from the line's start, a word is reached.
"""
import re
from collections.abc import Callable
from dataclasses import replace

from tarjim.models import Cue, Word
from tarjim.prefs.model import Look

DIM = "&HB8&"  # the alpha of a word not yet reached: its own colour, faded to about a quarter
SHORTEST = 0.05  # seconds of speech inside a line below which it is timed on its whole span
Span = tuple[float, float]
COLOUR = re.compile(r"\\c(&H[0-9A-Fa-f]+&)")
MINUTE = 60


def suited(look: Look, seconds: float) -> Look:
    """The look for a video of this length: from look.whole_line_minutes on, each line is shown
    whole at once, its words not lit and every speaker in one colour (the owner, 2026-12-27);
    a speaker's dash still tells two apart. 0 leaves every video as set."""
    least = look.whole_line_minutes * MINUTE
    if not 0 < least <= seconds:
        return look
    return replace(look, word_by_word=False, speaker_colours=False)


def spoken(words: list[Word], start: float, end: float) -> list[Span]:
    """When the person speaks inside the line, joined where the words touch."""
    spans: list[Span] = []
    for word in sorted(words, key=lambda w: w.start):
        a, b = max(word.start, start), min(word.end, end)
        if b - a <= 0:
            continue
        if spans and a <= spans[-1][1]:
            spans[-1] = (spans[-1][0], max(spans[-1][1], b))
        else:
            spans.append((a, b))
    return spans if sum(b - a for a, b in spans) > SHORTEST else [(start, end)]


def clock(spans: list[Span]) -> Callable[[float], float]:
    """The moment a share (0 to 1) of the line is reached: time runs only while speaking."""
    total = sum(b - a for a, b in spans)

    def at(share: float) -> float:
        left = share * total
        for a, b in spans:
            if left <= b - a:
                return a + left
            left -= b - a
        return spans[-1][1]
    return at


def said(unit: str) -> bool:
    """A word or letter that is spoken; a speaker's dash or a lone mark is not given a moment."""
    return any(ch.isalnum() for ch in unit)


def units(text: str, spaced: bool) -> list[str]:
    return text.split(" ") if spaced else list(text)


def paced(texts: list[str], spans: list[Span], start: float, spaced: bool = True) -> list[str]:
    """The texts with \\kt before each word: when, from the line's start in hundredths of a
    second, the speech reaches the share of all the letters that comes before it."""
    total = sum(len(u) + 1 for text in texts for u in units(text, spaced) if said(u)) or 1
    at, used, out = clock(spans), 0, []
    for text in texts:
        marked = []
        for unit in units(text, spaced):
            if said(unit):
                marked.append(f"{{\\kt{max(0, round((at(used / total) - start) * 100))}\\k1}}"
                              + unit)
                used += len(unit) + 1
            else:
                marked.append(unit)
        out.append((" " if spaced else "").join(marked))
    return out


def all_lit(text: str) -> str:
    """A line already said: every word lit from the start."""
    return "{\\kt0\\k0}" + text


def own_faded(colour_tag: str) -> str:
    """A line's colour tag, with its not-yet-reached words in the same colour."""
    colour = COLOUR.search(colour_tag)
    return colour_tag[:-1] + f"\\2c{colour.group(1)}}}" if colour else colour_tag


def words_of_lines(cue: Cue, count: int, by_part: bool) -> list[list[Word]]:
    """The source words each shown line is paced by: its own speaker's in a dialogue shown one
    line each, else all the cue's."""
    if by_part and len(cue.parts) == count:
        return [list(part) for part in cue.parts]
    return [list(cue.words) or [w for part in cue.parts for w in part]] * count
