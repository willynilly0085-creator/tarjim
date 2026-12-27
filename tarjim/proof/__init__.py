"""The check of a long video's subtitles before its job says it is done (2026-12-27).

The owner: "it must not tell me it is finished before the whole translation was checked: every line
at its time, no speech without a translation, no sentence cut or invented; and when the video has
subtitles written by its maker, compare the meaning line by line." A film of 1:48 had come out with
lines at the wrong moments and wrong meanings, and what found them was reading every line against
the sound and against the English its author had drawn on the picture. That is this step.

- written.py: the subtitles already drawn on the picture, as strips of it; sheets.py reads them.
- ask.py: every line put beside its sound and the maker's own words, a few minutes at a time;
  rounds.py asks, and asks once more for the lines passed over.
- times.py: a line that is not up while the maker's same line is, moved to it.
- mend.py: a wrong line corrected, a missing one added, an invented one taken out.
- run.py: the step itself; beside.py: its place in a job; told.py: the lines still in doubt."""
