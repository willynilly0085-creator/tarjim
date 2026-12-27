// The list of jobs kept up to date while the window is open.
import { $ } from "./dom.js";
import { renderJobs, underWay } from "./jobs.js";
import { keepJobs } from "./known.js";
import { awaiting, LATE, linkState } from "./link.js";
import { ApiError, api } from "./shared.js";
import { noticeJobs } from "./star.js";

const EVERY = 2000;
const LIMIT = 8000;

// The jobs as last known at once, then as tarjim tells them, one question at a time: asked every
// two seconds whatever came back, questions piled up on a busy tarjim. When no answer comes the
// rows stay and a line says so. lost: tarjim refused, or no longer knows this browser.
export function watchJobs(languages, known, lost) {
  let going = true;
  let busy = known.some(underWay);
  const late = () => {
    if (!going || $("view-main").hidden) return;  // another screen says its own words
    linkState("unknown");
    awaiting(busy ? "stillWorking" : "waitingReply");
  };
  const draw = (jobs) => {
    busy = jobs.some(underWay);
    renderJobs(jobs, languages, refresh);
  };
  const answered = (jobs) => {
    if (!going) return;
    linkState("online");
    awaiting("");
    draw(jobs);
    keepJobs(jobs);
    noticeJobs(jobs);
  };
  async function refresh() {
    const slow = setTimeout(late, LATE);
    try {
      answered(await api("/jobs", { limit: LIMIT }));
    } catch (error) {
      if (!(error instanceof ApiError)) console.error(error);
      else if (going) await lost(error);
    } finally {
      clearTimeout(slow);
    }
  }
  const keepAsking = async () => {
    while (going) {
      await refresh();
      await new Promise((done) => setTimeout(done, EVERY));
    }
  };
  if (known.length) draw(known);
  keepAsking();
  return () => { going = false; };
}
