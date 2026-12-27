"""The parts of a long clip's translation asked at the same time (2026-12-24). A 53-minute clip is
eleven parts of five minutes, and each waited for the answer to the one before it, although no
part is told anything of another: every request is the same as when they went one by one."""
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor, as_completed
from contextvars import copy_context
from typing import TypeVar

from tarjim.job import progress
from tarjim.listen.sized import pieces_at_once

PARTS = 8  # one request each, fewer than a long clip's hearing sends at once
Part = TypeVar("Part")


def parts_at_once(provider: str) -> int:
    """Several with a key whose limit per minute is high, one with any other, as in hearing."""
    return PARTS if pieces_at_once(provider) > 1 else 1


def each(parts: list[Part], work: Callable[[Part], None], at_once: int,
         named: str = "translation") -> None:
    """Work done on every part, up to at_once together, each as part of the job, so its settings,
    pause and cancel apply. The first error raised ends it: parts not begun are never asked."""
    if at_once <= 1 or len(parts) <= 1:
        for done, part in enumerate(parts, start=1):
            work(part)
            progress(done, len(parts))
        return
    with ThreadPoolExecutor(max_workers=at_once) as pool:
        futures = [pool.submit(copy_context().run, work, part) for part in parts]
        try:
            for done, future in enumerate(as_completed(futures), start=1):
                future.result()
                print(f"{named}: {done} of {len(parts)} parts done", flush=True)
                progress(done, len(parts))
        except BaseException:
            pool.shutdown(wait=False, cancel_futures=True)
            raise
