// Which post a right-clicked video belongs to. Sites like X play videos from a temporary blob:
// address, TikTok from its own video servers, and the page itself may be a feed, so none of them
// can be downloaded. The clicked video is found by that address and the nearest link to its post
// is used instead. With words selected in a feed and no video under the pointer, it is the post the
// words are in. Facebook's player is facebook.com/watch/?v=, with the slash.

const POST = /\/status\/\d+|\/watch\/?\?v=|youtu\.be\/|\/shorts\/|\/reels?\/|\/p\/[\w-]+|\/video\/\d+|\/videos\/\d+/;
const FEEDS = /^https?:\/\/([\w-]+\.)?(x|twitter|youtube|instagram|tiktok|facebook)\.com\//i;

export function isPost(url) {
  return POST.test(url || "");
}

export function downloadable(url) {
  if (!/^https?:\/\//i.test(url || "") || /^https?:\/\/(127\.|10\.|192\.168\.|172\.(1[6-9]|2\d|3[01])\.|169\.254\.|\[|localhost|[^/]*\.(local|lan|internal)([:/]|$))/i.test(url)) return false;
  return !FEEDS.test(url) || isPost(url);
}

// Runs inside the page (chrome.scripting), so it must not use anything from outside itself.
export function postOf(src) {
  const post = /\/status\/\d+|\/watch\/?\?v=|youtu\.be\/|\/shorts\/|\/reels?\/|\/p\/[\w-]+|\/video\/\d+|\/videos\/\d+/;
  const first = (node) => [...node.querySelectorAll("a[href]")].find((a) => post.test(a.href))?.href;
  if (!src) {  // words beside no post, as in a side column, lead to none
    const around = getSelection()?.anchorNode?.parentElement?.closest(
      "article, [role=article], ytd-rich-item-renderer, ytd-video-renderer");
    return (around && first(around)) || "";
  }
  const video = [...document.querySelectorAll("video")].find((v) => v.currentSrc === src || v.src === src);
  for (let node = video; node && node !== document.documentElement; node = node.parentElement) {
    const link = first(node);
    if (link) return link;
  }
  return post.test(location.href) ? location.href : "";
}

export async function clickedPost(info, tab) {
  const words = info.selectionText && !downloadable(info.pageUrl);
  if (!tab?.id || !(info.srcUrl || words) || downloadable(info.srcUrl)) return "";
  try {
    const [found] = await chrome.scripting.executeScript({
      target: { tabId: tab.id, frameIds: [info.frameId ?? 0] }, func: postOf, args: [info.srcUrl || ""] });
    return found?.result || "";
  } catch {
    return "";
  }
}
