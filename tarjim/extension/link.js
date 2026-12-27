// Whether tarjim answers, and what the window says while it does not.
import { $, show } from "./dom.js";
import { api, t, wakeEngine } from "./shared.js";

export const LATE = 1500;  // an answer later than this is said to be awaited
const PING = 5000;

// online, offline, or unknown while an answer is awaited.
export function linkState(state) {
  $("link-state").dataset.state = state;
  if (state !== "unknown") $("link-text").textContent = t(state === "online" ? "statusOnline" : "statusOffline");
}

export function awaiting(words) {
  $("refreshing").textContent = words ? t(words) : "";
  $("refreshing").hidden = !words;
}

// A tarjim too busy to answer in time is there; only one that refuses is stopped.
const there = () => api("/ping", { limit: PING }).then(() => true, (error) => error.kind === "slow");

// A stopped engine is started from here when tarjim registered the way to (shared.js wakeEngine);
// the offline panel says so while it starts, and stays only if it could not.
export async function reachEngine() {
  if (await there()) return true;
  linkState("offline");
  show("offline");
  $("offline-note").textContent = t("waking");
  const woken = await wakeEngine();
  $("offline-note").textContent = "";
  return woken;
}
