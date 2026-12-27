"""The signs' translations in the subtitle file: the subtitle's colours the other way round, dark
letters on a light card, and smaller, so nobody takes one for speech."""
from tarjim.render.ass import BOXED, RIGHT_TO_LEFT, RLM, clean, event, fade
from tarjim.render.canvas import Canvas
from tarjim.render.paint import ass_colour
from tarjim.rules import Rules
from tarjim.signs.find import Sign
from tarjim.signs.place import PADDING, letter

NAME = "Sign"
FADE_MS = 90
SEEN_THROUGH = 0x14  # of 255: the card is nearly solid
EVENTS = "\n[Events]\n"
STYLE = ("Style: {name},{font},{size},{ink},{ink},{card},{card},-1,0,0,0,100,100,0,0,{border},0,"
         "{padding},5,0,0,0,{charset}\n")


def style(canvas: Canvas, rules: Rules) -> str:
    look = canvas.look
    return STYLE.format(
        name=NAME, font=canvas.font, size=letter(canvas), ink=ass_colour(look.box_colour),
        card=ass_colour(look.text_colour, SEEN_THROUGH), border=BOXED,
        padding=round(letter(canvas) * PADDING, 1), charset=RIGHT_TO_LEFT if rules.rtl else 1)


def line(sign: Sign, rules: Rules) -> str:
    edge = RLM if rules.rtl else ""
    text = "\\N".join(f"{edge}{clean(one)}{edge}" for one in sign.lines)
    x, y = sign.middle
    body = fade(FADE_MS, FADE_MS, f"\\an5\\pos({x},{y})") + text
    return event(sign.start, sign.end, body).replace(",Default,", f",{NAME},", 1)


def with_signs(subtitles: str, signs: list[Sign], canvas: Canvas, rules: Rules) -> str:
    if not signs:
        return subtitles
    head, rest = subtitles.split(EVENTS, 1)
    return (head + "\n" * (not head.endswith("\n")) + style(canvas, rules) + EVENTS + rest
            + "".join(line(one, rules) + "\n" for one in signs))
