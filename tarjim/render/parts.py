"""A long burn written in parts side by side, then joined (2026-12-27). x264 keeps about ten
processor cores busy on one picture whatever the computer has: on the owner's M5 Ultra a film of
1:48 burned for over twelve minutes with twenty of its thirty cores idle.

Each part begins at a picture of the source and ends just before the next part's first, so every
picture is written once, at its own time, and the subtitles are drawn by the film's own clock.
The sound is never cut: it is laid on whole when the parts are joined. A computer without cores
or memory to spare, or a source whose times cannot be read, burns in one go as before; so does a
burn whose parts failed."""
import os
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from contextvars import copy_context
from dataclasses import dataclass
from itertools import pairwise
from pathlib import Path
from threading import Event

from tarjim import media
from tarjim.meanwhile import HALT
from tarjim.render.burned import told

CORES = 8  # processor cores for each part
MEMORY = 8  # GB for each part: a 4K one uses about three
SHORTEST = 60.0  # seconds a part lasts at the least
MOST = 4
GIB = 1024 ** 3
BEFORE = 0.001  # a cut falls this long before a picture, so rounding never moves one across it
WINDOW = 30  # seconds searched for the picture a part begins at


@dataclass(frozen=True)
class Burning:
    video: Path
    folder: Path
    drawing: Callable[[str, str], list[str]]  # the filters, between two others
    sound: list[str]
    tracks: int  # of sound


def how_many(seconds: float) -> int:
    import psutil

    memory = psutil.virtual_memory().total / GIB
    return int(min(MOST, (os.cpu_count() or 1) // CORES, memory // MEMORY, seconds // SHORTEST))


def asked(video: Path, *what: str) -> list[str]:
    out = media.run([media.tool("ffprobe"), "-v", "error", "-select_streams", "v:0", *what,
                     "-of", "csv=p=0", *media.source(video)])
    return [line.strip(", ") for line in out.stdout.splitlines() if line.strip(", ")]


def begins(video: Path) -> tuple[float, float]:
    """When the file's clock starts, and its picture, by the file's own times."""
    picture, whole = asked(video, "-show_entries", "stream=start_time:format=start_time")[:2]
    return float(whole), float(picture)


def picture_near(video: Path, at: float) -> float:
    rows = asked(video, "-read_intervals", f"{at:.3f}%+{WINDOW}", "-show_entries",
                 "packet=pts_time,flags")
    return next(float(row.split(",")[0]) for row in rows if ",K" in row)


def edges(video: Path, seconds: float) -> list[float]:
    """The first picture of each part, by a clock that starts with the file; the picture's own
    beginning first. Fewer than two parts: none."""
    count = how_many(seconds)
    if count < 2:  # noqa: PLR2004
        return []
    try:
        zero, first = begins(video)
        found = [picture_near(video, zero + seconds * k / count) for k in range(1, count)]
    except (ValueError, StopIteration, IndexError):
        return []
    marks = [first - zero, *(at - zero for at in found)]
    return marks if all(b - a >= SHORTEST / 2 for a, b in pairwise(marks)) else []


def clocked(marks: list[float], k: int) -> tuple[list[str], tuple[str, str]]:
    """How the k-th part is read, and the filters around its subtitles: on the film's clock
    before them, on its own after. Its end is a filter too: ffmpeg counts -to from the first
    picture it read, so a picture that began late brought some of the next part's with it."""
    start, last = marks[k] - BEFORE, k + 1 == len(marks)
    end = "" if last else f"trim=end={marks[k + 1] - BEFORE:.6f},"
    if not k:
        return [], (end, "")
    return ["-ss", f"{start:.6f}"], (f"setpts=round(PTS+{start:.6f}/TB),{end}",
                                     f",setpts=round(PTS-{marks[k]:.6f}/TB)")


def command(burning: Burning, marks: list[float], k: int) -> list[str]:
    """The k-th part's, up to its encoder."""
    window, around = clocked(marks, k)
    threads = max(1, (os.cpu_count() or 1) * 3 // 2 // len(marks))
    return [media.tool("ffmpeg"), "-y", "-hide_banner", "-loglevel", "error", *told(k), *window,
            *media.source(burning.video), *burning.drawing(*around), "-an", "-threads",
            str(threads)]


def together(commands: list[list[str]], folder: Path) -> bool:
    """All of them at once; the first to fail stops the others."""
    over = Event()

    def one(args: list[str]) -> bool:
        HALT.set(over)
        good = media.run(args, cwd=folder).returncode == 0
        if not good:
            over.set()
        return good

    with ThreadPoolExecutor(len(commands)) as pool:
        going = [pool.submit(copy_context().run, one, args) for args in commands]
    return all(each.result() for each in going)


def joined(burning: Burning, marks: list[float], target: Path) -> bool:
    lengths = [b - a for a, b in pairwise(marks)]
    rows = [f"file 'part-{k}.mp4'\n" + (f"duration {lengths[k]:.6f}\n" if k < len(lengths) else "")
            for k in range(len(marks))]
    (burning.folder / "parts.txt").write_text("".join(rows), encoding="utf-8")
    done = media.run([media.tool("ffmpeg"), "-y", "-hide_banner", "-loglevel", "error",
                      "-itsoffset", f"{marks[0]:.6f}", "-f", "concat", "-i", "parts.txt",
                      *media.source(burning.video), "-map", "0:v:0", "-map", "1:a:0?",
                      "-map_metadata", "1", "-c:v", "copy", *burning.sound, "-movflags",
                      "+faststart", str(target)], cwd=burning.folder)
    return done.returncode == 0 and same_length(burning.video, target)


def same_length(video: Path, target: Path) -> bool:
    return abs(media.probe(video).duration - media.probe(target).duration) < 1.0


def in_parts(burning: Burning, encoder: list[str], target: Path) -> bool:
    """Whether the burn was written this way; nothing of it is left when it was not."""
    try:
        seconds = media.probe(burning.video).duration if burning.tracks <= 1 else 0.0
        marks = edges(burning.video, seconds)
        if not marks:
            return False
        commands = [[*command(burning, marks, k), *encoder, f"part-{k}.mp4"]
                    for k in range(len(marks))]
        if together(commands, burning.folder) and joined(burning, marks, target):
            return True
        print("burn: the parts could not be joined; burning in one go", flush=True)
    finally:
        for left in [*burning.folder.glob("part-*.mp4"), *burning.folder.glob("burned-*.txt")]:
            left.unlink(missing_ok=True)
    return False
