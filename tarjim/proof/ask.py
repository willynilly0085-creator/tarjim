"""Every line put beside its sound, its second hearing and the maker's own subtitles, five minutes
at a time, by the engine that translates. It answers for each line by number; a line it passed over
is asked about once more (rounds.py), and one still passed over is said to be unchecked, never
taken for right."""
from dataclasses import dataclass, field
from typing import Any

from tarjim.models import Cue
from tarjim.proof import wording
from tarjim.proof.again import Again
from tarjim.proof.cast import Cast, people
from tarjim.proof.sheets import Written
from tarjim.quoted import inert
from tarjim.translate.clean import line_number
from tarjim.translate.gemini import AudioSlice
from tarjim.translate.prompt import DIALECTS, Brief, marked

MOST_DOUBT = 160  # characters
FLAGS = ("unsaid", "differs", "apart")


@dataclass
class Missing:
    """Words said that no line holds."""
    start: float
    end: float
    said: str
    text: str
    written: bool = False


@dataclass
class Answers:
    """By a line's place in the list."""
    seen: set[int] = field(default_factory=set)
    texts: dict[int, str] = field(default_factory=dict)
    doubts: dict[int, str] = field(default_factory=dict)
    written: dict[int, list[Written]] = field(default_factory=dict)
    unsaid: set[int] = field(default_factory=set)
    missing: list[Missing] = field(default_factory=list)
    failures: list[Exception] = field(default_factory=list)
    listened: set[int] = field(default_factory=set)  # seen by an engine that had their sound
    differs: set[int] = field(default_factory=set)  # the maker wrote something else
    apart: set[int] = field(default_factory=set)  # its two hearings say different words


@dataclass(frozen=True)
class Material:
    """What the lines are checked against."""
    written: list[Written]
    unsure: dict[int, list[str]]  # what the job itself doubts in a line (tarjim/doubts.py)
    audio: AudioSlice
    brief: Brief
    again: Again = field(default_factory=Again)
    cast: Cast = ()
    only: frozenset[int] | None = None  # the lines asked about; None: all of them


def listed(numbers: range, cues: list[Cue], given: Material, zero: float) -> str:
    rows = []
    for number, place in enumerate(numbers, start=1):
        cue, doubts = cues[place], given.unsure.get(place)
        flag = f" (unsure: {', '.join(doubts)})" if doubts else ""
        second = given.again.lines.get(place)
        twice = "" if second is None else f" | again: {inert(second) or 'no word'}"
        time = f"[{cue.start - zero:.1f}-{cue.end - zero:.1f}]"
        rows.append(f"{number} {time} "
                    f"{inert(marked(cue))}{twice} => {inert(cue.text) or '(no subtitle)'}{flag}")
    return "\n".join(rows)


def tagged(name: str, rows: list[str]) -> str:
    body = "\n".join(rows)
    return f"\n<{name}>\n{body}\n</{name}>" if rows else ""


def helps(numbers: range, cues: list[Cue], given: Material, near: list[Written]) -> dict[str, str]:
    """The parts of the request that are there only when there is something to say in them."""
    zero = given.brief.offset
    twice = any(place in given.again.lines for place in numbers)
    empty = any(not cues[place].text.strip() for place in numbers)
    makers = [f"{n} [{w.start - zero:.1f}-{w.end - zero:.1f}] {inert(w.text)}"
              for n, w in enumerate(near, start=1)]
    return {
        "again_told": wording.AGAIN_TOLD if twice else "",
        "again_rule": wording.AGAIN_RULE if twice else "",
        "cast_told": wording.CAST_TOLD if given.cast else "",
        "cast_rule": wording.CAST_RULE if given.cast else "",
        "cast": tagged("people", people(given.cast)),
        "written_told": wording.WRITTEN_TOLD if near else "",
        "written_rule": wording.WRITTEN_RULE if near else "",
        "written": tagged("maker", makers), "empty_rule": wording.EMPTY_RULE if empty else ""}


def prompt(numbers: range, cues: list[Cue], given: Material, near: list[Written]) -> str:
    from tarjim.translate.glossary import instructions

    brief = given.brief
    flagged = any(given.unsure.get(place) for place in numbers)
    style = f" ({DIALECTS[brief.dialect]})" if brief.arabic else ""
    return wording.TASK.format(
        language=brief.target.name + style, count=len(numbers),
        lines=listed(numbers, cues, given, brief.offset),
        have="You hear the sound they are for. " if brief.hears else "",
        unsure=', with "unsure" where the timing, the hearing or the meaning may be wrong'
               if flagged else "",
        hearing_doubt=", or the line is not said at its time" if brief.hears else "",
        unsaid_rule=wording.UNSAID_RULE if brief.hears else "",
        glossary=instructions(brief.glossary), **helps(numbers, cues, given, near))


def number_of(value: object) -> float | None:
    try:
        return float(str(value))
    except ValueError:
        return None


def said_of(item: dict[str, Any], key: str) -> str:
    value = item.get(key)
    return " ".join(value.split()) if isinstance(value, str) else ""


class Part:
    """One request's lines and what it answered of them."""

    def __init__(self, numbers: range, near: list[Written], zero: float) -> None:
        self.numbers, self.near, self.zero = numbers, near, zero
        # answered also of a video that carries no subtitles, as the form has the question
        self.flags = FLAGS if near else tuple(name for name in FLAGS if name != "differs")

    def take(self, items: list[Any], found: Answers) -> None:
        for item in items:
            if not isinstance(item, dict):
                continue
            number = line_number(item.get("id"))
            if number == 0:
                self.add(item, found)
            elif 1 <= number <= len(self.numbers):
                self.line(self.numbers[number - 1], item, found)

    def line(self, place: int, item: dict[str, Any], found: Answers) -> None:
        found.seen.add(place)
        if text := said_of(item, "text"):
            found.texts[place] = text
        if doubt := said_of(item, "doubt"):
            found.doubts[place] = doubt[:MOST_DOUBT]
        for name in self.flags:
            if item.get(name) is True:
                getattr(found, name).add(place)
        if same := self.lines_of(item):
            found.written[place] = same

    def lines_of(self, item: dict[str, Any]) -> list[Written]:
        numbers = item.get("written")
        wanted = {line_number(n) for n in numbers} if isinstance(numbers, list) else set()
        return [w for n, w in enumerate(self.near, start=1) if n in wanted]

    def add(self, item: dict[str, Any], found: Answers) -> None:
        start, end = number_of(item.get("start")), number_of(item.get("end"))
        text = said_of(item, "text")
        if start is None or end is None or end <= start or not text:
            return
        a, b = start + self.zero, end + self.zero
        written = any(w.start < b and w.end > a for w in self.near)
        found.missing.append(Missing(a, b, said_of(item, "said") or text, text, written))
