"""A release that only moves libraries is written by itself (scripts/release_bump.py, 2026-11-30):
the version in every place that carries it, and a changelog line naming what moved."""
import importlib
import importlib.util
from pathlib import Path
from types import ModuleType

import pytest

ROOT = Path(__file__).resolve().parents[1]


def load() -> ModuleType:
    spec = importlib.util.spec_from_file_location("release_bump",
                                                  ROOT / "scripts" / "release_bump.py")
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_the_next_version_moves_the_last_number() -> None:
    assert load().following("1.1.32") == "1.1.33"


def test_only_libraries_that_changed_or_came_in_are_named() -> None:
    before = "certifi==2026.10.23\nnumpy==2.5.4\naudioread==3.1.0 ; sys_platform == 'darwin'\n"
    after = ("certifi==2026.11.20\nnumpy==2.5.4\naudioread==3.1.0 ; sys_platform == 'darwin'\n"
             "omegaconf==2.4.0\n")
    assert load().moved(before, after) == [("certifi", "2026.10.23", "2026.11.20"),
                                           ("omegaconf", "new", "2.4.0")]


def test_every_place_of_the_version_is_this_repositorys(tmp_path: Path) -> None:
    bump = load()
    for name in bump.PLACES:
        (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / name).write_text((ROOT / name).read_text("utf-8"), "utf-8")
    bump.set_version(tmp_path, "9.9.9")
    for name in bump.PLACES:
        assert "9.9.9" in (tmp_path / name).read_text("utf-8")


def test_a_file_without_its_version_stops_the_release(tmp_path: Path) -> None:
    bump = load()
    for name in bump.PLACES:
        (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / name).write_text("nothing here", "utf-8")
    with pytest.raises(SystemExit):
        bump.set_version(tmp_path, "9.9.9")


def test_the_entry_goes_first_under_the_title(tmp_path: Path) -> None:
    (tmp_path / "CHANGELOG.md").write_text("# Changelog\n\n## 1.1.32 (2026-11-26)\n\n- old\n")
    notes = load().add_entry(tmp_path, "1.1.33", [("certifi", "1", "2")])
    text = (tmp_path / "CHANGELOG.md").read_text()
    assert text.startswith("# Changelog\n\n## 1.1.33 (")
    assert text.index("1.1.33") < text.index("1.1.32")
    assert notes.startswith("- **Libraries brought up to date** (1 of them)")
    assert "certifi 1 to 2" in notes


def test_a_skill_for_this_repository_never_holds_a_library_release(
        monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.syspath_prepend(str(ROOT / "scripts"))
    auto = importlib.import_module("auto_release")
    changed = ".claude/skills/release/SKILL.md\ntarjim/constraints.txt\ntarjim/update.py"
    monkeypatch.setattr(auto, "run", lambda *command: changed)
    assert auto.unreleased("1.1.41") == (["tarjim/constraints.txt"], ["tarjim/update.py"])
