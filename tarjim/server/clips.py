"""Which clip goes with an order for a subtitle file alone, and under which name.

A link's clip is saved beside its .srt under the same name (render/clean.py). A file the person
already has, named by its place or uploaded from the page, is not copied: only one X would refuse
is written as an MP4. A video sent to the phone bot was never on this computer, so it is saved.

A burned video and the clean clip would have the same name, and the later would replace the
earlier: a person would upload the burned one with the .srt and get the subtitles twice. The one
made second gets a word of its own, in all its files, so the .srt still matches its clip."""
from dataclasses import replace
from pathlib import Path

from tarjim.fetch import is_url
from tarjim.job import Job
from tarjim.render import clean
from tarjim.server.jobs import Order

PHONE = "telegram-"  # the folder of a video sent to the phone bot (phone/starting.py)


def on_this_computer(order: Order) -> bool:
    return not is_url(order.source) and not Path(order.source).parent.name.startswith(PHONE)


def with_clip(job: Job, order: Order) -> Job:
    """The job with its clip decided, and its files' names clear of the other kind's."""
    if order.mode == "srt":
        wanted = not (on_this_computer(order) and clean.taken_by_x(job.video))
        job = replace(job, clip=wanted)
    there = job.output(".mp4")
    if not (job.burn or job.clip) or not there.is_file() or clean.is_clean(there) == job.clip:
        return job
    return replace(job, apart=".clean" if job.clip else ".burned")
