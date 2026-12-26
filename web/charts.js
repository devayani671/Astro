/* AstroJothidam: the jathagam result pages, charts first. Load last.
   Builds the two charts, the facts strip, the section links and the "at a glance" list from what app.js has already drawn; it changes no data. */
(() => {
  const page = document.getElementById("kundli"), chart = document.getElementById("chart");
  if (!page || !chart) return;
  const $ = s => chart.querySelector(s), esc = s => String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
  const tt = (ta, en) => (document.documentElement.lang === "en" ? en : ta), text = e => (e ? e.textContent.trim() : "");
  const top = document.createElement("div"), charts = document.createElement("div"), facts = document.createElement("div"), nav = document.createElement("nav"), title = $(".title-row");
  top.id = "kc-top"; charts.id = "kc-charts"; facts.id = "kc-facts"; nav.id = "kc-nav";
  title.before(top);
  top.append(title, charts);
  top.after(facts, nav);
  const lotus = `<svg viewBox="-70 -74 140 90" aria-hidden="true">${[[-78, 50, 17], [78, 50, 17], [-52, 58, 20], [52, 58, 20], [-26, 64, 22], [26, 64, 22], [0, 70, 25]].map(([a, l, w], i) => `<path transform="rotate(${a})" d="M0 0C${-w} ${-l * .28} ${-w * .86} ${-l * .72} 0 ${-l}C${w * .86} ${-l * .72} ${w} ${-l * .28} 0 0z" fill="${i % 2 ? "#EFC06A" : "#F6D290"}" stroke="#C58A1E" stroke-width="1.5"/>`).join("")}</svg>`;

  function copy(grid) {
    const g = grid.cloneNode(true), mid = g.querySelector(".middle");
    g.querySelectorAll("button").forEach(b => { const s = document.createElement("span"); s.className = "pl"; s.textContent = b.textContent; b.replaceWith(s); });
    g.querySelectorAll("*").forEach(e => ["role", "tabindex", "aria-pressed", "aria-label", "title"].forEach(a => e.removeAttribute(a)));
    if (mid) mid.insertAdjacentHTML("afterbegin", lotus);
    return `<a href="#kundli/charts">${g.outerHTML}</a>`;
  }
  function draw() {
    const now = location.hash.split("/")[1] || "", tiles = [...chart.querySelectorAll("#tiles a.tile")];
    page.classList.toggle("kc-main", !now);
    page.classList.toggle("kc-inner", !!now);
    if (!tiles.length) return;
    nav.setAttribute("aria-label", tt("ஜாதகப் பகுதிகள்", "Parts of the horoscope"));
    const home = `<a class="kc-home" href="#kundli"><svg viewBox="0 0 24 24" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 11l9-7 9 7M5 10v10h14V10M10 20v-6h4v6"/></svg><b>${tt("ஜாதக முகப்பு", "Horoscope home")}</b></a>`;
    nav.innerHTML = home + tiles.map(t => { const h = t.getAttribute("href"), i = t.querySelector(".ico svg"); return `<a href="${h}"${h === "#kundli/" + now ? ' aria-current="page"' : ""}>${i ? i.outerHTML : ""}<b>${esc(text(t.querySelector(":scope > b")))}</b></a>`; }).join("");
    const open = nav.querySelector("[aria-current]");
    if (open) nav.scrollLeft = open.offsetLeft - nav.offsetLeft - (nav.clientWidth - open.offsetWidth) / 2;
    pager(tiles, now);
    if (now === "life") glance();
    /* filled on every page: the main page shows them, and the PDF puts them on its first page */
    charts.innerHTML = [...chart.querySelectorAll("#sec-charts .charts .grid")].slice(0, 2).map(copy).join("");
    facts.innerHTML = [...chart.querySelectorAll("#facts > div")].map(d => `<div><small>${esc(text(d.querySelector("small")))}</small><b>${esc(text(d.querySelector("b")))}</b></div>`).join("");
  }
  /* previous / next section and the way home, under each section page */
  const pagerBox = document.createElement("nav");
  pagerBox.id = "kc-pager";
  function pager(tiles, now) {
    const i = tiles.findIndex(t => t.getAttribute("href") === "#kundli/" + now), name = t => esc(text(t.querySelector(":scope > b")));
    if (i < 0) { pagerBox.remove(); return; }
    const prev = tiles[i - 1], next = tiles[i + 1];
    pagerBox.setAttribute("aria-label", tt("அடுத்த பகுதிக்குச் செல்ல", "Go to another part"));
    pagerBox.innerHTML = (prev ? `<a class="prev" href="${prev.getAttribute("href")}"><small>← ${tt("முந்தையது", "Previous")}</small><b>${name(prev)}</b></a>` : "<span></span>")
      + `<a class="home" href="#kundli">${tt("ஜாதக முகப்பு", "Horoscope home")}</a>`
      + (next ? `<a class="next" href="${next.getAttribute("href")}"><small>${tt("அடுத்தது", "Next")} →</small><b>${name(next)}</b></a>` : "<span></span>");
    const detail = chart.querySelector("#detail");
    if (detail && pagerBox.parentNode !== detail) detail.append(pagerBox);
  }
  /* the five subjects with their verdicts, beside the summary of the full reading */
  function glance() {
    const life = $("#sec-life"), first = life && life.querySelector(".feature");
    if (!first || life.querySelector(".kc-glance")) return;
    const parts = [first, ...life.querySelectorAll(".area")], box = document.createElement("div");
    box.className = "kc-glance";
    box.innerHTML = parts.map((p, i) => { const h = p.querySelector("h3"), v = p.querySelector(".pill"), n = h.firstChild ? h.firstChild.textContent : text(h); return `<button type="button" data-i="${i}"><b>${esc(n.trim())}</b>${v ? `<span class="${v.className}">${esc(text(v))}</span>` : ""}</button>`; }).join("");
    box.onclick = e => { const b = e.target.closest("button"); if (b) { const p = parts[b.dataset.i]; p.scrollIntoView({ behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth", block: "center" }); p.classList.add("kc-hit"); setTimeout(() => p.classList.remove("kc-hit"), 1600); } };
    first.before(box);
  }
  let wait = 0;
  const later = () => { clearTimeout(wait); wait = setTimeout(draw, 30); };
  const watch = new MutationObserver(later);
  ["#tiles", "#facts", "#sec-charts", "#sec-life"].forEach(s => { if ($(s)) watch.observe($(s), { childList: true, subtree: true, characterData: true }); });
  addEventListener("hashchange", later);
  draw();
})();
