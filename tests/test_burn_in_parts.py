"""A long burn is written in parts side by side: every picture once and at its own time, the sound
whole, and one go when the parts cannot be used."""
import shutil
import subprocess
from pathlib import Path
from typing import Any

import pytest

from tarjim import media
from tarjim.job import PROGRESS
from tarjim.render import burn, burned, parts

FFMPEG = shutil.which("ffmpeg")
SECONDS = 9
needs_x264 = pytest.mark.skipif(
    not FFMPEG or "libx264" not in subprocess.run(
        [str(FFMPEG), "-hide_banner", "-encoders"], capture_output=True, text=True,
        check=False).stdout, reason="needs ffmpeg with x264")
ASS = """[Script Info]
PlayResX: 320
PlayResY: 180

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, Alignment
Style: D,Arial,60,&H00FFFFFF,5

[Events]
Format: Layer, Start, End, Style, Text
Dialogue: 0,0:00:05.00,0:00:06.00,D,HHHH
"""


@pytest.fixture
def clip(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Its picture begins late, as X's do, and its key pictures fall between the even cuts."""
    video = tmp_path / "clip.mp4"
    subprocess.run([str(FFMPEG), "-y", "-loglevel", "error", "-itsoffset", "0.2", "-f", "lavfi",
                    "-i", f"color=black:size=320x180:rate=24000/1001:duration={SECONDS}",
                    "-f", "lavfi", "-i", f"sine=duration={SECONDS}", "-c:v", "libx264", "-g", "17",
                    "-c:a", "aac", str(video)], check=True)
    monkeypatch.setattr(parts, "SHORTEST", 1.0)
    monkeypatch.setattr(burn, "for_quality", lambda *_: [["-c:v", "libx264", "-crf", "20"]])
    return video


def times(video: Path, stream: str) -> list[str]:
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", stream, "-show_entries",
                          "packet=pts_time", "-of", "csv=p=0", str(video)], capture_output=True,
                         text=True, check=True).stdout
    return sorted(line.strip(",") for line in out.split())


def brightest(video: Path) -> list[int]:
    out = subprocess.run(["ffmpeg", "-v", "error", "-i", str(video), "-fps_mode", "passthrough",
                          "-pix_fmt", "gray", "-f", "rawvideo", "-"], capture_output=True,
                         check=True).stdout
    size = 320 * 180
    return [max(out[k:k + size]) > 128 for k in range(0, len(out), size)]


@needs_x264
def test_parts_give_the_same_pictures_times_and_sound_as_one_go(
        clip: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    made = []
    for count in (1, 3):
        monkeypatch.setattr(parts, "how_many", lambda _seconds, count=count: count)
        made.append(burn.burn(clip, ASS, tmp_path / f"{count}.mp4"))
    one, three = made
    assert len(parts.edges(clip, SECONDS)) == 3
    assert times(one, "v:0") == times(three, "v:0") and len(times(one, "v:0")) > 200
    assert times(one, "a:0") == times(three, "a:0")
    assert brightest(one) == brightest(three) and any(brightest(three))


@needs_x264
def test_parts_that_fail_leave_nothing_and_the_burn_goes_in_one(
        clip: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(parts, "how_many", lambda _seconds: 2)
    monkeypatch.setattr(parts, "together", lambda *_: False)
    assert times(burn.burn(clip, ASS, tmp_path / "out.mp4"), "v:0")


def test_only_a_computer_with_cores_and_memory_to_spare_burns_in_parts(
        monkeypatch: pytest.MonkeyPatch) -> None:
    import psutil

    def count(cores: int, memory: int, seconds: float) -> int:
        monkeypatch.setattr(parts.os, "cpu_count", lambda: cores)
        monkeypatch.setattr(psutil, "virtual_memory",
                            type("M", (), {"total": memory * parts.GIB}))
        return parts.how_many(seconds)

    assert count(30, 96, 6000) == 3
    assert count(8, 32, 6000) == 1 and count(16, 8, 6000) == 1 and count(30, 96, 50) == 0


def test_two_sound_tracks_burn_in_one_go(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(media, "run", lambda *_a, **_k: pytest.fail("nothing is cut"))
    monkeypatch.setattr(parts, "edges", lambda _v, seconds: [] if not seconds else [0.0, 1.0])
    monkeypatch.setattr(media, "probe", lambda _v: media.VideoInfo(1, 1, 6000.0))
    burning = parts.Burning(tmp_path / "v.mp4", tmp_path, lambda *_: [], [], 2)
    assert not parts.in_parts(burning, [], tmp_path / "o.mp4")


def test_the_count_adds_the_parts_up(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    told: list[tuple[int, int]] = []
    for k, at in enumerate((2_000_000, 3_000_000)):
        (tmp_path / burned.LOG.format(k)).write_text(f"out_time_us=5\nout_time_us={at}\n")
    monkeypatch.setattr(burned, "length", lambda _v: 10_000_000)
    monkeypatch.setattr(burned, "SECONDS", 0.01)
    token = PROGRESS.set(lambda *count: told.append(count))
    try:
        with burned.followed(tmp_path / "v.mp4", tmp_path):
            import time
            time.sleep(0.1)
    finally:
        PROGRESS.reset(token)
    assert set(told) == {(5_000_000, 10_000_000)}


def test_a_log_not_written_yet_counts_nothing(tmp_path: Path) -> None:
    log: Any = tmp_path / "none.txt"
    assert burned.reached(log) == 0
