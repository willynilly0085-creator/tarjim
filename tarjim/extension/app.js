import { keepLanguages, keepSetUp, recall } from "./known.js";
import { awaiting, linkState, reachEngine } from "./link.js";
import {
  api, loadKeptWords, loadWords, remember, settings, startJob, t, uiDirection, uiLanguage,
} from "./shared.js";
import { downloadable } from "./posts.js";
import { chosenQuality, onQuality, qualityBlocked, soundOnly } from "./quality.js";
import { clearPending, describeSource } from "./source.js";
import { $, show } from "./dom.js";
import { showEngine } from "./engine.js";
import { clearFile, wireFile } from "./file.js";
import { underWay } from "./jobs.js";
import { claimPending } from "./pairing.js";
import { showLinkedVoices } from "./keys.js";
import { autoPair, openSettings, showPair, wirePanels } from "./panels.js";
import { sendProblem, showProgress, upload } from "./upload.js";
import { watchJobs } from "./watch.js";

const SOON = 300;  // a window with nothing of its own yet says what it waits for
const params = new URLSearchParams(location.search);
const pageMode = params.get("page") === "1";
const state = { url: "", file: null, languages: new Map(), stop: () => {} };

function applyText() {
  document.documentElement.lang = uiLanguage();
  document.documentElement.dir = uiDirection();
  document.querySelectorAll("[data-i18n]").forEach((el) => { el.textContent = t(el.dataset.i18n); });
  document.querySelectorAll("[data-i18n-label]").forEach((el) => {
    el.setAttribute("aria-label", t(el.dataset.i18nLabel));
    el.title = t(el.dataset.i18nLabel);
  });
  document.body.classList.toggle("page", pageMode);
  document.body.classList.toggle("windows", navigator.userAgent.includes("Windows"));
}

// Where the window goes when it has nothing of its own to draw yet: a first use, a browser not
// linked, or tarjim found stopped.
async function firstView(known) {
  if (!(await reachEngine())) return "offline";
  linkState("online");
  await claimPending();
  const refused = await api("/jobs").then(() => "", (error) => error.kind);
  if (refused === "token") return "pair";
  if (refused && refused !== "slow") return "offline";
  if (known.setUp) return "main";
  const setup = await api("/setup", { limit: 1500 }).catch(() => null);
  if (setup?.setup_done === "yes") await keepSetUp();
  return !setup || setup.setup_done === "yes" ? "main" : "setup";
}

async function connect() {
  state.stop();
  const known = await recall();
  const { token } = await settings();
  if (known.setUp && token && $("view-offline").hidden) return openMain();
  const words = known.jobs.some(underWay) ? "stillWorking" : "waitingReply";
  const late = setTimeout(() => awaiting(words), SOON);
  const view = await firstView(known);
  clearTimeout(late);
  awaiting("");
  if (view === "main") return openMain();
  return view === "pair" ? showPair() : show(view);
}

// The jobs could not be asked for: this browser is not linked any more, or tarjim stopped.
async function lost(error) {
  if (error.kind === "token") {
    state.stop();
    return (await claimPending()) === "paired" ? connect() : showPair();
  }
  if (error.kind !== "offline") return;
  const reached = await reachEngine();
  if (reached && !$("view-offline").hidden) return show("main");
  if (reached) return;
  state.stop();
  show("offline");
}

function fillLanguages(languages, target) {
  const select = $("target");
  const kept = select.value || target;
  state.languages.clear();
  languages.forEach((l) => state.languages.set(l.code, l.native));
  select.replaceChildren(...languages.map((l) => new Option(l.native, l.code, false, l.code === kept)));
  syncDialect();
  refreshButton();
}

async function loadLanguages(known, target) {
  const languages = await api("/languages").catch(() => null);
  if (!languages || JSON.stringify(languages) === JSON.stringify(known)) return;
  fillLanguages(languages, target);
  await keepLanguages(languages);
}

function syncDialect() {
  const arabic = $("target").value === "ar";
  $("dialect-field").hidden = !arabic;
  $("voice-narrator").hidden = !arabic;
  if (!arabic && $("voice").value === "fishvoice") $("voice").value = "clone";
}

const persist = () => $("target").value && remember({ ...choices(), voice: $("voice").value });

function fillChoices(saved) {
  document.querySelector(`input[name=dialect][value=${saved.dialect}]`).checked = true;
  const [output, dubVoice] = saved.mode.startsWith("dub-") ? ["dub", saved.mode.slice(4)] : [saved.mode, saved.voice];
  document.querySelector(`input[name=mode][value=${output}]`).checked = true;
  $("voice").value = dubVoice || "gemini";
  syncVoice();
}

// Drawn from what is already known; each answer from tarjim then takes its own place.
async function openMain() {
  state.stop();
  const [known, saved] = [await recall(), await settings()];
  show("main");
  fillChoices(saved);
  fillLanguages(known.languages, saved.target);
  state.stop = watchJobs(state.languages, known.jobs, lost);
  loadLanguages(known.languages, saved.target);
  state.url = await describeSource(pageMode);
  refreshButton();
  await Promise.all([showLinkedVoices($("voice")), showEngine()]);
  syncDialect();
}

function choices() {
  const form = $("order");
  const output = form.mode.value;
  const mode = output === "dub" ? `dub-${$("voice").value}` : output;
  return { target: $("target").value, dialect: form.dialect.value, mode };
}

function syncVoice() {
  $("voice-field").hidden = $("order").mode.value !== "dub";
  soundOnly($("order").mode.value === "srt");
}

function sourceReady() {
  if (!$("target").value) return false;
  if (pageMode && state.file) return true;
  return !qualityBlocked() && (pageMode ? downloadable($("link").value.trim()) : Boolean(state.url));
}

const refreshButton = () => { $("go").disabled = !sourceReady(); };

async function send(options) {
  if (pageMode && state.file) return upload(state.file, options, showProgress);
  const url = pageMode ? $("link").value.trim() : state.url;
  return startJob({ url, ...options, quality: chosenQuality() });
}

async function submit(event) {
  event.preventDefault();
  if (!sourceReady()) return;
  const options = choices();
  await remember({ ...options, voice: $("voice").value });
  $("go").disabled = true;
  $("go").textContent = t("sending");
  $("notice").textContent = "";
  try {
    await send(options);
    $("notice").textContent = t("started");
    await clearPending();
    if (pageMode) clearFile(state);
  } catch (error) {
    if (error.kind === "token") return showPair();
    if (error.kind === "offline") return connect();
    $("notice").textContent = sendProblem(error, state.languages.get(options.target));  // e.g. a link it cannot take
  } finally {
    $("go").textContent = t("translate");
    $("upload").hidden = true;
    refreshButton();
  }
}

function wire() {
  onQuality(refreshButton);
  $("order").addEventListener("submit", submit);
  $("target").addEventListener("change", syncDialect);
  $("order").addEventListener("change", persist);
  document.querySelectorAll("input[name=mode]").forEach((el) => el.addEventListener("change", syncVoice));
  $("open-file-page").addEventListener("click", () => {
    chrome.tabs.create({ url: chrome.runtime.getURL("app.html?page=1") });
    window.close();
  });
  wirePanels({ ready: openMain, back: connect, leave: () => state.stop() });
  wireFile(state, refreshButton);
}

// The kept words draw the window at once; a language changed since is taken when tarjim tells it.
if (await loadKeptWords()) loadWords().then((changed) => changed && applyText());
else await loadWords();
applyText();
wire();
if (params.get("view") === "settings") openSettings();
else if (params.get("pair") === "auto") autoPair(openMain);
else connect();
