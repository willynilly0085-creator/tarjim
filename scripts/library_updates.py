"""Which of tarjim's tested libraries have a newer version, for the owner's daily report
(library_report.py), told apart (2026-12-30, on his word): those the next move of the pins takes,
found by working that move out as scripts/pins.py does, and those that wait for something else, a
library that does not accept the new version yet or a newer Python, each with what it waits for."""
import re
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from importlib import metadata
from pathlib import Path
from typing import NamedTuple

import requests
from packaging.requirements import InvalidRequirement, Requirement

from scripts import pins
from tarjim.pins import FILE, canonical
from tarjim.pins import python as target_python

LINE = re.compile(r"^([A-Za-z0-9_.-]+)==([^\s;]+)\s*(?:;\s*(.+))?$")
TIMEOUT = 20
OUR_MINOR = int(target_python().split(".")[1])  # the minor of the Python tarjim runs on
READY = "مكتبات تتحدث مع الإصدار الجاي بعد الاختبار"
WAITING = "مكتبات تنتظر غيرها، وما تحتاج منك شي"
UNKNOWN = "مكتبات لها نسخة أحدث (ما قدرت أعرف أيها ينفع يتحدث الحين)"


class Pinned(NamedTuple):
    name: str
    version: str
    where: str  # the machines this line is for; "" for all


def numbers(version: str) -> tuple[int, ...]:
    return tuple(int(n) for n in re.findall(r"\d+", version)[:4])


def read(text: str) -> list[Pinned]:
    return [Pinned(m[1], m[2], m[3] or "") for line in text.splitlines()
            if (m := LINE.match(line.strip()))]


def pypi(name: str) -> tuple[str, str]:
    """The newest version and the Pythons it supports."""
    try:
        info = requests.get(f"https://pypi.org/pypi/{name}/json", timeout=TIMEOUT).json()["info"]
    except (requests.RequestException, ValueError, KeyError):
        return "", ""
    return str(info.get("version") or ""), str(info.get("requires_python") or "")


def moved() -> dict[tuple[str, str], str]:
    """The versions the next move would pin, by library and machine; the pins stay as they are."""
    with tempfile.TemporaryDirectory() as folder:
        out = Path(folder) / "moved.txt"
        pins.compile_pins(["--upgrade"], Path(folder), out)
        return {(one.name, one.where): one.version for one in read(out.read_text("utf-8"))}


def refuses(line: str, name: str, version: str) -> bool:
    try:
        wanted = Requirement(line)
    except InvalidRequirement:
        return False
    here = wanted.marker is None or wanted.marker.evaluate({"extra": ""})
    return (here and canonical(wanted.name) == canonical(name)
            and not wanted.specifier.contains(version, prereleases=True))


def holders(name: str, version: str) -> list[str]:
    """The installed libraries that do not accept it yet."""
    return sorted({str(one.metadata["Name"]) for one in metadata.distributions()
                   if any(refuses(line, name, version) for line in one.requires or [])})


def why(one: Pinned, newest: str, supported: str) -> str:
    """What it waits for."""
    found = re.search(r">=\s*3\.(\d+)", supported)
    if found and int(found[1]) > OUR_MINOR:
        return f"تنتظر بايثون 3.{found[1]}"
    if one.where and any(other.name == one.name and other.version == newest
                         for other in read(FILE.read_text("utf-8"))):
        return "نسخة أجهزة أقدم، والباقي محدّث"
    if canonical(one.name) in pins.HELD:
        return "موقفينها عمداً"  # why is said beside HELD
    held = holders(one.name, newest)
    return f"تنتظر {' و'.join(held[:2])}" if held else "ما تتوافق مع الباقي للحين"


def behind() -> list[tuple[Pinned, str, str]]:
    """The pins with a newer version out, with it and the Pythons it supports."""
    have = read(FILE.read_text("utf-8"))
    with ThreadPoolExecutor(max_workers=16) as pool:
        newest = list(pool.map(pypi, [one.name for one in have]))
    return [(one, new, supported) for one, (new, supported) in zip(have, newest, strict=True)
            if new and numbers(new) > numbers(one.version)]


def updates() -> dict[str, list[str]]:
    """The lines of the report, under the title of each kind. When the move cannot be worked out
    they are all under one that says so."""
    late = behind()
    try:
        then = moved() if late else {}
    except (OSError, subprocess.SubprocessError):
        return {UNKNOWN: [f"{one.name} {one.version} ← {new}" for one, new, _ in late]}
    lines: dict[str, list[str]] = {READY: [], WAITING: []}
    for one, new, supported in late:
        to = then.get((one.name, one.where), one.version)
        if numbers(to) > numbers(one.version):
            lines[READY].append(f"{one.name} {one.version} ← {to}")
        else:
            lines[WAITING].append(
                f"{one.name} {one.version} ← {new} ({why(one, new, supported)})")
    return lines
