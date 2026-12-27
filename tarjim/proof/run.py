"""The check of a long video's subtitles, between their translation and the writing of the files."""
from functools import partial
from typing import NamedTuple

from tarjim import media
from tarjim.asr.sanity import plausible_line
from tarjim.findings import findings
from tarjim.job import PROGRESS, Job
from tarjim.models import Cue
from tarjim.prefs.active import active
from tarjim.proof import mend, sheets, times, told, written
from tarjim.proof.ask import Answers, Material
from tarjim.proof.rounds import Asking
from tarjim.proof.sheets import Written
from tarjim.proof.told import Checked, Doubt, doubt_of
from tarjim.translate.gemini import BAD_REPLY
from tarjim.translate.glossary import current
from tarjim.translate.prompt import Brief
from tarjim.translate.together import parts_at_once

MINUTE = 60.0
UNBUILT = (*BAD_REPLY, OSError, ImportError)


Maker = tuple[list[Written], bool]


class Seen(NamedTuple):
    """What the check knows of the lines, by their place."""
    found: Answers
    at: times.Timed
    unsure: dict[int, list[str]]
    say: dict[str, str]


class Film(NamedTuple):
    job: Job
    duration: float

    @property
    def long(self) -> bool:
        """Only a long video is checked: a short one is seen whole by whoever asked for it."""
        least = self.job.settings.translate.check_minutes
        return least > 0 and self.duration >= least * MINUTE


def to_check(job: Job) -> bool:
    """Asked by the server before the job begins, so its steps are counted right from the start."""
    try:
        return Film(job, media.probe(job.video).duration).long
    except UNBUILT:
        return False  # the job itself says what is wrong with the file


def maker_lines(film: Film, cues: list[Cue]) -> Maker:
    """The subtitles its maker drew on the video, and whether some were there and not read. Read
    while the lines are translated, so its own progress is not the job's."""
    PROGRESS.set(lambda _done, _total: None)
    job, duration = film
    try:
        band = written.where(job.video, cues, duration)
        client = sheets.reader() if band else None
        if band is None or client is None:
            return [], band is not None
        found = written.strips(job.video, band, duration)
        lines, lost = sheets.read(found, client, parts_at_once("gemini"))
    except UNBUILT as error:
        print(f"check: the maker's subtitles were not read: {error}"[:300], flush=True)
        return [], True
    print(f"check: {len(lines)} subtitle(s) by the maker on the picture", flush=True)
    return lines, lost > 0


def answers_for(cues: list[Cue], given: Material) -> Answers:
    """By the engine that translates; the next of the chain when it cannot answer at all."""
    from tarjim.engines.choice import asker, tried

    found = Answers()
    for provider in tried("translate", active().translate.local_backup):
        try:
            asking = Asking(cues, given, partial(asker, provider))
        except UNBUILT as error:
            found.failures.append(error)
            continue
        found = asking.run(parts_at_once(provider))
        if found.seen:
            break
    return found


def crowded(cue: Cue) -> bool:
    return bool(cue.words) and not plausible_line(cue.start, cue.end, cue.source)


def reasons(place: int, cue: Cue, seen: Seen) -> list[str]:
    """Why a line is still in doubt; nothing for one that is not."""
    found, say = seen.found, seen.say
    # a line since moved to the maker's time for it was doubted for its old one
    why = [found.doubts[place]] if place in found.doubts and place not in seen.at.moved else []
    placed = place in seen.at.sure or place in seen.at.moved
    judged = placed or (found.heard and place in found.seen)
    if place in found.unsaid:
        why.append(say["unsaid"])
    if place in seen.at.late:
        why.append(say["late"])
    elif "timing" in seen.unsure.get(place, []) and not judged:
        why.append(say["timing"])
    return why + ([say["invented"]] if crowded(cue) else [])


def doubtful(cues: list[Cue], seen: Seen) -> list[Doubt]:
    rows = []
    for place, cue in enumerate(cues):
        if cue.text.strip() and (why := reasons(place, cue, seen)):
            maker = " ".join(w.text for w in seen.found.written.get(place, []))
            rows.append(doubt_of(cue, why, maker))
    return rows


def unsure_of(cues: list[Cue], brief: Brief) -> dict[int, list[str]]:
    from tarjim.doubts import found

    doubts = found(cues, brief.glossary)
    return {n - 1: of for n in range(1, len(cues) + 1) if (of := doubts.of(n))}


def without_line(lines: list[Written], cues: list[Cue], found: Answers) -> list[Written]:
    """What the maker wrote that no line says, with none up at that time either."""
    claimed = {id(w) for same in found.written.values() for w in same}
    return [w for w in lines if id(w) not in claimed
            and not any(cue.start < w.end and cue.end > w.start for cue in cues)]


def proof(job: Job, cues: list[Cue], maker: Maker) -> None:
    """Every line checked, what is wrong put right, the rest told on the job and in a file beside
    the video. Never fails the job: when no engine answers, it says which lines nobody checked."""
    lines, unread = maker
    brief = Brief(job.language, job.dialect, job.rules, glossary=current(job.target),
                  manner=active().translate)
    given = Material(lines, unsure_of(cues, brief), lambda a, b: media.audio_bytes(job.video, a, b),
                     brief)
    found = answers_for(cues, given)
    done = settled(cues, Seen(found, times.Timed(), given.unsure, told.words_for(brief.target)),
                   given)
    done.unread = unread
    findings().checked = done
    file = job.output(told.SUFFIX)
    if text := told.sheet(done, job.language):
        file.write_text(text, encoding="utf-8-sig")
    else:
        file.unlink(missing_ok=True)  # an earlier run's


def settled(cues: list[Cue], seen: Seen, given: Material) -> Checked:
    """The answers carried out. A line nobody says goes before the others are moved, so its time
    is free for the line that belongs there."""
    found, say, record = seen.found, seen.say, findings()
    mended = mend.correct(cues, found, given.brief)
    false = mend.made_up(cues, found, given.written)
    rows = [doubt_of(cues[place], [say["removed"]]) for place in sorted(false)]
    for place in false:
        cues[place].text, cues[place].start, cues[place].end = "", -1.0, -1.0
    seen = seen._replace(at=times.timed(cues, found.written))
    rows += doubtful(cues, seen)
    unseen = [cue.start for place, cue in enumerate(cues)
              if place not in found.seen and cue.text.strip()]
    added, unsure = mend.fill(found.missing, cues, [*record.left, *record.given_up])
    rows += [Doubt(one.start, one.said, one.text, say["missing"]) for one in unsure]
    rows += [Doubt(w.start, "", "", say["missing"], w.text)
             for w in without_line(given.written, cues, found)]
    mend.ordered(cues, record, mended, false)
    moved = seen.at.moved
    print(f"check: {len(found.seen)} line(s) checked: {len(mended)} text(s) corrected, "
          f"{len(moved)} moved, {added} added, {len(false)} taken out, {len(rows)} to look at",
          flush=True)
    return Checked(len(cues), len(mended | set(moved) | false) + added, rows, unseen, False,
                   found.failures[-1] if unseen and found.failures else None)
