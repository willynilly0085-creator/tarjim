"""The edits of a release that only moves libraries, made by scripts/auto_release.py: the version
in the four places that carry it, and the changelog entry naming each library that moved.
"""
import re
import textwrap
from datetime import date
from pathlib import Path

PLACES = {
    "pyproject.toml": r'(?m)^(version = ")([\d.]+)(")',
    "tarjim/__init__.py": r'(__version__ = ")([\d.]+)(")',
    ".claude-plugin/plugin.json": r'("version": ")([\d.]+)(")',
    "tarjim/extension/manifest.json": r'("version": ")([\d.]+)(")',
}
PIN = re.compile(r"^([A-Za-z0-9_.\-]+)==([^\s;]+)\s*(;.*)?$")
PINNED = ("tarjim/constraints.txt", "tarjim/overrides.txt")
HEAD = "# Changelog\n\n"


def following(version: str) -> str:
    major, minor, patch = (int(part) for part in version.split("."))
    return f"{major}.{minor}.{patch + 1}"


def set_version(root: Path, version: str) -> None:
    for name, pattern in PLACES.items():
        path = root / name
        text, count = re.subn(pattern, rf"\g<1>{version}\g<3>", path.read_text("utf-8"), count=1)
        if count != 1:
            raise SystemExit(f"no version found in {name}")
        path.write_text(text, encoding="utf-8", newline="\n")


def pins(text: str) -> dict[str, str]:
    """name -> version (versions joined when platforms pin it differently)."""
    found: dict[str, set[str]] = {}
    for line in text.splitlines():
        match = PIN.match(line.strip())
        if match:
            found.setdefault(match[1].lower(), set()).add(match[2])
    return {name: "/".join(sorted(versions)) for name, versions in found.items()}


def moved(before: str, after: str) -> list[tuple[str, str, str]]:
    """(library, old version, new version) for each one that changed or came in."""
    old, new = pins(before), pins(after)
    return [(name, old.get(name, "new"), version) for name, version in sorted(new.items())
            if old.get(name) != version]


def entry(version: str, libraries: list[tuple[str, str, str]]) -> str:
    listed = ", ".join(f"{name} {was} to {now}" for name, was, now in libraries)
    said = (f"**Libraries brought up to date** ({len(libraries)} of them), released by itself "
            "once the checks passed on Windows, Linux and the owner's Mac and no known "
            f"vulnerability was found: {listed}.")
    wrapped = textwrap.fill(said, width=98, initial_indent="- ", subsequent_indent="  ",
                            break_on_hyphens=False)
    return f"## {version} ({date.today().isoformat()})\n\n{wrapped}\n\n"


def add_entry(root: Path, version: str, libraries: list[tuple[str, str, str]]) -> str:
    path = root / "CHANGELOG.md"
    text = path.read_text("utf-8")
    if not text.startswith(HEAD):
        raise SystemExit("CHANGELOG.md does not start as expected")
    written = entry(version, libraries)
    path.write_text(HEAD + written + text[len(HEAD):], encoding="utf-8", newline="\n")
    return written.split("\n\n", 1)[1].strip()
