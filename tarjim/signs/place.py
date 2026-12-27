"""Where a sign's translation goes: in the upper part of the picture, as near the top centre as
leaves every face, all writing, the subtitle and tarjim's mark clear. Nowhere when there is no
such place: a page that fills the picture, or a face up to its edge."""
from collections.abc import Iterator, Sequence
from dataclasses import replace

from tarjim.lines import clusters
from tarjim.render.canvas import Canvas
from tarjim.render.mark import Mark
from tarjim.render.placement import size
from tarjim.rules import Rules
from tarjim.signs.find import Sign
from tarjim.signs.when import Box

SCALE = 0.72  # of the subtitle's letters
LINE = 1.3
PADDING = 0.35  # of the letters, on each side
CLEAR = 0.012  # of the picture, kept from anything it must not cover
LOWEST = 0.55  # its bottom edge at most: the subtitle is below
STEP = 0.02
WIDTHS = (0.5, 0.36, 0.26)  # of the picture, the widest a line may be, the first that fits
MOST_LINES = 3


def letter(canvas: Canvas) -> int:
    return round(canvas.font_size * SCALE)


def wrapped(text: str, most: int, spaced: bool) -> list[str]:
    """As few lines as hold it, about the same length each."""
    units = text.split(" ") if spaced else clusters(text)
    joiner = " " if spaced else ""
    count = -(-len(text) // most)
    even = max(most * 0.6, len(text) / count) if count > 1 else most
    lines: list[str] = []
    for unit in units:
        longer = joiner.join([lines[-1], unit]) if lines else unit
        room = most if len(lines) >= count else min(most, even + len(unit) / 2)
        if lines and len(longer) <= room:
            lines[-1] = longer
        else:
            lines.append(unit)
    return lines


def drawn_size(lines: Sequence[str], canvas: Canvas, rules: Rules) -> tuple[float, float]:
    high = letter(canvas)
    longest = max(len(line) for line in lines) * high * rules.char_em
    return ((longest + 2 * PADDING * high) / canvas.width,
            (len(lines) * LINE * high + 2 * PADDING * high) / canvas.height)


def room_of(sign: Sign, canvas: Canvas, rules: Rules) -> Box:
    """What a translation already placed covers."""
    wide, high = drawn_size(sign.lines, canvas, rules)
    x, y = sign.middle[0] / canvas.width, sign.middle[1] / canvas.height
    return Box(y - high / 2, x - wide / 2, y + high / 2, x + wide / 2)


def shapes(text: str, canvas: Canvas, rules: Rules) -> Iterator[tuple[list[str], float, float]]:
    """Its lines, and how wide and tall they are drawn, in parts of the picture."""
    wide = letter(canvas) * rules.char_em
    for share in WIDTHS:
        lines = wrapped(text, max(8, int(share * canvas.width / wide)), rules.spaced)
        if len(lines) <= MOST_LINES:
            yield lines, *drawn_size(lines, canvas, rules)


def drawn_already(canvas: Canvas, mark: Mark | None) -> list[Box]:
    """The subtitle's own rows, and the mark with its handle."""
    block, gap = size(canvas)
    if canvas.top:
        rows = (0.0, (canvas.margin_v + block + gap) / canvas.height)
    else:
        rows = ((canvas.height - canvas.margin_v - block - gap) / canvas.height, 1.0)
    taken = [Box(rows[0], 0.0, rows[1], 1.0)]
    if mark is not None:
        reach = mark.logo * 5  # the handle beside the logo
        left = mark.x - reach if mark.right else mark.x
        taken.append(Box(mark.y / canvas.height, left / canvas.width,
                         (mark.y + mark.logo) / canvas.height,
                         (left + reach + mark.logo) / canvas.width))
    return taken


def meets(one: Box, other: Box) -> bool:
    return (one.top < other.bottom + CLEAR and one.bottom > other.top - CLEAR
            and one.left < other.right + CLEAR and one.right > other.left - CLEAR)


def spots(wide: float, high: float, canvas: Canvas) -> list[Box]:
    """Every place for it, the nearest to the top centre first."""
    side, top = canvas.margin_h / canvas.width, canvas.top_margin / canvas.height
    across, down = int((1 - 2 * side - wide) / STEP), int((LOWEST - top - high) / STEP)
    found = [Box(top + y * STEP, side + x * STEP, top + y * STEP + high, side + x * STEP + wide)
             for x in range(across + 1) for y in range(down + 1)]
    return sorted(found, key=lambda box: (box.top - top) * 1.5 + abs(
        (box.left + box.right) / 2 - 0.5))


def placed(sign: Sign, taken: list[Box], canvas: Canvas, rules: Rules) -> Sign | None:
    for lines, wide, high in shapes(sign.shown, canvas, rules):
        free = next((box for box in spots(wide, high, canvas)
                     if not any(meets(box, one) for one in taken)), None)
        if free is not None:
            centre = (round((free.left + free.right) / 2 * canvas.width),
                      round((free.top + free.bottom) / 2 * canvas.height))
            return replace(sign, lines=tuple(lines), middle=centre)
    return None
