/* The daily share card ("இனிய காலை வணக்கம்"): one 1200x1312 SVG picture filled from
   /api/card. The preview on the page and the saved / shared PNG are the same picture.
   The deity picture comes from img/deities/<deity>.jpg (or .png); when a deity has no
   picture yet, a drawn gold emblem is shown instead. Needs `lang` from app.js. */
const PalanCard = (() => {
  const W = 1200, H = 1312;
  const GOLD = "#F2C45A", DEEP = "#7A0A1E", INK = "#5C0319", CREAM = "#FFF4DC";
  const LINE = "#B8771A";                         // gold lines and drawings on the light background
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  const MONTH = { ta: ["ஜனவரி", "பிப்ரவரி", "மார்ச்", "ஏப்ரல்", "மே", "ஜூன்", "ஜூலை", "ஆகஸ்ட்", "செப்டம்பர்", "அக்டோபர்", "நவம்பர்", "டிசம்பர்"],
    en: ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"] };

  /* ---------- small drawings ---------- */
  const g = (d, w = 5, c = LINE) => `<path d="${d}" fill="none" stroke="${c}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round"/>`;
  const LOTUS = (c, w) => g("M0 -26C10 -15 11 -3 0 8C-11 -3 -10 -15 0 -26Z", w, c) + g("M-7 -13C-16 -17 -24 -15 -27 -11C-25 1 -14 9 0 10C14 9 25 1 27 -11C24 -15 16 -17 7 -13", w, c) + g("M-16 16Q0 21 16 16", w, c);
  const BELL = `<path d="M0 -6V-40" stroke="${LINE}" stroke-width="2.5"/>${g("M-6 -6H6", 4)}<path d="M-20 26C-20 6 -14 -6 0 -6C14 -6 20 6 20 26H26V32H-26V26Z" fill="url(#gold)" stroke="#A86A12" stroke-width="1.5"/><circle cy="38" r="5" fill="url(#gold)"/>`;
  const CORNER = `<g fill="none" stroke="${LINE}" stroke-width="3.5" stroke-linecap="round">
    <path d="M10 120V30Q10 10 30 10H120"/><path d="M24 96C24 50 50 24 96 24"/><path d="M30 30C60 34 76 52 70 78C64 100 40 96 42 78C44 64 60 64 60 74"/>
    <path d="M96 24C110 30 112 46 100 50C90 52 88 40 96 38"/><path d="M24 96C30 110 46 112 50 100C52 90 40 88 38 96"/></g>`;
  const icon = {
    cal: `<rect x="-18" y="-16" width="36" height="32" rx="5" fill="none" stroke="${INK}" stroke-width="3.5"/><path d="M-18 -6H18M-9 -21V-11M9 -21V-11" stroke="${INK}" stroke-width="3.5" stroke-linecap="round"/><g fill="${INK}"><circle cx="-6" cy="3" r="2.5"/><circle cx="3" cy="3" r="2.5"/><circle cx="-1" cy="10" r="2.5"/></g>`,
    moon: `<path d="M8 -20A20 20 0 1 0 20 10A16 16 0 0 1 8 -20Z" fill="none" stroke="${DEEP}" stroke-width="3.5" stroke-linejoin="round"/>`,
    star: `<path d="M0 -20L6 -6L21 -6L9 3L13 18L0 9L-13 18L-9 3L-21 -6L-6 -6Z" fill="none" stroke="${DEEP}" stroke-width="3.2" stroke-linejoin="round"/>`,
    clock: `<circle r="17" fill="none" stroke="${GOLD}" stroke-width="3.5"/><path d="M0 -9V0L7 5" stroke="${GOLD}" stroke-width="3.5" fill="none" stroke-linecap="round"/>`,
    sunrise: `<path d="M-28 14H28M-16 14A16 16 0 0 1 16 14" fill="none" stroke="${DEEP}" stroke-width="3.5" stroke-linecap="round"/><path d="M0 -14V-6M-16 -8L-11 -2M16 -8L11 -2M-26 4H-20M20 4H26" stroke="${DEEP}" stroke-width="3" stroke-linecap="round"/>`,
    ban: `<circle r="18" fill="none" stroke="${DEEP}" stroke-width="3.5"/><path d="M-12 12L12 -12" stroke="${DEEP}" stroke-width="3.5" stroke-linecap="round"/>`,
    lamp: `<path d="M-30 6H30C26 20 14 26 0 26C-14 26 -26 20 -30 6Z" fill="#E8A33A" stroke="${DEEP}" stroke-width="2.5"/><path d="M0 2C-9 -8 -6 -18 0 -30C6 -18 9 -8 0 2Z" fill="#F4B63F" stroke="${DEEP}" stroke-width="2.5"/><path d="M-12 26L-18 34H18L12 26" fill="none" stroke="${DEEP}" stroke-width="2.5"/>`,
    hands: `<path d="M-1 26V-4C-1 -14 -4 -22 -9 -28C-14 -20 -16 -8 -16 4L-20 26Z" fill="url(#gold)" stroke="#B9801C" stroke-width="1.6"/><path d="M1 26V-4C1 -14 4 -22 9 -28C14 -20 16 -8 16 4L20 26Z" fill="url(#gold)" stroke="#B9801C" stroke-width="1.6"/><path d="M-22 26H22V32H-22Z" fill="#B9801C"/>`,
    sun: `<path d="M-46 0A46 46 0 0 1 46 0Z" fill="url(#sunf)"/>${[-70, -45, -20, 20, 45, 70].map(a => { const r = a * Math.PI / 180; return `<path d="M${(56 * Math.sin(r)).toFixed(1)} ${(-56 * Math.cos(r)).toFixed(1)}L${(74 * Math.sin(r)).toFixed(1)} ${(-74 * Math.cos(r)).toFixed(1)}" stroke="#E8891F" stroke-width="7" stroke-linecap="round"/>`; }).join("")}<path d="M0 -58V-78" stroke="#E8891F" stroke-width="7" stroke-linecap="round"/>`,
    flourish: `<path d="M-30 0C-20 -14 -6 -14 0 0C6 14 20 14 30 0M-30 0C-20 14 -6 14 0 0C6 -14 20 -14 30 0" fill="none" stroke="#C8862B" stroke-width="2.5"/><circle r="4" fill="#C8862B"/>`,
  };

  /* Gold emblems used when a deity has no picture yet (240-unit box, centre 0,0). */
  const E = {};
  E.murugan = g("M0 -104C34 -64 36 -14 0 30C-36 -14 -34 -64 0 -104Z", 6) + g("M0 -92V22", 3) + g("M-26 36H26M0 30V112", 6) + g("M-18 48H18", 4);
  E.shiva = g("M0 -110V118", 6) + g("M-52 -52C-52 -8 -34 14 0 14C34 14 52 -8 52 -52", 6) + g("M-52 -52L-64 -78M52 -52L64 -78M0 -110L-12 -90M0 -110L12 -90", 5) +
    g("M-46 52H46M-38 68H38M-30 84H30", 5) + `<path d="M-92 -86a34 34 0 1 0 40 40a26 26 0 0 1 -40 -40z" fill="${LINE}"/>`;
  E.perumal = `<circle r="86" fill="none" stroke="${LINE}" stroke-width="6"/><circle r="22" fill="none" stroke="${LINE}" stroke-width="5"/>` +
    [...Array(12)].map((_, i) => { const a = i * Math.PI / 6; return g(`M${(22 * Math.cos(a)).toFixed(1)} ${(22 * Math.sin(a)).toFixed(1)}L${(86 * Math.cos(a)).toFixed(1)} ${(86 * Math.sin(a)).toFixed(1)}`, 4) +
      g(`M${(86 * Math.cos(a - .1)).toFixed(1)} ${(86 * Math.sin(a - .1)).toFixed(1)}L${(108 * Math.cos(a)).toFixed(1)} ${(108 * Math.sin(a)).toFixed(1)}L${(86 * Math.cos(a + .1)).toFixed(1)} ${(86 * Math.sin(a + .1)).toFixed(1)}`, 4); }).join("");
  E.ganesha = g("M-34 -78C-12 -104 12 -104 34 -78", 6) + g("M-34 -78L-24 -112L0 -92L24 -112L34 -78", 5) +
    g("M-34 -70C-96 -86 -122 -20 -92 24C-70 52 -44 36 -36 14M34 -70C96 -86 122 -20 92 24C70 52 44 36 36 14", 6) +
    g("M-36 -70C-52 -30 -40 6 -22 28M36 -70C52 -30 40 6 22 28", 6) + g("M-16 -20C-16 40 -34 70 -10 100C6 116 30 100 26 82C22 66 10 74 12 84", 7) + g("M-26 34L-48 70", 6) +
    `<g fill="${LINE}"><circle cx="-24" cy="-40" r="6"/><circle cx="24" cy="-40" r="6"/></g>`;
  E.amman = g("M0 -92C34 -52 38 -4 0 40C-38 -4 -34 -52 0 -92Z", 6) + g("M-34 -46C-80 -56 -108 -30 -104 -6C-96 34 -48 62 0 60M34 -46C80 -56 108 -30 104 -6C96 34 48 62 0 60", 6) +
    g("M-72 70C-40 104 40 104 72 70", 5) + `<circle cy="-30" r="9" fill="#E8463A"/>`;
  E.surya = `<circle r="56" fill="${LINE}"/>` + [...Array(16)].map((_, i) => { const a = i * Math.PI / 8; return g(`M${(72 * Math.cos(a)).toFixed(1)} ${(72 * Math.sin(a)).toFixed(1)}L${(104 * Math.cos(a)).toFixed(1)} ${(104 * Math.sin(a)).toFixed(1)}`, 7); }).join("");
  E.venkatesa = E.perumal;
  E.guru = g("M-70 100H70M-56 100V40H56V100M-70 40H70L0 -10Z", 6) + `<circle cy="-56" r="30" fill="none" stroke="${LINE}" stroke-width="6"/>` + g("M-20 70H20", 5);
  E.pitru = g("M-60 60H60C54 86 30 100 0 100C-30 100 -54 86 -60 60Z", 6) + `<path d="M0 50C-22 26 -14 0 0 -36C14 0 22 26 0 50Z" fill="${LINE}"/>` + g("M-80 -70A90 90 0 0 1 -30 -96", 4);

  /* ---------- the picture ---------- */
  const pictures = {};                              // deity -> data URL, or null when none exists
  const pending = {};                               // deity -> the search under way, so two callers share one answer

  function findPicture(deity) {
    if (deity in pictures) return Promise.resolve(pictures[deity]);
    return pending[deity] || (pending[deity] = lookUp(deity).finally(() => { delete pending[deity]; }));
  }
  async function lookUp(deity) {
    for (const ext of ["jpg", "png", "webp"]) {
      try {
        const r = await fetch(`/img/deities/${deity}.${ext}`);
        if (!r.ok || !(r.headers.get("content-type") || "").startsWith("image/")) continue;
        const b = await r.blob();
        const url = await new Promise(ok => { const f = new FileReader(); f.onload = () => ok(f.result); f.readAsDataURL(b); });
        const img = new Image();
        await new Promise(ok => { img.onload = img.onerror = ok; img.src = url; });
        pictures[deity] = { url, w: img.naturalWidth || 754, h: img.naturalHeight || 396 };
        break;
      } catch (e) { /* try the next type */ }
    }
    if (!(deity in pictures)) pictures[deity] = null;
    return pictures[deity];
  }

  function clockTxt(iso, en) {                      // "2026-12-23T10:47+05:30" -> "காலை 10:47" / "10:47 am"
    const h = +iso.slice(11, 13), m = iso.slice(14, 16), hh = h % 12 || 12;
    if (en) return `${hh}:${m} ${h < 12 ? "am" : "pm"}`;
    const word = h < 4 ? "பின்னிரவு" : h < 12 ? "காலை" : h < 16 ? "பிற்பகல்" : h < 19 ? "மாலை" : "இரவு";
    return `${word} ${hh}:${m}`;
  }
  function period(iso, en) {                        // the part of day a window starts in
    const h = +iso.slice(11, 13);
    return en ? (h < 12 ? "Morning" : h < 16 ? "Afternoon" : h < 19 ? "Evening" : "Night")
      : (h < 12 ? "காலை" : h < 16 ? "பிற்பகல்" : h < 19 ? "மாலை" : "இரவு");
  }
  const slot = r => r.replace(/(\d+):(\d+)-(\d+):(\d+)/, (_, a, b, c, d) => `${(+a) % 12 || 12}:${b} – ${(+c) % 12 || 12}:${d}`);

  /* A card with its four corners cut in (the date card). */
  function notched(x, y, w, h, r, fill, stroke, sw, extra) {
    const d = `M${x + r} ${y}H${x + w - r}A${r} ${r} 0 0 0 ${x + w} ${y + r}V${y + h - r}A${r} ${r} 0 0 0 ${x + w - r} ${y + h}H${x + r}A${r} ${r} 0 0 0 ${x} ${y + h - r}V${y + r}A${r} ${r} 0 0 0 ${x + r} ${y}Z`;
    return `<path d="${d}" fill="${fill}" stroke="${stroke}" stroke-width="${sw}" ${extra}/>`;
  }
  /* A small picture at the right of the "today's special" row: the full moon (with
     clouds) on Pournami, a dark moon on Amavasai. */
  function specialArt(sp) {
    const keys = sp.map(x => x.key);
    const clouds = `<g fill="#FFFFFF" opacity=".75"><ellipse cx="-70" cy="26" rx="46" ry="14"/><ellipse cx="-40" cy="18" rx="28" ry="16"/><ellipse cx="66" cy="28" rx="44" ry="12"/><ellipse cx="42" cy="20" rx="24" ry="14"/></g>`;
    if (keys.includes("moon"))
      return `<g transform="translate(1010 1036)"><circle r="58" fill="url(#moonglow)"/>${clouds}<circle r="38" fill="url(#moonface)"/><g fill="#D9CFB8" opacity=".55"><circle cx="-12" cy="-10" r="7"/><circle cx="10" cy="8" r="9"/><circle cx="-4" cy="18" r="4"/><circle cx="16" cy="-14" r="4"/></g></g>`;
    if (keys.includes("newmoon"))
      return `<g transform="translate(1010 1036)">${clouds}<circle r="36" fill="#3A2A30" stroke="#B9801C" stroke-width="2"/><path d="M-6 -34A36 36 0 0 1 -6 34A44 44 0 0 0 -6 -34Z" fill="#E9DDBF" opacity=".5"/></g>`;
    return "";
  }

  /* Text that must fit a width gets data-fit; fit() shrinks it once it is on the page. */
  const T = (x, y, size, text, o = {}) => `<text x="${x}" y="${y}" font-size="${size}" font-weight="${o.w || 700}" fill="${o.fill || INK}"${o.anchor ? ` text-anchor="${o.anchor}"` : ""}${o.fit ? ` data-fit="${o.fit}"` : ""}>${text}</text>`;

  function svg(c, en = lang === "en", fonts = "") {
    const L = (a, b) => (en ? b : a);
    if (!c) return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}"><rect width="${W}" height="${H}" fill="#FCE6C4"/></svg>`;
    const d = new Date(c.date + "T00:00:00");
    const pic = pictures[c.deity];
    let art;
    if (pic && pic.w / pic.h > 1.5) {                // a wide picture fills the whole space beside the date
      art = `<image href="${pic.url}" x="445" y="72" width="754" height="396" preserveAspectRatio="xMidYMid slice" mask="url(#artfade)"/>`;
    } else if (pic) {                                 // an upright picture: a soft-edged panel on a glow
      const h = 410, w = Math.min(640, Math.round(h * pic.w / pic.h)), x = Math.round(795 - w / 2);
      art = `<circle cx="795" cy="285" r="270" fill="url(#halo)"/>
        <mask id="feather"><rect x="${x + 20}" y="100" width="${w - 40}" height="${h - 64}" rx="30" fill="#fff" filter="url(#blur)"/></mask>
        <image href="${pic.url}" x="${x}" y="80" width="${w}" height="${h}" preserveAspectRatio="xMidYMid slice" mask="url(#feather)"/>`;
    } else {
      art = `<g transform="translate(800 275)"><circle r="190" fill="url(#halo)"/><g transform="scale(1.1)">${E[c.deity] || E.pitru}</g></g>`;
    }
    const end = iso => L(`(${clockTxt(iso, false)} வரை)`, `(till ${clockTxt(iso, true)})`);
    const ti = c.tithi, st = c.star;
    const sp = c.specials || [];
    /* No special day: just the deity's worship ("தட்சிணாமூர்த்தி வழிபாடு"); the weekday is already on the card. */
    const ww = c.weekday_worship;
    const special = sp.length ? sp.map(s => L(s.ta, s.en)).join(" · ")
      : L(ww.ta.split("–").pop().replace(/\s*\([^)]*\)/g, "").trim(), (s => s[0].toUpperCase() + s.slice(1))(ww.en.split(":").pop().replace(/\s*\([^)]*\)/g, "").trim()));
    const blessing = L(c.blessing.ta, c.blessing.en);
    const corners = [[0, 0, ""], [W, 0, "scale(-1 1)"], [0, H, "scale(1 -1)"], [W, H, "scale(-1 -1)"]]
      .map(([x, y, s]) => `<g transform="translate(${x} ${y}) ${s} translate(14 14)">${CORNER}</g>`).join("");
    const bells = [[92, 108], [56, 170], ...(pic && pic.w / pic.h > 1.5 ? [] : [[W - 92, 108], [W - 56, 170]])].map(([x, y]) => `<g transform="translate(${x} ${y})">${BELL}</g><path d="M${x} 16V${y - 40}" stroke="${LINE}" stroke-width="1.5"/>`).join("");
    const pill = (x, y, w, h, fill = "url(#cream)", stroke = "#DDA24A", r = h / 2) =>
      `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${r}" fill="${fill}" stroke="${stroke}" stroke-width="3" filter="url(#shadow)"/>`;
    const rise = c.sunrise, set = c.sunset;

    return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}" width="${W}" height="${H}" font-family="'Av Digits','Mukta Malar','Noto Sans Tamil','Nirmala UI',sans-serif">
<style>${fonts}</style>
<defs>
  <radialGradient id="bg" cx=".55" cy=".3" r=".95"><stop offset="0" stop-color="#FFF8EA"/><stop offset=".55" stop-color="#FCE6C4"/><stop offset="1" stop-color="#F4CB95"/></radialGradient>
  <linearGradient id="cream" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFFAEF"/><stop offset="1" stop-color="#FBE4B6"/></linearGradient>
  <linearGradient id="pink" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFF1EA"/><stop offset="1" stop-color="#F8D3C8"/></linearGradient>
  <linearGradient id="gold" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFE7A0"/><stop offset=".5" stop-color="#F2C14E"/><stop offset="1" stop-color="#B9801C"/></linearGradient>
  <linearGradient id="wine" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8E0F2C"/><stop offset="1" stop-color="#5E0618"/></linearGradient>
  <linearGradient id="sunf" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFD25A"/><stop offset="1" stop-color="#F29A22"/></linearGradient>
  <radialGradient id="halo"><stop offset="0" stop-color="#FFFFFF" stop-opacity=".85"/><stop offset=".55" stop-color="#FFE3A8" stop-opacity=".45"/><stop offset="1" stop-color="#FFE3A8" stop-opacity="0"/></radialGradient>
  <linearGradient id="fadeL" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#000"/><stop offset=".12" stop-color="#fff"/></linearGradient>
  <mask id="artfade"><rect x="445" y="72" width="754" height="396" fill="url(#fadeL)"/></mask>
  <linearGradient id="green" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#F7FCEB"/><stop offset="1" stop-color="#DDEFC2"/></linearGradient>
  <radialGradient id="moonface" cx=".4" cy=".35"><stop offset="0" stop-color="#FFFDF4"/><stop offset=".7" stop-color="#F1EAD6"/><stop offset="1" stop-color="#D8CCB0"/></radialGradient>
  <radialGradient id="moonglow"><stop offset=".55" stop-color="#FFF3D0" stop-opacity=".9"/><stop offset="1" stop-color="#FFF3D0" stop-opacity="0"/></radialGradient>
  <linearGradient id="goldtext" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#A8183A"/><stop offset="1" stop-color="#6E0A20"/></linearGradient>
  <filter id="blur" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="16"/></filter>
  <filter id="shadow" x="-5%" y="-20%" width="110%" height="150%"><feDropShadow dx="0" dy="3" stdDeviation="4" flood-color="#8A4A10" flood-opacity=".25"/></filter>
</defs>
<rect width="${W}" height="${H}" fill="url(#bg)"/>
${art}
<rect x="10" y="10" width="${W - 20}" height="${H - 20}" rx="18" fill="none" stroke="${LINE}" stroke-width="3"/>
<rect x="24" y="24" width="${W - 48}" height="${H - 48}" rx="12" fill="none" stroke="${LINE}" stroke-width="1.2" opacity=".6"/>
${corners}${bells}
<g transform="translate(176 46) scale(1.25)">${LOTUS(LINE, 3)}</g>
${T(228, 62, 46, "AstroJothidam", { fill: DEEP, fit: 330 })}
<path d="M584 24V66" stroke="${LINE}" stroke-width="2.5"/>
${T(616, 54, 27, L("பாரம்பரிய வேத ஜோதிடம்", "Traditional Vedic astrology"), { fill: "#6A3A1E", w: 600, fit: 420 })}
<path d="M150 80H1050" stroke="url(#gold)" stroke-width="2"/>

${notched(97, 133, 390, 307, 30, "url(#cream)", "#DDA24A", 4, 'filter="url(#shadow)"')}
${notched(109, 145, 366, 283, 24, "none", "#E3B25A", 1.5, "")}
<g transform="translate(217 200) scale(1.45)">${icon.cal}</g>
${T(335, 237, 100, d.getDate(), { anchor: "middle" })}
${T(292, 287, 40, `${L(MONTH.ta[d.getMonth()], MONTH.en[d.getMonth()])} ${d.getFullYear()}`, { anchor: "middle", fit: 330 })}
<rect x="137" y="311" width="313" height="74" rx="37" fill="url(#wine)"/>
${T(293, 360, 34, L(`${c.vara.name_ta} கிழமை`, c.vara.name), { anchor: "middle", fill: CREAM, fit: 270 })}
<path d="M200 413H268M318 413H386" stroke="#B9801C" stroke-width="2"/><g transform="translate(293 412) scale(.55)">${LOTUS("#B9801C", 3.5)}</g>

<g transform="translate(150 540) scale(1.25)">${LOTUS(LINE, 3.2)}</g><g transform="translate(1050 540) scale(1.25)">${LOTUS(LINE, 3.2)}</g>
${T(600, 564, 78, L("இனிய காலை வணக்கம்", "Good Morning"), { anchor: "middle", fill: "url(#goldtext)", fit: 700 }).replace("<text ", '<text filter="url(#shadow)" ')}

${pill(78, 614, 1044, 98, "url(#cream)", "#DDA24A", 24)}
<path d="M585 630V696" stroke="#7A0A1E" stroke-width="2"/>
<g transform="translate(168 662) scale(1.2)">${icon.moon}</g>
${T(358, 655, 31, `${L("திதி", "Tithi")}  :  ${esc(L(ti.name_ta, ti.name))}`, { anchor: "middle", fit: 330 })}
${T(372, 692, 22, esc(end(ti.ends)), { anchor: "middle", w: 600, fill: "#5B3A2A", fit: 300 })}
<g transform="translate(680 662) scale(1.2)">${icon.star}</g>
${T(908, 655, 31, `${L("நட்சத்திரம்", "Star")}  :  ${esc(L(st.name_ta, st.name))}`, { anchor: "middle", fit: 360 })}
${T(908, 692, 22, esc(end(st.ends)), { anchor: "middle", w: 600, fill: "#5B3A2A", fit: 300 })}

${pill(88, 762, 1022, 116, "url(#green)", "#DDA24A", 30)}
${pill(413, 728, 372, 68, "url(#wine)", GOLD, 34)}
<g transform="translate(493 762)">${icon.clock}</g>
${T(640, 775, 36, L("நல்ல நேரம்", "Good time"), { anchor: "middle", fill: GOLD, fit: 230 })}
<path d="M598 800V858" stroke="#7A0A1E" stroke-width="2"/>
${[0, 1].map(i => {
  const w = (c.nalla_neram || [])[i], x = i ? 695 : 205;
  const txt = w ? `${period(w.start, en)}  :  ${slot(w.start.slice(11, 16) + "-" + w.end.slice(11, 16))}` : "—";
  return `<g transform="translate(${x} 828)">${icon.sunrise}</g>${T(x + 60, 840, 32, txt, { fit: 330 })}`;
}).join("")}

${pill(86, 896, 500, 74, "url(#pink)", "#EFB7A6", 24)}
<g transform="translate(152 933) scale(1.15)">${icon.ban}</g>
${T(370, 944, 31, `${L("ராகு காலம்", "Rahu kalam")}  :  ${slot(c.rahu)}`, { anchor: "middle", fit: 360 })}
${pill(612, 896, 502, 74, "url(#pink)", "#EFB7A6", 24)}
<g transform="translate(684 933) scale(1.15)">${icon.ban}</g>
${T(898, 944, 31, `${L("எமகண்டம்", "Yamagandam")}  :  ${slot(c.ema)}`, { anchor: "middle", fit: 360 })}

${pill(75, 988, 1050, 96, "url(#cream)", "#DDA24A", 24)}
<g transform="translate(155 1036) scale(1.15)">${icon.lamp}</g>
<rect x="214" y="1007" width="314" height="58" rx="29" fill="url(#gold)" stroke="#B9801C" stroke-width="2"/>
${T(371, 1046, 30, L("இன்றைய விசேஷம்", "Today’s special"), { anchor: "middle", fit: 280 })}
<path d="M571 1006V1066" stroke="#7A0A1E" stroke-width="2"/>
${specialArt(sp)}
${T(612, 1049, 36, esc(special), { fit: sp.some(x => x.key === "moon" || x.key === "newmoon") ? 330 : 450 })}

<path d="M84 1150H150M1050 1150H1116" stroke="#C8862B" stroke-width="2"/>
<g transform="translate(150 1150)">${icon.flourish}</g><g transform="translate(1050 1150)">${icon.flourish}</g>
<path d="M200 1112H1000L1022 1150L1000 1188H200L178 1150Z" fill="url(#wine)" stroke="${GOLD}" stroke-width="3" filter="url(#shadow)"/>
<text x="262" y="1166" font-size="44" text-anchor="middle" font-family="'Segoe UI Emoji','Apple Color Emoji','Noto Color Emoji',sans-serif">\u{1F64F}</text>
${T(640, 1162, 32, esc(blessing), { anchor: "middle", fill: CREAM, w: 600, fit: 600 })}

<path d="M130 1250H440M760 1250H1070" stroke="url(#gold)" stroke-width="2.5"/>
<path d="M440 1250l8 -6l8 6l-8 6z M744 1250l8 -6l8 6l-8 6z" fill="${LINE}"/>
${T(600, 1262, 34, "astrojothidam.in", { anchor: "middle", fill: DEEP, fit: 270 })}
</svg>`;
  }

  /* Shrink any text that is wider than its data-fit width. Run after the SVG is on the page. */
  /* Starts from the original size each time, so it can run again once the fonts arrive. */
  function fit(svgEl) {
    svgEl.querySelectorAll("[data-fit]").forEach(t => {
      if (!t.dataset.size) t.dataset.size = t.getAttribute("font-size");
      t.setAttribute("font-size", t.dataset.size);
      const max = +t.dataset.fit, w = t.getComputedTextLength();
      if (w > max) t.setAttribute("font-size", (t.dataset.size * max / w).toFixed(1));
    });
  }
  /* The card's fonts load only when first used, so ask for them before measuring. */
  const FONTS_READY = () => Promise.all(["600", "700"].map(w => document.fonts.load(`${w} 40px "Mukta Malar"`, "அa1"))).catch(() => {}).then(() => document.fonts.ready);

  let fontCss = "";
  const FONT_FILES = [["Mukta Malar", 600, "mukta-600-latin", "U+0000-00FF,U+2013-2014,U+2018-201D"], ["Mukta Malar", 600, "mukta-600-tamil", "U+0964-0965,U+0B82-0BFA,U+200C-200D"],
    ["Mukta Malar", 700, "mukta-700-latin", "U+0000-00FF,U+2013-2014,U+2018-201D"], ["Mukta Malar", 700, "mukta-700-tamil", "U+0964-0965,U+0B82-0BFA,U+200C-200D"],
    ["Av Digits", 600, "digits-600-latin", "U+0030-003A"], ["Av Digits", 700, "digits-700-latin", "U+0030-003A"]];
  async function fontStyle() {
    if (fontCss) return fontCss;
    const parts = await Promise.all(FONT_FILES.map(async ([fam, w, file, range]) => {
      const b = await (await fetch(`/fonts/${file}.woff2`)).blob();
      const url = await new Promise(ok => { const r = new FileReader(); r.onload = () => ok(r.result); r.readAsDataURL(b); });
      return `@font-face{font-family:"${fam}";font-weight:${w};src:url(${url}) format("woff2");unicode-range:${range}}`;
    }));
    return (fontCss = parts.join(""));
  }

  /* PNG of the picture now on the page (already fitted), with the fonts built in. */
  async function png(svgEl) {
    await FONTS_READY();
    fit(svgEl);
    const copy = svgEl.cloneNode(true);
    copy.querySelector("style").textContent = await fontStyle();
    const url = URL.createObjectURL(new Blob([new XMLSerializer().serializeToString(copy)], { type: "image/svg+xml" }));
    const img = new Image();
    await new Promise((ok, bad) => { img.onload = ok; img.onerror = bad; img.src = url; });
    const cv = document.createElement("canvas"); cv.width = W; cv.height = H;
    cv.getContext("2d").drawImage(img, 0, 0);
    URL.revokeObjectURL(url);
    return new Promise(ok => cv.toBlob(ok, "image/png"));
  }
  /* Put today's card, with Save and WhatsApp buttons, into `host`.
     "?card=2026-12-24" in the address shows another day (handy for checking). */
  function mount(host) {
    const tt = (a, b) => (lang === "en" ? b : a);
    const icon = d => `<svg viewBox="0 0 24 24" aria-hidden="true">${d}</svg>`;
    let card = null;
    function draw() {
      host.innerHTML = `<div class="pc-card">${svg(card)}</div>
        <div class="pc-actions"><button type="button" class="wa">${icon('<path d="M4 20l1.5-4.5A8 8 0 1 1 9 19z"/>')}${tt("WhatsApp-ல் பகிர்", "Share on WhatsApp")}</button>
          <button type="button" class="dl">${icon('<path d="M12 4v11M7 11l5 5 5-5M5 20h14"/>')}${tt("படம் சேமி", "Save image")}</button></div>
        <p class="pc-hint" aria-live="polite"></p>`;
      const el = host.querySelector(".pc-card svg"), hint = host.querySelector(".pc-hint");
      if (card) {
        fit(el);
        FONTS_READY().then(() => fit(el));
        document.fonts.addEventListener("loadingdone", () => fit(el), { once: true });
      }
      const file = async () => new File([await png(el)], `astrojothidam-${card ? card.date : "today"}.png`, { type: "image/png" });
      const save = f => { const a = document.createElement("a"); a.href = URL.createObjectURL(f); a.download = f.name; a.click(); };
      host.querySelector(".dl").onclick = async () => {
        if (!card) return;
        save(await file()); hint.textContent = tt("படம் சேமிக்கப்பட்டது.", "Image saved.");
      };
      host.querySelector(".wa").onclick = async () => {
        if (!card) return;
        const f = await file(), text = tt("இன்றைய சிறப்புகள் · AstroJothidam", "Today’s highlights · AstroJothidam") + "\nhttps://astrojothidam.in/panchangam?s=share";
        if (navigator.canShare && navigator.canShare({ files: [f] })) { try { await navigator.share({ files: [f], text }); } catch (e) { /* cancelled */ } return; }
        save(f);
        hint.textContent = tt("படம் சேமிக்கப்பட்டது. WhatsApp-ல் இணைத்து அனுப்புங்கள்.", "Image saved. Attach it in WhatsApp to send.");
        window.open("https://wa.me/?text=" + encodeURIComponent(text), "_blank", "noopener");
      };
    }
    draw();
    document.querySelectorAll("[data-lang]").forEach(b => b.addEventListener("click", draw));
    const day = (new URLSearchParams(location.search).get("card") || "").match(/^\d{4}-\d{2}-\d{2}$/);
    getJson("/api/card" + (day ? `?day=${day[0]}` : "")).then(async c => {
      await findPicture(c.deity);
      card = c; draw();
    }).catch(() => {});
  }
  return { svg, fit, png, findPicture, mount };
})();
