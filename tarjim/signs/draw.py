"""The signs' translations in the subtitle file: the subtitle's colours the other way round, dark
letters on a light card, and smaller, so nobody takes one for speech. Where nothing is said they
are the subtitles, and look like them."""
from tarjim.render.ass import BOXED, RIGHT_TO_LEFT, RLM, clean, event, fade
from tarjim.render.paint import ass_colour
from tarjim.signs.find import Sign
from tarjim.signs.place import Pen

NAME = "Sign"
FADE_MS = 90
SEEN_THROUGH = 0x14  # of 255: the card is nearly solid
EVENTS = "\n[Events]\n"
STYLE = ("Style: {name},{font},{size},{ink},{ink},{card},{card},-1,0,0,0,100,100,0,0,{border},0,"
         "{padding},5,0,0,0,{charset}\n")


def style(pen: Pen) -> str:
    look = pen.canvas.look
    return STYLE.format(
        name=NAME, font=pen.canvas.font, size=pen.letter, ink=ass_colour(look.box_colour),
        card=ass_colour(look.text_colour, SEEN_THROUGH), border=BOXED,
        padding=round(pen.padding, 1), charset=RIGHT_TO_LEFT if pen.rules.rtl else 1)


def line(sign: Sign, pen: Pen) -> str:
    edge = RLM if pen.rules.rtl else ""
    soft = "" if pen.canvas.boxed or not pen.alone else f"\\blur{pen.canvas.look.soft_edge:g}"
    text = "\\N".join(f"{edge}{clean(one)}{edge}" for one in sign.lines)
    x, y = sign.middle
    smaller = f"\\fs{pen._replace(size=sign.size).letter}" * (sign.size < 1)
    body = fade(FADE_MS, FADE_MS, f"\\an5\\pos({x},{y}){soft}{smaller}") + text
    drawn = event(sign.start, sign.end, body)
    return drawn if pen.alone else drawn.replace(",Default,", f",{NAME},", 1)


def with_signs(subtitles: str, signs: list[Sign], pen: Pen) -> str:
    if not signs:
        return subtitles
    head, rest = subtitles.split(EVENTS, 1)
    own = "" if pen.alone else "\n" * (not head.endswith("\n")) + style(pen)
    return (head + own + EVENTS + rest + "".join(line(one, pen) + "\n" for one in signs))
