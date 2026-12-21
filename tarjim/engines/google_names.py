"""The Gemini models a Google Cloud (Vertex) key can use, found out without a tarjim release.

Google lists no models for such a key (401), so until 2026-12-22 the page showed the names written
in gemini_client.py, and a new model waited for tarjim's next release: the owner's key already
answered Gemini 4 Neon, and the page did not show it. The names Google sells now are read from
OpenRouter's public list (asked with no key and nothing about the person), and each one tarjim
does not know is tried with the person's own key by counting the tokens of one word, which Google
does not bill. Only a name the key answers is shown, so a wrong or withheld one never is.
"""
import time
from concurrent.futures import ThreadPoolExecutor
from typing import Any

from tarjim.engines.model_catalog import text_model
from tarjim.google_ai import elsewhere, google_client, placed

LIST = "https://openrouter.ai/api/v1/models"
OWNER = "google/"
FAMILY = "gemini-"
SECONDS = 6
AT_ONCE = 6
KEEP_SECONDS = 6 * 3600.0
RETRY_SECONDS = 300.0  # the list did not come: asked again soon
KEPT: dict[str, tuple[float, list[str]]] = {}  # by key: until when, and the names it answered


def published() -> list[str]:
    """The text models of Gemini on sale now; empty when the list cannot be read."""
    import requests

    try:
        rows = requests.get(LIST, timeout=SECONDS).json().get("data", [])
        ids = [str(row["id"]) for row in rows]
    except (requests.RequestException, ValueError, AttributeError, KeyError, TypeError):
        return []
    names = [name.removeprefix(OWNER) for name in ids
             if name.startswith(OWNER + FAMILY) and ":" not in name]  # ":batch" is a price
    return [name for name in dict.fromkeys(names) if text_model((name, "", ""))]


def answers(client: Any, model: str) -> bool:
    for _place in range(2):  # the key's own region, then Google's global location
        try:
            client.models.count_tokens(model=placed(model), contents="hi")
            return True
        except Exception as error:
            if not elsewhere(model, error):
                return False
    return False


def usable(key: str, known: list[str]) -> list[str]:
    """The published models beyond `known` that this key answers, kept for six hours."""
    until, names = KEPT.get(key, (0.0, []))
    if time.monotonic() < until:
        return names
    from google.genai import types

    listed = published()
    client = google_client(key, types.HttpOptions(timeout=SECONDS * 1000))
    fresh = [name for name in listed if name not in known]
    with ThreadPoolExecutor(AT_ONCE) as pool:
        took = list(pool.map(lambda name: answers(client, name), fresh))
    names = [name for name, ok in zip(fresh, took, strict=True) if ok]
    KEPT[key] = (time.monotonic() + (KEEP_SECONDS if listed else RETRY_SECONDS), names)
    return names
