#!/usr/bin/env python3
"""Refuge availability for the Anillo de Picos loops (Picos de Europa, Spain).

The Picos refuges share one booking system (reservarefugios.com). Its public
calendar feed gives, per refuge and month, each date's `is_open` flag and the
free places for the night ("Pernocta"):
    https://reservas.reservarefugios.com/calendar/<refuge id>/<year>/<month>

Writes one calendar file per loop, in the same format as the other hut
calendars (start date -> per night: free beds, null = not open for booking
yet or confirmed by us, -1 = not available):
    python3 tools/picos_availability.py OUT_DIR
Refuge nights not open for booking yet show as "available" (owner, 2026-12-19).
Guesthouse nights (Caín, Bulnes, Poncebos) are always confirmed by hand.
Never link the refuge sites on the website.
"""
import datetime
import json
import os
import sys
import time
import urllib.request

FEED = "https://reservas.reservarefugios.com/calendar/{id}/{y}/{m}"
UA = "Mozilla/5.0 (compatible; ContourExpeditions availability check)"

REFUGES = {  # booking-system id
    "vegarredonda": (5, "Refugio de Vegarredonda"),
    "ario": (6, "Refugio de Vega de Ario"),
    "vegabano": (8, "Refugio de Vegabaño"),
    "urriellu": (4, "Refugio de Vega de Urriellu"),
}
GUESTHOUSE_NOTE = "we confirm it when you book"
OPENS_NOTE = "available"

# Loop -> nights in order (refuge key, or a guesthouse name), and the start-date season.
LOOPS = {
    "picos-de-europa-lakes": (["vegarredonda", "ario"], ((6, 15), (9, 30))),
    "picos-de-europa-vindio": (["vegarredonda", "vegabano", "Guesthouse in Caín", "ario"], ((6, 15), (9, 30))),
    "picos-de-europa-grand": (["vegarredonda", "vegabano", "Guesthouse in Caín", "Guesthouse in Bulnes",
                               "urriellu", "Guesthouse in Poncebos", "ario"], ((6, 20), (9, 15))),
}
MONTHS = (6, 7, 8, 9, 10)


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def season_year():
    """The season to show: this year's until it ends, then next year's."""
    today = datetime.date.today()
    return today.year if today < datetime.date(today.year, 9, 30) else today.year + 1


def fetch(refuge_id, year):
    """{iso date: free places, or None when not open for booking yet}."""
    beds = {}
    for m in MONTHS:
        time.sleep(1)
        for iso, day in get(FEED.format(id=refuge_id, y=year, m=m)).items():
            night = (day.get("services") or {}).get("Pernocta") or {}
            if not day.get("is_open"):
                beds[iso] = None
            else:
                beds[iso] = max(0, int(night.get("quantity_available") or 0))
    if not beds:
        raise ValueError(f"no dates for refuge {refuge_id}")
    return beds


def main(out_dir):
    year = season_year()
    feeds = {k: fetch(rid, year) for k, (rid, _) in REFUGES.items()}
    updated = datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0).isoformat()
    for trip, (nights, ((m0, d0), (m1, d1))) in LOOPS.items():
        huts = []
        for n in nights:
            # Owner (2026-12-19): show refuge nights as available until the refuge opens its
            # season for booking (the central booking system opens each January).
            huts.append({"name": REFUGES[n][1], "note": OPENS_NOTE} if n in REFUGES else {"name": n, "note": GUESTHOUSE_NOTE})
        days = {}
        day = datetime.date(year, m0, d0)
        while day <= datetime.date(year, m1, d1):
            counts = []
            for i, n in enumerate(nights):
                iso = (day + datetime.timedelta(days=i)).isoformat()
                counts.append(feeds[n].get(iso) if n in REFUGES else None)
            days[day.isoformat()] = counts
            day += datetime.timedelta(days=1)
        data = {"trip": trip, "updated": updated, "huts": huts, "closedLabel": "Not available", "days": days}
        out = os.path.join(out_dir, f"{trip}.json")
        with open(out, "w") as f:
            json.dump(data, f, ensure_ascii=False, separators=(",", ":"))
        bookable = sum(1 for c in days.values() if all(x is None or x > 0 for x in c))
        print(f"wrote {out}: {len(days)} start dates, {bookable} available")


if __name__ == "__main__":
    main(sys.argv[1])
