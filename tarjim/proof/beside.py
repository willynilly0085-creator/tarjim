"""The check's place in a job: after the translation, with the subtitles the maker drew on the video
read, and its shouted and doubted lines heard again, while the translation goes on, so a film waits
for them once and not twice."""
from collections.abc import Callable

from tarjim.meanwhile import meanwhile
from tarjim.models import Cue
from tarjim.proof import ears
from tarjim.proof.film import Film
from tarjim.proof.maker import maker_lines
from tarjim.proof.run import Known, brief_of, proof


def with_check(film: Film, cues: list[Cue], translate: Callable[[], list[Cue]],
               report: Callable[[str], None]) -> list[Cue]:
    if not film.long:
        return translate()
    with (meanwhile(lambda: maker_lines(film, cues)) as maker,
          meanwhile(lambda: ears.early(film, cues, brief_of(film.job))) as heard):
        done = translate()
        report("checking")
        proof(film, done, Known(maker(), *heard()))
    return done
