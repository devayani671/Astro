"use strict";
/* Insights: which pages people visit and what they click, so the site can get better.
   Never sent: names, birth dates, times or places, anything typed into a form, or
   the places picked in the place list. A visitor is only a random id kept in this
   browser. Browsers that ask not to be tracked (Do Not Track / Global Privacy
   Control) send nothing. */
(() => {
  const optedOut = navigator.doNotTrack === "1" || window.doNotTrack === "1" || navigator.globalPrivacyControl === true;
  const id = () => (crypto.randomUUID ? crypto.randomUUID() : String(Math.random()).slice(2) + Date.now());
  const keep = (store, key, make) => {
    try { let v = store.getItem(key); if (!v) { v = make(); store.setItem(key, v); } return v; } catch { return make(); }
  };
  const visitor = keep(localStorage, "aj.visitor", id);
  // a new visit after 30 minutes away
  let session;
  try {
    const last = +sessionStorage.getItem("aj.seen") || 0;
    session = Date.now() - last < 30 * 60e3 ? sessionStorage.getItem("aj.session") : null;
    if (!session) { session = id(); sessionStorage.setItem("aj.session", session); }
  } catch { session = id(); }

  /* how this visit came here: a tagged link (?s=wa, ?utm_source=instagram), or the app whose own
     browser is open; only the app's name is sent. The website before this one is the referrer. */
  const via = (() => {
    const q = new URLSearchParams(location.search), ua = navigator.userAgent;
    const tag = (q.get("s") || q.get("utm_source") || "").toLowerCase().replace(/[^a-z0-9._-]/g, "").slice(0, 30);
    if (q.has("s")) {                     // so a copied address does not carry the tag on to someone else
      q.delete("s");
      history.replaceState(history.state, "", location.pathname + (q.size ? `?${q}` : "") + location.hash);
    }
    if (tag) return tag;
    const app = [[/Instagram/, "instagram"], [/FBAN|FBAV|FB_IAB/, "facebook"], [/Telegram/i, "telegram"], [/Snapchat/, "snapchat"],
      [/LinkedInApp/, "linkedin"], [/Twitter/, "twitter"], [/WhatsApp/, "whatsapp"]].find(([r]) => r.test(ua));
    return app ? app[1] : q.has("igsh") || q.has("igshid") ? "instagram" : q.has("fbclid") ? "facebook" : undefined;
  })();

  const page = () => (here().slice(1) || "home").split("?")[0].slice(0, 60);
  const lang = () => document.documentElement.lang || "ta";
  let queue = [];

  function track(name, label, detail) {
    if (optedOut) return;
    try { sessionStorage.setItem("aj.seen", String(Date.now())); } catch {}
    queue.push({ t: Date.now() / 1000, page: page(), name, label: label == null ? null : String(label).slice(0, 120), detail });
    if (queue.length >= 20) flush();
  }
  function flush(leaving) {
    if (!queue.length || optedOut) return;
    const body = JSON.stringify({ visitor, session, lang: lang(), width: innerWidth,
      referrer: document.referrer ? document.referrer.split("?")[0].slice(0, 300) : null, events: queue.splice(0, 50) });
    if (leaving && navigator.sendBeacon) navigator.sendBeacon("/api/events", new Blob([body], { type: "application/json" }));
    else fetch("/api/events", { method: "POST", headers: { "Content-Type": "application/json" }, body, keepalive: true }).catch(() => {});
  }
  setInterval(flush, 5000);
  addEventListener("pagehide", () => { leave(); flush(true); });
  document.addEventListener("visibilitychange", () => { if (document.visibilityState === "hidden") { leave(); flush(true); away = true; } else { away = false; since = Date.now(); } });

  // ---- pages and time spent on each ----
  let shown = page(), since = Date.now(), deepest = 0, away = false;
  function leave() {
    if (away) return;                       // time in the background is not time on the page
    const secs = Math.round((Date.now() - since) / 1000);
    if (secs > 0) track("page_time", shown, { seconds: secs, scrolled: deepest });
    since = Date.now(); deepest = 0;
  }
  track("page_view", shown, { first: true, via, auto: navigator.webdriver || undefined });
  addEventListener("hashchange", () => {
    const now = page();
    if (now === shown) return;
    leave(); shown = now; track("page_view", now);
  });
  addEventListener("scroll", () => {
    const max = document.documentElement.scrollHeight - innerHeight;
    const pct = max > 0 ? Math.round((scrollY / max) * 4) * 25 : 100;   // 0, 25, 50, 75, 100
    if (pct > deepest) deepest = pct;
  }, { passive: true });

  // ---- every click on something that does a thing ----
  const PRIVATE = "#place-list, .place-list, [data-private], input, textarea, select";
  document.addEventListener("click", e => {
    const t = e.target.closest?.("a, button, summary, [role=button], .sector, .tl-bar, .chip, .tile, label");
    if (!t || t.closest(PRIVATE) || t.control) return;      // a label of a form box: "field" below covers it, without the choice
    const label = t.dataset.track || t.getAttribute("aria-label") || (t.innerText || t.textContent || "").replace(/\s+/g, " ").trim();
    track("click", label.slice(0, 80) || t.id || t.className, { el: t.tagName.toLowerCase(), id: t.id || undefined,
      href: t.tagName === "A" ? (t.getAttribute("href") || "").slice(0, 80) : undefined });
  }, true);

  // ---- form sends: only which form, never what was typed ----
  // and, once per page, that someone began a jathagam or a matching (typing or sending it)
  const STARTS = { "birth-form": "jathagam_start", "match-form": "match_start" }, begun = new Set();
  const begin = f => { const name = f && STARTS[f.id]; if (name && !begun.has(name)) { begun.add(name); track(name); } };
  document.addEventListener("input", e => begin(e.target.form || e.target.closest?.("form")), true);
  // which box was filled or left empty again, never what was put in it
  const FIELD = "input:not([type=hidden]):not([type=password]), select, textarea";
  document.addEventListener("change", e => {
    const f = e.target.closest?.(FIELD);
    if (f) track("field", f.id || f.name || f.type, { filled: f.type === "checkbox" || f.type === "radio" ? f.checked : !!f.value });
  }, true);
  document.addEventListener("submit", e => {
    const f = e.target;
    begin(f);
    track("form_submit", f.id || f.className || "form");
  }, true);

  // ---- errors visitors hit ----
  // only this site's own scripts: apps such as Facebook put scripts of their own into the page
  addEventListener("error", e => (e.filename || "").startsWith(location.origin + "/") && track("js_error", `${e.message || "error"} @ ${(e.filename || "").split("/").pop()}:${e.lineno || 0}`));
  addEventListener("unhandledrejection", e => track("js_error", `promise: ${String(e.reason && e.reason.message || e.reason).slice(0, 100)}`));

  window.ajTrack = track;
  window.ajIds = () => ({ visitor, session });
  window.ajFeedback = (item) => fetch("/api/feedback", { method: "POST", headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ visitor, session, page: page(), lang: lang(), ...item }) });
})();
