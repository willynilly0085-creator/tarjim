"""The text in the picture, found and translated beside the subtitles' translation, and drawn with
them. Never fails the job: without an engine that sees, or when anything goes wrong, the video has
its subtitles alone."""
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
from tarjim.render.canvas import Canvas
from tarjim.render.mark import Mark
from tarjim.rules import Rules
from tarjim.signs.draw import with_signs
from tarjim.signs.find import Sign, written
from tarjim.signs.place import drawn_already, placed, room_of
from tarjim.signs.say import translated
from tarjim.signs.tiles import shots
from tarjim.signs.when import Box, boxes, timed
from tarjim.translate.prompt import Brief

AT_ONCE = 6
MINUTE = 60.0
SHORTEST = 0.7  # seconds: anything up for less cannot be read
Found = Sequence[tuple[Sign, list[Box]]]


def looked_at(video: Path, sign: Sign, client: Any) -> tuple[Sign, list[Box]] | None:
    """With its exact time and what its translation must not cover; nothing when that could not
    be told, as a card over a face is worse than none."""
    checkpoint()
    try:
        exact = timed(video, sign, client)
        return exact, boxes(video, exact, client)
    except (RuntimeError, ValueError, LookupError, TypeError, OSError) as error:
        print(f"signs: {sign.text[:60]!r} at {sign.start:.0f} s left out: {error}"[:300],
              flush=True)
        return None


def wanted(job: Job, info: media.VideoInfo) -> bool:
    """Off as a person starts; and never on a short clip, whose answer is awaited."""
    look = job.settings.look
    return (look.picture_text and info.has_picture and bool(job.burn or active().output.keep_ass)
            and info.duration >= look.picture_text_minutes * MINUTE)


def begun(job: Job, info: media.VideoInfo, cues: Sequence[Cue]) -> Found:
    """What a job shows of it; nothing, and why, when it could not be looked for."""
    if not wanted(job, info):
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
    found = translated(written(shots(job.video, (info.width, info.height)), client),
                       cues, brief, client)
    with ThreadPoolExecutor(AT_ONCE) as pool:
        going = [pool.submit(copy_context().run, looked_at, job.video, one, client)
                 for one in found]
        exact = [one for going_on in going if (one := going_on.result()) is not None]
    return [one for one in exact if one[0].end - one[0].start >= SHORTEST]


def drawn(subtitles: str, found: Found, picture: tuple[Canvas, Mark | None], rules: Rules) -> str:
    """The subtitles with each sign's translation where the picture is free for it."""
    if not found:
        return subtitles
    canvas, mark = picture
    ours = drawn_already(canvas, mark)
    shown: list[Sign] = []
    for sign, taken in sorted(found, key=lambda one: one[0].start):
        others = [room_of(one, canvas, rules) for one in shown
                  if one.start < sign.end and one.end > sign.start]
        place = placed(sign, [*taken, *ours, *others], canvas, rules)
        if place is None:
            print(f"signs: no free place at {sign.start:.1f} s for {sign.shown!r}", flush=True)
        else:
            shown.append(place)
    print(f"signs: {len(shown)} of {len(found)} shown", flush=True)
    return with_signs(subtitles, shown, canvas, rules)
