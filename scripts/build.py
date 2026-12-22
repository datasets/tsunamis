"""Build data/*.csv from archive/events.json (NOAA NCEI Global Historical Tsunami Database).
    python3 scripts/build.py        (standard library only)

events.csv: one row per event NOAA rates from very doubtful to definite.
excluded-entries.csv: the entries NOAA marks as erroneous or as seiches, same columns.
deadliest-since-1900.csv and highest-waves.csv: the top 20 (and ties) probable or definite tsunamis.
Codes are turned into NOAA's own words (HazEL field definitions). Stops if a code is unknown, a field
disappears, ids repeat, tsunami deaths exceed total deaths, or the database shrinks.
"""
import csv, datetime, json, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
CAUSE = {0: "Unknown", 1: "Earthquake", 2: "Questionable earthquake", 3: "Earthquake and landslide",
         4: "Volcano and earthquake", 5: "Volcano, earthquake and landslide", 6: "Volcano",
         7: "Volcano and landslide", 8: "Landslide", 9: "Meteorological", 10: "Explosion", 11: "Astronomical tide"}
VALIDITY = {-1: "Erroneous entry", 0: "Seiche only", 1: "Very doubtful", 2: "Questionable", 3: "Probable", 4: "Definite"}
DEATHS_RANGE = {1: "1 to 50", 2: "51 to 100", 3: "101 to 1,000", 4: "Over 1,000"}
REGION = {30: "Red Sea and Persian Gulf", 40: "Black Sea and Caspian Sea", 50: "Mediterranean Sea",
          60: "Indian Ocean", 70: "Southeast Atlantic Ocean", 71: "Southwest Atlantic Ocean",
          72: "Northwest Atlantic Ocean", 73: "Northeast Atlantic Ocean", 74: "Caribbean Sea",
          75: "East Coast of USA and Canada", 76: "Gulf of Mexico", 77: "West Coast of Africa",
          78: "Central Africa", 80: "Hawaii", 81: "Eastern Australia, New Zealand and South Pacific",
          82: "New Caledonia, New Guinea, Solomon Islands and Vanuatu", 83: "Indonesia (Pacific) and Malaysia",
          84: "China, Korea, Philippines and Taiwan", 85: "Japan", 86: "Kamchatka and Kuril Islands",
          87: "Alaska", 88: "West Coast of North and Central America", 89: "West Coast of South America"}
# NOAA writes these three countries two ways
COUNTRY = {"HOLLAND": "Netherlands", "SCOTLAND": "UK", "NAOERO": "Nauru"}
# Familiar names for the charts; an event not listed falls back to NOAA's place name and the year
NAMES = {2439: "Indian Ocean", 5413: "Tohoku, Japan", 1829: "Kamchatka, Russia", 2086: "Moro Gulf, Philippines",
         5689: "Sulawesi, Indonesia", 1661: "Sanriku, Japan", 1902: "Southern Chile", 1349: "Sumatra, Indonesia",
         1373: "Messina, Italy", 5569: "Vajont dam, Italy", 1765: "Dominican Republic", 2281: "Papua New Guinea",
         1770: "Nankai, Japan", 2115: "Lembata, Indonesia", 1756: "Tonankai, Japan", 2214: "Flores, Indonesia",
         1331: "Ecuador", 2832: "Java, Indonesia", 1880: "Lituya Bay, Alaska", 1694: "Lituya Bay, Alaska",
         805: "Lituya Bay, Alaska", 6045: "Tracy Arm, Alaska", 3018: "Mount St. Helens, USA",
         5911: "Dickson Fjord, Greenland", 5596: "Taan Fjord, Alaska", 6168: "Ecstall River, Canada",
         6167: "Altar volcano, Ecuador", 3: "Santorini, Greece", 551: "Shumagin Islands, Alaska",
         419: "Hokkaido, Japan", 5714: "Bureya, Russia", 5908: "Iceland", 2122: "Tumaco, Colombia"}
COLS = ["id", "year", "month", "day", "date", "country", "location", "region", "latitude", "longitude", "cause",
        "validity", "earthquake_magnitude", "max_water_height_m", "places_observed", "deaths", "deaths_range",
        "total_deaths", "total_deaths_range", "inland_water"]
UPPER = {"USA", "UK", "II", "III"}
LOWER = {"of", "and", "the", "in", "off", "de", "la", "near", "to", "from", "at", "between", "del", "du", "et"}
STATE = re.compile(r"(?:(?<=,)|(?<=, ))[A-Z]{2}(?=$| \()|^AR(?=:)")


def tidy(s):
    """NOAA writes places in capitals: SE. ALASKA, AK -> SE. Alaska, AK."""
    s = " ".join((s or "").split())
    states = {m.start() for m in STATE.finditer(s)}

    def word(m):
        w = m.group()
        if w in UPPER or m.start() in states or re.fullmatch(r"[NS]?[NS]?[EW]?", w):
            return w
        if m.start() > 0 and w.lower() in LOWER and s[m.start() - 2:m.start()] not in (": ", ", "):
            return w.lower()
        if w.startswith("D'"):
            return "d'" + w[2:].capitalize()
        return w[0] + w[1:].lower()
    return re.sub(r"[^\W\d_]+(?:['’][^\W\d_]+)*", word, s)


def code(table, e, field):
    v = e.get(field)
    if v is None:
        return ""
    if v not in table:
        raise SystemExit(f"build: event {e['id']}: unknown {field} {v}")
    return table[v]


def num(v):
    return "" if v is None else int(v) if float(v).is_integer() else v


events = json.loads((ROOT / "archive" / "events.json").read_text(encoding="utf-8"))
if len(events) < 3100 or len({e["id"] for e in events}) != len(events):
    raise SystemExit(f"build: {len(events)} events, or repeated ids")
seen = {k for e in events for k in e}
need = {"id", "year", "month", "day", "country", "locationName", "regionCode", "latitude", "longitude", "causeCode",
        "eventValidity", "eqMagnitude", "maxWaterHeight", "numRunups", "deaths", "deathsAmountOrder", "deathsTotal",
        "deathsAmountOrderTotal", "oceanicTsunami"}
if need - seen:
    raise SystemExit(f"build: fields gone from the source: {need - seen}")

rows = []
for e in events:
    y, m, d = e["year"], e.get("month"), e.get("day")
    if not -2000 <= y <= datetime.date.today().year or y == 0:
        raise SystemExit(f"build: event {e['id']}: year {y}")
    try:
        date = datetime.date(y, m, d).isoformat() if y > 0 and m and d else ""
    except ValueError:  # one entry is dated 29 February 1854, a day that did not exist
        date = ""
    dead, total = e.get("deaths"), e.get("deathsTotal")
    if dead is not None and total is not None and dead > total:
        raise SystemExit(f"build: event {e['id']}: {dead} tsunami deaths, {total} in total")
    rows.append(dict(zip(COLS, [
        e["id"], y, num(m), num(d), date, COUNTRY.get(e.get("country"), tidy(e.get("country"))),
        tidy(e.get("locationName")), code(REGION, e, "regionCode"), num(e.get("latitude")), num(e.get("longitude")),
        code(CAUSE, e, "causeCode"), code(VALIDITY, e, "eventValidity"), num(e.get("eqMagnitude")),
        num(e.get("maxWaterHeight")), e["numRunups"], num(dead), code(DEATHS_RANGE, e, "deathsAmountOrder"),
        num(total), code(DEATHS_RANGE, e, "deathsAmountOrderTotal"), "no" if e["oceanicTsunami"] else "yes"])))
rows.sort(key=lambda r: (r["year"], r["month"] or 0, r["day"] or 0, r["id"]))
kept = [r for r in rows if r["validity"] not in ("Erroneous entry", "Seiche only")]
out = [r for r in rows if r["validity"] in ("Erroneous entry", "Seiche only")]


def write(name, cols, data):
    with open(ROOT / "data" / name, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, cols, extrasaction="ignore", lineterminator="\n")
        w.writeheader()
        w.writerows(data)
    print(f"{name}: {len(data)} rows")


def top(data, field):
    best = sorted((r for r in data if r[field] != "" and r["validity"] in ("Probable", "Definite")),
                  key=lambda r: (-r[field], r["year"], r["id"]))
    best = [r for r in best if r[field] >= best[19][field]]  # 20, plus any tied with the 20th
    ranks = [1 + sum(o[field] > r[field] for o in best) for r in best]  # ties share a rank
    for i, r in enumerate(best):
        place = NAMES.get(r["id"]) or r["location"] + ("" if r["country"] in r["location"] else ", " + r["country"])
        best[i] = {**r, "rank": ranks[i], "event": place}
    return best


(ROOT / "data").mkdir(exist_ok=True)
write("events.csv", COLS, kept)
write("excluded-entries.csv", COLS, out)
write("deadliest-since-1900.csv", ["rank", "id", "event", "year", "country", "cause", "deaths", "total_deaths"],
      top([r for r in kept if r["year"] >= 1900], "deaths"))
write("highest-waves.csv", ["rank", "id", "event", "year", "country", "cause", "max_water_height_m", "deaths",
                           "deaths_range"],
      top(kept, "max_water_height_m"))
