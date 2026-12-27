// How far a job is: the share of its steps that are done, each step counting the same, and inside
// a step what tarjim counted there (bytes, pieces heard, parts translated, seconds burned). A step
// it cannot count adds nothing until it ends. It is not a share of the time.
import { stepsFor } from "./shared.js";

const reached = new Map();

export function percent(job) {
  const steps = stepsFor(job);
  const step = steps.indexOf(job.stage);
  if (step < 0) return 0;
  const [done, total] = job.progress || [0, 0];
  const part = total > 0 ? Math.min(done / total, 1) : 0;
  const now = Math.min(99, Math.floor((100 * (step + part)) / steps.length));
  // A video and its sound are two downloads, each counted from nothing: it never steps back.
  const before = reached.get(job.id);
  const shown = before?.stage === job.stage ? Math.max(before.shown, now) : now;
  reached.set(job.id, { stage: job.stage, shown });
  return shown;
}
