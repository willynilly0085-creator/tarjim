"""The video being checked, and whether it is long enough to be."""
from typing import NamedTuple

from tarjim import media
from tarjim.job import Job
from tarjim.translate.gemini import BAD_REPLY

UNBUILT = (*BAD_REPLY, OSError, ImportError)
MINUTE = 60.0


class Film(NamedTuple):
    job: Job
    duration: float
    spoken: str = ""  # the language heard

    @property
    def long(self) -> bool:
        """A short one is seen whole by whoever asked for it."""
        least = self.job.settings.translate.check_minutes
        return least > 0 and self.duration >= least * MINUTE


def to_check(job: Job) -> bool:
    """Asked by the server before the job begins, so its steps are counted right from the start."""
    try:
        return Film(job, media.probe(job.video).duration).long
    except UNBUILT:
        return False  # the job itself says what is wrong with the file
