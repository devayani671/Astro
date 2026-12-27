"""Offline birthplace search: nothing the visitor types leaves this server."""

import sys
import unicodedata
from functools import lru_cache
from pathlib import Path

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


SEP = "\x00"


def _typable(name: str) -> bool:
    """Names people can type here: English letters (accents are dropped) and Tamil. Names in
    other scripts are left out, which keeps the index small enough for a small server."""
    return all(not c.isalpha() or c <= "\u024f" or "\u1e00" <= c <= "\u1eff" or "\u0b80" <= c <= "\u0bff"
               for c in name)


# The index, built once from the GeoNames list (python -m places). Reading the full list takes
# about 300 MB, more than a small server should spend; this file needs about a tenth of that.
INDEX_FILE = Path(__file__).with_name("places_index.tsv")


@lru_cache(maxsize=1)
def _index() -> list[tuple[str, tuple]]:
    """(searchable names, place), Indian towns favoured, then by population. The names of a
    town are kept as one string, "\0name\0other name\0", so the index stays small."""
    if not INDEX_FILE.exists():
        build()
    index = []
    with INDEX_FILE.open(encoding="utf-8") as f:
        for line in f:
            names, name, region, latitude, longitude, timezone = line.rstrip("\n").split("\t")
            index.append((names, (name, sys.intern(region), float(latitude), float(longitude), sys.intern(timezone))))
    return index


def build() -> None:
    """Write INDEX_FILE from the GeoNames list that comes with geonamescache."""
    cache = geonamescache.GeonamesCache(min_city_population=1000)
    countries = cache.get_countries()
    cities = cache.get_cities()

    def importance(city):
        return city["population"] * (20 if city["countrycode"] == "IN" else 1)

    index = []
    for city in sorted(cities.values(), key=importance, reverse=True):
        code = city["countrycode"]
        region = [countries[code]["name"]] if code in countries else [code]
        if code == "IN" and city["admin1code"] in INDIA_STATES:
            region.insert(0, INDIA_STATES[city["admin1code"]])
        elif code == "US":
            region.insert(0, city["admin1code"])
        names = {_plain(n) for n in [city["name"], *city["alternatenames"]]}
        names = {n for n in names if n and _typable(n)}
        row = [SEP + SEP.join(sorted(names)) + SEP, city["name"], ", ".join(region),
               repr(city["latitude"]), repr(city["longitude"]), city["timezone"]]
        index.append("\t".join(v.replace("\t", " ").replace("\n", " ") for v in row) + "\n")
    part = INDEX_FILE.with_suffix(".part")
    part.write_text("".join(index), encoding="utf-8")
    part.replace(INDEX_FILE)


def _place(row: tuple) -> dict:
    name, region, latitude, longitude, timezone = row
    return {"name": name, "region": region, "latitude": latitude, "longitude": longitude, "timezone": timezone}


def search(query: str, limit: int = 8) -> list[dict]:
    """Places with a name starting with the query; exact names come first."""
    query = _plain(query)
    if len(query) < 2 or SEP in query:
        return []
    whole, start = SEP + query + SEP, SEP + query
    exact, starts = [], []
    for names, place in _index():
        if whole in names:
            exact.append(place)
        elif len(starts) < limit and start in names:
            starts.append(place)
    return [_place(p) for p in (exact + starts)[:limit]]


if __name__ == "__main__":   # run at deploy time: python -m places
    build()
    print(f"{INDEX_FILE.name}: {len(_index())} places")
