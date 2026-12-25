"""Add, change and check tarjim's interface texts in every language at once.

    python interface_text.py check [--untranslated]
    python interface_text.py find WORDS
    python interface_text.py show page:err_key
    python interface_text.py set changes.json

`set` builds every table first and writes nothing when one of them would be wrong.
"""
import argparse
import json
import sys
from pathlib import Path

import texts


def check(root: Path, every: bool) -> int:
    wrong: list[str] = []
    for surface in texts.FILES:
        tables = texts.load(root, surface)
        wrong += texts.problems(surface, tables)
        wrong += texts.unknown_keys(root, surface, tables["en"])
        same = texts.untranslated(tables)
        print(f"{surface}: {len(tables)} languages, {len(tables['en'])} texts, "
              f"{len(same)} the same as English somewhere")
        if every:
            print(*(f"  {surface}:{key} {' '.join(codes)}" for key, codes in same.items()),
                  sep="\n")
    print(*(wrong or ["nothing missing"]), sep="\n")
    return 1 if wrong else 0


def find(root: Path, sought: str) -> int:
    for surface in texts.FILES:
        tables = texts.load(root, surface)
        for key, entry in tables["en"].items():
            said = [key, *(texts.words(table.get(key, "")) for table in tables.values())]
            if any(sought.casefold() in text.casefold() for text in said):
                print(f"{surface}:{key}  {texts.words(entry)}")
    return 0


def show(root: Path, name: str) -> int:
    surface, _, key = name.partition(":")
    both = {part: texts.load(root, part) for part in texts.FILES}
    if surface not in both or key not in both[surface]["en"]:
        raise texts.Refused(f"no text named {name}; write it as page:key or extension:key")
    for code, table in both[surface].items():
        print(f"{code}  {texts.words(table[key]) if key in table else '(missing)'}")
    print("same words in English:", *(texts.twins(surface, key, both) or ["none"]))
    return 0


def write(root: Path, source: str) -> int:
    changes = json.loads(Path(source).read_text(encoding="utf-8"))
    notes = texts.set_texts(root, changes)
    print(*(f"written {surface}:{key}" for surface, keys in changes.items() for key in keys),
          *notes, sep="\n")
    return 0


def asked() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--root", type=Path, default=texts.ROOT)
    actions = parser.add_subparsers(dest="action", required=True)
    actions.add_parser("check").add_argument("--untranslated", action="store_true")
    actions.add_parser("find").add_argument("words")
    actions.add_parser("show").add_argument("name")
    actions.add_parser("set").add_argument("changes")
    return parser.parse_args()


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")  # type: ignore[union-attr]
    given = asked()
    try:
        if given.action == "check":
            return check(given.root, given.untranslated)
        if given.action == "find":
            return find(given.root, given.words)
        return (show(given.root, given.name) if given.action == "show"
                else write(given.root, given.changes))
    except texts.Refused as refusal:
        print(f"refused, no file was changed:\n{refusal}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
