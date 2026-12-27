"""When the lines are heard a second time in a job (again.py says how).

The silences, the shouted lines and those doubted for their hearing or time are heard while the
video is translated, so they cost it little time, and those that may hold a name again once the
names are known; and a line that the maker's own subtitle contradicts once more, before it is
settled or listed (the owner, 2026-12-27: "do not choose in silence: hear the line again, and
write it to me if the doubt stays"). Only for a person whose videos Gemini hears already: no other
engine hears."""
from collections.abc import Iterable
from dataclasses import replace
from functools import partial

from tarjim import media
from tarjim.job import PROGRESS
from tarjim.models import Cue
from tarjim.proof import cast, sheets
from tarjim.proof.again import (
    Again,
    Ear,
    Piece,
    doubted,
    listen,
    of_line,
    open_to_names,
    silences,
    wanted,
)
from tarjim.proof.cast import Cast
from tarjim.proof.film import Film
from tarjim.translate.prompt import Brief
from tarjim.translate.together import parts_at_once

OR = " / "
EDGE = 0.4  # seconds around words in no line
FEW = 20  # pieces, with a key whose daily limit the rest of the job needs


def ear_for(film: Film) -> Ear | None:
    try:
        if sheets.reader() is None:
            return None
    except sheets.FAILED:
        return None
    audio = partial(media.audio_bytes, film.job.video)
    return Ear(sheets.reader, audio, film.spoken, parts_at_once("gemini"))


def early(film: Film, cues: list[Cue], brief: Brief) -> tuple[Again, Cast]:
    """All that can be heard before there is a translation: the lines again and the silences, who
    is in the video by both hearings, then what may be a name, with the names known."""
    PROGRESS.set(lambda _done, _total: None)
    ear = ear_for(film)
    if ear is None:
        return Again(), ()
    found = blind(ear, film, cues)
    people = cast.of(cast.engine, cues, found, brief)
    if known := cast.names(people):
        knowing = replace(ear, names=known)
        more(knowing, cues, [n for n, cue in enumerate(cues)
                             if open_to_names(cue, found.lines.get(n), known)], found)
        calls(knowing, found)
    return found, people


def blind(ear: Ear, film: Film, cues: list[Cue]) -> Again:
    """By an ear that is told nothing of what the first one wrote."""
    found = Again()
    sure = doubted(cues)
    places = sorted((n for n, cue in enumerate(cues) if n in sure or wanted(cue, ())),
                    key=lambda n: n not in sure)
    pieces = [of_line(cues, n) for n in places] + silences(cues, film.duration)
    listen(ear, pieces if ear.at_once > 1 else pieces[:FEW], found)
    print(f"check: {len(found.lines)} line(s) heard again, words in {len(found.between)} "
          "place(s) between lines", flush=True)
    return found


def more(ear: Ear | None, cues: list[Cue], places: Iterable[int], found: Again) -> set[int]:
    """These lines heard once more, beside what was written of them before."""
    fresh, wanted_ = Again(), [of_line(cues, place) for place in places]
    if ear is not None:
        listen(ear, wanted_ if ear.at_once > 1 else wanted_[:FEW], fresh)
    for place, said in fresh.lines.items():
        found.lines[place] = beside(found.lines.get(place), said)
    return set(fresh.lines)


def beside(before: str | None, said: str) -> str:
    known = (before or "").split(OR)
    return said if not before else before if not said or said in known else before + OR + said


def calls(ear: Ear | None, found: Again) -> None:
    """The words in no line heard once more, with the names known: "hey" may be one of them."""
    heard = there(ear, {n: (one.start - EDGE, one.end + EDGE)
                        for n, one in enumerate(found.between)})
    found.between = [one._replace(said=beside(one.said, heard.get(n, "")))
                     for n, one in enumerate(found.between)]


def there(ear: Ear | None, spans: dict[int, tuple[float, float]]) -> dict[int, str]:
    """What is said at these times."""
    found = Again()
    if ear is not None:
        listen(ear, [Piece(max(0.0, a), b, place) for place, (a, b) in spans.items()], found)
    return found.lines
