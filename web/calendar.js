"use strict";
/* Future Forecast page (#calendar): month-by-month good / average / difficult periods for the chart on screen.
   Uses helpers from app.js (el, T, both, getJson, named, day, month, ruleTag, lang, current). */

const CAL_AREAS = [
  ["career", "தொழில்", "Career"], ["money", "பணம்", "Money"],
  ["relationships", "திருமணம்", "Marriage"], ["home", "இல்லம்", "Home"],
  ["learning", "கல்வி", "Education"],
];
const CAL_RATING = {
  good: ["நல்ல காலம்", "Good time", "✓"], steady: ["சாதாரண காலம்", "Average", "•"], slow: ["கடினமான காலம்", "Difficult", "↓"],
};
let calMonths = 12;
let calCache = {};          // "request|months" -> calendar
let calPick = { i: 0, area: "career" };

function calendarKey() { return JSON.stringify(current.request) + "|" + calMonths; }

/* One request per chart and length, shared: the page and the quiet early fetch below wait on the same one. */
const calPending = {};
function loadCalendar(key, request, months) {
  if (calCache[key]) return Promise.resolve(calCache[key]);
  if (!calPending[key]) {
    calPending[key] = getJson("/api/calendar", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ ...request, months }),
    }).then(data => (calCache[key] = data.calendar)).finally(() => { delete calPending[key]; });
  }
  return calPending[key];
}

/* Once a chart is made, fetch its forecast quietly, so the Future Forecast page opens at once
   instead of flashing a loading line first. */
function prefetchCalendar() {
  if (!current) return;
  const key = calendarKey(), request = current.request, months = calMonths;
  const start = () => loadCalendar(key, request, months).catch(() => {});
  if (window.requestIdleCallback) requestIdleCallback(start, { timeout: 2000 }); else setTimeout(start, 300);
}

async function showCalendar() {
  const box = $("cal-body");
  if (here().slice(1).split("/")[0] !== "calendar") return;
  if (!current) {
    box.replaceChildren(el("div", { className: "card empty" },
      el("h2", {}, T("முதலில் உங்கள் ஜாதகத்தைக் கணிப்போம்", "Create your kundli first")),
      el("p", { className: "sub" }, T("உங்கள் எதிர்காலப் பலனை உங்கள் ஜாதகத்தை வைத்துத்தான் கணிக்கிறோம்.", "Your forecast is worked out from your own chart.")),
      el("a", { className: "primary", href: pathOf("start") }, T("பிறந்த விவரங்களைக் கொடுங்கள்", "Enter birth details"))));
    return;
  }
  const key = calendarKey();
  if (!calCache[key]) {
    if (box.querySelector(".timeline")) box.classList.add("busy");   // keep the page, just dim it
    else box.replaceChildren(el("p", { className: "note" }, T("உங்கள் எதிர்காலப் பலனைக் கணக்கிடுகிறோம்…", "Calculating…")));
    try {
      await loadCalendar(key, current.request, calMonths);
    } catch (error) {
      box.classList.remove("busy");
      box.replaceChildren(el("p", { className: "note error" }, error.message));
      return;
    }
  }
  box.classList.remove("busy");
  renderCalendar();
}

function renderCalendar() {
  const box = $("cal-body");
  if (!current || !calCache[calendarKey()]) return;
  const cal = calCache[calendarKey()];
  if (!cal.available) {
    box.replaceChildren(el("div", { className: "card empty" },
      el("h2", {}, T("உங்கள் எதிர்காலப் பலனைப் பார்க்க பிறந்த நேரம் தேவை", "Your forecast needs your birth time")),
      el("p", {}, T("தசா காலங்களைச் சொல்ல உங்கள் ஜென்ம நட்சத்திரம் உறுதியாகத் தெரிய வேண்டும். முந்தைய பக்கத்துக்குச் சென்று பிறந்த நேரத்தைக் கொடுங்கள்.",
        "Dasha periods need the Moon's star to be certain. Go back and enter the time of birth.")),
      el("a", { className: "primary", href: pathOf("start") }, T("பிறந்த நேரத்தைக் கொடுங்கள்", "Enter the time"))));
    return;
  }
  const rate = r => CAL_RATING[r];
  const months = el("div", { className: "seg", role: "group" },
    ...[12, 24].map(n => el("button", { type: "button", className: n === calMonths ? "on" : "",
      onclick: e => {
        if (n === calMonths) return;
        e.currentTarget.parentNode.querySelectorAll("button").forEach(b => b.classList.toggle("on", b === e.currentTarget));
        calMonths = n; calPick = { i: 0, area: calPick.area }; showCalendar();
      } },
      T(`${n} மாதங்கள்`, `${n} months`))));
  const legend = el("div", { className: "cal-legend" },
    ...["good", "steady", "slow"].map(r => el("span", { className: `rate ${r}` },
      el("b", {}, rate(r)[2]), T(rate(r)[0], rate(r)[1]))));
  const head = el("tr", {}, el("th", {}, T("மாதம்", "Month")), el("th", {}, T("தசை", "Dasha")),
    ...CAL_AREAS.map(([, ta, en]) => el("th", {}, T(ta, en))));
  const rows = cal.months.map((m, i) => el("tr", { className: i === calPick.i ? "pick" : "", "data-i": i },
    el("th", { scope: "row" }, month(`${m.month}-15`), m.changes.length ? el("small", { title: T("இந்த மாதம் உங்கள் புக்தி மாறுகிறது", "Sub-period changes this month") }, " ↻") : null),
    el("td", { className: "dasha" }, `${named(m.main)} – ${named(m.antar)}`),
    ...CAL_AREAS.map(([key]) => {
      const a = m.areas[key];
      const on = i === calPick.i && key === calPick.area;
      return el("td", {}, el("button", { type: "button", className: `rate ${a.rating}${on ? " on" : ""}`, "data-i": i, "data-area": key,
        "aria-label": `${month(`${m.month}-15`)}, ${key}: ${rate(a.rating)[1]}`,
        onclick: () => calSelect(i, key, false) },
        el("b", {}, rate(a.rating)[2]), T(rate(a.rating)[0], rate(a.rating)[1])));
    })));
  const scroll = box.querySelector(".tl-scroll")?.scrollLeft || 0;
  box.replaceChildren(
    el("div", { className: "cal-bar" }, months),
    calTimeline(cal),
    calDetail(cal),
    el("h3", { className: "cal-grid-title" }, T("எல்லா மாதங்களும் ஒரே பார்வையில்", "All months at a glance"), legend),
    el("div", { className: "cal-wrap" }, el("table", { className: "cal" }, el("thead", {}, head), el("tbody", {}, ...rows))),
    el("p", { className: "note status" }, T(
      `இவை ஜோதிடக் கால விதிகளின்படி கணித்தவை (தொகுப்பு ${cal.library_version}). ஒவ்வொரு மாதத்தையும் அதன் நடு நாளை வைத்துக் கணக்கிட்டிருக்கிறோம்.`,
      `These ratings come from timing rules (set ${cal.library_version}). Each month is worked out for its middle day.`)));
  const strip = box.querySelector(".tl-scroll");
  if (strip) strip.scrollLeft = scroll;
  if (calPick.pop) calPopup(cal);
}

/* ---- choosing a month and area: change only the highlight and the detail card ---- */
function calSelect(i, area, pop) {
  const box = $("cal-body"), cal = calCache[calendarKey()];
  calPick = { i, area };
  if (!cal || !box.querySelector(".cal-detail")) { calPick.pop = pop; renderCalendar(); return; }
  box.querySelector(".tl-pop")?.remove();
  box.querySelectorAll(".tl-bar").forEach(g => g.classList.toggle("on", +g.dataset.i === i && g.dataset.area === area));
  box.querySelectorAll(".cal button.rate").forEach(b => b.classList.toggle("on", +b.dataset.i === i && b.dataset.area === area));
  box.querySelectorAll(".cal tbody tr").forEach(tr => tr.classList.toggle("pick", +tr.dataset.i === i));
  box.querySelector(".cal-detail").replaceWith(calDetail(cal));
  if (pop) calPopup(cal);
}

/* ---- popup beside a tapped bar: what this bar says, in plain words ---- */
const CAL_MEANS = {
  good: ["இந்த மாதம் உங்கள் ஜாதகம் சாதகமாகச் சாய்கிறது. உங்கள் முயற்சிகளுக்குப் பெரும்பாலும் நல்ல ஆதரவு கிடைக்கும்.",
    "Your chart leans favourable this month. Astrology texts read it as a time when efforts get good support."],
  steady: ["பெரிய ஏற்றமும் இல்லை, பெரிய இறக்கமும் இல்லை. வழக்கம்போல் நிதானமாகச் செல்லும் மாதம்.",
    "No big rise, no big fall: an ordinary month that moves at its usual pace."],
  slow: ["இந்த மாதம் கொஞ்சம் கவனம் தேவை. தாமதங்களும் தடைகளும் வரலாம்; பெரிய முடிவுகளை நிதானமாக எடுங்கள்.",
    "This month needs some care. Delays and hurdles are possible; take big decisions slowly."],
};

function calPopup(cal) {
  calPick.pop = false;
  const card = document.querySelector("#cal-body .timeline"), bar = card?.querySelector(".tl-bar.on");
  if (!bar) return;
  const m = cal.months[calPick.i], [, ta, en] = CAL_AREAS.find(a => a[0] === calPick.area);
  const a = m.areas[calPick.area], r = CAL_RATING[a.rating], factors = a.factors[lang];
  const close = () => { pop.remove(); bar.focus(); };
  const pop = el("div", { className: "tl-pop", role: "dialog", "aria-label": `${T(ta, en)} · ${month(`${m.month}-15`)}` },
    el("button", { type: "button", className: "tl-pop-x", "aria-label": T("மூடுங்கள்", "Close"), onclick: close }, "×"),
    el("div", { className: "row" },
      el("h4", {}, `${T(ta, en)} · ${month(`${m.month}-15`)}`),
      el("span", { className: `rate ${a.rating} static` }, el("b", {}, r[2]), T(r[0], r[1]))),
    el("p", {}, T(...CAL_MEANS[a.rating])),
    el("p", { className: "tl-pop-dasha" }, T(`நடக்கும் காலம்: ${named(m.main)} தசை – ${named(m.antar)} புக்தி`,
      `Running period: ${named(m.main)} – ${named(m.antar)}`)),
    factors.length ? el("div", { className: "tl-pop-why" },
      el("b", {}, T("முக்கியக் காரணங்கள்", "Main reasons")),
      ...factors.slice(0, 2).map(f => el("div", { className: `factor ${f.mark === "+" ? "plus" : "minus"}` },
        el("b", {}, f.mark), el("span", {}, f.text)))) : null,
    el("button", { type: "button", className: "tl-pop-more", onclick: () => {
      pop.remove(); document.querySelector("#cal-body .cal-detail")?.scrollIntoView({ behavior: "smooth", block: "start" });
    } }, T("எல்லாக் காரணங்களையும் பாருங்கள் ↓", "See all the reasons ↓")));
  card.append(pop);
  // place it under the bar, kept inside the card
  const c = card.getBoundingClientRect(), b = bar.getBoundingClientRect(), w = pop.offsetWidth;
  const left = Math.min(Math.max(8, b.left - c.left + b.width / 2 - w / 2), c.width - w - 8);
  pop.style.left = `${left}px`;
  pop.style.top = `${b.bottom - c.top + 8}px`;
  pop.querySelector(".tl-pop-x").focus({ preventScroll: true });
  pop.addEventListener("keydown", e => { if (e.key === "Escape") close(); });
  const away = e => { if (!pop.contains(e.target) && !e.target.closest?.(".tl-bar")) { pop.remove(); document.removeEventListener("pointerdown", away); } };
  setTimeout(() => document.addEventListener("pointerdown", away), 0);
}

/* ---- timeline: one lane per area, one bar per month ----
   Bar height is the month's score: up from the zero line is supportive, down is slow.
   Colour repeats the rating, and the direction repeats it again, so colour is never alone. */

const SVGNS = "http://www.w3.org/2000/svg";
function svg(tag, attrs = {}, ...children) {
  const node = document.createElementNS(SVGNS, tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, v);
  node.append(...children.filter(c => c !== null && c !== undefined));
  return node;
}
const TL_COLOUR = { good: "#3F7D3F", steady: "#D9B66B", slow: "#A4161A" };

// The longest run of consecutive good months in one area, or null.
function bestStretch(cal, key, rating = "good") {
  let best = null, start = -1;
  cal.months.forEach((m, i) => {
    const good = m.areas[key].rating === rating;
    if (good && start < 0) start = i;
    if ((!good || i === cal.months.length - 1) && start >= 0) {
      const end = good ? i : i - 1;
      if (!best || end - start > best.end - best.start) best = { start, end };
      start = -1;
    }
  });
  return best;
}

function calTimeline(cal) {
  const n = cal.months.length, left = 96, step = n > 12 ? 28 : 52, bar = n > 12 ? 18 : 30;
  const laneH = 76, half = 30, width = left + n * step + 8, height = CAL_AREAS.length * laneH + 44;
  const top = Math.max(2, ...cal.months.flatMap(m => CAL_AREAS.map(([k]) => Math.abs(m.areas[k].score))));
  const unit = half / top;
  const label = i => month(`${cal.months[i].month}-15`);
  const chart = svg("svg", { viewBox: `0 0 ${width} ${height}`, width, role: "group",
    "aria-label": T("ஒவ்வொரு விஷயத்துக்கும் மாதவாரியான காலவரிசை", "Month-by-month timeline for each area") });

  CAL_AREAS.forEach(([key, ta, en], row) => {
    const mid = row * laneH + 38;
    chart.append(svg("text", { x: 0, y: mid + 5, class: "tl-name" }, T(ta, en)),
      svg("line", { x1: left - 4, x2: left + n * step, y1: mid, y2: mid, class: "tl-zero" }));
    cal.months.forEach((m, i) => {
      const a = m.areas[key], r = CAL_RATING[a.rating];
      const h = Math.max(3, Math.abs(a.score) * unit), x = left + i * step + (step - bar) / 2;
      const y = a.score >= 0 ? mid - h : mid;
      const picked = i === calPick.i && key === calPick.area;
      const g = svg("g", { class: `tl-bar${picked ? " on" : ""}`, tabindex: 0, role: "button", "data-i": i, "data-area": key,
        "aria-label": `${label(i)}, ${T(ta, en)}: ${T(r[0], r[1])}` },
        svg("title", {}, `${label(i)} · ${T(ta, en)}: ${T(r[0], r[1])} (${a.score > 0 ? "+" : ""}${a.score})`),
        svg("rect", { x: left + i * step, y: mid - half - 4, width: step, height: half * 2 + 8, class: "tl-hit" }),
        svg("rect", { x, y, width: bar, height: h, rx: 3, fill: TL_COLOUR[a.rating] }));
      const pick = () => calSelect(i, key, true);
      g.addEventListener("click", pick);
      g.addEventListener("keydown", e => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); pick(); } });
      chart.append(g);
    });
  });
  const axis = CAL_AREAS.length * laneH + 14;
  cal.months.forEach((m, i) => {
    if (n > 12 && i % 2) return;
    const x = left + i * step + step / 2;
    chart.append(svg("text", { x, y: axis, class: "tl-axis", "text-anchor": "middle" }, label(i).split(" ")[0]));
    chart.append(svg("text", { x, y: axis + 14, class: "tl-axis tl-year", "text-anchor": "middle" }, m.month.slice(0, 4)));
    if (m.changes.length) chart.append(svg("line", { x1: left + i * step, x2: left + i * step, y1: 0, y2: axis - 14, class: "tl-change" }));
  });

  const span = run => run.start === run.end ? label(run.start) : `${label(run.start)} – ${label(run.end)}`;
  // one overall rating per month: the average score of all areas, same cut-offs as a single area
  const overall = cal.months.map(m => {
    const avg = CAL_AREAS.reduce((t, [k]) => t + m.areas[k].score, 0) / CAL_AREAS.length;
    return avg >= 2 ? "good" : avg < 0 ? "slow" : "steady";
  });
  // consecutive months with the same overall rating become one period, listed in date order
  const periods = [];
  overall.forEach((r, k) => {
    const last = periods[periods.length - 1];
    if (last && last.rating === r) last.end = k; else periods.push({ rating: r, start: k, end: k });
  });
  const CLS = { good: "yes", steady: "mid", slow: "bad" };
  const best = el("div", { className: "pcards" },
    ...periods.map(x => el("div", { className: `pcard ${CLS[x.rating]}` },
      el("span", {}, T(CAL_RATING[x.rating][0], CAL_RATING[x.rating][1])),
      el("b", {}, span(x)))));
  return el("div", { className: "card timeline" },
    el("h2", {}, T("காலவரிசை", "Timeline"), el("span", { className: "en" }, lang === "ta" ? " · Timeline" : "")),
    el("h3", {}, T(`அடுத்த ${n} மாதங்கள் — எல்லா விஷயங்களும் ஒரே பார்வையில்`, `Next ${n} months: all areas together`)),
    best,
    el("p", { className: "tl-how" }, T("எந்தப் பட்டையைத் தொட்டாலும், அந்த மாதம் ஏன் அப்படி என்று விளக்குவோம். கோட்டுக்கு மேலே இருந்தால் சாதகம், கீழே இருந்தால் சவால்; பட்டை உயரமானால் தாக்கமும் அதிகம்.",
      "Tap any bar to see what it means. Above the line leans good, below leans difficult; a taller bar means a stronger pull.")),
    el("div", { className: "tl-scroll" }, chart),
    el("div", { className: "cal-legend" },
      ...["good", "steady", "slow"].map(r => el("span", { className: `rate ${r} static` }, el("b", {}, CAL_RATING[r][2]), T(CAL_RATING[r][0], CAL_RATING[r][1]))),
      el("span", { className: "tl-key" }, T("┆ புக்தி மாறும் மாதம்", "┆ sub-period changes")))
  );
}

function calDetail(cal) {
  const m = cal.months[calPick.i] || cal.months[0];
  const [, ta, en] = CAL_AREAS.find(a => a[0] === calPick.area);
  const a = m.areas[calPick.area], r = CAL_RATING[a.rating];
  const factors = a.factors[lang], themes = a.themes[lang];
  return el("div", { className: "card cal-detail", "aria-live": "polite" },
    el("div", { className: "row" },
      el("h3", {}, `${T(ta, en)} · ${month(`${m.month}-15`)}`),
      el("span", { className: `rate ${a.rating} static` }, el("b", {}, r[2]), T(r[0], r[1]))),
    el("p", { className: "sub" }, T(`இப்போது உங்களுக்கு: ${named(m.main)} தசை – ${named(m.antar)} புக்தி · குரு ${named(m.transits.Jupiter)}, சனி ${named(m.transits.Saturn)} ராசியில்`,
      `Running period: ${named(m.main)} – ${named(m.antar)} · Jupiter in ${named(m.transits.Jupiter)}, Saturn in ${named(m.transits.Saturn)}`)),
    ...m.changes.map(c => el("p", { className: "note" }, T(
      `${day(c.date)} முதல் உங்களுக்கு ${named(c.antar)} புக்தி தொடங்குகிறது.`,
      `From ${day(c.date)} the sub-period changes to ${named(c.antar)}.`))),
    el("div", { className: "why" },
      el("div", { className: "title" }, T("ஏன் இப்படி? காரணங்கள்", "Why? The reasons")),
      ...(factors.length ? factors.map(f => el("div", { className: `factor ${f.mark === "+" ? "plus" : "minus"}` },
        el("b", {}, f.mark), el("span", {}, f.text), ruleTag(f)))
        : [el("p", {}, T("இந்த மாதம் இந்த விஷயத்துக்கு உங்கள் ஜாதகத்தில் தனியாக எதுவும் தெரியவில்லை.", "Nothing in your chart points either way for this area this month."))]),
      ...(themes.length ? [el("div", { className: "title theme-title" }, T("இப்போது நடக்கும் காலம்", "Running period")),
        ...themes.map(f => el("div", { className: "factor theme" }, el("b", {}, "•"), el("span", {}, f.text), ruleTag(f)))] : [])));
}

window.addEventListener("hashchange", showCalendar);
document.querySelectorAll("[data-lang]").forEach(b => b.addEventListener("click", renderCalendar));
showCalendar();
