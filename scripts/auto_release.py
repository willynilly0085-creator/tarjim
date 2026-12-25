"""Release by itself the library versions the weekly workflow merged (2026-11-30: the owner asked
that libraries reach people without anyone pushing a file by hand).

Run every day on the owner's Mac by its scheduled task (com.tarjim.auto-release), the only machine
that holds the release key. It works in its own worktree, never in ~/tarjim, which the engine
runs from. It releases only when every change since the last release is a library move (or the
workflows, tests and notes), so nothing the owner has not released reaches people; then it runs
ruff, mypy and pytest against the new versions here, bumps the version, has Mozilla sign the
add-on, signs the update with the Keychain key and publishes. The owner hears each outcome on
the phone bot, and nothing at all when no library moved.

    python -P scripts/auto_release.py
"""
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

WORK = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(WORK), str(WORK / "scripts")]

import release_bump  # noqa: E402

HOME = Path.home()
MODELS = HOME / "tarjim" / ".models"
STATE = HOME / ".tarjim" / "auto-release.json"
# Changes that never alter what people run: notes, tests, workflows, the skills for working on
# this repository and these owner's tools.
QUIET = ("docs/", "tests/", ".github/", ".claude/", "scripts/auto_release.py",
         "scripts/release_bump.py", "scripts/mozilla_number.py", "scripts/library_report.py",
         "scripts/github_numbers.py", "scripts/pins.py")
HEAVY = ("pytest", "scripts/real", "scripts/synth")


def run(*command: str, env: dict[str, str] | None = None) -> str:
    done = subprocess.run(command, cwd=WORK, capture_output=True, text=True,
                          env={**os.environ, **(env or {})}, check=False)
    if done.returncode:
        tail = (done.stdout + done.stderr).strip().splitlines()[-5:]
        raise RuntimeError(f"{' '.join(command[:3])}: " + " | ".join(tail))
    return done.stdout.strip()


def tell(text: str) -> None:
    import library_report

    library_report.send(text)


def fresh() -> str:
    """The worktree at the newest master; returns the last release's version."""
    run("git", "fetch", "-q", "--tags", "origin", "master")
    run("git", "reset", "-q", "--hard", "origin/master")
    run("git", "clean", "-q", "-fdx", "-e", ".venv")
    return run("gh", "release", "view", "--json", "tagName", "-q", ".tagName").lstrip("v")


def unreleased(last: str) -> tuple[list[str], list[str]]:
    """The pin files that moved since the last release, and the other changes that block it."""
    files = run("git", "diff", "--name-only", f"v{last}", "HEAD").splitlines()
    pinned = [f for f in files if f in release_bump.PINNED]
    others = [f for f in files if f not in release_bump.PINNED and not f.startswith(QUIET)]
    return pinned, others


def told_once(key: str) -> bool:
    """True the first time a blocked master is seen, so the owner hears it once, not daily."""
    seen = json.loads(STATE.read_text()) if STATE.exists() else {}
    if seen.get("blocked") == key:
        return False
    STATE.write_text(json.dumps({"blocked": key}))
    return True


def busy() -> bool:
    found = subprocess.run(["pgrep", "-f", "|".join(HEAVY)], capture_output=True, text=True,
                           check=False)
    return bool(found.stdout.strip())


def gates() -> None:
    tools = HOME / ".local" / "bin"
    env = {"HF_HOME": str(MODELS), "TARJIM_FFMPEG": str(tools / "ffmpeg"),
           "TARJIM_FFPROBE": str(tools / "ffprobe"), "VIRTUAL_ENV": str(WORK / ".venv")}
    run("uv", "venv", "-q", "--allow-existing", "--python", "3.12", ".venv")
    run("uv", "pip", "install", "-q", "-c", "tarjim/constraints.txt", "--overrides",
        "tarjim/overrides.txt", "-e", ".[dev]", env=env)
    python = str(WORK / ".venv" / "bin" / "python")
    for check in (["ruff", "check", "tarjim", "tests"], ["mypy", "tarjim"], ["pytest", "-q"]):
        run(python, "-m", *check, env=env)


def number(last: str) -> str:
    import mozilla_number

    version = release_bump.following(last)
    while not mozilla_number.free(version):
        version = release_bump.following(version)
    return version


def bump(last: str) -> tuple[str, str]:
    """The new version written everywhere; returns it and the changelog's lines."""
    before = "\n".join(run("git", "show", f"v{last}:{name}") for name in release_bump.PINNED)
    after = "\n".join((WORK / name).read_text("utf-8") for name in release_bump.PINNED)
    libraries = release_bump.moved(before, after)
    version = number(last)
    release_bump.set_version(WORK, version)
    run(sys.executable, "-P", "scripts/firefox_addon.py", "--updates")
    notes = release_bump.add_entry(WORK, version, libraries)
    return version, notes


def publish(version: str, notes: str) -> None:
    tag = f"v{version}"
    run("git", "commit", "-q", "-am", f"{version}: تحديث المكتبات بعد اختبارها، بنفسه")
    run("git", "push", "-q", "origin", "HEAD:master")
    run("git", "tag", tag)
    run("git", "push", "-q", "origin", tag)
    folder = Path(tempfile.mkdtemp(prefix="tarjim-release-"))
    addon = run(sys.executable, "-P", "scripts/firefox_addon.py").splitlines()[-1]
    # release_files imports release_key beside it, which -P leaves off the path (2026-12-02)
    files = run(sys.executable, "-P", "scripts/release_files.py", tag, str(folder),
                env={"PYTHONPATH": str(WORK / "scripts")}).splitlines()
    run("gh", "release", "create", tag, "--title", version, "--notes", notes, addon, *files)


def release() -> str | None:
    """What the owner is told, or None when there is nothing to say."""
    last = fresh()
    pinned, others = unreleased(last)
    print(f"{time.strftime('%F %T')} last {last}; libraries moved: {pinned}; others: {others}",
          flush=True)  # what was decided, in the task's log (2026-12-05: two runs left no trace)
    if not pinned:
        return None
    if others:
        head = run("git", "rev-parse", "HEAD")
        return (f"المكتبات الجديدة ما نزلت بإصدار: فيه تعديلات ثانية ما انطلقت بعد "
                f"({', '.join(others[:5])}). أطلقها بنفسك.") if told_once(head) else None
    if busy():
        print("a heavy run is going on this Mac: tried again tomorrow", flush=True)
        return None
    gates()
    version, notes = bump(last)
    publish(version, notes)
    return f"طلع إصدار {version} بنفسه: المكتبات تحدثت بعد ما نجحت الفحوص هنا وفي قيت هب."


def main() -> int:
    try:
        said = release()
    except Exception as error:  # the owner hears why, the next day's run tries again
        tell(f"الإصدار التلقائي للمكتبات وقف: {error}"[:1500])
        return 1
    if said:
        tell(said)
    return 0


if __name__ == "__main__":
    sys.exit(main())
