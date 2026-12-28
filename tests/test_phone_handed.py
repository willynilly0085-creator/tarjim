"""Another program's buttons in the same bot: its owner's answers reach it, and only those."""
import json
import os
from pathlib import Path
from typing import Any

import pytest

from tarjim import config
from tarjim.phone import handed, service
from tests.test_phone import OWNER, STRANGER, FakeBot

BUTTONS = {"inline_keyboard": [[{"text": "ترجم", "callback_data": "guard:yes:5"}]]}


@pytest.fixture
def folder(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    monkeypatch.setattr(config, "HOME", tmp_path)
    monkeypatch.setattr(config, "CONFIG", tmp_path / "config.json")
    monkeypatch.setattr(handed, "FOLDER", tmp_path / "handed")
    config.save("phone_chat", str(OWNER))
    (tmp_path / "handed" / "guard").mkdir(parents=True)
    return tmp_path / "handed" / "guard"


def press(data: str = "guard:yes:5", by: int = OWNER, chat: int = OWNER) -> dict[str, Any]:
    return {"update_id": 70, "callback_query": {
        "id": "c", "from": {"id": by}, "data": data,
        "message": {"message_id": 9, "chat": {"id": chat, "type": "private"}}}}


def reply(text: str, markup: dict[str, Any] | None = None, by: int = OWNER) -> dict[str, Any]:
    return {"update_id": 71, "message": {
        "message_id": 10, "from": {"id": by}, "chat": {"id": by, "type": "private"}, "text": text,
        "reply_to_message": {"message_id": 9, "reply_markup": markup or {}}}}


def test_a_press_is_written_for_its_program_and_the_button_stops_spinning(folder: Path) -> None:
    bot = FakeBot()
    assert handed.over(bot, press())  # type: ignore[arg-type]
    file = folder / "70.json"
    assert json.loads(file.read_text(encoding="utf-8")) == {
        "data": "guard:yes:5", "text": "", "said": 0, "message": 9, "by": OWNER, "chat": OWNER}
    assert bot.calls == ["answerCallbackQuery"]
    if os.name == "posix":  # Windows keeps a person's folder to them by other means
        assert file.stat().st_mode & 0o077 == 0


def test_words_in_reply_to_its_message_are_too(folder: Path) -> None:
    assert handed.over(FakeBot(), reply("تجاهل", BUTTONS))  # type: ignore[arg-type]
    said = json.loads((folder / "71.json").read_text(encoding="utf-8"))
    assert (said["text"], said["message"], said["said"]) == ("تجاهل", 9, 10)


@pytest.mark.parametrize("update", [
    press(by=STRANGER), press(by=STRANGER, chat=STRANGER), press(chat=-100), press("go:burn:k"),
    press("other:yes:5"), press("../guard:x"), reply("ترجم", BUTTONS, by=STRANGER),
    reply("ترجم"), reply("https://x.com/a/status/1", BUTTONS), reply("/mode", BUTTONS),
    {"update_id": 72, "message": {"from": {"id": OWNER}, "text": "ترجم",
                                  "chat": {"id": OWNER, "type": "private"}}},
    {"update_id": 73, "edited_message": {}}])
def test_everything_else_stays_with_tarjim(folder: Path, update: dict[str, Any]) -> None:
    assert not handed.over(FakeBot(), update)  # type: ignore[arg-type]
    assert list(folder.iterdir()) == []


def test_nothing_is_handed_to_a_program_that_is_not_there(folder: Path) -> None:
    folder.rmdir()
    assert not handed.over(FakeBot(), press())  # type: ignore[arg-type]


def test_nobody_is_the_owner_before_a_phone_is_paired(folder: Path) -> None:
    config.save("phone_chat", "")
    assert not handed.over(FakeBot(), press(by=0, chat=0))  # type: ignore[arg-type]


def test_the_reader_hands_it_over_and_does_not_answer_it_itself(
        folder: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    bot, handled = FakeBot(), list[int]()
    updates = [press(), reply("ترجم", BUTTONS), press("go:burn:k") | {"update_id": 72}]
    monkeypatch.setattr(bot, "updates", lambda _offset: updates, raising=False)
    reader = service.Service()
    monkeypatch.setattr(reader, "inbox", type("Inbox", (), {
        "handle": lambda _self, _bot, update: handled.append(update["update_id"])})())
    reader.receive(bot)  # type: ignore[arg-type]
    assert handled == [72] and len(list(folder.iterdir())) == 2
    assert config.setting("phone_offset") == "73"
