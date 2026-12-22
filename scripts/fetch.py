"""Download every event in NOAA NCEI's Global Historical Tsunami Database into archive/.
    python3 scripts/fetch.py        (standard library only)

The API returns 200 events a page. Writes archive/events.json (all pages joined, one event per line,
sorted by id, fields as NOAA sends them) and archive/sources.json (URL, bytes, sha256, date).
Stops if pages are missing or the number of events is not the total NOAA reports.
"""
import datetime, hashlib, json, pathlib, time, urllib.request

ARCHIVE = pathlib.Path(__file__).resolve().parent.parent / "archive"
UA = "datahub-commons-refresh/1.0 (+https://github.com/datasets; hello@datahub.io)"
URL = "https://www.ngdc.noaa.gov/hazel/hazard-service/api/v1/tsunamis/events?itemsPerPage=200&page={}"


def get(url):
    for attempt in range(1, 6):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=60) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001 - retry network errors, then fail loudly
            if attempt == 5:
                raise SystemExit(f"fetch: {url}: {e}")
            time.sleep(5 * attempt)


events, page, pages, files = [], 1, 1, []
while page <= pages:
    url = URL.format(page)
    body = get(url)
    d = json.loads(body)
    pages, total = d["totalPages"], d["totalItems"]
    events += d["items"]
    files.append({"url": url, "bytes": len(body), "sha256": hashlib.sha256(body).hexdigest()})
    page += 1
    time.sleep(0.5)
if len(events) != total or len({e["id"] for e in events}) != total:
    raise SystemExit(f"fetch: got {len(events)} events, NOAA reports {total}")
events.sort(key=lambda e: e["id"])
out = "[\n" + ",\n".join(json.dumps(e, ensure_ascii=False, sort_keys=True) for e in events) + "\n]\n"
(ARCHIVE / "events.json").write_text(out, encoding="utf-8")
print(f"{total} events, {pages} pages")
meta = {"retrieved": datetime.date.today().isoformat(), "userAgent": UA, "events": total,
        "joined": {"name": "events.json", "bytes": len(out.encode()), "sha256": hashlib.sha256(out.encode()).hexdigest()},
        "files": files}
(ARCHIVE / "sources.json").write_text(json.dumps(meta, indent=2) + "\n")
