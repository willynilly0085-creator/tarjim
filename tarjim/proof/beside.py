"""The check's place in a job: after the translation, with the subtitles the maker drew on the video
read while the translation goes on, so a film waits for them once and not twice."""
from collections.abc import Callable

from tarjim.meanwhile import meanwhile
from tarjim.models import Cue
from tarjim.proof.run import Film, maker_lines, proof


def with_check(film: Film, cues: list[Cue], translate: Callable[[], list[Cue]],
               report: Callable[[str], None]) -> list[Cue]:
    if not film.long:
        return translate()
    with meanwhile(lambda: maker_lines(film, cues)) as maker:
        done = translate()
        report("checking")
        proof(film.job, done, maker())
    return done
