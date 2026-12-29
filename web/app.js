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
  ta: ["எனக்கு எப்போது திருமணம் நடக்கும்?", "இப்போது எனக்கு நல்ல காலமா?", "எப்போது குழந்தை பிறக்கும்?", "எனக்கு ஏழரைச் சனி எப்போது?"],
  en: ["When will I get married?", "Is this a good time for me?", "When will I have a child?", "When is my Sade Sati?"],
};

let lang = "ta";      // language of the readings and the chat
let tamil = true;     // planet and sign names in Tamil
let tamilNames = {};
let place = null;     // the place picked from the list
let current = null;   // { chart, name, place, request }

/* ---------- birth details remembered on this device only (localStorage), so nobody types them twice ----------
   One record per person: "me" from the birth form, "bride" and "groom" from marriage matching.
   A record is { name, date, time, certainty, place: { name, region, latitude, longitude, timezone } }. */
const SAVED = "astrojothidam.people";
function savedAll() {
  try { return JSON.parse(localStorage.getItem(SAVED)) || {}; } catch { return {}; }
}
function remembered(key) { return savedAll()[key] || null; }
function remember(key, person) {
  try { localStorage.setItem(SAVED, JSON.stringify({ ...savedAll(), [key]: person })); } catch { /* private mode: just don't remember */ }
  renderFamily();
}
/* People looked up on this device (newest first, at most 8), shown on the birth form so
   switching between family members is one tap. Kept with the rest, in this browser only. */
const FAMILY_MAX = 8;
const samePerson = (a, b) => a.date === b.date && (a.time || "") === (b.time || "") && (a.place?.name || "") === (b.place?.name || "");
function family() {
  const all = savedAll();
  return Array.isArray(all.family) ? all.family : all.me ? [all.me] : [];
}
function rememberFamily(person) {
  remember("family", [person, ...family().filter(p => !samePerson(p, person))].slice(0, FAMILY_MAX));
}
function forgetFamily(person) {
  remember("family", family().filter(p => !samePerson(p, person)));
}
function fillForm(p) {
  $("name").value = p.name || "";
  $("gender").value = p.gender || "";
  $("date").value = p.date;
  $("time").value = p.time || "";
  const pick = document.querySelector(`[name=certainty][value="${p.certainty || "exact"}"]`);
  if (pick) pick.checked = true;
  syncCertainty();
  choosePlace(p.place);
}
function renderFamily() {
  const box = document.getElementById("family");
  if (!box) return;
  const list = family().filter(p => p && p.date && p.place);
  box.hidden = !list.length;
  if (!list.length) return box.replaceChildren();
  box.replaceChildren(el("b", {}, T("சேமித்தவர்கள்", "Saved people")),
    el("div", { className: "fam-list" }, ...list.map(p => el("span", { className: "fam" },
      el("button", { type: "button", className: "fam-open", onclick: () => { fillForm(p); reopening = true; $("birth-form").requestSubmit(); reopening = false; } },
        el("span", {}, p.name || day(p.date)), el("small", {}, p.name ? `${day(p.date)} · ${p.place.name}` : p.place.name)),
      el("button", { type: "button", className: "fam-x", "aria-label": T(`${p.name || day(p.date)}: நீக்குங்கள்`, `Remove ${p.name || day(p.date)}`),
        title: T("நீக்குங்கள்", "Remove"), onclick: () => forgetFamily(p) }, "×")))));
}
// Saved on the server only while the box is ticked. The boxes start ticked; once someone unticks one
// (or deletes the saved details) both stay off on this device.
const SAVE_OFF = "aj.saveoff";
const keepChoice = on => { try { on ? localStorage.removeItem(SAVE_OFF) : localStorage.setItem(SAVE_OFF, "1"); } catch { /* the box still works for this visit */ } };
const saveBoxes = ["save-ok", "m-save-ok"].map(id => document.getElementById(id));
const setSaving = on => { keepChoice(on); saveBoxes.forEach(b => { b.checked = on; }); };
try { if (localStorage.getItem(SAVE_OFF)) setSaving(false); } catch { /* they start ticked */ }
saveBoxes.forEach(b => b.addEventListener("change", () => setSaving(b.checked)));
let reopening = false;        // opening a saved person again must not save them again
function saveDetails(source, people) {
  const ids = window.ajIds ? window.ajIds() : {};
  fetch("/api/details", { method: "POST", headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ ...ids, consent: true, source, people }) }).catch(() => {});
}
const personForServer = (role, name, request, where) => ({ role, name: name || null, date: request.date, time: request.time,
  certainty: request.certainty, place: where.name, region: where.region || null,
  latitude: where.latitude, longitude: where.longitude, timezone: where.timezone });

function forgetHere(...keys) {      // so an emptied form is still empty at the next visit
  const all = savedAll();
  if (!Array.isArray(all.family)) all.family = family();
  for (const k of keys) delete all[k];
  try { localStorage.setItem(SAVED, JSON.stringify(all)); } catch { /* nothing was kept */ }
}
/* "Clear": empties what is typed in the form. What was saved on the server is deleted on the privacy page. */
function clearBirth() {
  const saving = $("save-ok").checked;
  $("birth-form").reset();
  $("save-ok").checked = saving;    // reset() must not tick it again
  place = null;
  $("place-note").textContent = $("form-error").textContent = "";
  $("birth-form").querySelectorAll("[aria-invalid]").forEach(e => e.removeAttribute("aria-invalid"));
  syncCertainty();
  forgetHere("me");
}
/* The button on the privacy page: deletes the saved details here and on the server. */
async function forgetAll() {
  const ids = window.ajIds ? window.ajIds() : {};
  let ok = true;
  if (ids.visitor) ok = await fetch("/api/details/forget", { method: "POST", headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ visitor: ids.visitor }) }).then(r => r.ok, () => false);
  if (!ok) return false;
  clearBirth();
  clearMatch();
  try { localStorage.removeItem(SAVED); } catch { /* nothing to remove */ }
  setSaving(false);
  renderFamily();
  return true;
}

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
const both = (ta, en) => (lang === "ta" ? `${ta} · ${en}` : en);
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
    throw new Error(both("இப்போது எங்கள் சர்வருடன் இணைக்க முடியவில்லை. இணைய இணைப்பைப் பார்த்துவிட்டு மீண்டும் முயன்று பாருங்கள்.",
      "Can't reach the server. Check that it is running, then try again."));
  }
  const body = await response.json().catch(() => null);
  if (!response.ok) {
    throw new Error(response.status === 429
      ? both("சிறிது நேரத்தில் நிறைய கேள்விகள் வந்துவிட்டன. ஒரு நிமிடம் கழித்து மீண்டும் முயன்று பாருங்கள்.",
        "Too many requests in a short time. Wait a minute and try again.")
      : typeof body?.detail === "string" ? body.detail
      : body?.detail && typeof body.detail.en === "string" ? (lang === "ta" ? body.detail.ta : body.detail.en)
      : response.status === 422 ? both("பிறந்த விவரங்களில் ஏதோ தவறு இருக்கிறது. ஒருமுறை சரிபார்த்துவிட்டு மீண்டும் முயன்று பாருங்கள்.",
        "Something in the birth details isn't right. Check them and try again.")
      : both("எங்கள் பக்கம் ஒரு சிறு சிக்கல். சற்று நேரம் கழித்து மீண்டும் முயன்று பாருங்கள்.", "The server had a problem. Try again in a moment."));
  }
  return body;
}

/* ---------- moving between screens ---------- */

/* The server sends one <h1> per address: the other screens' headings arrive as <h2 data-h1>.
   Make them <h1> again when their screen is shown (the text inside is moved, not copied). */
function promoteHeadings(view) {
  view.querySelectorAll("h2[data-h1]").forEach(h => {
    const h1 = document.createElement("h1");
    for (const at of h.attributes) if (at.name !== "data-h1") h1.setAttribute(at.name, at.value);
    h1.append(...h.childNodes);
    h.replaceWith(h1);
  });
}

function showView() {
  const views = [...document.querySelectorAll(".view")];
  const asked = here().slice(1).split("/")[0];
  const id = views.some(v => v.id === asked) ? asked : "home";
  views.forEach(v => { v.hidden = v.id !== id; });
  promoteHeadings(document.getElementById(id));
  const at = pathOf(id === "start" ? "kundli" : id), kundliAt = pathOf("kundli"), startAt = pathOf("start");
  const matches = a => { const h = new URL(a.href, location.href).pathname; return h === at || (at === kundliAt && h === startAt); };
  document.querySelectorAll(".av-nav > a").forEach(a => {
    const on = matches(a);
    a.classList.toggle("is-current", on);
    if (on) a.setAttribute("aria-current", "page"); else a.removeAttribute("aria-current");
  });
  document.querySelector(".av-drop > button")?.classList.toggle("is-current", id === "match" || id === "rasi");
  // phones: the menu is one sideways-scrolling row; bring this page's item into view
  const nav = document.querySelector(".av-nav"), on = nav && nav.querySelector(".is-current");
  if (on && nav.scrollWidth > nav.clientWidth) {
    const n = nav.getBoundingClientRect(), c = on.getBoundingClientRect();
    nav.scrollLeft += c.left - n.left - (n.width - c.width) / 2;
  }
  document.querySelectorAll(".av-menu a").forEach(a => {
    if (matches(a)) a.setAttribute("aria-current", "page"); else a.removeAttribute("aria-current");
  });
  const goKundli = document.getElementById("go-kundli");   // built by home.js
  if (goKundli) goKundli.href = pathOf(current ? "kundli" : "start");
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
    : both("இந்தப் பெயரில் ஊர் கிடைக்கவில்லை. வேறு எழுத்துக்கூட்டலில் அல்லது அருகிலுள்ள பெரிய ஊரின் பெயரில் தேடிப் பாருங்கள்.",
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
  const save = $("save-ok").checked && !reopening;
  const checks = [
    ["date", $("date").value, both("பிறந்த தேதியை முழுமையாகக் கொடுங்கள்.", "Enter a complete date of birth.")],
    ["time", $("time").value || certainty() === "unknown",
      both("பிறந்த நேரத்தைக் கொடுங்கள்; தெரியாவிட்டால் 'தெரியாது' என்பதைத் தொடுங்கள்.",
        "Enter the time of birth, or choose Not sure.")],
    ["place", place, both("கீழே வரும் பட்டியலிலிருந்து பிறந்த ஊரைத் தேர்ந்தெடுங்கள்.", "Choose the place of birth from the list.")],
  ];
  for (const [id, ok] of checks) {
    if (ok) $(id).removeAttribute("aria-invalid");
    else $(id).setAttribute("aria-invalid", "true");
  }
  const problem = checks.find(([, ok]) => !ok);
  $("form-error").textContent = problem ? problem[2] : "";
  if (problem) return $(problem[0]).focus();

  const chosen = place, name = $("name").value.trim();   // the name stays in the browser unless the save box is ticked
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
    window.ajTrack && window.ajTrack("jathagam_done");   // only that a chart was made, never its details
    const gender = $("gender").value || null;
    const person = { name, gender, date: request.date, time: request.time, certainty: request.certainty, place: chosen };
    remember("me", person);
    rememberFamily(person);
    if (save) saveDetails("chart", [{ ...personForServer("self", name, request, chosen), gender }]);
    resetChat();
    render();
    if (window.prefetchCalendar) prefetchCalendar();
    go("kundli");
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

let chatTopic = null;          // what the last answer was about, so follow-ups are understood
const chatAsked = new Set();   // suggestions already asked: new ones take their place

function showChips(questions) {
  const fresh = questions.filter(q => !chatAsked.has(q.toLowerCase())).slice(0, 4);
  $("chat-chips").replaceChildren(...fresh.map(q =>
    el("button", { type: "button", className: "chip", onclick: () => ask(q) }, q)));
}

function resetChat() {
  $("chat-log").replaceChildren();
  $("chat-clear").hidden = true;
  chatTopic = null;
  chatAsked.clear();
  showChips(FIRST_QUESTIONS[lang]);
}

async function ask(question) {
  question = question.trim();
  if (!question || !current) return;
  say("user", question);
  $("chat-clear").hidden = false;
  chatAsked.add(question.toLowerCase());
  $("chat-input").value = "";
  $("chat-send").disabled = true;
  try {
    const reply = await getJson("/api/ask", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ ...current.request, question, lang, context: chatTopic, ...(window.ajIds ? window.ajIds() : {}) }),
    });
    chatTopic = reply.topic || null;
    const bubble = say("bot", reply.answer);
    if (reply.why) bubble.append(el("p", { className: "note" }, `${T("ஜாதகக் கணக்கு —", "Based on:")} ${reply.why}`));
    if (reply.needs_time) bubble.append(el("a", { href: pathOf("start"), className: "chip time-chip" },
      T("பிறந்த நேரத்தைச் சேர்க்கவும் →", "Add your birth time →")));
    rateAnswer(bubble, question);
    showChips(reply.suggestions);
  } catch (error) {
    say("bot", error.message);
  } finally {
    $("chat-send").disabled = false;
    // a long answer is read from its start: the question goes to the top of the box
    const log = $("chat-log"), asked = [...log.querySelectorAll(".msg.user")].pop();
    if (asked) log.scrollTop += asked.getBoundingClientRect().top - log.getBoundingClientRect().top;
  }
}

/* Was this answer useful? A thumbs-down opens a small box to say what was wrong. */
function sendFeedback(item) {
  return window.ajFeedback ? window.ajFeedback(item).then(r => r.ok) : Promise.resolve(false);
}

function feedbackBox(placeholder, onSend) {
  const box = el("textarea", { maxLength: 1000, rows: 2, placeholder });
  const send = el("button", { type: "button", className: "fb-send" }, T("அனுப்புங்கள்", "Send"));
  const wrap = el("div", { className: "fb-box" }, box, send);
  send.onclick = async () => {
    const text = box.value.trim();
    if (!text) { box.focus(); return; }
    send.disabled = true;
    const ok = await onSend(text);
    wrap.replaceChildren(el("p", { className: "note" }, ok
      ? T("நன்றி! உங்கள் கருத்து எங்களுக்கு வந்து சேர்ந்தது.", "Thank you! We got your note.")
      : T("இப்போது அனுப்ப முடியவில்லை; சற்று நேரம் கழித்து முயலுங்கள்.", "Could not send it just now; please try again in a while.")));
  };
  return wrap;
}

function rateAnswer(bubble, question) {
  const row = el("div", { className: "fb-row" });
  const pick = async rating => {
    row.replaceChildren(el("span", { className: "note" }, rating === "up"
      ? T("நன்றி! உதவியாக இருந்தது மகிழ்ச்சி.", "Thanks! Glad it helped.")
      : T("மன்னிக்கவும். எது சரியில்லை என்று சொன்னால் சரிசெய்கிறோம்.", "Sorry about that. Tell us what was off and we will fix it.")));
    sendFeedback({ kind: "answer", rating, question });
    if (rating === "down") row.append(feedbackBox(T("எது சரியில்லை?", "What was wrong?"),
      text => sendFeedback({ kind: "answer", question, text })));   // the note only: the rating was sent already
  };
  row.append(
    el("span", { className: "note" }, T("இந்தப் பதில் உதவியதா?", "Was this helpful?")),
    el("button", { type: "button", className: "fb-btn", "aria-label": T("ஆம், உதவியது", "Yes, helpful"), onclick: () => pick("up") }, "👍"),
    el("button", { type: "button", className: "fb-btn", "aria-label": T("இல்லை", "Not helpful"), onclick: () => pick("down") }, "👎"));
  bubble.append(row);
}

/* A question tapped on another page (the 2027 palan). With a chart it is asked at once; without
   one the birth form opens first, shows the question, and it is asked when the chart is ready. */
let waitingQuestion = null;    // null: none; "": just open the question box

function askLater(question) {
  waitingQuestion = question;
  go(current ? "kundli" : "start");
}

function askWaiting() {
  const view = here().slice(1).split("/")[0];
  if (view !== "start" && view !== "kundli") waitingQuestion = null;   // they went somewhere else
  const note = $("ask-note");
  note.hidden = view !== "start" || waitingQuestion === null;
  if (!note.hidden) note.textContent = (waitingQuestion ? `${T("உங்கள் கேள்வி", "Your question")}: “${waitingQuestion}” ` : "")
    + T("பிறந்த விவரங்களைக் கொடுங்கள்; உங்கள் ஜாதகப்படி பதில் சொல்கிறோம்.", "Enter your birth details and your own chart will answer.");
  if (view !== "kundli" || waitingQuestion === null || !current) return;
  const question = waitingQuestion;
  waitingQuestion = null;
  if (question) ask(question);
  requestAnimationFrame(() => {
    $("chat").scrollIntoView({ block: "start" });
    if (!question) $("chat-input").focus({ preventScroll: true });
  });
}

// Clear chat: start the conversation again, with the first suggestions back.
$("chat-clear").addEventListener("click", () => {
  resetChat();
  $("chat-input").value = "";
  $("chat-input").focus();
});


$("chat-form").addEventListener("submit", e => {
  e.preventDefault();
  ask($("chat-input").value);
});

/* ---------- kundli screen ---------- */

const timeUnknown = () => current.chart.certainty === "unknown";

// Used if the server is older than this page and sends no chart guide: plain, non-clickable charts.
const NO_GUIDE = { houses: [], details: { planets: new Proxy({}, { get: (_, p) => ({ title: String(p) }) }), houses: {} } };
let chartPick = null, chartPickOwner = null;   // { type: "planet" | "house", key }

function pickChart(type, key) {
  chartPick = chartPick && chartPick.type === type && chartPick.key === key ? null : { type, key };
  renderCharts();
  if (chartPick) $("chart-detail").scrollIntoView({ block: "nearest", behavior: "smooth" });
}

function grid(key, title) {
  const { chart } = current, guide = plainText().guide || NO_GUIDE;
  const moonUnsure = key === "sign" && chart.birth_time.uncertain_facts.moon_sign;
  const houseOf = sign => guide.houses.length
    ? (SIGNS.indexOf(sign) - SIGNS.indexOf(chart.lagna.sign) + 12) % 12 + 1 : null;
  const cells = CELLS.map(i => {
    const sign = SIGNS[i];
    const isLagna = !timeUnknown() && chart.lagna[key] === sign;
    const house = key === "sign" ? houseOf(sign) : null;
    const content = el("b");
    if (isLagna) content.append(el("i", {}, tamil ? "லக்" : "Asc"), " ");
    Object.keys(chart.planets).filter(p => chart.planets[p][key] === sign).forEach(p => {
      const picked = chartPick && chartPick.type === "planet" && chartPick.key === p;
      content.append(el("button", { type: "button", className: `pl${picked ? " sel" : ""}`,
        title: guide.details.planets[p].title, "aria-label": guide.details.planets[p].title,
        "aria-pressed": String(Boolean(picked)),
        onclick: e => { e.stopPropagation(); pickChart("planet", p); } },
        (tamil ? SHORT_TA : SHORT)[p] + (p === "Moon" && moonUnsure ? "?" : "")), " ");
    });
    const picked = house && chartPick && chartPick.type === "house" && chartPick.key === String(house);
    const props = { className: `cell${isLagna ? " lagna" : ""}${house ? " tap" : ""}${picked ? " sel" : ""}` };
    if (house) Object.assign(props, { role: "button", tabIndex: 0, "aria-pressed": String(Boolean(picked)),
      "aria-label": guide.details.houses[house].title,
      onclick: () => pickChart("house", String(house)),
      onkeydown: e => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); pickChart("house", String(house)); } } });
    return el("div", props, el("small", {}, named(sign)), content);
  });
  cells.splice(5, 0, el("div", { className: "middle" }, title,
    el("small", {}, T("லஹிரி அயனாம்சம்", "Lahiri · whole sign"))));
  return el("div", { className: "grid" }, ...cells);
}

function chartDetail(guide) {
  const body = [];
  if (!chartPick) {
    body.push(el("p", { className: "hint" }, guide.hint));
  } else {
    const d = guide.details[chartPick.type === "planet" ? "planets" : "houses"][chartPick.key];
    const rows = [[0, [d.represents]], [1, [d.placed]], [2, d.meaning], [3, d.relates]];
    body.push(el("div", { className: "row" }, el("h3", {}, d.title),
      el("button", { type: "button", className: "ghost", onclick: () => pickChart(chartPick.type, chartPick.key) }, guide.detail_close)),
      ...rows.filter(([, lines]) => lines.length).map(([i, lines]) => el("div", { className: "dline" },
        el("b", {}, guide.detail_labels[i]), ...lines.map(l => el("p", {}, l)))));
  }
  return el("div", { id: "chart-detail", className: `card chart-detail${chartPick ? " on" : ""}`, "aria-live": "polite" }, ...body);
}

function chartGuide(guide) {
  return el("div", { className: "chart-guide" },
    el("h3", {}, guide.steps_title),
    el("p", {}, guide.steps_intro),
    el("ol", {}, ...guide.steps.map(x => el("li", {}, x))),
    el("div", { className: "key" }, el("b", {}, guide.key_title),
      el("div", { className: "chips" }, ...guide.legend.map(k => el("span", { className: "kchip" },
        el("b", {}, (tamil ? SHORT_TA : SHORT)[k.planet]), ` ${k.name}: ${k.means}`)))));
}

function chartFindings(guide) {
  const parts = [];
  if (guide.findings.length) {
    parts.push(el("h3", {}, guide.findings_title), el("p", { className: "note" }, guide.findings_note),
      el("div", { className: "findings" }, ...guide.findings.map(f => el("div", { className: "finding" },
        el("b", {}, f.title), el("p", {}, f.text), el("small", {}, f.why)))));
  }
  if (guide.needs_time) parts.push(el("div", { className: "needs" }, guide.needs_time));
  if (guide.houses.length) {
    const [h, sg, pl, cv] = guide.houses_labels;
    parts.push(el("h3", {}, guide.houses_title), el("p", { className: "note" }, guide.houses_note),
      el("div", { className: "cal-wrap" }, el("table", { className: "houses" },
        el("thead", {}, el("tr", {}, ...[h, sg, pl, cv].map(x => el("th", {}, x)))),
        el("tbody", {}, ...guide.houses.map(r => el("tr", { className: "tap", tabIndex: 0,
          onclick: () => pickChart("house", String(r.n)),
          onkeydown: e => { if (e.key === "Enter") pickChart("house", String(r.n)); } },
          el("td", {}, String(r.n)), el("td", {}, r.sign),
          el("td", {}, r.planets.length ? r.planets.join(", ") : guide.empty), el("td", {}, r.means)))))));
  }
  parts.push(el("h3", {}, guide.uses_title), el("ul", { className: "uses" }, ...guide.uses.map(u => el("li", {},
    el("span", {}, u.text),
    ...(u.links || []).map(([href, label]) => el("a", { className: "secondary", href }, label)),
    u.print ? el("button", { type: "button", className: "secondary no-print", onclick: savePdf }, u.print) : null))));
  return parts;
}

function renderCharts() {
  if (chartPickOwner !== current) { chartPick = null; chartPickOwner = current; }
  const guide = plainText().guide, { captions } = plainText();
  const charts = el("div", { className: "charts" },
    grid("sign", T("ராசி", "Rasi")),
    timeUnknown() ? needsTime({ ta: "நவாம்சக் கட்டத்துக்கு", en: "The Navamsa chart needs" })
      : grid("d9_sign", T("நவாம்சம்", "Navamsa")));
  $("sec-charts").replaceChildren(heading("ஜாதகக் கட்டங்கள்", "Birth charts"),
    el("p", { className: "caption" }, captions.charts),
    ...(guide ? [chartGuide(guide), charts, chartDetail(guide), ...chartFindings(guide)] : [charts]));
}

const needsTime = what => el("div", { className: "needs" }, T(
  `${what.ta} உங்கள் பிறந்த நேரம் தேவை. தோராயமான நேரம் தெரிந்தாலும் போதும்.`,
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
      retrograde ? T("வக்கிரம்", "retrograde") : null].filter(Boolean).join(", ");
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
  const rules = plainText().rules, yogas = rules.yogas;
  const parts = [heading("யோகமும் தோஷமும்", "Yogas & Doshas")];
  // A full box only for a dosham the person has (or that needs the exact time);
  // the doshas they do not have are listed together in one short box.
  const all = [rules.dosham, rules.rahu_ketu, rules.kala_sarpa].filter(Boolean);
  const absent = all.filter(d => d.shown === false);
  for (const d of all.filter(d => d.shown !== false)) parts.push(el("div", { className: "dosh" },
    el("div", { className: "row" }, el("h3", {}, d.title),
      el("span", { className: `pill ${DOSHAM_PILL[d.status]}` }, d.label)),
    el("p", {}, d.text),
    el("ul", {}, ...d.facts.map(f => el("li", {}, f))),
    ...d.reliefs.map(r => el("div", { className: "factor plus" }, el("b", {}, "+"), el("span", {}, r))),
    el("p", { className: "note" }, d.note)));
  if (absent.length) parts.push(el("div", { className: "dosh" },
    el("h3", {}, absent.length === all.length ? T("தோஷங்கள் எதுவும் இல்லை", "No doshas") : T("இல்லாத தோஷங்கள்", "Doshas you do not have")),
    ...absent.map(d => el("p", {}, el("b", {}, `${d.title}: `), d.text))));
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
  renderCharts();
  $("sec-planets").replaceChildren(heading("கிரக நிலைகள்", "Planet positions"),
    el("p", { className: "caption" }, captions.planets), planetTable());
  $("sec-dasha").replaceChildren(heading("தசா புக்தி", "Dasha & timing"),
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
  { key: "overview", n: "01", icon: "person", tint: "#F8DDD6", group: 0, ta: "பிறப்பு விவரங்கள்", en: "Birth overview",
    chips: [["லக்னம்", "Lagna"], ["ராசி", "Rasi"], ["நட்சத்திரம்", "Nakshatra"]] },
  { key: "charts", n: "02", icon: "chart", tint: "#F8DDD6", group: 0, ta: "ஜாதகக் கட்டங்கள்", en: "Birth charts",
    chips: [["ராசிக் கட்டம்", "Rasi chart"], ["நவாம்சம்", "Navamsa"]] },
  { key: "planets", n: "03", icon: "planets", tint: "#F8DDD6", group: 0, ta: "கிரக நிலைகள்", en: "Planet positions",
    chips: [["நவக்கிரகங்கள்", "9 planets"], ["வீடுகள்", "Houses"]] },
  { key: "yogas", n: "04", icon: "sparkle", tint: "#F8DDD6", group: 1, ta: "யோகமும் தோஷமும்", en: "Yogas & Doshas",
    chips: [["பாரம்பரிய அமைப்புகள்", "Traditional combinations"]] },
  { key: "life", n: "05", icon: "briefcase", tint: "#F8DDD6", group: 1, ta: "வாழ்க்கைப் பலன்கள்", en: "Life analysis",
    chips: [["தொழில்", "Career"], ["திருமணம்", "Marriage"], ["பணம்", "Wealth"]] },
  { key: "dasha", n: "06", icon: "calendar", tint: "#F8DDD6", group: 1, ta: "தசா புக்தி", en: "Dasha & timing",
    chips: [["கடந்த காலம்", "Past"], ["இப்போது", "Current"], ["வரும் காலம்", "Future"]] },
];
const GROUPS = [
  { ta: "உங்கள் ஜாதகம்", en: "Your chart", sta: "நீங்கள் பிறந்த நேரத்தின் அடிப்படை விவரங்கள்", sen: "The basic facts from your birth time" },
  { ta: "பலன்களும் காலமும்", en: "Results & timing", sta: "உங்கள் வாழ்க்கையில் என்ன, எப்போது நடக்கும் என்று அறிய", sen: "To see what happens in life, and when" },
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
      first ? el("span", { className: "start-here" }, T("இங்கிருந்து தொடங்குங்கள்", "Start here")) : null,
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
      el("a", { href: pathOf("kundli/life"), className: "more-link" }, T("முழுப் பலனையும் பாருங்கள் →", "Full analysis →"))) : null);
}

// Shows the profile page, or one section when the address is #kundli/<section>.
function showSection() {
  const wanted = here().slice(1).split("/")[1];
  const open = Boolean(current) && SECTIONS.some(s => s.key === wanted && !s.off);
  $("hub").hidden = open;
  $("facts").hidden = !open;   // the hub banner already shows these
  $("detail").hidden = !open;
  document.querySelectorAll("#detail > section").forEach(sec => { sec.hidden = sec.id !== `sec-${wanted}`; });
  $("back").textContent = T("← ஜாதக முகப்புக்குத் திரும்புங்கள்", "← Back to your horoscope");
}

// The horoscope as a PDF, kept to what a printed jathagam carries: birth details, the
// panchangam at birth, the Rasi and Navamsa charts, planet positions and the dasha periods.
// The browser's own "Save as PDF" is used, as it shapes Tamil text correctly.
function dashaBalance(from, to) {
  const s = new Date(from), e = new Date(to);
  let y = e.getFullYear() - s.getFullYear(), m = e.getMonth() - s.getMonth(), d = e.getDate() - s.getDate();
  if (d < 0) { m -= 1; d += new Date(e.getFullYear(), e.getMonth(), 0).getDate(); }
  if (m < 0) { y -= 1; m += 12; }
  return T(`${y} வருடம் ${m} மாதம் ${d} நாள்`, `${y} years ${m} months ${d} days`);
}

function jathagamSheet() {
  const { chart, name, place } = current, noTime = timeUnknown(), pc = chart.panchangam || {};
  const born = chart.birth.local_time, moon = chart.planets.Moon, star = moon.nakshatra, first = chart.dashas[0];
  const pn = x => x ? (tamil ? x.name_ta : x.name) : "–";
  const paksha = pc.tithi ? (pc.tithi.paksha === "shukla" ? T("வளர்பிறை", "Shukla paksha") : T("தேய்பிறை", "Krishna paksha")) : "";
  const lat = chart.birth.latitude, lon = chart.birth.longitude;
  const rows = [
    name ? [T("பெயர்", "Name"), name] : null,
    [T("பிறந்த தேதி", "Date of birth"), day(born)],
    current.chart.tamil_date ? [T("தமிழ்த் தேதி", "Tamil date"), T(`${current.chart.tamil_date.year} வருடம் ${current.chart.tamil_date.month} ${current.chart.tamil_date.day}`,
      `${current.chart.tamil_date.year_en} year, ${current.chart.tamil_date.month_en} ${current.chart.tamil_date.day}`)] : null,
    [T("கிழமை", "Weekday"), pn(pc.vara)],
    [T("பிறந்த நேரம்", "Time of birth"), noTime ? T("தெரியாது", "Not known") : (chart.certainty === "approx" ? T("சுமார் ", "about ") : "") + clock(born)],
    [T("பிறந்த இடம்", "Place of birth"), place && place.name || "–"],
    [T("அட்சரேகை / தீர்க்கரேகை", "Latitude / Longitude"), `${Math.abs(lat).toFixed(2)}° ${lat >= 0 ? "N" : "S"}, ${Math.abs(lon).toFixed(2)}° ${lon >= 0 ? "E" : "W"}`],
    [T("லக்னம்", "Lagna"), noTime ? T("நேரம் தேவை", "Needs time") : `${named(chart.lagna.sign)} ${degrees(chart.lagna.degree)}`],
    [T("ராசி", "Rasi (Moon sign)"), named(moon.sign)],
    [T("நட்சத்திரம்", "Nakshatra"), `${named(star.name)}${noTime ? "" : T(` · ${star.pada}-ஆம் பாதம்`, ` · pada ${star.pada}`)}`],
    [T("திதி", "Tithi"), pc.tithi ? `${paksha} ${pn(pc.tithi)}` : "–"],
    [T("யோகம்", "Yoga"), pn(pc.yoga)],
    [T("கரணம்", "Karana"), pn(pc.karana)],
    [T("அயனாம்சம்", "Ayanamsa"), `${T("லஹிரி", "Lahiri")} ${chart.settings.ayanamsa_degrees.toFixed(2)}°`],
    [T("பிறப்பில் தசா இருப்பு", "Dasha balance at birth"), `${named(first.lord)} ${T("தசை", "dasha")} · ${dashaBalance(chart.birth.utc_time, first.end)}`],
  ].filter(Boolean);
  const facts = el("table", { className: "jp-facts" }, el("tbody", {},
    ...rows.map(([k, v]) => el("tr", {}, el("th", { scope: "row" }, k), el("td", {}, v)))));
  const charts = el("div", { className: "charts jp-charts" }, grid("sign", T("ராசி", "Rasi")),
    noTime ? needsTime({ ta: "நவாம்சக் கட்டத்துக்கு", en: "The Navamsa chart needs" }) : grid("d9_sign", T("நவாம்சம்", "Navamsa")));
  const period = p => [day(p.start), day(p.end)];
  const table = (heads, list) => el("table", { className: "jp-table" },
    el("thead", {}, el("tr", {}, ...heads.map(h => el("th", { scope: "col" }, h)))),
    el("tbody", {}, ...list.map(p => el("tr", { className: isNow(p) ? "now" : "" },
      el("td", {}, named(p.lord) + (isNow(p) ? T(" (இப்போது)", " (now)") : "")), ...period(p).map(x => el("td", {}, x))))));
  const running = chart.dashas.find(isNow);
  const h2 = (ta, en) => el("h2", {}, T(ta, en));
  const today = todayIso();
  return el("div", { id: "jathagam-print" },
    el("div", { className: "jp-head" },
      el("div", {}, el("b", {}, "AstroJothidam"), el("small", {}, T("பாரம்பரிய வேத ஜோதிடம்", "Traditional Vedic astrology"))),
      el("h1", {}, name ? T(`${name} · ஜாதகம்`, `${name} · Horoscope`) : T("ஜாதகம்", "Horoscope"))),
    h2("பிறப்பு விவரங்கள்", "Birth details"), facts,
    h2("ராசி, நவாம்சக் கட்டங்கள்", "Rasi and Navamsa charts"), charts,
    h2("கிரக நிலைகள்", "Planet positions"), planetTable(),
    el("div", { className: "jp-page2" },
      h2("தசா காலங்கள் (விம்சோத்தரி)", "Dasha periods (Vimshottari)"),
      table([T("தசை", "Dasha"), T("தொடக்கம்", "From"), T("முடிவு", "To")], chart.dashas),
      running ? h2(`${named(running.lord)} தசையில் புக்திகள்`, `${named(running.lord)} dasha: bhuktis`) : null,
      running ? table([T("புக்தி", "Bhukti"), T("தொடக்கம்", "From"), T("முடிவு", "To")], running.antardashas) : null),
    el("div", { className: "jp-foot" },
      T(`AstroJothidam · astrojothidam.in · ${day(today)} அன்று கணித்தது · லஹிரி அயனாம்சம், முழு ராசி வீட்டு முறை`,
        `AstroJothidam · astrojothidam.in · worked out on ${day(today)} · Lahiri ayanamsa, whole-sign houses`)));
}

// Print one sheet on its own (the browser's "Save as PDF"); the page is put back afterwards.
// fileName becomes the suggested PDF file name.
function printSheet(sheet, fileName) {
  document.querySelectorAll(".jp-sheet").forEach(n => n.remove());
  sheet.classList.add("jp-sheet");
  document.body.append(sheet);
  const title = document.title;
  document.title = fileName;
  document.body.classList.add("print-sheet");
  const done = () => {
    removeEventListener("afterprint", done);
    document.body.classList.remove("print-sheet");
    sheet.remove();
    document.title = title;
  };
  addEventListener("afterprint", done);
  window.print();
}

const todayIso = () => { const n = new Date(); return `${n.getFullYear()}-${String(n.getMonth() + 1).padStart(2, "0")}-${String(n.getDate()).padStart(2, "0")}`; };

function savePdf() {
  if (!current) return;
  printSheet(jathagamSheet(), `AstroJothidam - ${current.name || T("ஜாதகம்", "Horoscope")} - ${current.chart.birth.local_time.slice(0, 10)}`);
}

// Rule numbers (TIM-004 and so on) are for checking the rule book, not for readers: never shown.
function ruleTag() { return null; }

function factorsBox(area) {
  return el("div", { className: "why" },
    el("div", { className: "title" }, T("ஏன்? உங்கள் ஜாதகம் சொல்லும் காரணங்கள்", "Why? The chart factors")),
    ...area.factors.map(f => el("div", { className: `factor ${f.mark === "+" ? "plus" : "minus"}` },
      el("b", {}, f.mark), el("span", {}, f.text), ruleTag(f))),
    ...(area.themes && area.themes.length ? [
      el("div", { className: "title theme-title" }, T("இந்த விஷயத்தில் உங்களுக்குப் பொருந்துபவை", "Themes in this area")),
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
    parts.push(el("div", { className: "status" }, life.status));
    // The area the running period puts furthest in front is shown in full.
    const lead = life.areas.reduce((best, a) => (a.spotlight > best.spotlight ? a : best), life.areas[0]);
    parts.push(el("div", { className: "feature" }, areaHeading(lead, true),
      el("p", { className: "about" }, lead.about), el("p", {}, lead.text), factorsBox(lead)));
    parts.push(el("div", { className: "areas" }, ...life.areas.filter(a => a !== lead).map(a =>
      el("div", { className: "area" }, areaHeading(a, false), el("p", {}, a.text),
        el("details", {}, el("summary", {}, T("ஏன்? காரணங்களைப் பாருங்கள்", "Why? Show the factors")),
          factorsBox(a))))));
  }
  $("sec-life").replaceChildren(...parts);
}

function renderPlain() {
  const { sections, placements, glossary, status } = plainText();
  const parts = [heading("பிறப்பு விவரங்கள்", "Birth overview"), el("p", { className: "note" }, status)];
  for (const s of sections) {
    parts.push(el("div", { className: "reading" }, el("h3", {}, s.title),
      el("p", {}, s.text), el("p", { className: "note" }, `${T("ஜாதகக் கணக்கு —", "Based on:")} ${s.why}`)));
  }
  if (placements.length) {
    parts.push(el("details", {}, el("summary", {}, T("ஒவ்வொரு கிரகமாகப் பாருங்கள்", "Planet by planet")),
      ...placements.map(t => el("p", { className: "placement" }, t))));
  }
  parts.push(panchangamCard());
  $("sec-overview").replaceChildren(...parts);
  $("sec-learn").replaceChildren(heading("ஜோதிடம் கற்க", "Learn astrology"),
    el("p", { className: "caption" }, T("இந்தப் பக்கங்களில் வரும் ஜோதிடச் சொற்களுக்கு எளிய விளக்கம்.", "What the words on these pages mean.")),
    ...glossary.map(g => el("p", { className: "term" }, el("b", {}, g.term), ` ${g.meaning}`)));
}

function renderUncertain() {
  const { certainty: sure, birth_time: { uncertain_facts: facts } } = current.chart;
  const lines = [];
  if (sure === "unknown") {
    lines.push(T("உங்கள் பிறந்த நேரம் தெரியாததால், அன்று மதியம் 12 மணிக்குக் கிரகங்கள் இருந்த இடத்தைக் காட்டுகிறோம். அன்று ராசி மாறிய கிரகம் இருந்தால், அது அடுத்த ராசியிலும் இருந்திருக்கலாம்.",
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
    lines.push(T("தசா தேதிகள் சுமார் 3 முதல் 12 வாரங்கள் முன்பின் ஆகலாம்.", "Dasha dates could move by roughly 3 to 12 weeks."));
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
    el("small", {}, T("இப்போது நடக்கும் காலம்", "Current period")),
    el("b", {}, label(now)),
    el("span", {}, `${month(now.start)} → ${month(now.end)}` +
      (next ? ` · ${T("அடுத்து", "then")}: ${label(next)}` : "")),
    el("div", { className: "bar" }, fill));
}

function render() {
  renderFamily();
  $("names").textContent = T(`கிரகப் பெயர்கள்: ${tamil ? "தமிழில்" : "ஆங்கிலத்தில்"}`, `Planet names: ${tamil ? "Tamil" : "English"}`);
  $("pdf").replaceChildren(icon("M12 4v11M7 10l5 5 5-5M5 20h14"), T("PDF-ஆகப் பதிவிறக்குங்கள்", "Download PDF"));
  $("no-chart").hidden = Boolean(current);
  $("chart").hidden = !current;
  if (!current) return;

  const { chart, name } = current, noTime = timeUnknown();
  const unsure = chart.birth_time.uncertain_facts;
  const born = chart.birth.local_time;
  const time = noTime ? T("நேரம் தெரியாது", "time not known")
    : (chart.certainty === "approx" ? T("சுமார் ", "about ") : "") + clock(born);
  $("chart-title").textContent = name ? T(`${name} · ஜாதகம்`, `${name}'s kundli`) : T("உங்கள் ஜாதகம்", "Your kundli");
  $("chart-birth").textContent = [day(born), time, current.place.name].join(" · ");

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

const LANG_KEY = "aj.lang";   // the language choice, kept in this browser (the privacy page says so)

function setLanguage(next) {
  lang = next;
  try { localStorage.setItem(LANG_KEY, next); } catch { /* private mode: just don't remember */ }
  tamil = next === "ta";       // planet and sign names follow the language; the names button can still switch them
  document.documentElement.lang = next;
  applyStatic(next);
  if (typeof renderTestimonials === "function") renderTestimonials();
  document.querySelectorAll("[data-lang]").forEach(b =>
    b.setAttribute("aria-pressed", String(b.dataset.lang === next)));
  // keep the conversation; only the suggested questions change language
  if (current) { if ($("chat-log").children.length) showChips(FIRST_QUESTIONS[lang]); else resetChat(); }
  render();
  if (typeof renderMatch === "function") renderMatch();
  if (typeof showCalendar === "function") showCalendar();
  renderFamily();
}
document.querySelectorAll("[data-lang]").forEach(b =>
  b.addEventListener("click", () => setLanguage(b.dataset.lang)));
// come back in the language picked last time (the pages built by later scripts read `lang` as they draw)
try { if (localStorage.getItem(LANG_KEY) === "en") setLanguage("en"); } catch { /* storage blocked: Tamil */ }

$("pdf").addEventListener("click", savePdf);
$("names").addEventListener("click", () => {
  tamil = !tamil;
  render();
});

addEventListener("hashchange", showView);
addEventListener("hashchange", () => setTimeout(askWaiting));   // after go() has moved to the page's top
// privacy page: the owner's contact email, when one is set on the server (CONTACT_EMAIL)
getJson("/api/site").then(site => {
  if (!site.contact_email) return;
  document.querySelectorAll("#pv-email, .tm-email, .ft-contact").forEach(box => {
    const link = box.querySelector("a");
    link.href = `mailto:${site.contact_email}`;
    link.textContent = site.contact_email;
    box.hidden = false;
  });
}).catch(() => {});
// privacy page contents: scroll to a section (a # link would switch page)
document.querySelectorAll(".legal-toc").forEach(toc => toc.addEventListener("click", e => {
  const b = e.target.closest("[data-goto]");
  if (b) document.getElementById(b.dataset.goto)?.scrollIntoView({ behavior: "smooth", block: "start" });
}));
getJson("/api/names").then(names => { tamilNames = names; render(); }).catch(() => {});
syncCertainty();
render();
showView();
$("forget").addEventListener("click", async () => {
  $("forget-note").textContent = await forgetAll() ? T("அழித்துவிட்டோம்.", "Deleted.") : T("அழிக்க முடியவில்லை. மீண்டும் முயலுங்கள்.", "Could not delete. Please try again.");
});
document.querySelectorAll("[data-clear]").forEach(b => b.addEventListener("click", () => (b.dataset.clear === "match" ? clearMatch() : clearBirth())));
restoreMe();

/* Fills the birth form from the details remembered on this device, and draws that chart again,
   so coming back to the site opens straight on your horoscope. */
async function restoreMe() {
  const me = remembered("me");
  renderFamily();
  if (!me || !me.place || !me.date) return;
  fillForm(me);
  if (current) return;
  const request = { date: me.date, time: me.time || null, certainty: me.certainty || "exact",
    latitude: me.place.latitude, longitude: me.place.longitude, timezone: me.place.timezone };
  try {
    const chart = await getJson("/api/chart", {
      method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(request) });
    if (current) return;   // the person sent the form meanwhile
    current = { chart, name: me.name || "", place: me.place, request };
    resetChat();
    render();
    if (typeof showCalendar === "function") showCalendar();   // the forecast page was opened directly
    if (window.prefetchCalendar) prefetchCalendar();
  } catch { /* the form is filled in; they can send it themselves */ }
}

/* Opening "#palan" (or any view id) directly makes the browser jump to that view's top, under the sticky header; start at the very top instead. */
addEventListener("load", () => { if (scrollY && !here().includes("/")) scrollTo(0, 0); });

/* "Jump to a section" links stop just below the sticky header, not under it. */
(() => {
  const head = document.querySelector("header.av-header");
  if (!head) return;
  const fit = () => { document.documentElement.style.scrollPaddingTop = `${Math.round(head.getBoundingClientRect().height) + 12}px`; };
  fit();
  if (window.ResizeObserver) new ResizeObserver(fit).observe(head); else addEventListener("resize", fit);
})();
