"use strict";
/* Marriage matching page: two small birth forms and the 10 Porutham result.
   Uses the helpers from app.js (el, T, both, getJson, lang). */

const ROLES = [
  { key: "bride", ta: "மணமகள்", en: "Bride" },
  { key: "groom", ta: "மணமகன்", en: "Groom" },
];
const people = {};          // key -> { place }
let matchResult = null;     // { plain, plain_ta, names, shown }
let matchState = { filter: "all", open: null };

function personForm(role) {
  const id = name => `m-${role.key}-${name}`;
  const state = people[role.key] = { place: null, timer: 0 };
  const list = el("ul", { id: id("list"), className: "place-list", role: "listbox", hidden: true });
  const note = el("p", { id: id("note"), className: "note", "aria-live": "polite" });
  const input = el("input", { id: id("place"), type: "text", autocomplete: "off", role: "combobox",
    "aria-expanded": "false", "aria-autocomplete": "list", "aria-controls": id("list"), "aria-describedby": id("note"),
    placeholder: both("ஊர் பெயரை எழுதுங்கள்…", "Start typing a city…") });
  let found = [], active = -1;
  const show = open => { list.hidden = !open; input.setAttribute("aria-expanded", String(open)); if (!open) { active = -1; input.removeAttribute("aria-activedescendant"); } };
  const choose = m => {
    state.place = m; input.value = m.name; show(false);
    note.textContent = `${m.name}, ${m.region} · ${m.timezone}`;
  };
  const highlight = i => {
    active = i;
    [...list.children].forEach((li, k) => { li.setAttribute("aria-selected", String(k === i)); if (k === i) li.scrollIntoView({ block: "nearest" }); });
    input.setAttribute("aria-activedescendant", `${id("opt")}-${i}`);
  };

  input.addEventListener("input", () => {
    state.place = null; note.textContent = "";
    clearTimeout(state.timer);
    state.timer = setTimeout(async () => {
      const q = input.value.trim();
      if (q.length < 2) { show(false); return; }
      try {
        const got = await getJson(`/api/places?q=${encodeURIComponent(q)}`);
        if (state.place) return;
        found = got;
        list.replaceChildren(...found.map((m, i) => {
          const item = el("li", { role: "option", id: `${id("opt")}-${i}`, "aria-selected": "false" }, m.name, el("small", {}, m.region));
          item.addEventListener("mousedown", e => e.preventDefault());
          item.addEventListener("click", () => choose(m));
          return item;
        }));
        show(found.length > 0);
        if (!found.length) note.textContent = both("இந்தப் பெயரில் ஊர் எதுவும் கிடைக்கவில்லை.", "No match.");
      } catch (error) { note.textContent = error.message; }
    }, 150);
  });
  /* arrow keys move through the list, Enter picks (and does not send the form), Escape closes */
  input.addEventListener("keydown", e => {
    if (list.hidden || !found.length) return;
    const last = found.length - 1;
    if (e.key === "ArrowDown") highlight(active >= last ? 0 : active + 1);
    else if (e.key === "ArrowUp") highlight(active <= 0 ? last : active - 1);
    else if (e.key === "Enter") choose(found[Math.max(active, 0)]);
    else if (e.key === "Escape") show(false);
    else return;
    e.preventDefault();
  });
  input.addEventListener("blur", () => show(false));

  const certainty = el("select", { id: id("certainty") },
    el("option", { value: "exact" }, both("நேரம் உறுதி", "Time is exact")),
    el("option", { value: "approx" }, both("± 15 நிமிடம்", "± 15 minutes")),
    el("option", { value: "unknown" }, both("தெரியாது", "Not sure")));
  const time = el("input", { id: id("time"), type: "time" });
  certainty.addEventListener("change", () => { time.disabled = certainty.value === "unknown"; });
  state.fill = p => {   // put remembered details (or nothing) into this person's form
    const set = (name, value) => { document.getElementById(id(name)).value = value; };
    set("name", p ? p.name || "" : ""); set("date", p ? p.date || "" : ""); set("time", p ? p.time || "" : "");
    certainty.value = p ? p.certainty || "exact" : "exact";
    time.disabled = certainty.value === "unknown";
    state.place = p ? p.place || null : null;
    input.value = state.place ? state.place.name : "";
    note.textContent = state.place ? `${state.place.name}, ${state.place.region || ""} · ${state.place.timezone}` : "";
  };

  return el("section", { className: "card person", id: `m-${role.key}` },
    el("h2", {}, role.ta, el("span", { className: "en" }, ` · ${role.en}`)),
    el("label", {}, el("span", {}, both("பெயர்", "Name (optional)")),
      el("input", { id: id("name"), type: "text", maxLength: 60, autocomplete: "off" })),
    el("div", { className: "two" },
      el("label", {}, el("span", {}, both("பிறந்த தேதி", "Date")),
        el("input", { id: id("date"), type: "date", min: "1800-01-01" })),
      el("label", {}, el("span", {}, both("பிறந்த நேரம்", "Time")), time)),
    el("label", {}, el("span", {}, both("நேரம் எவ்வளவு உறுதி?", "How sure of the time?")), certainty),
    el("div", { className: "place" },
      el("label", { htmlFor: id("place") }, both("பிறந்த ஊர்", "Place of birth")), input, list),
    note);
}

function readPerson(role) {
  const id = name => `m-${role.key}-${name}`;
  const v = name => document.getElementById(id(name)).value;
  const certainty = v("certainty"), place = people[role.key].place;
  const who = `${role.ta} · ${role.en}`;
  if (!v("date")) throw new Error(`${who}: ` + both("பிறந்த தேதியைக் கொடுங்கள்.", "Enter the date of birth."));
  if (certainty !== "unknown" && !v("time"))
    throw new Error(`${who}: ` + both("பிறந்த நேரத்தைக் கொடுங்கள்; தெரியாவிட்டால் 'தெரியாது' என்பதைத் தொடுங்கள்.",
      "Enter the time, or choose Not sure."));
  if (!place) throw new Error(`${who}: ` + both("கீழே வரும் பட்டியலிலிருந்து ஊரைத் தேர்ந்தெடுங்கள்.", "Choose the place from the list."));
  const [y, m, d] = v("date").split("-");
  const clock = certainty === "unknown" ? T("நேரம் தெரியாது", "time not known") : (() => {
    const [h, mi] = v("time").split(":").map(Number);
    return `${h % 12 || 12}:${String(mi).padStart(2, "0")} ${h < 12 ? "AM" : "PM"}`;
  })();
  return {
    shown: `${d}-${m}-${y} · ${clock} · ${place.name}`,
    name: v("name").trim(),
    request: { date: v("date"), time: certainty === "unknown" ? null : v("time"), certainty,
      latitude: place.latitude, longitude: place.longitude, timezone: place.timezone },
  };
}

async function runMatch(e) {
  e.preventDefault();
  const error = document.getElementById("match-error");
  error.textContent = "";
  /* an error for the new details must not sit under the old result, as if that were the answer */
  const clearOld = () => { matchResult = null; document.getElementById("match-result").replaceChildren(); };
  let bride, groom;
  try { bride = readPerson(ROLES[0]); groom = readPerson(ROLES[1]); }
  catch (problem) { clearOld(); error.textContent = problem.message; return; }
  const button = document.getElementById("match-submit");
  button.disabled = true;
  try {
    const data = await getJson("/api/match", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ bride: bride.request, groom: groom.request }),
    });
    for (const [role, p] of [[ROLES[0], bride], [ROLES[1], groom]]) {
      remember(role.key, { name: p.name, date: p.request.date, time: p.request.time,
        certainty: p.request.certainty, place: people[role.key].place });
    }
    if (document.getElementById("m-save-ok")?.checked)
      saveDetails("match", [[ROLES[0], bride], [ROLES[1], groom]].map(([role, p]) =>
        personForServer(role.key, p.name, p.request, people[role.key].place)));
    matchResult = { ...data, names: { bride: bride.name, groom: groom.name },
      shown: { bride: bride.shown, groom: groom.shown } };
    matchState = { filter: "all", open: null };
    window.ajTrack && window.ajTrack("match_done");   // only that a matching was done, never its details
    renderMatch();
    document.getElementById("match-result").scrollIntoView({ behavior: "smooth" });
  } catch (problem) {
    clearOld();
    error.textContent = problem.message;
  } finally {
    button.disabled = false;
  }
}

const MARK = { true: ["✓", "yes"], false: ["✗", "no"], null: ["?", "unknown"] };
const RING = { good: "#3F7D3F", acceptable: "#B7791F", needs_review: "#A4161A", incomplete: "#8a7a6a" };

function matchRing(plain) {
  const r = 46, full = 2 * Math.PI * r, share = plain.matched / 10;
  const svgEl = (tag, at) => { const n = document.createElementNS("http://www.w3.org/2000/svg", tag);
    for (const [k, v] of Object.entries(at)) n.setAttribute(k, v); return n; };
  const svg = svgEl("svg", { width: 150, height: 150, viewBox: "0 0 110 110", role: "img",
    "aria-label": T(`10 பொருத்தங்களில் ${plain.matched} உங்களுக்குப் பொருந்துகின்றன`, `${plain.matched} of 10 poruthams match`) });
  svg.append(svgEl("circle", { cx: 55, cy: 55, r, fill: "none", stroke: "#F0E2BF", "stroke-width": 12 }),
    svgEl("circle", { cx: 55, cy: 55, r, fill: "none", stroke: RING[plain.verdict.key], "stroke-width": 12,
      "stroke-linecap": "round", "stroke-dasharray": `${full * share} ${full}`, transform: "rotate(-90 55 55)" }));
  return el("div", { className: "ring" }, svg,
    el("div", { className: "ring-text" }, el("b", {}, String(plain.matched), el("small", {}, "/10")),
      el("span", {}, T("பொருத்தம்", "matched"))));
}

function matchItem(item) {
  const open = matchState.open === item.key, [mark, cls] = MARK[item.ok];
  const toggle = () => { matchState.open = open ? null : item.key; renderMatch(); };
  return el("div", { className: `pitem${open ? " open" : ""}`, id: `p-${item.key}` },
    el("button", { type: "button", className: "phead", "aria-expanded": String(open), onclick: toggle },
      el("b", { className: `mark ${cls}` }, mark),
      el("span", { className: "ptext" },
        el("span", { className: "pname" }, item.title, el("span", { className: "en" }, ` · ${item.title_alt}`)),
        el("span", { className: "pmean" }, item.meaning)),
      el("span", { className: "phint" }, open ? T("மூடு ▲", "Close ▲") : T("விளக்கம் ▼", "Details ▼"))),
    open ? el("div", { className: "pbody" },
      el("div", { className: "how" }, el("b", {}, T("இதை எப்படிக் கணக்கிட்டோம்?", "How was this worked out?")), el("br"), item.text),
      item.note ? el("div", { className: `pnote ${cls}` },
        el("b", {}, item.ok ? T("இது எவ்வளவு முக்கியம்: ", "Why it matters: ") : T("இந்தக் குறையைப் பற்றி: ", "About this miss: ")), item.note) : null) : null);
}

function renderMatch() {
  const box = document.getElementById("match-result");
  if (!matchResult) { box.replaceChildren(); return; }
  const plain = lang === "ta" ? matchResult.plain_ta : matchResult.plain;
  const v = plain.verdict, n = matchResult.names;
  const couple = el("section", { className: "card couple" },
    ...plain.people.map((p, i) => {
      const key = i ? "groom" : "bride";
      return el("div", { className: "who" },
        el("span", { className: "role" }, lang === "ta" ? `${p.role} · ${i ? "Groom" : "Bride"}` : p.role),
        el("b", { className: "big" }, n[key] || p.role),
        el("span", {}, `${p.star} · ${p.sign}`),
        el("small", {}, matchResult.shown[key]));
    }),
    el("button", { type: "button", className: "ghost", onclick: () => {
      document.getElementById("match-forms").scrollIntoView({ behavior: "smooth" }); } }, T("விவரங்களை மாற்றுங்கள் · Edit", "Change details")));
  // a key check (ரஜ்ஜு, வேதை) that does not match goes right under the score, so 9/10 is not read as "fine"
  const missed = plain.items.filter(i => i.critical && i.ok === false);
  const score = el("div", { className: "ring-col" }, matchRing(plain),
    ...missed.map(i => el("p", { className: "ring-warn" }, el("b", {}, "✗ "), T(`${i.short} பொருந்தவில்லை`, `${i.short} does not match`))));
  const verdict = el("section", { className: `card verdict ${v.key}` }, score,
    el("div", { className: "vtext" },
      el("div", { className: `grade ${plain.grade.key}` },
        el("strong", {}, `${plain.grade.label} — ${plain.grade.proceed}`)),
      el("span", { className: "vpill" }, v.label),
      el("h2", {}, plain.headline),
      el("p", {}, plain.summary),
      el("div", { className: "vchips" }, ...plain.items.filter(i => i.critical).map(i => {
        const [mark, cls] = MARK[i.ok]; return el("span", { className: `mini ${cls}` }, `${i.short} ${mark}`); }))));
  const legend = el("div", { className: "plegend" },
    el("span", {}, el("b", { className: "yes" }, "✓"), " ", T("பொருந்துகிறது", "matches")),
    el("span", {}, el("b", { className: "no" }, "✗"), " ", T("பொருந்தவில்லை", "does not match")),
    plain.unknown ? el("span", {}, el("b", { className: "unknown" }, "?"), " ", T("பார்க்க முடியவில்லை", "cannot be checked")) : null,
    el("span", { className: "tip" }, T("ஏதாவது ஒரு பொருத்தத்தைத் தொட்டால் அதன் விளக்கம் வரும்", "Tap a check to open its explanation")));
  const chips = el("section", { className: "pchips", "aria-label": T("பொருத்தங்கள் ஒரே பார்வையில்", "Summary of checks") },
    ...plain.items.map(i => {
      const [mark, cls] = MARK[i.ok];
      return el("button", { type: "button", className: `pchip ${cls}${matchState.open === i.key ? " sel" : ""}`,
        onclick: () => { matchState.open = i.key; matchState.filter = "all"; renderMatch();
          document.getElementById(`p-${i.key}`)?.scrollIntoView({ behavior: "smooth", block: "center" }); } },
        el("span", {}, i.short), el("b", {}, mark));
    }));
  const count = f => plain.items.filter(i => f === "ok" ? i.ok === true : f === "bad" ? i.ok === false : i.ok === null).length;
  const tabs = [["all", T("அனைத்தும்", "All"), plain.items.length], ["ok", T("பொருந்தியவை", "Matched"), count("ok")],
    ["bad", T("பொருந்தாதவை", "Not matched"), count("bad")], ...(plain.unknown ? [["unknown", T("பார்க்க முடியாதவை", "Not checked"), count("unknown")]] : [])];
  const shown = plain.items.filter(i => matchState.filter === "all" || (matchState.filter === "ok" ? i.ok === true
    : matchState.filter === "bad" ? i.ok === false : i.ok === null));
  const list = el("section", { className: "card plist" },
    el("div", { className: "plist-head" }, el("h2", {}, T("10 பொருத்தங்கள் · விளக்கம்", "The 10 poruthams · explained")),
      el("div", { className: "ptabs", role: "group" }, ...tabs.map(([k, label, c]) =>
        el("button", { type: "button", className: matchState.filter === k ? "on" : "",
          onclick: () => { matchState.filter = k; renderMatch(); } }, `${label} · ${c}`)))),
    ...shown.map(matchItem));
  const doshaCard = (sv, title, note) => el("section", { className: "card" },
    el("h2", {}, title),
    el("div", { className: sv.text ? "sv" : "sv two" },
      el("div", {}, el("small", {}, n.bride || plain.people[0].role), el("b", {}, sv.bride)),
      el("div", {}, el("small", {}, n.groom || plain.people[1].role), el("b", {}, sv.groom)),
      sv.text ? el("div", { className: `res ${sv.outcome}` }, el("small", {}, T("முடிவு", "Result")), el("b", {}, sv.text)) : null),
    el("p", { className: "note" }, note));
  // a dosham card only when one of the two has it; otherwise one plain line
  const isShown = d => d && d.shown !== false;
  const sevvai = isShown(plain.sevvai) ? doshaCard(plain.sevvai, T("இருவரின் செவ்வாய் தோஷம்", "Sevvai dosham comparison"), plain.sevvai.note) : null;
  const rahuKetu = isShown(plain.rahu_ketu)
    ? doshaCard(plain.rahu_ketu, T("இருவரின் ராகு-கேது தோஷம்", "Rahu-Ketu dosham comparison"), plain.rahu_ketu.note) : null;
  const kalaSarpa = isShown(plain.kala_sarpa)
    ? doshaCard(plain.kala_sarpa, T("கால சர்ப்ப தோஷம்", "Kala Sarpa dosham"), plain.kala_sarpa.note) : null;
  const noDosham = plain.no_dosham ? el("section", { className: "card" },
    el("h2", {}, T("தோஷங்கள்", "Doshas")), el("p", {}, plain.no_dosham)) : null;
  const actions = el("div", { className: "pactions" },
    el("button", { type: "button", className: "wa-family", onclick: shareMatch }, T("குடும்பத்தாருக்கு அனுப்புங்கள்", "Send to family")),
    el("button", { type: "button", className: "primary", onclick: saveMatchPdf }, T("PDF-ஆகப் பதிவிறக்குங்கள்", "Download PDF")));
  // a missing card is left out (replaceChildren would print it as the word "null")
  box.replaceChildren(...[couple, verdict, legend, chips, list, sevvai, rahuKetu, kalaSarpa, noDosham, actions,
    el("p", { className: "note status" }, plain.status)].filter(Boolean));
}

// The matching as a one-page PDF: the two people, the result, all 10 poruthams and the doshas.
function matchSheet() {
  const plain = lang === "ta" ? matchResult.plain_ta : matchResult.plain;
  const n = matchResult.names, sv = plain.sevvai;
  const doshaRows = [[T("செவ்வாய்", "Sevvai"), sv], [T("ராகு-கேது", "Rahu-Ketu"), plain.rahu_ketu],
    [T("கால சர்ப்பம்", "Kala Sarpa"), plain.kala_sarpa]].filter(([, d]) => d && d.shown !== false);
  const person = (p, key, en) => el("div", { className: "jp-person" },
    el("small", {}, lang === "ta" ? `${p.role} · ${en}` : p.role),
    el("b", {}, n[key] || p.role),
    el("span", {}, `${p.star} · ${p.sign}`),
    el("small", {}, matchResult.shown[key]));
  const word = { true: T("✓ பொருந்துகிறது", "✓ Matches"), false: T("✗ பொருந்தவில்லை", "✗ Does not match"), null: T("? பார்க்க முடியவில்லை", "? Not checked") };
  const rows = plain.items.map(i => el("tr", {},
    el("td", {}, el("b", {}, i.title), lang === "ta" ? ` · ${i.title_alt}` : "", i.critical ? el("small", {}, T(" (முக்கியம்)", " (key)")) : null),
    el("td", { className: MARK[i.ok][1] }, word[i.ok]),
    el("td", {}, i.meaning)));
  return el("div", { id: "match-print" },
    el("div", { className: "jp-head" },
      el("div", {}, el("b", {}, "AstroJothidam"), el("small", {}, T("பாரம்பரிய வேத ஜோதிடம்", "Traditional Vedic astrology"))),
      el("h1", {}, T("திருமணப் பொருத்தம்", "Marriage matching"))),
    el("div", { className: "jp-pair" }, person(plain.people[0], "bride", "Bride"), person(plain.people[1], "groom", "Groom")),
    el("div", { className: "jp-result" },
      el("div", { className: "jp-score" }, String(plain.matched), el("small", {}, " / 10")),
      el("div", {}, el("b", {}, `${plain.grade.label} — ${plain.grade.proceed}`), el("p", {}, plain.headline), el("p", {}, plain.summary))),
    el("h2", {}, T("10 பொருத்தங்கள்", "The 10 poruthams")),
    el("table", { className: "jp-table" },
      el("thead", {}, el("tr", {}, ...[T("பொருத்தம்", "Porutham"), T("முடிவு", "Result"), T("எதைக் குறிக்கிறது", "What it is about")].map(h => el("th", { scope: "col" }, h)))),
      el("tbody", {}, ...rows)),
    el("h2", {}, T("தோஷங்கள்", "Doshas")),
    doshaRows.length ? null : el("p", { className: "jp-note" }, plain.no_dosham),
    doshaRows.length ? el("table", { className: "jp-table" },
      el("thead", {}, el("tr", {}, ...[T("தோஷம்", "Dosham"), n.bride || plain.people[0].role, n.groom || plain.people[1].role, T("முடிவு", "Result")]
        .map(h => el("th", { scope: "col" }, h)))),
      el("tbody", {}, ...doshaRows.map(([name, d]) => el("tr", {},
        el("td", {}, el("b", {}, name)), el("td", {}, d.bride), el("td", {}, d.groom), el("td", {}, d.text || "—"))))) : null,
    doshaRows.length ? el("p", { className: "jp-note" }, doshaRows.map(([, d]) => d.note).filter((n, i, a) => a.indexOf(n) === i).join(" ")) : null,
    el("div", { className: "jp-foot" }, T(`AstroJothidam · astrojothidam.in · ${day(todayIso())} அன்று கணித்தது`, `AstroJothidam · astrojothidam.in · worked out on ${day(todayIso())}`)));
}

function saveMatchPdf() {
  if (!matchResult) return;
  const n = matchResult.names;
  printSheet(matchSheet(), `AstroJothidam - ${T("பொருத்தம்", "Porutham")} - ${n.bride || T("மணமகள்", "Bride")} - ${n.groom || T("மணமகன்", "Groom")}`);
}

/* WhatsApp message for the family: the score, the main reason and the matching page's link.
   Never the names, birth dates, times or places, in the message or in the link. */
function shareText() {
  const plain = lang === "ta" ? matchResult.plain_ta : matchResult.plain;
  const keys = plain.items.filter(i => i.critical && i.ok !== null).map(i => `${i.short} ${i.ok ? "✓" : "✗"}`).join(" · ");
  return [T("திருமணப் பொருத்தம் · AstroJothidam", "Marriage matching · AstroJothidam"),
    T(`10-இல் ${plain.matched} பொருத்தங்கள் பொருந்துகின்றன`, `${plain.matched} of 10 poruthams match`),
    `${plain.grade.label} — ${plain.grade.proceed}`, keys, "",
    T("நீங்களும் பாருங்கள்:", "Check yours too:"), "https://astrojothidam.in/thirumana-porutham?s=wa"].filter((x, i) => x || i === 4).join("\n");
}

function shareMatch() {
  if (!matchResult) return;
  window.ajTrack && window.ajTrack("match_share", "whatsapp");
  window.open("https://wa.me/?text=" + encodeURIComponent(shareText()), "_blank", "noopener");
}

// "Clear" empties both forms and takes the old result away.
function clearMatch() {
  ROLES.forEach(role => people[role.key].fill(null));
  forgetHere(...ROLES.map(role => role.key));
  matchResult = null;
  document.getElementById("match-result").replaceChildren();
  document.getElementById("match-error").textContent = "";
}

(function init() {
  const forms = document.getElementById("match-forms");
  // always built in Tamil, then turned to the chosen language like the rest of the page, so it can switch both ways
  const chosen = lang;
  lang = "ta";
  forms.append(...ROLES.map(personForm));
  lang = chosen;
  if (chosen === "en") applyStatic("en");
  ROLES.forEach(role => { const p = remembered(role.key); if (p) people[role.key].fill(p); });
  document.getElementById("match-form").addEventListener("submit", runMatch);
})();
