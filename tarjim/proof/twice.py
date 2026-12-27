"""The lines asked about, and those left in question asked about once more with one hearing more
(the owner, 2026-12-27: where the hearings differ, or the maker's subtitle says something else,
nothing is chosen in silence)."""
from collections.abc import Callable
from dataclasses import replace

from tarjim.models import Cue
from tarjim.proof import cast, ears
from tarjim.proof.again import Ear, same
from tarjim.proof.ask import Answers, Material
from tarjim.proof.readers import answers_for

BY_PLACE = ("texts", "doubts", "written")
BESIDE = 3  # lines
PLACES = ("unsaid", "differs", "apart")


def questioned(cues: list[Cue], given: Material, found: Answers) -> set[int]:
    """The lines whose two hearings are different words, by their letters and by the engine's
    judgement or its correction of them (it changed "the door, quick!" to another word and said
    nothing, 2026-12-28), and those the maker's own subtitle contradicts."""
    names = cast.names(given.cast)
    second = given.again.lines
    found.apart = {n for n in found.apart | set(found.texts)
                   if second.get(n) and not any(same(cues[n].source, one, names)
                                                for one in second[n].split(ears.OR))}
    return found.apart | found.differs


def around(places: set[int], count: int) -> frozenset[int]:
    """With the lines beside them: alone, a shouted word tells nobody who says it to whom."""
    return frozenset(near for place in places for near in range(place - BESIDE, place + BESIDE + 1)
                     if 0 <= near < count)


def renewed(first: Answers, last: Answers, fresh: set[int]) -> None:
    """The last answer about a line is the one kept, whole; words in no line stay as first told."""
    last.seen &= fresh
    for name in BY_PLACE:
        kept = {n: v for n, v in getattr(first, name).items() if n not in last.seen}
        setattr(first, name, kept | {n: v for n, v in getattr(last, name).items()
                                     if n in last.seen})
    for name in PLACES:
        setattr(first, name, (getattr(first, name) - last.seen)
                | (getattr(last, name) & last.seen))


def looked_at(cues: list[Cue], given: Material, ear: Ear | None,
              ask: Callable[[list[Cue], Material], Answers] = answers_for) -> Answers:
    found = ask(cues, given)
    was = questioned(cues, given, found)
    apart = set(found.apart)
    fresh = ears.more(ear, cues, sorted(was), given.again)
    if fresh:
        renewed(found, ask(cues, replace(given, only=around(fresh, len(cues)))), fresh)
        # two hearings that differed are for the person to know of, whatever was chosen then
        found.apart = apart
        print(f"check: {len(fresh)} line(s) in question heard once more and asked again",
              flush=True)
    return found
