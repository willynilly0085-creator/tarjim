"""Keys on macOS, kept through Apple's own `security` tool instead of the keyring library.

An item the keyring library saves trusts only the Python that saved it. tarjim keeps its Python
current (python_update.py), and to the keychain each new patch is a new program: every key read
then waits for the login password in a box that nobody may be at. On 2026-12-20 the owner's
mention guard waited three minutes on that box and dropped a request, and his phone bot asked
again with every link. An item `security` saves trusts that tool, which the system signs and
keeps, so no Python update asks again. The value is saved as hex text, since the tool prints a
password that is not plain ASCII as hex and the two could not be told apart when read.

A key the keyring library saved earlier is read through it once (the last box, if the Python
changed since), then saved here, so each key moves by itself the first time it is read."""
import contextlib
import subprocess
from pathlib import Path
from typing import Any

TOOL = "/usr/bin/security"
SECONDS = 30


def present() -> bool:
    return Path(TOOL).is_file()


def place(service: str) -> str:
    """The keychain service of the moved keys, apart from the keyring library's own items."""
    return f"{service} (mac)"


def quoted(text: str) -> str:
    return '"' + text.replace("\\", "\\\\").replace('"', '\\"') + '"'


def tool(*arguments: str, given: str = "") -> subprocess.CompletedProcess[str]:
    return subprocess.run([TOOL, *arguments], input=given, capture_output=True, text=True,
                          timeout=SECONDS, check=False)


def saved(service: str, name: str) -> str | None:
    """The key, None when it was never moved here. The value travels on the tool's output."""
    done = tool("find-generic-password", "-s", place(service), "-a", name, "-w")
    if done.returncode != 0:
        return None
    try:
        return bytes.fromhex(done.stdout.strip()).decode("utf-8")
    except ValueError:
        return None


def save(service: str, name: str, value: str) -> None:
    """Through the tool's own command reader, so the key never shows in the process list."""
    line = (f"add-generic-password -U -s {quoted(place(service))} -a {quoted(name)} "
            f"-w {value.encode('utf-8').hex()}\n")
    if tool("-i", given=line).returncode != 0:
        raise OSError("the macOS keychain did not save the key")


class Keychain:
    """The keyring library's two calls, as vault.py makes them."""

    def __init__(self, old: Any | None) -> None:
        self.old = old

    def get_password(self, service: str, name: str) -> str | None:
        found = saved(service, name)
        if found is not None or self.old is None:
            return found
        value = self.old.get_password(service, name)
        if not value:
            return None
        with contextlib.suppress(OSError, subprocess.SubprocessError):
            save(service, name, str(value))  # when it fails, read through the old item again
        return str(value)

    def set_password(self, service: str, name: str, value: str) -> None:
        save(service, name, value)
