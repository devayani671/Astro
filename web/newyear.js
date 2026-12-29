/* The New Year rasi palan screen (/rasi-palan-2027). The server writes the text (newyear.py);
   this fetches the same text when the visitor arrives from another screen or changes language,
   adds the rasi icons and handles the WhatsApp button. */
(() => {
  const root = document.getElementById("newyear-body");
  if (!root) return;
  let asked = "";
  const texts = new Map();                    // "slug|lang" -> the page's text, once fetched
  function load(s, en) {
    const key = `${s}|${en ? "en" : "ta"}`;
    if (!texts.has(key)) {
      const got = fetch(`/api/new-year?rasi=${s}&lang=${en ? "en" : "ta"}`).then(r => { if (!r.ok) throw new Error(r.status); return r.text(); });
      got.catch(() => texts.delete(key));     // a failed one is asked for again next time
      texts.set(key, got);
    }
    return texts.get(key);
  }
  const slug = () => { const s = (here().split("/")[1] || "").toLowerCase(); return s in RASI_PAGES ? s : ""; };
  const isEn = () => document.documentElement.lang === "en";

  function dress(rowAt) {
    root.querySelectorAll("[data-rasi-icon]").forEach(b => { if (!b.firstChild) b.append(rasiIcon(+b.dataset.rasiIcon, 40)); });
    // on a phone the rasi row scrolls sideways: bring the open rasi into view
    const on = root.querySelector(".ny-top [aria-current]");
    if (on) {
      const row = on.parentNode, left = on.offsetLeft - (row.clientWidth - on.offsetWidth) / 2;
      if (rowAt === undefined) row.scrollLeft = left;
      else { row.scrollLeft = rowAt; row.scrollTo({ left, behavior: "smooth" }); }   // glide from where it was
    }
    // mark the period we are in now (India's date)
    const today = new Date(Date.now() + 19800e3).toISOString().slice(0, 10);
    root.querySelectorAll(".ny-line li").forEach(li => {
      if (li.dataset.from <= today && today < li.dataset.until && !li.querySelector("h3 i"))
        li.querySelector("h3").append(Object.assign(document.createElement("i"), { textContent: isEn() ? "Now" : "இப்போது" }));
    });
  }

  async function draw() {
    if (here().slice(1).split("/")[0] !== "newyear") return;
    const s = slug(), key = `${s}|${isEn() ? "en" : "ta"}`;
    asked = key;
    let rowAt;
    if (root.dataset.key === key) { dress(); return; }
    try {
      const text = await load(s, isEn());     // the old page stays as it is until the new one is ready: no flicker
      if (asked !== key) return;              // the visitor has moved on meanwhile
      const focused = root.contains(document.activeElement) && document.activeElement.closest(".ny-top");
      rowAt = root.querySelector(".ny-top")?.scrollLeft;
      root.innerHTML = text;                  // our own server's text, already escaped there
      if (focused) root.querySelector(".ny-top [aria-current]")?.focus({ preventScroll: true });
      root.dataset.key = key;
    } catch {
      if (asked !== key) return;
      root.innerHTML = `<div class="ny-in"><p class="ny-ask">${isEn() ? "We couldn’t load this page." : "பலனைக் கொண்டுவர முடியவில்லை."} <button type="button" data-ny-retry>${isEn() ? "Try again" : "மீண்டும் முயலுங்கள்"}</button></p></div>`;
      delete root.dataset.key;
    }
    dress(rowAt);
  }

  // pointing at or touching a rasi starts loading it, so it is usually ready by the click
  const early = ev => {
    const a = ev.target.closest('a[href^="/rasi-palan-2027/"]'), s = a && a.getAttribute("href").split("/")[2];
    if (s in RASI_PAGES) load(s, isEn()).catch(() => {});
  };
  for (const kind of ["pointerover", "pointerdown", "focusin"]) root.addEventListener(kind, early, { passive: true });

  root.addEventListener("click", ev => {
    const q = ev.target.closest("[data-ny-ask]");
    if (q) { askLater(q.dataset.nyAsk); return; }
    if (ev.target.closest("[data-ny-retry]")) { draw(); return; }
    const b = ev.target.closest("[data-ny-share]");
    if (!b) return;
    const facts = [...root.querySelectorAll(".ny-fact")].map(f => `${f.children[0].textContent}: ${f.children[1].textContent}`);
    const text = [`*${root.querySelector("h1").textContent.trim()}*`, "", ...facts, "", `https://astrojothidam.in/rasi-palan-2027/${b.dataset.nyShare}?s=wa`].join("\n");
    window.ajTrack && window.ajTrack("palan_share", "whatsapp");
    window.open("https://wa.me/?text=" + encodeURIComponent(text), "_blank", "noopener");
  });
  document.querySelectorAll("[data-lang]").forEach(b => b.addEventListener("click", draw));
  addEventListener("hashchange", draw);
  draw();
})();
