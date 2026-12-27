import { buildMenus, isMode, OTHER, refreshMenus } from "./menus.js";
import { keepJobs } from "./known.js";
import { claimPending, sendWaitingJob, shareChoices } from "./pairing.js";
import { clickedPost, downloadable } from "./posts.js";
import { ApiError, api, errorLabel, loadWords, remember, t } from "./shared.js";
import { answer, reachOpenPages, showCard, syncSelection, TEXT } from "./textcard.js";
import { finishPending, xSaid } from "./xsignin.js";

const POLL = "poll";

self.addEventListener("unhandledrejection", (event) => {
  if (event.reason instanceof ApiError) event.preventDefault();
});

async function start() {
  await loadWords();
  buildMenus();
  await shareChoices().catch(() => null);
  syncSelection();
  chrome.alarms.create(POLL, { periodInMinutes: 0.5 });
}

chrome.runtime.onInstalled.addListener(start);
chrome.runtime.onInstalled.addListener(({ reason }) => { if (reason === "update") reachOpenPages(); });
chrome.runtime.onStartup.addListener(start);
chrome.storage.onChanged.addListener((changes) => { if (changes.target || changes.mode) buildMenus(); });

async function pickUrl(info, tab) {
  const direct = [info.linkUrl, info.srcUrl].find(downloadable);
  return direct || [await clickedPost(info, tab), info.pageUrl, tab?.url].find(downloadable) || "";
}

function notify(id, title, message) {
  chrome.notifications.create(id, { type: "basic", iconUrl: "icons/128.png", title, message });
}

// The selected text's translation, in a card under it; said plainly where no card can be shown.
async function translateSelection(tab, frameId, text) {
  await loadWords();
  if (tab?.id && await showCard(tab, frameId, text)) return;
  notify(`nocard-${Date.now()}`, t("appName"), t("textNoPage"));
}

chrome.runtime.onMessage.addListener(answer);
chrome.permissions.onAdded.addListener(syncSelection);
chrome.permissions.onRemoved.addListener(syncSelection);

// Firefox closes the window while it asks for the X sign-in: the job it was asked for is sent
// from here, after a moment that lets a window still open send it itself (xsignin.js).
chrome.permissions.onAdded.addListener(async ({ permissions = [] }) => {
  if (!permissions.includes("cookies")) return;
  await new Promise((done) => setTimeout(done, 1500));
  const outcome = await finishPending();
  if (!outcome) return;
  await loadWords();
  notify(`x-signin-${Date.now()}`, t("appName"), t(xSaid(outcome)));
  refresh();
});
chrome.commands?.onCommand.addListener((command, tab) => {
  if (command === "translate-selection") translateSelection(tab);
});

chrome.contextMenus.onClicked.addListener(async (info, tab) => {
  await loadWords();
  if (info.menuItemId === OTHER) {
    chrome.tabs.create({ url: chrome.runtime.getURL("app.html?page=1") });
    return;
  }
  if (info.menuItemId === TEXT) return void translateSelection(tab, info.frameId, info.selectionText);
  if (!isMode(info.menuItemId)) return;
  const url = await pickUrl(info, tab);
  if (!url) {
    notify(`nourl-${Date.now()}`, t("appName"), t("menuNoVideo"));
    return;
  }
  // The window opens on this link with the kind picked here, and the person picks the quality
  // there; when the browser cannot open it from a menu, the full page does the same.
  const mode = info.menuItemId;
  await remember({ ...(mode.startsWith("dub-") ? { mode, voice: mode.slice(4) } : { mode }),
    pendingLink: { url, at: Date.now() } });
  await chrome.action.openPopup().catch(() => chrome.tabs.create({ url: chrome.runtime.getURL("app.html?page=1") }));
});

chrome.alarms.onAlarm.addListener(async (alarm) => {
  if (alarm.name !== POLL) return;
  if (await loadWords()) buildMenus();
  await matchEngine();
  await refreshMenus();
  if ((await claimPending()) === "paired") {
    chrome.notifications.clear("pair-code");  // the code the popup left on screen
    notify(`paired-${Date.now()}`, t("appName"), t("pairedNotice"));
    await sendWaitingJob();
  }
  refresh();
});

// After the engine updates itself it refreshes this extension's folder; reload to match it. A
// reload that still found the old files (an engine from before 1.0.62 could report a version it
// had not copied yet) is tried again after an hour, not given up on.
const RETRY = 60 * 60 * 1000;

async function matchEngine() {
  // Only a copy loaded from tarjim's own folder changes when it is reloaded: one installed from
  // a store keeps its files, would never match, and would be reloaded every hour for nothing.
  const self = await chrome.management?.getSelf?.().catch(() => null);
  if (self && self.installType !== "development") return;
  const engine = (await api("/update").catch(() => null))?.extension;
  const { reloadedFor, reloadedAt = 0 } = await chrome.storage.local.get(["reloadedFor", "reloadedAt"]);
  if (!engine || engine === chrome.runtime.getManifest().version) return;
  if (engine === reloadedFor && Date.now() - reloadedAt < RETRY) return;
  await chrome.storage.local.set({ reloadedFor: engine, reloadedAt: Date.now() });
  chrome.runtime.reload();
}

async function refresh() {
  let jobs;
  try {
    jobs = await api("/jobs");
  } catch (error) {
    if (error.kind !== "slow") chrome.action.setBadgeText({ text: "" });
    return;
  }
  await keepJobs(jobs);
  const active = jobs.filter((job) => !job.finished).length;
  chrome.action.setBadgeBackgroundColor({ color: "#e8c547" });
  chrome.action.setBadgeText({ text: active ? String(active) : "" });
  await announce(jobs);
}

async function announce(jobs) {
  const { seen = {} } = await chrome.storage.session.get("seen");
  for (const job of jobs.filter((j) => j.finished && seen[j.id] === false)) {
    const done = job.stage === "done";
    notify(job.id, done ? t("notifyDone") : t("notifyFailed"), done ? job.title : errorLabel(job));
  }
  const next = Object.fromEntries(jobs.map((job) => [job.id, job.finished]));
  await chrome.storage.session.set({ seen: next });
}
