"""A line that is not up while the maker's own subtitle for the same words is, moved to it
(2026-12-27). The words are matched by their meaning (ask.py), so the time is the maker's word
against the job's. The time comes from the sound (the owner, the same day): only a line that misses
the maker's time altogether is moved, where there is room, and when its words are heard there. One
that is not heard there stays and is listed.
"""
from collections.abc import Callable
from dataclasses import dataclass, field, replace

from tarjim.models import Cue, Word
from tarjim.proof.sheets import Written

APART = 0.6  # seconds between a line and the maker's: nearer is the maker's own habit
ROOM = 0.05  # seconds a moved line may lap over its neighbours
Span = tuple[float, float]
FAR = 30.0  # seconds: the same words said again elsewhere are another line


@dataclass
class Timed:
    moved: list[int] = field(default_factory=list)  # places in the list
    late: list[int] = field(default_factory=list)  # off the maker's time, with no room to move
    sure: set[int] = field(default_factory=set)  # up while the maker's line is


def spans(same: list[Written], cue: Cue) -> Span | None:
    """When the maker has these words up, by the lines nearest to this one."""
    near = [w for w in same if abs(w.start - cue.start) <= FAR]
    return (min(w.start for w in near), max(w.end for w in near)) if near else None


def stretched(words: list[Word], old: Span, new: Span) -> list[Word]:
    """The words at the same places of the line's new time as they had in its old one."""
    rate = (new[1] - new[0]) / max(old[1] - old[0], 0.01)

    def at(time: float) -> float:
        return new[0] + (min(max(time, old[0]), old[1]) - old[0]) * rate

    return [replace(word, start=at(word.start), end=at(word.end)) for word in words]


def move(cue: Cue, new: Span) -> None:
    old = (cue.start, cue.end)
    if cue.is_dialogue:
        cue.parts = [stretched(part, old, new) for part in cue.parts]
        cue.words = [word for part in cue.parts for word in part]
    else:
        cue.words = stretched(cue.words, old, new)
    cue.start, cue.end = new


def free(cues: list[Cue], cue: Cue, new: Span) -> bool:
    return not any(other is not cue and other.start < new[1] - ROOM and other.end > new[0] + ROOM
                   for other in cues)


def off(cues: list[Cue], written: dict[int, list[Written]], found: Timed) -> dict[int, Span]:
    """The lines that miss the maker's time for them, with that time."""
    missed = {}
    for place, same in written.items():
        cue, span = cues[place], spans(same, cues[place])
        if span is None:
            continue
        if max(span[0] - cue.end, cue.start - span[1]) <= APART:
            found.sure.add(place)
        else:
            missed[place] = span
    return missed


def placed(cues: list[Cue], cue: Cue, span: Span) -> bool:
    """At the start of the maker's time for as long as the line was, or in that time exactly,
    whichever is free."""
    for new in ((span[0], span[0] + cue.duration), span):
        if free(cues, cue, new):
            move(cue, new)
            return True
    return False


def timed(cues: list[Cue], written: dict[int, list[Written]],
          heard_at: Callable[[dict[int, Span]], set[int]] = set) -> Timed:
    """Tried from the last to the first and again from the first to the last: lines that slid
    together make room for each other. The list is put back in order after (mend.ordered)."""
    found = Timed()
    missed = off(cues, written, found)
    left = {place: missed[place] for place in heard_at(missed)}
    for places in (sorted(left, reverse=True), sorted(left)):
        for place in places:
            if place in left and placed(cues, cues[place], left[place]):
                found.moved.append(place)
                del left[place]
    found.late = sorted(missed.keys() - set(found.moved))
    return found
