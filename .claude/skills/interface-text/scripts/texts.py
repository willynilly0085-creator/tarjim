"""The interface's language files: reading, checking and changing them (interface_text.py)."""
import json
import re
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[4]
FILES = {"page": "tarjim/web/i18n/{}.json",
         "extension": "tarjim/extension/_locales/{}/messages.json"}
CODE = {"page": ("tarjim/web/*.js", "tarjim/web/*.html", "tarjim/phone/*.py"),
        "extension": ("tarjim/extension/*.js", "tarjim/extension/*.html")}
READ = re.compile(r"""\b(?:t|say)\(["']([\w.-]+)["']|data-(?:t|i18n)(?:-\w+)?="([\w.-]+)\"""")
SLOT = {"page": re.compile(r"\{\w+\}"), "extension": re.compile(r"\$\w+\$")}
EMOJI = re.compile("[\U0001F300-\U0001FAFF☀-➿]")

Table = dict[str, Any]
Tables = dict[str, Table]


class Refused(Exception):
    """The change is incomplete or would leave a language wrong."""


def load(root: Path, surface: str) -> Tables:
    """Every language's table, English first."""
    before, after = FILES[surface].split("{}")
    found = {path.relative_to(root).as_posix()[len(before):-len(after)]: path
             for path in root.glob(FILES[surface].format("*"))}
    return {code: json.loads(found[code].read_text(encoding="utf-8"))
            for code in sorted(found, key=lambda code: (code != "en", code))}


def save(root: Path, surface: str, tables: Tables) -> None:
    for code, table in tables.items():
        text = json.dumps(table, ensure_ascii=False, indent=2) + "\n"
        (root / FILES[surface].format(code)).write_text(text, encoding="utf-8", newline="\n")


def words(entry: Any) -> str:
    return str(entry["message"] if isinstance(entry, dict) else entry)


def undeclared(entry: Any) -> list[str]:
    """Extension slots with no `placeholders` row: they would all show the first value."""
    if not isinstance(entry, dict):
        return []
    declared = entry.get("placeholders", {})
    return [slot for slot in SLOT["extension"].findall(words(entry))
            if slot.strip("$").lower() not in declared]


def entry_problems(surface: str, english: Any, entry: Any) -> list[str]:
    text, slots = words(entry), SLOT[surface]
    found = []
    if words(english).strip() and not text.strip():
        found.append("is empty")
    if sorted(slots.findall(text)) != sorted(slots.findall(words(english))):
        found.append(f"needs the slots {slots.findall(words(english))}")
    if undeclared(entry):
        found.append(f"has undeclared slots {undeclared(entry)}")
    if EMOJI.search(text):
        found.append("has an emoji")
    return found


def problems(surface: str, tables: Tables) -> list[str]:
    english, found = tables["en"], []
    for code, table in tables.items():
        found += [f"{surface}:{key} [{code}] is missing" for key in english if key not in table]
        found += [f"{surface}:{key} [{code}] is not in English" for key in table
                  if key not in english]
        shared = [key for key in english if key in table]
        if shared != [key for key in table if key in english]:
            found.append(f"{surface} [{code}] keys are not in the English order")
        found += [f"{surface}:{key} [{code}] {problem}" for key in shared
                  for problem in entry_problems(surface, english[key], table[key])]
    return found


def unknown_keys(root: Path, surface: str, english: Table) -> list[str]:
    """Keys the code names outright that no language file has."""
    found = []
    for path in sorted(path for pattern in CODE[surface] for path in root.glob(pattern)):
        for match in READ.finditer(path.read_text(encoding="utf-8")):
            key = match[1] or match[2]
            if key not in english:
                found.append(f"{surface}:{key} is used in {path.name} but has no text")
    return found


def untranslated(tables: Tables) -> dict[str, list[str]]:
    """Keys whose text is the English one, with the languages; names and units belong here."""
    same = {key: [code for code, table in tables.items()
                  if code != "en" and words(table.get(key, "")) == words(entry)]
            for key, entry in tables["en"].items() if words(entry).strip()}
    return {key: codes for key, codes in same.items() if codes}


def twins(surface: str, key: str, both: dict[str, Tables]) -> list[str]:
    """Texts of the other surface that say the same in English."""
    other = "extension" if surface == "page" else "page"
    english = words(both[surface]["en"].get(key, ""))
    return [f"{other}:{name}" for name, entry in both[other]["en"].items()
            if english and words(entry) == english]


def placed(table: Table, key: str, entry: Any, after: str) -> Table:
    if key in table or not after:
        return {**table, key: entry}
    rows = list(table.items())
    at = list(table).index(after) + 1
    return dict([*rows[:at], (key, entry), *rows[at:]])


def complete(surface: str, key: str, change: Table, tables: Tables) -> None:
    given, after = change["text"], change.get("after", "")
    if strange := sorted(set(given) - set(tables)):
        raise Refused(f"{surface}:{key} names unknown languages {strange}")
    if after and after not in tables["en"]:
        raise Refused(f"{surface}:{key} cannot follow {after}, which does not exist")
    whole = key not in tables["en"] or "en" in given
    if whole and (left := [code for code in tables if code not in given]):
        raise Refused(f"{surface}:{key} is missing {left}")


def entry_for(surface: str, old: Any, text: str, slots: list[str]) -> Any:
    if surface == "page":
        return text
    declared = {name.lower(): {"content": f"${at}"} for at, name in enumerate(slots, 1)}
    kept = {name: value for name, value in (old or {}).items() if name != "message"}
    return {"message": text, **kept, **({"placeholders": declared} if declared else {})}


def changed(surface: str, tables: Tables, changes: Table) -> Tables:
    for key, change in changes.items():
        complete(surface, key, change, tables)
        for code, text in change["text"].items():
            entry = entry_for(surface, tables[code].get(key), text, change.get("slots", []))
            tables[code] = placed(tables[code], key, entry, change.get("after", ""))
    return tables


def set_texts(root: Path, changes: dict[str, Table]) -> list[str]:
    """Write the changes everywhere, or raise Refused with every file untouched."""
    if strange := sorted(set(changes) - set(FILES)):
        raise Refused(f"unknown parts {strange}; use {list(FILES)}")
    before = {surface: load(root, surface) for surface in FILES}
    pairs = [(surface, key, twin) for surface, keys in changes.items() for key in keys
             for twin in twins(surface, key, before)]
    after = {surface: changed(surface, dict(before[surface]), changes[surface])
             for surface in changes}
    if wrong := [line for surface in after for line in problems(surface, after[surface])]:
        raise Refused("\n".join(wrong))
    for surface, tables in after.items():
        save(root, surface, tables)
    notes = [f"same words before this change, change it too? {surface}:{key} = {twin}"
             for surface, key, twin in pairs
             if twin.split(":", 1)[1] not in changes.get(twin.split(":", 1)[0], {})]
    return notes + [f"still the English text: {surface}:{key} {codes}"
                    for surface, keys in changes.items()
                    for key, codes in untranslated(after[surface]).items() if key in keys]
