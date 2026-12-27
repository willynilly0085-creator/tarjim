from dataclasses import dataclass

from tarjim.asr.voices import told
from tarjim.languages import Language, language
from tarjim.models import Cue, join_words
from tarjim.prefs.model import Translate, resolve
from tarjim.rules import DEFAULT_RULES, Rules
from tarjim.speakers import who
from tarjim.translate.clean import MARKS
from tarjim.translate.manner import added, length_rule, numbers_rule

DIALECTS = {
    "saudi": "اللهجة السعودية البيضاء العفوية كما يتكلمها الناس يومياً "
             "(مو فصحى رسمية، ومو مصري ولا شامي)",
    "msa": "العربية الفصحى المبسطة الواضحة كما في ترجمات الأفلام",
}

ARABIC = """أنت مترجم أفلام ومسلسلات محترف. {have}قائمة خانات ترجمة \
مقسّمة مسبقاً بتوقيت ثابت. كل خانة تخص متكلماً واحداً.

المطلوب لكل خانة ترجمة عربية:
- بـ{style}، وبنفس نبرة المتكلم (مزح، تعجب، سخرية، استغراب).
{listen}{length}
- {dialogue_rule}
{numbers}
{added}- لو الخانة مجرد صوت بلا معنى، أرجع نصاً فارغاً.

أرجع JSON فقط: قائمة عناصر {{"id": رقم, "text": "الترجمة"}} لكل الخانات ({count}) بنفس الأرقام.

الخانات:
{items}"""

ANY = """You are a professional film and TV subtitle translator. You have {have}a list of \
subtitle slots that are already segmented with fixed timing. Each slot \
belongs to one speaker.

For every slot write a {style} subtitle:
- Natural, idiomatic, spoken {style} as in professional subtitles, keeping the speaker's tone \
(joking, surprise, sarcasm, doubt).
{listen}{length}
- {dialogue_rule}
{numbers}
{added}- If a slot is only a meaningless sound, return an empty text.

Return JSON only: a list of {{"id": number, "text": "translation"}} for all {count} slots, \
keeping the same ids.

Slots:
{items}"""

KNOWN_SPEAKERS = {
    "ar": "الخانة اللي فيها جزءان مفصولان بـ || هي حوار بين شخصين مختلفين مؤكد، وكل جزء "
          "يبدأ بعلامته [A] أو [B]: أرجع ترجمة الاثنين مفصولة بـ || وبنفس الترتيب، وابدأ "
          "ترجمة كل جزء بنفس علامته، بدون شرطة، ولا تحذف أي جزء.",
    "any": "A slot with two parts separated by || is a confirmed exchange between two "
           "different people, each part starting with its mark [A] or [B]: return both "
           "translations separated by || in the same order, each starting with the same "
           "mark, without dashes, and never drop a part.",
}
GUESSED_SPEAKERS = {
    "ar": "الخانة اللي فيها جزءان مفصولان بـ || يُحتمل أنها حوار: اسمع الصوت، فإن "
          "كانا شخصين مختلفين أرجع ترجمة الاثنين مفصولة بـ || بنفس الترتيب، وإن كانا "
          "نفس الشخص أرجعهما جملة واحدة بدون || — بدون حذف أي كلام.",
    "any": "A slot with two parts separated by || may be an exchange: listen to the audio. If "
           "they are two different people, return both translations separated by || in the "
           "same order; if it is the same person, return one sentence without ||. Drop nothing.",
}


ARABIC_TARGET = language("ar")
USUAL = resolve({}, {}, "ar").translate  # how a person who changed nothing is translated for
HEARING = {
    "ar": ("معك الصوت الأصلي للمقطع، و",
           "- اسمع الصوت بنفسك وصحّح أي كلمة سمعها التفريغ الآلي غلط.\n"),
    "any": ("the original audio of the clip and ",
            "- Listen to the audio yourself and fix any word the automatic transcript misheard.\n"),
}
NOT_HEARING = {"ar": ("معك ", ""), "any": ("", "")}


@dataclass(frozen=True)
class Brief:
    target: Language = ARABIC_TARGET
    dialect: str = "saudi"
    rules: Rules = DEFAULT_RULES
    offset: float = 0.0
    hears: bool = True
    glossary: tuple[tuple[str, str], ...] = ()
    slid: bool = False  # the last answer moved each translation into the next slot (drift.py)
    empty: bool = False  # these came back empty or in part: a sound is to be named, not left so
    context: tuple[Cue, ...] = ()  # translated lines beside the asked ones, shown read only
    manner: Translate = USUAL  # how the person wants it written (translate/manner.py)
    voices: tuple[tuple[str, str], ...] = ()  # each speaker's voice (asr/voices.py)

    @property
    def arabic(self) -> bool:
        return self.target.code == "ar"


SLID = {
    "ar": "\n\nتنبيه: إجابتك السابقة زحلقت الترجمة، فصارت كل خانة فيها ترجمة الخانة اللي قبلها. "
          "طابق كل رقم مع جملته الإنجليزية نفسها بالضبط.",
    "any": "\n\nWarning: your previous answer slid the translations, so each slot held the "
           "previous slot's translation. Match every id to its own source sentence exactly.",
}


EMPTY = {
    "ar": "\n\nتنبيه: هذي الخانات رجعت فاضية أو ناقصة. أي كلام في الخانة، ولو كلمة وحدة، ترجمه. "
          "والخانة أو الجزء اللي ما فيه أي كلمة، مجرد صرخة أو نَفَس أو حرف مقطوع، اكتب مكانه "
          "[sound] بالضبط ولا تتركه فاضي.",
    "any": "\n\nWarning: these slots came back empty or incomplete. Translate anything said in "
           "them, even one word. For a slot, or a part of one, with no word in it, only a cry, a "
           "breath or a cut-off letter, write exactly [sound] instead of leaving it empty.",
}


CONTEXT = {
    "ar": "\n\nللفهم فقط، هذي سطور قريبة مترجمة من قبل؛ لا ترجعها ولا تغيّرها:\n",
    "any": "\n\nFor meaning only, nearby lines already translated; do not return or change them:\n",
}


def context_of(brief: Brief, key: str) -> str:
    """A slot asked again is asked with its neighbours (2026-11-08), so a short line out of its
    conversation is still translated in it."""
    if not brief.context:
        return ""
    return CONTEXT[key] + "\n".join(f"- {cue.source} => {cue.text}" for cue in brief.context)


def has_speakers(cues: list[Cue]) -> bool:
    return any(word.speaker for cue in cues for word in cue.words)


def build_prompt(cues: list[Cue], brief: Brief) -> str:
    key = "ar" if brief.arabic else "any"
    guessing = brief.hears and not has_speakers(cues)
    rule = (GUESSED_SPEAKERS if guessing else KNOWN_SPEAKERS)[key]
    have, listen = (HEARING if brief.hears else NOT_HEARING)[key]
    items = "\n".join(format_item(i, cue, brief) for i, cue in enumerate(cues, start=1))
    template = ARABIC if brief.arabic else ANY
    style = DIALECTS[brief.dialect] if brief.arabic else brief.target.name
    from tarjim.translate.glossary import instructions

    warning = (SLID[key] if brief.slid else "") + (EMPTY[key] if brief.empty else "")
    manner = brief.manner
    return template.format(style=style, count=len(cues), items=items, dialogue_rule=rule,
                           have=have, listen=listen, length=length_rule(manner, key),
                           numbers=numbers_rule(manner, key), added=added(manner, key)) + \
        instructions(brief.glossary) + told(brief.voices, key) + warning + context_of(brief, key)


def format_item(number: int, cue: Cue, brief: Brief) -> str:
    budget = "+".join(str(n) for n in brief.rules.budgets(cue.duration, len(cue.parts)))
    start, end = cue.start - brief.offset, cue.end - brief.offset
    unit = "ث" if brief.arabic else "s"
    heading = f"{start:.1f}-{end:.1f}{unit} | budget={budget}{spoken_by(cue, brief)}"
    return f"{number}. [{heading}] {marked(cue)}"


def spoken_by(cue: Cue, brief: Brief) -> str:
    """Who says the slot, in its heading, when the voices are known: the model is told each
    speaker's voice by name (asr/voices.py) and has to know whose line this is."""
    parts = cue.parts if cue.is_dialogue else [cue.words]
    names = [who(part[0].speaker) for part in parts if part]
    if not brief.voices or not any(names):
        return ""
    if len(names) == 1:
        return f" | {names[0]}"
    return " | " + " ".join(f"{mark}={name}" for mark, name in zip(MARKS, names, strict=False))


def marked(cue: Cue) -> str:
    """Each part of an exchange carries its speaker's mark, so a model that puts the reply first
    in its translation is caught and set right (clean.in_order): the colour and the moment a
    line appears follow the parts' order."""
    if not cue.is_dialogue:
        return cue.source
    return " || ".join(f"[{mark}] {join_words(part)}" for mark, part in zip(MARKS, cue.parts,
                                                                          strict=False))
