"""Offline birthplace search: nothing the visitor types leaves this server."""

import unicodedata
from functools import lru_cache

import geonamescache

# GeoNames state codes, to tell apart Indian towns that share a name.
INDIA_STATES = {
    "01": "Andaman and Nicobar", "02": "Andhra Pradesh", "03": "Assam",
    "05": "Chandigarh", "07": "Delhi", "09": "Gujarat", "10": "Haryana",
    "11": "Himachal Pradesh", "12": "Jammu and Kashmir", "13": "Kerala",
    "14": "Lakshadweep", "16": "Maharashtra", "17": "Manipur",
    "18": "Meghalaya", "19": "Karnataka", "20": "Nagaland", "21": "Odisha",
    "22": "Puducherry", "23": "Punjab", "24": "Rajasthan", "25": "Tamil Nadu",
    "26": "Tripura", "28": "West Bengal", "29": "Sikkim",
    "30": "Arunachal Pradesh", "31": "Mizoram", "33": "Goa", "34": "Bihar",
    "35": "Madhya Pradesh", "36": "Uttar Pradesh", "37": "Chhattisgarh",
    "38": "Jharkhand", "39": "Uttarakhand", "40": "Telangana", "41": "Ladakh",
}


def _plain(text: str) -> str:
    """Lower case without accents, so "Málaga" is found by "malaga"."""
    split = unicodedata.normalize("NFD", text.casefold())
    return "".join(c for c in split if unicodedata.category(c) != "Mn").strip()


@lru_cache(maxsize=1)
def _index() -> list[tuple[list[str], dict]]:
    """(searchable names, place), Indian towns favoured, then by population."""
    cache = geonamescache.GeonamesCache(min_city_population=1000)
    countries = cache.get_countries()

    def importance(city):
        return city["population"] * (20 if city["countrycode"] == "IN" else 1)

    index = []
    for city in sorted(cache.get_cities().values(), key=importance, reverse=True):
        code = city["countrycode"]
        region = [countries[code]["name"]] if code in countries else [code]
        if code == "IN" and city["admin1code"] in INDIA_STATES:
            region.insert(0, INDIA_STATES[city["admin1code"]])
        elif code == "US":
            region.insert(0, city["admin1code"])
        names = {_plain(n) for n in [city["name"], *city["alternatenames"]]}
        index.append((sorted(names - {""}), {
            "name": city["name"], "region": ", ".join(region),
            "latitude": city["latitude"], "longitude": city["longitude"],
            "timezone": city["timezone"]}))
    return index


def search(query: str, limit: int = 8) -> list[dict]:
    """Places with a name starting with the query; exact names come first."""
    query = _plain(query)
    if len(query) < 2:
        return []
    exact, starts = [], []
    for names, place in _index():
        if query in names:
            exact.append(place)
        elif len(starts) < limit and any(n.startswith(query) for n in names):
            starts.append(place)
    return (exact + starts)[:limit]
