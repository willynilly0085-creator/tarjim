import os
import sys
from pathlib import Path
from typing import Any

from tarjim.engines.catalog import PROVIDERS


def service_for(home: str) -> str:
    return f"tarjim:{Path(home).resolve()}" if home else "tarjim"


SERVICE = service_for(os.environ.get("TARJIM_HOME", ""))
SECRETS = frozenset({*(p.key_name for p in PROVIDERS if p.key_name), "fish_api_key", "token",
                     "telegram_token", "eleven_api_key", "speech_api_key",
                     "telegram_api_hash", "telegram_session"})


def library() -> Any | None:
    try:
        import keyring
        from keyring.backends import fail
    except ImportError:
        return None
    return None if isinstance(keyring.get_keyring(), fail.Keyring) else keyring


def backend() -> Any | None:
    """On macOS Apple's own tool keeps the keys, so a Python update asks for no password
    (mac_keychain.py); the keyring library elsewhere, and for the keys it saved before."""
    from tarjim import mac_keychain
    if sys.platform == "darwin" and mac_keychain.present():
        return mac_keychain.Keychain(library())
    return library()


def available() -> bool:
    return backend() is not None


def read(name: str) -> str:
    store = backend()
    if store is None:
        return ""
    try:
        return str(store.get_password(SERVICE, name) or "")
    except Exception:
        return ""


def write(name: str, value: str) -> bool:
    store = backend()
    if store is None:
        return False
    try:
        store.set_password(SERVICE, name, value)
    except Exception:
        return False
    return True
