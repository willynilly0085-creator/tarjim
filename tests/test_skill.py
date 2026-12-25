"""The skill shipped with the plugin tells an assistant which chat tools to call, so a tool it
names that is renamed or gone would leave the person with a call that fails."""
import asyncio
import re
from pathlib import Path

from tarjim import assistant

SKILL = Path(__file__).parent.parent / "skills" / "tarjim" / "SKILL.md"
# `setup_status` or `translate_video(source, ...)`: a name with an underscore opening a code span
CALLED = re.compile(r"`([a-z]+(?:_[a-z]+)+)(?:\([^`]*\))?`")
ACTIONS = {"listen_again"}  # an action of control_translation, written like a tool's name


def test_every_tool_the_skill_names_is_offered_to_a_chat() -> None:
    named = set(CALLED.findall(SKILL.read_text(encoding="utf-8"))) - ACTIONS
    offered = {tool.name for tool in asyncio.run(assistant.tarjim.list_tools())}
    # a plain name and one with arguments: the pattern still reads both ways the skill writes them
    assert {"setup_status", "control_translation"} <= named
    assert named <= offered, f"not in the code: {sorted(named - offered)}"
