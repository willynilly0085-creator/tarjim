"""What the owner answers to another program's message in this bot, handed over to that program.

Telegram gives each update of a bot to one reader, and that is tarjim: a second reader would take
some of tarjim's and lose some of its own. So a program on this computer that asks its owner
something through the bot makes a folder here, HOME/handed/<name>, and starts the data of its
buttons with "<name>:". A press of such a button, or words written in reply to a message that
carries one, is written there as one file, named by Telegram's number for it. Only the paired
account's, from its own private chat. Without a folder nothing changes.
"""
import contextlib
import re
from pathlib import Path
from typing import Any

from tarjim.config import HOME, write_json
from tarjim.phone.bot import owner
from tarjim.phone.links import first_link
from tarjim.phone.telegram import Bot, TelegramError, note

FOLDER = HOME / "handed"
NAME = re.compile(r"([a-z]{3,20}):")


def program(data: str) -> Path | None:
    """The folder of the program these buttons belong to."""
    found = NAME.match(data)
    folder = FOLDER / found[1] if found else None
    return folder if folder is not None and folder.is_dir() else None


def button_of(message: dict[str, Any]) -> str:
    rows = (message.get("reply_markup") or {}).get("inline_keyboard") or []
    return next((str(one.get("callback_data", "")) for row in rows for one in row), "")


def answered(message: dict[str, Any]) -> dict[str, Any]:
    """Words in reply to a message with buttons. A link is still a video for tarjim."""
    asked, text = message.get("reply_to_message") or {}, str(message.get("text") or "")
    if not text or text.startswith("/") or first_link(message):
        return {}
    return {"data": button_of(asked), "text": text, "message": asked.get("message_id"),
            "said": message.get("message_id")}


def said_in(update: dict[str, Any]) -> dict[str, Any]:
    """The owner's press or answer; nothing for anyone else's."""
    press = update.get("callback_query") or {}
    message = press.get("message") or update.get("message") or {}
    chat, by = message.get("chat") or {}, (press or message).get("from") or {}
    if not owner() or not chat.get("id") == by.get("id") == owner():
        return {}
    said = {"data": str(press.get("data", "")), "text": "", "said": 0,
            "message": message.get("message_id")} if press else answered(message)
    return said | {"by": by["id"], "chat": chat["id"]} if said else {}


def over(bot: Bot, update: dict[str, Any]) -> bool:
    """True once it is written for the other program, and is none of tarjim's business."""
    said = said_in(update)
    folder = program(said.get("data", ""))
    if folder is None:
        return False
    try:
        write_json(folder / f"{int(update['update_id'])}.json", said)
    except OSError as error:
        note("handing an answer over", error)
        return False
    if "callback_query" in update:
        with contextlib.suppress(TelegramError):
            bot.call("answerCallbackQuery", callback_query_id=update["callback_query"]["id"])
    return True
