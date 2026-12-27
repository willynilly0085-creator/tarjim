"""The lines asked about, a few minutes in each request, and once more for those passed over."""
from collections.abc import Callable
from dataclasses import replace
from typing import Any, NamedTuple

from tarjim.job import checkpoint
from tarjim.models import Cue
from tarjim.proof.ask import Answers, Material, Part, prompt
from tarjim.proof.wording import SCHEMA
from tarjim.translate.gemini import BAD_REPLY, FINAL, PAD, batches
from tarjim.translate.together import each

TURNS = 2
# Lines in one request, where several go at once: with two hearings and the characters to weigh, 58
# lines took the strongest ChatGPT model over 75 s and Gemini over 44, past what either is waited
# for (2026-12-27).
A_PART = 25
SMALL_MS = 30_000  # as many lines as A_PART are answered in 4 to 14 s, or not at all (2026-12-28)
LONGEST_MS = 80_000  # a part of five minutes takes 10 to 40 s; two kept 240 s held up a film


class Patience(NamedTuple):
    """How long a part is waited for, and which failures end the asking."""
    longest: int = LONGEST_MS  # milliseconds, for an engine asked over the network
    final: tuple[type[Exception], ...] = FINAL


USUAL = Patience()


def consecutive(places: list[int], cues: list[Cue], most: int) -> list[range]:
    """The lines asked about in one request: neighbours, up to five minutes."""
    where = {id(cues[place]): place for place in places}
    parts: list[range] = []
    for batch in batches([cues[place] for place in places], most=most):
        numbers = [where[id(cue)] for cue in batch]
        first = 0
        for n in range(1, len(numbers) + 1):
            if n == len(numbers) or numbers[n] != numbers[n - 1] + 1:
                parts.append(range(numbers[first], numbers[n - 1] + 1))
                first = n
    return parts


class Asking:
    def __init__(self, cues: list[Cue], given: Material, make: Callable[[], Any],
                 patience: Patience = USUAL) -> None:
        self.cues, self.given, self.make, self.patience = cues, given, make, patience
        first = make()
        self.most = int(getattr(first, "most_cues", 0) or 0)
        self.found = Answers()
        self.places = list(range(len(cues)) if given.only is None else sorted(given.only))

    def one(self, numbers: range) -> None:
        checkpoint()
        client, given = self.make(), self.given
        if hasattr(client, "longest_ms"):
            most = SMALL_MS if len(numbers) <= A_PART else LONGEST_MS
            client.longest_ms = min(self.patience.longest, most)
        start = max(0.0, self.cues[numbers[0]].start - PAD)
        end = max(self.cues[place].end for place in numbers) + PAD
        near = [w for w in given.written if w.start < end and w.end > start]
        told = replace(given, brief=replace(given.brief, offset=start, hears=client.hears))
        sound = given.audio(start, end) if client.hears else None
        answer = client.ask(prompt(numbers, self.cues, told, near), sound, SCHEMA)
        items = answer if isinstance(answer, list) else []
        part = Part(numbers, near, start)
        part.take(items, self.found)
        if client.hears:
            self.found.listened |= self.found.seen & set(numbers)

    def kept(self, numbers: range) -> None:
        """A part that fails leaves its lines unchecked; the others are still asked."""
        try:
            self.one(numbers)
        except BAD_REPLY as error:
            print(f"check: {len(numbers)} lines not answered: {error}"[:300], flush=True)
            self.found.failures.append(error)

    def run(self, at_once: int) -> Answers:
        for _turn in range(TURNS):
            left = [n for n in self.places if n not in self.found.seen]
            over = any(isinstance(e, self.patience.final) for e in self.found.failures)
            if not left or over:
                break
            most = min(self.most or A_PART, A_PART) if at_once > 1 else self.most
            each(consecutive(left, self.cues, most), self.kept, at_once, "check")
        return self.found
