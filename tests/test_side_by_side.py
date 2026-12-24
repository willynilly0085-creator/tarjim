"""Several jobs at a time (server/lanes.py): a short clip never waits behind an hour-long one, and
no job touches another's files."""
import threading
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any

import psutil
import pytest

import tarjim.pipeline
from tarjim.engines import choice
from tarjim.job import naming
from tarjim.listen import sized
from tarjim.server import engine, lanes
from tarjim.server.jobs import Board, Order, Task


def until(check: Callable[[], bool], seconds: float = 5.0) -> bool:
    end = time.monotonic() + seconds
    while time.monotonic() < end and not check():
        time.sleep(0.02)
    return check()


def board_of(work: Callable[[Task], None], room: int = 2, **more: Any) -> Board:
    board = Board(work, **more)
    board.queue.room = lambda: room
    return board


class Held:
    """Each job stays inside its work until it is let go."""

    def __init__(self) -> None:
        self.inside: list[str] = []
        self.free: set[str] = set()

    def __call__(self, task: Task) -> None:
        task.stage = "hearing"
        self.inside.append(task.id)
        while task.id not in self.free:
            task.checkpoint()
            time.sleep(0.01)

    def let_go(self, *tasks: Task) -> None:
        self.free.update(task.id for task in tasks)


def test_a_short_clip_ends_while_a_long_one_still_runs() -> None:
    work = Held()
    board = board_of(work)
    long, short = board.submit(Order("long")), board.submit(Order("short"))
    assert until(lambda: len(work.inside) == 2)
    work.let_go(short)
    assert until(lambda: short.stage == "done") and long.stage == "hearing"
    work.let_go(long)
    assert until(lambda: long.stage == "done")


@pytest.mark.parametrize("room", [1, 2])
def test_no_more_jobs_run_than_there_is_room_for(room: int) -> None:
    work = Held()
    board = board_of(work, room)
    tasks = [board.submit(Order(f"clip {n}")) for n in range(3)]
    assert until(lambda: len(work.inside) == room)
    time.sleep(0.2)
    assert set(work.inside) == {t.id for t in tasks[:room]} and tasks[-1].stage == "queued"
    work.let_go(*tasks)
    assert until(lambda: all(t.stage == "done" for t in tasks))


def test_the_same_source_waits_and_the_one_behind_it_goes_first() -> None:
    work = Held()
    board = board_of(work)
    first, same = board.submit(Order("clip")), board.submit(Order("clip", target="en"))
    other = board.submit(Order("other"))
    assert until(lambda: len(work.inside) == 2)
    assert set(work.inside) == {first.id, other.id} and same.stage == "queued"
    work.let_go(first)
    assert until(lambda: same.id in work.inside)
    work.let_go(same, other)
    assert until(lambda: same.stage == "done")


def test_two_links_to_one_video_never_work_on_it_together() -> None:
    held = Held()

    def work(task: Task) -> None:
        task.video = Path("one clip.mp4")
        board.queue.own(task)
        held(task)

    board = board_of(work)
    tasks = [board.submit(Order("link a")), board.submit(Order("link b"))]
    assert until(lambda: len(held.inside) == 1)
    time.sleep(0.4)
    assert len(held.inside) == 1
    first = next(t for t in tasks if t.id == held.inside[0])
    board.steer(first.id, "cancel", "test")
    assert until(lambda: len(held.inside) == 2) and first.stage == "cancelled"
    held.let_go(*tasks)
    assert until(lambda: all(t.finished for t in tasks))


def test_models_stay_while_another_job_runs() -> None:
    work, released = Held(), []
    board = board_of(work, idle=lambda: released.append(1), idle_after=0.05)
    long, short = board.submit(Order("long")), board.submit(Order("short"))
    work.let_go(short)
    assert until(lambda: short.stage == "done")
    time.sleep(0.3)
    assert released == []
    work.let_go(long)
    assert until(lambda: bool(released))
    time.sleep(0.3)
    assert released == [1]


class Site:
    """Downloads that leave a half file; the one called "slow" waits at it."""

    def __init__(self) -> None:
        self.gate, self.working = threading.Event(), threading.Event()

    def __call__(self, link: str, folder: Path, _quality: str) -> Path:
        name = link.rsplit("/", 1)[1]
        naming(name)
        half = folder / f"{name}.mp4.part"
        half.write_bytes(b"half")
        if name == "slow":
            self.working.set()
            self.gate.wait(10)
        return half.rename(folder / f"{name}.mp4")


def test_a_cancel_leaves_the_file_another_job_downloaded(
        tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    site = Site()
    (tmp_path / "sources").mkdir()
    monkeypatch.setattr(engine, "HOME", tmp_path)
    monkeypatch.setattr(engine, "resolve", site)
    monkeypatch.setattr(tarjim.pipeline, "run", lambda _job, _report: ([], []))
    board = board_of(lambda task: engine.perform(task, tmp_path / "out"))
    slow = board.submit(Order("https://example.com/slow"))
    assert site.working.wait(5)
    quick = board.submit(Order("https://example.com/quick"))
    assert until(lambda: quick.stage == "done"), quick.error
    board.steer(slow.id, "cancel", "test")
    assert until(lambda: slow.stage == "cancelled")
    assert [p.name for p in (tmp_path / "sources").iterdir()] == ["quick.mp4"]
    site.gate.set()


@pytest.mark.parametrize(("engines", "memory", "jobs"), [
    (("gemini", "gemini"), 96, 3), (("gemini", "gemini"), 16, 2), (("gemini", "gemini"), 8, 1),
    (("local", "gemini"), 96, 1), (("gemini", "claude"), 96, 1)])
def test_only_a_paid_key_and_enough_memory_run_several(
        monkeypatch: pytest.MonkeyPatch, engines: tuple[str, str], memory: int,
        jobs: int) -> None:
    picked = dict(zip(("listen", "translate"), engines, strict=True))
    monkeypatch.setattr(choice, "chosen", picked.__getitem__)
    monkeypatch.setattr(sized, "pieces_at_once", lambda name: 4 if name == "gemini" else 1)
    size = type("Memory", (), {"total": memory * 1024**3})
    monkeypatch.setattr(psutil, "virtual_memory", lambda: size)
    assert lanes.side_by_side() == jobs
