"""Who says a line made from the words this computer heard, which name no speaker (moved out of
repair.py on 2026-12-27)."""
from dataclasses import replace

from tarjim.listen.gemini_listen import Utterance

TURN_GAP = 0.3  # seconds: a line this close to a turn goes on with it
MAIN = "S1"  # the speaker of a line with no turn heard anywhere


def apart(line: Utterance, turn: Utterance) -> float:
    return max(turn.start - line.end, line.start - turn.end, 0.0)


def adjacent(line: Utterance, turns: list[Utterance]) -> list[Utterance]:
    before = [t for t in turns if t.end <= line.start]
    after = [t for t in turns if t.start >= line.end]
    return [*([max(before, key=lambda t: t.end)] if before else []),
            *([min(after, key=lambda t: t.start)] if after else [])]


def speaker_of(line: Utterance, turns: list[Utterance]) -> str:
    """The speaker of the turn next to the line, when it is closer than TURN_GAP, else of the
    nearest turn."""
    speaking = [t for t in turns if t.speaker]
    close = [t for t in adjacent(line, speaking) if apart(line, t) < TURN_GAP]
    found = min(close or speaking, key=lambda t: apart(line, t), default=None)
    return found.speaker if found else line.speaker or MAIN


def voiced(fills: list[Utterance], lines: list[Utterance]) -> list[Utterance]:
    """Lines made from the local words, which name no speaker, each with the speaker of the turn
    it goes on with: before 2026-11-08 they had none and were shown in the main colour."""
    out: list[Utterance] = []
    for line in fills:
        out.append(replace(line, speaker=line.speaker or speaker_of(line, [*lines, *out])))
    return out
