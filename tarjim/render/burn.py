"""Burn the subtitles, and tarjim's mark (render/mark.py), into the picture in one pass. ffmpeg
reads the subtitle file's name inside a filter description, where quotes, colons and backslashes
have meanings of their own, so the file is written under a plain name and ffmpeg runs in that
folder. The mark's logo is a second input, opened as a PNG and nothing else.

The encoders aim at a quality, not a size, and on a clip that was already compressed hard (a
phone video, a download) that alone made the result two to three times larger than the source:
measured, 48 MB in and 127 MB out. Writing text onto a picture adds no detail worth those bits,
so the result may spend a little more than the source did and no more.

A little more than the source counted in H.264's bits, though: most videos from YouTube and
other sites come as AV1 or VP9, which draw the same picture with about half and two thirds of
H.264's bits. Capped at the source's own rate, a 1080p AV1 download came out visibly softer
(the owner: "do not compress the video and spoil its quality"), so the cap is weighed by the
source's codec. The result stays H.264, which every phone and editor plays, in the 8-bit 4:2:0
picture every phone and browser decodes, with a sound an MP4 player plays. A picture smaller
than 1080p is enlarged before the subtitles are drawn, so its letters are sharp (render/sharp.py).
"""
import tempfile
from pathlib import Path

from tarjim.media import picture, run, source, tool, video_kbps
from tarjim.prefs.active import active
from tarjim.render.burned import followed, told
from tarjim.render.encoders import for_quality
from tarjim.render.mark import LOGO, Mark, overlay, with_mark
from tarjim.render.parts import Burning, in_parts
from tarjim.render.sharp import Enlarged, drawn_size, enlarged, grown, scale_filter
from tarjim.whole import whole

PLAIN = "subtitles.ass"
HEADROOM = 1.15
# The person's output.quality (2026-11-09): a higher quality aims lower (encoders.AIMS) and
# may spend more than the source did, or the aim is held back by the ceiling.
HEADROOMS = {"normal": HEADROOM, "high": 1.6, "best": 3.0}
# "best" (2026-12-26): a clip posted on X is compressed there a second time, so what the burn lost
# showed (a viewer: "the quality is awful"). Measured on seven requests burned both ways, after a
# pass like X's own the picture away from the letters gained 0.3 to 3.9 dB (XPSNR) over "normal",
# most on weak clips; "high" gained nothing on those, held at the letters' floor, so "best" raises
# the floor too. It stays under what X takes, 25 Mb/s, unless "normal" would already go over it.
FLOORS = {"best": 4}
MOST_KBPS = 25_000
WEIGHTS = {"av1": 2.0, "vp9": 1.6, "hevc": 1.6}
# The least the ceiling may be, in kilobits a second for each million pixels drawn (2026-11-10).
# A weak download says a tiny rate (a 270-line clip: 45 kbps); enlarged four times to draw sharp
# letters its ceiling was 180 kbps for a 1080-line picture, sixteen times the pixels, and the
# letters' edges were the first thing the encoder gave up. The encoders still aim at a quality,
# so a plain picture spends far less than this; it is only room for the letters when needed.
LETTERS_KBPS = 1000
# Left as it is, a 10-bit or 4:2:2 source gives an H.264 that phones and browsers refuse.
PLAYABLE = ",format=yuv420p"
# Sound every MP4 player plays as it is; Vorbis, Opus or PCM in an MP4 is silent on many.
COPIED = {"aac", "mp3", "ac3", "eac3"}


def burn(video: Path, subtitles: str, target: Path, mark: Mark | None = None) -> Path:
    """The video with these subtitles (an .ass text) and, unless it is None, the mark."""
    with tempfile.TemporaryDirectory(prefix="tarjim-burn-") as folder:
        (Path(folder) / PLAIN).write_text(with_mark(subtitles, mark), encoding="utf-8")
        return encode(video.resolve(), target.resolve(), Path(folder), mark)


def drawing(mark: Mark | None, by: Enlarged | None = None,
            around: tuple[str, str] = ("", "")) -> list[str]:
    draw = f"{scale_filter(by)}{around[0]}ass={PLAIN}{around[1]}"
    if mark is None:
        return ["-vf", f"{draw}{PLAYABLE}"]
    return [*picture(LOGO), "-filter_complex", f"[0:v]{draw}[subtitled];"
            + overlay(grown(mark, by), "subtitled") + PLAYABLE]


def enlargement(folder: Path, frame: str = "1080") -> Enlarged | None:
    """How much to enlarge the picture, from the size the subtitle file was laid out for, up
    to the frame the person chose (output.enlarge)."""
    drawn = folder / PLAIN
    if not drawn.is_file():
        return None
    return enlarged(drawn_size(drawn.read_text(encoding="utf-8")), frame)


def sound_codecs(video: Path) -> list[str]:
    out = run([tool("ffprobe"), "-v", "error", "-select_streams", "a", "-show_entries",
               "stream=codec_name", "-of", "csv=p=0", *source(video)])
    return [name.strip().lower() for name in out.stdout.splitlines() if name.strip()]


def sound(codecs: list[str]) -> list[str]:
    if set(codecs) <= COPIED:
        return ["-c:a", "copy"]
    return ["-c:a", "aac", "-b:a", "192k"]


def ceiling(rate: int) -> list[str]:
    return ["-maxrate", f"{rate}k", "-bufsize", f"{2 * rate}k"] if rate else []


def codec(video: Path) -> str:
    out = run([tool("ffprobe"), "-v", "error", "-select_streams", "v:0", "-show_entries",
               "stream=codec_name", "-of", "csv=p=0", *source(video)])
    return out.stdout.strip().lower()


def ceiling_kbps(video: Path) -> int:
    """The most the burned picture may spend: the source's rate, as H.264 would need it; 0 (no
    ceiling) when the file does not say its rate."""
    kbps = video_kbps(video)
    return int(kbps * HEADROOM * WEIGHTS.get(codec(video), 1.0)) if kbps else 0


def letters_floor(folder: Path, by: Enlarged | None) -> int:
    """Room for sharp letters at the size the picture is drawn at, whatever the source spent."""
    drawn = folder / PLAIN
    laid = drawn_size(drawn.read_text(encoding="utf-8")) if drawn.is_file() else (0, 0)
    width, height = (by.width, by.height) if by else laid
    return round(width * height / 1_000_000 * LETTERS_KBPS)


def allowed(rate: float, floor: int, quality: str) -> int:
    """The most this burn may spend at the person's quality; 0 when the source's rate is unknown."""
    if not rate:
        return 0
    more = round(rate * HEADROOMS.get(quality, HEADROOM) / HEADROOM)
    asked = max(more, floor * FLOORS.get(quality, 1))
    return max(min(asked, MOST_KBPS), round(rate), floor) if quality == "best" else asked


def encode(video: Path, target: Path, folder: Path, mark: Mark | None) -> Path:
    chosen = active().output  # the job's own (2026-11-09)
    by = enlargement(folder, chosen.enlarge)
    codecs = sound_codecs(video)
    burning = Burning(video, folder, lambda *around: drawing(mark, by, around), sound(codecs),
                      len(codecs))
    rate = allowed(ceiling_kbps(video) * (by.factor if by else 1.0), letters_floor(folder, by),
                   chosen.quality)
    with whole(target) as part, followed(video, folder):
        first_that_works(burning, (rate, chosen.quality), part)
    return target


def in_one_go(burning: Burning, encoder: list[str], part: Path) -> str | None:
    """What went wrong, or None."""
    result = run([tool("ffmpeg"), "-y", "-hide_banner", "-loglevel", "error", *told(),
                  *source(burning.video), *burning.drawing("", ""), *burning.sound, "-movflags",
                  "+faststart", *encoder, str(part)], cwd=burning.folder)
    good = result.returncode == 0 and part.exists() and part.stat().st_size > 0
    return None if good else result.stderr.strip()[-200:]


def first_that_works(burning: Burning, aim: tuple[int, str], part: Path) -> None:
    rate, quality = aim
    errors, limit = [], ceiling(rate)
    for encoder in for_quality(rate, quality):
        asked = [*encoder, *limit]
        if "libx264" in encoder and in_parts(burning, asked, part):
            return
        if (wrong := in_one_go(burning, asked, part)) is None:
            return
        errors.append(wrong)
    raise RuntimeError("burn failed: " + " | ".join(errors))
