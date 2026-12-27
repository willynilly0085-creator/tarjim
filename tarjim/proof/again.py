"""Lines heard a second time, each on its own (the owner, 2026-12-27: "the lines with shouting,
names or doubt: hear them again alone, and when the two hearings differ, list them").

A long piece is heard with everything around it, and a shouted name in it was taken for a word like
it: 立って！来る！ ("get up! he's coming!") came out as a name and "please". Heard alone, by an ear
that is not told what the first one wrote, such a line is a second witness. The silences between
lines are heard too: a name shouted in one was in no line at all."""
from collections.abc import Callable
from dataclasses import dataclass, field
from difflib import SequenceMatcher
from math import ceil
from typing import Any, NamedTuple

from tarjim.japanese import is_japanese, katakana
from tarjim.job import checkpoint
from tarjim.models import Cue, Word
from tarjim.translate.gemini import BAD_REPLY, AudioSlice
from tarjim.translate.together import each

BEFORE, AFTER = 1.0, 0.8  # seconds heard around a line, never into its neighbours
TIGHT = 0.15
QUIET = 1.2  # seconds between two lines worth hearing
LONGEST = 30.0  # seconds of one piece
OWN = 0.3  # seconds from the lines on both sides: nearer, it is the edge of one of them
AT_ONCE = 3  # times the parts asked together: a piece is a few seconds of sound
WAIT_MS = 12_000  # most are answered in 5 s; the last few held up a clip for half a minute
SAME = 0.6  # of their letters, for two hearings to say the same
NEAR = 2.0  # seconds: the same words just before a line are its own beginning
SEEN, GAP = 0.9, 0.08  # seconds a line of one word stays up, and before the next one
CALLED = "!！"
CALL = 5  # letters, as they are said: "hey" for a name
SCHEMA = {"type": "array", "items": {"type": "object", "properties": {
    "start": {"type": "number"}, "end": {"type": "number"}, "said": {"type": "string"}},
    "required": ["start", "end", "said"]}}
TASK = """Listen to this short piece of a video ({seconds:.1f} seconds){language}. Write every \
word that is really said in it, exactly as said and in its own language, each sentence with its \
start and end in seconds from the start of the piece. A shout, a name called out or a single word \
counts. Leave out cries with no word in them, breaths, music and effects. Never guess and never \
complete: when no word is said, return an empty list.{names} Return JSON only."""
# Told only once the names are known, and never to the ear that hears a line for the second time:
# what it wrote is worth something because nobody told it what to expect.
NAMES = """ These names are called out in the video, and a short shout may be one of them: \
{names}. Write one only where you hear it."""


class Heard(NamedTuple):
    start: float
    end: float
    said: str


@dataclass
class Again:
    lines: dict[int, str] = field(default_factory=dict)  # by a line's place; "": no word heard
    between: list[Heard] = field(default_factory=list)  # words in no line


class Piece(NamedTuple):
    start: float
    end: float
    place: int | None  # the line it is for; None: a silence between lines


@dataclass(frozen=True)
class Ear:
    make: Callable[[], Any]  # an engine that hears
    audio: AudioSlice
    language: str
    at_once: int
    names: tuple[str, ...] = ()


def sounds(text: str) -> str:
    """Its letters as they are said, so two ways of writing the same words are the same."""
    said = katakana(text) if is_japanese(text, "") else text
    return "".join(c for c in said.casefold() if c.isalnum() and c != "ー")


def same(one: str, other: str, names: tuple[str, ...] = ()) -> bool:
    """Whether two hearings say the same: most of their letters, and each name in both."""
    a, b = sounds(one), sounds(other)
    if any((name in a) != (name in b) for name in map(sounds, names) if name):
        return False
    return a == b or SequenceMatcher(None, a, b, autojunk=False).ratio() >= SAME


def wanted(cue: Cue, names: tuple[str, ...]) -> bool:
    """Shouted, or holding a name."""
    return any(mark in cue.source for mark in (*CALLED, *names))


def open_to_names(cue: Cue, second: str | None, names: tuple[str, ...]) -> bool:
    """A line that may hold a name nobody wrote: its hearings differ, or it is a word or two."""
    return wanted(cue, names) and (second is None or not same(cue.source, second, names)
                                   or len(sounds(cue.source)) <= CALL)


def doubted(cues: list[Cue]) -> set[int]:
    """The lines whose words or time the job itself is not sure of (tarjim/doubts.py)."""
    from tarjim.doubts import found

    doubts = found(cues, ())
    return {n - 1 for n in (*doubts.hearing, *doubts.timing)}


def of_line(cues: list[Cue], place: int) -> Piece:
    cue = cues[place]
    before = cues[place - 1].end if place else 0.0
    after = cues[place + 1].start if place + 1 < len(cues) else cue.end + AFTER
    start = max(cue.start - BEFORE, min(before, cue.start - TIGHT), 0.0)
    return Piece(start, min(cue.end + AFTER, max(after, cue.end + TIGHT), start + LONGEST), place)


def silences(cues: list[Cue], duration: float) -> list[Piece]:
    ends = [0.0, *(cue.end for cue in cues)]
    pieces = []
    for start, end in zip(ends, [*(cue.start for cue in cues), duration], strict=True):
        parts = ceil((end - start) / LONGEST) if end - start >= QUIET else 0
        pieces += [Piece(start + n * LONGEST, min(end, start + (n + 1) * LONGEST), None)
                   for n in range(parts)]
    return pieces


def heard(ear: Ear, piece: Piece) -> list[Heard]:
    client = ear.make()
    if hasattr(client, "longest_ms"):
        client.longest_ms = WAIT_MS
    task = TASK.format(seconds=piece.end - piece.start,
                       language=f", mostly in {ear.language}" if ear.language else "",
                       names=NAMES.format(names="، ".join(ear.names)) if ear.names else "")
    rows = client.ask(task, ear.audio(piece.start, piece.end), SCHEMA)
    found = [Heard(piece.start + float(row["start"]), piece.start + float(row["end"]),
                   " ".join(str(row["said"]).split())) for row in rows]
    return [one for one in found if sounds(one.said)]


def kept(ear: Ear, piece: Piece, found: Again) -> None:
    """A piece nobody answers for leaves its line with the one hearing it had."""
    checkpoint()
    for _turn in range(2):
        try:
            words = heard(ear, piece)
        except (*BAD_REPLY, KeyError, TypeError):
            continue
        if piece.place is None:
            found.between += [w for w in words if w.start >= piece.start + OWN
                              and w.end <= piece.end - OWN]
        else:
            found.lines[piece.place] = " ".join(w.said for w in words)
        return


def listen(ear: Ear, pieces: list[Piece], found: Again) -> None:
    each(pieces, lambda piece: kept(ear, piece, found), ear.at_once * AT_ONCE, "heard again")
    found.between.sort()


def given_lines(cues: list[Cue], found: Again) -> list[Cue]:
    """The words in no line as lines with no subtitle, for the check to give them one: asked for
    in any other way, the engine passed them over (2026-12-28). Added at the end of the list."""
    new = []
    for one in found.between:
        after = min((c.start for c in cues if c.start >= one.end), default=one.start + SEEN)
        end = max(one.end, min(after - GAP, one.start + SEEN))
        new.append(Cue(one.start, end, [Word(one.said, one.start, one.end, source="heard")]))
    cues += new
    return new


def begun_early(cues: list[Cue], found: Again) -> int:
    """A line whose own first words were heard just before it comes up with them."""
    moved = 0
    for one in list(found.between):
        cue = next((c for c in cues if one.end <= c.start <= one.end + NEAR), None)
        if cue and sounds(cue.source).startswith(sounds(one.said)):
            cue.start = one.start
            found.between.remove(one)
            moved += 1
    return moved
