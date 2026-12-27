"""How the translation is written (2026-11-09). Each first choice is what the prompt asked
before the setting existed (translate/prompt.py). The dialect stays in the order itself
(server/jobs.Order.dialect), and engines, models and the glossary stay in setup."""
from tarjim.prefs.make import ADVANCED, amount, on_off, pick
from tarjim.prefs.spec import Spec

TRANSLATE: tuple[Spec, ...] = (
    pick("translate.register", "أسلوب الكلام", ("natural", "casual", "formal")),
    # full: nothing that is said is left out or condensed. fit: each line kept to what its time
    # lets a reader read, as subtitlers do, which is what tarjim asked for until 2026-11-14. Full
    # comes first since then (the owner: accuracy before all else): on four made-up lines the
    # fitted translation dropped "new", "some papers" and "nobody else".
    pick("translate.length", "طول الترجمة", ("full", "fit")),
    # eastern: ٠-٩, for Arabic only (Persian and Urdu write other digits); words: the numbers
    # under ten spelled out, in place of the prompt's own rule for numbers.
    pick("translate.numbers", "شكل الأرقام", ("latin", "eastern", "words")),
    pick("translate.profanity", "الكلام البذيء", ("as_is", "soften", "mask")),
    pick("translate.names", "أسماء الأشخاص والماركات", ("model", "latin", "target")),
    pick("translate.fillers", "كلمات الحشو (يعني، اممم)", ("drop", "keep"), ADVANCED),
    pick("translate.question_marks", "علامتي ؟! مع بعض", ("collapse", "keep"), ADVANCED),
    on_off("translate.local_backup", "لو تعطلت الترجمة يكمل بالترجمة اللي على جهازك", True,
           ADVANCED),
    # A line too long for its time is first left up longer (translate/readable.py, 2026-11-12);
    # this is the second try, one request more, kept only when the answer fits. Off unless the
    # person asks for it (the owner, 2026-11-12: no shortening), and never with a full translation.
    on_off("translate.shorten", "اختصر السطر لو كان أطول من وقته", False, ADVANCED),
    # The whole translation checked before the job says it is done (proof/, the owner,
    # 2026-12-27): for a video this long and over; 0 turns it off. 30 for its first hours, then 5:
    # a clip of nine minutes had come out with missing lines that the check finds.
    amount("translate.check_minutes", "افحص الترجمة كاملة لو المقطع أطول من (دقيقة)", 5,
           (0, 180, 5)),
    # A second reader beside the engine that translates (proof/readers.py, the owner, 2026-12-27);
    # the lines go to another service only when the person picks it.
    pick("translate.checker", "مين يراجع المعنى مع المحرك اللي يترجم",
         ("translator", "codex", "antigravity", "claude"), ADVANCED),
)
