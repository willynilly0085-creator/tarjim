"""Where a sign's translation goes: in the upper part of the picture, as near the top centre as
leaves every face, all writing, the subtitle and tarjim's mark clear. Nowhere when there is no
such place: a page that fills the picture, or a face up to its edge.

Where nothing is said (alone.py) it is the subtitle itself: as large, and as near the subtitle's
own place as is free, anywhere in the picture."""
from collections.abc import Iterator, Sequence
from dataclasses import replace
from typing import NamedTuple

from tarjim.lines import clusters
from tarjim.render.canvas import Canvas, part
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
ALONE_WIDTHS, ALONE_LINES = (0.84, 0.66, 0.5, 0.38), 4
ALONE_SIZES = (1.0, 0.85, 0.7)  # of the subtitle's letters, the largest that finds a place


class Pen(NamedTuple):
    """What the translations are drawn with."""
    canvas: Canvas
    rules: Rules
    alone: bool = False  # nothing is said: they are the subtitles
    size: float = 1.0

    @property
    def letter(self) -> int:
        return round(self.canvas.font_size * (self.size if self.alone else SCALE))

    @property
    def padding(self) -> float:
        wide = part(self.canvas.look.box_padding) if self.alone else 0
        return max(PADDING, wide) * self.letter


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


def drawn_size(lines: Sequence[str], pen: Pen) -> tuple[float, float]:
    longest = max(len(line) for line in lines) * pen.letter * pen.rules.char_em
    return ((longest + 2 * pen.padding) / pen.canvas.width,
            (len(lines) * LINE * pen.letter + 2 * pen.padding) / pen.canvas.height)


def room_of(sign: Sign, pen: Pen) -> Box:
    """What a translation already placed covers."""
    wide, high = drawn_size(sign.lines, pen._replace(size=sign.size))
    x, y = sign.middle[0] / pen.canvas.width, sign.middle[1] / pen.canvas.height
    return Box(y - high / 2, x - wide / 2, y + high / 2, x + wide / 2)


def shapes(text: str, pen: Pen) -> Iterator[tuple[list[str], float, float]]:
    """Its lines, and how wide and tall they are drawn, in parts of the picture."""
    wide = pen.letter * pen.rules.char_em
    widths, most = (ALONE_WIDTHS, ALONE_LINES) if pen.alone else (WIDTHS, MOST_LINES)
    for share in widths:
        lines = wrapped(text, max(8, int(share * pen.canvas.width / wide)), pen.rules.spaced)
        if len(lines) <= most:
            yield lines, *drawn_size(lines, pen)


def drawn_already(pen: Pen, mark: Mark | None) -> list[Box]:
    """The subtitle's own rows, where there is one, and the mark with its handle."""
    canvas = pen.canvas
    block, gap = size(canvas)
    if canvas.top:
        rows = (0.0, (canvas.margin_v + block + gap) / canvas.height)
    else:
        rows = ((canvas.height - canvas.margin_v - block - gap) / canvas.height, 1.0)
    taken = [] if pen.alone else [Box(rows[0], 0.0, rows[1], 1.0)]
    return [*taken, *([mark_box(mark, canvas)] if mark else ())]


def mark_box(mark: Mark, canvas: Canvas) -> Box:
    reach = mark.logo * 5  # the handle beside the logo
    left = mark.x - reach if mark.right else mark.x
    return Box(mark.y / canvas.height, left / canvas.width, (mark.y + mark.logo) / canvas.height,
               (left + reach + mark.logo) / canvas.width)


def corner(mark: Mark, taken: Sequence[Box], canvas: Canvas) -> Mark:
    """The mark in the corner least written in, its own where that is as free: the clip of
    2026-12-28 named its source under it."""
    others = [replace(mark, x=canvas.width - mark.x - mark.logo, right=not mark.right)]
    others += [replace(one, y=canvas.height - one.y - one.logo) for one in (mark, *others)]
    return min((mark, *others), key=lambda one: sum(
        meets(mark_box(one, canvas), box) for box in taken))


def meets(one: Box, other: Box) -> bool:
    return (one.top < other.bottom + CLEAR and one.bottom > other.top - CLEAR
            and one.left < other.right + CLEAR and one.right > other.left - CLEAR)


def spots(wide: float, high: float, pen: Pen) -> list[Box]:
    """Every place for it, the nearest to the top centre first, or to the subtitle's own."""
    canvas = pen.canvas
    lowest = 1 - canvas.usual_margin / canvas.height if pen.alone else LOWEST
    side, top = canvas.margin_h / canvas.width, canvas.top_margin / canvas.height
    across, down = int((1 - 2 * side - wide) / STEP), int((lowest - top - high) / STEP)
    first = lowest - high - max(0, down) * STEP if pen.alone else top
    found = [Box(first + y * STEP, side + x * STEP, first + y * STEP + high, side + x * STEP + wide)
             for x in range(across + 1) for y in range(down + 1)]
    return sorted(found, key=lambda box: 1.5 * (
        lowest - box.bottom if pen.alone else box.top - top) + abs(
        (box.left + box.right) / 2 - 0.5))


def placed(sign: Sign, taken: list[Box], pen: Pen) -> Sign | None:
    sizes = ALONE_SIZES if pen.alone else (1.0,)
    for size_, (lines, wide, high) in (
            (one, shape) for one in sizes
            for shape in shapes(sign.shown, pen._replace(size=one))):
        free = next((box for box in spots(wide, high, pen)
                     if not any(meets(box, one) for one in taken)), None)
        if free is not None:
            centre = (round((free.left + free.right) / 2 * pen.canvas.width),
                      round((free.top + free.bottom) / 2 * pen.canvas.height))
            return replace(sign, lines=tuple(lines), middle=centre, size=size_)
    return None
