"""The text in the picture, found and translated beside the subtitles' translation, and drawn with
them. Never fails the job: without an engine that sees, or when anything goes wrong, the video has
its subtitles alone. Where nothing is said, what is written is translated in full (alone.py)."""
from collections.abc import Callable, Sequence
from concurrent.futures import ThreadPoolExecutor
from contextvars import copy_context
from dataclasses import replace
from pathlib import Path
from typing import Any

from tarjim import media
from tarjim.job import Job, checkpoint
from tarjim.meanwhile import meanwhile
from tarjim.models import Cue
from tarjim.prefs.active import active
from tarjim.proof.run import brief_of
from tarjim.proof.sheets import reader
from tarjim.render.mark import Mark
from tarjim.signs import alone
from tarjim.signs.draw import with_signs
from tarjim.signs.find import Sign, written
from tarjim.signs.place import Pen, corner, drawn_already
from tarjim.signs.say import translated
from tarjim.signs.spans import SHORTEST, WRITING, Room, cards, clear_of
from tarjim.signs.tiles import CLOSE, sheets_of
from tarjim.signs.when import LONGEST, MOST_SCENES, Scene, scenes, timed
from tarjim.translate.prompt import Brief

AT_ONCE = 6
MINUTE = 60.0
WHOLE = (180.0, 60)  # seconds and shots a caption is followed over where nothing is said
Found = Sequence[tuple[Sign, list[Scene]]]


def looked_at(video: Path, sign: Sign, client: Any,
              most: tuple[float, int] = (LONGEST, MOST_SCENES)) -> tuple[Sign, list[Scene]] | None:
    """With its exact time and what its translation must not cover; nothing when that could not
    be told, as a card over a face is worse than none."""
    checkpoint()
    try:
        exact = timed(video, sign, client, most[0])
        return exact, scenes(video, exact, client, most[1])
    except (RuntimeError, ValueError, LookupError, TypeError, OSError) as error:
        print(f"signs: the one at {sign.start:.0f} s left out: {type(error).__name__}", flush=True)
        return None


def wanted(job: Job, info: media.VideoInfo, silent: bool = False) -> bool:
    """Unless a person put it off; and on a short clip, whose answer is awaited, only where
    nothing is said: there is nothing else to translate."""
    look = job.settings.look
    if silent:
        return look.picture_text and info.has_picture
    return (look.picture_text and info.has_picture and bool(job.burn or active().output.keep_ass)
            and info.duration >= look.picture_text_minutes * MINUTE)


def begun(job: Job, info: media.VideoInfo, cues: Sequence[Cue]) -> Found:
    """What a job shows of it; nothing, and why, when it could not be looked for."""
    if not wanted(job, info, not cues):
        return []
    try:
        return signs_of(job, info, cues, brief_of(job))
    except (RuntimeError, ValueError, LookupError, TypeError, OSError) as error:
        print(f"signs: the picture's text was not translated: {error}"[:300], flush=True)
        return []


def beside(job: Job, info: media.VideoInfo, cues: list[Cue],
           work: Callable[[], list[Cue]]) -> tuple[list[Cue], Found]:
    """The subtitles made, with the picture's text looked for meanwhile."""
    heard = [replace(cue) for cue in cues]
    with meanwhile(lambda: begun(job, info, heard)) as written:
        return work(), written()


def signs_of(job: Job, info: media.VideoInfo, cues: Sequence[Cue], brief: Brief) -> Found:
    client = reader()
    if client is None:
        return []
    shape = (info.width, info.height)
    if cues:
        found = translated(written(sheets_of(job.video, shape), client), cues, brief, client)
    else:
        read = written(sheets_of(job.video, shape, CLOSE), client, alone.FIND)
        found = alone.translated(alone.entire(read), brief, client)
    with ThreadPoolExecutor(AT_ONCE) as pool:
        going = [pool.submit(copy_context().run, looked_at, job.video, one, client,
                             *(() if cues else (WHOLE,)))
                 for one in found]
        exact = [one for going_on in going if (one := going_on.result()) is not None]
    if not cues:
        return alone.apart(exact)
    return [one for one in exact if one[0].end - one[0].start >= SHORTEST]


def marked(mark: Mark | None, found: Found, pen: Pen) -> Mark | None:
    """Clear of what is written in the picture where nothing is said; else as it was."""
    if mark is None or not pen.alone:
        return mark
    return corner(mark, [box for _sign, shots in found for one in shots
                         for box in clear_of(one, WRITING)], pen.canvas)


def drawn(subtitles: str, found: Found, mark: Mark | None, pen: Pen) -> str:
    """The subtitles with each sign's translation where each shot is free for it."""
    if not found:
        return subtitles
    ours = drawn_already(pen, mark)
    shown: list[Sign] = []
    left = 0
    for sign, seen in sorted(found, key=lambda one: one[0].start):
        placed = cards(sign, Room(seen, ours, shown, pen))
        if not placed:
            left += 1
            print(f"signs: no free place at {sign.start:.1f} s", flush=True)
        shown += placed
    print(f"signs: {len(found) - left} of {len(found)} shown", flush=True)
    return with_signs(subtitles, shown, pen)
