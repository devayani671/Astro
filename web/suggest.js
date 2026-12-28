"use strict";
/* A small "share your suggestion" box, on every page. What people write goes to
   /api/feedback as a suggestion and shows on the owner's /admin page. */
(() => {
  const tamil = () => (document.documentElement.lang || "ta") !== "en";
  const tx = (ta, en) => (tamil() ? ta : en);
  const make = (tag, props = {}, ...kids) => {
    const n = document.createElement(tag);
    Object.assign(n, props);
    n.append(...kids);
    return n;
  };
  const icon = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.6A8 8 0 1 1 21 12z"/><path d="M8.5 10.5h7M8.5 14h4.5"/></svg>';

  const open = make("button", { type: "button", className: "sg-open" });
  open.innerHTML = icon + "<span></span>";
  // a small × beside the button tucks it away on this page; it is back at the bottom right
  // on the next page, after a reload, or once the suggestion box is closed
  const hide = make("button", { type: "button", className: "sg-hide" }, "×");
  const dock = make("div", { className: "sg-dock" }, open, hide);
  hide.onclick = () => { dock.hidden = true; };
  addEventListener("hashchange", () => { if (panel.hidden) dock.hidden = false; });
  const panel = make("div", { className: "sg-panel", hidden: true, role: "dialog" });
  panel.setAttribute("aria-modal", "false");
  document.body.append(dock, panel);

  /* laptops: when the footer comes into view, the button moves up to sit just above it, so it
     never covers the footer's links or the contact email (phones keep room under the footer) */
  const foot = document.querySelector(".av-footer");
  if (foot && "IntersectionObserver" in window)
    new IntersectionObserver(([e]) => dock.classList.toggle("sg-lift", e.isIntersecting), { threshold: 0 }).observe(foot);

  /* phones: the round button must not sit on another button, link or field. When one is under
     it after a scroll, it slides to the edge (a small tab stays to tap), and back when clear. */
  const TAPPABLE = "a, button, input, select, textarea, label, summary, [role=button]";
  function stepAside() {
    if (dock.hidden || innerWidth > 600) { dock.classList.remove("sg-tuck"); return; }
    dock.style.visibility = "hidden";                 // look at what is underneath
    const was = dock.classList.contains("sg-tuck");
    dock.style.transition = "none"; dock.classList.remove("sg-tuck");   // measure where it sits when not tucked
    const r = open.getBoundingClientRect();
    dock.classList.toggle("sg-tuck", was); void dock.offsetWidth; dock.style.transition = "";
    const under = [[r.left + r.width / 2, r.top + r.height / 2], [r.left + 4, r.top + r.height / 2], [r.right - 4, r.top + r.height / 2], [r.left + 6, r.top + 6], [r.right - 6, r.bottom - 6]]
      .some(([x, y]) => { const e = document.elementFromPoint(x, y); return e && e.closest(TAPPABLE); });
    dock.style.visibility = "";
    dock.classList.toggle("sg-tuck", under);
  }
  let settle = 0;
  addEventListener("scroll", () => { clearTimeout(settle); settle = setTimeout(stepAside, 120); }, { passive: true });
  addEventListener("resize", stepAside);
  addEventListener("hashchange", () => setTimeout(stepAside, 400));
  setTimeout(stepAside, 800);
  open.addEventListener("focus", () => dock.classList.remove("sg-tuck"));

  function label() {
    open.querySelector("span").textContent = tx("கருத்து சொல்லுங்கள்", "Suggestions");
    open.setAttribute("aria-label", tx("உங்கள் கருத்தைச் சொல்லுங்கள்", "Share a suggestion"));
    hide.setAttribute("aria-label", tx("இந்தப் பொத்தானை மறைக்கவும்", "Hide this button"));
    hide.title = tx("மறைக்கவும்", "Hide");
  }
  label();
  new MutationObserver(label).observe(document.documentElement, { attributes: true, attributeFilter: ["lang"] });

  function close() { panel.hidden = true; dock.hidden = false; open.focus(); }

  function show() {
    const box = make("textarea", { maxLength: 1000, rows: 4,
      placeholder: tx("என்ன பிடித்தது, எது சரியில்லை, எதைச் சேர்க்கலாம்?", "What do you like, what is not right, what could we add?") });
    box.setAttribute("aria-label", tx("உங்கள் கருத்து", "Your suggestion"));
    const err = make("p", { className: "sg-err" });
    const send = make("button", { type: "button", className: "sg-send" }, tx("அனுப்புங்கள்", "Send"));
    const shut = make("button", { type: "button", className: "sg-close" }, "×");
    shut.setAttribute("aria-label", tx("மூடுங்கள்", "Close"));
    shut.onclick = close;
    send.onclick = async () => {
      const text = box.value.trim();
      if (!text) { err.textContent = tx("ஏதாவது எழுதுங்கள்.", "Please write something first."); box.focus(); return; }
      send.disabled = true;
      let ok = false;
      try {
        const r = window.ajFeedback ? await window.ajFeedback({ kind: "suggestion", text })
          : await fetch("/api/feedback", { method: "POST", headers: { "Content-Type": "application/json" },
              body: JSON.stringify({ kind: "suggestion", text, page: here().slice(1) || "home" }) });
        ok = r.ok;
      } catch { ok = false; }
      if (ok) {
        panel.replaceChildren(shut, make("p", { className: "sg-thanks" },
          tx("நன்றி! உங்கள் கருத்து எங்களுக்கு வந்து சேர்ந்தது.", "Thank you! We got your suggestion.")));
        setTimeout(() => { if (!panel.hidden) close(); }, 2500);
      } else {
        send.disabled = false;
        err.textContent = tx("இப்போது அனுப்ப முடியவில்லை; சற்று நேரம் கழித்து முயலுங்கள்.", "Could not send it just now; please try again in a while.");
      }
    };
    panel.setAttribute("aria-label", tx("உங்கள் கருத்து", "Your suggestion"));
    panel.replaceChildren(shut, make("h2", {}, tx("உங்கள் கருத்தைச் சொல்லுங்கள்", "Share your suggestion")),
      box, err, send);
    panel.hidden = false;
    dock.hidden = true;
    box.focus();
  }
  open.onclick = show;
  // the footer link opens the box too, even after the floating button was hidden with ×
  document.addEventListener("click", e => {
    const link = e.target.closest && e.target.closest("[data-suggest]");
    if (!link) return;
    e.preventDefault();
    show();
  });
  // on phones, step aside while someone types into a form (the keyboard is up)
  const field = t => t && t.matches && t.matches("input, textarea, select") && !panel.contains(t);
  document.addEventListener("focusin", e => { if (field(e.target)) document.body.classList.add("sg-typing"); });
  document.addEventListener("focusout", e => { if (field(e.target)) document.body.classList.remove("sg-typing"); });
  document.addEventListener("keydown", e => { if (e.key === "Escape" && !panel.hidden) close(); });
})();
