"""Whether a line heard again can have been said at all in the time it was given."""
from tarjim import guards
from tarjim.asr.sanity import plausible_line
from tarjim.listen.gemini_listen import Utterance


def sayable(line: Utterance) -> bool:
    """No more words than can be said in its time (2026-12-27): asked about 4 s of music, a
    listener wrote 23 words of the post's own description as spoken in 2 s, and they were shown
    over a minute of the film."""
    return not guards.when("repair.unsayable",
                           not plausible_line(line.start, line.end, line.text))
