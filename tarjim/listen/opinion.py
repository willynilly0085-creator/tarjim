"""The words this computer heard count only when they are in the language the clip was heard in.

On 2026-11-08 a Somali army chant came out twice over and twenty seconds early. The listener on
this computer (Qwen3-ASR) knows about thirty languages, and Somali is not one of them: it took the
chant for Arabic and wrote Arabic-looking words that mean nothing. Their times then moved the
cloud listener's lines, the coverage check took them for speech the cloud listener had missed and
put 142 of them in, and the timing that came out was spread evenly over the whole clip. Words in
another language than the one heard are not a second opinion on what was said, so none of them
are used: the aligner times the cloud listener's own lines on the sound alone, as it always can.

Words in the right language can still be heard at the wrong times: since 2026-11-08 they are used
only where the sound confirms them (sounded, asr/confirm.py). Since 2026-11-09 the passes are
judged by all their text (backing), and a fill takes the words kept ones hold in place (held).
"""
from itertools import pairwise
from typing import TYPE_CHECKING, Any

from tarjim import guards
from tarjim.models import Word
from tarjim.translate.glossary import language_code

if TYPE_CHECKING:
    from tarjim.asr.confirm import Kept

# seconds at most between two kept words that hold the words between them in place: those words
# were said in that time, so none is further off. The drift the anchor leaves to the aligner
# (asr/anchor.DRIFT) and the 0.5 s a line's times are rough (coverage.EDGE). On the bench the
# right ones lay up to 2.3 s apart; on the Arabic dialogue 126 words between kept ones far apart
# were timed up to 31 s off, filling the time between evenly (2026-11-09).
SPAN = 2.5


def named(languages: str) -> set[str]:
    """Each language of a listener's answer ("English,Arabic"), as one comparable name."""
    return {language_code(part) for part in languages.split(",") if part.strip()}


def agreeing(words: list[Word], local: str, heard: str) -> list[Word]:
    """The local words when their language is the heard one (or either is unknown), else none."""
    if not words or not named(local) or not named(heard) or named(local) & named(heard):
        return words
    print(f"timing: the listener on this computer heard {local}, not {heard}; "
          f"its {len(words)} words are not used", flush=True)
    return []


def sounded(words: list[Word], wav: Any, language: str = "") -> list[Word]:
    """The local words the sound confirms where they are timed (asr/confirm.py, 2026-11-08), read
    from the letters the aligner hears in the whole clip once for timing anyway; what is left out
    is said once in the log and counted."""
    if not words:
        return words
    from tarjim.asr.align import shared_aligner
    from tarjim.asr.confirm import confirmed, unchecked
    from tarjim.asr.numbers import aloud
    from tarjim.memory import heavy

    with heavy():
        engine = shared_aligner()
        emitter = getattr(engine, "emitter", None)  # a stand-in aligner has no ears
        letters = None if emitter is None else emitter.emissions(wav)
    kept = unchecked(words) if letters is None else confirmed(
        letters, words, aloud(engine.tokens, language))
    told(kept)
    return kept.words


def doubted(words: list[Word], kept: list[Word]) -> list[tuple[float, float]]:
    """Where the local words left out were timed: speech the local listener heard, timed off, so
    a stretch near them is not one it heard nothing in (listen/coverage.heard_nothing,
    2026-11-08)."""
    used = set(kept)
    return [(w.start, w.end) for w in words if w not in used]


def backing(words: list[Word], kept: list[Word]) -> list[Word]:
    """The local words that judge which pass the audio backs most (listen/recover.best_heard),
    by their text in order, wherever they were timed: all of them once the sound confirmed any
    (2026-11-09). Judged by the confirmed ones alone, a pass's lines that only words timed off
    say counted as made up: the Arabic news read's last 12 s, heard by one pass of three, lost to
    the vote that dropped them. When the sound confirmed none, none is trusted for its text
    either (a script the aligner barely reads, or the wrong letters)."""
    return words if kept else []


def held(words: list[Word], kept: list[Word]) -> list[Word]:
    """The kept words, with each stretch of left-out ones that kept words either side hold in
    place: the listener says its words in order, so those were said between the two, when the
    two are at most SPAN apart (2026-11-09). What fills speech the cloud listener left out
    (listen/coverage.gaps): with the kept words alone a fill had holes, a run under the clip's
    bar or a word with no length (the bench's long clips, 13 to 21 words missing)."""
    ordered, used = sorted(words, key=lambda w: w.start), set(kept)
    marks = [k for k, w in enumerate(ordered) if w in used]
    out = [ordered[k] for k in marks[:1]]
    for low, high in pairwise(marks):
        between = ordered[low + 1:high]
        out.extend([*between, ordered[high]] if pinned(ordered[low], between, ordered[high])
                   else [ordered[high]])
    return out


def pinned(before: Word, between: list[Word], after: Word) -> bool:
    """Whether the kept words around a stretch are close enough to hold it (none: nothing to)."""
    return not between or after.start - before.end <= SPAN


def told(kept: "Kept") -> None:
    guards.fired("opinion.no_length", kept.no_length)
    guards.fired("opinion.not_found", kept.not_found)
    guards.fired("opinion.stretch", kept.stretch)
    guards.fired("opinion.unused", kept.unused)
    print(said(kept), flush=True)


def said(kept: "Kept") -> str:
    heard = f"timing: of the {kept.heard} words the listener on this computer heard"
    if not kept.checked:
        return (f"{heard}, {len(kept.words)} are used unchecked (no letters to look for in the "
                f"sound); {kept.no_length} with no length that can be said are left out")
    if kept.unused:
        return (f"{heard}, none is used: hardly any was heard where it is timed "
                f"({kept.no_length} with no length that can be said)")
    return (f"{heard}, {len(kept.words)} are used where the sound confirms them; left out: "
            f"{kept.no_length} with no length that can be said, {kept.not_found} not heard where "
            f"they are timed, {kept.stretch} in stretches mostly not heard where timed")
