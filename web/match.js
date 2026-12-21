"use strict";
/* Marriage matching page: two small birth forms and the 10 Porutham result.
   Uses the helpers from app.js (el, T, both, getJson, lang). */

const ROLES = [
  { key: "bride", ta: "மணமகள்", en: "Bride" },
  { key: "groom", ta: "மணமகன்", en: "Groom" },
];
const people = {};          // key -> { place }
let matchResult = null;     // { plain, plain_ta, names }

function personForm(role) {
  const id = name => `m-${role.key}-${name}`;
  const state = people[role.key] = { place: null, timer: 0 };
  const list = el("ul", { id: id("list"), className: "place-list", role: "listbox", hidden: true });
  const note = el("p", { id: id("note"), className: "note", "aria-live": "polite" });
  const input = el("input", { id: id("place"), type: "text", autocomplete: "off",
    placeholder: both("ஊர் பெயரை எழுதுங்கள்…", "Start typing a city…") });

  input.addEventListener("input", () => {
    state.place = null; note.textContent = "";
    clearTimeout(state.timer);
    state.timer = setTimeout(async () => {
      const q = input.value.trim();
      if (q.length < 2) { list.hidden = true; return; }
      try {
        const found = await getJson(`/api/places?q=${encodeURIComponent(q)}`);
        if (state.place) return;
        list.replaceChildren(...found.map(m => {
          const item = el("li", { role: "option" }, m.name, el("small", {}, m.region));
          item.addEventListener("mousedown", e => e.preventDefault());
          item.addEventListener("click", () => {
            state.place = m; input.value = m.name; list.hidden = true;
            note.textContent = `${m.name}, ${m.region} · ${m.timezone}`;
          });
          return item;
        }));
        list.hidden = !found.length;
        if (!found.length) note.textContent = both("பொருத்தம் இல்லை.", "No match.");
      } catch (error) { note.textContent = error.message; }
    }, 150);
  });
  input.addEventListener("blur", () => { list.hidden = true; });

  const certainty = el("select", { id: id("certainty") },
    el("option", { value: "exact" }, both("நேரம் உறுதி", "Time is exact")),
    el("option", { value: "approx" }, both("± 15 நிமிடம்", "± 15 minutes")),
    el("option", { value: "unknown" }, both("தெரியாது", "Not sure")));
  const time = el("input", { id: id("time"), type: "time" });
  certainty.addEventListener("change", () => { time.disabled = certainty.value === "unknown"; });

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
  if (!v("date")) throw new Error(`${who}: ` + both("பிறந்த தேதியை உள்ளிடுங்கள்.", "Enter the date of birth."));
  if (certainty !== "unknown" && !v("time"))
    throw new Error(`${who}: ` + both("நேரத்தை உள்ளிடுங்கள், அல்லது 'தெரியாது' என்பதைத் தேர்ந்தெடுங்கள்.",
      "Enter the time, or choose Not sure."));
  if (!place) throw new Error(`${who}: ` + both("பட்டியலிலிருந்து ஊரைத் தேர்ந்தெடுங்கள்.", "Choose the place from the list."));
  return {
    name: v("name").trim(),
    request: { date: v("date"), time: certainty === "unknown" ? null : v("time"), certainty,
      latitude: place.latitude, longitude: place.longitude, timezone: place.timezone },
  };
}

async function runMatch(e) {
  e.preventDefault();
  const error = document.getElementById("match-error");
  error.textContent = "";
  let bride, groom;
  try { bride = readPerson(ROLES[0]); groom = readPerson(ROLES[1]); }
  catch (problem) { error.textContent = problem.message; return; }
  const button = document.getElementById("match-submit");
  button.disabled = true;
  try {
    const data = await getJson("/api/match", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ bride: bride.request, groom: groom.request }),
    });
    matchResult = { ...data, names: { bride: bride.name, groom: groom.name } };
    renderMatch();
    document.getElementById("match-result").scrollIntoView({ behavior: "smooth" });
  } catch (problem) {
    error.textContent = problem.message;
  } finally {
    button.disabled = false;
  }
}

const MARK = { true: ["✓", "yes"], false: ["✗", "no"], null: ["?", "unknown"] };

function renderMatch() {
  const box = document.getElementById("match-result");
  if (!matchResult) { box.replaceChildren(); return; }
  const plain = lang === "ta" ? matchResult.plain_ta : matchResult.plain;
  const verdict = plain.verdict;
  const people = plain.people.map((p, i) => {
    const name = matchResult.names[i ? "groom" : "bride"];
    return el("div", { className: "who" },
      el("span", { className: "role" }, p.role + (name ? ` · ${name}` : "")),
      el("b", {}, p.star), el("span", {}, p.sign));
  });
  box.replaceChildren(el("div", { className: `card verdict ${verdict.key}` },
    el("div", { className: "people" }, ...people),
    el("div", { className: "score" }, el("b", {}, `${plain.matched}`), ` / 10`),
    el("h2", {}, verdict.label),
    el("p", {}, verdict.text)),
    el("div", { className: "card" },
      el("h2", {}, T("10 பொருத்தங்கள்", "The 10 Poruthams")),
      ...plain.items.map(item => {
        const [mark, cls] = MARK[item.ok];
        return el("div", { className: `porutham ${cls}` },
          el("b", { className: "mark" }, mark),
          el("div", {}, el("h3", {}, item.title, el("span", { className: "en" }, ` · ${item.title_alt}`)),
            el("p", { className: "meaning" }, item.meaning), el("p", {}, item.text)));
      })),
    el("div", { className: "card" },
      el("h2", {}, T("செவ்வாய் தோஷ ஒப்பீடு", "Sevvai dosham comparison")),
      el("p", { className: `sevvai ${plain.sevvai.outcome}` }, plain.sevvai.text)),
    el("p", { className: "note status" }, plain.status));
}

(function init() {
  const forms = document.getElementById("match-forms");
  forms.append(...ROLES.map(personForm));
  document.getElementById("match-form").addEventListener("submit", runMatch);
})();
