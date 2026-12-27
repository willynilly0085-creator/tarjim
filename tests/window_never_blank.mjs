// Run by test_window_never_blank.py: percent.js, known.js and link.js without a browser.
let kept = {};
const said = [];
const parts = {};
globalThis.document = { getElementById: (id) => (parts[id] ??= { dataset: {}, hidden: true, textContent: "" }),
  querySelectorAll: () => [], querySelector: () => null };
globalThis.chrome = {
  storage: { local: { get: async () => ({ ...kept }),
    set: async (values) => { said.push(Object.keys(values)); Object.assign(kept, values); } } },
  i18n: { getMessage: (key) => key, getUILanguage: () => "ar" },
  runtime: { getURL: (path) => path },
};
let answer = () => {};
globalThis.fetch = (_url, { signal } = {}) => new Promise((done, fail) => {
  signal?.addEventListener("abort", () => fail(signal.reason));
  answer(done, fail);
});
setInterval(() => {}, 1000);  // Node leaves when only a time limit is awaited
const at = (name) => import(new URL(name, process.argv[2]).href);
const { percent } = await at("percent.js");
const known = await at("known.js");
const { api } = await at("shared.js");
const out = {};

const job = (stage, progress, id = "a") => ({ id, stage, progress, order: { mode: "burn" }, mode: "burn" });
out.percents = [job("downloading", [0, 0]), job("downloading", [80, 100]), job("downloading", [1, 100]),
  job("hearing", [0, 0]), job("writing", [0, 0]), job("done", [1, 1])].map(percent);
out.most = percent(job("downloading", [5, 1], "b")) <= 99;

const many = Array.from({ length: 12 }, (_, k) => ({ id: `d${k}`, finished: true }));
await known.keepJobs([...many, { id: "run", finished: false }]);
await known.keepJobs([...many, { id: "run", finished: false }]);
out.kept = kept.knownJobs.map((one) => one.id);
out.writes = said.length;
out.recalled = (await known.recall()).jobs.length;

out.slow = await api("/jobs", { limit: 30 }).catch((error) => error.kind);
answer = (_done, fail) => fail(new TypeError("refused"));
out.refused = await api("/jobs", { limit: 30 }).catch((error) => error.kind);
console.log(JSON.stringify(out));
process.exit(0);
