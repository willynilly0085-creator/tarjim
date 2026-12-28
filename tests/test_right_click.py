"""The right-click menu: the video's choices are there with words selected too, in one menu."""
import json
import shutil
import subprocess
from pathlib import Path
from typing import Any

import pytest

import tarjim

EXTENSION = Path(tarjim.__file__).resolve().parent / "extension"
NODE = shutil.which("node")
CHECK = Path(__file__).with_name("right_click.mjs")


@pytest.fixture(scope="module")
def seen() -> dict[str, Any]:
    if not NODE:
        pytest.skip("needs node")
    scripts = [(EXTENSION / name).as_uri() for name in ("menus.js", "posts.js")]
    done = subprocess.run([NODE, str(CHECK), *scripts], capture_output=True, text=True,
                          check=True, timeout=120, encoding="utf-8")
    found: dict[str, Any] = json.loads(done.stdout)
    return found


def test_selected_words_do_not_hide_the_videos_choices(seen: dict[str, Any]) -> None:
    assert seen["selected"][:3] == ["tarjim", "tarjim-text", "burn"]
    assert {"srt", "tarjim-more", "tarjim-other"} <= set(seen["selected"])
    assert seen["selectedRoots"] == ["tarjim"], "two would be put under one more menu"


def test_text_is_offered_only_where_some_is_selected(seen: dict[str, Any]) -> None:
    assert "tarjim-text" not in seen["page"] + seen["video"]
    assert "burn" in seen["page"] and "burn" in seen["video"]


def test_words_in_a_feed_lead_to_the_post_they_are_in(seen: dict[str, Any]) -> None:
    assert seen["inPost"] == "https://x.com/someone/status/42"
    assert seen["aside"] == "" and seen["onPost"] == ""
