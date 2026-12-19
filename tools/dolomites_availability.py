#!/usr/bin/env python3
"""Build the start-date availability file for the Dolomites Vajolet Towers trek.

Reads the public month-by-month availability tables on the two huts' own
booking pages (Rifugio Vajolet, then Rifugio Antermoia) and writes one file in
the same shape as tools/hut_availability.py: for each start date, the free beds
at each hut on its night. Rifugio Roda di Vael (night 1) has no public table, so
it is null ("we confirm it when you book"). Runs on a schedule via
.github/workflows/hut-availability.yml.

Free beds are a minimum estimate: the dormitory beds the hut lists as free, plus
one room of each listed room type (a "room with 4 beds" counts as 4).

Usage: python3 tools/dolomites_availability.py OUTPUT.json
"""
import datetime
import html
import json
import re
import sys
import time
import urllib.request

TRIP = "dolomites-hut-to-hut-vajolet"
HUTS = [  # in order of nights. A hut without a url has no public booking table: shown as "we confirm it" (null).
    {"name": "Rifugio Roda di Vael", "url": None, "note": "we confirm it when you book"},
    {"name": "Rifugio Vajolet", "url": "https://booking.rifugiovajolet.com/index_en.php"},
    {"name": "Rifugio Antermoia", "url": "https://www.rifugioantermoia.com/Booking/EN/disponibilita.php"},
]
UA = "contour-expeditions.com availability calendar (a few requests every 6 hours)"
MONTHS = range(6, 11)  # June to October: the huts' summer season
AHEAD = 16  # look this many months ahead
MONTH_NAMES = {m: i for i, m in enumerate(["January", "February", "March", "April", "May", "June", "July",
                                            "August", "September", "October", "November", "December"], 1)}


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "replace")


def beds_in(block):
    """Minimum free beds from one day's pop-up of available room types."""
    text = html.unescape(re.sub(r"<[^>]+>", "|", block))
    total = 0
    for item in (x.strip() for x in text.split("|")):
        dorm = re.search(r"(\d+)\s+posti letto", item, re.I)
        if dorm:
            total += int(dorm.group(1))
        elif re.fullmatch(r"single room", item, re.I):
            total += 1
        else:
            room = re.fullmatch(r"(?:room with|family)\s*(\d+)(?:\s*beds?)?", item, re.I)
            if room:
                total += int(room.group(1))
    return total


def parse_month(page):
    """{iso date: free beds, or -1 when not available} for the month shown on a page."""
    head = re.search(r'<th colspan="5"[^>]*>\s*([A-Za-z]+) (\d{4})\s*<', page)
    if not head:
        raise ValueError("month heading not found")
    month, year = MONTH_NAMES[head.group(1)], int(head.group(2))
    out = {}
    for cls, inner in re.findall(r'<td class="(libero|chiuso)"[^>]*>(.*?)</td>', page, re.S):
        day = int(re.sub(r"<[^>]+>", "", inner).strip())
        iso = datetime.date(year, month, day).isoformat()
        if cls == "chiuso":
            out[iso] = -1
            continue
        pop = re.search(r'id="giorno-%d"[^>]*>(.*?)(?=<div class="reveal"|<td|</tr|</table)' % day, page, re.S)
        out[iso] = beds_in(pop.group(1)) if pop else None
    return month, year, out


def fetch(hut):
    today = datetime.date.today()
    beds = {}
    for k in range(AHEAD + 1):
        m = (today.month - 1 + k) % 12 + 1
        if m not in MONTHS:
            continue
        time.sleep(1)
        month, year, days = parse_month(get(f'{hut["url"]}?prm={today.month}&chm={k}'))
        if month != m:
            raise ValueError(f"asked for month {m}, got {month}/{year}")
        beds.update(days)
    return beds


def main(out):
    per_hut = [fetch(h) if h["url"] else None for h in HUTS]
    nights = len(HUTS)
    first = next(i for i, beds in enumerate(per_hut) if beds is not None)
    days = {}
    for key in sorted(per_hut[first]):
        d0 = datetime.date.fromisoformat(key) - datetime.timedelta(days=first)
        dates = [(d0 + datetime.timedelta(days=n)).isoformat() for n in range(nights)]
        if not all(beds is None or d in beds for d, beds in zip(dates, per_hut)):
            continue
        counts = [None if beds is None else beds[d] for d, beds in zip(dates, per_hut)]
        if all(c == -1 for c in counts if c is not None):
            continue  # every listed hut shut: outside the season
        days[d0.isoformat()] = counts

    data = {
        "trip": TRIP,
        "updated": datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0).isoformat(),
        "huts": [{"name": h["name"], **({"note": h["note"]} if h.get("note") else {})} for h in HUTS],
        "closedLabel": "Not available",
        "days": days,  # start date -> per hut on its night: free beds (minimum), -1 = not available
    }
    with open(out, "w") as f:
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"))
    bookable = sum(1 for c in days.values() if all(n is None or n > 0 for n in c))
    print(f"wrote {out}: {len(days)} start dates, {bookable} available")


if __name__ == "__main__":
    main(sys.argv[1])
