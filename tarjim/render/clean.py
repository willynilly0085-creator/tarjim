"""The clip itself beside its subtitle file: nothing drawn on it, no subtitles and no mark, ready
to upload to X with the .srt (2026-12-28, the owner: "the two together").

The picture and the sound are copied as they are, so nothing is lost; only what X would refuse is
written again, the picture or the sound alone where the other is fine. X takes H.264 in 8-bit
4:2:0, whole frames, square pixels, at most 60 a second, with AAC-LC in one or two channels
(docs.x.com, media best practices). The size is left alone: how large a picture may be depends on
the account. The .srt is timed from the start of the source, so a written clip whose picture or
sound begins at another moment is not handed out."""
import json
import tempfile
from fractions import Fraction
from pathlib import Path
from typing import Any

from tarjim.media import run, source, tool
from tarjim.render.burn import PLAYABLE, allowed, ceiling_kbps, first_that_works
from tarjim.render.burned import followed
from tarjim.render.parts import Burning
from tarjim.whole import whole

# Kept in the file, so a video with the subtitles drawn on it is never taken for the clean one.
NOTE = "the original clip, nothing drawn on it"
FASTEST = 60.5  # pictures a second; a phone's 60 is often a little more
APART = 0.08  # seconds: two pictures of a film, less than anyone sees
SHORTER = 1.0
KBPS_PER_MILLION = 4000  # the least room a picture written again gets, for each million pixels
SQUARE = "yadif=deint=interlaced,scale=trunc(iw*sar/2)*2:trunc(ih/2)*2,setsar=1"
AAC = ["-c:a", "aac", "-b:a", "192k", "-ac", "2"]
Facts = dict[str, Any]


def facts(video: Path) -> Facts:
    """What ffprobe says of the file; nothing for one it cannot read."""
    out = run([tool("ffprobe"), "-v", "error", "-show_streams", "-show_format", "-of", "json",
               *source(video)])
    return dict(json.loads(out.stdout or "{}"))


def streams(found: Facts, kind: str) -> list[Facts]:
    return [s for s in found.get("streams", []) if s.get("codec_type") == kind
            and not s.get("disposition", {}).get("attached_pic")]


def speed(picture: Facts) -> float:
    try:
        return float(Fraction(str(picture.get("avg_frame_rate"))))
    except (ValueError, ZeroDivisionError):
        return 0.0


def picture_taken(found: Facts) -> bool:
    return all(p.get("codec_name") == "h264" and p.get("pix_fmt") in ("yuv420p", "yuvj420p")
               and p.get("field_order", "unknown") in ("unknown", "progressive")
               and p.get("sample_aspect_ratio", "1:1") in ("1:1", "0:1")
               and speed(p) <= FASTEST for p in streams(found, "video"))


def sound_taken(found: Facts) -> bool:
    return all(s.get("codec_name") == "aac" and s.get("profile") == "LC"
               and int(s.get("channels", 0)) in (1, 2) for s in streams(found, "audio"))


def taken_by_x(video: Path) -> bool:
    """Whether X takes this file just as it is (an MP4 or a MOV)."""
    found = facts(video)
    held = "mp4" in str(found.get("format", {}).get("format_name", "")).split(",")
    return held and bool(streams(found, "video")) and picture_taken(found) and sound_taken(found)


def is_clean(video: Path) -> bool:
    told = facts(video).get("format", {}).get("tags", {}) if video.is_file() else {}
    return bool(told.get("comment") == NOTE)


def begins(found: Facts) -> list[float]:
    """When the picture and the sound begin, counted from the start of the file."""
    zero = float(found.get("format", {}).get("start_time", 0.0))
    first = [streams(found, kind)[:1] for kind in ("video", "audio")]
    return [float(s.get("start_time", zero)) - zero for some in first for s in some]


def in_time(video: Path, made: Path) -> bool:
    ours, theirs = begins(facts(made)), begins(facts(video))
    return len(ours) == len(theirs) and all(
        abs(a - b) <= APART for a, b in zip(ours, theirs, strict=True))


def as_long(video: Path, made: Path) -> bool:
    a, b = (float(facts(v).get("format", {}).get("duration", 0.0)) for v in (video, made))
    return a - b <= SHORTER


def kept(found: Facts) -> list[str]:
    """The sound, copied where X takes it, and what the file says of itself."""
    return ["-sn", "-dn", *(["-c:a", "copy"] if sound_taken(found) else AAC), "-metadata",
            f"comment={NOTE}"]


def copied(video: Path, found: Facts, part: Path) -> bool:
    done = run([tool("ffmpeg"), "-y", "-hide_banner", "-loglevel", "error", *source(video),
                *kept(found), "-c:v", "copy", "-movflags", "+faststart", str(part)])
    return done.returncode == 0 and in_time(video, part) and as_long(video, part)


def written(video: Path, found: Facts, part: Path) -> None:
    """The picture again, as clear as a burn's best: X compresses it once more on its side."""
    picture = streams(found, "video")[0]
    floor = int(picture["width"]) * int(picture["height"]) * KBPS_PER_MILLION // 1_000_000
    filters = f"{SQUARE},fps=60" if speed(picture) > FASTEST else SQUARE
    with tempfile.TemporaryDirectory(prefix="tarjim-clip-") as folder:
        burning = Burning(video, Path(folder), lambda before, after: [
            "-vf", f"{before}{filters}{after}{PLAYABLE}"], kept(found),
            len(streams(found, "audio")))
        with followed(video, Path(folder)):
            first_that_works(burning, (allowed(ceiling_kbps(video), floor, "best"), "best"), part)


def save(video: Path, target: Path) -> Path:
    """The clip under this name; the earlier one stays until the new one is whole."""
    video, found = video.resolve(), facts(video)
    with whole(target.resolve()) as part:
        if not (picture_taken(found) and copied(video, found, part)):
            written(video, found, part)
        if not in_time(video, part):
            raise RuntimeError("the clip saved for the subtitle file does not start with it")
    return target
