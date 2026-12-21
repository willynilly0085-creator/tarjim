"""The models a subscription offers, named the way the subscription's own app names them.

Claude lists the newest model of each family first and the older ones under "more models", like
the model picker in the Claude app. The newest come from the Claude Code on this computer, which
says which models it offers this account before anything is asked of one (0.1 s, nothing used), so
a new model shows as soon as that program knows it; the names below are for a program that does
not say, and for older models. On 2026-12-22 the owner's offered Fable 5.2 and this file still
said 5.1. Claude Code accepts these full ids with --model. Extra models an account has (Claude
Code keeps them in ~/.claude.json) are added when they are not listed yet.
Sonnet is suggested: in a side-by-side Arabic test (2026-09-29) it kept the meaning across
subtitle lines where Haiku broke it.
"""
import json
import os
import re
import subprocess
import tempfile
from pathlib import Path
from typing import Any

CLAUDE_LATEST = ("claude-opus-5-5", "claude-fable-5-1", "claude-sonnet-5-5", "claude-haiku-5-5")
CLAUDE_MORE = ("claude-sonnet-5", "claude-opus-5", "claude-fable-5", "claude-haiku-4-5",
               "claude-opus-4-8", "claude-opus-4-7", "claude-opus-4-6", "claude-sonnet-4-6")
SUGGESTED = "claude-sonnet-"
ASK_SECONDS = 15
HELLO = json.dumps({"type": "control_request", "request_id": "models",
                    "request": {"subtype": "initialize"}}) + "\n"
QUIET = ("-p", "--input-format", "stream-json", "--output-format", "stream-json", "--verbose",
         "--tools", "", "--no-session-persistence", "--setting-sources", "", "--strict-mcp-config")
MODEL_ID = re.compile(r"^claude-([a-z]+)-(\d+)(?:-(\d+))?")
Model = dict[str, str]


def claude_config() -> Path:
    folder = os.environ.get("CLAUDE_CONFIG_DIR")
    return Path(folder) / ".claude.json" if folder else Path.home() / ".claude.json"


def display_name(model_id: str) -> str:
    found = MODEL_ID.match(model_id)
    if not found:
        return model_id
    family, major, minor = found.groups()
    return f"{family.title()} {major}.{minor}" if minor else f"{family.title()} {major}"


def account_extras() -> list[str]:
    try:
        extra = json.loads(claude_config().read_text(encoding="utf-8")).get(
            "additionalModelOptionsCache") or []
    except (OSError, ValueError, AttributeError):
        extra = []
    return [str(m["value"]) for m in extra
            if isinstance(m, dict) and m.get("value") and not m.get("disabled")]


def said(line: str) -> list[Any]:
    """The models in one line of the program's output; none in any other line."""
    try:
        return list(json.loads(line)["response"]["response"]["models"])
    except (ValueError, KeyError, TypeError):
        return []


def program_models() -> list[str]:
    """What the Claude Code on this computer offers; empty when it is not there or too old."""
    from tarjim.engines.bounded import bounded
    from tarjim.engines.subscription import launcher

    program = launcher("claude")
    if not program:
        return []
    try:
        with tempfile.TemporaryDirectory() as folder:
            done = bounded([*program, *QUIET], HELLO, ASK_SECONDS, cwd=folder)
    except (OSError, subprocess.SubprocessError):
        return []
    rows = [row for line in done.stdout.splitlines() for row in said(line)]
    ids = [str(row.get("resolvedModel") or "").split("[")[0] for row in rows
           if isinstance(row, dict)]
    return [m for m in dict.fromkeys(ids) if MODEL_ID.match(m)]


def claude_models() -> list[Model]:
    """Every model this Claude account can pick: newest first, then older ones."""
    latest = program_models() or list(CLAUDE_LATEST)
    known = [*latest, *CLAUDE_LATEST, *CLAUDE_MORE]
    extras = [m for m in account_extras() if m.split("[")[0] not in known]
    suggested = next((m for m in latest if m.startswith(SUGGESTED)), "")
    return [{"id": m, "name": display_name(m), "group": "latest" if m in latest else "more",
             "suggested": "yes" if m == suggested else ""}
            for m in dict.fromkeys([*known, *extras])]
