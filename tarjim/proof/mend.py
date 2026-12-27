"""What the check's answers change in the lines: a corrected subtitle, words no line held."""
from typing import Any

from tarjim.asr.sanity import plausible_line
from tarjim.findings import Findings
from tarjim.models import Cue, Word
from tarjim.proof.ask import Answers, Missing
from tarjim.proof.sheets import Written
from tarjim.translate.clean import map_results
from tarjim.translate.prompt import Brief
from tarjim.translate.slots import SEPARATOR, accepted

SHORTEST = 0.4  # seconds a line added for missed words needs
NUMBERED = ("in_source", "sounds", "over_budget")  # lists of lines by number (findings.py)


def correct(cues: list[Cue], found: Answers, brief: Brief) -> set[int]:
    """The corrected subtitles, each kept only when it fits its line's speakers."""
    items: list[Any] = [{"id": place + 1, "text": text} for place, text in found.texts.items()]
    done = set()
    for number, text in map_results(items, len(cues), brief.arabic, brief.manner).items():
        cue = cues[number - 1]
        kept = accepted(cue, text)
        same_parts = kept.count(SEPARATOR) == cue.text.count(SEPARATOR)
        if kept and same_parts and kept != cue.text:
            cue.text = kept
            done.add(number - 1)
    return done


def held(missing: Missing, cues: list[Cue], left: list[tuple[float, float]]) -> bool:
    """Whether words no line holds may be shown: nothing else is up then, they can be said in
    that time, and someone besides this one answer knows of them: the maker wrote them, or the
    job itself had found speech there with no words."""
    start, end = missing.start, missing.end
    free = not any(cue.start < end and cue.end > start for cue in cues)
    known = missing.written or any(a < end and b > start for a, b in left)
    return free and known and end - start >= SHORTEST and plausible_line(start, end, missing.said)


def add(missing: Missing, cues: list[Cue]) -> None:
    word = Word(missing.said, missing.start, missing.end, source="heard")
    cues.append(Cue(missing.start, missing.end, [word], missing.text))


def fill(missing: list[Missing], cues: list[Cue],
         left: list[tuple[float, float]]) -> tuple[int, list[Missing]]:
    """How many were given a line, and those that were not."""
    unsure = []
    for one in missing:
        if held(one, cues, left):
            add(one, cues)
        else:
            unsure.append(one)
    return len(missing) - len(unsure), unsure


def made_up(cues: list[Cue], found: Answers, written: list[Written],
            again: dict[int, str]) -> set[int]:
    """The lines nobody says: the engine heard none of their words, and a second witness has
    nothing at their time either: the maker, who wrote down what is said, or the line's second
    hearing. With no such witness a line is only doubted."""
    return {place for place in found.unsaid if place not in found.written
            and (written or again.get(place) == "")
            and not any(w.start < cues[place].end and w.end > cues[place].start for w in written)}


def ordered(cues: list[Cue], found: Findings, mended: set[int], false: set[int]) -> None:
    """In the order of time, the lists of numbered lines following their lines; a line that was
    left as it was said and is now translated leaves its list, and a line nobody says goes."""
    kept = {name: {id(cues[n - 1]) for n in getattr(found, name)} for name in NUMBERED}
    for name in ("in_source", "sounds"):
        kept[name] -= {id(cues[place]) for place in mended}
    gone = {id(cues[place]) for place in false}
    cues[:] = sorted((cue for cue in cues if id(cue) not in gone),
                     key=lambda cue: (cue.start, cue.end))
    for name, lines in kept.items():
        setattr(found, name, [n for n, cue in enumerate(cues, start=1) if id(cue) in lines])
