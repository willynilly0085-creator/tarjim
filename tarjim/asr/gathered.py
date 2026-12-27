"""A word's characters stay together in time (2026-12-27).

Where the sound is hard to follow (a shout, music) a character's few letters may be found seconds
from the rest of its word: the last sound of やった ("did it") was put nine seconds after the
others. A word is said in one breath, so the characters found apart from most of it are put beside
them, in the room there is before the next word.
"""
from dataclasses import replace

from tarjim import guards
from tarjim.asr.spread import longest
from tarjim.models import Word
from tarjim.phrases import phrases

APART = 1.0  # seconds of nothing inside a word: one of the two sides is not where it was said


def clusters(words: list[Word], first: int, past: int) -> list[tuple[int, int]]:
    found = [(first, first + 1)]
    for index in range(first + 1, past):
        if words[index].start - words[index - 1].end > APART:
            found.append((index, index + 1))
        else:
            found[-1] = (found[-1][0], index + 1)
    return found


def weight(words: list[Word]) -> float:
    """How surely the characters are where they are: each one's likelihood, a little for any."""
    return sum(0.05 + (word.score or 0.0) for word in words)


def beside(words: list[Word], kept: tuple[int, int], span: tuple[int, int]) -> None:
    """The characters before and after the kept ones, one after the other against them."""
    low = words[span[0] - 1].end if span[0] else 0.0
    high = words[span[1]].start if span[1] < len(words) else float("inf")
    edge = words[kept[0]].start
    for index in range(kept[0] - 1, span[0] - 1, -1):
        start = max(min(low, edge), edge - longest(words[index].text))
        words[index], edge = replace(words[index], start=start, end=edge), start
    edge = words[kept[1] - 1].end
    for index in range(kept[1], span[1]):
        end = min(max(high, edge), edge + longest(words[index].text))
        words[index], edge = replace(words[index], start=edge, end=end), end


def gathered(words: list[Word]) -> list[Word]:
    out, moved = list(words), 0
    for first, past in phrases(words):
        found = clusters(out, first, past)
        if len(found) > 1:
            kept = max(found, key=lambda span: weight(out[span[0]:span[1]]))
            beside(out, kept, (first, past))
            moved += 1
    guards.fired("align.gathered", moved)
    return out
