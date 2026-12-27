"""Where the picture cuts, for the lines that end at a cut; moved out of pipeline.py 2026-12-27."""
import json

from tarjim import media
from tarjim.job import Job
from tarjim.prefs.active import active


def cuts_for(job: Job) -> list[float]:
    """Where the picture cuts, at the person's sensitivity; none when lines are not to end at
    them (2026-11-09). Each sensitivity keeps its own cuts."""
    timing = active().timing
    if not timing.end_at_cuts:
        return []
    usual = timing.scene_sensitivity == media.SCENE_THRESHOLD
    cached = job.cache / ("cuts.json" if usual else f"cuts-{timing.scene_sensitivity:g}.json")
    if cached.exists():
        return list(json.loads(cached.read_text(encoding="utf-8")))
    cuts = media.scene_cuts(job.video, timing.scene_sensitivity)
    if cuts is None:
        return []
    cached.write_text(json.dumps(cuts), encoding="utf-8")
    return cuts
