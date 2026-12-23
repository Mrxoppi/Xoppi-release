/* xoppi-guard.js - keeps the page's words working (Xoppi 1.1.2). main.root() puts this file into the page itself
   (index.html, <script id="xoppiGuard">), so it runs before every other script of the app and cannot fail to download.

   Seen on one Windows PC, twice: the first-run wizard stopped with "window.t is not a function" after it had already
   drawn its words, and the next day the menu was empty and labels read star.title. Both are what the page does when
   something else on it writes over the global t. The app calls t() in about 3,300 places and the name is one letter, so:

   1. t is defined here, before the app's scripts, as a property nobody can redefine. It asks JavisI18n.t, which no
      other program is likely to have. What tries to write over it is ignored and reported to /client-errors with its
      stack, which names the script. A page script that ran even earlier may have left a t that cannot be redefined
      (`var t`): that one gets our function and is made read-only, which JavaScript still allows.
   2. dashboard/i18n/index.js did not run (a failed download, a file an antivirus removed): it is asked for again.
   3. The menu is still empty, or still shows codes (nav.group.x) because no dictionary came, a while after the page
      loaded: a line at the top says so, with the facts needed to find the cause and a button that loads the page again.
      It goes away by itself when the words come after all (dashboard/i18n/index.js keeps asking for them). */
(function () {
  "use strict";
  var CHECK_MS = 14000;        // the start-up screen gives way after 12 s at the latest (boot-splash.js)
  var seen = [], told = 0, writers = 0;

  function words(k, v) {
    var I = window.JavisI18n;
    return I && typeof I.t === "function" ? I.t(k, v) : String(k == null ? "" : k);
  }
  function kind(v) { return v === null ? "null" : v !== v ? "NaN" : typeof v; }
  function tell(msg, err) {
    seen.push(msg);
    if (told++ > 4) return;
    try { if (window.JavisLoiMayKhach && window.JavisLoiMayKhach.report) window.JavisLoiMayKhach.report("xoppi", err || new Error(msg)); } catch (e) { /* noop */ }
  }

  var before = Object.getOwnPropertyDescriptor(window, "t"), held = "";
  try {
    Object.defineProperty(window, "t", {
      configurable: false, enumerable: true,
      get: function () { return words; },
      set: function (v) {
        if (v === words || (window.JavisI18n && v === window.JavisI18n.t)) return;   // dashboard/i18n/index.js itself
        if (writers++ < 3) tell("another script wrote over window.t (" + kind(v) + ")");
      },
    });
    held = "own";
  } catch (e) {
    try { Object.defineProperty(window, "t", { value: words, writable: false }); held = "locked"; } catch (e2) { held = "lost"; }
  }

  window.addEventListener("error", function (e) {
    if (e && e.message && (!e.target || e.target === window) && seen.length < 8) seen.push(String(e.message).slice(0, 120));
  });

  // The words of the bar stand in index.html, on this script's own tag: with no dictionary there is no other place.
  function say(name, other) {
    var el = document.getElementById("xoppiGuard");
    return (el && el.getAttribute("data-" + name)) || other;
  }
  function menuItems() { return document.querySelectorAll(".rail-nav .rail-item").length; }
  // JavisI18n.ready() is true even when every dictionary failed: only a word that is really there tells.
  function hasWords() { return words("page.chat.label") !== "page.chat.label"; }
  function fine() { return menuItems() > 0 && hasWords(); }

  function facts() {
    var ver = "";
    try { ver = JSON.parse(document.getElementById("javis-fresh").textContent).xoppi.version; } catch (e) { /* noop */ }
    return ["v" + (ver || "?"), "t=" + held + "/" + kind(window.t), "i18n=" + (window.JavisI18n ? (hasWords() ? "ok" : "no words") : "missing"),
      "menu=" + menuItems(), "alpine=" + (window.Alpine ? "ok" : "missing"), "page=" + document.readyState].concat(seen.slice(0, 2)).join(" | ");
  }

  function bar() {
    if (document.getElementById("xoppi-loi") || !document.body) return;
    var b = document.createElement("div"), p = document.createElement("div"), f = document.createElement("div"), r = document.createElement("button");
    b.id = "xoppi-loi";
    b.setAttribute("role", "alert");
    b.style.cssText = "position:fixed;left:50%;top:14px;transform:translateX(-50%);z-index:100000;width:min(92vw,720px);box-sizing:border-box;" +
      "padding:14px 16px;border-radius:12px;border:1px solid #e0a800;background:#1b1f2a;color:#e8eaf0;font:16px/1.5 system-ui,sans-serif";
    p.textContent = say("say", "The menu did not load. Press Reload.");
    f.textContent = facts();
    f.style.cssText = "margin:8px 0;font-size:13px;opacity:.8;overflow-wrap:anywhere";
    r.type = "button";
    r.textContent = say("reload", "Reload");
    r.style.cssText = "cursor:pointer;border:0;border-radius:8px;padding:8px 16px;font:600 16px system-ui,sans-serif;background:#f2b33d;color:#1a1a1a";
    r.onclick = function () { location.reload(); };
    b.appendChild(p); b.appendChild(f); b.appendChild(r);
    document.body.appendChild(b);
    // The words or the menu can still come (a slow line, a server that was starting): then this goes away by itself.
    var watch = setInterval(function () { if (fine()) { clearInterval(watch); b.remove(); } }, 1000);
    tell("the menu did not come up: " + facts());
  }

  function again(n) {
    if (window.JavisI18n || n > 3) return;
    var s = document.createElement("script");
    s.src = "/static/i18n/index.js?again=" + Date.now();   // never ?v=: that address may be cached as failed
    s.onload = s.onerror = function () { if (!window.JavisI18n) setTimeout(function () { again(n + 1); }, 1500 * n); };
    document.head.appendChild(s);
  }

  function check() {
    if (fine()) return;
    try { window.Alpine.store("nav").i18nTick++; } catch (e) { /* noop */ }   // one more try to draw it
    setTimeout(function () { if (!fine()) bar(); }, 1000);
  }
  // Every script of the page has run or failed when the document is ready. Not "load": one picture or font that never
  // answers holds that event back for good, and then nothing here would run (seen in Edge, 23/12/2026).
  var begun = false;
  function begin() {
    if (begun) return;
    begun = true;
    if (before) tell("a t was on the page before the app: " + kind(before.value) + ", " + (before.configurable ? "configurable" : "fixed") + ", " + held);
    if (!window.JavisI18n) { tell("dashboard/i18n/index.js did not run"); again(1); }
    setTimeout(check, CHECK_MS);
  }
  document.addEventListener("DOMContentLoaded", begin);
  window.addEventListener("load", begin);
  setTimeout(function () { if (!begun) check(); }, 30000);   // a script that never answers holds the document back too
})();
