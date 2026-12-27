"""One step done while another runs (2026-12-27): finding where the picture cuts reads a film from
end to end, and did so after the listening and before the translation, though it needs nothing
from the listening. It now goes on while the sound is heard.

When the step it runs beside fails or is cancelled, the program it started is stopped too, so
nothing holds the video's file open while the job's files are removed."""
import subprocess
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from contextvars import ContextVar, copy_context
from pathlib import Path
from threading import Event, Thread
from typing import Generic, TypeVar

from tarjim.job import checkpoint

LOOK = 0.25  # seconds between looks at whether it is still wanted
LEAVING = 5.0  # the longest a stopped step is waited for
HALT: ContextVar[Event | None] = ContextVar("halt", default=None)
T = TypeVar("T")


def ran(args: list[str], cwd: Path | None, limit: float,
        over: Event) -> subprocess.CompletedProcess[str]:
    """As subprocess.run, killed when `over` is set or the limit has passed."""
    waited = 0.0
    with subprocess.Popen(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                          encoding="utf-8", errors="replace", cwd=cwd) as going:
        while True:
            try:
                out, err = going.communicate(timeout=LOOK)
                return subprocess.CompletedProcess(args, going.returncode, out, err)
            except subprocess.TimeoutExpired:
                waited += LOOK
                if over.is_set() or waited > limit:
                    going.kill()


class Working(Generic[T]):
    def __init__(self, work: Callable[[], T]) -> None:
        self.work = work
        self.made: list[T] = []
        self.failed: list[BaseException] = []
        self.thread = Thread(target=copy_context().run, args=(self.go,), daemon=True)
        self.thread.start()

    def go(self) -> None:
        try:
            self.made.append(self.work())
        except BaseException as error:  # raised again where the words are asked for
            self.failed.append(error)

    def result(self) -> T:
        while self.thread.is_alive():
            self.thread.join(LOOK)
            checkpoint()
        if self.failed:
            raise self.failed[0]
        return self.made[0]


@contextmanager
def meanwhile(work: Callable[[], T]) -> Iterator[Callable[[], T]]:
    """Begins `work`, as part of the job; what is given waits for its result."""
    over = Event()

    def stoppable() -> T:
        HALT.set(over)
        return work()

    going = Working(stoppable)
    try:
        yield going.result
    finally:
        over.set()
        going.thread.join(LEAVING)
