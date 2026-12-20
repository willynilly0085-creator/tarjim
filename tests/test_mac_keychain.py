import itertools
import shlex
import subprocess
from typing import Any

import pytest

from tarjim import mac_keychain, vault

BACKEND = vault.backend  # the real one, before conftest puts a memory vault in its place


class Tool:
    """Apple's `security`: what it was asked, and the items it keeps."""

    def __init__(self) -> None:
        self.items: dict[tuple[str, str], str] = {}
        self.argv: list[tuple[str, ...]] = []

    def __call__(self, *arguments: str, given: str = "") -> subprocess.CompletedProcess[str]:
        self.argv.append(arguments)
        words = shlex.split(given) if arguments == ("-i",) else list(arguments)
        option = {word: after for word, after in itertools.pairwise(words)
                  if word in ("-s", "-a", "-w")}
        if words[0] == "add-generic-password":
            self.items[(option["-s"], option["-a"])] = option["-w"]
            return subprocess.CompletedProcess(arguments, 0, "", "")
        found = self.items.get((option["-s"], option["-a"]))
        return subprocess.CompletedProcess(arguments, 0 if found else 44, f"{found or ''}\n", "")


class Old:
    def __init__(self, items: dict[tuple[str, str], str]) -> None:
        self.items, self.asked = items, 0

    def get_password(self, service: str, name: str) -> str | None:
        self.asked += 1
        return self.items.get((service, name))


@pytest.fixture
def security(monkeypatch: pytest.MonkeyPatch) -> Tool:
    fake = Tool()
    monkeypatch.setattr(mac_keychain, "tool", fake)
    return fake


def test_a_key_comes_back_as_saved_and_never_shows_in_the_process_list(security: Tool) -> None:
    keychain = mac_keychain.Keychain(None)
    secret = 'سر "1" \\ $x'
    keychain.set_password('tarjim:/Users/a/My "Dir"', "telegram_token", secret)
    assert keychain.get_password('tarjim:/Users/a/My "Dir"', "telegram_token") == secret
    assert all(secret not in word for argv in security.argv for word in argv)


def test_a_key_the_library_saved_moves_on_its_first_read(security: Tool) -> None:
    old = Old({("tarjim", "gemini_api_key"): "old-key"})
    keychain = mac_keychain.Keychain(old)
    assert keychain.get_password("tarjim", "gemini_api_key") == "old-key"
    assert keychain.get_password("tarjim", "gemini_api_key") == "old-key"
    assert old.asked == 1
    assert ("tarjim (mac)", "gemini_api_key") in security.items


def test_a_key_saved_nowhere_is_none_and_nothing_is_written(security: Tool) -> None:
    assert mac_keychain.Keychain(Old({})).get_password("tarjim", "fish_api_key") is None
    assert security.items == {}


def test_a_move_that_fails_still_gives_the_key(monkeypatch: pytest.MonkeyPatch,
                                                security: Tool) -> None:
    def refused(*_arguments: Any) -> None:
        raise OSError("refused")

    monkeypatch.setattr(mac_keychain, "save", refused)
    keychain = mac_keychain.Keychain(Old({("tarjim", "token"): "pair"}))
    assert keychain.get_password("tarjim", "token") == "pair"


def test_macos_keeps_keys_through_apples_tool(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(vault.sys, "platform", "darwin")
    monkeypatch.setattr(mac_keychain, "present", lambda: True)
    assert isinstance(BACKEND(), mac_keychain.Keychain)
    monkeypatch.setattr(vault.sys, "platform", "win32")
    assert not isinstance(BACKEND(), mac_keychain.Keychain)
