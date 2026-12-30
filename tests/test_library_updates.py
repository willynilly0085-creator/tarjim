"""The daily report tells what the next move takes from what waits for another library."""
import subprocess
from pathlib import Path

import pytest

from scripts import library_updates as updates
from scripts import pins

PINS = """# tested
alpha==1.0
beta==2.5
gamma==3.0
delta==4.0 ; sys_platform == 'darwin'
delta==4.1 ; sys_platform != 'darwin'
epsilon==1.0
same==1.0
"""
NEWEST = {"alpha": ("1.2", ""), "beta": ("2.6", ">=3.10"), "gamma": ("3.1", ">=3.99"),
          "delta": ("4.1", ""), "epsilon": ("2.0", ""), "same": ("1.0", "")}


@pytest.fixture(autouse=True)
def pinned(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    file = tmp_path / "constraints.txt"
    file.write_text(PINS, encoding="utf-8")
    monkeypatch.setattr(updates, "FILE", file)
    monkeypatch.setattr(updates, "pypi", NEWEST.__getitem__)
    monkeypatch.setattr(updates, "holders", lambda name, _v: ["numba"] if name == "beta" else [])
    monkeypatch.setattr(pins, "HELD", {"epsilon": "<2"})
    return file


def test_what_can_move_and_what_waits_are_told_apart(
        pinned: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    def move(extra: list[str], _folder: Path, out: Path) -> None:
        assert extra == ["--upgrade"] and out != pinned
        out.write_text(PINS.replace("alpha==1.0", "alpha==1.1"), encoding="utf-8")

    monkeypatch.setattr(pins, "compile_pins", move)
    assert updates.updates() == {
        updates.READY: ["alpha 1.0 ← 1.1"],
        updates.WAITING: ["beta 2.5 ← 2.6 (تنتظر numba)", "gamma 3.0 ← 3.1 (تنتظر بايثون 3.99)",
                          "delta 4.0 ← 4.1 (نسخة أجهزة أقدم، والباقي محدّث)",
                          "epsilon 1.0 ← 2.0 (موقفينها عمداً)"]}
    assert pinned.read_text(encoding="utf-8") == PINS


def test_a_move_that_cannot_be_worked_out_still_lists_them(
        monkeypatch: pytest.MonkeyPatch) -> None:
    def broken(*_: object) -> None:
        raise subprocess.CalledProcessError(1, "uv")

    monkeypatch.setattr(pins, "compile_pins", broken)
    found = updates.updates()
    assert list(found) == [updates.UNKNOWN] and len(found[updates.UNKNOWN]) == 5


@pytest.mark.parametrize(("line", "refused"), [
    ("numpy<2.6,>=1.22", True), ("NumPy>=1.22", False), ("scipy<1", False),
    ("numpy<2; sys_platform == 'nowhere'", False), ("numpy<2; extra == 'old'", False),
    ("not a requirement !!", False)])
def test_who_does_not_accept_a_version(line: str, refused: bool) -> None:
    assert updates.refuses(line, "numpy", "2.6.0") is refused
