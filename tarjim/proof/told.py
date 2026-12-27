"""What the check corrected and what it could not settle, for the person: each doubtful line with
its time, what was heard, the subtitle and why, in a text file beside the video, and their times
on the job (findings.py)."""
from collections.abc import Iterable
from dataclasses import dataclass, field

from tarjim.languages import Language
from tarjim.models import Cue

SUFFIX = ".check.txt"
NONE, UNREAD = "none", "unread"  # there are none; some are there and were not (all) read
# In Arabic, whose readers this began with, and in English for every other language.
WORDS = {
    "ar": {"head": "الأسطر المشكوك فيها بعد فحص الترجمة", "heard": "المسموع", "line": "الترجمة",
           "why": "السبب", "timing": "وقته ما تأكد", "late": "وقته يختلف عن ترجمة صاحب المقطع",
           "invented": "كلام أكثر من اللي يمديه ينقال في وقته، يمكن مخترع",
           "missing": "كلام ما له سطر", "unsaid": "ما أحد قاله في الصوت",
           "removed": "انحذف: ما أحد قاله، ومو في ترجمة صاحب المقطع",
           "silent": "انحذف: ما أحد قاله، لا في السماع الأول ولا الثاني",
           "maker": "ترجمة صاحب المقطع", "again": "السماع الثاني",
           "apart": "السماعين اختلفوا",
           "differs": "معناه يختلف عن ترجمة صاحب المقطع"},
    "en": {"head": "Lines still in doubt after the check", "heard": "Heard", "line": "Subtitle",
           "why": "Why", "timing": "its time is not certain",
           "late": "its time differs from the maker's own subtitle",
           "invented": "more words than its time holds; may be invented",
           "missing": "words that no line holds", "unsaid": "nobody says it in the sound",
           "removed": "taken out: nobody says it, and the maker has no such line",
           "silent": "taken out: nobody says it, heard twice",
           "maker": "The maker's subtitle", "again": "Heard again",
           "apart": "the two hearings differ",
           "differs": "it means something else than the maker's subtitle"},
}


@dataclass(frozen=True)
class Doubt:
    at: float
    said: str
    text: str
    why: str
    maker: str = ""
    again: str = ""  # what the second hearing wrote


@dataclass
class Checked:
    """What the check of a job came to; kept on it (findings.py)."""
    lines: int = 0
    corrected: int = 0  # texts, times and lines added
    doubts: list[Doubt] = field(default_factory=list)
    unseen: list[float] = field(default_factory=list)  # lines the check never got to
    maker: str = ""  # of the maker's subtitles on the picture: NONE, UNREAD, or read
    stopped: Exception | None = None


def words_for(language: Language) -> dict[str, str]:
    return WORDS["ar" if language.code == "ar" else "en"]


def clock(seconds: float) -> str:
    whole = int(seconds)
    hours, rest = divmod(whole, 3600)
    return (f"{hours}:" if hours else "") + f"{rest // 60:02d}:{rest % 60:02d}"


def doubt_of(cue: Cue, why: Iterable[str], maker: str = "",
             again: str = "") -> Doubt:
    return Doubt(cue.start, cue.source, cue.text, "، ".join(dict.fromkeys(why)), maker, again)


def sheet(found: Checked, language: Language) -> str:
    """The file: empty when nothing is in doubt."""
    if not found.doubts:
        return ""
    say = words_for(language)
    rows = [f"{say['head']}: {len(found.doubts)}", ""]
    for one in sorted(found.doubts, key=lambda doubt: doubt.at):
        said = ((say["heard"], one.said), (say["again"], one.again), (say["line"], one.text),
                (say["maker"], one.maker), (say["why"], one.why))
        rows += [clock(one.at), *(f"{name}: {text}" for name, text in said if text), ""]
    return "\n".join(rows)
