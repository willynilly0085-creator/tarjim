"""The macOS LaunchAgent that starts tarjim's engine at sign-in and again whenever it stopped.

It runs a few lines of /bin/sh that start the engine, as the script in Windows' Startup folder
does. Until 2026-12-22 it ran the engine itself, once: an engine closed by mistake stayed closed
until the next sign-in, and the phone bot with it. launchd also remembers the signature of the
program an agent names, so after a Python update it refused to start the engine again ("Launch
Constraint Violation"); /bin/sh belongs to the system and no Python update changes it.
"""
import plistlib
from pathlib import Path
from typing import Any

from tarjim.config import HOME

LABEL = "com.tarjim.server"
SHELL = "/bin/sh"
PORT = 17653  # the engine's own (server/app.py); a test keeps the two the same
# $0 is the Python, $1 the agent's own file: with that gone (turned off on the page) it ends. An
# engine that restarted itself runs outside this script, so the port says whether one is there.
# Five minutes between looks, as on Windows, leave an update the time to replace the engine.
WATCH = f"""pause=60
"$0" -P -m tarjim.server
while sleep $pause; do
  pause=300
  [ -f "$1" ] || exit 0
  /usr/bin/nc -z 127.0.0.1 {PORT} >/dev/null 2>&1 && continue
  echo "$(date): the engine was not running; starting it again"
  "$0" -P -m tarjim.server
done
"""


def mac_path() -> str:
    """launchd gives a program only /usr/bin:/bin:/usr/sbin:/sbin: the places uv, the subscription
    programs and ffmpeg are put by their own installers come first (2026-11-20)."""
    home = Path.home()
    return ":".join([str(home / ".local" / "bin"), str(HOME / "tools" / "ffmpeg" / "bin"),
                     "/opt/homebrew/bin", "/usr/local/bin", "/usr/bin", "/bin", "/usr/sbin",
                     "/sbin"])


def entry() -> Path:
    return Path.home() / "Library" / "LaunchAgents" / f"{LABEL}.plist"


def program(python: str) -> list[str]:
    return [SHELL, "-c", WATCH, python, str(entry())]


def written(agent: dict[str, Any]) -> str:
    return plistlib.dumps(agent, sort_keys=False).decode("utf-8")


def mac_agent(python: str) -> str:
    log = str(HOME / "server.log")
    return written({"Label": LABEL, "ProgramArguments": program(python), "RunAtLoad": True,
                    "EnvironmentVariables": {"PATH": mac_path()},
                    "StandardOutPath": log, "StandardErrorPath": log})


def python_of(arguments: list[str]) -> str:
    """The Python an agent starts, written by this version or an older one; "" for another's."""
    if arguments[1:] == ["-P", "-m", "tarjim.server"]:
        return arguments[0]
    ours = arguments[:2] == [SHELL, "-c"] and len(arguments) == len(program(""))
    return arguments[3] if ours else ""


def renewed(text: str, python: str) -> str:
    """The agent as this version writes it, keeping what the person added (keys, a PATH); as it
    was when it is not tarjim's or starts another copy of tarjim that is still there."""
    try:
        agent = plistlib.loads(text.encode("utf-8"))
        named = python_of(agent["ProgramArguments"])
    except (plistlib.InvalidFileException, ValueError, KeyError, TypeError):
        return text
    if not named or (named != python and Path(named).exists()):
        return text
    log = str(HOME / "server.log")
    wanted = {"StandardOutPath": log, "StandardErrorPath": log, **agent,
              "ProgramArguments": program(python)}
    return text if wanted == agent else written(wanted)
