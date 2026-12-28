// Run by test_right_click.py: menus.js and posts.js against a browser that is not there. A browser
// shows an item only where its own contexts and its parents' hold, and drops "page" over a selection.
const kept = { target: "ar", mode: "burn" };
let items = [];
globalThis.document = { documentElement: {}, addEventListener() {} };
globalThis.chrome = {
  storage: { local: { get: async () => kept, set: async () => {} } },
  i18n: { getMessage: (key) => key, getUILanguage: () => "ar" },
  runtime: { getURL: (path) => path },
  contextMenus: { create: (props, done) => { items.push(props); done(); },
    removeAll: (done) => { items = []; done(); } },
  scripting: { executeScript: async ({ func, args }) => [{ result: func(...args) }] },
};
globalThis.fetch = async () => { throw new TypeError("offline"); };
const { buildMenus, refreshMenus } = await import(process.argv[2]);
const { clickedPost } = await import(process.argv[3]);
await buildMenus();
await refreshMenus();
const shown = (...where) => items.filter((item) => item.contexts.some((one) => where.includes(one))
  && (!item.parentId || items.find((one) => one.id === item.parentId).contexts.some((one) => where.includes(one))));
const ids = (...where) => shown(...where).map((item) => item.id);
const roots = (...where) => shown(...where).filter((item) => !item.parentId).map((item) => item.id);

const link = { href: "https://x.com/someone/status/42" };
const post = { querySelectorAll: () => [{ href: "https://x.com/someone" }, link] };
const words = (around) => { globalThis.getSelection = () => ({ anchorNode: { parentElement: { closest: () => around } } }); };
const info = { selectionText: "a word", pageUrl: "https://x.com/home" };
words(post);
const inPost = await clickedPost(info, { id: 1 });
words(null);
const aside = await clickedPost(info, { id: 1 });
const onPost = await clickedPost({ ...info, pageUrl: "https://x.com/someone/status/7" }, { id: 1 });
console.log(JSON.stringify({ selected: ids("selection"), selectedRoots: roots("selection"),
  page: ids("page"), video: ids("video"), inPost, aside, onPost }));
