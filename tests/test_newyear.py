"""The New Year section (/rasi-palan-2027)."""
import re

from fastapi.testclient import TestClient

import newyear
import server

client = TestClient(server.app)


def test_the_saved_month_scores_still_match_the_engine():
    assert newyear.facts() == newyear.work_out(), "run: python -m newyear"


def test_the_hub_lists_all_12_rasis_with_one_heading():
    page = client.get("/rasi-palan-2027").text
    assert "<title>2027 புத்தாண்டு ராசி பலன்" in page and page.count("<h1") == 1
    assert all(f'class="ny-card" href="/rasi-palan-2027/{s}"' in page for s in newyear.SLUGS)
    assert '/rasi-palan-2027">' in page.split('rel="canonical"')[1][:80]


def test_each_rasi_has_its_own_page_in_both_languages():
    for slug, ta, en in newyear.RASIS:
        page = client.get(f"/rasi-palan-2027/{slug}").text
        assert f"<title>{ta} ராசி பலன் 2027" in page and page.count("<h1") == 1
        assert f'/rasi-palan-2027/{slug}">' in page.split('rel="canonical"')[1][:90]
        english = client.get("/api/new-year", params={"rasi": slug, "lang": "en"}).text
        assert f"{en} Rasi Palan 2027" in english and not re.search(r"[\u0B80-\u0BFF]", english)
    assert client.get("/sitemap.xml").text.count("rasi-palan-2027") == 13


def test_planet_dates_and_sade_sati_for_2027():
    assert [(m["sign"], str(m["from"])) for m in newyear.moves("Saturn")] == [
        (11, "2027-01-01"), (0, "2027-06-03"), (11, "2027-10-20")]
    assert [str(m["from"]) for m in newyear.moves("Jupiter")][1:] == ["2027-01-25", "2027-06-26", "2027-11-26"]
    rows = newyear.body("", "en").split("<tbody>")[1].split("</tr>")
    names = [re.findall(r'">(\w+)</a>', r) for r in rows[:2]]
    assert names == [["Kumbam", "Meenam", "Mesham", "Simmam"], ["Meenam", "Mesham", "Rishabam", "Kanni"]]


def _main(slug, lang):
    """The page without the closed "why" box."""
    return newyear.body(slug, lang).split('<details class="ny-box ny-why">')[0]


def test_the_timeline_covers_the_whole_year_without_gaps():
    for i in range(12):
        ps = newyear.periods(i)
        assert str(ps[0]["from"]) == "2027-01-01" and str(ps[-1]["until"]) == "2028-01-01"
        assert all(a["until"] == b["from"] and (a["good"], a["care"]) != (b["good"], b["care"]) for a, b in zip(ps, ps[1:]))


def _areas(slug, lang):
    return re.findall(r'<div class="ny-area (good|mid|hard)"><h3>.*?</h3><p>(.*?)</p>', newyear.body(slug, lang))


def test_no_sentence_is_said_twice():
    for slug in newyear.SLUGS:
        for lang in ("ta", "en"):
            line = re.findall(r"</em></h3><p>(.*?)</p></li>", _main(slug, lang))
            assert len(line) == len(newyear.periods(newyear.SLUGS[slug]))
            said = [x for text in line + [a[1] for a in _areas(slug, lang)] for x in re.split(r"(?<=\.) ", text)]
            assert len(said) >= 14 and len(said) == len(set(said)), (slug, lang)


def test_the_text_of_an_area_agrees_with_its_verdict():
    """Good news stands only under "good"; careful advice only under the other two."""
    for i, slug in enumerate(newyear.SLUGS):
        for en, lang in enumerate(("ta", "en")):
            for key, (tag, text) in zip(newyear.rp.AREAS, _areas(slug, lang), strict=True):
                fs = [f for f in newyear.year_reading(i)["factors"] if key in f["areas"]]
                good = [newyear._life(f, key, bool(en)) in text for f in fs if f["good"]]
                care = [newyear._life(f, key, bool(en)) in text for f in fs if not f["good"]]
                assert (any(good) and not any(care)) if tag == "good" else not any(good), (slug, key, lang)


def test_each_period_says_what_happens_in_every_area_it_touches():
    for i, slug in enumerate(newyear.SLUGS):
        for p, text in zip(newyear.periods(i), re.findall(r"</em></h3><p>(.*?)</p></li>", _main(slug, "ta")), strict=True):
            for side in ("good", "care"):
                for key, pool in newyear.TELL.items():
                    assert any(x[0] in text for x in pool[side]) == (key in p[side]), (slug, key)
            assert (p["until"] - p["from"]).days >= 30


def test_the_timeline_agrees_with_the_verdicts():
    for i in range(12):
        for key, level in zip(newyear.rp.AREAS, newyear.facts()[i]["areas"]):
            ps = newyear.periods(i)
            assert level < 4 or any(key in p["good"] for p in ps), (i, key)
            assert level > 2 or any(key in p["care"] for p in ps), (i, key)


def test_the_words_are_calm_and_speak_of_life():
    scary = {"ta": ["இழப்பு", "எதிரி", "அவமதிப்பு", "நஷ்ட", "துரதிர்ஷ்ட", "கடினம்", "ஆபத்து", "-ஆம் இடம்"],
             "en": ["loss", "rival", "enem", "disrespect", "misfortune", "Difficult", "danger", " house"]}
    for slug in newyear.SLUGS:
        for lang, words in scary.items():
            page = re.sub(r"எதிரிகள் விலகுவார்கள்|[Rr]ivals (?:step back|give way)|buy a house", "", _main(slug, lang))   # good news
            assert not [w for w in words if w in page], (slug, lang)


def test_every_hard_place_has_a_calm_line():
    for planet, houses in newyear.CAREFUL.items():
        for h in range(1, 13):
            if h not in newyear.rp.RULES["good"][planet]:
                assert set(houses[h]) == set(newyear.rp._effect(planet, h)["areas"]), (planet, h)


def test_each_area_has_a_verdict_and_each_rasi_a_pariharam_with_a_temple():
    for i, slug in enumerate(newyear.SLUGS):
        page = _main(slug, "ta")
        assert len(re.findall(r'<em class="(?:good|mid|hard)">', page)) == 4
        assert 1 <= len(newyear.to_pray(i)) <= 2 and page.count("<dt>கோயில்</dt>") == len(newyear.to_pray(i))


def test_every_rasi_is_one_tap_away_at_the_top():
    for lang in ("ta", "en"):
        top = newyear.body("mesham", lang).split("</header>")[0]
        assert all(f'href="/rasi-palan-2027/{s}"' in top for s in newyear.SLUGS) and top.count('aria-current="page"') == 1


def test_the_offered_questions_get_a_dated_answer():
    """Every question on the 2027 pages must be one the question box answers with months."""
    from fastapi.testclient import TestClient
    import server
    client = TestClient(server.app)
    born = {"date": "1995-08-14", "time": "09:20", "latitude": 13.08, "longitude": 80.27, "timezone": "Asia/Kolkata", "certainty": "exact"}
    for pair in newyear.ASK:
        for q, lang in zip(pair, ("ta", "en")):
            assert f'data-ny-ask="{q}"' in newyear.body("simmam", lang) and f'data-ny-ask="{q}"' in newyear.body("", lang)
            reply = client.post("/api/ask", json={**born, "question": q, "lang": lang}).json()
            assert (reply["topic"] == "year" or str(reply["topic"]).startswith("when:")) and re.search(r"20\d\d", reply["answer"]), q
