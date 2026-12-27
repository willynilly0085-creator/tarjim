"""The subtitles a video's maker drew on it, found and read: a help to compare with (ask.py)."""
from typing import NamedTuple

from tarjim.job import PROGRESS
from tarjim.models import Cue
from tarjim.proof import sheets, told, written
from tarjim.proof.film import UNBUILT, Film
from tarjim.proof.sheets import Written
from tarjim.proof.where import where
from tarjim.translate.together import parts_at_once


class Maker(NamedTuple):
    lines: list[Written]
    state: str = ""  # told.NONE or told.UNREAD; nothing when all of them were read


def maker_lines(film: Film, cues: list[Cue]) -> Maker:
    """The job says when there are none or not all could be read: the lines then have only the
    sound behind them. Read while the lines are translated, so its progress is not the job's."""
    PROGRESS.set(lambda _done, _total: None)
    video = film.job.video
    try:
        band = where(video, cues, film.duration)
        client = sheets.reader() if band else None
        if band is None or client is None:
            return Maker([], told.UNREAD if band else told.NONE)
        found = written.strips(video, band, film.duration)
        lines, lost = sheets.read(found, client, parts_at_once("gemini"))
    except UNBUILT as error:
        print(f"check: the maker's subtitles were not read: {error}"[:300], flush=True)
        return Maker([], told.UNREAD)
    print(f"check: {len(lines)} subtitle(s) by the maker on the picture", flush=True)
    return Maker(lines, told.UNREAD if lost else "" if lines else told.NONE)
