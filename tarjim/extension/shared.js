export const DEFAULTS = { server: "http://127.0.0.1:17653", token: "", target: "ar", dialect: "saudi", mode: "burn", voice: "gemini", textMode: "menu", textOther: "" };

export const STAGES = ["downloading", "hearing", "timing", "translating", "checking", "writing", "burning", "dubbing"];
const STAGE_KEYS = {
  queued: "stageQueued", downloading: "stageDownloading", hearing: "stageHearing", timing: "stageTiming",
  translating: "stageTranslating", checking: "stageChecking", writing: "stageWriting", burning: "stageBurning", dubbing: "stageDubbing",
  done: "stageDone", failed: "stageFailed", cancelled: "stageCancelled",
};
const ERROR_KEYS = { quota: "errQuota", account: "errAccount", media: "errMedia", long: "errLong", list: "errList", signin: "errSignin", key: "errKey", download: "errDownload", tools: "errTools", parts: "errParts", dub: "errDub", updated: "errUpdated", in_use: "errInUse", x_signin: "errXSignin", x_account: "errXAccount", x_silent: "errXSilent" };

const RTL = new Set(["ar", "fa", "ur", "he"]);
const LOCALES = new Set(["ar", "en", "es", "fr", "pt", "de", "ru", "tr", "hi", "ur", "id", "ja", "zh", "ko"]);
let words = null;
let chosen = "";

function fill(entry, subs) {
  return entry.message.replace(/\$([A-Za-z_]+)\$/g, (_, name) => {
    const slot = entry.placeholders?.[name.toLowerCase()]?.content || "$1";
    return subs[Number(slot.slice(1)) - 1] ?? "";
  });
}

export const t = (key, ...subs) =>
  (words?.[key] ? fill(words[key], subs) : chrome.i18n.getMessage(key, subs)) || key;

export const uiLanguage = () => chosen || chrome.i18n.getUILanguage().slice(0, 2);
export const uiDirection = () => (RTL.has(uiLanguage()) ? "rtl" : "ltr");

async function askLanguage() {
  const { server } = await settings();
  const signal = AbortSignal.timeout(2000);
  const reply = await fetch(`${server.replace(/\/+$/, "")}/ui-language`, { signal }).catch(() => null);
  return reply?.ok ? (await reply.json().catch(() => ({}))).language || "" : "";
}

// The words last used, at once and without asking tarjim; false before there are any.
export async function loadKeptWords() {
  const { uiLanguage: stored } = await chrome.storage.local.get("uiLanguage");
  if (!LOCALES.has(stored)) return false;
  await useWords(stored);
  return true;
}

async function useWords(language) {
  words = await (await fetch(chrome.runtime.getURL(`_locales/${language}/messages.json`))).json();
  chosen = language;
}

export async function loadWords() {
  const stored = (await chrome.storage.local.get("uiLanguage")).uiLanguage || "";
  const language = (await askLanguage()) || stored;
  if (!LOCALES.has(language)) return false;
  const changed = language !== chosen;
  await useWords(language);
  if (language !== stored) await chrome.storage.local.set({ uiLanguage: language });
  return changed;
}

export class ApiError extends Error {
  constructor(kind, status = 0) {
    super(kind);
    this.kind = kind;
    this.status = status;
  }
}

export async function settings() {
  return { ...DEFAULTS, ...(await chrome.storage.local.get(Object.keys(DEFAULTS))) };
}

// The choices that follow the person to another browser: the engine keeps them as well
// (tarjim/browser_choices.py), and a browser that joins takes them (pairing.js, shareChoices).
export const CARRIED = ["target", "dialect", "mode", "voice", "textMode", "textOther"];
export const carried = (values) => Object.fromEntries(Object.entries(values).filter(([key]) => CARRIED.includes(key)));

export async function remember(values) {
  await chrome.storage.local.set(values);
  const shared = carried(values);
  if (Object.keys(shared).length && (await settings()).token) post("/browser", shared).catch(() => null);
}

// "slow": tarjim is there and did not answer in time; "offline": it could not be reached.
const failed = (error) => new ApiError(/Timeout|Abort/.test(error?.name) ? "slow" : "offline");
const QUIET = 30000;

// Every question has a time limit, or a busy tarjim leaves the window waiting for good; what is
// sent to be done (a POST) may take as long as it takes.
export async function api(path, { limit = QUIET, ...init } = {}) {
  const { server, token } = await settings();
  let response;
  try {
    response = await fetch(server.replace(/\/+$/, "") + path, {
      ...init, headers: { "X-Tarjim-Token": token, ...(init.headers || {}) },
      ...(init.method ? {} : { signal: AbortSignal.timeout(limit) }),
    });
  } catch (error) {
    throw failed(error);
  }
  if (response.status === 403) throw new ApiError("token", 403);
  if (!response.ok) {
    const error = new ApiError("http", response.status);
    error.body = await response.json().catch(() => ({}));
    throw error;
  }
  return response.json().catch((error) => { throw failed(error); });
}

export const post = (path, body) => api(path, {
  method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body ?? {}),
});

const pause = (ms) => new Promise((done) => setTimeout(done, ms));
const WAKER = "sa.tarjim.wake";

// A stopped engine is started through the small program tarjim registers for this extension
// (native messaging, tarjim/native_host.py), then awaited. False when the program is not there
// yet (tarjim older than 1.0.52, or this extension never connected) or the engine never answered.
export async function wakeEngine(seconds = 60) {
  try {
    const reply = await chrome.runtime.sendNativeMessage(WAKER, { wake: true });
    if (!reply?.started && !reply?.running) return false;
  } catch {
    return false;
  }
  for (let left = seconds; left > 0; left -= 1) {
    if (await api("/ping").then(() => true, () => false)) return true;
    await pause(1000);
  }
  return false;
}

// tarjim restarts by itself after an update (a few seconds); a job asked for in that moment
// waits for it instead of failing as "offline", and a stopped engine is started first.
export async function startJob(body, seconds = 20) {
  let woken = false;
  for (let left = seconds; ; left -= 1) {
    try {
      return await post("/jobs", body);
    } catch (error) {
      if (error.kind !== "offline" || left <= 1) throw error;
      if (!woken) woken = await wakeEngine();
      await pause(1000);
    }
  }
}

export const stageLabel = (stage) => t(STAGE_KEYS[stage] || "stageQueued");

export const errorLabel = (job) => t(ERROR_KEYS[job.error_code] || "errUnknown");

// Every failure says where it stopped, what it means and the real reason.
export function failureText(job) {
  const where = job.failed_at ? `${t("failedAtLabel")} ${stageLabel(job.failed_at)}. ` : "";
  return `${where}${errorLabel(job)}${job.detail ? `\n${t("detailLabel")} ${job.detail}` : ""}`;
}

export function stepsFor(job) {
  const wanted = { downloading: job.link, checking: Boolean(job.checks), burning: job.mode !== "srt", dubbing: job.mode.startsWith("dub") };
  return STAGES.filter((stage) => wanted[stage] ?? true);
}

export function modeLabel(mode) {
  if (mode.startsWith("dub")) return t("outputDub");
  return t(mode === "srt" ? "outputSrt" : "outputBurn");
}
export function sinceText(job) {
  const minutes = Math.floor((Date.now() / 1000 - job.created) / 60);
  return minutes < 1 ? t("agoNow") : t("agoMinutes", String(minutes));
}