/* AstroJothidam: today's panchangam behind temple doors, with a daily card to share.
   Load after home.js and palan-card.js. Uses /api/card, img/deities, fonts and temples.json.
   Yogam, karanam, chandrashtamam, soolam and the do / avoid lists are worked out here (see DO_STAR and guide).
   /api/card may also send  todo: {ta:[...],en:[...]},  avoid: {ta:[...],en:[...]}  or  temples: [...]  to replace them. */
(() => {
  const sec = document.querySelector("#home .av-today"), old = sec && sec.querySelector(".av-today-grid");
  if (!old || typeof PalanCard === "undefined") return;
  const tt = (ta, en) => (lang === "en" ? en : ta);
  /* "today" words only on today's card; a card for another date says it plainly */
  const istToday = () => new Date(Date.now() + 19800e3).toISOString().slice(0, 10);
  const td = (c, ta, en, taOther, enOther) => (c && c.date !== istToday() ? tt(taOther, enOther) : tt(ta, en));
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
  const two = s => s.split("|").map(x => x.split("/"));
  const DAYS = two("ஞாயிற்றுக்கிழமை/Sunday|திங்கட்கிழமை/Monday|செவ்வாய்க்கிழமை/Tuesday|புதன்கிழமை/Wednesday|வியாழக்கிழமை/Thursday|வெள்ளிக்கிழமை/Friday|சனிக்கிழமை/Saturday");
  const SHORT = "ஞாயிறு|திங்கள்|செவ்வாய்|புதன்|வியாழன்|வெள்ளி|சனி".split("|");
  const MON = two("ஜனவரி/January|பிப்ரவரி/February|மார்ச்/March|ஏப்ரல்/April|மே/May|ஜூன்/June|ஜூலை/July|ஆகஸ்ட்/August|செப்டம்பர்/September|அக்டோபர்/October|நவம்பர்/November|டிசம்பர்/December");
  const RASI = two("மேஷம்/Mesha|ரிஷபம்/Rishabha|மிதுனம்/Mithuna|கடகம்/Kataka|சிம்மம்/Simha|கன்னி/Kanni|துலாம்/Thula|விருச்சிகம்/Viruchika|தனுசு/Dhanus|மகரம்/Makara|கும்பம்/Kumbha|மீனம்/Meena");
  const STAR = two("அசுவினி/Ashwini|பரணி/Bharani|கார்த்திகை/Krittika|ரோகிணி/Rohini|மிருகசீரிடம்/Mrigashira|திருவாதிரை/Ardra|புனர்பூசம்/Punarvasu|பூசம்/Pushya|ஆயில்யம்/Ashlesha|மகம்/Magha|பூரம்/Purva Phalguni|உத்திரம்/Uttara Phalguni|அஸ்தம்/Hasta|சித்திரை/Chitra|சுவாதி/Swati|விசாகம்/Vishakha|அனுஷம்/Anuradha|கேட்டை/Jyeshtha|மூலம்/Mula|பூராடம்/Purva Ashadha|உத்திராடம்/Uttara Ashadha|திருவோணம்/Shravana|அவிட்டம்/Dhanishta|சதயம்/Shatabhisha|பூரட்டாதி/Purva Bhadrapada|உத்திரட்டாதி/Uttara Bhadrapada|ரேவதி/Revati");
  const YOGA = two("விஷ்கம்பம்/Vishkambha|பிரீதி/Priti|ஆயுஷ்மான்/Ayushman|சௌபாக்கியம்/Saubhagya|சோபனம்/Shobhana|அதிகண்டம்/Atiganda|சுகர்மம்/Sukarma|திருதி/Dhriti|சூலம்/Shula|கண்டம்/Ganda|விருத்தி/Vriddhi|துருவம்/Dhruva|வியாகாதம்/Vyaghata|ஹர்ஷணம்/Harshana|வஜ்ரம்/Vajra|சித்தி/Siddhi|வியதீபாதம்/Vyatipata|வரியான்/Variyan|பரிகம்/Parigha|சிவம்/Shiva|சித்தம்/Siddha|சாத்தியம்/Sadhya|சுபம்/Shubha|சுப்பிரம்/Shukla|பிராம்யம்/Brahma|ஐந்திரம்/Indra|வைதிருதி/Vaidhriti");
  const KARANA = two("பவம்/Bava|பாலவம்/Balava|கௌலவம்/Kaulava|தைதுலம்/Taitila|கரசை/Gara|வணிசை/Vanija|பத்திரை/Vishti|சகுனி/Shakuni|சதுஷ்பாதம்/Chatushpada|நாகவம்/Naga|கிம்ஸ்துக்னம்/Kimstughna");
  const YEARS = two("பராபவ/Parabhava|பிலவங்க/Plavanga|கீலக/Kilaka|சௌமிய/Saumya|சாதாரண/Sadharana|விரோதகிருது/Virodhakrit|பரிதாபி/Paridhavi|பிரமாதீச/Pramadicha|ஆனந்த/Ananda|ராட்சச/Rakshasa|நள/Nala|பிங்கள/Pingala|காளயுக்தி/Kalayukti|சித்தார்த்தி/Siddharthi|ரௌத்திரி/Raudri|துன்மதி/Durmati|துந்துபி/Dundubhi|ருத்ரோத்காரி/Rudhirodgari|ரக்தாட்சி/Raktakshi|குரோதன/Krodhana|அட்சய/Akshaya");   // from April 2026
  const TMON = "சித்திரை|வைகாசி|ஆனி|ஆடி|ஆவணி|புரட்டாசி|ஐப்பசி|கார்த்திகை|மார்கழி|தை|மாசி|பங்குனி".split("|");
  const RUTHU = two("வசந்த ருது/Vasantha ruthu|கிரீஷ்ம ருது/Grishma ruthu|வர்ஷ ருது/Varsha ruthu|சரத் ருது/Sharad ruthu|ஹேமந்த ருது/Hemantha ruthu|சிசிர ருது/Shishira ruthu");
  const SOOLAM = two("மேற்கு/West|கிழக்கு/East|வடக்கு/North|வடக்கு/North|தெற்கு/South|மேற்கு/West|கிழக்கு/East");
  const REMEDY = two("வெல்லம்/Jaggery|தயிர்/Curd|பால்/Milk|பால்/Milk|தைலம்/Oil|வெல்லம்/Jaggery|தயிர்/Curd");
  const NAAL = [["மேல்நோக்கு நாள்", "Upward day", "வீடு கட்ட, விதைக்க", "Building, sowing"], ["கீழ்நோக்கு நாள்", "Downward day", "கிணறு தோண்ட, உழ", "Digging, ploughing"], ["சமநோக்கு நாள்", "Level day", "வாகனம், பயணம்", "Vehicles, travel"]];
  const LOOK = [...Array(27)].map((_, i) => ([3, 5, 7, 11, 20, 21, 22, 23, 25].includes(i) ? 0 : [1, 2, 8, 9, 10, 15, 18, 19, 24].includes(i) ? 1 : 2));   // by star: up, down, level
  const MANTRA = { amman: "ஓம் சக்தி பராசக்தி", lakshmi: "ஓம் மகாலட்சுமியே நமஹ", saraswati: "ஓம் சரஸ்வத்யை நமஹ", krishna: "ஓம் நமோ பகவதே வாசுதேவாய", rama: "ஸ்ரீ ராம ஜெயம்", hanuman: "ஓம் ஆஞ்சநேயாய நமஹ", murugan: "ஓம் சரவணபவ", shiva: "ஓம் நமசிவாய", perumal: "ஓம் நமோ நாராயணாய", venkatesa: "ஓம் நமோ வெங்கடேசாய", ganesha: "ஓம் கம் கணபதயே நமஹ", surya: "ஓம் சூர்யாய நமஹ", guru: "ஓம் குருவே நமஹ", pitru: "முன்னோரை வணங்குவோம்" };
  const PAVAI = "மார்கழித் திங்கள் மதிநிறைந்த நன்னாளால்|வையத்து வாழ்வீர்காள்|ஓங்கி உலகளந்த உத்தமன்|ஆழிமழைக் கண்ணா|மாயனை மன்னு வடமதுரை மைந்தனை|புள்ளும் சிலம்பின காண்|கீசுகீசு என்றெங்கும்|கீழ்வானம் வெள்ளென்று|தூமணி மாடத்து|நோற்றுச் சுவர்க்கம்|கற்றுக் கறவை|கனைத்திளங் கற்றெருமை|புள்ளின்வாய் கீண்டானை|உங்கள் புழைக்கடை|எல்லே இளங்கிளியே|நாயகனாய் நின்ற|அம்பரமே தண்ணீரே|உந்து மதகளிற்றன்|குத்து விளக்கெரிய|முப்பத்து மூவர்|ஏற்ற கலங்கள்|அங்கண்மா ஞாலத்து|மாரி மலைமுழைஞ்சில்|அன்றிவ் வுலகம்|ஒருத்தி மகனாய்|மாலே மணிவண்ணா|கூடாரை வெல்லும்|கறவைகள் பின்சென்று|சிற்றஞ் சிறுகாலே|வங்கக் கடல் கடைந்த".split("|");
  const KURAL = [["அகர முதல எழுத்தெல்லாம் ஆதி", "பகவன் முதற்றே உலகு."], ["கற்றதனால் ஆய பயனென்கொல் வாலறிவன்", "நற்றாள் தொழாஅர் எனின்."], ["மலர்மிசை ஏகினான் மாணடி சேர்ந்தார்", "நிலமிசை நீடுவாழ் வார்."], ["வேண்டுதல் வேண்டாமை இலானடி சேர்ந்தார்க்கு", "யாண்டும் இடும்பை இல."], ["இருள்சேர் இருவினையும் சேரா இறைவன்", "பொருள்சேர் புகழ்புரிந்தார் மாட்டு."], ["பொறிவாயில் ஐந்தவித்தான் பொய்தீர் ஒழுக்க", "நெறிநின்றார் நீடுவாழ் வார்."], ["தனக்குவமை இல்லாதான் தாள்சேர்ந்தார்க் கல்லால்", "மனக்கவலை மாற்றல் அரிது."], ["அறவாழி அந்தணன் தாள்சேர்ந்தார்க் கல்லால்", "பிறவாழி நீந்தல் அரிது."], ["கோளில் பொறியின் குணமிலவே எண்குணத்தான்", "தாளை வணங்காத் தலை."], ["பிறவிப் பெருங்கடல் நீந்துவர் நீந்தார்", "இறைவன் அடிசேரா தார்."]];

  const HORAI = [["சூரியன்", "Sun", 0, "சூரி"], ["சுக்கிரன்", "Venus", 1, "சுக்"], ["புதன்", "Mercury", 1, "புத"], ["சந்திரன்", "Moon", 1, "சந்"], ["சனி", "Saturn", 0, "சனி"], ["குரு", "Jupiter", 1, "குரு"], ["செவ்வாய்", "Mars", 0, "செவ்"]];

  /* ---- time words ---- */
  const part = h => tt(h < 4 ? "இரவு" : h < 12 ? "காலை" : h < 16 ? "பிற்பகல்" : h < 19 ? "மாலை" : "இரவு", h < 12 ? "am" : "pm");
  const hm = (h, m) => (h % 12 || 12) + ":" + String(m).padStart(2, "0");
  const say = (h, t) => (lang === "en" ? t + " " + part(h) : part(h) + " " + t);
  const at = iso => { const h = +iso.slice(11, 13); return say(h, hm(h, +iso.slice(14, 16))); };
  const bare = r => { const [a, b] = r.split("-").map(x => x.split(":").map(Number)); return hm(a[0], a[1]) + " – " + hm(b[0], b[1]); };
  const span = r => say(+r.split("-")[lang === "en" ? 1 : 0].split(":")[0], bare(r));
  const win = w => w.start.slice(11, 16) + "-" + w.end.slice(11, 16);
  const dow = iso => new Date(iso + "T12:00:00").getDay();
  const dmy = (iso, year) => +iso.slice(8) + " " + tt(...MON[+iso.slice(5, 7) - 1]) + (year ? " " + iso.slice(0, 4) : "");
  const short = s => s.split("(")[0].trim();
  const ist = ms => new Date(ms + 198e5).toISOString().slice(0, 16);

  /* ---- Sun and Moon (Meeus, main terms; within about a minute of time) ---- */
  const R = Math.PI / 180, wrap = x => ((x % 360) + 360) % 360;
  const TERMS = [[0,0,1,0,6288774],[2,0,-1,0,1274027],[2,0,0,0,658314],[0,0,2,0,213618],[0,1,0,0,-185116],[0,0,0,2,-114332],[2,0,-2,0,58793],[2,-1,-1,0,57066],[2,0,1,0,53322],[2,-1,0,0,45758],[0,1,-1,0,-40923],[1,0,0,0,-34720],[0,1,1,0,-30383],[2,0,0,-2,15327],[0,0,1,2,-12528],[0,0,1,-2,10980],[4,0,-1,0,10675],[0,0,3,0,10034],[4,0,-2,0,8548],[2,1,-1,0,-7888],[2,1,0,0,-6766],[1,0,-1,0,-5163],[1,1,0,0,4987],[2,-1,1,0,4036],[2,0,2,0,3994],[4,0,0,0,3861],[2,0,-3,0,3665],[0,1,-2,0,-2689],[2,0,-1,2,-2602],[2,-1,-2,0,2390],[1,0,1,0,-2348],[2,-2,0,0,2236],[0,1,2,0,-2120],[0,2,0,0,-2069],[2,-2,-1,0,2048],[2,0,1,-2,-1773],[2,0,0,2,-1595],[4,-1,-1,0,1215],[0,0,2,2,-1110]];
  function sky(ms) {
    const T = (ms / 864e5 + 2440587.5 + 75 / 86400 - 2451545) / 36525, s = x => Math.sin(x * R);
    const L = 218.3164477 + 481267.88123421 * T - .0015786 * T * T, D = 297.8501921 + 445267.1114034 * T - .0018819 * T * T, M = 357.5291092 + 35999.0502909 * T, A = 134.9633964 + 477198.8675055 * T + .0087414 * T * T, F = 93.272095 + 483202.0175233 * T - .0036539 * T * T, E = 1 - .002516 * T;
    let q = 3958 * s(119.75 + 131.849 * T) + 1962 * s(L - F) + 318 * s(53.09 + 479264.29 * T);
    TERMS.forEach(([d, m, a, f, c]) => { q += c * Math.pow(E, Math.abs(m)) * s(d * D + m * M + a * A + f * F); });
    const sun = 280.46646 + 36000.76983 * T + (1.914602 - .004817 * T) * s(M) + .019993 * s(2 * M) + .000289 * s(3 * M) - .00569, ay = 23.853 + 1.3970 * T;
    return { yoga: wrap(sun + L + q / 1e6 - 2 * ay), elong: wrap(L + q / 1e6 - sun), moon: wrap(L + q / 1e6 - .0048 * s(125.04 - 1934.136 * T) - ay) };
  }
  /* which step (of `size` degrees) runs at time `ms`, and when it ends */
  function running(key, size, ms) {
    const at0 = Math.floor(sky(ms)[key] / size), same = t => Math.floor(sky(t)[key] / size) === at0;
    let a = ms, b = ms;
    while (same(b)) b += 36e5;
    a = b - 36e5;
    for (let i = 0; i < 12; i++) { const m = (a + b) / 2; if (same(m)) a = m; else b = m; }
    return { i: at0, end: b };
  }
  const karana = h => KARANA[h === 0 ? 10 : h > 56 ? h - 50 : (h - 1) % 7];
  function extras(c) {
    const ms = Date.parse(c.sunrise), y = running("yoga", 40 / 3, ms), k = running("elong", 6, ms), m = running("moon", 30, ms), d = dow(c.date), tm = TMON.indexOf(c.tamil.month);
    const year = +c.date.slice(0, 4) - (tm >= 9 || (tm === 8 && c.date.slice(5, 7) === "01") || (tm === 11 && +c.date.slice(5, 7) <= 4) ? 1 : 0);
    const next = c.sunrise.slice(0, 10) !== ist(m.end).slice(0, 10) ? "" : tt(`, ${at(ist(m.end))} முதல் ${RASI[(m.i + 6) % 12][0]}`, `, from ${at(ist(m.end))} ${RASI[(m.i + 6) % 12][1]}`);
    return { d, tm, year: tt(...(YEARS[year - 2026] || ["", ""])), ayana: tm >= 3 && tm <= 8 ? tt("தட்சிணாயனம்", "Dakshinayanam") : tt("உத்தராயணம்", "Uttarayanam"), ruthu: tt(...RUTHU[tm >> 1]), paksha: c.tithi.paksha === "krishna" ? tt("தேய்பிறை", "Waning moon") : tt("வளர்பிறை", "Waxing moon"),
      yoga: [tt(...YOGA[y.i]), at(ist(y.end)), tt(...YOGA[(y.i + 1) % 27])], karana: [tt(...karana(k.i)), at(ist(k.end)), tt(...karana((k.i + 1) % 60))],
      soolam: tt(...SOOLAM[d]), remedy: tt(...REMEDY[d]), naal: NAAL[LOOK[c.star.index]], ashtama: (m.i + 5) % 12, ashtamaNext: next, ashtamaStar: tt(...STAR[(c.star.index + 11) % 27]) };
  }
  function special(c) {
    if (c.specials.length) return c.specials.slice(0, 2).map(s => short(tt(s.ta, s.en))).join(", ");
    const w = tt(c.weekday_worship.ta.split("–").pop(), c.weekday_worship.en.split(":").pop()).replace(/\s*\([^)]*\)/g, "").trim();
    return w[0].toUpperCase() + w.slice(1);
  }
  function verse(c, x) {
    if (x.tm === 8 && PAVAI[c.tamil.day - 1]) return [tt(`திருப்பாவை, பாசுரம் ${c.tamil.day}`, `Thiruppavai, verse ${c.tamil.day}`), PAVAI[c.tamil.day - 1], ""];
    const k = Math.floor(Date.parse(c.date) / 864e5) % KURAL.length;
    return [tt(`திருக்குறள் ${k + 1}`, `Thirukkural ${k + 1}`), ...KURAL[k]];
  }

  /* ---- what to do and what to avoid: ask your astrologer to approve these lines ---- */
  const GOD = { amman: ["அம்மன்", "Amman"], lakshmi: ["மகாலட்சுமி", "Mahalakshmi"], saraswati: ["சரஸ்வதி", "Saraswati"], krishna: ["கிருஷ்ணர்", "Lord Krishna"], rama: ["ஸ்ரீ ராமர்", "Lord Rama"], hanuman: ["ஆஞ்சநேயர்", "Hanuman"], murugan: ["முருகன்", "Murugan"], shiva: ["சிவபெருமான்", "Lord Shiva"], perumal: ["பெருமாள்", "Perumal"], venkatesa: ["வெங்கடேசப் பெருமாள்", "Venkatesa Perumal"], ganesha: ["விநாயகர்", "Vinayagar"], surya: ["சூரிய பகவான்", "Surya"], guru: ["குரு பகவான்", "Guru Bhagavan"], pitru: ["முன்னோர்", "Ancestors"] };
  const godName = c => tt(...(GOD[c.deity] || GOD.pitru));
  const DO_DAY = two("காலையில் சூரிய வழிபாடு/Pray to the Sun in the morning|சிவனுக்கு வில்வ அர்ச்சனை/Offer vilvam to Shiva|முருகனுக்குச் செவ்வரளி மாலை/Offer red flowers to Murugan|பெருமாளுக்குத் துளசி மாலை/Offer tulsi to Perumal|குருவுக்கு நெய் விளக்கு/Light a ghee lamp for Guru|மகாலட்சுமிக்கு நெய் விளக்கு/Light a ghee lamp for Mahalakshmi|சனி பகவானுக்கு எள் தீபம்/Light a sesame lamp for Shani");
  const GRAIN = two("கோதுமை/wheat|அரிசி/rice|துவரை/toor dal|பச்சைப் பயறு/green gram|கொண்டைக் கடலை/chickpeas|மொச்சை/field beans|எள்/sesame");
  /* by the nature of the star: fixed, moving, quick, gentle, mixed, fierce, sharp */
  const NATURE = [2, 5, 4, 0, 3, 6, 1, 2, 6, 5, 5, 0, 2, 3, 1, 4, 3, 6, 6, 5, 0, 1, 1, 1, 5, 0, 3];
  const DO_STAR = two("வீடு, நிலம், விதைப்பு வேலைகள்/House, land and sowing|பயணம், வாகனம், புதிய முயற்சி/Travel, vehicles, new efforts|வியாபாரம், படிப்பு, மருத்துவம்/Business, study, treatment|புத்தாடை, கலை, நட்பு/New clothes, arts, friendship|வழக்கமான வேலைகள் மட்டும்/Routine work only|பழைய வேலைகளை முடிக்க/Finishing pending work|பழைய வேலைகளை முடிக்க/Finishing pending work");
  const DO_MONTH = { "ஆடி": ["அம்மன் கோயில் வழிபாடு", "Visit an Amman temple"], "புரட்டாசி": ["பெருமாள் கோயில் வழிபாடு", "Visit a Perumal temple"], "கார்த்திகை": ["மாலையில் வாசலில் விளக்கு", "Light lamps at the door at dusk"], "மார்கழி": ["அதிகாலையில் திருப்பாவை பாட", "Sing Thiruppavai at dawn"] };
  const NO_WEDDING = ["ஆடி", "புரட்டாசி", "மார்கழி"];
  function guide(c, x) {
    if (c.todo && c.avoid) return { yes: tt(c.todo.ta, c.todo.en).slice(0, 4), no: tt(c.avoid.ta, c.avoid.en).slice(0, 4) };
    const m = c.tamil.month, t = c.tithi.name_ta, n = NATURE[c.star.index], fest = c.specials[0] && short(tt(c.specials[0].ta, c.specials[0].en));
    const yes = [fest ? tt(`${fest} வழிபாடு`, `${fest} prayers`) : tt(...DO_DAY[x.d]), tt(...DO_STAR[n]), tt(`ஏழைகளுக்கு ${GRAIN[x.d][0]} தானம்`, `Give ${GRAIN[x.d][1]} to the poor`), DO_MONTH[m] ? tt(...DO_MONTH[m]) : tt("குலதெய்வ வழிபாடு", "Pray to your family deity")];
    const no = [tt("ராகு காலத்தில் புதிய தொடக்கம்", "New beginnings in Rahu kalam"), tt(`${x.soolam}த் திசைப் பயணம் (சூலம்)`, `Travel to the ${x.soolam.toLowerCase()} (soolam)`),
      NO_WEDDING.includes(m) ? tt(`திருமணம், கிரகப்பிரவேசம் (${m})`, `Weddings, house warming (${c.tamil.month_en})`) : /அஷ்டமி|நவமி/.test(t) ? tt(`சுப காரியங்கள் (${t})`, `Auspicious events (${c.tithi.name})`) : n > 4 ? tt("சுப காரியங்கள் (நட்சத்திரம்)", "Auspicious events (star)") : tt("எமகண்டத்தில் பயணம், பணம்", "Travel and money in Yamagandam"),
      tt(`${RASI[x.ashtama][0].replace(/ம்$/, "")} ராசியினர்: பெரிய முடிவுகள்`, `${RASI[x.ashtama][1]} rasi: big decisions`)];
    return { yes, no };
  }

  /* ---- drawings ---- */
  const W1 = "#7A0726", GO = "#E3B25A", GN = "#1C6A3A", RT = "#9A1C1C", INK = "#4A2620";
  const PATH = { rise: "M3 18H21M7 18A5 5 0 0 1 17 18M12 11V3M9 6L12 3L15 6", set: "M3 18H21M7 18A5 5 0 0 1 17 18M12 3V11M9 8L12 11L15 8", star: "M12 3L14 10L21 12L14 14L12 21L10 14L3 12L10 10z", clock: "M12 3.5A8.5 8.5 0 1 1 12 20.5A8.5 8.5 0 1 1 12 3.5M12 7V12L15.5 14", moon: "M19 14.5A7.5 7.5 0 1 1 10 5A6 6 0 0 0 19 14.5z", glass: "M7 3H17M7 21H17M8 3C8 9 16 9 16 15V21M16 3C16 9 8 9 8 15V21", yes: "M5 12.5L10 17.5L19 7", no: "M6 6L18 18M18 6L6 18", temple: "M4 21V12H20V21M7 12L9 7H15L17 12M12 7V3M10 21V16A2 2 0 0 1 14 16V21M2 21H22", sun: "M3 18H21M7 18A5 5 0 0 1 17 18M12 4V8M4.5 9.5L7 11.5M19.5 9.5L17 11.5", way: "M12 3.5A8.5 8.5 0 1 1 12 20.5A8.5 8.5 0 1 1 12 3.5M15.5 8.5L13.5 13.5L8.5 15.5L10.5 10.500z", up: "M5 15L12 8L19 15" };
  const ic = k => `<svg class="tc-i ${k}" viewBox="0 0 24 24" aria-hidden="true"><path d="${PATH[k]}"/></svg>`;
  const PETAL = [[-78, 50, 17], [78, 50, 17], [-52, 58, 20], [52, 58, 20], [-26, 64, 22], [26, 64, 22], [0, 70, 25]].map(([a, l, w], i) => `<path transform="rotate(${a})" d="M0 0C${-w} ${-l * .28} ${-w * .86} ${-l * .72} 0 ${-l}C${w * .86} ${-l * .72} ${w} ${-l * .28} 0 0z" fill="${i % 2 ? "#EFC06A" : "#F6D290"}" stroke="#C58A1E" stroke-width="1.5"/>`).join("");
  const lotus = `<svg class="tc-lotus" viewBox="-70 -75 140 92" aria-hidden="true">${PETAL}</svg>`;

  const PROF = [[3, 30], [7, 34], [5, 40], [9, 48], [5, 56], [5, 62], [36, 64], [33, 72], [9, 78], [6, 84], [11, 92], [6, 100], [5, 128], [12, 138], [6, 146], [8, 156], [30, 170], [36, 182], [36, 190]];
  const lamp = (x, y, k) => `<g transform="translate(${x} ${y}) scale(${k})"><path d="M0 14L${PROF.map(p => p.join(" ")).join("L")}L${PROF.map(p => -p[0] + " " + p[1]).reverse().join("L")}z" fill="#E9BE62" stroke="#8F5E10" stroke-width="1.6" stroke-linejoin="round"/><path d="M-33 72H33M-11 92H11M-12 138H12M-30 170H30M-36 182H36" stroke="#8F5E10" stroke-width="1.6"/>${[-34, 34].map(q => `<path d="M${q} 62C${q - 7} 52 ${q - 3} 46 ${q} 34C${q + 3} 46 ${q + 7} 52 ${q} 62z" fill="#F39A1F"/><path d="M${q} 60C${q - 3} 55 ${q - 1} 51 ${q} 46C${q + 1} 51 ${q + 3} 55 ${q} 60z" fill="#FFE9A8"/>`).join("")}</g>`;
  /* the goddess or god of the day in a lit arch, between two lamps */
  const spot = (r, a) => `${(190 + r * Math.cos(a)).toFixed(1)} ${(175 + r * Math.sin(a)).toFixed(1)}`;
  const arch = r => `M${190 - r} 330V175A${r} ${r} 0 0 1 ${190 + r} 175V330`;
  /* AstroJothidam: the whole deity picture, as large as fits inside the arch (none of it cut off) */
  const whole = pic => {
    const k = (pic.w || 4) / (pic.h || 3), fits = W => { const h = W / k, t = 330 - h, d = Math.max(0, 175 - t); return W / 2 <= Math.sqrt(Math.max(0, 116 * 116 - d * d)) - 3; };
    let W = 228; while (W > 60 && !fits(W)) W -= 2;
    const H = W / k;
    return `<image href="${pic.url}" x="${(190 - W / 2).toFixed(1)}" y="${(330 - H).toFixed(1)}" width="${W.toFixed(1)}" height="${H.toFixed(1)}" preserveAspectRatio="xMidYMid meet"/>`;
  };
  const shrine = pic => `<svg class="tc-arch" viewBox="0 0 380 332" aria-hidden="true"><defs><radialGradient id="tc-in" cx="50%" cy="62%" r="60%"><stop offset="0" stop-color="#FFF1C8"/><stop offset=".6" stop-color="#F6C66A"/><stop offset="1" stop-color="#D98A2B"/></radialGradient><clipPath id="tc-arch"><path d="${arch(116)}z"/></clipPath><radialGradient id="tc-ray" gradientUnits="userSpaceOnUse" cx="190" cy="175" r="225"><stop offset=".45" stop-color="#F4C766" stop-opacity=".6"/><stop offset="1" stop-color="#F4C766" stop-opacity="0"/></radialGradient></defs>
    ${[...Array(28)].map((_, i) => { const a = i * Math.PI / 14; return `<path d="M190 175L${spot(300, a - .04)}L${spot(300, a + .04)}z" fill="url(#tc-ray)"/>`; }).join("")}<path d="${arch(136)}z" fill="${W1}"/>
    ${pic ? `<path d="${arch(116)}z" fill="url(#tc-in)"/>${whole(pic)}` : `<path d="${arch(116)}z" fill="#FFE9B5"/><g transform="translate(190 262) scale(1.7)">${PETAL}</g>`}
    <g clip-path="url(#tc-arch)">${[[74, "l"], [190, "r"]].map(([x, k]) => `<g class="tc-leaf ${k}"><rect x="${x}" y="56" width="116" height="276" fill="#7A0726"/><rect x="${x + 1.5}" y="57" width="113" height="274" fill="none" stroke="${GO}" stroke-width="3"/>${[...Array(30)].map((_, i) => `<circle cx="${x + 17 + (i % 5) * 20.5}" cy="${84 + Math.floor(i / 5) * 45}" r="4.6" fill="${GO}" stroke="#A9741F"/>`).join("")}<path d="M${x + 7} 218H${x + 109}M${x + 7} 106H${x + 109}" stroke="${GO}" stroke-width="2.5"/></g>`).join("")}</g>
    <g class="tc-om"><circle cx="190" cy="196" r="57" fill="#FFE9B5" stroke="#A9741F" stroke-width="3"/><circle cx="190" cy="196" r="50" fill="none" stroke="${GO}" stroke-width="3" stroke-dasharray="0 8" stroke-linecap="round"/><text x="190" y="212" text-anchor="middle" font-size="46" font-weight="700" fill="${W1}">ஓம்</text></g>
    ${[...Array(19)].map((_, i) => { const a = Math.PI * (1 + (i + .5) / 19); return `<g transform="translate(${spot(139, a)}) rotate(${(a * 180 / Math.PI + 90).toFixed(1)})"><path d="M-11 3C-11 -8 -4 -9 0 -20C4 -9 11 -8 11 3z" fill="${GO}" stroke="#A9741F" stroke-width=".8"/><circle cy="-3" r="2.8" fill="#A3122F"/></g>`; }).join("")}
    <g fill="none" stroke="${GO}"><path d="${arch(135)}" stroke-width="5"/><path d="${arch(126)}" stroke-width="4" stroke-dasharray="0 10" stroke-linecap="round"/><path d="${arch(117)}" stroke-width="4"/><path d="M-10 330H390" stroke-width="4"/></g>${lamp(22, 176, .75)}${lamp(358, 176, .75)}</svg>`;

  /* ---- the picture people share: 1200 x 2010 ---- */
  const W = 1200, H = 2010, FF = "'Av Digits','Mukta Malar','Noto Sans Tamil','Nirmala UI',sans-serif";
  const pen = document.createElement("canvas").getContext("2d");
  function wrapText(text, size, width) {
    pen.font = `600 ${size}px ${FF}`;
    const lines = [""];
    text.split(" ").forEach(w => { const l = lines[lines.length - 1], t = l ? l + " " + w : w; if (l && pen.measureText(t).width > width) lines.push(w); else lines[lines.length - 1] = t; });
    return lines.length > 2 ? [lines[0], lines.slice(1).join(" ")] : lines;
  }
  function picture(c, pic, temples) {
    const x = extras(c), g = (c.nalla_neram || []).slice(0, 2).map(w => bare(win(w))), list = guide(c, x), v = verse(c, x), god = godName(c), t = temples[0];
    const X = (px, y, size, text, o = {}) => `<text x="${px}" y="${y}" font-size="${size}" font-weight="${o.w || 700}" fill="${o.f || W1}" text-anchor="${o.a || "middle"}" data-fit="${o.fit || 480}">${esc(text)}</text>`;
    const box = (px, y, h, fill, line) => `<rect x="${px}" y="${y}" width="516" height="${h}" rx="28" fill="${fill}" stroke="${line}" stroke-width="3"/>`;
    const cell = (px, y, a, b, n, fill, line, col, big) => box(px, y, 200, fill, line) + X(px + 258, y + 58, 43, a, { w: 600, f: col }) + X(px + 258, y + 120, 53, b, { f: big }) + X(px + 258, y + 176, 41, n, { w: 600, f: col });
    const items = (px, y, title, rows, col, fill, line, mark) => { let q = y + 122; return box(px, y, 462, fill, line) + X(px + 28, y + 64, 49, title, { a: "start", f: col }) + rows.slice(0, 3).map(r => { const l = wrapText(r, 42, 408), s = `<path transform="translate(${px + 24} ${q - 35}) scale(1.8)" d="${PATH[mark]}" fill="none" stroke="${col}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>` + l.map((k, i) => X(px + 82, q + i * 52, 42, k, { a: "start", w: 600, f: col, fit: 412 })).join(""); q += l.length * 52 + 13; return s; }).join(""); };
    const bell = px => `<path d="M${px} 34V88" stroke="#C58A1E" stroke-width="6"/><path d="M${px} 82C${px - 24} 88 ${px - 20} 128 ${px - 34} 146H${px + 34}C${px + 20} 128 ${px + 24} 88 ${px} 82z" fill="${GO}" stroke="#A9741F" stroke-width="4"/><circle cx="${px}" cy="158" r="11" fill="#C58A1E"/>`;
    const G1 = "#EFF7E6", L1 = "#CFE3BF", R1 = "#FBE9E2", L2 = "#F0CDBF";
    return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}" width="${W}" height="${H}" role="img" aria-label="${esc(special(c))}" font-family="${FF}"><style></style>
<defs><linearGradient id="tcg" x1="0" y1="0" x2=".25" y2="1"><stop offset="0" stop-color="#FFF9EC"/><stop offset="1" stop-color="#FBE4BC"/></linearGradient><clipPath id="tcp"><rect x="72" y="176" width="476" height="476" rx="44"/></clipPath></defs>
<rect width="${W}" height="${H}" fill="url(#tcg)"/><rect x="26" y="26" width="1148" height="${H - 52}" rx="38" fill="none" stroke="${GO}" stroke-width="6"/><rect x="38" y="38" width="1124" height="${H - 76}" rx="30" fill="none" stroke="${GO}" stroke-width="2"/>${bell(104)}${bell(1096)}
${X(600, 112, 58, "AstroJothidam")}${X(600, 158, 32, "astrojothidam.in", { w: 600, f: INK })}
${pic ? `<image href="${pic.url}" x="72" y="176" width="476" height="476" preserveAspectRatio="xMidYMin slice" clip-path="url(#tcp)"/>` : `<rect x="72" y="176" width="476" height="476" rx="44" fill="#FFF3D6"/><g transform="translate(310 520) scale(3)">${PETAL}</g>`}<rect x="72" y="176" width="476" height="476" rx="44" fill="none" stroke="${GO}" stroke-width="4"/>
${X(850, 248, 56, `${tt(c.tamil.month, c.tamil.month_en)} ${c.tamil.day}`, { f: INK, fit: 540 })}${X(850, 462, 232, +c.date.slice(8))}${X(850, 540, 52, `${tt(...MON[+c.date.slice(5, 7) - 1])} ${c.date.slice(0, 4)}`, { w: 600, f: INK, fit: 540 })}
<rect x="650" y="570" width="400" height="82" rx="41" fill="${W1}"/>${X(850, 628, 50, tt(...DAYS[x.d]), { f: "#FFE3A0", fit: 360 })}
${X(600, 738, 72, tt("இனிய காலை வணக்கம்", "Good morning"), { fit: 1000 })}
${cell(72, 770, tt("திதி", "Tithi"), tt(c.tithi.name_ta, c.tithi.name), c.tithi.ends ? tt(`${at(c.tithi.ends)} வரை`, `till ${at(c.tithi.ends)}`) : "", "#FFFFFF", "#F0D3A4", INK, W1)}${cell(612, 770, tt("நட்சத்திரம்", "Star"), tt(c.star.name_ta, c.star.name), c.star.ends ? tt(`${at(c.star.ends)} வரை`, `till ${at(c.star.ends)}`) : "", "#FFFFFF", "#F0D3A4", INK, W1)}
${cell(72, 990, tt("நல்ல நேரம்", "Good time"), g[0] || "—", g[1] || "", G1, L1, GN, GN)}${cell(612, 990, tt("ராகு காலம்", "Rahu kalam"), bare(c.rahu), tt("எமகண்டம் ", "Yamagandam ") + bare(c.ema), R1, L2, RT, RT)}
${items(72, 1210, td(c, "இன்று செய்ய", "Do today", "செய்ய வேண்டியவை", "To do"), list.yes, GN, G1, L1, "yes")}${items(612, 1210, td(c, "இன்று தவிர்க்க", "Avoid today", "தவிர்க்க வேண்டியவை", "To avoid"), list.no, RT, R1, L2, "no")}
<rect x="72" y="1692" width="1056" height="92" rx="28" fill="${W1}"/>${X(600, 1755, 52, td(c, "இன்றைய விசேஷம்: ", "Today: ", "விசேஷம்: ", "Special: ") + special(c), { f: "#FFE3A0", fit: 1010 })}
${X(600, 1845, 46, t ? tt(`${t.name.ta}: ${t.event.ta}`, `${t.name.en}: ${t.event.en}`) : `${v[0]}: ${v[1]}`, { w: 600, f: INK, fit: 1050 })}
<rect x="72" y="1872" width="1056" height="82" rx="28" fill="#F3D08A"/>${X(104, 1929, 45, MANTRA[c.deity] || "ஓம்", { a: "start", fit: 460 })}${X(1096, 1929, 45, td(c, "இன்று வணங்குங்கள்: ", "Pray to: ", "வணங்குங்கள்: ", "Pray to: ") + god, { a: "end", fit: 460 })}</svg>`;
  }
  /* PNG of that picture, with its fonts built in */
  const dataUrl = b => new Promise(ok => { const q = new FileReader(); q.onload = () => ok(q.result); q.readAsDataURL(b); });
  let fontCss = "";
  const FONTS = [["Mukta Malar", 600, "mukta-600-latin", "U+0000-00FF,U+2013-2014,U+2018-201D"], ["Mukta Malar", 600, "mukta-600-tamil", "U+0964-0965,U+0B82-0BFA,U+200C-200D"], ["Mukta Malar", 700, "mukta-700-latin", "U+0000-00FF,U+2013-2014,U+2018-201D"], ["Mukta Malar", 700, "mukta-700-tamil", "U+0964-0965,U+0B82-0BFA,U+200C-200D"], ["Av Digits", 600, "digits-600-latin", "U+0030-003A"], ["Av Digits", 700, "digits-700-latin", "U+0030-003A"]];
  async function png(el) {
    if (!fontCss) fontCss = (await Promise.all(FONTS.map(async ([f, w, file, r]) => {
      const res = await fetch(`/fonts/${file}.woff2`);
      if (!res.ok) return "";
      const url = await dataUrl(await res.blob());
      return `@font-face{font-family:"${f}";font-weight:${w};src:url(${url}) format("woff2");unicode-range:${r}}`;
    }))).join("");
    const copy = el.cloneNode(true);
    copy.querySelector("style").textContent = fontCss;
    for (const im of copy.querySelectorAll("image")) {        /* a saved picture can't load files, so put the deity inside it */
      const src = im.getAttribute("href");
      if (src.startsWith("data:")) continue;
      const res = await fetch(src);
      if (!res.ok) throw new Error("deity picture " + res.status);
      im.setAttribute("href", await dataUrl(await res.blob()));
    }
    const url = URL.createObjectURL(new Blob([new XMLSerializer().serializeToString(copy)], { type: "image/svg+xml" })), img = new Image();
    await new Promise((ok, bad) => { img.onload = ok; img.onerror = bad; img.src = url; });
    const cv = document.createElement("canvas"); cv.width = W; cv.height = H;
    cv.getContext("2d").drawImage(img, 0, 0);
    URL.revokeObjectURL(url);
    return new Promise(ok => cv.toBlob(ok, "image/png"));
  }


  /* ---- gowri and horai tables ---- */
  let table = "gowri";
  function slots(c) {
    if (table === "gowri") return [c.gowri.slice(0, 8), c.gowri.slice(8, 16)].map(r => r.map(s => [bare(win(s)), tt(s.ta.replace("உத்தியோகம்", "உத்தி"), s.name[0].toUpperCase() + s.name.slice(1)), s.good]));
    const t0 = Date.parse(c.sunrise), first = [0, 3, 6, 2, 5, 1, 4][dow(c.date)];
    return [0, 1].map(n => [...Array(12)].map((_, i) => { const h = HORAI[(first + n * 12 + i) % 7], a = t0 + (n * 12 + i) * 36e5; return [hm(+ist(a).slice(11, 13), +ist(a).slice(14)), tt(h[3], h[1].slice(0, 4)), !!h[2]]; }));
  }
  /* ---- the next special days, looked up once a day ---- */
  const saved = async (key, today, make) => {
    const k = `${key}-${today}`;
    try { const s = JSON.parse(localStorage.getItem(k)); if (s) return s; } catch (e) { /* none saved */ }
    const v = await make();
    try { Object.keys(localStorage).filter(q => q.startsWith(key + "-")).forEach(q => localStorage.removeItem(q)); localStorage.setItem(k, JSON.stringify(v)); } catch (e) { /* private mode */ }
    return v;
  };
  const coming = today => saved("tc-next", today, async () => {
    const found = [], start = new Date(today + "T12:00:00Z");
    for (let i = 1; i <= 30 && found.length < 3; i += 5) {
      const days = await Promise.all([0, 1, 2, 3, 4].map(k => getJson("/api/card?day=" + new Date(+start + (i + k) * 864e5).toISOString().slice(0, 10)).catch(() => null)));
      days.forEach(c => { if (c && c.specials.length && found.length < 3 && !found.some(f => f.en === short(c.specials[0].en))) found.push({ date: c.date, deity: c.deity, key: c.specials[0].key, ta: short(c.specials[0].ta), en: short(c.specials[0].en) }); });
    }
    return found;
  });
  const next = l => `<h3>${tt("அடுத்து வரும் சிறப்பு நாட்கள்", "Coming special days")}</h3><ul>${l.map(q => `<li><b>${esc(tt(q.ta, q.en))}</b><span>${dmy(q.date)}, ${tt(SHORT[dow(q.date)], DAYS[dow(q.date)][1])}</span></li>`).join("")}</ul>`;

  /* ---- the opened page ---- */
  const wide = (k, a, b, n) => `<div>${ic(k)}<span>${a}<b>${b}</b>${n || ""}</span></div>`;
  function inside(c, pic, temples) {
    const x = extras(c), nm = o => esc(tt(o.name_ta, o.name)), g = (c.nalla_neram || []).slice(0, 2).map(w => span(win(w))), v = verse(c, x), sl = slots(c);
    const till = (e, n) => tt(`${e} வரை, பிறகு ${n}`, `till ${e}, then ${n}`), row = (k, val, t) => `<tr><th scope="row">${k}</th><td><b>${val}</b></td><td>${t}</td></tr>`;
    return `<div class="tc-sheet"><div class="tc-top"><span class="tc-day"><b>${c.tamil.day}</b>${esc(tt(c.tamil.month, c.tamil.month_en))}</span><div><h3>${dmy(c.date, true)}, ${tt(...DAYS[x.d])}</h3><p>${[x.year && tt(x.year + " வருடம்", x.year + " year"), x.ayana, x.ruthu, x.paksha].filter(Boolean).join(", ")}</p></div><p>${tt("உதயம்", "Sunrise")} <b>${at(c.sunrise)}</b><br>${tt("அஸ்தமனம்", "Sunset")} <b>${at(c.sunset)}</b></p></div>
      <table><tbody>${row(tt("திதி", "Tithi"), nm(c.tithi), c.tithi.ends ? till(at(c.tithi.ends), nm(c.tithi.next)) : "")}${row(tt("நட்சத்திரம்", "Star"), nm(c.star), c.star.ends ? till(at(c.star.ends), nm(c.star.next)) : "")}${row(tt("யோகம்", "Yogam"), x.yoga[0], till(x.yoga[1], x.yoga[2]))}${row(tt("கரணம்", "Karanam"), x.karana[0], till(x.karana[1], x.karana[2]))}</tbody></table>
      <div class="tc-good"><b>${tt("நல்ல நேரம்", "Good time")}</b>${g.map(q => `<span>${q}</span>`).join("")}</div>
      <div class="tc-three">${wide("glass", tt("ராகு காலம்", "Rahu kalam"), span(c.rahu))}${wide("glass", tt("எமகண்டம்", "Yamagandam"), span(c.ema))}${wide("glass", tt("குளிகை", "Kuligai"), span(c.kuligai))}</div>
      <div class="tc-three">${wide("way", tt("சூலம்", "Soolam"), x.soolam, tt("பரிகாரம்", "Remedy") + ": " + x.remedy)}${wide("sun", tt("நாள்", "Day type"), tt(x.naal[0], x.naal[1]), tt(x.naal[2], x.naal[3]))}${wide("moon", tt("சந்திராஷ்டமம்", "Chandrashtamam"), tt(...RASI[x.ashtama]), x.ashtamaNext ? x.ashtamaNext.slice(2) : x.ashtamaStar)}</div></div>
    <div class="tc-gowri"><div class="tc-tabs"><button type="button" data-tab="gowri" aria-pressed="${table === "gowri"}">${tt("கௌரி பஞ்சாங்கம்", "Gowri panchangam")}</button><button type="button" data-tab="horai" aria-pressed="${table === "horai"}">${tt("ஹோரை", "Horai")}</button><span>${tt("பச்சை: நல்ல நேரம்", "Green: good time")}</span></div>
      <div class="tc-slots ${table}">${sl.map((q, n) => `<b>${n ? tt("இரவு", "Night") : tt("பகல்", "Day")}</b><div>${q.map(k => `<span${k[2] ? ' class="g"' : ""}><small>${k[0]}</small>${k[1]}</span>`).join("")}</div>`).join("")}</div></div>
    <div class="tc-pray"><div>${pic ? `<img src="${pic.url}" alt="">` : lotus}<p>${td(c, "இன்று வழிபட வேண்டிய தெய்வம்", "Pray today to", "அன்று வழிபட வேண்டிய தெய்வம்", "Pray that day to")}<b>${godName(c)}</b>${MANTRA[c.deity] || ""}</p></div>${temples.length ? `<div><h3>${td(c, "இன்று சிறப்பு பூஜை உள்ள கோயில்கள்", "Special poojas at temples today", "அன்று சிறப்பு பூஜை உள்ள கோயில்கள்", "Special poojas at temples that day")}</h3><ul>${temples.slice(0, 3).map(t => `<li>${ic("temple")}<span><b>${esc(tt(t.name.ta, t.name.en))}</b>${esc(tt(t.event.ta, t.event.en))}</span></li>`).join("")}</ul></div>` : `<div><h3>${v[0]}</h3><p class="tc-verse">${v[1]}<br>${v[2]}</p></div>`}</div>`;
  }
  const doors = (c, pic) => {
    const x = extras(c), g = (c.nalla_neram || []).slice(0, 2).map(w => span(win(w)));
    const bit = (k, a, b, n, cls) => `<span class="tc-bit ${cls || ""}">${ic(k)}<span>${a}<b>${b}</b>${n ? `<small>${n}</small>` : ""}</span></span>`, till = e => (e ? tt(`${at(e)} வரை`, `till ${at(e)}`) : "");
    const time = (a, b) => `<span class="tc-time">${a}<b>${b}</b></span>`;
    return `<span class="tc-glow"></span>
    <span class="tc-door l"><span class="tc-in"><span class="tc-date"><b class="tc-num">${+c.date.slice(8)}</b><span><b>${tt(...MON[+c.date.slice(5, 7) - 1])} ${c.date.slice(0, 4)}</b>${tt(...DAYS[x.d])}</span><span class="tc-day"><b>${c.tamil.day}</b>${esc(tt(c.tamil.month, c.tamil.month_en))}</span></span>
      <span class="tc-bits">${bit("rise", tt("சூரிய உதயம்", "Sunrise"), at(c.sunrise), "", "sm")}${bit("set", tt("அஸ்தமனம்", "Sunset"), at(c.sunset), "", "sm")}${bit("moon", tt("திதி", "Tithi"), esc(tt(c.tithi.name_ta, c.tithi.name)), till(c.tithi.ends))}${bit("star", tt("நட்சத்திரம்", "Star"), esc(tt(c.star.name_ta, c.star.name)), till(c.star.ends))}</span></span></span>
    <span class="tc-door r"><span class="tc-in"><span class="tc-fine">${tt("நல்ல நேரம்", "Good time")}${g.map(q => `<b>${q}</b>`).join("")}</span>
      <span class="tc-times">${time(tt("ராகு காலம்", "Rahu kalam"), span(c.rahu))}${time(tt("எமகண்டம்", "Yamagandam"), span(c.ema))}${time(tt("குளிகை", "Kuligai"), span(c.kuligai))}</span><span class="tc-spec">${td(c, "இன்றைய விசேஷம்", "Today", "விசேஷம்", "Special")}<b>${esc(special(c))}</b></span></span></span>
    <span class="tc-mid">${shrine(pic)}<b>${MANTRA[c.deity] || "ஓம்"}</b><span class="tc-seal">${tt("கதவைத் திறந்து பாருங்கள்", "Open the doors")}</span></span>`;
  };

  /* ---- put it on the page ---- */
  const box = document.createElement("div");
  box.className = "tc";
  box.innerHTML = '<button type="button" class="tc-gate" aria-expanded="false"></button><div class="tc-open" hidden><div class="tc-cols"><div class="tc-left"></div><div class="tc-right"><button type="button" class="tc-card"></button><div class="tc-act"><button type="button" class="wa"></button><button type="button" class="dl"></button></div><p aria-live="polite" hidden></p><div class="tc-next" hidden></div></div></div><button type="button" class="tc-shut" aria-expanded="true"></button></div><dialog class="tc-big"><button type="button"></button><div></div></dialog>';
  const $ = q => box.querySelector(q);
  /* AstroJothidam: the doors stay on the home page; opening them goes to the Panchangam page (#panchangam),
     which shows the details, with "close the doors" at the top to go back to the doors */
  const page = document.getElementById("pj-body");
  const shutTop = document.createElement("button");
  shutTop.type = "button"; shutTop.className = "tc-shut tc-shut-top"; shutTop.hidden = true;
  /* closing the doors goes back to the home page with the closed doors in view, not to the top of the page */
  let toDoors = false;
  const goHome = () => { toDoors = true; go("home"); };
  const track = (name, label) => window.ajTrack && window.ajTrack(name, label);   // insights (track.js)
  shutTop.onclick = () => { track("door_close", "top button"); goHome(); };
  /* the பஞ்சாங்கம் menu item opens the Panchangam page straight away (its link is #panchangam) */
  document.querySelector("#panchangam .av-head")?.append(shutTop);
  const onPage = () => here().slice(1).split("/")[0] === "panchangam";
  function place() {
    if (!card) return;
    if (onPage() && page) {
      if (box.parentNode !== page) page.replaceChildren(box);
      $(".tc-gate").classList.remove("go");
      $(".tc-gate").hidden = true; $(".tc-open").hidden = false; $(".tc-open > .tc-shut").hidden = true; shutTop.hidden = false;
      fit();
    } else {
      if (box.parentNode !== sec) old.after(box);
      $(".tc-open").hidden = true; $(".tc-gate").hidden = false; shutTop.hidden = true;
      $(".tc-gate").classList.remove("go");
      if (toDoors) {
        toDoors = false;
        /* go() and showView put the page at its top after this runs; a microtask still runs before the
           browser paints, so the doors are in view from the first frame (no flash of the page top) */
        queueMicrotask(() => {
          $(".tc-gate").scrollIntoView({ block: "center" });
          $(".tc-gate").focus({ preventScroll: true });
        });
      }
    }
  }
  addEventListener("hashchange", place);
  let card = null, pic = null, temples = [], list = [], busy = false;
  const fit = () => { const el = $(".tc-card svg"); if (el && !$(".tc-open").hidden) PalanCard.fit(el); };
  function draw() {
    if (!card) return;
    $(".tc-gate").innerHTML = doors(card, pic);
    $(".tc-left").innerHTML = inside(card, pic, temples);
    $(".tc-card").innerHTML = picture(card, pic, temples);
    $(".tc-card").setAttribute("aria-label", tt("பெரிதாகப் பார்க்க", "See it larger"));
    $(".tc-shut").innerHTML = tt("கதவை மூடுங்கள்", "Close the doors") + ic("up");
    shutTop.innerHTML = tt("கதவை மூடுங்கள்", "Close the doors") + ic("up");
    $(".wa").textContent = tt("WhatsApp-இல் பகிருங்கள்", "Share on WhatsApp");
    $(".dl").textContent = tt("படத்தைச் சேமியுங்கள்", "Save image");
    $(".tc-big button").textContent = tt("மூடு", "Close");
    $(".tc-next").innerHTML = next(list);
    $(".tc-next").hidden = !list.length;
    fit();
    document.fonts.ready.then(fit);
  }
  $(".tc-left").addEventListener("click", e => { const b = e.target.closest("[data-tab]"); if (b) { table = b.dataset.tab; $(".tc-left").innerHTML = inside(card, pic, temples); $(`[data-tab=${table}]`).focus({ preventScroll: true }); } });
  $(".tc-gate").onclick = () => {
    if (busy) return;
    busy = true;
    track("door_open", "doors");
    $(".tc-gate").classList.add("go");
    setTimeout(() => { busy = false; go("panchangam"); }, matchMedia("(prefers-reduced-motion: reduce)").matches ? 0 : 1500);
  };
  $(".tc-shut").onclick = () => {
    track("door_close", "bottom button");
    if (onPage()) { goHome(); return; }
    $(".tc-open").hidden = true;
    $(".tc-gate").hidden = false;
    $(".tc-gate").focus({ preventScroll: true });
    sec.scrollIntoView({ block: "nearest" });
    requestAnimationFrame(() => requestAnimationFrame(() => $(".tc-gate").classList.remove("go")));
  };
  $(".tc-card").onclick = () => { const d = $(".tc-big"); d.querySelector("div").replaceChildren($(".tc-card svg").cloneNode(true)); d.showModal(); };
  $(".tc-big").onclick = e => { if (e.target.closest("button") || e.target === e.currentTarget) e.currentTarget.close(); };
  const note = t => { const p = $(".tc-right > p"); p.textContent = t; p.hidden = false; };
  const file = async () => new File([await png($(".tc-card svg"))], `astrojothidam-${card.date}.png`, { type: "image/png" });
  const save = f => { const a = document.createElement("a"); a.href = URL.createObjectURL(f); a.download = f.name; a.click(); };
  $(".dl").onclick = async () => { track("panchangam_save", card.date); save(await file()); note(tt("படத்தைச் சேமித்துவிட்டோம்.", "Image saved.")); };
  $(".wa").onclick = async () => {
    track("panchangam_share", card.date);
    const f = await file(), text = td(card, "இன்றைய பஞ்சாங்கம், AstroJothidam", "Today’s panchangam, AstroJothidam", "பஞ்சாங்கம், AstroJothidam", "Panchangam, AstroJothidam") + "\nhttps://astrojothidam.in/panchangam?s=share";
    if (navigator.canShare && navigator.canShare({ files: [f] })) { try { await navigator.share({ files: [f], text }); } catch (e) { /* cancelled */ } return; }
    save(f);
    note(tt("படத்தைச் சேமித்துவிட்டோம். இப்போது WhatsApp-இல் இணைத்து அனுப்புங்கள்.", "Image saved. Attach it in WhatsApp to send."));
    window.open("https://wa.me/?text=" + encodeURIComponent(text), "_blank", "noopener");
  };

  document.querySelectorAll("[data-lang]").forEach(b => b.addEventListener("click", draw));
  /* the day to show: /panchangam/2027-01-15 or ?card=2027-01-15, else today */
  const askedDay = () => {
    const sub = onPage() ? here().slice(1).split("/")[1] || "" : "";
    const d = (sub || new URLSearchParams(location.search).get("card") || "").match(/^\d{4}-\d{2}-\d{2}$/);
    return d ? d[0] : "";
  };
  let shown = null, loading = 0;
  function load(day) {
    shown = day;
    const mine = ++loading;
    getJson("/api/card" + (day ? "?day=" + day : "")).then(async c => {
      const p = await PalanCard.findPicture(c.deity);
      const t = c.temples || await fetch("/temples.json").then(r => (r.ok ? r.json() : {})).then(all => all[c.date] || []).catch(() => []);
      if (mine !== loading) return;          /* a later day was asked for meanwhile */
      pic = p; temples = t; card = c;
      draw();
      if (box.parentNode !== page && box.parentNode !== sec) old.after(box);
      old.hidden = true;                     /* the old panel stays if anything above fails */
      draw();
      place();
      const next = await coming(c.date);
      if (mine === loading) { list = next; draw(); }
    }).catch(e => console.error("temple.js", e));
  }
  load(askedDay());
  /* moving to another day's address, or back to today's (the home page doors show today), loads that day */
  addEventListener("hashchange", () => { if (askedDay() !== shown) load(askedDay()); });
})();
