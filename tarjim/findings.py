"""What a job knows is not right once it is done, kept so the person sees it.

Before 2026-11-08 the app showed plain success when speech was left with no words, when a line
came back from no translation engine, or when the words were found far from where they were
timed: only the command line printed the checks, and the log the rest. Each step now writes what
it found here, and the server keeps it on the job (server/engine.py) for the page to show.
"""
import json
from contextvars import ContextVar
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from tarjim import guards
from tarjim.doubts import Doubts
from tarjim.models import Cue
from tarjim.proof.told import NONE, UNREAD, Checked
from tarjim.qa import Issue

Span = tuple[float, float]
Note = dict[str, Any]

# Below this share of words found where they are timed the subtitles may not follow the voice
# (listen/settle.py measured 0.56 and more on heated debates whose timing was right).
IN_SYNC = 0.5
READABILITY = ("reading_speed", "line_length", "too_many_lines")
CHECKED_TIMES = 20  # of the lines a check left in doubt; all of them are in its file
SHOWN_TIMES = 5  # where the first few are; the count says how many there are
TIMING = "timing.json"  # the timing check of the transcript kept beside it


@dataclass
class Findings:
    left: list[Span] = field(default_factory=list)  # speech that still has no words
    agreement: float | None = None  # share of words found where they are timed; None: unchecked
    in_source: list[int] = field(default_factory=list)  # lines no engine translated: shown as said
    sounds: list[int] = field(default_factory=list)  # lines left empty as only a sound (Mm, Uh)
    over_budget: list[int] = field(default_factory=list)  # longer than their time allows
    stopped: Exception | None = None  # why an engine stopped, when lines were left as said
    # speech no listener heard and that is not asked about again (2026-11-08: it was not listed,
    # and a transcript kept with it showed plain success on every later run)
    given_up: list[Span] = field(default_factory=list)
    # stretches not asked about again because the job's budget was used (listen/budget.py,
    # 2026-11-08); they are in `left` too, and asked on the next run
    refused: list[Span] = field(default_factory=list)
    # how often each layer that makes up for another fired in this job (tarjim/guards.py,
    # 2026-11-08): evidence for the bench, never shown on the page
    guards: dict[str, int] = field(default_factory=dict)
    # the lines the job is not sure of, in hearing, meaning and timing (tarjim/doubts.py,
    # 2026-11-14); None: not asked (the command line's own checks, a job before them)
    doubts: Doubts | None = None
    # the model picked for the chosen engine, and what translated lines in its place, as the
    # page names them (translate/answered.py, 2026-11-19: only the log said so)
    checked: Checked | None = None  # a long video's lines, each checked (proof/, 2026-12-27)
    picked: str = ""
    in_place: list[str] = field(default_factory=list)

    def heard(self, left: tuple[Span, ...], agreement: float | None,
              given_up: tuple[Span, ...] = ()) -> None:
        self.left, self.agreement, self.given_up = list(left), agreement, list(given_up)

    def notes(self, cues: list[Cue], issues: list[Issue]) -> list[Note]:
        """What the page lists under the finished job; a problem says the job is done with
        notes, a readability warning alone does not."""
        def at(numbers: list[int]) -> list[float]:
            return starts(cues, numbers)

        def kind(name: str) -> list[int]:
            return [issue.number for issue in issues if issue.kind == name]

        sounds = set(self.sounds)  # left empty on purpose; the check counts them untranslated
        readable = [*self.over_budget, *(i.number for i in issues if i.kind in READABILITY)]
        left = sorted(start for start, _end in [*self.left, *self.given_up])
        rows = [note("speech_left", left),
                note("in_source", at(self.in_source)), *self.stop(),
                note("untranslated", at([n for n in kind("untranslated") if n not in sounds])),
                note("overlap", at(kind("overlap"))),
                note("readability", at(readable), problem=False),
                note("sounds", at(self.sounds), problem=False),
                note("budget_used", [start for start, _end in self.refused], problem=False),
                *self.timing(), *self.doubted(cues), *self.swapped()]
        return [row for row in rows if row["count"]]

    def doubted(self, cues: list[Cue]) -> list[Note]:
        """The lines to look at (tarjim/doubts.py), listed quietly: how often a listed line is
        really wrong is not measured yet. A line left as it was said is already listed; a job
        in which nobody could be asked about any line's hearing says so."""
        found = self.doubts
        if self.checked is not None:  # each of these was looked at, and what is left is listed
            return checked_notes(self.checked)
        if found is None:
            return []
        said = set(self.in_source)
        nobody = 1 if found.lines and found.unheard == found.lines else 0
        return [note("hearing_doubt", starts(cues, list(found.hearing)), problem=False),
                {"kind": "hearing_unchecked", "problem": False, "count": nobody, "at": []},
                note("meaning_doubt", starts(cues, [n for n in found.meaning if n not in said]),
                     problem=False),
                note("timing_doubt", starts(cues, list(found.timing)), problem=False)]

    def swapped(self) -> list[Note]:
        """Said quietly: the subtitles are not wrong for it, but the person believed the model
        they picked had written them."""
        if not self.in_place:
            return []
        return [{"kind": "other_model", "problem": False, "count": 1, "at": [],
                 "picked": self.picked, "used": list(self.in_place)}]

    def stop(self) -> list[Note]:
        """Why lines are shown as said: a used-up quota or a timed-out subscription said in the
        person's words (2026-11-08), where before the job looked done with no reason given."""
        if self.stopped is None or not self.in_source:
            return []
        from tarjim.server.evidence import evidence
        from tarjim.server.reasons import classify

        return [{"kind": "engine_stopped", "problem": True, "count": 1, "at": [],
                 "reason": classify(self.stopped), "detail": evidence(str(self.stopped))}]

    def remember(self, cache: Path) -> None:
        """Kept with the transcript, so a re-run from it still shows the timing check and the
        speech given up."""
        kept = {"agreement": self.agreement, "given_up": self.given_up}
        (cache / TIMING).write_text(json.dumps(kept), encoding="utf-8")

    def recall(self, cache: Path) -> None:
        """The check of a kept transcript; one kept before 2026-11-08 has none: unchecked."""
        kept = cache / TIMING
        if kept.exists():
            data = json.loads(kept.read_text(encoding="utf-8"))
            self.agreement = data.get("agreement")
            self.given_up = [(float(a), float(b)) for a, b in data.get("given_up") or []]

    def guarded(self) -> None:
        """The guards' counts kept here and said once in the log, in one line."""
        self.guards = guards.counts()
        print(guards.said(self.guards), flush=True)

    def timing(self) -> list[Note]:
        if self.agreement is None or self.agreement >= IN_SYNC:
            return []
        return [{"kind": "timing", "problem": True, "count": 1, "at": [],
                 "share": round(self.agreement * 100)}]


def starts(cues: list[Cue], numbers: list[int]) -> list[float]:
    """When each numbered line (from 1) comes up, in order, once each."""
    return [cues[n - 1].start for n in sorted(set(numbers)) if 0 < n <= len(cues)]


def note(kind: str, at: list[float], problem: bool = True, shown: int = SHOWN_TIMES) -> Note:
    return {"kind": kind, "problem": problem, "count": len(at),
            "at": [round(time, 1) for time in at[:shown]]}


def checked_notes(checked: Checked) -> list[Note]:
    """What the check of a long video put right, and what the person has to look at."""
    def said(kind: str, count: int) -> Note:
        return {"kind": kind, "problem": False, "count": count, "at": []}

    return [said("check_fixed", checked.corrected),
            note("check_doubt", sorted(one.at for one in checked.doubts), shown=CHECKED_TIMES),
            note("check_unseen", checked.unseen),
            said("check_unread", int(checked.maker == UNREAD)),
            said("check_no_maker", int(checked.maker == NONE))]


FINDINGS: ContextVar[Findings | None] = ContextVar("findings", default=None)


def collecting() -> Findings:
    """A fresh record for the job this thread runs, and counts of nothing (tarjim/guards.py)."""
    guards.reset()
    found = Findings()
    FINDINGS.set(found)
    return found


def findings() -> Findings:
    """The running job's record, or a throwaway when nobody keeps one (the command line)."""
    return FINDINGS.get() or Findings()
