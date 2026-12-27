// The full page's own source: a file chosen or dropped, or a pasted link.
import { $ } from "./dom.js";
import { forgetQuality, heardLink } from "./quality.js";
import { t } from "./shared.js";
import { isMedia, tooBig } from "./upload.js";

export function clearFile(state) {
  state.file = null;
  $("file").value = "";
  $("link").value = "";
  forgetQuality();
  $("drop-file").hidden = true;
}

function takeFile(state, file, changed) {
  if (!isMedia(file) || tooBig(file)) {
    $("notice").textContent = t(isMedia(file) ? "sendTooBig" : "badFile");
    return;
  }
  state.file = file;
  $("notice").textContent = "";
  $("drop-file").hidden = false;
  $("drop-file").textContent = file.name;
  changed();
}

export function wireFile(state, changed) {
  const zone = $("drop-zone");
  $("file").addEventListener("change", () => takeFile(state, $("file").files[0], changed));
  zone.addEventListener("dragover", (event) => { event.preventDefault(); zone.classList.add("over"); });
  zone.addEventListener("dragleave", () => zone.classList.remove("over"));
  zone.addEventListener("drop", (event) => {
    event.preventDefault();
    zone.classList.remove("over");
    takeFile(state, event.dataTransfer.files[0], changed);
  });
  $("link").addEventListener("input", () => {
    heardLink($("link").value.trim());
    changed();
  });
}
