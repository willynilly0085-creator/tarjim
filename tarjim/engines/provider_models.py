"""Fetch each provider's real model list, with the names its own app shows when it gives them.

ChatGPT (Codex) keeps its list, names, descriptions and order in ~/.codex/models_cache.json.
Gemini and Anthropic return display names from their model endpoints; OpenAI-compatible providers
return ids (OpenRouter adds names). Claude's subscription list comes from subscription_models.
"""
import json
import time
from pathlib import Path
from typing import Any

from tarjim.config import api_key, setting
from tarjim.engines.catalog import BY_ID, SUBSCRIPTION, compatible
from tarjim.engines.model_catalog import Model, Row, describe

TIMEOUT = 10
CHAT_COMPLETIONS_FAMILIES = ("deepseek", "glm", "kimi", "longcat", "hy")
CODEX_CACHE = Path.home() / ".codex" / "models_cache.json"


def codex_rows() -> list[Row]:
    try:
        cache = json.loads(CODEX_CACHE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    listed = [m for m in cache.get("models", []) if isinstance(m, dict) and m.get("slug")
              and m.get("visibility") != "hide"]
    listed.sort(key=lambda m: m.get("priority", 99))
    return [(str(m["slug"]), str(m.get("display_name") or ""), str(m.get("description") or ""))
            for m in listed]


def gemini_rows(key: str) -> list[Row]:
    from google.genai import types

    from tarjim.gemini_client import MODELS, OFFERED
    from tarjim.google_ai import google_client, vertex

    if vertex(key):  # Vertex AI does not list models for a key: google_names finds the new ones
        from tarjim.engines.google_names import usable

        known = [*MODELS, *OFFERED]
        return [(model, "", "") for model in (*known, *usable(key, known))]
    client = google_client(key, types.HttpOptions(timeout=TIMEOUT * 1000))
    return [(str(m.name).rsplit("/", maxsplit=1)[-1], str(m.display_name or ""), "")
            for m in client.models.list() if "generateContent" in (m.supported_actions or [])]


def web_rows(url: str, headers: dict[str, str]) -> list[Row]:
    import requests

    reply = requests.get(url, headers=headers, timeout=TIMEOUT)
    rows: list[Any] = reply.json().get("data", []) if reply.ok else []
    return [(str(r["id"]), str(r.get("display_name") or r.get("name") or ""), "")
            for r in rows if isinstance(r, dict) and r.get("id")]


def api_rows(provider: str) -> list[Row]:
    found = BY_ID[provider]
    key = api_key(found.key_name)
    if not key:
        return []
    if provider == "gemini":
        return gemini_rows(key)
    if provider == "anthropic":
        from tarjim.engines.anthropic_api import VERSION

        return web_rows("https://api.anthropic.com/v1/models",
                        {"x-api-key": key, "anthropic-version": VERSION})
    if not compatible(found):
        return []
    from tarjim.engines.compatible import address, headers

    rows = web_rows(f"{address(provider)}/models", headers(key, provider))
    if provider == "opencode_go":
        rows = [row for row in rows if row[0].startswith(CHAT_COMPLETIONS_FAMILIES)]
    return rows


def claude_list() -> list[Model]:
    from tarjim.engines.subscription_models import claude_models

    return claude_models()


def grok_list() -> list[Model]:
    """Grok's models with the account's default suggested: the lighter "build" models are tuned
    for code, and nothing has shown yet that they translate well."""
    from tarjim.engines.grok import grok_rows, listing

    models = describe(grok_rows(listing()), keep_order=True)
    return [{**model, "suggested": "yes" if at == 0 else ""} for at, model in enumerate(models)]


def antigravity_list() -> list[Model]:
    from tarjim.engines.antigravity import listing, rows, suggested

    found = rows(listing())
    models, light = describe(found, keep_order=True), suggested(found)
    if not light:
        return models
    return [{**m, "suggested": "yes" if m["id"] == light else ""} for m in models]


def copilot_list() -> list[Model]:
    """Newest first like the other lists; the light model Copilot names first is suggested."""
    from tarjim.engines.copilot import program_models

    rows: list[Row] = [(m, "", "") for m in program_models() or BY_ID["copilot"].models]
    light = next((m["id"] for m in describe(rows, keep_order=True) if m["suggested"]), "")
    return [{**m, "suggested": "yes" if m["id"] == light else ""} for m in describe(rows)]


OWN_LISTS = {"claude": claude_list, "codex": lambda: describe(codex_rows(), keep_order=True),
             "copilot": copilot_list, "grok": grok_list, "antigravity": antigravity_list}
KEEP_SECONDS = 300.0
KEPT: dict[str, tuple[float, list[Model]]] = {}


def own_list(provider: str) -> list[Model]:
    """Asking a program for its models starts it (about two seconds for Antigravity), so its
    answer is kept for five minutes; a fresh scan or a sign-in asks again."""
    kept = KEPT.get(provider)
    if kept and time.monotonic() - kept[0] < KEEP_SECONDS:
        return kept[1]
    models = OWN_LISTS[provider]()
    KEPT[provider] = (time.monotonic(), models)
    return models


def forget() -> None:
    from tarjim.engines import google_names
    from tarjim.engines.antigravity import forget as forget_antigravity

    KEPT.clear()
    google_names.KEPT.clear()
    forget_antigravity()


def model_in_use(provider: str, default: str = "") -> str:
    """The model the person chose; without one, the model this provider's own list suggests,
    remembered so the list is asked once."""
    from tarjim.config import save

    name = BY_ID[provider].model_name
    if setting(name):
        return setting(name)
    suggested = next((m["id"] for m in models_for(provider) if m["suggested"]), "")
    if suggested:
        save(name, suggested)
    return suggested or default


def models_for(provider: str) -> list[Model]:
    """The models a provider offers, shaped for the page; empty when it cannot be asked."""
    found = BY_ID.get(provider)
    if found is None:
        return []
    if provider in OWN_LISTS:
        return own_list(provider)
    if found.method == SUBSCRIPTION:
        return describe([(m, "", "") for m in found.models], keep_order=True)
    try:
        return describe(api_rows(provider))
    except Exception:
        return []
