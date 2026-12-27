import tempfile
import threading
from collections.abc import Callable
from contextvars import copy_context
from pathlib import Path
from typing import Any, TypeVar

from tarjim import qualities, x_posts
from tarjim.job import checkpoint, naming, progress
from tarjim.listen.known import note
from tarjim.media import tool

# The quality's name (tarjim_quality, set by tarjim) follows a space when there is one, so the
# same video in another quality is a file of its own.
NAME = "%(title).70s [%(id)s]%(tarjim_quality& {})s.%(ext)s"
MEDIA_SUFFIXES = (".mp4", ".mkv", ".webm", ".m4a", ".mp3")
LARGEST = 8 * 1024 ** 3
# What yt-dlp calls a link that stands for several videos. "noplaylist" only picks the video
# when a link names both a video and its list; a feed, a playlist, a channel or a page with
# several videos is still a list, and every entry would be downloaded.
LISTS = ("playlist", "multi_video")
A_LIST = "download refused: this link is a list of videos; send the link of one video"
TOO_BIG = "the download passed 8 GB and was stopped"
# Pieces of one stream fetched at a time. X serves a film's sound in thousands of three seconds
# each: measured 2026-12-27, one by one 10 MB in 25 s, eight together 81 MB in the same time.
TOGETHER = 8
# Held while yt-dlp downloads, and while a newer yt-dlp replaces it (tarjim/downloader.py).
IN_USE = threading.Lock()


def is_url(text: str) -> bool:
    return text.strip().lower().startswith(("http://", "https://"))


def as_job(hook: Callable[[dict[str, Any]], None]) -> Callable[[dict[str, Any]], None]:
    """Pieces fetched together are told of from threads of the downloader's own: the job's count,
    pause and cancel reach them only with its context."""
    job = copy_context()
    return lambda state: job.copy().run(hook, state)


def told(state: dict[str, Any]) -> None:
    """Pass the downloader's own count of bytes on to the job."""
    total = state.get("total_bytes") or state.get("total_bytes_estimate") or 0
    checkpoint()
    progress(int(state.get("downloaded_bytes") or 0), int(total))


class Budget:
    """The 8 GB is for the whole link, not for each piece: a video and its sound are two
    downloads. Some streams are handed to ffmpeg, which reports nothing while it runs, so ffmpeg
    is told to stop where what is left of the 8 GB runs out."""

    def __init__(self) -> None:
        self.pieces: dict[str, int] = {}
        self.ffmpeg = ["-fs", str(LARGEST)]

    def __call__(self, state: dict[str, Any]) -> None:
        self.pieces[str(state.get("filename"))] = int(state.get("downloaded_bytes") or 0)
        left = LARGEST - sum(self.pieces.values())
        if left < 0:
            raise RuntimeError(TOO_BIG)
        self.ffmpeg[1] = str(left)

LOOK_SECONDS = 40.0  # a read takes 3; a format tested on a slow line, a few more
READ_SECONDS = 120.0  # the same read before a download, where nobody is watching a message
T = TypeVar("T")


def asking() -> dict[str, Any]:
    """Reading what a link is: one video or a list, live or not, and its qualities. yt-dlp
    tests some formats before it offers them and keeps the test's file in the current folder
    unless told where: in one that cannot be written, Python's tempfile never returned
    (2026-11-15), so it is told."""
    from yt_dlp.utils import match_filter_func

    return {"noplaylist": True, "quiet": True, "no_warnings": True,
            "match_filter": match_filter_func("!is_live"), "extract_flat": "in_playlist",
            "paths": {"temp": tempfile.gettempdir()}}


def options(folder: Path, choice: Any = qualities.FALLBACK) -> dict[str, Any]:
    budget = Budget()
    return {**asking(), "format": choice, "outtmpl": str(folder / NAME),
            "merge_output_format": "mp4", "ffmpeg_location": tool("ffmpeg"),
            "progress_hooks": [budget, as_job(told)], "max_filesize": LARGEST,
            "concurrent_fragment_downloads": TOGETHER,
            "external_downloader_args": {"ffmpeg_o": budget.ffmpeg}}


def one_video(ydl: Any, url: str) -> dict[str, Any]:
    """What the link is, asked before anything is written: one video, or refused."""
    info = ydl.extract_info(url, download=False)
    if not info or info.get("_type") in LISTS:
        raise RuntimeError(A_LIST if info else f"download produced no media file for {url}")
    return dict(info)


def clear(folder: Path, name: str, before: set[Path]) -> None:
    """A download that failed or was cancelled leaves none of its pieces behind."""
    for path in set(folder.iterdir()) - before:
        if path.name.startswith(name) and path.is_file():
            path.unlink(missing_ok=True)


def looked(url: str) -> dict[str, Any]:
    from yt_dlp import YoutubeDL

    x_posts.watch()
    with YoutubeDL({**asking(), "socket_timeout": qualities.ASK_SECONDS}) as ydl:
        return {**qualities.offer(ydl, one_video(ydl, url)), "limit": LARGEST}


def within(seconds: float, work: Callable[[], T], doing: str) -> T:
    """What `work` gives, or a TimeoutError when it has not ended in time. It runs in a thread
    of its own with this one's context and is left behind when given up: nothing can stop a
    library that never returns, but the one waiting goes on (2026-11-15: a read that never
    returned kept the phone on one message, and a download of it kept every later job)."""
    done: list[T] = []
    failed: list[BaseException] = []

    def run() -> None:
        try:
            done.append(work())
        except BaseException as error:  # raised again where it is waited for, a cancel too
            failed.append(error)

    worker = threading.Thread(target=copy_context().run, args=(run,), daemon=True)
    worker.start()
    worker.join(seconds)
    if failed:
        raise failed[0]
    if not done:
        raise TimeoutError(f"{doing} did not end in {seconds:.0f} s")
    return done[0]


def look(url: str) -> dict[str, Any]:
    """The qualities this link offers, read without downloading anything. Not under IN_USE: a
    download holds it for as long as it runs, and reading must not wait behind one. Given up
    after LOOK_SECONDS whatever keeps it: the person asked is waiting, and the link then goes
    on with the usual quality."""
    return within(LOOK_SECONDS, lambda: looked(url), "reading the link's qualities")


def download(url: str, folder: Path, quality: str = "") -> Path:
    with IN_USE:
        return download_now(url, folder, quality)


def download_now(url: str, folder: Path, quality: str = "") -> Path:
    """quality: a number of lines such as "720", "audio", or nothing for 1080p or the nearest
    below it. The link is read once, and exactly the picked quality is downloaded."""
    from yt_dlp import YoutubeDL

    folder.mkdir(parents=True, exist_ok=True)
    before = set(folder.iterdir())
    choice = qualities.Choice(quality)
    with YoutubeDL(options(folder, choice)) as ydl:
        choice.ydl = ydl
        read = within(READ_SECONDS, lambda: x_posts.read(ydl, url, lambda: one_video(ydl, url)),
                      "reading the link to download")
        info = {**read, "tarjim_quality": choice.named}
        path = Path(ydl.prepare_filename(info))
        naming(path.stem)
        try:
            ydl.process_ie_result(info, download=True)
            video = media(path, url)
            note(video, info)  # its title and description, for the listener (listen/known.py)
            return video
        except BaseException:
            clear(folder, path.stem, before)
            raise


def media(path: Path, url: str) -> Path:
    """The file the link gave, checked once more against the limit: what ffmpeg wrote was never
    counted while it ran."""
    found = [path.with_suffix(s) for s in MEDIA_SUFFIXES if path.with_suffix(s).is_file()]
    if not found and not path.is_file():
        raise FileNotFoundError(f"download produced no media file for {url}")
    video = found[0] if found else path
    if video.stat().st_size > LARGEST:
        raise RuntimeError(TOO_BIG)
    return video


def resolve(source: str, folder: Path, quality: str = "") -> Path:
    return download(source, folder, quality) if is_url(source) else Path(source)
