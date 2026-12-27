// What the window last knew of tarjim, drawn the moment it opens. On 2026-12-27 it stood empty
// under "connected" while a film was translated: nothing was drawn before four answers came, one
// of them slow, and none had a time limit. Each part has its own key: the background writes the
// jobs too.
const RECENT = 8;
let written = "";

export async function recall() {
  const { knownJobs = [], knownLanguages = [], knownSetUp = false } =
    await chrome.storage.local.get(["knownJobs", "knownLanguages", "knownSetUp"]);
  return { jobs: knownJobs, languages: knownLanguages, setUp: knownSetUp };
}

// The jobs under way and the newest few, written only when something in them changed.
export async function keepJobs(jobs) {
  const ended = jobs.filter((job) => job.finished).slice(0, RECENT).map((job) => job.id);
  const kept = jobs.filter((job) => !job.finished || ended.includes(job.id));
  const text = JSON.stringify(kept);
  if (text === written) return;
  written = text;
  await chrome.storage.local.set({ knownJobs: kept });
}

export const keepLanguages = (languages) => chrome.storage.local.set({ knownLanguages: languages });
export const keepSetUp = () => chrome.storage.local.set({ knownSetUp: true });
