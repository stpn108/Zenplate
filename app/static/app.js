// T-026: comfort on top of pages that work without it. Nothing here knows a project's content.
//   data-swap   link or GET form: the answer replaces <main>, the address changes, focus and typed text stay
//   data-save   POST form: saves on every change and says so, with undo
//   data-watch  element: asks its URL now and then whether something arrived, and shows the link inside
"use strict";
const toast = document.getElementById("toast");
let latest = 0, typing = 0, toastTimer = 0, shown = location.pathname + location.search;

function showTab() {  // on a phone the tabs scroll sideways; the current one must not be cut off
  const tab = document.querySelector(".tabs [aria-current]"), bar = tab && tab.parentElement;
  if (bar) bar.scrollLeft = tab.offsetLeft - bar.offsetLeft - (bar.clientWidth - tab.offsetWidth) / 2;
}
showTab();

function swap(html, at) {
  const page = new DOMParser().parseFromString(html, "text/html"), next = page.getElementById("content");
  if (!next) return location.assign(at);
  const active = document.activeElement, id = active && active.id, caret = active && active.selectionStart;
  document.getElementById("content").replaceWith(next);
  document.title = page.title;
  showTab();
  const again = id && document.getElementById(id);
  if (!again) return;
  again.focus({preventScroll: true});
  if (typeof caret === "number") again.setSelectionRange(caret, caret);
}

// history: "push" for a step back must be able to undo, "replace" while typing, "" when the address is already right
async function load(url, history_) {
  const mine = ++latest, main = document.getElementById("content");
  main.setAttribute("aria-busy", "true");
  try {
    const response = await fetch(url, {credentials: "same-origin"}), html = await response.text();
    if (mine !== latest) return;  // a newer request is on its way; its answer counts
    if (!response.ok) return location.assign(url);
    if (history_) history[history_ + "State"](null, "", response.url);
    swap(html, response.url);
    shown = location.pathname + location.search;
  } catch { if (mine === latest) location.assign(url); }
}

function say(text, undo) {
  toast.firstElementChild.textContent = text;
  toast.lastElementChild.hidden = !undo;
  toast.lastElementChild.onclick = undo;
  toast.hidden = false;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => { toast.hidden = true; }, 8000);
}

async function save(form, body, before) {
  const mine = ++latest, here = location.pathname;
  try {
    const response = await fetch(form.action, {method: "POST", body, credentials: "same-origin"}), html = await response.text();
    if (!response.ok) throw new Error(response.status);
    if (new URL(response.url).pathname !== here) return location.assign(response.url);  // e.g. signed out meanwhile
    if (mine === latest) swap(html, response.url);
    say(toast.dataset.saved, before && (() => save(form, before)));
  } catch {
    form.reset();  // back to what the server last confirmed
    document.getElementById("content").removeAttribute("aria-busy");
    say(toast.dataset.failed);
  }
}

const fields = form => new URLSearchParams(new FormData(form));
function savedFields(form) {  // the form as the server rendered it, for undo
  const old = form.cloneNode(true);
  old.reset();
  return fields(old);
}
function filter(form, history_) {
  const query = fields(form);
  for (const [name, value] of [...query]) if (!value) query.delete(name);
  load(form.action.split("?")[0] + (query.size ? "?" + query : ""), history_);
}

document.addEventListener("click", event => {
  const link = event.target.closest("a[data-swap]");
  if (!link || event.metaKey || event.ctrlKey || event.shiftKey || event.button) return;
  event.preventDefault();
  load(link.href, "push").then(() => {
    const panel = document.querySelector(".panel");
    if (link.closest(".pager") && panel) panel.scrollIntoView();
  });
});
document.addEventListener("submit", event => {
  const form = event.target;
  if (!form.matches("[data-swap], [data-save]")) return;
  event.preventDefault();
  if (form.matches("[data-swap]")) filter(form, "push"); else save(form, fields(form), savedFields(form));
});
document.addEventListener("change", event => {
  const form = event.target.form;
  if (!form || event.target.type === "search") return;
  if (form.matches("[data-swap]")) filter(form, "push");
  if (form.matches("[data-save]")) save(form, fields(form), savedFields(form));
});
document.addEventListener("input", event => {
  const form = event.target.form;
  if (!form || event.target.type !== "search" || !form.matches("[data-swap]")) return;
  latest++;  // an answer to the text before this key no longer counts
  clearTimeout(typing);
  typing = setTimeout(() => filter(form, "replace"), 200);
});
addEventListener("popstate", () => { if (location.pathname + location.search !== shown) load(location.href, ""); });

setInterval(async () => {  // once a minute, and only while somebody looks
  const bar = document.querySelector("[data-watch]");
  if (!bar || document.hidden) return;
  try {
    const answer = await (await fetch(bar.dataset.watch, {credentials: "same-origin"})).json();
    bar.hidden = !answer.count;
    bar.querySelector("a").textContent = answer.text;
  } catch { /* offline: the next minute asks again */ }
}, 60000);
