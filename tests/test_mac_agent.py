"""The Mac's agent brings a stopped engine back (2026-12-22)."""
import plistlib
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

import pytest

from tarjim import autostart, mac_agent
from tarjim.server.app import PORT


def old(python: str, **more: Any) -> str:
    """The agent as versions up to 1.1.38 wrote it."""
    return mac_agent.written({"Label": mac_agent.LABEL, "RunAtLoad": True, "ProgramArguments": [
        python, "-P", "-m", "tarjim.server"], **more})


def test_the_agent_names_the_systems_shell_and_looks_at_the_engines_port() -> None:
    agent = plistlib.loads(mac_agent.mac_agent("/py/python").encode())
    assert agent["ProgramArguments"][0] == "/bin/sh"  # no Python update changes it
    assert mac_agent.python_of(agent["ProgramArguments"]) == "/py/python"
    assert mac_agent.PORT == PORT


def test_an_older_agent_is_renewed_and_keeps_what_the_person_added(
        tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(autostart.Path, "home", lambda: tmp_path)
    monkeypatch.setattr(autostart.sys, "platform", "darwin")
    monkeypatch.setattr(autostart, "quiet_python", lambda: "/py/python")
    autostart.refresh()
    assert not autostart.enabled()  # turned off stays off
    autostart.enable()
    autostart.write(old("/py/python", EnvironmentVariables={"VERTEX_API_KEY": "k"}))
    autostart.refresh()
    agent = plistlib.loads(autostart.entry().read_bytes())
    assert agent["EnvironmentVariables"] == {"VERTEX_API_KEY": "k"}
    assert agent["ProgramArguments"] == mac_agent.program("/py/python")
    assert agent["StandardOutPath"].endswith("server.log")
    once = autostart.written()
    autostart.refresh()
    assert autostart.written() == once


def test_another_programs_agent_and_another_copys_are_left_alone(tmp_path: Path) -> None:
    there = tmp_path / "python"
    there.touch()
    for text in (old(str(there)), "not a plist", mac_agent.written({"Label": "x"}),
                 mac_agent.written({"ProgramArguments": ["/bin/sh", "-c", "ls"]})):
        assert mac_agent.renewed(text, "/py/python") == text


@pytest.mark.skipif(sys.platform != "darwin", reason="uses macOS' own nc")
def test_an_engine_that_stops_is_started_again_until_it_is_turned_off(tmp_path: Path) -> None:
    ran, entry, engine = tmp_path / "ran", tmp_path / "agent.plist", tmp_path / "python"
    entry.touch()
    engine.write_text(f"#!/bin/sh\necho started >> '{ran}'\n")
    engine.chmod(0o755)
    quick = (mac_agent.WATCH.replace("pause=60", "pause=0.05").replace("pause=300", "pause=0.05")
             .replace(str(PORT), "1"))  # nothing listens on port 1
    shell = subprocess.Popen(["/bin/sh", "-c", quick, str(engine), str(entry)],
                             stdout=subprocess.DEVNULL)
    try:
        until = time.time() + 10
        while time.time() < until and (not ran.exists() or ran.read_text().count("started") < 3):
            time.sleep(0.05)
        assert ran.read_text().count("started") >= 3
        entry.unlink()
        assert shell.wait(timeout=10) == 0
    finally:
        shell.kill()
