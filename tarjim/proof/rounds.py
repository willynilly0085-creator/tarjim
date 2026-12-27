"""The lines asked about, a few minutes in each request, and once more for those passed over."""
from collections.abc import Callable
from dataclasses import replace
from typing import Any

from tarjim.job import checkpoint
from tarjim.models import Cue
from tarjim.proof.ask import SCHEMA, Answers, Material, Part, prompt
from tarjim.translate.gemini import BAD_REPLY, FINAL, PAD, batches
from tarjim.translate.together import each

TURNS = 2
LONGEST_MS = 80_000  # a part is answered in 10 to 40 s; two kept 240 s held up a film (2026-12-27)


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
    def __init__(self, cues: list[Cue], given: Material, make: Callable[[], Any]) -> None:
        self.cues, self.given, self.make = cues, given, make
        first = make()
        self.most = int(getattr(first, "most_cues", 0) or 0)
        self.found = Answers(heard=bool(first.hears))

    def one(self, numbers: range) -> None:
        checkpoint()
        client, given = self.make(), self.given
        if hasattr(client, "longest_ms"):
            client.longest_ms = LONGEST_MS
        start = max(0.0, self.cues[numbers[0]].start - PAD)
        end = max(self.cues[place].end for place in numbers) + PAD
        near = [w for w in given.written if w.start < end and w.end > start]
        told = replace(given, brief=replace(given.brief, offset=start, hears=client.hears))
        sound = given.audio(start, end) if client.hears else None
        answer = client.ask(prompt(numbers, self.cues, told, near), sound, SCHEMA)
        items = answer if isinstance(answer, list) else []
        Part(numbers, near, start).take(items, self.found)

    def kept(self, numbers: range) -> None:
        """A part that fails leaves its lines unchecked; the others are still asked."""
        try:
            self.one(numbers)
        except BAD_REPLY as error:
            print(f"check: {len(numbers)} lines not answered: {error}"[:300], flush=True)
            self.found.failures.append(error)

    def run(self, at_once: int) -> Answers:
        for _turn in range(TURNS):
            left = [n for n in range(len(self.cues)) if n not in self.found.seen]
            if not left or any(isinstance(error, FINAL) for error in self.found.failures):
                break
            each(consecutive(left, self.cues, self.most), self.kept, at_once, "check")
        return self.found
