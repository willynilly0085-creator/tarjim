"""Where a run of words may be cut, in a script written without spaces (2026-12-27).

Each character of such a script is timed on its own (tarjim/scripts.py), so any two could end up
in different subtitles: アガメムノン ("Agamemnon") was shown as "Agamemno" and then "n", 逃げろ
("run!") as "ru" and "n!", and each half was translated by itself. A Japanese word is now kept
whole, with the endings and particles said on it. A script no reader is there for is cut as before.
"""
from tarjim.breaks import SENTENCE_END
from tarjim.japanese import KANA, phrase_starts
from tarjim.models import Word


def sentences(words: list[Word]) -> list[tuple[int, int]]:
    """Each speaker's sentences, as (first, past): what the reader is given at once."""
    found, first = [], 0
    for index in range(1, len(words) + 1):
        ended = index == len(words) or words[index].speaker != words[index - 1].speaker
        if ended or words[index - 1].text.rstrip().endswith(SENTENCE_END):
            found.append((first, index))
            first = index
    return found


def inside(words: list[Word]) -> set[int]:
    """The words that go on with the one before them: no subtitle begins there."""
    found: set[int] = set()
    for first, past in sentences(words):
        texts = [word.text for word in words[first:past]]
        whole = "".join(texts)
        starts = phrase_starts(whole) if KANA.search(whole) else set()
        at = 0
        for index, text in enumerate(texts):
            if starts and index and at not in starts:
                found.add(first + index)
            at += len(text)
    return found


def phrases(words: list[Word]) -> list[tuple[int, int]]:
    """The runs of words that stay together, as (first, past)."""
    tied = inside(words)
    starts = [index for index in range(len(words)) if index not in tied]
    return list(zip(starts, [*starts[1:], len(words)], strict=True))
