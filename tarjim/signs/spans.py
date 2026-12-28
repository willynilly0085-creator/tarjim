"""A sign's translation over the shots the sign is up in: one place for as many of them in a row as
have it free, another from the shot where it is not. A cut hides the move."""
from collections.abc import Sequence
from dataclasses import replace
from typing import NamedTuple

from tarjim.signs.find import Sign
from tarjim.signs.place import Pen, placed, room_of
from tarjim.signs.when import Box, Scene

SHORTEST = 1.0  # seconds: anything up for less cannot be read
A_SECOND = 25  # letters, at a glance
HAIR, FACES, WRITING = "hair", "faces", "writing"  # what is kept clear, the most first


class Room(NamedTuple):
    """What is in the picture while the sign is: the shots, what tarjim always draws, the cards
    already placed."""
    scenes: Sequence[Scene]
    ours: list[Box]
    others: list[Sign]
    pen: Pen

    def taken(self, start: float, end: float, clear: str) -> list[Box]:
        shots = [box for one in self.scenes if one.start < end and one.end > start
                 for box in clear_of(one, clear)]
        cards = [room_of(one, self.pen) for one in self.others
                 if one.start < end and one.end > start]
        return [*shots, *self.ours, *cards]


def clear_of(scene: Scene, clear: str) -> list[Box]:
    if clear == WRITING:
        return [box for box in scene.taken if box not in scene.faces]
    return [*scene.taken, *(scene.hair if clear == HAIR else ())]


def cards(sign: Sign, room: Room) -> list[Sign]:
    found: list[Sign] = []
    for scene in room.scenes:
        if found and found[-1].end == scene.start and (
                longer := over(sign, (found[-1].start, scene.end), room)) is not None:
            found[-1] = longer
        elif (new := over(sign, (scene.start, scene.end), room)) is not None:
            found.append(new)
    # the only words there are stay for as long as the caption does
    needed = 0.0 if room.pen.alone else max(SHORTEST, len(sign.shown) / A_SECOND)
    return [one for one in found if one.end - one.start >= needed]


def over(sign: Sign, span: tuple[float, float], room: Room) -> Sign | None:
    """Clear of the hair too where it can be: long hair fills a close shot, and it is no face.
    Over a face only where nothing is said: no words at all would be worse, over writing never."""
    whole = replace(sign, start=span[0], end=span[1])
    for clear in (HAIR, FACES, WRITING)[:3 if room.pen.alone else 2]:
        free = placed(whole, room.taken(*span, clear), room.pen)
        if free is not None:
            return free
    return None
