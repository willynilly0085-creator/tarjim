import { $, show } from "./dom.js";
import { keyStatus, saveKey } from "./keys.js";
import { askToPair, claimPending, openPage, sendWaitingJob } from "./pairing.js";
import { ApiError, api, remember, settings, t } from "./shared.js";
import { chooseTextMode } from "./textcard.js";
import { showXSignin, wireXSignin } from "./xsignin.js";

window.addEventListener("unhandledrejection", (event) => {
  if (!(event.reason instanceof ApiError)) return;
  event.preventDefault();
  if (event.reason.kind === "slow") return;  // busy, not stopped: what is drawn stays
  if (event.reason.kind === "token") showPair();
  else show("offline");
});

async function pair(event, ready) {
  event.preventDefault();
  await remember({ token: $("token").value.trim() });
  try {
    await api("/jobs");
    $("pair-error").hidden = true;
    await ready();
  } catch (error) {
    $("pair-error").textContent = t(["offline", "slow"].includes(error.kind) ? "actionOffline" : "pairWrong");
    $("pair-error").hidden = false;
  }
}

function showWaiting() {
  $("pair-waiting").hidden = false;
  $("pair-waiting").textContent = t("pairWaiting");
}

// The waiting note stays on the pairing screen until the request is answered.
export async function showPair() {
  show("pair");
  const { pairId } = await chrome.storage.local.get(["pairId"]);
  if (pairId) showWaiting();
}

const wait = (ms) => new Promise((resolve) => setTimeout(resolve, ms));
const ATTEMPTS = 400;
const ENDED = { denied: "pairDenied", none: "pairExpired" };
const NOTICE = "pair-waiting";
let pageTab = null;

// Allow is pressed on tarjim's page, and going there closes this popup: so the page opens behind
// it, and a notification says what to do until the request is answered.
function notice() {
  chrome.notifications.create(NOTICE, { type: "basic", iconUrl: "icons/128.png", title: t("appName"),
    message: t("pairWaiting"), requireInteraction: true });
}

async function showPage() {
  const shown = pageTab && await chrome.tabs.update(pageTab.id, { active: true }).catch(() => null);
  if (!shown) await openPage();
}

async function answer() {
  for (let i = 0; i < ATTEMPTS; i += 1) {
    await wait(1500);
    const result = await claimPending();
    if (result === "unreachable") $("pair-waiting").textContent = t("pairUnreachable");
    else if (result === "waiting") showWaiting();
    else return result;
  }
  return "none";
}

export async function autoPair(ready) {
  show("pair");
  const asked = await askToPair();
  if (!asked?.id) return show("offline");
  showWaiting();
  notice();
  $("open-tarjim").hidden = false;
  pageTab = await openPage("", false);
  const result = await answer();
  chrome.notifications.clear(NOTICE);
  if (result !== "paired") return void ($("pair-waiting").textContent = t(ENDED[result] || "pairExpired"));
  await sendWaitingJob();
  return ready();
}

async function fillSummary() {
  const box = $("connection-summary");
  box.textContent = t("loading");
  const [now, phone] = await Promise.all([api("/connections/current").catch(() => null),
    api("/phone").catch(() => null)]);
  if (!now) return void (box.textContent = t("summaryFailed"));
  const row = (label, value) => [Object.assign(document.createElement("dt"), { textContent: label }),
    Object.assign(document.createElement("dd"), { textContent: value })];
  box.replaceChildren(...row(t("summaryTranslate"), now.model ? `${now.name} · ${now.model}` : now.name),
    ...row(t("summaryListen"), now.listen === "local" ? t("onDevice") : now.listen_name),
    ...(phone ? row(t("summaryPhone"), phone.paired ? `${t("phoneLinked")} \u2066@${phone.bot}\u2069` : t("phoneNotLinked")) : []));
  $("open-phone").textContent = t(phone?.paired ? "phoneSettingsButton" : "phoneLinkButton");
}

const TEXT_HINTS = { menu: "textHintMenu", button: "textHintButton", card: "textHintCard" };

// The browser asks the person before tarjim may look at what they select on every page; when
// they say no, the choice goes back to what it was.
async function pickTextMode(event) {
  const allowed = await chooseTextMode(event.target.value);
  const { textMode } = await settings();
  document.querySelector(`input[name=textMode][value=${textMode}]`).checked = true;
  $("text-mode-note").textContent = t(allowed ? TEXT_HINTS[textMode] : "textModeRefused");
}

export async function openSettings() {
  showXSignin();
  const saved = await settings();
  document.querySelector(`input[name=textMode][value=${saved.textMode}]`).checked = true;
  $("text-mode-note").textContent = t(TEXT_HINTS[saved.textMode]);
  $("server").value = saved.server;
  $("settings-token").value = saved.token;
  const keys = await keyStatus().catch(() => ({}));
  $("settings-fish").placeholder = keys.fish ? t("keySet") : "";
  show("settings");
  await fillSummary();
}

const openSetup = () => openPage("#setup");

async function saveSettings(event) {
  event.preventDefault();
  await remember({ server: $("server").value.trim(), token: $("settings-token").value.trim() });
  const typed = $("settings-fish").value.trim();
  $("settings-notice").textContent = typed ? t("keyChecking") : "";
  const problem = await saveKey("fish", typed).catch(() => t("keyFailed"));
  $("settings-notice").textContent = problem || t("saved");
  if (typed && !problem) {
    $("settings-fish").value = "";
    $("settings-fish").placeholder = t("keySet");
  }
}

// "Try again" and "I finished" say so when nothing changed, instead of showing the same screen.
function againOn(view, note, words, back) {
  return async () => {
    $(note).textContent = t("loading");
    await back();
    $(note).textContent = $(`view-${view}`).hidden ? "" : t(words);
  };
}

export function wirePanels({ ready, back, leave }) {
  $("pair-form").addEventListener("submit", (event) => pair(event, ready));
  $("pair-auto").addEventListener("click", () => autoPair(ready));
  $("open-tarjim").addEventListener("click", showPage);
  $("open-setup").addEventListener("click", openSetup);
  $("open-all-settings").addEventListener("click", () => openPage("#prefs"));
  $("open-keys-settings").addEventListener("click", () => openPage("#connect"));
  $("open-phone").addEventListener("click", () => openPage("#phone"));
  $("open-full-setup").addEventListener("click", openSetup);
  $("setup-done").addEventListener("click", againOn("setup", "setup-note", "setupNotDone", back));
  $("settings-form").addEventListener("submit", saveSettings);
  document.querySelectorAll("input[name=textMode]").forEach((el) => el.addEventListener("change", pickTextMode));
  $("retry-connect").addEventListener("click", againOn("offline", "offline-note", "stillOffline", back));
  wireXSignin();
  $("close-settings").addEventListener("click", back);
  $("open-settings").addEventListener("click", () => { leave(); openSettings(); });
}
