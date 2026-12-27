"""The extension's window shows the last known work the moment it opens, and says it is awaiting
tarjim when it is slow: on 2026-12-27 it stood empty under "connected" while a film was made."""
import json
import re
import shutil
import subprocess
from pathlib import Path
from typing import Any

import pytest

EXTENSION = Path(__file__).parents[1] / "tarjim" / "extension"
NODE = shutil.which("node")


@pytest.fixture(scope="module")
def ran() -> dict[str, Any]:
    if not NODE:
        pytest.skip("needs node")
    done = subprocess.run([NODE, str(Path(__file__).with_name("window_never_blank.mjs")),
                           (EXTENSION / "app.js").as_uri()], capture_output=True, text=True,
                          encoding="utf-8", timeout=30, check=False)
    assert done.returncode == 0, done.stderr
    return dict(json.loads(done.stdout.splitlines()[-1]))


def test_the_percent_grows_and_never_steps_back_or_says_done(ran: dict[str, Any]) -> None:
    start, video, sound, hearing, writing, _done = ran["percents"]
    assert start == 0 and video == sound > 0 and video < hearing < writing < 100
    assert ran["most"]


def test_the_running_job_is_kept_and_written_only_when_it_changed(ran: dict[str, Any]) -> None:
    assert "run" in ran["kept"] and len(ran["kept"]) == 9 and ran["recalled"] == 9
    assert ran["writes"] == 1


def test_a_slow_tarjim_is_told_from_a_stopped_one(ran: dict[str, Any]) -> None:
    assert ran["slow"] == "slow" and ran["refused"] == "offline"


def test_what_is_known_is_drawn_before_anything_is_asked() -> None:
    app = (EXTENSION / "app.js").read_text(encoding="utf-8")
    assert app.index("recall()") < app.index("reachEngine()", app.index("recall()"))


def test_every_language_has_the_awaiting_words() -> None:
    for file in EXTENSION.glob("_locales/*/messages.json"):
        said = json.loads(file.read_text(encoding="utf-8"))
        assert {"runningNow", "stillWorking", "waitingReply"} <= set(said), file.parent.name
    page = (EXTENSION / "app.html").read_text(encoding="utf-8")
    assert re.search(r'id="refreshing"[^>]*(role="status"|aria-live)', page)
    assert page.index('id="running-jobs"') < page.index('id="target"')
