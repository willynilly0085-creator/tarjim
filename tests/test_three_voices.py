"""A third voice begun while the first is still heard, the second one's turn already over
(2026-12-26: a commentator over a song; the job failed with "'float' object is not iterable")."""
from tarjim.crossing import head_said_over
from tarjim.models import Word
from tarjim.rules import DEFAULT_RULES
from tarjim.segment import build_cues


def voice(who: str, start: float, step: float, text: str) -> list[Word]:
    return [Word(word, start + n * step, start + (n + 1) * step - 0.02, who)
            for n, word in enumerate(text.split())]


LONG = voice("S1", 0.0, 0.8, "the song goes on and on")
SHORT = voice("S2", 1.0, 0.2, "he is off now.")
THIRD = voice("S3", 2.6, 0.5, "and the crowd is still singing his name all over the ground.")


def test_a_voice_over_an_earlier_one_than_the_last() -> None:
    reach = LONG[-1].end
    assert SHORT[-1].end < THIRD[0].start < reach
    assert head_said_over(THIRD, [*LONG, *SHORT], reach, DEFAULT_RULES) >= 0


def test_every_word_of_the_three_is_shown() -> None:
    words = [*LONG, *SHORT, *THIRD]
    shown = [word for cue in build_cues(words, cuts=[]) for word in cue.words]
    assert sorted(w.start for w in shown) == sorted(w.start for w in words)
