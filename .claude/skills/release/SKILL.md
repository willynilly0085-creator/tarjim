---
name: release
description: Prepare a tarjim release for the owner to publish - pick the next version, write it in every file that carries it, write the CHANGELOG entry, run the gates, and stop before publishing. Use when asked to prepare, cut or bump a release or version of this repository (جهّز إصدار، ارفع رقم الإصدار، حدّث الـ CHANGELOG). Not for using tarjim to translate a video.
---

# Preparing a release

This ends with a commit on a branch and a hand-off to the owner. **It never publishes**: no push to
`master`, no merge, no tag, no `gh release`, no `scripts/firefox_addon.py` without `--updates`, no
`scripts/release_files.py`, no `scripts/auto_release.py`. A release is signed with a key that exists
only in the Keychain of the owner's Mac, and Mozilla signs a version number once, so a wrong step
cannot be taken back. Never ask for the signing key or the `AMO_JWT_*` keys, and never create them.

Talk to the owner in their language. The CHANGELOG is in English.

## 1. See what is being released

```bash
git status --short                      # must be empty: stop and ask if it is not
git fetch --tags origin master
LAST=$(git tag --list 'v*' --sort=-v:refname | head -1); echo "$LAST"
git log --oneline "$LAST"..HEAD
git diff --stat "$LAST"..HEAD
```

- Work on the branch that holds the change, brought up to date with `origin/master`; when the
  changes are already on `master`, start a new branch from it. A release usually goes in the same
  pull request as its change.
- Nothing since `$LAST`: say so and stop.
- `tarjim/__init__.py` already ahead of `$LAST`: a release was prepared and not published. Say so,
  and do not bump again.
- Only `tarjim/constraints.txt` or `tarjim/overrides.txt` moved (notes, tests and workflows aside):
  the Mac releases that by itself every day (`scripts/auto_release.py`). Say so, and go on only if
  the owner wants it now.

## 2. Write the version

The next version moves the last number (1.1.41 to 1.1.42) unless the owner names another.

```bash
VERSION=1.1.42
python3 - "$VERSION" <<'PY'
import sys
from pathlib import Path
sys.path.insert(0, "scripts")
import release_bump
release_bump.set_version(Path("."), sys.argv[1])
PY
python3 scripts/firefox_addon.py --updates
git diff --stat
```

Exactly five files change: `pyproject.toml`, `tarjim/__init__.py`, `.claude-plugin/plugin.json`,
`tarjim/extension/manifest.json` (the four in `release_bump.PLACES`) and `firefox-updates.json`.
Do not edit them by hand.

Mozilla may already hold the number (1.1.11 and 1.1.22 were lost that way). Only where
`AMO_JWT_ISSUER` and `AMO_JWT_SECRET` are already set, ask it; anywhere else leave the check to the
hand-off:

```bash
python3 -c 'import sys; sys.path.insert(0, "scripts"); import mozilla_number; print(mozilla_number.free(sys.argv[1]))' "$VERSION"
```

`False`: take the next number and write the version again.

## 3. Write the CHANGELOG entry

Put it first, right under `# Changelog`, dated in the owner's time (`TZ=Asia/Riyadh date +%F`):

```markdown
## 1.1.42 (2026-12-26)

- **What the person now gets, as a sentence.** What was wrong or missing, what happens now, and
  what stays as it was. Wrapped at 98 characters, two spaces under the dash.
```

- Write for people who use tarjim, not for developers: no file names, no function names.
- Take each claim and number from the diff, the pull request or `docs/decisions.md`. Never invent a
  measurement.
- One bullet for each change a person can notice. Tests, workflows and refactors get none.
- Libraries that moved share one bullet, "**Libraries brought up to date** (N of them)", with each
  as `name old to new`; `release_bump.moved(before, after)` lists them from the two pin files.
- These lines are also the release's notes on GitHub, word for word.

A decision or measurement not recorded yet gets a dated line at the end of `docs/decisions.md`
(append only). A bump alone needs none.

## 4. Run the gates

```bash
ruff check tarjim tests
mypy tarjim
pytest -q
```

Use an environment with the tested versions, as `.github/workflows/ci.yml` installs them. All three
must pass. On a failure, find out if it also fails on `$LAST`, report it with its output, and do not
call the release ready. Never skip or loosen a test. A gate that could not run here is reported as
not run, never as passed.

`tests/test_update.py` and `tests/test_firefox_signed.py` fail when one of the five files is behind.

## 5. Commit, then stop

Commit on the branch with a subject that ends in `; version X.Y.Z`. Push it and open a pull request
if that is how this session works. Then look at the checks on GitHub, not only at the local run.

**Stop here**, also when everything is green and also when asked only to "make a release". Give the
owner: the version, the CHANGELOG entry, each gate's result, whether Mozilla's number was checked,
and these steps to run on the Mac, in its own session (not over ssh, which cannot read the
Keychain), with the version filled in:

- after the pull request is merged and its checks are green;
- in a clean checkout of this repository that is not `~/tarjim` (the engine runs from there), with
  the project's environment active.

The parentheses keep a failed step from running the next one, or closing the terminal.

```bash
(
set -euo pipefail
V=1.1.42
git fetch --tags origin master && git checkout --detach origin/master
grep -q "\"$V\"" tarjim/__init__.py
python -c 'import sys; sys.path.insert(0, "scripts"); import mozilla_number; sys.exit(not mozilla_number.free(sys.argv[1]))' "$V"
OUT=$(mktemp -d)
awk -v v="$V" '/^## /{on=($2==v); next} on' CHANGELOG.md > "$OUT/notes.md"
git tag "v$V" && git push origin "v$V"
ADDON=$(python scripts/firefox_addon.py | tail -1)
python scripts/release_files.py "v$V" "$OUT/files"
gh release create "v$V" --title "$V" --notes-file "$OUT/notes.md" "$ADDON" "$OUT"/files/*
)
```

Tell the owner to publish soon after merging: Firefox reads `firefox-updates.json` from `master`, so
until the release exists its update link leads nowhere. The release must carry six files:
`install.sh`, `tarjim-windows.zip`, `tarjim-update.zip`, `tarjim-release.json`,
`tarjim-release.sig` and `tarjim-firefox.xpi`.
