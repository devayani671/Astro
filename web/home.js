/* Home page: header menu, banner carousel, shortcut tiles and today's panchangam.
   The markup is in index.html; this file fills in the words, links and today's values.
   Uses `lang`, `current`, `getJson` from app.js. */
(() => {
  const SECONDS_PER_SLIDE = 5;
  const root = document.getElementById("home");
  if (!root) return;
  const all = q => [...document.querySelectorAll(q)];
  const state = { i: 0, today: null, timer: 0 };

  const TEXT = {
    services: ["எங்கள் சேவைகள்", "Our services"],
    tagline: ["பாரம்பரிய வேத ஜோதிடம்", "Traditional Vedic astrology"],
    // one line under the top home tiles: what each page really does
    home: ["முகப்பு", "Home"], horoscope: ["ஜாதகம்", "Horoscope"], match: ["பொருத்தம்", "Matchmaking"],
    marriage: ["திருமணப் பொருத்தம்", "Marriage Match"], rasi: ["ராசிப் பொருத்தம்", "Rasi Match"], calendar: ["எதிர்காலப் பலன்", "Future Forecast"],
    palan: ["ராசி பலன்", "Rasi Palan"],
    prev: ["முந்தைய படம்", "Previous slide"], next: ["அடுத்த படம்", "Next slide"],
    today: ["இன்றைய பஞ்சாங்கம்", "Today’s panchangam"], nyGo: ["பலனைப் பாருங்கள்", "See your palan"], nyTitle: ["புத்தாண்டு ராசி பலன்", "New Year Rasi Palan"], nyText: ["12 ராசிகளுக்கும் 2027 எப்படி இருக்கும்?", "How 2027 looks for all 12 rasis"],
    chennai: ["சென்னை நேரப்படி", "Chennai timings"], panchangam: ["பஞ்சாங்கம்", "Panchangam"], loading: ["சற்றுப் பொறுங்கள்…", "Loading…"],
    l_tamilFull: ["தமிழ் தேதி", "Tamil date"], l_tithi: ["திதி", "Tithi"], l_star: ["நட்சத்திரம்", "Star"], l_rahu: ["ராகு காலம்", "Rahu kalam"], l_yama: ["எமகண்டம்", "Yamagandam"],
    menu: ["முதன்மை மெனு", "Main menu"], contact: ["தொடர்புக்கு", "Contact us"], features: ["சேவைகள்", "Features"], footer: ["அடிக்குறிப்பு", "Footer"],
  };
  const SLIDES = [                              // service name, a question that makes people curious, two text lines, button
    { link: "marriage", title: ["திருமணப் பொருத்தம்", "Marriage Matching"], sub: ["உங்கள் ஜோடி பொருந்துமா?", "Are you two a match?"],
      text: [["இருவருடைய ஜாதகங்களையும்", "தமிழ் முறைப்படிப் பொருத்திப் பாருங்கள்."], ["Compare both birth charts", "the Tamil way."]], cta: ["பொருத்தம் பாருங்கள்", "Check our match"] },
    { link: "horoscope", title: ["ஜாதகம்", "Your Horoscope"], sub: ["உங்கள் ஜாதகத்தில் என்ன இருக்கிறது?", "What’s in your birth chart?"],
      text: [["ராசி, நட்சத்திரம், லக்னம், நவாம்சம் —", "எல்லாவற்றையும் ஒரே பார்வையில் காணுங்கள்."], ["Rasi, star, lagnam and navamsam —", "all of it at a glance."]], cta: ["என் ஜாதகத்தைப் பார்க்க", "See my chart"] },
    { link: "rasi", title: ["ராசிப் பொருத்தம்", "Rasi Matching"], sub: ["எந்த ராசி உங்களுக்குப் பொருத்தம்?", "Which rasi suits yours?"],
      text: [["ஒவ்வொரு ராசியும் ஏன் பொருந்துகிறது,", "ஏன் பொருந்தவில்லை என்று பாருங்கள்."], ["See why each rasi matches yours —", "or why it doesn’t."]], cta: ["ராசிப் பொருத்தம் பாருங்கள்", "Find my rasi match"] },
    { link: "calendar", title: ["உங்கள் எதிர்காலப் பலன்", "Your Future Forecast"], sub: ["உங்கள் எதிர்காலம் என்ன சொல்கிறது?", "What does your future hold?"],
      text: [["அடுத்த 2 ஆண்டுகளில் தொழில், திருமணம், கல்வியில்", "வரவிருக்கும் மாற்றங்களை அறிந்துகொள்ளுங்கள்."], ["See the changes your next 2 years bring", "to your career, marriage and education."]], cta: ["எனது எதிர்காலத்தை அறிய", "Reveal my future"] },
    { link: "palan", title: ["ராசி பலன்", "Rasi Palan"], sub: ["இன்று உங்கள் நாள் எப்படி?", "How will your day go?"],
      text: [["கிரகப் பெயர்ச்சிப்படி உங்கள் ராசிக்கான", "பலன்களை இப்போதே படியுங்கள்."], ["See what the planets’ transits mean", "for your rasi, right now."]], cta: ["இன்றைய பலன் பாருங்கள்", "See today’s reading"] },
  ];
  const MONTHS = [["ஜனவரி", "பிப்ரவரி", "மார்ச்", "ஏப்ரல்", "மே", "ஜூன்", "ஜூலை", "ஆகஸ்ட்", "செப்டம்பர்", "அக்டோபர்", "நவம்பர்", "டிசம்பர்"],
    ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]];

  /* Today's panchangam panel, from /api/card (sunrise-based, with end times). */
  const ICON = {
    sun: '<circle cx="20" cy="20" r="7.5" fill="#FBD084"/><path d="M32.5 20H37.5M28.8 28.8L32.4 32.4M20 32.5V37.5M11.2 28.8L7.6 32.4M7.5 20H2.5M11.2 11.2L7.6 7.6M20 7.5V2.5M28.8 11.2L32.4 7.6"/>',
    rise: '<path d="M6 30H34M11 30a9 9 0 0 1 18 0" fill="#FBD084"/><path d="M20 6v8M15.5 10.5L20 6l4.5 4.5M6 22l3 1.5M34 22l-3 1.5"/>',
    set: '<path d="M6 30H34M11 30a9 9 0 0 1 18 0" fill="#F6B07A"/><path d="M20 15V7M15.5 10.5L20 15l4.5-4.5M6 22l3 1.5M34 22l-3 1.5"/>',
    moon: '<path d="M32.5 25.5A14 14 0 1 1 17 6.5A11.5 11.5 0 0 0 32.5 25.5z" fill="#FBD9A0"/>',
    star: '<path d="M20 3Q21.5 18.5 37 20Q21.5 21.5 20 37Q18.5 21.5 3 20Q18.5 18.5 20 3z" fill="#FDE3C4"/>',
    clock: '<circle cx="20" cy="20" r="15" fill="#E6F4D6"/><path d="M20 11v9l6 4"/>',
    glass: '<path d="M10 7C10 15 16 17 18.5 20C16 23 10 25 10 33H30C30 25 24 23 21.5 20C24 17 30 15 30 7z" fill="#FFF3DC"/><path d="M7 6H33M7 34H33" stroke-width="3.5"/>',
  };
  const ico = k => `<svg viewBox="0 0 40 40" aria-hidden="true">${ICON[k]}</svg>`;
  const part = (h, en) => en ? (h < 12 ? "am" : "pm") : h < 4 ? "இரவு" : h < 12 ? "காலை" : h < 16 ? "பிற்பகல்" : h < 19 ? "மாலை" : "இரவு";
  const hm = (h, m) => `${h % 12 || 12}:${String(m).padStart(2, "0")}`;
  function clock(iso, en) {                     // "2026-12-24T18:06+05:30" -> "மாலை 6:06" / "6:06 pm"
    const h = +iso.slice(11, 13), m = +iso.slice(14, 16);
    return en ? `${hm(h, m)} ${part(h, true)}` : `${part(h)} ${hm(h, m)}`;
  }
  function span(a, b, en) {                     // two "HH:MM" -> "பிற்பகல் 1:30 – 3:00" / "1:30 – 3:00 pm"
    const [h1, m1] = a.split(":").map(Number), [h2, m2] = b.split(":").map(Number);
    return en ? `${hm(h1, m1)} – ${hm(h2, m2)} ${part(h2, true)}` : `<i>${part(h1)}</i> ${hm(h1, m1)} – ${hm(h2, m2)}`;
  }
  const DAY_TA = { Sunday: "ஞாயிற்றுக்கிழமை", Monday: "திங்கட்கிழமை", Tuesday: "செவ்வாய்க்கிழமை", Wednesday: "புதன்கிழமை",
    Thursday: "வியாழக்கிழமை", Friday: "வெள்ளிக்கிழமை", Saturday: "சனிக்கிழமை" };
  function today() {
    const box = document.getElementById("av-day"), c = state.today;
    if (!box) return;
    const en = lang === "en", L = (ta, e) => (en ? e : ta);
    if (!c && box.querySelector(".pj-top")) return;   // the server already wrote today's panchangam; keep it until ours comes
    if (!c) { box.innerHTML = `<p class="pj-wait">${L("சற்றுப் பொறுங்கள்…", "Loading…")}</p>`; return; }
    const y = +c.date.slice(0, 4), m = +c.date.slice(5, 7) - 1, d = +c.date.slice(8);
    const iso = s => s.slice(11, 16), rng = r => span(...r.split("-"), en);
    // after a tithi or star ends (often in the evening), show the one running now
    const passed = x => x.ends && x.next && Date.now() >= Date.parse(x.ends);
    const live = x => passed(x) ? { ...x.next, ends: x.next_ends, next: null } : x;
    // an end time after today: say "tomorrow"
    const at = (iso, en) => (iso.slice(0, 10) > c.date ? L("நாளை ", "tomorrow ") : "") + clock(iso, en);
    const till = (x, name) => !x.ends ? "" : x.next
      ? L(`${at(x.ends)} வரை, பிறகு ${name(x.next)}`, `till ${at(x.ends, true)}, then ${name(x.next)}`)
      : L(`${at(x.ends)} வரை`, `till ${at(x.ends, true)}`);
    const tName = t => L(t.name_ta, t.name), sName = s => L(s.name_ta, s.name);
    const tithi = live(c.tithi), star = live(c.star);
    const good = (c.nalla_neram || []).map(w => `<b>${span(iso(w.start), iso(w.end), en)}</b>`).join("") || "<b>—</b>";
    const bad = [["ராகு காலம்", "Rahu kalam", c.rahu], ["எமகண்டம்", "Yamagandam", c.ema], ["குளிகை", "Kuligai", c.kuligai]]
      .filter(x => x[2]).map(([ta, e, r]) => `<div><span class="pj-ic glass">${ico("glass")}</span><small>${L(ta, e)}</small><b>${rng(r)}</b></div>`).join("");
    const item = (k, label, name, more) => `<div class="pj-item"><span class="pj-ic ${k}">${ico(k)}</span>
        <div><small>${label}</small><b>${name}</b>${more ? `<em>${more}</em>` : ""}</div></div>`;
    box.innerHTML = `
      <div class="pj-top">
        <div class="pj-badge" aria-hidden="true"><b>${c.tamil.day}</b><span>${L(c.tamil.month, c.tamil.month_en)}</span></div>
        <div class="pj-date"><b>${L(DAY_TA[c.vara.name] || c.vara.name_ta, c.vara.name)}</b>
          <span>${d} ${MONTHS[en ? 1 : 0][m]} ${y}</span></div>
        <div class="pj-sun">
          <span>${ico("rise")}<small>${L("சூரிய உதயம்", "Sunrise")}</small><b>${clock(c.sunrise, en)}</b></span>
          <span>${ico("set")}<small>${L("சூரிய அஸ்தமனம்", "Sunset")}</small><b>${clock(c.sunset, en)}</b></span>
        </div>
      </div>
      <div class="pj-row pj-two">
        ${item("moon", L("திதி", "Tithi"), tName(tithi), till(tithi, tName))}
        ${item("star", L("நட்சத்திரம்", "Star"), sName(star), till(star, sName))}
      </div>
      <div class="pj-row pj-good"><span class="pj-ic clock">${ico("clock")}</span><small>${L("நல்ல நேரம்", "Good time")}</small><p>${good}</p></div>
      <div class="pj-row pj-bad">${bad}</div>`;
  }

  function links() {
    const L = { home: pathOf("home"), marriage: pathOf("match"), horoscope: pathOf((typeof current !== "undefined" && current) ? "kundli" : "start"),
      rasi: pathOf("rasi"), calendar: pathOf("calendar"), palan: pathOf("palan"), panchangam: pathOf("panchangam") };
    all("[data-link]").forEach(a => { a.href = L[a.dataset.link]; });
    return L;
  }

  function draw() {
    const n = lang === "en" ? 1 : 0, s = SLIDES[state.i], L = links();
    document.documentElement.lang = lang;
    const rasis = document.querySelector("#home .ny-rasis, .ny-band[href='/rasi-palan-2027'] .ny-rasis");
    if (rasis && !rasis.firstChild) rasis.append(...RASI_ICONS.map((_, i) => rasiIcon(i, 30)));
    all("[data-t]").forEach(e => { const t = TEXT[e.dataset.t]; if (t) e.textContent = t[n]; });
    all("[data-u]").forEach(e => { e.textContent = TEXT[e.dataset.u][1 - n]; });
    all("[data-label]").forEach(e => e.setAttribute("aria-label", TEXT[e.dataset.label][n]));
    today();
    all("[data-lang]").forEach(b => b.setAttribute("aria-pressed", String(b.dataset.lang === lang)));
    document.getElementById("av-title").textContent = s.title[n];
    document.getElementById("av-sub").textContent = s.sub[n];
    const p = document.getElementById("av-text");
    p.textContent = "";
    p.append(s.text[n][0] + " ", document.createElement("br"), s.text[n][1]);
    const c = document.getElementById("av-cta");
    c.href = L[s.link];
    c.firstElementChild.textContent = s.cta[n];
    all(".av-art").forEach((e, i) => e.classList.toggle("is-on", i === state.i));
    all(".av-tile").forEach((e, i) => e.classList.toggle("is-on", i === state.i));
    all(".av-dots button").forEach((e, i) => e.setAttribute("aria-current", String(i === state.i)));
  }

  const show = k => { state.i = (k + SLIDES.length) % SLIDES.length; draw(); };
  const stop = () => { clearInterval(state.timer); state.timer = 0; };
  const reduce = matchMedia("(prefers-reduced-motion: reduce)");
  const onHome = () => (here().slice(1).split("/")[0] || "home") === "home";
  function play() {
    stop();
    if (!reduce.matches && !document.hidden && onHome()) state.timer = setInterval(() => show(state.i + 1), SECONDS_PER_SLIDE * 1000);
  }

  /* left and right arrows */
  document.querySelector(".av-arrowbtn.prev").addEventListener("click", () => { show(state.i - 1); play(); });
  document.querySelector(".av-arrowbtn.next").addEventListener("click", () => { show(state.i + 1); play(); });

  /* dots */
  all(".av-dots button").forEach((b, i) => b.addEventListener("click", () => { show(i); play(); }));

  /* the "பொருத்தம்" menu: opens on click, and when the pointer rests on it */
  const drop = document.querySelector(".av-drop"), btn = drop.querySelector("button"), menu = drop.querySelector(".av-menu");
  const open = v => { menu.hidden = !v; btn.setAttribute("aria-expanded", String(v)); };
  btn.addEventListener("click", () => open(menu.hidden));
  let shut = 0;                                   // close a moment after the pointer leaves, so a small slip doesn't close it
  drop.addEventListener("mouseenter", () => { clearTimeout(shut); if (matchMedia("(hover:hover)").matches) open(true); });
  drop.addEventListener("mouseleave", () => { if (matchMedia("(hover:hover)").matches) shut = setTimeout(() => open(false), 350); });
  menu.addEventListener("click", () => open(false));
  document.addEventListener("click", e => { if (!e.target.closest(".av-drop")) open(false); });
  document.addEventListener("keydown", e => { if (e.key === "Escape" && !menu.hidden) { open(false); btn.focus(); } });

  /* the carousel pauses while someone points at it or tabs into it */
  const hero = document.querySelector(".av-hero");
  hero.addEventListener("mouseenter", stop);
  hero.addEventListener("mouseleave", play);
  hero.addEventListener("focusin", stop);
  hero.addEventListener("focusout", play);
  document.addEventListener("visibilitychange", () => (document.hidden ? stop() : play()));
  addEventListener("hashchange", () => { draw(); play(); });
  document.querySelectorAll("[data-lang]").forEach(b => b.addEventListener("click", draw));

  /* the Rasi Palan slide: a gold wheel of the 12 rasi signs, drawn over the plain banner */
  (function wheel() {
    const box = document.getElementById("av-wheel");
    if (!box || typeof rasiIcon !== "function") return;
    const cx = 1990, cy = 320, R = 236, r = 182;           // centre ~69% across: inside what phones show (50%-86%)
    const ticks = [...Array(12)].map((_, i) => {
      const a = (i * 30 - 90 + 15) * Math.PI / 180;
      return `<path d="M${(cx + 132 * Math.cos(a)).toFixed(1)} ${(cy + 132 * Math.sin(a)).toFixed(1)}L${(cx + R * Math.cos(a)).toFixed(1)} ${(cy + R * Math.sin(a)).toFixed(1)}"/>`;
    }).join("");
    const signs = [...Array(12)].map((_, i) => {
      const a = (i * 30 - 90) * Math.PI / 180, x = cx + r * Math.cos(a), y = cy + r * Math.sin(a), ic = rasiIcon(i, 56);
      ic.setAttribute("x", (x - 28).toFixed(1)); ic.setAttribute("y", (y - 28).toFixed(1));
      return `<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="40" class="zw-dot"/>${ic.outerHTML}`;
    }).join("");
    box.innerHTML = `<defs><radialGradient id="zwglow"><stop offset="0" stop-color="#FFF7DF" stop-opacity=".95"/><stop offset=".7" stop-color="#FFE3A8" stop-opacity=".55"/><stop offset="1" stop-color="#FFE3A8" stop-opacity="0"/></radialGradient></defs>
      <circle cx="${cx}" cy="${cy}" r="${R + 70}" fill="url(#zwglow)"/>
      <g class="zw-line"><circle cx="${cx}" cy="${cy}" r="${R}"/><circle cx="${cx}" cy="${cy}" r="${R - 10}" class="thin"/><circle cx="${cx}" cy="${cy}" r="132"/>${ticks}</g>
      ${signs}
      <circle cx="${cx}" cy="${cy}" r="112" class="zw-core"/>
      <path class="zw-moon" d="M${cx + 18} ${cy - 58}A62 62 0 1 0 ${cx + 52} ${cy + 26}A50 50 0 0 1 ${cx + 18} ${cy - 58}Z"/>
      <g class="zw-star"><path d="M${cx + 46} ${cy - 46}l6 14 14 6-14 6-6 14-6-14-14-6 14-6z"/><path d="M${cx + 64} ${cy + 2}l3 7 7 3-7 3-3 7-3-7-7-3 7-3z"/></g>`;
  })();

  /* "Future Forecast" slide: a month-by-month card like the Future Forecast page (a picture only, not anyone's reading) */
  (() => {
    const box = document.getElementById("av-good");
    if (!box) return;
    const cx = 1990, x0 = 1722, w = 536, top = 112, C = { g: "#1E6B47", m: "#E2A93A", l: "#B8423A" };
    const ROWS = [
      ["gggmmglllmgg", `<path d="M-16 -8H16V14H-16Z M-6 -8V-14H6V-8 M-16 2H16"/>`],                       // career: a briefcase
      ["mggglmmggggm", `<circle r="15"/><path d="M-6 -7H7M-6 -1H7M-1 -7C6 -7 6 3 -1 3H-6L5 11"/>`],          // money: a coin with ₹
      ["lmmggggmmlgg", `<circle cx="-6" cy="3" r="10"/><circle cx="7" cy="3" r="10"/><path d="M-6 -11L-3 -15H3L6 -11"/>`],   // marriage: rings
    ];
    const bars = (pat, y) => [...pat].map((k, i) => `<rect x="${x0 + 104 + i * 34}" y="${y - 24}" width="26" height="48" rx="8" fill="${C[k]}"/>`).join("");
    const rays = [...Array(16)].map((_, i) => { const a = i * Math.PI / 8; return `<path d="M${(cx + 210 + 70 * Math.cos(a)).toFixed(1)} ${(top + 14 + 70 * Math.sin(a)).toFixed(1)}L${(cx + 210 + 96 * Math.cos(a)).toFixed(1)} ${(top + 14 + 96 * Math.sin(a)).toFixed(1)}"/>`; }).join("");
    box.innerHTML = `<defs><radialGradient id="gtglow"><stop offset="0" stop-color="#FFF7DF" stop-opacity=".95"/><stop offset=".7" stop-color="#FFE3A8" stop-opacity=".5"/><stop offset="1" stop-color="#FFE3A8" stop-opacity="0"/></radialGradient></defs>
      <circle cx="${cx}" cy="320" r="330" fill="url(#gtglow)"/>
      <g class="gt-sun"><circle cx="${cx + 210}" cy="${top + 14}" r="56"/><g class="gt-rays">${rays}</g></g>
      <rect class="gt-card" x="${x0}" y="${top}" width="${w}" height="420" rx="30"/>
      <path class="gt-head" d="M${x0} ${top + 30}A30 30 0 0 1 ${x0 + 30} ${top}H${x0 + w - 30}A30 30 0 0 1 ${x0 + w} ${top + 30}V${top + 74}H${x0}Z"/>
      ${[0, 1, 2].map(i => `<circle class="gt-pin" cx="${x0 + 150 + i * 118}" cy="${top + 37}" r="9"/>`).join("")}
      ${ROWS.map(([pat, icon], i) => { const y = top + 140 + i * 100; return `<circle class="gt-ic" cx="${x0 + 56}" cy="${y}" r="30"/><g class="gt-glyph" transform="translate(${x0 + 56} ${y})">${icon}</g>${bars(pat, y)}`; }).join("")}`;
  })();

  window.renderHome = draw;
  draw();
  play();
  const loadToday = () => getJson("/api/card").then(d => { state.today = d; today(); }).catch(() => {});
  loadToday();
  // keep the panel current while the page stays open: new tithi or star, and a new day after midnight
  setInterval(() => {
    const c = state.today;
    if (!c) return;
    const ist = new Date(Date.now() + 330 * 60000).toISOString().slice(0, 10);
    if (ist !== c.date) loadToday(); else today();
  }, 60000);
  const share = document.getElementById("home-share");
  if (share && typeof PalanCard !== "undefined") PalanCard.mount(share);
})();
