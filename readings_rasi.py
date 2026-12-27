"""Rasi matching: how every bride sign fares against every groom sign.

It uses the same two rules as the full 10-Porutham match (Rasi and Rasi
Adhipati), so the wheel on the Rasi page and the full match page can never
disagree. Fixed text only; no AI."""

from functools import lru_cache

from engine.constants import NAKSHATRAS, NAKSHATRAS_TA, PLANETS_TA, SIGN_LORDS, SIGNS, SIGNS_TA
from engine.porutham import CRITICAL, ENEMIES, KEYS, RULES, _rasi, _rasi_adhipati, verdict
from readings_porutham import SHORT

LEVELS = {
    "good": {"en": "Good match", "ta": "நல்ல பொருத்தம்"},
    "middle": {"en": "Average", "ta": "ஓரளவு பொருத்தம்"},
    "low": {"en": "Weak", "ta": "பொருத்தம் குறைவு"},
}

COUNT = {
    "ok": {"en": "Counting from the bride's sign ({bride}) to the groom's sign ({groom}) gives {count}. {count} is in the good range (more than 6, and not 8).",
           "ta": "மணமகள் ராசியிலிருந்து ({bride}) மணமகன் ராசி ({groom}) வரை எண்ணினால் {count} வருகிறது. இது நல்ல எண் (6-க்கு மேல், 8 இல்லை) — ராசிப் பொருத்தம் உண்டு."},
    "low": {"en": "Counting from the bride's sign ({bride}) to the groom's sign ({groom}) gives {count}. {count} is 6 or less, so it is outside the good range.",
            "ta": "மணமகள் ராசியிலிருந்து ({bride}) மணமகன் ராசி ({groom}) வரை எண்ணினால் {count} வருகிறது. இது 6 அல்லது அதற்குக் குறைவு; அதனால் ராசிப் பொருத்தம் இல்லை."},
    "eight": {"en": "Counting from the bride's sign ({bride}) to the groom's sign ({groom}) gives 8. This method avoids 8.",
              "ta": "மணமகள் ராசியிலிருந்து ({bride}) மணமகன் ராசி ({groom}) வரை எண்ணினால் 8 வருகிறது. 8-ஆம் இடம் (அஷ்டமம்) என்பதால், இந்த முறையில் இதைத் தவிர்ப்பார்கள்."},
}
# Short lines for the card on the wheel: one per rule, then a plain verdict.
COUNT_SHORT = {
    "ok": {"en": "Counted from the bride's sign, the groom's sign is number {count}: a good count.",
           "ta": "மணமகள் ராசியிலிருந்து எண்ணினால், மணமகன் ராசி {count}-ஆவதாக வருகிறது. இது நல்ல எண்."},
    "low": {"en": "Counted from the bride's sign, the groom's sign is number {count}: 6 or less, so this one does not match.",
            "ta": "மணமகள் ராசியிலிருந்து எண்ணினால், மணமகன் ராசி {count}-ஆவதாக வருகிறது. 6 அல்லது அதற்குக் குறைவு என்பதால் இது பொருந்தவில்லை."},
    "eight": {"en": "Counted from the bride's sign, the groom's sign is number 8 (ashtamam), a pairing that is usually avoided.",
              "ta": "மணமகள் ராசியிலிருந்து எண்ணினால், மணமகன் ராசி 8-ஆவதாக (அஷ்டமம்) வருகிறது. இந்த ராசி ஜோடியைப் பொதுவாகத் தவிர்ப்பார்கள்."},
}
LORDS_SHORT = {
    "same": {"en": "Both signs have the same lord, {a}.", "ta": "இரு ராசிகளுக்கும் அதிபதி ஒருவரே: {a}."},
    "ok": {"en": "The lords {a} and {b} are not enemies.", "ta": "அதிபதிகள் {a}, {b}. இவர்களுக்குள் பகை இல்லை."},
    "enemy": {"en": "The lords {a} and {b} are enemies of each other.", "ta": "அதிபதிகள் {a}, {b} — இவர்கள் ஒருவருக்கொருவர் பகைவர்கள்."},
}
VERDICT = {
    "good": {"en": "Both checks pass. A good start: go ahead and match the two charts.",
             "ta": "இரண்டு பொருத்தங்களும் சேர்கின்றன. நல்ல தொடக்கம்; அடுத்து இருவரின் ஜாதகத்தையும் பொருத்திப் பாருங்கள்."},
    "middle": {"en": "Only one of the two checks passes. Look at the stars below and match the charts before deciding.",
               "ta": "இரண்டில் ஒன்று மட்டுமே சேர்கிறது. கீழே நட்சத்திரப் பொருத்தத்தையும் பார்த்து, ஜாதகம் பொருத்திய பிறகு முடிவு செய்யுங்கள்."},
    "low": {"en": "Neither check passes at the sign level. A good star match can still change the picture, so do not decide on the sign alone.",
            "ta": "ராசி அளவில் இரண்டு பொருத்தங்களுமே சேரவில்லை. ஆனால் நட்சத்திரப் பொருத்தம் நன்றாக இருந்தால் முடிவு மாறலாம்; ராசியை மட்டும் வைத்து முடிவு செய்ய வேண்டாம்."},
}
LORDS = {
    "same": {"en": "The same planet, {a}, rules both signs.", "ta": "இரு ராசிகளுக்கும் அதிபதி ஒரே கிரகம்தான் — {a}. இது நல்லது."},
    "ok": {"en": "The sign lords are {a} and {b}, and they are not enemies.",
           "ta": "ராசி அதிபதிகள் {a}, {b} — இவர்களுக்குள் பகை இல்லை."},
    "enemy": {"en": "The sign lords are {a} and {b}, and the two are enemy planets.",
              "ta": "ராசி அதிபதிகள் {a}, {b} — இவர்கள் இருவரும் பகைக் கிரகங்கள்."},
}


def _name(sign: int, lang: str) -> str:
    return SIGNS_TA[sign] if lang == "ta" else SIGNS[sign]


def _lord(sign: int, lang: str) -> str:
    lord = SIGN_LORDS[sign]
    return PLANETS_TA[lord] if lang == "ta" else lord


def _pair(bride: int, groom: int) -> dict:
    ok_rasi, info = _rasi({"sign": bride}, {"sign": groom})
    ok_lord, _ = _rasi_adhipati({"sign": bride}, {"sign": groom})
    level = "good" if ok_rasi and ok_lord else "middle" if ok_rasi or ok_lord else "low"
    text, why, plain = {}, {"rasi": {}, "lord": {}}, {}
    for lang in ("en", "ta"):
        count_key = "ok" if ok_rasi else "eight" if info["count"] == 8 else "low"
        a, b = _lord(bride, lang), _lord(groom, lang)
        same = SIGN_LORDS[bride] == SIGN_LORDS[groom]
        lord_key = "same" if same else "ok" if ok_lord else "enemy"
        text[lang] = " ".join([
            COUNT[count_key][lang].format(bride=_name(bride, lang), groom=_name(groom, lang), count=info["count"]),
            LORDS[lord_key][lang].format(a=a, b=b)])
        why["rasi"][lang] = COUNT_SHORT[count_key][lang].format(count=info["count"])
        why["lord"][lang] = LORDS_SHORT[lord_key][lang].format(a=a, b=b)
        plain[lang] = VERDICT[level][lang]
    return {"count": info["count"], "rasi": ok_rasi, "adhipati": ok_lord, "level": level, "text": text,
            "why": why, "verdict": plain}


@lru_cache(maxsize=1)
def matrix() -> dict:
    return {
        "signs": [{"key": SIGNS[i], "en": SIGNS[i], "ta": SIGNS_TA[i],
                   "lord": {"en": SIGN_LORDS[i], "ta": PLANETS_TA[SIGN_LORDS[i]]}} for i in range(12)],
        "levels": LEVELS,
        "pairs": [[_pair(b, g) for g in range(12)] for b in range(12)],
        "enemies": {k: sorted(v) for k, v in ENEMIES.items()},
    }


def stars_in(sign: int) -> list[dict]:
    """The nakshatras that fall in a sign, with the padas (quarters) inside it.
    Each star has 4 padas of 3 deg 20 min; a sign holds 9 padas in a row."""
    found: dict[int, list[int]] = {}
    for star in range(27):
        for pada in range(1, 5):
            if (star * 4 + pada - 1) // 9 == sign:
                found.setdefault(star, []).append(pada)
    return [{"star": n, "en": NAKSHATRAS[n], "ta": NAKSHATRAS_TA[n], "padas": p} for n, p in found.items()]


@lru_cache(maxsize=144)
def stars(bride: int, groom: int) -> dict:
    """Every bride star in the bride sign against every groom star in the groom
    sign, using the same 10 Porutham rules as the full match (Sevvai is a chart
    matter, so it is not part of this)."""
    left, right = stars_in(bride), stars_in(groom)
    rows = []
    for b in left:
        row = []
        for g in right:
            person_b, person_g = {"star": b["star"], "sign": bride}, {"star": g["star"], "sign": groom}
            ok = {k: RULES[k](person_b, person_g)[0] for k in KEYS}
            failed = [k for k in KEYS if ok[k] is False]
            matched = sum(v is True for v in ok.values())
            row.append({"matched": matched, "failed": [{"key": k, "en": SHORT[k][0], "ta": SHORT[k][1]} for k in failed],
                        "verdict": verdict(matched, 0, set(failed), "none")})
        rows.append(row)
    return {"bride": left, "groom": right, "pairs": rows}
