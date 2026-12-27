"""Who looks at the lines (2026-12-27). The engine that translates hears the film, so it judges
what is said and when. A second reader the person picks (translate.checker) reads the same lines at
the same time, for their meaning. On 25 minutes of a film the strongest ChatGPT model of a
subscription put right 112 lines against the maker's own subtitles, where the translating engine,
asked alone, put right 19; it hears nothing, so the times stay with the one that does."""
from functools import partial
from typing import NamedTuple

from tarjim import config
from tarjim.engines.subscription import PATIENCE, codex_offered
from tarjim.gemini_client import QuotaExhausted
from tarjim.job import PROGRESS
from tarjim.meanwhile import meanwhile
from tarjim.models import Cue
from tarjim.prefs.active import active
from tarjim.proof.ask import Answers, Material
from tarjim.proof.film import UNBUILT
from tarjim.proof.rounds import USUAL, Asking, Patience
from tarjim.translate.together import parts_at_once

TRANSLATOR = "translator"
AT_ONCE = 12  # a subscription's requests: a film of 1:48 was read in 100 s
WITH_ANOTHER = Patience(45_000)  # a part is heard in 10 to 40 s, and the other has the meaning
# A subscription answers a part in 30 to 60 s, but for one or two that take minutes: it is
# stopped and asked once more. Gemini's own program is slower (up to 190 s).
SECOND = Patience(final=(QuotaExhausted,))
SECONDS = {"codex": 75.0, "claude": 150.0, "antigravity": 240.0}


class Reader(NamedTuple):
    provider: str
    at_once: int
    patience: Patience = USUAL


def strongest(provider: str) -> dict[str, str]:
    """The model a second reader is asked with: ChatGPT's first in its own live list, whatever
    the person translates with; the others as the person picked them."""
    if provider != "codex":
        return {}
    offered = codex_offered()
    return {"codex_model": offered[0]} if offered else {}


def by_one(reader: Reader, cues: list[Cue], given: Material) -> Answers:
    from tarjim.engines.choice import asker

    try:
        asking = Asking(cues, given, partial(asker, reader.provider), reader.patience)
    except UNBUILT as error:
        return Answers(failures=[error])
    return asking.run(reader.at_once)


def by_translator(cues: list[Cue], given: Material, patience: Patience = USUAL) -> Answers:
    """The engine that translates; the next of the chain when it cannot answer at all."""
    from tarjim.engines.choice import tried

    found = Answers()
    for provider in tried("translate", active().translate.local_backup):
        found = by_one(Reader(provider, parts_at_once(provider), patience), cues, given)
        if found.seen:
            break
    return found


def by_second(provider: str, cues: list[Cue], given: Material) -> Answers:
    """Its progress is not the job's: the engine that hears tells how far the check is."""
    PROGRESS.set(lambda _done, _total: None)
    PATIENCE.set(SECONDS[provider])
    with config.using(strongest(provider)):
        found = by_one(Reader(provider, AT_ONCE, SECOND), cues, given)
    if not found.seen:
        why = found.failures[-1] if found.failures else "no answer"
        print(f"check: {provider} did not read the lines: {why}"[:300], flush=True)
    # it hears nothing: words it found no line for, where a line is up, are that line's
    found.missing = [one for one in found.missing
                     if not any(cue.start < one.end and cue.end > one.start for cue in cues)]
    return found


def joined(first: Answers, second: Answers, maker: bool) -> Answers:
    """Both readers' answers. Beside the maker's own words the second reader's correction is
    taken first; without them, that of the one who heard the line."""
    texts = {**first.texts, **second.texts} if maker else {**second.texts, **first.texts}
    unsure = {place: why for place, why in second.doubts.items() if place not in first.texts}
    more = [one for one in second.missing
            if not any(one.start < m.end and one.end > m.start for m in first.missing)]
    return Answers(first.seen | second.seen, texts, {**unsure, **first.doubts},
                   {**second.written, **first.written}, first.unsaid | second.unsaid,
                   [*first.missing, *more], [*second.failures, *first.failures],
                   first.listened | second.listened, first.differs | second.differs,
                   first.apart | second.apart)


def answers_for(cues: list[Cue], given: Material) -> Answers:
    second = active().translate.checker
    if second == TRANSLATOR:
        return by_translator(cues, given)
    with meanwhile(lambda: by_second(second, cues, given)) as read:
        first = by_translator(cues, given, WITH_ANOTHER)
        return joined(first, read(), bool(given.written))
