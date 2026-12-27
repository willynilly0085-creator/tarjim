"""How far a burn is (2026-12-27): ffmpeg writes the moment it has reached to a file in the burn's
own folder, and the job says it while ffmpeg runs. Until then a film's longest silent step showed
no count, and its window looked stopped."""
import contextlib
import re
from collections.abc import Iterator
from contextvars import copy_context
from pathlib import Path
from threading import Event, Thread

from tarjim import media
from tarjim.job import progress

LOG = "burned-{}.txt"  # one for each part written at the same time (render/parts.py)
SECONDS = 1.0
TAIL = 2048
AT = re.compile(rb"out_time_us=(\d+)")


def told(part: int = 0) -> list[str]:
    """ffmpeg runs in the burn's folder."""
    return ["-progress", LOG.format(part)]


def reached(log: Path) -> int:
    """The last moment written, in microseconds; 0 before the first."""
    try:
        with log.open("rb") as file:
            file.seek(max(0, log.stat().st_size - TAIL))
            found = AT.findall(file.read())
    except OSError:
        return 0
    return int(found[-1]) if found else 0


def length(video: Path) -> int:
    """In microseconds; 0 when the file does not say, and then nothing is counted."""
    with contextlib.suppress(RuntimeError, ValueError, KeyError, IndexError, OSError):
        return int(media.probe(video).duration * 1_000_000)
    return 0


def follow(video: Path, folder: Path, over: Event) -> None:
    total = length(video)
    while total and not over.wait(SECONDS):
        done = sum(reached(log) for log in folder.glob(LOG.format("*")))
        progress(min(done, total), total)


@contextlib.contextmanager
def followed(video: Path, folder: Path) -> Iterator[None]:
    over = Event()
    # as part of the job: the count is told to the job this burn belongs to
    watcher = Thread(target=copy_context().run, args=(follow, video, folder, over),
                     daemon=True)
    watcher.start()
    try:
        yield
    finally:
        over.set()
        watcher.join()
