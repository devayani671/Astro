/* Real page addresses. Each screen has its own path (/jathagam, /rasi-palan …), so
   search engines can find every page and links can be shared. The rest of the site
   still thinks in screens ("#palan/2026-12-26"): here() gives the screen for the
   current address, go() moves to one, and both send the usual "hashchange" event.
   Old "#palan" links still work: they are turned into the path on arrival. */
const ROUTES = {
  home: "/", start: "/jathagam", kundli: "/jathagam/kundli", match: "/thirumana-porutham",
  rasi: "/rasi-porutham", palan: "/rasi-palan", newyear: "/rasi-palan-2027", calendar: "/ethirkala-palan",
  panchangam: "/panchangam", privacy: "/privacy", terms: "/terms",
};
const PAGE_TITLE = {
  home: "AstroJothidam · பாரம்பரிய வேத ஜோதிடம்",
  start: "இலவச தமிழ் ஜாதகம் · Free Tamil Jathagam | AstroJothidam",
  kundli: "உங்கள் ஜாதகம் · Your Jathagam | AstroJothidam",
  match: "திருமணப் பொருத்தம் · Marriage Matching | AstroJothidam",
  rasi: "ராசிப் பொருத்தம் · Rasi Matching | AstroJothidam",
  palan: "ராசி பலன் · Rasi Palan | AstroJothidam",
  newyear: "2027 புத்தாண்டு ராசி பலன் · 12 ராசிகள் · New Year Rasi Palan 2027 | AstroJothidam",
  calendar: "எதிர்காலப் பலன் · Future Forecast | AstroJothidam",
  panchangam: "இன்றைய பஞ்சாங்கம் · Today's Panchangam | AstroJothidam",
  privacy: "தனியுரிமைக் கொள்கை · Privacy Policy | AstroJothidam",
  terms: "பயன்பாட்டு விதிமுறைகள் · Terms of Use | AstroJothidam",
};

/* "palan/2026-12-26" or "#palan" -> "/rasi-palan/2026-12-26" */
function pathOf(route) {
  const [view, ...rest] = String(route).replace(/^#/, "").split("/");
  const base = ROUTES[view] || "/";
  const sub = rest.join("/");
  return sub ? `${base === "/" ? "" : base}/${sub}` : base;
}

/* "/rasi-palan/2026-12-26" -> "palan/2026-12-26" */
function routeOfPath(pathname) {
  const path = pathname.replace(/\/+$/, "") || "/";
  let view = "home", base = "";
  for (const [name, p] of Object.entries(ROUTES)) {
    if (p !== "/" && (path === p || path.startsWith(p + "/")) && p.length > base.length) { view = name; base = p; }
  }
  const sub = base ? path.slice(base.length + 1) : "";
  return view + (sub ? "/" + sub : "");
}

/* the screen for this address, written the old way: "#view/sub" */
function here() {
  const hash = location.hash.slice(1);
  return hash.split("/")[0] in ROUTES ? `#${hash}` : `#${routeOfPath(location.pathname)}`;
}

// the 12 rasi pages (/rasi-palan/mesham …), with their names for the page title
const RASI_PAGES = { mesham: ["மேஷம்", "Mesham"], rishabam: ["ரிஷபம்", "Rishabam"], mithunam: ["மிதுனம்", "Mithunam"],
  kadagam: ["கடகம்", "Kadagam"], simmam: ["சிம்மம்", "Simmam"], kanni: ["கன்னி", "Kanni"], thulam: ["துலாம்", "Thulam"],
  viruchigam: ["விருச்சிகம்", "Viruchigam"], dhanusu: ["தனுசு", "Dhanusu"], magaram: ["மகரம்", "Magaram"],
  kumbam: ["கும்பம்", "Kumbam"], meenam: ["மீனம்", "Meenam"] };

function setPageTitle() {
  const page = here().slice(1).split("/")[0] || "home";
  const named = RASI_PAGES[(here().split("/")[1] || "").toLowerCase()], rasi = page === "palan" && named;
  if (page === "newyear" && named) {
    document.title = `${named[0]} ராசி பலன் 2027 · ${named[1]} Rasi Palan 2027 | AstroJothidam`;
    return;
  }
  if (rasi) {
    const d = new Date(Date.now() + 19800e3), year = d.getUTCFullYear() + (d.getUTCMonth() === 11 ? 1 : 0);
    document.title = `${rasi[0]} ராசி பலன் · இன்று, ${year} · ${rasi[1]} Rasi Palan | AstroJothidam`;
    return;
  }
  document.title = page === "home" || !PAGE_TITLE[page]   // the other titles carry both languages already
    ? (document.documentElement.lang === "en" ? "AstroJothidam · Traditional Vedic astrology" : PAGE_TITLE.home)
    : PAGE_TITLE[page];
}

function go(route, replace = false) {
  const path = pathOf(route);
  if (path !== location.pathname || location.hash) history[replace ? "replaceState" : "pushState"](null, "", path);
  dispatchEvent(new HashChangeEvent("hashchange"));
  // like a # link used to: bring the screen's top into view
  const target = document.getElementById(String(route).replace(/^#/, ""));
  if (target) target.scrollIntoView();
}

(() => {
  // an old "#palan" address: show it as "/rasi-palan"
  const hash = location.hash.slice(1);
  if (hash.split("/")[0] in ROUTES) history.replaceState(null, "", pathOf(hash) + location.search);
  setPageTitle();
  addEventListener("hashchange", setPageTitle);
  addEventListener("popstate", () => dispatchEvent(new HashChangeEvent("hashchange")));
  // links to a screen move there without reloading the page
  document.addEventListener("click", e => {
    const a = e.target.closest && e.target.closest("a[href]");
    if (!a || e.defaultPrevented || e.button || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    if (a.target && a.target !== "_self" || a.hasAttribute("download") || a.hasAttribute("data-suggest")) return;
    const href = a.getAttribute("href");
    let route = null;
    if (href.startsWith("#")) {
      if (href.slice(1).split("/")[0] in ROUTES) route = href.slice(1);
    } else {
      const url = new URL(a.href, location.href);
      if (url.origin !== location.origin || /\.\w+$/.test(url.pathname) || /^\/(api|admin)\b/.test(url.pathname)) return;
      route = routeOfPath(url.pathname);
    }
    if (route === null) return;
    e.preventDefault();
    go(route);
  }, true);
})();
