/* Rasi palan page: transit (gochara) readings from /api/palan.
   The daily share card now lives on the home page (PalanCard.mount). */
(() => {
  const root = document.getElementById("palan-body");
  if (!root) return;
  const NAMES = [["மேஷம்", "Mesha"], ["ரிஷபம்", "Rishabha"], ["மிதுனம்", "Mithuna"], ["கடகம்", "Kataka"], ["சிம்மம்", "Simha"], ["கன்னி", "Kanni"],
    ["துலாம்", "Thula"], ["விருச்சிகம்", "Viruchika"], ["தனுசு", "Dhanus"], ["மகரம்", "Makara"], ["கும்பம்", "Kumbha"], ["மீனம்", "Meena"]];
  // /rasi-palan/mesham … /rasi-palan/meenam: one page per rasi (same order as NAMES)
  const SLUGS = ["mesham", "rishabam", "mithunam", "kadagam", "simmam", "kanni", "thulam", "viruchigam", "dhanusu", "magaram", "kumbam", "meenam"];
  const slugRasi = () => SLUGS.indexOf((here().split("/")[1] || "").toLowerCase());
  // a rasi page also reads the calendar year: this year, or next year once December has come
  const yearOf = () => { const d = new Date(Date.now() + 19800e3); return d.getUTCFullYear() + (d.getUTCMonth() === 11 ? 1 : 0); };
  const PERIODS = [["இன்று", "Today"], ["இந்த வாரம்", "This week"], ["இந்த மாதம்", "This month"], ["இந்த ஆண்டு", "This year"]];
  const AREAS = [
    ["தொழில்", "Work", '<rect x="5" y="9" width="18" height="13" rx="2"/><path d="M10 9V6h8v3M5 15h18"/>'],
    ["பணம்", "Money", '<circle cx="14" cy="14" r="10"/><path d="M10 8.5h8M10 11.8h8M10 8.5h2.2c4.4 0 4.4 6.6 0 6.6H10l6 5.4"/>'],
    ["குடும்பம்", "Family", '<path d="M5 13l9-8 9 8v10H5z"/><path d="M11 23v-6h6v6"/>'],
    ["உடல்நலம்", "Health", '<path d="M14 23C6 17 4 12 7 8.5c2-2.3 5-1.5 7 1 2-2.5 5-3.3 7-1 3 3.500 1 8.500-7 14.500z"/>'],
  ];
  const ICON = {
    cal: '<rect x="3.5" y="5" width="17" height="15.5" rx="2.5"/><path d="M3.5 10h17M8 3v4M16 3v4"/><path d="M8 14h2M14 14h2M8 17h2" stroke-width="2.4"/>',
    star: '<path d="M12 3l2.7 5.6 6.1.8-4.5 4.2 1.1 6.1L12 16.8l-5.4 2.9 1.1-6.1-4.5-4.2 6.1-.8z"/>',
    lotus: '<path d="M12 4c2.6 3.2 2.9 7 0 10.5C9.1 11 9.4 7.2 12 4z"/><path d="M12 14.5C8.5 14 5.5 11.8 4 8.5c3.6.2 6.3 2 8 6zM12 14.5c3.5-.5 6.5-2.7 8-6-3.6.2-6.3 2-8 6z"/><path d="M5 17.5h14"/>',
    wa: '<path d="M4 20l1.5-4.5A8 8 0 1 1 9 19z"/><path d="M9 9.5c.3 2.4 2.1 4.2 4.5 4.5l1.2-1.2 1.8.8-.4 1.6c-3.6.4-7.3-3.3-6.9-6.9l1.6-.4.8 1.8z" stroke-width="1.4"/>',
    arrow: '<path d="M4 12h15M13.5 6.5L19 12l-5.5 5.5"/>',
    info: '<circle cx="12" cy="12" r="9"/><path d="M12 11v5.5M12 7.6v.4"/>',
    lamp: '<path d="M12 3c1.6 2 1.6 3.6 0 5-1.6-1.4-1.6-3 0-5z"/><path d="M4 12h16c0 3.3-3.6 6-8 6s-8-2.7-8-6z"/><path d="M9 21h6M12 18v3"/>',
    compass: '<circle cx="12" cy="12" r="9"/><path d="M15.5 8.5l-2 5-5 2 2-5z"/>',
    clock: '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    drop: '<path d="M12 3.5c3.5 4.2 6 7.4 6 10.3a6 6 0 0 1-12 0c0-2.9 2.5-6.1 6-10.3z"/>',
    planet: '<circle cx="12" cy="12" r="5"/><path d="M3 15c3 2 15-4 18-8"/>',
    gift: '<rect x="4" y="9" width="16" height="11" rx="1.5"/><path d="M3 9h18M12 9v11M12 9C9 9 7.5 4.5 10 4.5S12 9 12 9zM12 9c3 0 4.5-4.5 2-4.5S12 9 12 9z"/>',
  };
  const KEYS = ["day", "week", "month", "year"];
  const st = { p: 0, r: 4, y: "tamil", read: {}, card: null };
  /* the year tab reads either the Tamil year (Chithirai to Panguni) or the calendar year (January to December) */
  const YEARS = [["tamil", "தமிழ் வருடம்", "Tamil year", "சித்திரை – பங்குனி", "mid-April to mid-April"],
    ["english", "ஆங்கில வருடம்", "Calendar year", "ஜனவரி – டிசம்பர்", "January to December"]];
  const keyOf = p => `${st.r}-${p}` + (p === 3 ? `-${st.y}` : "");
  const urlOf = (p, day) => `/api/palan?rasi=${st.r}&period=${KEYS[p]}` + (p === 3 ? `&year=${st.y}` : "") + (day ? `&day=${day}` : "");
  try { const y = localStorage.getItem("palanYear"); if (y === "tamil" || y === "english") st.y = y; } catch (e) { /* private mode */ }
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
  const hashDay = () => ((here().split("/")[1] || "").match(/^\d{4}-\d{2}-\d{2}$/) || [])[0];
  /* a reading for another date (/rasi-palan/2027-01-14) must not call itself "today" */
  const otherDay = () => { const d = hashDay(); return Boolean(d) && d !== new Date(Date.now() + 19800e3).toISOString().slice(0, 10); };
  /* fetch the other tabs of the rasi on screen in the background, one at a time */
  function prefetch() {
    const p = [0, 1, 2, 3].find(i => !st.read[keyOf(i)]);
    if (p === undefined) return;
    const key = keyOf(p), day = hashDay();
    const cache = st.read;                                  // a new day in the address starts a fresh cache
    cache[key] = "loading";
    getJson(urlOf(p, day))
      .then(d => { if (cache !== st.read) return; cache[key] = d; if (key === keyOf(st.p)) draw(); prefetch(); })
      .catch(() => { delete cache[key]; });
  }
  function loadReading() {
    const key = keyOf(st.p);
    if (st.read[key]) return;
    const cache = st.read;
    cache[key] = "loading";
    const day = hashDay();
    getJson(urlOf(st.p, day))
      .then(d => { if (cache !== st.read) return; cache[key] = d; if (key === keyOf(st.p)) draw(); prefetch(); })
      .catch(() => { if (cache !== st.read) return; cache[key] = "error"; draw(); });
  }
  try { const saved = localStorage.getItem("palanRasi"); if (saved !== null && +saved >= 0 && +saved < 12) st.r = +saved; } catch (e) { /* private mode */ }
  if (slugRasi() >= 0) st.r = slugRasi();
  /* a rasi page's year reading, shown under the tabs */
  function loadYear() {
    const key = `${st.r}-y${yearOf()}`;
    if (slugRasi() < 0 || st.read[key]) return;
    const cache = st.read;
    cache[key] = "loading";
    getJson(`/api/palan?rasi=${st.r}&period=year&year=english&day=${yearOf()}-01-01`)
      .then(d => { if (cache !== st.read) return; cache[key] = d; draw(); })
      .catch(() => { delete cache[key]; });
  }
  const tt = (a, b) => (lang === "en" ? b : a);
  const svg = (inner, vb = "0 0 28 28") => `<svg viewBox="${vb}" aria-hidden="true">${inner}</svg>`;
  const ic = k => svg(ICON[k], "0 0 24 24");
  const rasi = (k, size) => rasiIcon(k, size).outerHTML;
  const clock = iso => {                       // "2026-12-23T13:33+05:30" -> "பிற்பகல் 1:33"
    const [h, m] = iso.slice(11, 16).split(":").map(Number), h12 = h % 12 || 12;
    return lang === "en" ? `${h12}:${String(m).padStart(2, "0")} ${h < 12 ? "am" : "pm"}`
      : `${h < 12 ? "காலை" : h < 16 ? "பிற்பகல்" : h < 19 ? "மாலை" : "இரவு"} ${h12}:${String(m).padStart(2, "0")}`;
  };
  const nth = n => n + (n % 100 >= 11 && n % 100 <= 13 ? "th" : ["th", "st", "nd", "rd"][n % 10] || "th");   // 1st, 2nd, 3rd, 4th, 11th
  const row = (icon, label, value) => `<div class="pl-kv">${ic(icon)}<span>${label}</span><b>${value}</b></div>`;
  function loadCard() {
    const day = hashDay();
    getJson("/api/card" + (day ? `?day=${day}` : "")).then(c => { st.card = c; draw(); }).catch(() => {});
  }

  function draw() {
    const [nta, nen] = NAMES[st.r], per = PERIODS[st.p];
    loadReading();
    const d = st.read[keyOf(st.p)], ready = d && typeof d === "object";
    if (!ready && d !== "error" && root.querySelector(".pl-ssr")) return;   // the server's text stays until ours comes
    // No flicker: while a new reading is on its way, keep the one on screen (dimmed) and
    // only move the highlighted tab / rasi; the page is redrawn once the new reading arrives.
    if (!ready && d !== "error" && root.querySelector(".pl-grid.has-reading")) {
      root.querySelectorAll("[data-per]").forEach(b => b.setAttribute("aria-selected", String(+b.dataset.per === st.p)));
      root.querySelectorAll("[data-r]").forEach(b => b.setAttribute("aria-pressed", String(+b.dataset.r === st.r)));
      root.querySelectorAll("[data-y]").forEach(b => b.setAttribute("aria-pressed", String(b.dataset.y === st.y)));
      const yr = root.querySelector(".pl-year");
      if (yr) yr.hidden = st.p !== 3;
      root.querySelector(".pl-grid").classList.add("pl-busy");
      return;
    }
    const L = o => esc(tt(o.ta, o.en));
    const status = d === "error" ? tt("பலனைக் கொண்டுவர முடியவில்லை. மீண்டும் முயன்று பாருங்கள்.", "We couldn’t load your reading. Please try again.")
      : tt("உங்கள் பலனைக் கணக்கிடுகிறோம்…", "Working out your reading…");
    const why = ready ? tt(d.summary.ta, d.summary.en) : [];
    const good = ready ? L(d.good) : "", care = ready ? L(d.care) : "";
    const T = ready ? d.today : null, lk = T && T.luck, rm = T && T.remedy;
    const nn = st.p === 0 && st.card && st.card.nalla_neram && st.card.nalla_neram[0];   // a good time is for today only
    const HEAD = (otherDay()
      ? [["அன்றைய", "That day's", "அன்று", "that day"], ["அந்த வார", "That week's", "அந்த வாரம்", "that week"],
        ["அந்த மாத", "That month's", "அந்த மாதம்", "that month"], ["அந்த ஆண்டு", "That year's", "அந்த ஆண்டு", "that year"]]
      : [["இன்றைய", "Today's", "இன்று", "today"], ["இந்த வார", "This week's", "இந்த வாரம்", "this week"],
        ["இந்த மாத", "This month's", "இந்த மாதம்", "this month"], ["இந்த ஆண்டு", "This year's", "இந்த ஆண்டு", "this year"]])[st.p];
    const luck = !ready ? "" : `<div class="pl-box"><h3>${ic("star")}${tt(`${HEAD[0]} அதிர்ஷ்டம்`, `${HEAD[1]} luck`)}</h3>
      ${lk ? row("planet", tt("துணை நிற்கும் கிரகம்", "Helping planet"), `${L(lk.planet_name)} (${lk.basis === "lord" ? tt("ராசி அதிபதி", "rasi lord") : tt(`${lk.house}-ஆம் இடம்`, `${nth(lk.house)} house`)})`)
        + row("drop", tt("அதிர்ஷ்ட நிறம்", "Lucky colour"), `<i class="pl-sw" style="background:${lk.colour.hex}"></i>${L(lk.colour)}`)
        + row("compass", tt("அதிர்ஷ்டத் திசை", "Lucky direction"), L(lk.direction))
        : `<p>${tt(`${HEAD[2]} உங்கள் ராசிக்குத் துணை நிற்கும் கிரகம் எதுவும் இல்லை. அவசரப்படாமல் நிதானமாகச் செயல்படுங்கள்.`, `No planet is on your side ${HEAD[3]}, so take things slowly.`)}</p>`}
      ${nn ? row("clock", tt("நல்ல நேரம்", "Good time"), `${clock(nn.start)} – ${clock(nn.end).replace(/^(காலை|பிற்பகல்|மாலை|இரவு) /, "")}`) : ""}
    </div>`;
    const remedy = !ready ? "" : `<div class="pl-box care"><h3>${ic("lamp")}${tt(`${HEAD[0]}${st.p ? "ப்" : ""} பரிகாரம்`, `${HEAD[1]} remedy`)}</h3>
      ${rm ? row("planet", tt("வழிபட வேண்டிய கிரகம்", "Planet to pray to"), `${L(rm.planet_name)} (${tt(`${rm.house}-ஆம் இடம்`, `${nth(rm.house)} house`)}${rm.label ? ", " + L(rm.label) : ""})`)
        + row("lamp", tt("வணங்க வேண்டிய தெய்வம்", "Deity to worship"), L(rm.deity))
        + row("gift", tt("தானமாகக் கொடுக்க", "What to give"), L(rm.grain))
        : `<p>${tt(`${HEAD[2]} உங்கள் ராசிக்குச் சிரமம் தரும் கிரகம் எதுவும் இல்லை. தனியாகப் பரிகாரம் எதுவும் செய்யத் தேவையில்லை.`, `No planet is troubling you ${HEAD[3]}, so you don’t need any special remedy.`)}</p>`}
    </div>`;

    const areaList = r => AREAS.map((a, i) => `<div class="pl-area a${i}"><span class="pl-ic">${svg(a[2])}</span>
        <div><h3>${tt(a[0], a[1])}</h3><p>${L(r.areas[i].line)}</p></div></div>`).join("");
    const areas = !ready ? "" : areaList(d);
    loadYear();
    const yr = slugRasi() >= 0 && st.read[`${st.r}-y${yearOf()}`], RATE = { good: ["நல்லது", "Good"], mid: ["சாதாரணம்", "Average"], hard: ["கவனம் தேவை", "Take care"] };
    const yearBox = yr && typeof yr === "object" ? `<section class="pl-more">
        <h2>${yearOf()} ${tt("ராசி பலன்", "Rasi Palan")} · ${tt(nta, nen)}</h2>
        <p class="pl-label">${L(yr.label)} · ${tt(...RATE[yr.rating])}</p>
        <ul>${tt(yr.summary.ta, yr.summary.en).map(x => `<li>${esc(x)}</li>`).join("")}</ul></section>` : "";
    const allRasis = `<nav class="pl-all" aria-label="${tt("12 ராசிகள்", "12 rasis")}"><h2>${tt("ஒவ்வொரு ராசிக்கும் தனிப் பக்கம்", "A page for each rasi")}</h2>
        <div>${NAMES.map((n, i) => `<a href="/rasi-palan/${SLUGS[i]}"${i === slugRasi() ? ' aria-current="page"' : ""}>${tt(n[0], n[1])}</a>`).join("")}</div></nav>`;

    // keep the page where it is: hold its height during the swap, and keep focus on the clicked button
    const y = scrollY, act = document.activeElement, again = act && root.contains(act)
      ? (act.dataset.r != null ? `[data-r="${act.dataset.r}"]` : act.dataset.per != null ? `[data-per="${act.dataset.per}"]`
        : act.dataset.y != null ? `[data-y="${act.dataset.y}"]` : null) : null;
    root.style.minHeight = root.offsetHeight + "px";
    // one <h1> per page: while this screen is hidden its heading waits as <h2 data-h1> (app.js makes it <h1> when shown)
    const H1 = document.getElementById("palan").hidden ? "h2 data-h1" : "h1";
    root.innerHTML = `
      <header class="pl-hero"><div class="pl-in">
        <${H1}>${slugRasi() >= 0 ? `${tt(nta, nen)} ${tt("ராசி பலன்", "Rasi Palan")}` : tt("ராசி பலன்", "Rasi Palan")}<span class="pl-rule" aria-hidden="true">${ic("lotus")}</span></${H1.split(" ")[0]}>
        <p>${tt("இன்று, இந்த வாரம், இந்த மாதம், இந்த ஆண்டு உங்களுக்கு எப்படி இருக்கும் என்று பாருங்கள்", "See how today, this week, this month and this year look for you")}</p>
        <div class="pl-tabs" role="tablist">${PERIODS.map((p, i) => `<button type="button" role="tab" aria-selected="${i === st.p}" data-per="${i}">${ic("cal")}<span>${tt(p[0], p[1])}</span></button>`).join("")}</div>
        <div class="pl-year" role="group" aria-label="${tt("எந்த வருடம்?", "Which year?")}"${st.p === 3 ? "" : " hidden"}>${YEARS.map(y => `<button type="button" data-y="${y[0]}" aria-pressed="${y[0] === st.y}"><b>${tt(y[1], y[2])}</b><small>${tt(y[3], y[4])}</small></button>`).join("")}</div>
      </div></header>
      <div class="pl-in">
        <div class="pl-rasis" role="group" aria-label="${tt("உங்கள் ராசியைத் தேர்ந்தெடுங்கள்", "Choose your rasi")}">${NAMES.map((n, i) => `<button type="button" aria-pressed="${i === st.r}" data-r="${i}">${rasi(i, 30)}<span>${tt(n[0], n[1])}</span></button>`).join("")}</div>
        <div class="pl-grid${ready ? " has-reading" : ""}">
          <section class="pl-card" aria-live="polite">
            <div class="pl-top">
              <span class="pl-badge">${rasi(st.r, 44)}</span>
              <h2>${tt(nta, nen)}</h2>
              <span class="pl-when">${ic("cal")}<span>${ready ? L(d.label) : ""}${otherDay() ? "" : ` <em>(${tt(per[0], per[1])})</em>`}</span></span>
            </div>
            <div class="pl-body">
              ${ready ? `<div class="pl-quote"><span class="pl-mark" aria-hidden="true">“</span><div>
                  <h3>${tt("கிரகங்கள் உங்களுக்குச் சொல்வது (கோசாரம்)", "What the planets say for you (gochara)")}</h3>
                  <ul>${why.map(x => `<li>${esc(x)}</li>`).join("")}</ul></div></div>
                <div class="pl-areas">${areas}</div>
                ${good || care ? `<div class="pl-tips">${good ? `<div class="pl-tip"><b>${ic("star")}${tt("உங்களுக்குச் சாதகமானது", "In your favour")}</b><p>${good}</p></div>` : ""}${care ? `<div class="pl-tip care"><b>${ic("info")}${tt("கவனிக்க வேண்டியது", "Take care")}</b><p>${care}</p></div>` : ""}</div>` : ""}` : `<p class="pl-status">${status}</p>${d === "error" ? `<button type="button" class="pl-retry">${tt("மீண்டும் முயலுங்கள்", "Try again")}</button>` : ""}`}
            </div>
          </section>
          <aside class="pl-side">
            ${luck}${remedy}
            <button type="button" class="pl-wa" id="pl-wa"${ready ? "" : " disabled"}>${ic("wa")}<span>${tt("WhatsApp-இல் பகிருங்கள்", "Share on WhatsApp")}</span>${ic("arrow")}</button>
          </aside>
        </div>
        <a class="ny-band" href="/rasi-palan-2027${slugRasi() >= 0 ? "/" + SLUGS[st.r] : ""}"><strong>2027</strong><span><b>${slugRasi() >= 0 ? `${tt(nta, nen)}: ` : ""}${tt("புத்தாண்டு ராசி பலன்", "New Year Rasi Palan")}</b><small>${tt("நல்ல மாதங்கள், குரு, சனி பெயர்ச்சி, முழுப் பலன்", "Better months, Guru and Sani moves, full reading")}</small></span><em class="ny-rasis" aria-hidden="true">${SLUGS.map((_, k) => rasi(k, 30)).join("")}</em><i aria-hidden="true"><u>${tt("பலனைப் பாருங்கள்", "See your palan")}</u>→</i></a>
        ${yearBox}${allRasis}
      </div>`;

    if (again) root.querySelector(again)?.focus({ preventScroll: true });
    if (scrollY !== y) scrollTo(0, y);
    requestAnimationFrame(() => { root.style.minHeight = ""; });
    const retry = root.querySelector(".pl-retry");
    if (retry) retry.onclick = () => { delete st.read[keyOf(st.p)]; draw(); };
    root.querySelector("#pl-wa").onclick = () => {
      if (!ready) return;
      const text = [`${tt(nta, nen)} ${tt("ராசி", "Rasi")} · ${otherDay() ? tt(d.label.ta, d.label.en) : `${tt(per[0], per[1])} (${tt(d.label.ta, d.label.en)})`}`, "",
        ...why.slice(0, 3), "", `AstroJothidam · https://astrojothidam.in/rasi-palan${slugRasi() >= 0 ? "/" + SLUGS[st.r] : ""}?s=wa`].join("\n");
      window.ajTrack && window.ajTrack("palan_share", "whatsapp");
      window.open("https://wa.me/?text=" + encodeURIComponent(text), "_blank", "noopener");
    };
    root.querySelectorAll("[data-per]").forEach(b => b.onclick = () => { st.p = +b.dataset.per; draw(); });
    root.querySelectorAll("[data-y]").forEach(b => b.onclick = () => {
      st.y = b.dataset.y;
      try { localStorage.setItem("palanYear", st.y); } catch (e) { /* private mode */ }
      draw();
    });
    root.querySelectorAll("[data-r]").forEach(b => b.onclick = () => {
      st.r = +b.dataset.r;
      try { localStorage.setItem("palanRasi", st.r); } catch (e) { /* private mode */ }
      if (slugRasi() >= 0 && slugRasi() !== st.r) { go(`palan/${SLUGS[st.r]}`); return; }
      draw();
    });
  }
  window.renderPalan = draw;
  document.querySelectorAll("[data-lang]").forEach(b => b.addEventListener("click", draw));
  addEventListener("hashchange", () => {
    if (!here().startsWith("#palan")) return;
    if (slugRasi() >= 0) {
      st.r = slugRasi();
      try { localStorage.setItem("palanRasi", st.r); } catch (e) { /* private mode */ }
    }
    st.read = {}; loadCard(); draw();
  });
  draw();
  loadCard();
})();
