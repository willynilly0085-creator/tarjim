"""The check of a long video's subtitles, between their translation and the writing of the files."""
from functools import partial
from typing import NamedTuple

from tarjim import media
from tarjim.asr.sanity import plausible_line
from tarjim.findings import findings
from tarjim.job import Job
from tarjim.models import Cue
from tarjim.prefs.active import active
from tarjim.proof import ears, mend, times, told
from tarjim.proof.again import Again, Ear, begun_early, given_lines, same
from tarjim.proof.ask import Answers, Material
from tarjim.proof.cast import Cast
from tarjim.proof.film import Film
from tarjim.proof.maker import Maker
from tarjim.proof.sheets import Written
from tarjim.proof.told import Checked, Doubt, doubt_of
from tarjim.proof.twice import looked_at
from tarjim.translate.glossary import current
from tarjim.translate.prompt import Brief


class Seen(NamedTuple):
    """What the check knows of the lines, by their place."""
    found: Answers
    at: times.Timed
    unsure: dict[int, list[str]]
    say: dict[str, str]


class Known(NamedTuple):
    """What was found out while the lines were translated."""
    maker: Maker
    again: Again
    cast: Cast = ()


def crowded(cue: Cue) -> bool:
    return bool(cue.words) and not plausible_line(cue.start, cue.end, cue.source)


def reasons(place: int, cue: Cue, seen: Seen) -> list[str]:
    """Why a line is still in doubt; nothing for one that is not."""
    found, say = seen.found, seen.say
    # a line since moved to the maker's time for it was doubted for its old one
    why = [found.doubts[place]] if place in found.doubts and place not in seen.at.moved else []
    placed = place in seen.at.sure or place in seen.at.moved
    judged = placed or place in found.listened
    why += [say[name] for name in ("unsaid", "apart", "differs") if place in getattr(found, name)]
    if place in seen.at.late:
        why.append(say["late"])
    elif "timing" in seen.unsure.get(place, []) and not judged:
        why.append(say["timing"])
    return why + ([say["invented"]] if crowded(cue) else [])


def doubtful(cues: list[Cue], seen: Seen, again: Again) -> list[Doubt]:
    rows = []
    for place, cue in enumerate(cues):
        if cue.text.strip() and (why := reasons(place, cue, seen)):
            maker = " ".join(w.text for w in seen.found.written.get(place, []))
            rows.append(doubt_of(cue, why, maker, again.lines.get(place, "")))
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


def brief_of(job: Job) -> Brief:
    return Brief(job.language, job.dialect, job.rules, glossary=current(job.target),
                 manner=active().translate)


def material(job: Job, cues: list[Cue], known: Known) -> Material:
    """All the lines are checked against."""
    brief = brief_of(job)
    return Material(known.maker.lines, unsure_of(cues, brief),
                    lambda a, b: media.audio_bytes(job.video, a, b), brief, known.again, known.cast)


def with_loose(cues: list[Cue], again: Again) -> set[int]:
    """The words in no line put among the lines in their place; which ones they are, by id."""
    second = {id(cues[place]): said for place, said in again.lines.items()}
    new = {id(cue) for cue in given_lines(cues, again)}
    mend.ordered(cues, findings(), set(), set())
    again.lines = {n: second[id(cue)] for n, cue in enumerate(cues) if id(cue) in second}
    return new


def said_there(ear: Ear | None, cues: list[Cue], spans: dict[int, times.Span]) -> set[int]:
    """The lines whose words are heard at the maker's time for them."""
    heard = ears.there(ear, spans)
    return {place for place, said in heard.items() if said and same(cues[place].source, said)}


def proof(film: Film, cues: list[Cue], known: Known) -> None:
    """Every line checked, what is wrong put right, the rest told on the job and in a file beside
    the video. Never fails the job: when no engine answers, it says which lines nobody checked."""
    job, ear = film.job, ears.ear_for(film)
    begun_early(cues, known.again)
    new = with_loose(cues, known.again)
    given = material(job, cues, known)
    found = looked_at(cues, given, ear)
    seen = Seen(found, times.Timed(), given.unsure, told.words_for(given.brief.target))
    done = settled(cues, seen, given, ear)
    cues[:] = [cue for cue in cues if cue.text.strip() or id(cue) not in new]
    done.maker = known.maker.state
    findings().checked = done
    file = job.output(told.SUFFIX)
    if text := told.sheet(done, job.language):
        file.write_text(text, encoding="utf-8-sig")
    else:
        file.unlink(missing_ok=True)  # an earlier run's


def settled(cues: list[Cue], seen: Seen, given: Material, ear: Ear | None = None) -> Checked:
    """The answers carried out. A line nobody says goes before the others are moved, so its time
    is free for the line that belongs there."""
    found, say, record = seen.found, seen.say, findings()
    mended = mend.correct(cues, found, given.brief)
    false = mend.made_up(cues, found, given.written, given.again.lines)
    gone = say["removed" if given.written else "silent"]
    rows = [doubt_of(cues[place], [gone]) for place in sorted(false)]
    for place in false:
        cues[place].text, cues[place].start, cues[place].end = "", -1.0, -1.0
    seen = seen._replace(at=times.timed(cues, found.written, partial(said_there, ear, cues)))
    rows += doubtful(cues, seen, given.again)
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
    return Checked(len(cues), len(mended | set(moved) | false) + added, rows, unseen,
                   stopped=found.failures[-1] if unseen and found.failures else None)
