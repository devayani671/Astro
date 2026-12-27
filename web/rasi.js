/* Rasi Porutham page: a turning wheel of the 12 rasis.
   The server sends the whole 12 x 12 table (/api/rasi-porutham); this file only draws it. */
(() => {
  const root = document.getElementById("rasi-body");
  if (!root) return;
  const NS = "http://www.w3.org/2000/svg";
  const state = { data: null, me: null, role: "bride", cand: 0, angle: 0, shown: 0, reveal: false, failed: false, touched: false, open: false, myStar: 0, stars: new Map(), pop: null, ptr: 0, ptrShown: 0 };
  const svg = (tag, attrs = {}, ...kids) => {
    const n = document.createElementNS(NS, tag);
    for (const [k, v] of Object.entries(attrs)) n.setAttribute(k, v);
    n.append(...kids.filter(Boolean));
    return n;
  };
  const rad = d => (d * Math.PI) / 180;
  const pt = (r, deg) => [300 + r * Math.sin(rad(deg)), 300 - r * Math.cos(rad(deg))];
  const name = i => (lang === "ta" ? state.data.signs[i].ta : state.data.signs[i].en);
  const lord = i => (lang === "ta" ? state.data.signs[i].lord.ta : state.data.signs[i].lord.en);
  // the pair for the user's sign (me) and another sign (c), whichever side the user is on
  const pair = c => (state.role === "bride" ? state.data.pairs[state.me][c] : state.data.pairs[c][state.me]);
  const level = c => pair(c).level;
  const other = () => (state.role === "bride" ? T("மணமகன்", "groom") : T("மணமகள்", "bride"));
  const mine = () => (state.role === "bride" ? T("மணமகள்", "Bride") : T("மணமகன்", "Groom"));
  const icon = (i, size) => rasiIcon(i, size);
  const ALL = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11];
  const best = () => ALL.filter(c => level(c) === "good");

  // the user's own Moon sign, if a chart has been made
  function chartSign() {
    try {
      const sign = current && current.chart.planets.Moon.sign;
      const i = state.data.signs.findIndex(s => s.key === sign);
      return i >= 0 ? i : null;
    } catch { return null; }
  }

  function turnTo(c) {
    // turn the short way round so the wheel never spins backwards through 11 signs
    const delta = ((-c * 30 - state.angle) % 360 + 540) % 360 - 180;
    state.angle += delta;
    state.cand = c;
    state.open = false;          // details fold away when the pointer moves
  }
  // a sign picked on the wheel itself: mark it, but keep the wheel where it is
  function pick(c) { state.cand = c; state.open = false; }
  // a new choice: spin the wheel one extra turn onto the best match, then light up the result
  function spinTo(c) {
    turnTo(c);
    const dir = state.angle < state.shown ? -1 : 1;
    state.angle += 360 * dir;
    state.reveal = true;
  }

  /* marigold garland with hanging mango leaves */
  function toran() {
    const w = svg("svg", { class: "toran", viewBox: "0 0 1440 62", preserveAspectRatio: "xMidYMin slice", "aria-hidden": "true" });
    const seg = 180, y = x => 8 + 13 * Math.sin(Math.PI * (x % seg) / seg);
    for (let x = 0; x <= 1440; x += 10) {
      const k = Math.round(x / 10) % 3;
      w.append(svg("circle", { cx: x, cy: y(x), r: 5.5, fill: ["#F59A1B", "#F7C531", "#EE7D12"][k], stroke: "#C25E06", "stroke-width": .8 }));
    }
    for (let x = 0; x <= 1440; x += seg) {
      w.append(svg("path", { d: `M${x} 8C${x - 8} 20 ${x - 6} 36 ${x} 46C${x + 6} 36 ${x + 8} 20 ${x} 8Z`, fill: "#1E7A4C", stroke: "#0F4A38", "stroke-width": 1.2 }),
        svg("path", { d: `M${x} 10V43`, stroke: "#0F4A38", "stroke-width": 1 }));
    }
    return w;
  }

  /* temple towers, drawn in the same pale gold as the band below so they rise out of it */
  function gopuram() {
    const w = svg("svg", { class: "gopuram", viewBox: "0 0 1440 120", preserveAspectRatio: "xMidYMax slice", "aria-hidden": "true" });
    const tower = (cx, h, wd) => {
      let d = "", y = 120;
      const tiers = 9;
      for (let t = 0; t < tiers; t++) {
        const half = (wd / 2) * (1 - t * 0.09), top = 120 - (h * (t + 1)) / tiers;
        d += `M${cx - half} ${y}H${cx + half}V${top}H${cx - half}Z`;
        for (let m = -2; m <= 2; m++) d += `M${cx + m * half * .38 - 4} ${top}h8v-5h-8Z`;
        y = top;
      }
      d += `M${cx - 6} ${y}H${cx + 6}L${cx} ${y - 16}Z`;
      return svg("path", { d, fill: "#FAE5B0" });
    };
    [[110, 52, 110], [290, 80, 150], [500, 62, 120], [720, 112, 200], [940, 62, 120], [1150, 80, 150], [1330, 52, 110]]
      .forEach(a => w.append(tower(...a)));
    w.append(svg("rect", { x: 0, y: 108, width: 1440, height: 12, fill: "#FAE5B0" }));
    return w;
  }

  function wheel() {
    const s = svg("svg", { class: `wheel-svg${state.reveal ? " reveal" : ""}`, viewBox: "0 0 600 600", role: "group", "aria-label": T("ராசிச் சக்கரம்", "Rasi wheel") });
    const spin = svg("g", { class: "spin" });
    spin.style.setProperty("--wheel", `${state.shown}deg`);   // start where it was, then turn (see draw)
    spin.append(svg("circle", { cx: 300, cy: 300, r: 298, fill: "#6B0F1A" }));
    for (let k = 0; k < 36; k++) { const [x, y] = pt(290, k * 10 + 5); spin.append(svg("circle", { cx: x, cy: y, r: 3.2, fill: "#F2C14E", class: "bulb", style: `--k:${k}` })); }
    for (let i = 0; i < 12; i++) {
      const a0 = i * 30 - 15, a1 = i * 30 + 15, r0 = 166, r1 = 280;
      const [x0, y0] = pt(r1, a0), [x1, y1] = pt(r1, a1), [x2, y2] = pt(r0, a1), [x3, y3] = pt(r0, a0);
      const lv = level(i);
      // light order: from the pointer round the wheel, once it has stopped
      const g = svg("g", { class: `sector ${lv}${i === state.cand ? " on" : ""}`, tabindex: 0, role: "button", style: `--k:${(i - state.cand + 12) % 12}`,
        "aria-label": `${name(i)}: ${state.data.levels[lv][lang]}`, "aria-pressed": i === state.cand });
      g.append(svg("path", { d: `M${x0} ${y0}A${r1} ${r1} 0 0 1 ${x1} ${y1}L${x2} ${y2}A${r0} ${r0} 0 0 0 ${x3} ${y3}Z` }));
      const [lx, ly] = pt(223, i * 30);
      const lab = svg("g", { transform: `translate(${lx} ${ly})` });
      const up = svg("g", { class: "up" });
      const ic = svg("g", { transform: "translate(-19 -29) scale(.59)", fill: "currentColor", stroke: "currentColor",
        "stroke-width": 2, "stroke-linecap": "round", "stroke-linejoin": "round" });
      ic.innerHTML = RASI_ICONS[i];
      up.append(ic, svg("text", { y: 27, "text-anchor": "middle", class: "slabel" }, document.createTextNode(name(i))));
      lab.append(up); g.append(lab);
      const choose = e => {
        const at = e && e.clientX != null && e.detail ? local(e) : centre(g);
        state.pop = { c: i, ...at, pinned: true };
        pick(i); draw();
      };
      g.addEventListener("click", choose);
      g.addEventListener("mouseenter", e => { if (!state.pop?.pinned) { state.pop = { c: i, ...local(e), pinned: false }; renderPop(); } });
      g.addEventListener("mousemove", e => { if (state.pop && !state.pop.pinned && state.pop.c === i) { Object.assign(state.pop, local(e)); placePop(); } });
      g.addEventListener("mouseleave", () => { if (state.pop && !state.pop.pinned) { state.pop = null; renderPop(); } });
      g.addEventListener("focus", () => { if (!state.pop?.pinned) { state.pop = { c: i, ...centre(g), pinned: false }; renderPop(); } });
      g.addEventListener("blur", () => { if (state.pop && !state.pop.pinned) { state.pop = null; renderPop(); } });
      g.addEventListener("keydown", e => {
        if (e.key === "Enter" || e.key === " ") { e.preventDefault(); choose(); }
        if (e.key === "ArrowRight") { e.preventDefault(); step(1, true); }
        if (e.key === "ArrowLeft") { e.preventDefault(); step(-1, true); }
      });
      spin.append(g);
    }
    s.append(spin);
    // cream inner disc with your rasi in the middle (does not turn)
    s.append(svg("circle", { cx: 300, cy: 300, r: 166, fill: "#FFF3D4", stroke: "#E3B53F", "stroke-width": 4 }),
      svg("circle", { cx: 300, cy: 300, r: 150, fill: "none", stroke: "#F0D79A", "stroke-width": 1.5 }));
    s.append(svg("circle", { cx: 300, cy: 300, r: 88, fill: "#F2C14E" }),
      svg("circle", { cx: 300, cy: 300, r: 79, fill: "#fff", stroke: "#A4161A", "stroke-width": 3 }));
    const mi = svg("g", { class: "mine", transform: "translate(268 238) scale(.98)", color: "#6B0F1A", fill: "currentColor", stroke: "currentColor",
      "stroke-width": 2, "stroke-linecap": "round", "stroke-linejoin": "round" });
    mi.innerHTML = RASI_ICONS[state.me];
    s.append(mi,
      svg("text", { x: 300, y: 318, "text-anchor": "middle", class: "clabel" }, document.createTextNode(name(state.me))),
      svg("text", { x: 300, y: 336, "text-anchor": "middle", class: "csub" }, document.createTextNode(mine())));
    // the pointer turns to the chosen sign (the wheel itself stays still when a sign is tapped)
    const ptr = svg("g", { class: "ptr" });
    ptr.style.setProperty("--ptr", `${state.ptrShown}deg`);
    ptr.append(svg("path", { d: "M300 46L276 4H324Z", fill: "#F2C14E", stroke: "#8C1B27", "stroke-width": 5, "stroke-linejoin": "round" }));
    s.append(ptr);
    return s;
  }

  function step(n, focus) {
    pick((state.cand + n + 12) % 12); draw();
    if (focus) root.querySelectorAll(".sector")[state.cand]?.focus();
  }

  // green / yellow / red key, with how many rasis fall in each colour for the current choice
  function legend() {
    return el("div", { className: "rkey", "aria-label": T("எந்த நிறம் எதைக் குறிக்கிறது?", "What the colours mean") },
      ...["good", "middle", "low"].map(k => el("div", { className: "lg" },
        el("i", { className: `sw lv-${k}` }),
        el("b", {}, state.data.levels[k][lang]))));
  }

  // beside the wheel: a way down to the best rasis, and on to the full match
  function sideLinks() {
    const good = best(), list = good.length ? good : ALL.filter(c => level(c) === "middle");
    return el("div", { className: "rlinks" },
      el("button", { type: "button", className: "rjump", onclick: () => root.querySelector(".bests")?.scrollIntoView({ behavior: "smooth", block: "start" }) },
        el("span", { className: "rj-text" },
          el("b", {}, T(`${name(state.me)} ராசிக்குச் சிறந்த ${other()} ராசிகள்`, `Best ${other()} rasis for ${name(state.me)}`)),
          el("span", { className: "rj-icons" }, ...list.slice(0, 4).map(c => el("span", { className: "rj-ic", title: name(c) }, icon(c, 22))),
            el("small", {}, T(`${list.length} ராசிகள் · நட்சத்திர விவரத்துடன்`, `${list.length} rasis · with star details`)))),
        el("span", { className: "rj-arrow", "aria-hidden": "true" }, "↓")),
      el("a", { className: "rcta", href: pathOf("match") },
        el("b", {}, T("இருவரின் பிறந்த விவரமும் தெரியுமா?", "Know both birth details?")),
        el("span", {}, T("10 பொருத்தங்களையும் ஜாதகப்படி துல்லியமாகப் பாருங்கள்", "Check all 10 poruthams exactly, from both charts")),
        el("span", { className: "rcta-btn" }, T("திருமணப் பொருத்தம் பாருங்கள் →", "Open marriage matching →"))));
  }

  function picker() {
    return el("div", { className: "picker" },
      el("div", { className: "picker-head" },
        el("h2", {}, T("உங்கள் ராசியைத் தேர்ந்தெடுங்கள்", "Change your rasi")),
        el("div", { className: "toggle", role: "group", "aria-label": T("நீங்கள்", "You are") },
          ...[["bride", T("மணமகள்", "Bride")], ["groom", T("மணமகன்", "Groom")]].map(([k, text]) =>
            el("button", { type: "button", className: state.role === k ? "on" : "", "aria-pressed": String(state.role === k),
              onclick: () => { state.role = k; state.pop = null; spinTo(best()[0] ?? state.cand); draw(); } }, text)))),
      el("div", { className: "pick-grid" },
        ...ALL.map(i =>
          el("button", { type: "button", className: i === state.me ? "on" : "", "aria-pressed": String(i === state.me),
            onclick: () => { state.me = i; state.pop = null; spinTo(best()[0] ?? i); draw(); } },
            el("span", { className: "dot" }, icon(i, 27)), el("span", { className: "rname" }, name(i))))));
  }

  /* ---- which stars (nakshatras) of a rasi get the most poruthams with yours ---- */
  const starKey = c => (state.role === "bride" ? `${state.me}-${c}` : `${c}-${state.me}`);
  const padaText = p => (p.length === 4 ? "" : T(` (பாதம் ${p.join(",")})`, ` (pada ${p.join(",")})`));
  const pending = new Set();                           // star tables being fetched now
  async function loadStars(list) {
    const need = list.filter(c => !state.stars.has(starKey(c)) && !pending.has(starKey(c)));
    if (!need.length) return;
    const keys = need.map(starKey), me = state.me, role = state.role;
    keys.forEach(k => pending.add(k));
    await Promise.all(keys.map(async key => {
      const [b, g] = key.split("-");
      try { state.stars.set(key, await getJson(`/api/rasi-stars?bride=${b}&groom=${g}`)); }
      catch { state.stars.set(key, null); }
      pending.delete(key);
    }));
    // only the parts that were waiting are redrawn: the wheel is left alone so a turn is not cut short
    if (state.me !== me || state.role !== role) return;
    const old = root.querySelector(".bests");
    if (old && need.some(c => shownList().includes(c))) old.replaceWith(bests());
    if (state.pop && need.includes(state.pop.c)) renderPop();
  }
  const shownList = () => { const g = best(); return g.length ? g : ALL.filter(c => level(c) === "middle"); };
  // for each star of rasi c: with how many of your own stars it is a good match
  function starsFor(c) {
    const data = state.stars.get(starKey(c));
    if (!data) return data;
    const mine = state.role === "bride" ? data.bride : data.groom, theirs = state.role === "bride" ? data.groom : data.bride;
    const cell = (i, j) => (state.role === "bride" ? data.pairs[i][j] : data.pairs[j][i]);
    const rows = theirs.map((t, j) => {
      const cells = mine.map((_, i) => cell(i, j));
      return { t, n: mine.length, k: cells.filter(x => x.verdict === "good").length,
        avg: cells.reduce((a, x) => a + x.matched, 0) / mine.length };
    }).sort((x, y) => y.k - x.k || y.avg - x.avg);
    const top = rows[0].k;
    const varied = rows.some(r => r.k !== top);   // a star only stands out if others are weaker
    rows.forEach(r => { r.top = top > 0 && varied && r.k === top; });
    return rows;
  }
  function starBlock(c) {
    const rows = starsFor(c);
    if (rows === undefined) return el("span", { className: "bstars" }, el("small", {}, T("சற்றுப் பொறுங்கள்…", "Loading…")));
    if (rows === null) return null;
    return el("span", { className: "bstars" },
      el("span", { className: "bs-title" }, T("நட்சத்திரப் பொருத்தம்", "Star matches")),
      ...rows.map(r => el("span", { className: `bs${r.top ? " top" : ""}` },
        el("span", { className: "bs-name" }, `${r.top ? "★ " : ""}${lang === "ta" ? r.t.ta : r.t.en}`, el("small", {}, padaText(r.t.padas))),
        el("span", { className: "bs-dots", "aria-hidden": "true" }, ...Array.from({ length: r.n }, (_, i) => el("i", { className: i < r.k ? "on" : "" }))),
        el("span", { className: "bs-k" }, T(`${r.n}-ல் ${r.k}`, `${r.k} of ${r.n}`)))));
  }

  function bests() {
    const good = best(), shown = good.length ? good : ALL.filter(c => level(c) === "middle");
    const tones = ["#A8271B", "#12606B", "#343B87", "#A8271B"];
    return el("section", { className: "bests" },
      el("div", { className: "gop-band" }, gopuram()),
      el("div", { className: "bests-in" },
        el("h2", {}, T(`${name(state.me)} ராசிக்குச் சிறந்த ${other()} ராசிகள்`, `Best ${other()} rasis for a ${mine().toLowerCase()} of ${name(state.me)}`)),
        good.length ? null : el("p", { className: "sub" }, T("உங்கள் ராசிக்கு முழுமையான பொருத்தம் எதுவும் இல்லை; ஓரளவு பொருந்துபவை இவை:", "No sign is a full good match here; these are the average ones:")),
        el("div", { className: "best-grid" }, ...shown.map((c, k) =>
          el("button", { type: "button", className: `best${k === 0 ? " first" : ""}`, style: `--tone:${tones[k % 4]}`,
            onclick: () => { turnTo(c); draw(); scrollTo({ top: 0, behavior: "smooth" }); } },
            el("span", { className: "bi" }, icon(c, 76)), el("b", {}, name(c)),
            el("small", {}, T("அதிபதி", "Lord")), el("small", {}, lord(c)), starBlock(c)))),
        el("p", { className: "foot-note" },
          el("b", {}, T("ராசிப் பொருத்தம் ஒரு தொடக்கம் மட்டுமே.", "Rasi is only a start.")),
          T(" 10 பொருத்தங்களில் ராசி, ராசி அதிபதி என்ற இரண்டை மட்டுமே இது பார்க்கிறது. முழுமையான முடிவுக்கு, இருவரின் ஜாதகத்தையும் திருமணப் பொருத்தப் பக்கத்தில் பாருங்கள்.",
            " This checks just two of the 10 poruthams: Rasi and Rasi lord. For the full answer, match both charts on the matching page."),
          el("a", { className: "rcta-btn inline", href: pathOf("match") }, T("திருமணப் பொருத்தம் பாருங்கள் →", "Open marriage matching →")))));
  }

  /* ---- small card on hover / tap: why this rasi matches or not, and its stars ---- */
  // pointer or element position in the wheel box's own units (the page may be zoomed)
  function local(e) {
    const wrap = root.querySelector(".wheel-wrap"), r = wrap.getBoundingClientRect(), k = wrap.offsetWidth / r.width;
    return { x: (e.clientX - r.left) * k, y: (e.clientY - r.top) * k };
  }
  function centre(node) {
    const b = node.getBoundingClientRect();
    return local({ clientX: b.left + b.width / 2, clientY: b.top + b.height / 2 });
  }
  function placePop() {
    const pop = root.querySelector(".rp-pop"), wrap = root.querySelector(".wheel-wrap");
    if (!pop || !state.pop) return;
    const W = wrap.offsetWidth, H = wrap.offsetHeight, pw = pop.offsetWidth, ph = pop.offsetHeight, gap = 18;
    let x = state.pop.x + gap, y = state.pop.y + gap;
    if (x + pw > W) x = state.pop.x - pw - gap;
    if (y + ph > H) y = state.pop.y - ph - gap;
    pop.style.left = `${Math.max(0, Math.min(x, W - pw))}px`;
    y = Math.max(0, Math.min(y, H - ph));
    const r = wrap.getBoundingClientRect(), k = W / r.width;          // screen px -> wheel-box px
    const top = -r.top * k + 8, bottom = (innerHeight - r.top) * k - ph - 8;
    if (y > bottom) y = Math.max(top, bottom);
    if (y < top) y = Math.min(top, H - ph);
    pop.style.top = `${y}px`;
  }
  // for each star of rasi c: average poruthams (of 10) with your rasi's stars, and what usually fails
  function starRows(c) {
    const data = state.stars.get(starKey(c));
    if (!data) return data;
    const mine = state.role === "bride" ? data.bride : data.groom, theirs = state.role === "bride" ? data.groom : data.bride;
    const cell = (i, j) => (state.role === "bride" ? data.pairs[i][j] : data.pairs[j][i]);
    return theirs.map((t, j) => {
      const cells = mine.map((_, i) => cell(i, j)), n = cells.length, fails = new Map();
      // rasi and rasi lord are shown at the top of the card, so leave them out here
      cells.forEach(x => x.failed.filter(f => f.key !== "rasi" && f.key !== "rasi_adhipati").forEach(f => fails.set(f.key, { f, k: (fails.get(f.key)?.k || 0) + 1 })));
      return { t, pct: Math.round(cells.reduce((a, x) => a + x.matched, 0) / n * 10),
        good: cells.filter(x => x.verdict === "good").length, n,
        fails: [...fails.values()].filter(v => v.k * 2 >= n).map(v => v.f),
        serious: cells.some(x => x.failed.some(f => f.key === "rajju" || f.key === "vedha")) };
    }).sort((a, b) => b.pct - a.pct);
  }
  function renderPop() {
    root.querySelector(".rp-pop")?.remove();
    const wrap = root.querySelector(".wheel-wrap");
    if (!state.pop || !wrap || !state.data) return;
    const c = state.pop.c, p = pair(c), lv = p.level;
    if (!state.stars.has(starKey(c))) loadStars([c]);
    const rows = starRows(c);
    const bride = state.role === "bride" ? state.me : c, groom = state.role === "bride" ? c : state.me;
    const check = (ok, title, text) => el("div", { className: `rp-check ${ok ? "ok" : "no"}`, title: text },
      el("i", { "aria-hidden": "true" }, ok ? "✓" : "✗"), el("b", {}, title));
    const serious = rows && rows.some(r => r.serious);
    const pop = el("div", { className: `rp-pop lv-${lv}${state.pop.pinned ? " pinned" : ""}`, role: "dialog", "aria-label": name(c) },
      el("div", { className: "rp-top" },
        el("span", { className: "rp-ic" }, icon(c, 30)),
        el("div", { className: "rp-title" }, el("b", {}, name(c)),
          el("small", {}, T(`மணமகள் ${name(bride)} · மணமகன் ${name(groom)}`, `Bride ${name(bride)} · Groom ${name(groom)}`))),
        el("span", { className: "rp-lv" }, state.data.levels[lv][lang]),
        state.pop.pinned ? el("button", { type: "button", className: "rp-x", "aria-label": T("மூடுங்கள்", "Close"),
          onclick: e => { e.stopPropagation(); state.pop = null; renderPop(); } }, "×") : null),
      el("p", { className: "rp-verdict" }, p.verdict[lang]),
      el("div", { className: "rp-checks" },
        check(p.rasi, T("ராசிப் பொருத்தம்", "Rasi porutham"), p.why.rasi[lang]),
        check(p.adhipati, T("ராசி அதிபதிப் பொருத்தம்", "Rasi lord porutham"), p.why.lord[lang])),
      el("h4", {}, T(`${name(c)} ராசியின் நட்சத்திரங்கள்`, `The stars of ${name(c)}`)),
      rows === undefined ? el("p", { className: "rp-why" }, T("சற்றுப் பொறுங்கள்…", "Loading…"))
        : rows === null ? el("p", { className: "rp-why" }, T("நட்சத்திர விவரம் கிடைக்கவில்லை.", "Star details are not available."))
        : el("ul", { className: "rp-stars" }, ...rows.map((r, k) => el("li", {},
            el("div", { className: "rp-srow" },
              el("span", { className: "rp-sname" },
                r.serious ? el("span", { className: "rp-flag", title: T("ரஜ்ஜு / வேதை", "Rajju / Vedha") }, "!") : null,
                `${k === 0 && r.pct >= 70 ? "★ " : ""}${lang === "ta" ? r.t.ta : r.t.en}`, el("small", {}, padaText(r.t.padas))),
              el("span", { className: "rp-bar", "aria-hidden": "true" }, el("i", { style: `width:${r.pct}%` })),
              el("b", {}, `${r.pct}%`)),
            r.fails.length ? el("small", { className: "rp-fail" }, T("சேராதவை: ", "Not matching: ") + r.fails.map(f => f[lang]).join(", "))
              : el("small", { className: "rp-fail ok" }, T("பெரும்பாலான பொருத்தங்கள் சேர்கின்றன", "Nearly all match"))))),
      serious ? el("p", { className: "rp-warn" }, el("span", { className: "rp-flag" }, "!"),
        T(" குறியிட்டவற்றில் ரஜ்ஜு அல்லது வேதை சேராமல் போகலாம்.", " Marked stars may fail Rajju or Vedha.")) : null,
      el("a", { className: "rcta-btn", href: pathOf("match") }, T("ஜாதகப்படி பொருத்திப் பாருங்கள் →", "Match both charts →")));
    pop.addEventListener("click", e => e.stopPropagation());
    wrap.append(pop);
    placePop();
  }
  // a tap outside the card or the wheel closes a pinned card
  document.addEventListener("click", e => {
    if (state.pop?.pinned && !e.target.closest?.(".rp-pop, .sector")) { state.pop = null; renderPop(); }
  });
  document.addEventListener("keydown", e => { if (e.key === "Escape" && state.pop) { state.pop = null; renderPop(); } });

  // Build the page once; after that only change what a click changed, so nothing flickers.
  let built = null;                                    // "rasi|role|lang" the page was built for
  function updateWheel() {
    const s = root.querySelector(".wheel-svg");
    root.querySelectorAll(".sector").forEach((g, i) => {
      g.classList.toggle("on", i === state.cand);
      g.setAttribute("aria-pressed", String(i === state.cand));
      g.style.setProperty("--k", (i - state.cand + 12) % 12);
    });
    if (state.reveal && s) { s.classList.remove("reveal"); void s.getBoundingClientRect(); s.classList.add("reveal"); }
  }
  function draw() {
    const hadFocus = root.contains(document.activeElement) && document.activeElement.closest(".sector");
    if (state.failed || !state.data) {
      built = null;
      root.replaceChildren(state.failed
        ? el("p", { className: "note error" }, T("ராசி விவரங்களை இப்போது கொண்டுவர முடியவில்லை. சற்று நேரம் கழித்து மீண்டும் முயன்று பாருங்கள்.", "Could not load the rasi table just now. Please try again in a moment."))
        : el("p", { className: "sub" }, T("சற்றுப் பொறுங்கள்…", "Loading…")));
      return;
    }
    const key = `${state.me}|${state.role}|${lang}`;
    if (!built || !root.querySelector(".stage")) {
      root.replaceChildren(
        el("div", { className: "stage" },
          el("div", { className: "wheel-wrap" }, wheel()),
          el("div", { className: "rside" }, picker(), legend(), sideLinks())),
        bests());
    } else if (built !== key) {
      root.querySelector(".wheel-svg").replaceWith(wheel());
      root.querySelector(".rside").replaceChildren(picker(), legend(), sideLinks());
      const list = shownList();
      if (list.every(c => state.stars.has(starKey(c)))) root.querySelector(".bests").replaceWith(bests());
    } else {
      updateWheel();
    }
    built = key;
    loadStars(ALL);                                    // all 12, so cards open without a wait
    // let the browser paint the old angle first, so the turn animates
    const spin = root.querySelector(".spin"), to = state.angle;
    if (spin && state.shown !== to) requestAnimationFrame(() => requestAnimationFrame(() => spin.style.setProperty("--wheel", `${to}deg`)));
    state.shown = to;
    // point at the chosen sign, the short way round
    const want = ((state.cand * 30 + state.angle) % 360 + 360) % 360;
    state.ptr += ((want - state.ptr) % 360 + 540) % 360 - 180;
    const ptr = root.querySelector(".ptr"), pto = state.ptr;
    if (ptr && state.ptrShown !== pto) requestAnimationFrame(() => requestAnimationFrame(() => ptr.style.setProperty("--ptr", `${pto}deg`)));
    state.ptrShown = pto;
    state.reveal = false;
    renderPop();
    if (hadFocus) root.querySelectorAll(".sector")[state.cand]?.focus({ preventScroll: true });
  }

  let loading = null;
  function load() {
    loading = loading || getJson("/api/rasi-porutham").then(d => {
      state.data = d; state.me = chartSign() ?? 0; turnTo(best()[0] ?? 0); state.shown = state.angle;
    }).catch(() => { state.failed = true; });
    return loading;
  }

  function show() {
    if (here().slice(1).split("/")[0] !== "rasi") return;
    if (!state.data && !state.failed) { if (!root.childElementCount) draw(); load().then(() => { if (here().slice(1).split("/")[0] === "rasi") draw(); }); return; }
    const own = chartSign();                       // follow a new chart until the user picks a sign
    if (own !== null && !state.touched) { state.me = own; turnTo(best()[0] ?? 0); }
    draw();
  }
  root.addEventListener("click", () => { state.touched = true; });
  window.renderRasi = () => { if (state.data || state.failed) draw(); };
  addEventListener("hashchange", show);
  document.querySelectorAll("[data-lang]").forEach(b => b.addEventListener("click", () => window.renderRasi()));
  const hero = document.getElementById("rasi-toran");
  if (hero) hero.append(toran());
  load();                                             // fetch early so the page opens ready
  show();
})();
