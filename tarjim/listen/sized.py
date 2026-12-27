"""How long a piece of sound sent to be heard is, moved out of listen/chunks.py on 2026-11-09
to make room there."""
from collections.abc import Iterator
from contextlib import contextmanager
from contextvars import ContextVar

CHUNK_SECONDS = 75.0
TAIL_SHARE = 0.3  # a last piece shorter than this share of a piece joins the one before it
# Pieces heard at the same time with a paid key: 48 requests at once with 3 passes. Measured
# with a Vertex key: 16 pieces took 40 s eight at once (2026-12-24), 43 took 75 s sixteen at
# once with nothing refused (2026-12-27).
AT_ONCE = 16
PIECES_AT_ONCE: ContextVar[int] = ContextVar("pieces_at_once", default=1)


def chunk_seconds() -> float:
    """The job's listen.chunk_seconds (2026-11-09). TARJIM_LISTEN_CHUNK_SECONDS still sets it
    for tests and the bench, 0 there hearing the whole clip in one request."""
    import os

    from tarjim.prefs.active import active

    raw = os.environ.get("TARJIM_LISTEN_CHUNK_SECONDS", "")
    if not raw:
        return float(active().listen.chunk_seconds)
    try:
        return max(float(raw), 0.0)
    except ValueError:
        return CHUNK_SECONDS


def is_long(duration: float, target: float | None = None) -> bool:
    size = chunk_seconds() if target is None else target
    return size > 0 and duration > size * (1 + TAIL_SHARE)


def pieces_at_once(provider: str) -> int:
    """Pieces of a long clip heard at the same time: several with a paid key, whose limit per
    minute is high, one with any other, whose low limit would refuse the rest (2026-12-02)."""
    from tarjim import config
    from tarjim.google_ai import vertex

    paid = provider == "openai" or (provider == "gemini" and vertex(config.api_key(config.GEMINI)))
    return AT_ONCE if paid else 1


@contextmanager
def heard_by(provider: str) -> Iterator[None]:
    """The pieces of what is heard inside are asked as many at once as this listener allows."""
    token = PIECES_AT_ONCE.set(pieces_at_once(provider))
    try:
        yield
    finally:
        PIECES_AT_ONCE.reset(token)
