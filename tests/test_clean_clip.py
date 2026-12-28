"""A subtitle file alone comes with the clip as it is, under the same name, ready to upload to X
together (2026-12-28). Real files through ffmpeg: what is copied, what is written again, and
that the clip starts with the source the .srt was timed on."""
import json
import shutil
import subprocess
from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest

from tarjim import media, pipeline
from tarjim.job import Job
from tarjim.models import Cue
from tarjim.render import clean
from tarjim.server import clips, engine
from tarjim.server.housekeeping import made_files
from tarjim.server.jobs import Order, Task

needs_ffmpeg = pytest.mark.skipif(not shutil.which("ffmpeg"), reason="needs ffmpeg")
LINK = "https://x.com/a/status/1"
H264 = ["-c:v", "libx264", "-pix_fmt", "yuv420p"]
CUES = [Cue(1.0, 1.5, "Hello.", "مرحبا")]


def clip(path: Path, *codecs: str, size: str = "128x96", rate: int = 24) -> Path:
    """Three seconds of a moving picture, with a beep one second in."""
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i",
                    f"testsrc=s={size}:r={rate}:d=3", "-f", "lavfi", "-i",
                    "aevalsrc='if(between(t,1,1.2),sin(3000*t),0)':s=44100:d=3", *codecs,
                    str(path)], check=True)
    return path


def stream_sum(video: Path, kind: str) -> str:
    return subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(video), "-map", f"0:{kind}:0",
                           "-c", "copy", "-f", "md5", "-"], capture_output=True, text=True,
                          check=True).stdout


def beep_at(video: Path, folder: Path) -> float:
    """When the beep is heard, on the clock the subtitles are timed by."""
    wav = media.extract_audio(video, folder / f"{video.stem}.wav")
    sound = np.abs(np.frombuffer(wav.read_bytes()[44:], dtype=np.int16).astype(np.int32))
    return float(np.argmax(sound > 3000)) / media.SAMPLE_RATE


def codecs_of(video: Path) -> list[tuple[str, str]]:
    return [(str(s["codec_name"]), str(s.get("pix_fmt", s.get("profile"))))
            for s in clean.facts(video)["streams"]]


@needs_ffmpeg
def test_a_clip_x_takes_is_copied_bit_for_bit(tmp_path: Path) -> None:
    source = clip(tmp_path / "v.mp4", *H264, "-c:a", "aac")
    made = clean.save(source, tmp_path / "v.ar.mp4")
    assert [stream_sum(made, k) for k in "va"] == [stream_sum(source, k) for k in "va"]
    assert clean.is_clean(made) and not clean.is_clean(source)
    assert beep_at(made, tmp_path) == pytest.approx(beep_at(source, tmp_path), abs=0.005)
    assert not list(tmp_path.glob("*.part*"))


@needs_ffmpeg
@pytest.mark.parametrize(("name", "codecs"), [
    ("ten.mp4", ["-c:v", "libx264", "-pix_fmt", "yuv420p10le", "-c:a", "aac"]),
    ("vp9.webm", ["-c:v", "libvpx-vp9", "-c:a", "libopus"]),
    ("wide.mp4", [*H264, "-vf", "setsar=2/1", "-c:a", "aac"])])
def test_a_picture_x_refuses_is_written_again_on_the_same_clock(
        tmp_path: Path, name: str, codecs: list[str]) -> None:
    source = clip(tmp_path / name, *codecs)
    assert not clean.taken_by_x(source)
    made = clean.save(source, tmp_path / "made.mp4")
    assert clean.taken_by_x(made) and codecs_of(made) == [("h264", "yuv420p"), ("aac", "LC")]
    assert beep_at(made, tmp_path) == pytest.approx(beep_at(source, tmp_path), abs=0.03)


@needs_ffmpeg
def test_only_the_sound_is_written_again_when_only_it_is_refused(tmp_path: Path) -> None:
    source = clip(tmp_path / "v.mkv", *H264, "-c:a", "libopus")
    made = clean.save(source, tmp_path / "made.mp4")
    assert codecs_of(made)[1] == ("aac", "LC") and clean.taken_by_x(made)
    counted = [clean.facts(v)["streams"][0] for v in (source, made)]
    assert counted[0]["profile"] == counted[1]["profile"]
    packets = [subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries",
                               "packet=size", "-of", "json", str(v)], capture_output=True,
                              text=True, check=True).stdout for v in (source, made)]
    assert len(json.loads(packets[0])["packets"]) == len(json.loads(packets[1])["packets"])


@needs_ffmpeg
def test_a_source_that_starts_late_keeps_its_picture_and_sound_in_place(tmp_path: Path) -> None:
    plain = clip(tmp_path / "v.mp4", *H264, "-c:a", "aac")
    late = tmp_path / "late.ts"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(plain), "-c", "copy",
                    "-output_ts_offset", "7", str(late)], check=True)
    made = clean.save(late, tmp_path / "made.mp4")
    assert beep_at(made, tmp_path) == pytest.approx(beep_at(late, tmp_path), abs=0.03)


@needs_ffmpeg
def test_subtitles_inside_the_source_are_left_out(tmp_path: Path) -> None:
    (tmp_path / "s.srt").write_text("1\n00:00:01,000 --> 00:00:02,000\nhi\n", encoding="utf-8")
    plain = clip(tmp_path / "v.mp4", *H264, "-c:a", "aac")
    held = tmp_path / "held.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(plain), "-i",
                    str(tmp_path / "s.srt"), "-c", "copy", "-c:s", "mov_text", str(held)],
                   check=True)
    made = clean.save(held, tmp_path / "made.mp4")
    assert [s["codec_type"] for s in clean.facts(made)["streams"]] == ["video", "audio"]


def test_a_clip_that_starts_elsewhere_is_never_handed_out(
        tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    earlier = tmp_path / "v.ar.mp4"
    earlier.write_bytes(b"the one before")
    monkeypatch.setattr(clean, "facts", lambda _v: {})
    monkeypatch.setattr(clean, "copied", lambda _v, _f, part: bool(part.write_bytes(b"x")))
    monkeypatch.setattr(clean, "in_time", lambda _v, _m: False)
    with pytest.raises(RuntimeError, match="does not start with it"):
        clean.save(tmp_path / "v.mp4", earlier)
    assert earlier.read_bytes() == b"the one before"


def decided(tmp_path: Path, order: Order, video: Path) -> Job:
    return engine.job_for(Task(order), video, tmp_path / "out")


@needs_ffmpeg
def test_a_link_and_a_phone_video_get_their_clip_and_a_file_already_here_does_not(
        tmp_path: Path) -> None:
    video = clip(tmp_path / "v.mp4", *H264, "-c:a", "aac")
    assert decided(tmp_path, Order(LINK, mode="srt"), video).clip
    assert decided(tmp_path, Order(str(tmp_path / "telegram-1" / "v.mp4"), mode="srt"), video).clip
    assert not decided(tmp_path, Order(str(video), mode="srt"), video).clip
    assert not decided(tmp_path, Order(LINK), video).clip
    refused = clip(tmp_path / "w.webm", "-c:v", "libvpx-vp9", "-c:a", "libopus")
    assert decided(tmp_path, Order(str(refused), mode="srt"), refused).clip


@needs_ffmpeg
def test_the_burned_video_and_the_clean_clip_never_replace_each_other(tmp_path: Path) -> None:
    video = clip(tmp_path / "v.mp4", *H264, "-c:a", "aac")
    (tmp_path / "out").mkdir()
    usual = tmp_path / "out" / "v.ar.mp4"
    alone, burned = Order(LINK, mode="srt"), Order(LINK)
    shutil.copy(video, usual)  # what a burn left
    second = decided(tmp_path, alone, video)
    assert [second.output(e).name for e in (".srt", ".mp4")] == ["v.ar.clean.srt",
                                                                  "v.ar.clean.mp4"]
    assert decided(tmp_path, burned, video).output(".mp4") == usual
    clean.save(video, usual)
    assert decided(tmp_path, alone, video).output(".mp4") == usual
    assert decided(tmp_path, burned, video).output(".mp4").name == "v.ar.burned.mp4"


@needs_ffmpeg
def test_the_job_writes_the_pair_and_lists_the_subtitle_file_first(tmp_path: Path) -> None:
    video = clip(tmp_path / "v.mp4", *H264, "-c:a", "aac")
    job = decided(tmp_path, Order(LINK, mode="srt"), video)
    pipeline.write_outputs(job, pipeline.Made(CUES, [], media.probe(video)), pipeline.quiet)
    assert [p.name for p in made_files(job)] == ["v.ar.srt", "v.ar.mp4"]
    assert sorted(p.name for p in (tmp_path / "out").iterdir()) == ["v.ar.mp4", "v.ar.srt"]


def test_a_burned_video_of_before_is_not_listed_as_the_clip(tmp_path: Path) -> None:
    job = Job(tmp_path / "v.mp4", burn=False, out_dir=tmp_path)
    for end in (".srt", ".mp4"):
        job.output(end).write_bytes(b"x")
    assert [p.suffix for p in made_files(job)] == [".srt"]
    assert [p.suffix for p in made_files(replace(job, burn=True))] == [".mp4", ".srt"]


def test_a_sound_file_has_no_clip(tmp_path: Path) -> None:
    job = Job(tmp_path / "v.m4a", burn=False, clip=True, out_dir=tmp_path)
    pipeline.write_outputs(job, pipeline.Made(CUES, [], media.VideoInfo(0, 0, 3.0)),
                           pipeline.quiet)
    assert [p.name for p in made_files(job)] == ["v.ar.srt"]


def test_the_phone_folder_is_the_one_the_bot_makes() -> None:
    source = (Path(clips.__file__).parent.parent / "phone" / "starting.py").read_text("utf-8")
    assert f'f"{clips.PHONE}' in source
