from pathlib import Path
from typing import Any

import pytest

from tarjim import config, shortcut, vault


class MemoryVault:
    def __init__(self) -> None:
        self.items: dict[tuple[str, str], str] = {}

    def get_password(self, service: str, name: str) -> str | None:
        return self.items.get((service, name))

    def set_password(self, service: str, name: str, value: str) -> None:
        self.items[(service, name)] = value


@pytest.fixture(autouse=True)
def memory_vault(monkeypatch: pytest.MonkeyPatch) -> Any:
    store = MemoryVault()
    monkeypatch.setattr(vault, "backend", lambda: store)
    return store


@pytest.fixture(autouse=True)
def own_desktop(monkeypatch: pytest.MonkeyPatch, tmp_path_factory: pytest.TempPathFactory) -> Any:
    """No test writes a shortcut on the real desktop or Start menu."""
    folder = tmp_path_factory.mktemp("desktop")
    monkeypatch.setattr(shortcut, "desktop", lambda: folder / "Desktop")
    monkeypatch.setattr(shortcut, "start_menu", lambda: folder / "Programs")
    return folder


@pytest.fixture(autouse=True)
def no_outside_keys(monkeypatch: pytest.MonkeyPatch) -> None:
    """No test reads the Google keys kept in this computer's own environment."""
    monkeypatch.setattr(config, "user_variable", lambda _name: "")
    for name in ("VERTEX_API_KEY", "GEMINI_API_KEY"):
        monkeypatch.delenv(name, raising=False)


@pytest.fixture(autouse=True)
def no_live_models(monkeypatch: pytest.MonkeyPatch) -> None:
    """No test reads the public list of models or starts this computer's own programs."""
    from tarjim.engines import copilot, google_names, subscription_models

    monkeypatch.setattr(google_names, "KEPT", {})
    monkeypatch.setattr(google_names, "published", list)
    monkeypatch.setattr(subscription_models, "program_models", list)
    monkeypatch.setattr(copilot, "program_models", list)


@pytest.fixture(autouse=True)
def no_browser_registration(monkeypatch: pytest.MonkeyPatch,
                            tmp_path_factory: pytest.TempPathFactory) -> None:
    """No test writes the browser's way to start the engine into this computer's settings."""
    from tarjim import native_setup

    saved: dict[str, str] = {}
    monkeypatch.setattr(native_setup, "HOME", tmp_path_factory.mktemp("native"))
    monkeypatch.setattr(native_setup, "setting", lambda name: saved.get(name, ""))
    monkeypatch.setattr(native_setup, "save", saved.__setitem__)
    monkeypatch.setattr(native_setup, "point_browsers", lambda _path: None)
    monkeypatch.setattr(native_setup, "KNOWN", set())


@pytest.fixture(autouse=True)
def no_saved_prefs(monkeypatch: pytest.MonkeyPatch,
                   tmp_path_factory: pytest.TempPathFactory) -> None:
    """No test reads the person's own preferences.json, nor config.json to move it over: an
    order made in a test takes the defaults (2026-11-09)."""
    from tarjim.prefs import store

    kept = tmp_path_factory.mktemp("prefs") / store.FILE
    kept.write_text('{"version": 1, "values": {}}', encoding="utf-8")
    monkeypatch.setattr(store, "path", lambda: kept)


@pytest.fixture
def prefs_home(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A home of its own for the saved settings (tarjim/prefs, 2026-11-09): never the person's
    ~/.tarjim, and none of the old names in the environment."""
    from tarjim.prefs import store

    home = tmp_path / "home"
    monkeypatch.setattr(store, "path", lambda: home / store.FILE)
    monkeypatch.setenv("TARJIM_HOME", str(home))
    monkeypatch.setattr(config, "HOME", home)
    monkeypatch.setattr(config, "CONFIG", home / "config.json")
    for name in store.MIGRATED.values():
        monkeypatch.delenv(f"TARJIM_{name.upper()}", raising=False)
    monkeypatch.setattr(store, "SAID", set())
    return home


@pytest.fixture(autouse=True, scope="session")
def no_star_file_at_home(tmp_path_factory: pytest.TempPathFactory) -> Any:
    """For the whole run, not one test: a job thread a test leaves running can finish after that
    test, and on 2026-11-22 such late jobs counted 12 translations in the person's own
    ~/.tarjim/star.json."""
    from tarjim import star

    with pytest.MonkeyPatch.context() as patch:
        kept = tmp_path_factory.mktemp("star-run") / star.FILE
        patch.setattr(star, "path", lambda: kept)
        patch.setattr(star, "star_with_gh", lambda: False)
        yield kept


@pytest.fixture(autouse=True)
def own_star_file(no_star_file_at_home: Path, monkeypatch: pytest.MonkeyPatch,
                  tmp_path_factory: pytest.TempPathFactory) -> Any:
    """No finished test job counts toward the person's own request for a star (tarjim/star.py)."""
    from tarjim import star

    kept = tmp_path_factory.mktemp("star") / star.FILE
    monkeypatch.setattr(star, "path", lambda: kept)
    monkeypatch.setattr(star, "star_with_gh", lambda: False)
    return kept


@pytest.fixture(autouse=True)
def persons_copies_stay(monkeypatch: pytest.MonkeyPatch) -> None:
    """No test clears the week-old copies of whoever runs it."""
    from tarjim import config
    from tarjim.server import housekeeping

    real, sweep = config.HOME, housekeeping.sweep
    monkeypatch.setattr(housekeeping, "sweep", lambda folders, *more: sweep(
        [f for f in folders if real not in f.parents], *more))
