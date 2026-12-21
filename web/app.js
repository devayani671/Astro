"use strict";

const $ = id => document.getElementById(id);
const SIGNS = ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo", "Libra",
  "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"];
const SHORT = { Sun: "Su", Moon: "Mo", Mars: "Ma", Mercury: "Me", Jupiter: "Ju",
  Venus: "Ve", Saturn: "Sa", Rahu: "Ra", Ketu: "Ke" };
const SHORT_TA = { Sun: "சூ", Moon: "சந்", Mars: "செ", Mercury: "பு", Jupiter: "குரு",
  Venus: "சுக்", Saturn: "சனி", Rahu: "ரா", Ketu: "கே" };
// South Indian chart, row by row: signs stay fixed, Pisces top left, clockwise.
const CELLS = [11, 0, 1, 2, 10, 3, 9, 4, 8, 7, 6, 5];
const FACT_LABELS = {
  en: { lagna: "Lagna", d9_lagna: "Navamsa lagna", moon_sign: "Moon sign", moon_nakshatra: "Nakshatra" },
  ta: { lagna: "லக்னம்", d9_lagna: "நவாம்ச லக்னம்", moon_sign: "ராசி", moon_nakshatra: "நட்சத்திரம்" },
};
const MONTHS = {
  en: "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(" "),
  ta: ["ஜனவரி", "பிப்ரவரி", "மார்ச்", "ஏப்ரல்", "மே", "ஜூன்", "ஜூலை", "ஆகஸ்ட்",
    "செப்டம்பர்", "அக்டோபர்", "நவம்பர்", "டிசம்பர்"],
};
const MONTHS_SHORT_TA = ["ஜன", "பிப்", "மார்", "ஏப்", "மே", "ஜூன்", "ஜூலை", "ஆக", "செப்", "அக்", "நவ", "டிச"];
const FIRST_QUESTIONS = {
  ta: ["என் லக்னம் என்ன?", "என் ராசி என்ன?", "எந்த தசை நடக்கிறது?", "தசை என்றால் என்ன?"],
  en: ["What is my lagna?", "What is my Moon sign?", "What period am I in?", "What is a dasha?"],
};

let lang = "ta";      // language of the readings and the chat
let tamil = true;     // planet and sign names in Tamil
let tamilNames = {};
let place = null;     // the place picked from the list
let current = null;   // { chart, name, place, request }

/* ---------- small helpers ---------- */

// Builds an element. Text always goes in as text, never as HTML.
function el(tag, props = {}, ...children) {
  const node = document.createElement(tag);
  for (const [key, value] of Object.entries(props)) {
    if (key in node) node[key] = value; else node.setAttribute(key, value);
  }
  node.append(...children.filter(c => c !== null && c !== undefined));
  return node;
}
// The server marks a few words as <b>…</b>. They become bold text, never HTML.
function rich(text) {
  return text.split(/(<b>.*?<\/b>)/).filter(Boolean).map(part =>
    part.startsWith("<b>") ? el("b", {}, part.slice(3, -4)) : part);
}
const T = (ta, en) => (lang === "ta" ? ta : en);
const both = (ta, en) => `${ta} · ${en}`;
const named = name => (tamil && tamilNames[name]) || name;
const plainText = () => (lang === "ta" ? current.chart.plain_ta : current.chart.plain);
const orList = new Intl.ListFormat("en", { type: "disjunction" });
// "Libra, Scorpio, or Sagittarius": signs in zodiac order, not alphabetical.
const sortedSigns = options => [...options]
  .sort((a, b) => SIGNS.indexOf(a) - SIGNS.indexOf(b)).map(named);
const anyOf = options => lang === "ta" ? sortedSigns(options).join(" / ")
  : orList.format(sortedSigns(options));
const day = iso => `${+iso.slice(8, 10)} ${MONTHS[lang][+iso.slice(5, 7) - 1]} ${iso.slice(0, 4)}`;
const month = iso => lang === "ta"
  ? `${MONTHS_SHORT_TA[+iso.slice(5, 7) - 1]} ${iso.slice(0, 4)}`
  : day(iso).replace(/^\d+ /, "");
function clock(iso) {
  const h = +iso.slice(11, 13), m = iso.slice(14, 16);
  if (lang === "ta") {
    const part = h < 12 ? "காலை" : h < 16 ? "மதியம்" : h < 19 ? "மாலை" : "இரவு";
    return `${part} ${h % 12 || 12}:${m}`;
  }
  return `${h % 12 || 12}:${m} ${h < 12 ? "AM" : "PM"}`;
}
function degrees(value) {
  const minutes = Math.floor(value * 60);
  return `${Math.floor(minutes / 60)}°${String(minutes % 60).padStart(2, "0")}′`;
}
const isNow = p => {
  const now = Date.now();
  return Date.parse(p.start) <= now && now < Date.parse(p.end);
};

async function getJson(url, options) {
  let response;
  try {
    response = await fetch(url, options);
  } catch {
    throw new Error(both("சர்வரை அடைய முடியவில்லை. அது இயங்குகிறதா என்று பார்த்து மீண்டும் முயலுங்கள்.",
      "Can't reach the server. Check that it is running, then try again."));
  }
  const body = await response.json().catch(() => null);
  if (!response.ok) {
    throw new Error(typeof body?.detail === "string" ? body.detail
      : response.status === 422 ? both("பிறந்த விவரங்களில் ஏதோ தவறு உள்ளது. சரிபார்த்து மீண்டும் முயலுங்கள்.",
        "Something in the birth details isn't right. Check them and try again.")
      : both("சர்வரில் சிக்கல். சிறிது நேரம் கழித்து முயலுங்கள்.", "The server had a problem. Try again in a moment."));
  }
  return body;
}

/* ---------- moving between screens ---------- */

function showView() {
  const views = [...document.querySelectorAll(".view")];
  const asked = location.hash.slice(1).split("/")[0];
  const id = views.some(v => v.id === asked) ? asked : "home";
  views.forEach(v => { v.hidden = v.id !== id; });
  document.querySelectorAll("nav a").forEach(a => {
    if (a.hash === `#${id === "start" ? "kundli" : id}`) a.setAttribute("aria-current", "page");
    else a.removeAttribute("aria-current");
  });
  $("go-kundli").href = current ? "#kundli" : "#start";
  showSection();
  scrollTo(0, 0);
}

/* ---------- place search ---------- */

let matches = [], active = -1, searchTimer, searchNumber = 0;

function closePlaces() {
  $("place-list").hidden = true;
  $("place").setAttribute("aria-expanded", "false");
  $("place").removeAttribute("aria-activedescendant");
  active = -1;
}

function choosePlace(choice) {
  place = choice;
  $("place").value = choice.name;
  $("place").removeAttribute("aria-invalid");
  const { latitude: lat, longitude: lon } = choice;
  $("place-note").textContent = `${choice.name}, ${choice.region} · ` +
    `${Math.abs(lat).toFixed(2)}°${lat < 0 ? "S" : "N"}, ` +
    `${Math.abs(lon).toFixed(2)}°${lon < 0 ? "W" : "E"} · ${choice.timezone}`;
  closePlaces();
}

function highlight(index) {
  active = index;
  [...$("place-list").children].forEach((li, i) => {
    li.setAttribute("aria-selected", String(i === index));
    if (i === index) li.scrollIntoView({ block: "nearest" });
  });
  $("place").setAttribute("aria-activedescendant", `place-${index}`);
}

async function searchPlaces() {
  const query = $("place").value.trim(), mine = ++searchNumber;
  if (query.length < 2) return closePlaces();
  let found;
  try {
    found = await getJson(`/api/places?q=${encodeURIComponent(query)}`);
  } catch (error) {
    $("place-note").textContent = error.message;
    return;
  }
  if (mine !== searchNumber || place) return;   // a newer search or a choice won
  matches = found;
  closePlaces();
  $("place-note").textContent = matches.length ? ""
    : both("பொருத்தம் இல்லை. வேறு எழுத்துக்கூட்டலை அல்லது அருகிலுள்ள பெரிய ஊரை முயலுங்கள்.",
      "No match. Try another spelling, or the nearest larger town.");
  $("place-list").replaceChildren(...matches.map((m, i) => {
    const item = el("li", { id: `place-${i}`, role: "option", "aria-selected": "false" },
      m.name, el("small", {}, m.region));
    item.addEventListener("click", () => choosePlace(m));
    return item;
  }));
  $("place-list").hidden = !matches.length;
  $("place").setAttribute("aria-expanded", String(matches.length > 0));
}

// Keeps the focus in the input, so a click lands before blur closes the list.
$("place-list").addEventListener("mousedown", e => e.preventDefault());
$("place").addEventListener("blur", closePlaces);
$("place").addEventListener("input", () => {
  place = null;
  $("place-note").textContent = "";
  clearTimeout(searchTimer);
  searchTimer = setTimeout(searchPlaces, 150);
});
$("place").addEventListener("keydown", e => {
  if ($("place-list").hidden) return;
  const last = matches.length - 1;
  if (e.key === "ArrowDown") highlight(active >= last ? 0 : active + 1);
  else if (e.key === "ArrowUp") highlight(active <= 0 ? last : active - 1);
  else if (e.key === "Enter") choosePlace(matches[Math.max(active, 0)]);
  else if (e.key === "Escape") closePlaces();
  else return;
  e.preventDefault();
});

/* ---------- birth form ---------- */

const certainty = () => document.querySelector("[name=certainty]:checked").value;

function syncCertainty() {
  const unknown = certainty() === "unknown";
  $("time").disabled = unknown;
  if (unknown) $("time").removeAttribute("aria-invalid");
  $("unsure-note").hidden = !unknown;
}
document.querySelectorAll("[name=certainty]").forEach(radio =>
  radio.addEventListener("change", syncCertainty));

$("birth-form").addEventListener("submit", async e => {
  e.preventDefault();
  const checks = [
    ["date", $("date").value, both("பிறந்த தேதியை முழுமையாக உள்ளிடுங்கள்.", "Enter a complete date of birth.")],
    ["time", $("time").value || certainty() === "unknown",
      both("பிறந்த நேரத்தை உள்ளிடுங்கள், அல்லது 'தெரியாது' என்பதைத் தேர்ந்தெடுங்கள்.",
        "Enter the time of birth, or choose Not sure.")],
    ["place", place, both("பட்டியலிலிருந்து பிறந்த ஊரைத் தேர்ந்தெடுங்கள்.", "Choose the place of birth from the list.")],
  ];
  for (const [id, ok] of checks) {
    if (ok) $(id).removeAttribute("aria-invalid");
    else $(id).setAttribute("aria-invalid", "true");
  }
  const problem = checks.find(([, ok]) => !ok);
  $("form-error").textContent = problem ? problem[2] : "";
  if (problem) return $(problem[0]).focus();

  const chosen = place, name = $("name").value.trim();   // the name stays in the browser
  const request = {
    date: $("date").value, time: $("time").value || null, certainty: certainty(),
    latitude: chosen.latitude, longitude: chosen.longitude, timezone: chosen.timezone,
  };
  $("submit").disabled = true;
  try {
    const chart = await getJson("/api/chart", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(request),
    });
    current = { chart, name, place: chosen, request };
    resetChat();
    render();
    location.hash = "kundli";
  } catch (error) {
    $("form-error").textContent = error.message;
  } finally {
    $("submit").disabled = false;
  }
});

/* ---------- chat ---------- */

function say(who, text) {
  const bubble = el("div", { className: `msg ${who}` },
    ...text.split("\n").map(line => el("p", {}, line)));
  $("chat-log").append(bubble);
  $("chat-log").scrollTop = $("chat-log").scrollHeight;
  return bubble;
}

function showChips(questions) {
  $("chat-chips").replaceChildren(...questions.map(q =>
    el("button", { type: "button", className: "chip", onclick: () => ask(q) }, q)));
}

function resetChat() {
  $("chat-log").replaceChildren();
  showChips(FIRST_QUESTIONS[lang]);
}

async function ask(question) {
  question = question.trim();
  if (!question || !current) return;
  say("user", question);
  $("chat-input").value = "";
  $("chat-send").disabled = true;
  try {
    const reply = await getJson("/api/ask", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ ...current.request, question, lang }),
    });
    const bubble = say("bot", reply.answer);
    if (reply.why) bubble.append(el("p", { className: "note" }, `${T("அடிப்படை", "Based on")}: ${reply.why}`));
    showChips(reply.suggestions);
  } catch (error) {
    say("bot", error.message);
  } finally {
    $("chat-send").disabled = false;
    $("chat-log").scrollTop = $("chat-log").scrollHeight;
  }
}

$("chat-form").addEventListener("submit", e => {
  e.preventDefault();
  ask($("chat-input").value);
});

/* ---------- kundli screen ---------- */

const timeUnknown = () => current.chart.certainty === "unknown";

function grid(key, title) {
  const { chart } = current;
  const moonUnsure = key === "sign" && chart.birth_time.uncertain_facts.moon_sign;
  const cells = CELLS.map(i => {
    const sign = SIGNS[i];
    const isLagna = !timeUnknown() && chart.lagna[key] === sign;
    const inside = Object.keys(chart.planets).filter(p => chart.planets[p][key] === sign)
      .map(p => (tamil ? SHORT_TA : SHORT)[p] + (p === "Moon" && moonUnsure ? "?" : ""));
    const content = el("b");
    if (isLagna) content.append(el("i", {}, tamil ? "லக்" : "Asc"), " ");
    content.append(inside.join(" "));
    return el("div", { className: isLagna ? "cell lagna" : "cell" },
      el("small", {}, named(sign)), content);
  });
  cells.splice(5, 0, el("div", { className: "middle" }, title,
    el("small", {}, T("லஹிரி · முழு ராசி வீடு", "Lahiri · whole sign"))));
  return el("div", { className: "grid" }, ...cells);
}

const needsTime = what => el("div", { className: "needs" }, T(
  `${what.ta} பிறந்த நேரம் தேவை. தோராயமான நேரம் கூட இதைக் காட்ட உதவும்.`,
  `${what.en} a birth time. Even an approximate time lets us show this.`));

function planetTable() {
  const { chart } = current, noTime = timeUnknown();
  const rows = Object.entries(chart.planets);
  if (!noTime) rows.unshift(["Lagna", { ...chart.lagna, house: 1 }]);
  const heads = [T("கிரகம்", "Planet"), T("ராசி", "Sign"), T("பாகை", "Degree"),
    T("நட்சத்திரம்", "Nakshatra"),
    ...(noTime ? [] : [T("வீடு", "House"), T("நவாம்சம் D9", "Navamsa D9"),
      T("தசாம்சம் D10", "Dasamsa D10")]), T("குறிப்புகள்", "Notes")];
  const dignityWord = { own: T("ஆட்சி", "own sign"), exalted: T("உச்சம்", "exalted"),
    moolatrikona: T("மூலத்திரிகோணம்", "moolatrikona"), debilitated: T("நீசம்", "debilitated") };
  const body = rows.map(([name, p]) => {
    // Rahu and Ketu always move backwards, so saying so tells nobody anything.
    const retrograde = p.retrograde && name !== "Rahu" && name !== "Ketu";
    const notes = [p.dignity ? dignityWord[p.dignity] : null,
      retrograde ? T("வக்ரம்", "retrograde") : null].filter(Boolean).join(", ");
    const cells = [named(p.sign), (noTime ? T("சுமார் ", "about ") : "") + degrees(p.degree),
      named(p.nakshatra.name) + (noTime ? "" : ` · ${p.nakshatra.pada}`),
      ...(noTime ? [] : [p.house, named(p.d9_sign), named(p.d10_sign)])];
    return el("tr", {}, el("th", { scope: "row" }, named(name)),
      ...cells.map(c => el("td", {}, String(c))), el("td", { className: "tag" }, notes));
  });
  return el("div", { className: "table" }, el("table", {},
    el("thead", {}, el("tr", {}, ...heads.map(h => el("th", { scope: "col" }, h)))),
    el("tbody", {}, ...body)));
}

const dates = p => el("time", {}, `${day(p.start)} – ${day(p.end)}`);

function dashaList() {
  return el("div", { className: "list" }, ...current.chart.dashas.map(p =>
    el("details", { open: isNow(p) },
      el("summary", {}, named(p.lord),
        isNow(p) ? el("span", { className: "soon" }, T("இப்போது", "Now")) : null, dates(p)),
      ...p.antardashas.map(a => el("div", { className: isNow(a) ? "sub-period now" : "sub-period" },
        named(a.lord), dates(a))))));
}

const heading = (ta, en) => el("h2", {}, T(ta, en),
  lang === "ta" ? el("span", { className: "en" }, ` · ${en}`) : null);

const DOSHAM_PILL = { present: "pill-mixed", reduced: "pill-mixed", none: "pill-strong", unclear: "pill-patience" };

function renderYogas() {
  const { dosham, yogas } = plainText().rules;
  const parts = [heading("யோகம் & தோஷம்", "Yogas & Doshas")];
  parts.push(el("div", { className: "dosh" },
    el("div", { className: "row" }, el("h3", {}, dosham.title),
      el("span", { className: `pill ${DOSHAM_PILL[dosham.status]}` }, dosham.label)),
    el("p", {}, dosham.text),
    el("ul", {}, ...dosham.facts.map(f => el("li", {}, f))),
    ...dosham.reliefs.map(r => el("div", { className: "factor plus" }, el("b", {}, "+"), el("span", {}, r))),
    el("p", { className: "note" }, dosham.note)));
  parts.push(el("div", {}, el("h3", {}, yogas.title), el("p", { className: "note" }, yogas.intro)));
  parts.push(...yogas.items.map(y => el("div", { className: "yoga" }, el("b", {}, y.name),
    el("p", {}, y.meaning), el("p", { className: "note" }, `${T("ஏன்?", "Why?")} ${y.why}`))));
  if (yogas.none) parts.push(el("p", { className: "muted" }, yogas.none));
  if (yogas.skipped) parts.push(el("p", { className: "note" }, yogas.skipped));
  parts.push(el("p", { className: "note" }, yogas.note));
  $("sec-yogas").replaceChildren(...parts);
}

function panchangamCard() {
  const p = plainText().rules.panchangam;
  return el("div", { className: "stack", style: "gap:12px" },
    el("h3", {}, p.title), el("p", { className: "note" }, p.intro),
    p.warning ? el("div", { className: "status" }, p.warning) : null,
    el("div", { className: "panch" }, ...p.items.map(i =>
      el("div", {}, el("small", {}, i.label), el("b", {}, i.value),
        i.note ? el("span", {}, i.note) : null))),
    el("p", { className: "note" }, p.note));
}

function renderSections() {
  renderYogas();
  const { captions } = plainText();
  $("sec-charts").replaceChildren(heading("பிறப்பு கட்டங்கள்", "Birth charts"),
    el("p", { className: "caption" }, captions.charts),
    el("div", { className: "charts" },
      grid("sign", T("ராசி", "Rasi")),
      timeUnknown() ? needsTime({ ta: "நவாம்சக் கட்டத்துக்கு", en: "The Navamsa chart needs" })
        : grid("d9_sign", T("நவாம்சம்", "Navamsa"))));
  $("sec-planets").replaceChildren(heading("கிரக நிலைகள்", "Planet positions"),
    el("p", { className: "caption" }, captions.planets), planetTable());
  $("sec-dasha").replaceChildren(heading("தசை & காலம்", "Dasha & timing"),
    el("p", { className: "caption" }, captions.dasha),
    timeUnknown() ? needsTime({ ta: "தசைக் காலங்களுக்கு", en: "Dasha periods need" }) : dashaList());
}

/* ---------- the profile page: summary strip and six tiles ---------- */

const ICONS = {
  person: "M12 12a4 4 0 1 0 0-8 4 4 0 0 0 0 8zM4 21c0-4.4 3.6-7 8-7s8 2.6 8 7",
  chart: "M4 19V9M10 19V5M16 19v-7M22 19H2",
  planets: "M12 8a4 4 0 1 0 0 8 4 4 0 0 0 0-8zM3 12a9 9 0 0 1 9-9",
  sparkle: "M12 3l1.8 5.2L19 10l-5.2 1.8L12 17l-1.8-5.2L5 10l5.2-1.8z",
  briefcase: "M4 8h16v11H4zM9 8V5h6v3M4 13h16",
  calendar: "M4 6h16v14H4zM4 10h16M8 3v4M16 3v4",
  chat: "M4 5h16v11H9l-5 4z",
  book: "M3 5h7a2 2 0 0 1 2 2v13a2 2 0 0 0-2-2H3zM21 5h-7a2 2 0 0 0-2 2v13a2 2 0 0 1 2-2h7z",
};
const SECTIONS = [
  { key: "overview", n: "01", icon: "person", tint: "#FCE8C0", group: 0, ta: "பிறப்பு விவரம்", en: "Birth overview",
    chips: [["லக்னம்", "Lagna"], ["ராசி", "Rasi"], ["நட்சத்திரம்", "Nakshatra"]] },
  { key: "charts", n: "02", icon: "chart", tint: "#F8DDD6", group: 0, ta: "பிறப்பு கட்டங்கள்", en: "Birth charts",
    chips: [["ராசி கட்டம்", "Rasi chart"], ["நவாம்சம்", "Navamsa"]] },
  { key: "planets", n: "03", icon: "planets", tint: "#DCEFE0", group: 0, ta: "கிரக நிலைகள்", en: "Planet positions",
    chips: [["9 கிரகங்கள்", "9 planets"], ["வீடுகள்", "Houses"]] },
  { key: "yogas", n: "04", icon: "sparkle", tint: "#EBDDF0", group: 1, ta: "யோகம் & தோஷம்", en: "Yogas & Doshas",
    chips: [["பாரம்பரிய அமைப்புகள்", "Traditional combinations"]] },
  { key: "life", n: "05", icon: "briefcase", tint: "#DCE4F5", group: 1, ta: "வாழ்க்கைப் பகுப்பாய்வு", en: "Life analysis",
    chips: [["தொழில்", "Career"], ["திருமணம்", "Marriage"], ["பணம்", "Wealth"]] },
  { key: "dasha", n: "06", icon: "calendar", tint: "#F8DADF", group: 1, ta: "தசை & காலம்", en: "Dasha & timing",
    chips: [["கடந்த", "Past"], ["நடப்பு", "Current"], ["வரும் காலம்", "Future"]] },
];
const GROUPS = [
  { ta: "உங்கள் ஜாதகம்", en: "Your chart", sta: "பிறந்த நேரத்தின் அடிப்படை விவரங்கள்", sen: "The basic facts from your birth time" },
  { ta: "பலன்களும் காலமும்", en: "Results & timing", sta: "வாழ்க்கையில் என்ன, எப்போது என்று அறிய", sen: "To see what happens in life, and when" },
];

function icon(path) {
  const ns = "http://www.w3.org/2000/svg";
  const svg = document.createElementNS(ns, "svg");
  for (const [k, v] of Object.entries({ width: 24, height: 24, viewBox: "0 0 24 24",
    "stroke-width": 1.7, "stroke-linecap": "round", "stroke-linejoin": "round", "aria-hidden": "true" })) {
    svg.setAttribute(k, v);
  }
  const shape = document.createElementNS(ns, "path");
  shape.setAttribute("d", path);
  svg.append(shape);
  return svg;
}

function renderTiles() {
  const facts = [...$("facts").children].map(d => [d.firstChild.textContent, d.lastChild.textContent]);
  const tile = (s, first) => el("a", { className: "tile", href: `#kundli/${s.key}` },
    el("div", { className: "tile-top" },
      el("span", { className: "ico", style: `background:${s.tint}` }, icon(ICONS[s.icon])),
      first ? el("span", { className: "start-here" }, T("தொடங்க இங்கே", "Start here")) : null,
      el("span", { className: "num" }, s.n)),
    el("b", {}, T(s.ta, s.en)), el("span", { className: "en" }, T(s.en, s.ta)),
    el("span", { className: "tile-chips" }, ...s.chips.map(c => el("em", {}, T(c[0], c[1])))));
  $("tiles").replaceChildren(
    el("section", { className: "hub-banner" },
      el("div", {}, el("small", {}, T("உங்கள் ஜாதகம் · Your horoscope", "Your horoscope · உங்கள் ஜாதகம்")),
        el("h2", {}, T("என்ன அறிய விரும்புகிறீர்கள்?", "What would you like to know?"))),
      el("div", { className: "banner-facts" }, ...facts.map(([k, v]) => el("div", {}, el("small", {}, k), el("b", {}, v))))),
    ...GROUPS.map((g, gi) => el("section", { className: "tile-group" },
      el("h3", {}, T(g.ta, g.en), el("span", { className: "en" }, ` · ${T(g.en, g.ta)}`)),
      el("div", { className: "tile-grid" }, ...SECTIONS.filter(s => s.group === gi).map(s => tile(s, s.key === "overview"))))));
}

function renderNow() {
  const life = plainText().life;
  $("now").replaceChildren(heading("இப்போது உங்கள் வாழ்க்கை", "Your life right now"),
    life.available ? el("p", { className: "headline" }, ...rich(life.headline))
      : el("p", { className: "muted" }, life.note),
    life.available ? el("div", { className: "row" }, el("span", { className: "status" }, life.status),
      el("a", { href: "#kundli/life" }, T("முழு பகுப்பாய்வு →", "Full analysis →"))) : null);
}

// Shows the profile page, or one section when the address is #kundli/<section>.
function showSection() {
  const wanted = location.hash.slice(1).split("/")[1];
  const open = Boolean(current) && SECTIONS.some(s => s.key === wanted && !s.off && s.key !== "ask");
  $("hub").hidden = open;
  $("facts").hidden = !open;   // the hub banner already shows these
  $("detail").hidden = !open;
  document.querySelectorAll("#detail > section").forEach(sec => { sec.hidden = sec.id !== `sec-${wanted}`; });
  $("back").textContent = T("← உங்கள் சுயவிவரத்துக்குத் திரும்ப", "← Back to your profile");
}

function ruleTag(f) {
  if (!f.id) return "";
  const draft = f.status !== "approved";
  return el("small", { className: `rule-tag ${draft ? "draft" : "ok"}`,
    title: draft ? T("ஜோதிடர் இன்னும் ஒப்புதல் அளிக்கவில்லை", "Not yet approved by an astrologer")
                 : T("ஜோதிடரால் ஒப்புதல் அளிக்கப்பட்டது", "Approved by an astrologer") },
    `${f.id} · ${draft ? T("வரைவு", "Draft") : T("ஒப்புதல்", "Approved")}`);
}

function factorsBox(area) {
  return el("div", { className: "why" },
    el("div", { className: "title" }, T("ஏன்? ஜாதகக் காரணிகள்", "Why? The chart factors")),
    ...area.factors.map(f => el("div", { className: `factor ${f.mark === "+" ? "plus" : "minus"}` },
      el("b", {}, f.mark), el("span", {}, f.text), ruleTag(f))),
    ...(area.themes && area.themes.length ? [
      el("div", { className: "title theme-title" }, T("இந்தத் துறையின் அடையாளங்கள்", "Themes in this area")),
      ...area.themes.map(f => el("div", { className: "factor theme" },
        el("b", {}, "•"), el("span", {}, f.text), ruleTag(f)))] : []),
    el("p", { className: "note" }, area.rules));
}

function areaHeading(area, big) {
  const sub = lang === "ta" && area.title_en ? el("span", { className: "en" }, big ? ` · ${area.title_en}` : area.title_en) : null;
  return el("div", { className: "row" },
    big ? el("h3", {}, area.title, sub) : el("div", {}, el("h3", {}, area.title), sub),
    el("span", { className: `pill pill-${area.level}` }, area.label));
}

function renderLife() {
  const life = plainText().life;
  const parts = [el("div", {}, el("h2", {}, T("இப்போது உங்கள் வாழ்க்கை", "Your life right now")),
    lang === "ta" ? el("div", { className: "script-sub" }, "Your life right now") : null)];
  if (!life.available) {
    parts.push(el("p", { className: "muted" }, life.note));
  } else {
    parts.push(el("p", { className: "headline" }, ...rich(life.headline)));
    if (lang === "ta") parts.push(el("p", { className: "headline-en" }, current.chart.plain.life.headline));
    parts.push(el("div", { className: "status" }, life.status));
    // The area the running period puts furthest in front is shown in full.
    const lead = life.areas.reduce((best, a) => (a.spotlight > best.spotlight ? a : best), life.areas[0]);
    parts.push(el("div", { className: "feature" }, areaHeading(lead, true),
      el("p", { className: "about" }, lead.about), el("p", {}, lead.text), factorsBox(lead)));
    parts.push(el("div", { className: "areas" }, ...life.areas.filter(a => a !== lead).map(a =>
      el("div", { className: "area" }, areaHeading(a, false), el("p", {}, a.text),
        el("details", {}, el("summary", {}, T("ஏன்? காரணிகளைப் பார்க்க", "Why? Show the factors")),
          factorsBox(a))))));
  }
  $("sec-life").replaceChildren(...parts);
}

function renderPlain() {
  const { sections, placements, glossary, status } = plainText();
  const parts = [heading("பிறப்பு விவரம்", "Birth overview"), el("p", { className: "note" }, status)];
  for (const s of sections) {
    parts.push(el("div", { className: "reading" }, el("h3", {}, s.title),
      el("p", {}, s.text), el("p", { className: "note" }, `${T("அடிப்படை", "Based on")}: ${s.why}`)));
  }
  if (placements.length) {
    parts.push(el("details", {}, el("summary", {}, T("கிரகம் வாரியாக", "Planet by planet")),
      ...placements.map(t => el("p", { className: "placement" }, t))));
  }
  parts.push(panchangamCard());
  $("sec-overview").replaceChildren(...parts);
  $("sec-learn").replaceChildren(heading("ஜோதிடம் கற்க", "Learn astrology"),
    el("p", { className: "caption" }, T("இந்தப் பக்கத்தில் வரும் சொற்களின் பொருள்.", "What the words on these pages mean.")),
    ...glossary.map(g => el("p", { className: "term" }, el("b", {}, g.term), ` ${g.meaning}`)));
}

function renderUncertain() {
  const { certainty: sure, birth_time: { uncertain_facts: facts } } = current.chart;
  const lines = [];
  if (sure === "unknown") {
    lines.push(T("பிறந்த நேரம் தெரியாததால் கிரகங்கள் நண்பகலுக்குக் காட்டப்படுகின்றன. அன்று ராசி மாறிய கிரகம் அடுத்த ராசியில் இருந்திருக்கலாம்.",
      "Birth time not known, so planets are shown for midday. A planet that changed sign that day could be in the neighbouring sign."));
  }
  for (const [fact, options] of Object.entries(facts)) {
    if (sure === "unknown" && fact.includes("lagna")) continue;   // not shown at all
    lines.push(T(`${FACT_LABELS.ta[fact]} ${anyOf(options)} ஆக இருக்கலாம்.`,
      `${FACT_LABELS.en[fact]} could be ${anyOf(options)}.`));
  }
  if (sure === "approx") {
    if (!lines.length) lines.push(T("± 15 நிமிடத்திலும் லக்னம், ராசி, நட்சத்திரம் மாறாது.",
      "Lagna, Moon sign and nakshatra stay the same across ± 15 minutes."));
    lines.push(T("தசை தேதிகள் சுமார் 3 முதல் 12 வாரங்கள் மாறலாம்.", "Dasha dates could move by roughly 3 to 12 weeks."));
  }
  $("uncertain").hidden = !lines.length;
  $("uncertain").replaceChildren(...lines.map(text => el("p", {}, text)));
}

function renderPeriod() {
  const all = current.chart.dashas.flatMap(p =>
    p.antardashas.map(a => ({ ...a, main: p.lord })));
  const index = all.findIndex(isNow);
  $("period").hidden = timeUnknown() || index < 0;
  if (index < 0) return;
  const label = p => `${named(p.main)} – ${named(p.lord)}`;
  const now = all[index], next = all[index + 1];
  const start = Date.parse(now.start), end = Date.parse(now.end);
  const fill = el("div");
  fill.style.width = `${(Date.now() - start) / (end - start) * 100}%`;
  $("period").replaceChildren(
    el("small", {}, T("தற்போதைய காலம்", "Current period")),
    el("b", {}, label(now)),
    el("span", {}, `${month(now.start)} → ${month(now.end)}` +
      (next ? ` · ${T("அடுத்து", "then")}: ${label(next)}` : "")),
    el("div", { className: "bar" }, fill));
}

function render() {
  $("names").textContent = tamil ? "Planet names: தமிழ்" : "Planet names: English";
  $("no-chart").hidden = Boolean(current);
  $("chart").hidden = !current;
  if (!current) return;

  const { chart, name } = current, noTime = timeUnknown();
  const unsure = chart.birth_time.uncertain_facts;
  const born = chart.birth.local_time;
  const time = noTime ? T("நேரம் தெரியாது", "time not known")
    : (chart.certainty === "approx" ? T("சுமார் ", "about ") : "") + clock(born);
  $("chart-title").textContent = name ? T(`${name} · ஜாதகம்`, `${name}'s kundli`) : T("உங்கள் ஜாதகம்", "Your kundli");
  $("chart-birth").textContent = [day(born), time, current.place.name].join(" · ") +
    (name && lang === "ta" ? ` · ${name}'s kundli` : "");

  const moon = chart.planets.Moon, star = moon.nakshatra;
  const either = (fact, value) => unsure[fact] ? anyOf(unsure[fact]) : value;
  $("facts").replaceChildren(...[
    [T("லக்னம்", "Lagna"), noTime ? T("நேரம் தேவை", "Needs time") : either("lagna", named(chart.lagna.sign))],
    [T("ராசி", "Moon sign"), either("moon_sign", named(moon.sign))],
    [T("நட்சத்திரம்", "Nakshatra"), either("moon_nakshatra", named(star.name) + (noTime ? "" : ` · ${star.pada}`))],
  ].map(([label, value]) => el("div", {}, el("small", {}, label), el("b", {}, value))));

  renderUncertain();
  renderLife();
  renderPlain();
  renderSections();
  renderNow();
  renderTiles();
  renderPeriod();
  showSection();
}

function setLanguage(next) {
  lang = next;
  document.documentElement.lang = next;
  document.querySelectorAll("[data-lang]").forEach(b =>
    b.setAttribute("aria-pressed", String(b.dataset.lang === next)));
  if (current) resetChat();
  render();
  if (typeof renderMatch === "function") renderMatch();
}
document.querySelectorAll("[data-lang]").forEach(b =>
  b.addEventListener("click", () => setLanguage(b.dataset.lang)));

$("names").addEventListener("click", () => {
  tamil = !tamil;
  render();
});

addEventListener("hashchange", showView);
getJson("/api/names").then(names => { tamilNames = names; render(); }).catch(() => {});
syncCertainty();
render();
showView();
