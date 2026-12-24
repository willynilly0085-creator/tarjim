"""Which jobs run now, and which wait (2026-12-24). One job at a time kept a one-minute clip
waiting behind an hour-long one, which spends nearly all its time waiting for the cloud. Now a
few run side by side where the computer and the key allow it. Models on this computer are still
used one at a time (memory.heavy), and one video is never worked on by two jobs together: they
would share its kept work."""
import threading
import time
from collections.abc import Callable
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from tarjim.server.jobs import Task

GIB = 1024**3
MOST = 3
ROOMY, ENOUGH = 32, 16  # GB of memory for three jobs, and for two
LOOK_AGAIN = 0.25


def side_by_side() -> int:
    """Several only with a key whose limit per minute is high for hearing and translating both;
    a free key, a subscription or a model on this computer would only be slowed or refused."""
    import psutil

    from tarjim.engines.choice import chosen
    from tarjim.listen.sized import pieces_at_once

    if any(pieces_at_once(chosen(role)) <= 1 for role in ("listen", "translate")):
        return 1
    memory = round(psutil.virtual_memory().total / GIB)
    return MOST if memory >= ROOMY else 2 if memory >= ENOUGH else 1


def one() -> int:
    return 1


class Lanes:
    def __init__(self, idle: Callable[[], object] | None, idle_after: float) -> None:
        self.idle, self.idle_after, self.used = idle, idle_after, False
        self.resting = threading.Lock()
        self.room: Callable[[], int] = one
        self.waiting: list[Task] = []
        self.running: list[Task] = []
        self.videos: dict[Path, Task] = {}  # each video being worked on, and by which job
        self.ended = time.monotonic()
        self.changed = threading.Condition()

    def put(self, task: "Task") -> None:
        with self.changed:
            self.waiting.append(task)
            self.changed.notify_all()

    def ready(self) -> "Task | None":
        """The earliest job that may start: there is room, and no job works on its source."""
        if self.running and len(self.running) >= self.room():
            return None
        busy = {task.order.source for task in self.running}
        return next((t for t in self.waiting if t.order.source not in busy), None)

    def take(self) -> "Task":
        """The next job that may start; while none may, the models are let go once idle."""
        while True:
            with self.changed:
                task = self.changed.wait_for(self.ready, self.idle_after)
                if task is not None:
                    self.waiting.remove(task)
                    self.running.append(task)
                    self.used = True
                    return task
            self.rest()

    def left(self, task: "Task") -> None:
        with self.changed:
            self.running.remove(task)
            self.videos = {path: t for path, t in self.videos.items() if t is not task}
            self.ended = time.monotonic()
            self.changed.notify_all()

    def rest(self) -> None:
        with self.resting:
            with self.changed:
                quiet = not self.running and time.monotonic() - self.ended >= self.idle_after
            if self.idle and self.used and quiet:
                self.used = self.idle() is False  # a model still in use

    def own(self, task: "Task") -> None:
        """Waits while another job works on the same video, reached through another link."""
        while not self.claimed(task):
            task.checkpoint()
            time.sleep(LOOK_AGAIN)

    def claimed(self, task: "Task") -> bool:
        with self.changed:
            return task.video is None or self.videos.setdefault(task.video, task) is task
