"""New models show on the page without a release of tarjim (2026-12-22)."""
import json
import subprocess
from types import SimpleNamespace
from typing import Any

import pytest

from tarjim import google_ai
from tarjim.engines import copilot, google_names, provider_models, subscription, subscription_models
from tarjim.gemini_client import MODELS, OFFERED, thinking

PUBLISHED, PROGRAM = google_names.published, subscription_models.program_models
KEY = "AQ.cloud"


class Missing(Exception):
    code = 404


def serving(monkeypatch: pytest.MonkeyPatch, names: list[str]) -> list[str]:
    """Google, answering for `names` only; gives what it was asked."""
    asked: list[str] = []

    def count(model: str, contents: str) -> None:
        asked.append(model)
        if model not in names:
            raise Missing(f"`projects/7/locations/europe-west1/publishers/google/models/{model}`")

    monkeypatch.setattr(google_ai, "GLOBAL", {})
    monkeypatch.setattr(google_names, "google_client", lambda *_a: SimpleNamespace(
        models=SimpleNamespace(count_tokens=count)))
    return asked


def web(monkeypatch: pytest.MonkeyPatch, body: Any) -> None:
    import requests

    monkeypatch.setattr(requests, "get", lambda *_a, **_k: SimpleNamespace(json=lambda: body))


def test_the_public_list_gives_geminis_text_models_only(monkeypatch: pytest.MonkeyPatch) -> None:
    web(monkeypatch, {"data": [{"id": name} for name in (
        "google/gemini-5-flash", "google/gemini-5-flash:batch", "google/gemini-5-flash-image",
        "google/gemma-5", "openai/gpt-7")]})
    assert PUBLISHED() == ["gemini-5-flash"]


@pytest.mark.parametrize("body", [None, [], {"data": None}, {"data": [{}]}, {"data": ["x"]}])
def test_a_list_that_cannot_be_read_adds_nothing(monkeypatch: pytest.MonkeyPatch,
                                                 body: Any) -> None:
    web(monkeypatch, body)
    assert PUBLISHED() == []


def test_only_a_new_model_the_persons_key_answers_is_shown(
        monkeypatch: pytest.MonkeyPatch) -> None:
    far = "projects/7/locations/global/publishers/google/models/gemini-helium"
    asked = serving(monkeypatch, ["gemini-5-flash", far])
    monkeypatch.setattr(google_names, "published", lambda: [
        MODELS[0], "gemini-5-flash", "gemini-5-secret", "gemini-helium"])
    shown = [row[0] for row in provider_models.gemini_rows(KEY)]
    assert shown == [*MODELS, *OFFERED, "gemini-5-flash", "gemini-helium"]
    assert MODELS[0] not in asked  # known already: not tried
    before = len(asked)
    provider_models.gemini_rows(KEY)
    assert len(asked) == before  # kept, not asked with every opening of the page


def test_a_list_that_did_not_come_is_asked_again_soon(monkeypatch: pytest.MonkeyPatch) -> None:
    serving(monkeypatch, [])
    now = [1000.0]
    monkeypatch.setattr(google_names.time, "monotonic", lambda: now[0])
    assert google_names.usable(KEY, []) == []
    assert google_names.KEPT[KEY][0] == now[0] + google_names.RETRY_SECONDS


def test_a_later_generation_is_asked_as_gemini_4_is() -> None:
    assert thinking("gemini-5-flash", listening=False) is not None
    assert [google_ai.generation(m) for m in ("gemini-5-flash", "gemini-12-pro")] == [5, 12]
    assert google_ai.generation("gemini-flash-latest") == 0


def answered(models: list[Any]) -> str:
    body = {"type": "control_response", "response": {"response": {"models": models}}}
    return "\n".join(["not json", json.dumps({"type": "system"}), json.dumps(body)])


def test_claudes_newest_models_come_from_the_program_on_the_computer(
        monkeypatch: pytest.MonkeyPatch) -> None:
    out = answered([{"value": "default", "resolvedModel": "claude-sonnet-6"},
                    {"value": "sonnet", "resolvedModel": "claude-sonnet-6[1m]"},
                    {"value": "opus", "resolvedModel": "claude-opus-6-1"}, {"value": "x"}, 7])
    monkeypatch.setattr(subscription, "launcher", lambda _name: ["claude"])
    monkeypatch.setattr("tarjim.engines.bounded.bounded",
                        lambda *_a, **_k: SimpleNamespace(stdout=out))
    monkeypatch.setattr(subscription_models, "program_models", PROGRAM)
    models = subscription_models.claude_models()
    assert [m["id"] for m in models if m["group"] == "latest"] == [
        "claude-sonnet-6", "claude-opus-6-1"]
    assert [m["id"] for m in models if m["suggested"]] == ["claude-sonnet-6"]
    older = [m["id"] for m in models if m["group"] == "more"]
    assert "claude-sonnet-5-5" in older and len(older) == len(set(older))


@pytest.mark.parametrize("failure", [OSError("gone"), subprocess.TimeoutExpired("claude", 15)])
def test_a_program_that_does_not_say_leaves_tarjims_own_names(
        monkeypatch: pytest.MonkeyPatch, failure: Exception) -> None:
    def fails(*_args: Any, **_kwargs: Any) -> None:
        raise failure

    monkeypatch.setattr(subscription, "launcher", lambda _name: ["claude"])
    monkeypatch.setattr("tarjim.engines.bounded.bounded", fails)
    assert PROGRAM() == []
    monkeypatch.setattr(subscription, "launcher", lambda _name: [])
    assert PROGRAM() == []


HELP = """  `banner`: when to show it.
    - "always"

  `model`: AI model to use for Copilot CLI; see `copilot help providers`.
    - "claude-sonnet-6"
    - "claude-haiku-6"
    - "claude-haiku-5.5"
    - "gpt-7-luna"

  `theme`: colours.
    - "dark"
"""


def test_copilots_models_come_from_its_own_help(monkeypatch: pytest.MonkeyPatch) -> None:
    assert copilot.named(HELP) == ["claude-sonnet-6", "claude-haiku-6", "claude-haiku-5.5",
                                   "gpt-7-luna"]
    assert copilot.named("no such thing") == []
    monkeypatch.setattr(copilot, "program_models", lambda: copilot.named(HELP))
    models = provider_models.copilot_list()
    assert [m["id"] for m in models if m["suggested"]] == ["claude-haiku-6"]
    assert [m["id"] for m in models if m["group"] == "more"] == ["claude-haiku-5.5"]


def test_a_copilot_that_does_not_say_leaves_tarjims_own_names() -> None:
    assert {m["id"] for m in provider_models.copilot_list()} == {"claude-haiku-4.5",
                                                                "gpt-5.3-codex"}
