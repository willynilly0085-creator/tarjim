from collections.abc import Callable
from contextvars import copy_context
from dataclasses import replace
from pathlib import Path
from threading import Thread
from typing import NamedTuple

from tarjim import guards, media, post
from tarjim.asr.base import Transcript
from tarjim.asr.voices import Voices, voices_of
from tarjim.cuts import cuts_for
from tarjim.doubts import reviewed
from tarjim.findings import findings
from tarjim.hearing import transcript_for
from tarjim.job import Job
from tarjim.meanwhile import meanwhile
from tarjim.models import Cue, Word
from tarjim.prefs.active import active, using
from tarjim.proof.beside import with_check
from tarjim.proof.film import Film
from tarjim.qa import Issue, check
from tarjim.render.ass import Canvas, render_ass
from tarjim.render.burn import burn
from tarjim.render.clean import save
from tarjim.render.fonts import usable
from tarjim.render.lit import suited
from tarjim.render.mark import Mark, mark_for
from tarjim.render.moments import moved
from tarjim.render.placement import placed
from tarjim.render.room import fitted
from tarjim.render.srt import render_srt
from tarjim.rules import Rules
from tarjim.segment import build_cues
from tarjim.signs import run as signs
from tarjim.signs.alone import as_cues
from tarjim.signs.place import Pen
from tarjim.signs.run import Found

Report = Callable[[str], None]


def quiet(_stage: str) -> None:
    return None


class Around(NamedTuple):
    """What the translation is told besides the lines: where the picture cuts, and each
    speaker's voice (asr/voices.py)."""
    cuts: tuple[float, ...] = ()
    voices: tuple[tuple[str, str], ...] = ()


def translate(job: Job, cues: list[Cue], rules: Rules | None = None,
              around: Around | None = None) -> list[Cue]:
    """Every engine of the chain while a line is untranslated (translate/rounds.py). The job
    fails only when no engine translated anything; otherwise what they did is kept, and why an
    engine stopped is kept on the job beside the lines left as said."""
    from tarjim.translate.glossary import current
    from tarjim.translate.prompt import Brief
    from tarjim.translate.rounds import Rounds, first_failure

    def audio(start: float, end: float) -> bytes:
        return media.audio_bytes(job.video, start, end)

    shaped = rules or job.rules
    known = around or Around()
    brief = Brief(job.language, job.dialect, shaped, glossary=current(job.target),
                  manner=active().translate, voices=known.voices)
    rounds = Rounds(cues, audio, brief)
    failures = rounds.run()
    if failures and not rounds.translated():
        raise first_failure(failures)
    rounds.finish(shaped)
    from tarjim.translate.readable import make_room

    findings().over_budget = make_room(cues, brief, rounds.parts, list(known.cuts))
    # Since 2026-11-08 only the last engine that ran explains the lines left as said: a line a
    # backup left out without failing is listed as such (in_source), not blamed on the quota of
    # the engine before it.
    if rounds.stopped:
        findings().stopped = first_failure(rounds.stopped)
    return cues


def save_review(job: Job, cues: list[Cue]) -> None:
    """Kept for review, with what the job is not sure of in them (doubts.py, 2026-11-14)."""
    from tarjim.translate.glossary import current

    findings().doubts = reviewed(job.cache / f"cues.{job.target}.json", cues, current(job.target))


class Made(NamedTuple):
    """What the outputs are written from: the subtitles, the words heard (a dub is timed by
    them) and the picture, probed once a run, with the rules fitted to it (2026-11-08)."""
    cues: list[Cue]
    words: list[Word]
    info: media.VideoInfo
    rules: Rules | None = None
    signs: Found = ()  # what is written in the picture, translated (tarjim/signs)


def write_outputs(job: Job, made: Made, report: Report) -> None:
    cues = made.cues
    # the rules fitted to the picture, as the .ass, the translation and the check use: before
    # 2026-11-08 the .srt was wrapped by the unfitted ones and broke its lines differently
    look = active().look
    rules = made.rules or fitted(job.rules, made.info.width, made.info.height, look)
    lines = render_srt(cues or as_cues(made.signs), rules)
    job.output(".srt").write_text(lines, encoding="utf-8-sig")
    picture = write_picture(job, made, report)
    if job.clip and made.info.has_picture:
        save(job.video, job.output(".mp4"))  # as it is, to upload with the .srt
    if job.dub:
        from tarjim.dub.make import dub_video

        report("dubbing")
        dub_video(job, cues, made.words, picture)  # no picture: the sound alone is dubbed


def write_picture(job: Job, made: Made, report: Report) -> Path | None:
    """The subtitles drawn for the picture, burned when asked; what a dub is laid on, or None
    for a file with no picture, or when nothing asks for them drawn (the .srt alone)."""
    cues, info = made.cues, made.info
    if not info.has_picture or not (job.burn or job.dub or active().output.keep_ass):
        return None
    look = suited(active().look, info.duration)
    font = usable(job.font_name, job.language.font)
    canvas = placed(job, cues, Canvas.drawn((info.width, info.height), look, font),
                    info.duration)
    mark = mark_for(canvas)
    canvas = moved(job, cues, canvas, mark)
    rules = fitted(job.rules, canvas.width, canvas.height, look)
    pen = Pen(canvas, rules, not cues)
    mark = signs.marked(mark, made.signs, pen)
    subtitles = signs.drawn(render_ass(cues, canvas, rules), made.signs, mark, pen)
    if active().output.keep_ass:  # the burn draws from the text, not the file
        job.output(".ass").write_text(subtitles, encoding="utf-8")
    if job.burn:
        report("burning")
        burn(job.video, subtitles, job.output(".mp4"), mark)
    return picture_for(job, canvas, mark) if job.dub else None


def picture_for(job: Job, canvas: Canvas, mark: Mark | None) -> Path:
    """What a dub is laid on: the burned video, or the source with only the mark drawn on it."""
    if job.burn:
        return job.output(".mp4")
    if mark is None:
        return job.video
    return burn(job.video, render_ass([], canvas, job.rules), job.cache / "marked.mp4", mark)


def summary_begun(job: Job, cues: list[Cue], voices: Voices) -> Thread:
    """The summary, written while the results are (2026-11-14): its one request kept the burn
    waiting, half a minute with a slow engine. On its own copy of the lines, as part of the job;
    an extra, it never fails the job."""
    lines = [replace(cue) for cue in cues]
    thread = Thread(target=copy_context().run, args=(post.write, job, lines, voices), daemon=True)
    thread.start()
    return thread


def run(job: Job, report: Report = quiet) -> tuple[list[Cue], list[Issue]]:
    """The job, with its own settings read by every step inside it (2026-11-09)."""
    with using(job.settings):
        return work(job, report)


def heard(job: Job, report: Report) -> tuple[Transcript, list[float]]:
    """What is said, and where the picture cuts, found while the sound is heard (meanwhile.py)."""
    with meanwhile(lambda: cuts_for(job)) as cuts:
        return transcript_for(job, report), cuts()


def work(job: Job, report: Report) -> tuple[list[Cue], list[Issue]]:
    guards.reset()  # each job counts from nothing, the command line's too (2026-11-08)
    job.claim_cache()
    media.check_readable(job.video)
    report("hearing")
    said, cuts = heard(job, report)
    findings().guarded()  # once per job, when every guard has had its say (2026-11-08)
    info = media.probe(job.video)
    # the target language's rules, its lines shortened for the picture's shape: before
    # 2026-11-08 the cues were cut by the default rules whatever the language
    rules = fitted(job.rules, info.width, info.height, active().look)
    cues = build_cues(said.words, cuts, rules)
    voices = voices_of(job.video, said.words)
    report("translating")
    around = Around(tuple(cuts), voices)
    film = Film(job, info.duration, said.language)
    cues, written = signs.beside(job, info, cues, lambda: with_check(
        film, cues, lambda: translate(job, cues, rules, around), report))
    save_review(job, cues)
    summary = summary_begun(job, cues or as_cues(written), voices)
    report("writing")
    write_outputs(job, Made(cues, said.words, info, rules, written), report)
    summary.join()
    report("done")
    return cues, check(cues, rules)
