"""The skill that writes interface texts (.claude/skills/interface-text): every language is
written together or none is, and what is missing is named."""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest

from tarjim.ui_languages import codes

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / ".claude" / "skills" / "interface-text" / "scripts"


@pytest.fixture
def texts(monkeypatch: pytest.MonkeyPatch) -> ModuleType:
    monkeypatch.syspath_prepend(str(SCRIPTS))
    monkeypatch.delitem(sys.modules, "texts", raising=False)
    import texts as module  # type: ignore[import-not-found]
    return module  # type: ignore[no-any-return]


@pytest.fixture
def copy(tmp_path: Path) -> Path:
    for folder in ("tarjim/web/i18n", "tarjim/extension/_locales"):
        shutil.copytree(ROOT / folder, tmp_path / folder)
    return tmp_path


def files(root: Path) -> dict[str, bytes]:
    """Each file as git keeps it: a Windows checkout may hold the same lines ending in CRLF."""
    return {str(path): path.read_bytes().replace(b"\r\n", b"\n")
            for path in sorted(root.rglob("*.json"))}


def said(text: str) -> dict[str, str]:
    return {code: f"{text} {code}" for code in codes()}


def test_the_interface_has_nothing_missing(texts: ModuleType) -> None:
    for surface in texts.FILES:
        tables = texts.load(ROOT, surface)
        assert texts.problems(surface, tables) == []
        assert texts.unknown_keys(ROOT, surface, tables["en"]) == []


def test_a_new_text_goes_after_its_neighbour_in_every_language(
        texts: ModuleType, copy: Path) -> None:
    texts.set_texts(copy, {
        "page": {"err_new": {"after": "err_in_use", "text": said("{n} left")}},
        "extension": {"errNew": {"after": "errInUse", "slots": ["n"], "text": said("$N$ left")}}})
    for code, table in texts.load(copy, "page").items():
        keys = list(table)
        assert keys[keys.index("err_in_use") + 1] == "err_new", code
    for table in texts.load(copy, "extension").values():
        assert table["errNew"]["placeholders"] == {"n": {"content": "$1"}}


def test_writing_the_same_words_leaves_the_files_as_they_were(
        texts: ModuleType, copy: Path) -> None:
    before = files(copy)
    tables = texts.load(copy, "extension")
    same = {code: table["jobOtherModel"]["message"] for code, table in tables.items()}
    texts.set_texts(copy, {"extension": {"jobOtherModel": {"text": same}}})
    assert files(copy) == before


@pytest.mark.parametrize("change", [
    {"err_new": {"text": {"en": "Only English"}}},
    {"err_key": {"text": {"en": "New English, old translations"}}},
    {"err_new": {"text": {**said("{n} left"), "ja": "no slot"}}},
    {"err_new": {"text": {**said("Done"), "fr": " "}}},
    {"err_new": {"text": {**said("Done"), "xx": "Done"}}},
    {"err_new": {"after": "no_such_key", "text": said("Done")}},
])
def test_an_incomplete_change_writes_nothing(
        texts: ModuleType, copy: Path, change: dict[str, Any]) -> None:
    before = files(copy)
    with pytest.raises(texts.Refused):
        texts.set_texts(copy, {"extension": {"errKey": {"text": {"ar": "نص"}}}, "page": change})
    assert files(copy) == before


def test_one_language_can_be_corrected_alone_and_its_twin_is_named(
        texts: ModuleType, copy: Path) -> None:
    notes = texts.set_texts(copy, {"page": {"err_key": {"text": {"fr": "Clé refusée."}}}})
    assert texts.load(copy, "page")["fr"]["err_key"] == "Clé refusée."
    assert any("extension:errKey" in note for note in notes)


def test_a_missing_text_is_named_with_its_language(texts: ModuleType, copy: Path) -> None:
    path = copy / "tarjim/web/i18n/ko.json"
    table = json.loads(path.read_text(encoding="utf-8"))
    del table["retry"]
    path.write_text(json.dumps(table, ensure_ascii=False), encoding="utf-8")
    assert texts.problems("page", texts.load(copy, "page")) == ["page:retry [ko] is missing"]


def test_a_text_prints_on_a_console_that_is_not_unicode() -> None:
    """Windows' own console encoding has no Arabic or Japanese."""
    command = [sys.executable, str(SCRIPTS / "interface_text.py"), "show", "page:retry"]
    done = subprocess.run(command, capture_output=True, check=False,
                          env={**os.environ, "PYTHONIOENCODING": "cp1252"})
    assert done.returncode == 0 and "حاول مرة ثانية" in done.stdout.decode("utf-8")
