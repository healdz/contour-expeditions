"""Trip summary stats: the "Trip at a Glance" numbers shown at the top of each itinerary.

Keyed by trip slug, or "slug/version key" for trips with versions. Fields (all optional):
  km, gain      total distance (km) and total ascent (m); shown in miles/feet with metric beside
  longest       (day, km, gain_m, note) for the longest or hardest day; km/gain may be None
  daily         typical time on the trail each day
  sleep         short accommodation summary
  terrain       one line on what underfoot is like
  extra         list of (label, value) for trips where distance isn't the point (climbs, surf); value is HTML
  level         one short line under the difficulty rating: what the trip asks of you (required). Must agree with `fitness` in trips.py
  estimate      True until the route is traced or a partner confirms the figures. The box then says they may change
check() stops the build when these figures, the itinerary, the fitness answer and the traced route disagree.
High point and difficulty come from the trip itself (max_elev, difficulty).
"""

STATS = {
    # Figures from the trip sheet (tools/trip-sheets/content.py)
    "swiss-via-alpina/classic": dict(
        level="Big climbs and steep sections with cables",
        km=39, gain=3350, longest=(1, 12.5, 1350, "Lauterbrunnen to Rotstockhütte"),
        daily="4–6 hours", sleep="Mountain huts, half board", terrain="Alpine trails over two passes above 2,600 m"),
    # Distances from the itinerary; ascent for the longer treks is still to confirm, so it isn't shown
    "swiss-via-alpina/bernese": dict(
        level="Big climbs and steep sections with cables",
        km=70, longest=(3, 18, None, "Alpiglen to Rotstockhütte"), extra=[("High Passes", "4")],
        daily="4–7 hours", sleep="Mountain inns and huts, half board", terrain="Alpine trails, steep and exposed on the last two passes", estimate=True),
    "swiss-via-alpina/full": dict(
        level="Three weeks of long days. For very experienced hikers",
        extra=[("Passes", "14")], daily="5–8 hours most days", sleep="Mountain inns, huts and village hotels, half board",
        terrain="Mountain paths over a pass most days, with steep, exposed sections in the Bernese Oberland", estimate=True),

    # Figures from the Vajolet Towers loop trip sheet (content_vajolet_loop.py)
    "dolomites-hut-to-hut/vajolet": dict(
        level="Rocky trails, with cables in places",
        km=25, gain=1950, longest=(2, 9.5, 900, "Over the Coronelle pass"),
        daily="2–5 hours", sleep="Rifugios, half board", terrain="Rocky mountain trails, cables in places"),
    "dolomites-hut-to-hut/alta-via-1": dict(
        level="Long days on well-marked trails",
        km=120, longest=None, daily="5–7 hours", sleep="Rifugios, half board", terrain="Well-marked mountain trails", estimate=True),
    "dolomites-hut-to-hut/alta-via-2": dict(
        level="Via ferrata sections. For experienced mountain walkers",
        km=160, longest=None, daily="6–8 hours", sleep="Rifugios, half board", terrain="Rough, exposed trails with via ferrata sections", estimate=True),

    # Figures from the Picos trip sheets (content_picos_*.py)
    "picos-de-europa/lakes": dict(
        level="Rocky paths with few markers in places",
        km=36, gain=1700, longest=(1, 14.5, 800, "To the Ordiales viewpoint and Vegarredonda"),
        daily="3–6 hours", sleep="Mountain refuges, half board", terrain="Rocky limestone paths, patchy waymarks"),
    "picos-de-europa/vindio": dict(
        level="Rough ground, some without a path. For experienced hikers",
        km=62, gain=3500, longest=(3, 18.5, 450, "Down to Caín"),
        daily="3–9 hours", sleep="Refuges, half board, and a village guesthouse", terrain="Rough limestone, short easy scrambles"),
    "picos-de-europa/grand": dict(
        level="Rough ground, some without a path. For experienced hikers",
        km=105, gain=5700, longest=(3, 18.5, 450, "Down to Caín"),
        daily="3–9 hours", sleep="Refuges, half board, and village guesthouses", terrain="Rough limestone, short easy scrambles"),

    # Figures from the Fishermen's Trail trip sheets (content_fishermens_*.py), traced from the trail's own map data
    "portugal-fishermens-trail/alentejo": dict(
        level="Little climbing, but a lot of soft sand",
        km=55, gain=650, longest=(3, 21.5, None, "Almograve to Zambujeira do Mar"),
        daily="4–7 hours", sleep="Guesthouses and small hotels, breakfast", terrain="Sandy cliff-top paths and beaches"),
    "portugal-fishermens-trail/algarve": dict(
        level="Long days, soft sand and climbs out of coves",
        km=115, gain=2100, longest=(7, 22.5, None, "Salema to Lagos"),
        daily="4–7 hours", sleep="Guesthouses and small hotels, breakfast", terrain="Cliff paths, sandy tracks and coves"),
    "portugal-fishermens-trail/full": dict(
        level="Eleven walking days in a row, with soft sand",
        km=212, gain=3100, longest=(6, 22.5, None, "Odeceixe to Aljezur"),
        daily="4–7 hours", sleep="Guesthouses and small hotels, breakfast", terrain="Sandy cliff-top paths, beaches and coves"),

    # Julian Alps: Triglav Summit from its traced route (content_julian_summit.py). The Traverse uses the same paths, without the
    # summit. The Seven Lakes Loop isn't traced yet; its figures come from the itinerary
    "slovenia-julian-alps/lakes": dict(
        level="Steep, rocky paths. Short days",
        km=21, gain=1270, longest=(2, 7.5, 400, "Komna to the Triglav Lakes"),
        daily="3–4 hours", sleep="Mountain huts, half board", terrain="Steep, rocky paths, steps and cables in places", estimate=True),
    "slovenia-julian-alps/traverse": dict(
        level="Big drops and cables on Day 2. For experienced hikers",
        km=48, gain=2500, longest=(5, 14, 50, "Komna to Lake Bohinj"),
        daily="3–6 hours", sleep="Mountain huts, half board", terrain="Rocky limestone paths, with cables and big drops on Day 2"),
    "slovenia-julian-alps/summit": dict(
        level="Via ferrata experience or a partner guide needed",
        km=50, gain=2900, longest=(6, 14, 50, "Komna to Lake Bohinj"),
        daily="2–7 hours", sleep="Mountain huts, half board", terrain="Rocky limestone paths, via ferrata to the summit"),

    # Our estimates from the route notes; to check with the partner
    "peru-huayhuash/5-day": dict(
        level="High altitude. No climbing skills needed",
        km=50, gain=2300, longest=(2, 15, 700, "Siula Pass"),
        daily="6–8 hours on most days", sleep="Full-service camping, 1 village night", terrain="High passes above 4,800 m", estimate=True),
    "peru-huayhuash/8-day": dict(
        level="High altitude. No climbing skills needed",
        km=70, gain=3500, longest=(5, 15, 700, "Siula Pass"),
        daily="6–8 hours on most days", sleep="Full-service camping, 1 village night", terrain="High passes above 4,600 m", estimate=True),
    "peru-huayhuash/14-day": dict(
        level="High altitude. No climbing skills needed",
        km=130, gain=6500, longest=(13, 16, None, "Walk out to Llamac"),
        daily="6–8 hours on most days", sleep="Hotel in Huaraz, full-service camping", terrain="Seven high passes, up to 5,050 m", estimate=True),

    "ecuador-mountaineering/chimborazo": dict(
        level="Very high and cold. Fit beginners are welcome",
        gain=1450, extra=[("Summit Night", "+3,150 ft · 10–12 hours")],
        sleep="High camp", terrain="Glacier: crampons, ice axe and rope", estimate=True),
    "ecuador-mountaineering/cotopaxi": dict(
        level="High and cold. Fit beginners are welcome",
        gain=1300, extra=[("Summit Night", "+3,400 ft · 8–10 hours")],
        sleep="Mountain refuge", terrain="Glacier: crampons, ice axe and rope", estimate=True),
    "ecuador-mountaineering/combined": dict(
        level="Two summit nights in six days. Fit beginners are welcome",
        gain=2750, extra=[("Summits", "Cotopaxi and Chimborazo"),
               ("Longest Day", "Chimborazo summit night, 10–12 hours")],
        sleep="Hotel, refuge, lodge and high camp", terrain="Glacier: crampons, ice axe and rope", estimate=True),

    "dolomites-multisport": dict(
        level="Active every day. No climbing experience needed",
        longest=(5, 55, None, "Sella Ronda by bike"),
        extra=[("Active Days", "6: hiking, via ferrata, climbing and biking")],
        daily="4–7 hours", sleep="Alpine hotels, 1 rifugio night", terrain="Trails, via ferrata and mountain roads", estimate=True),
    "morocco-surf-safari": dict(
        level="For intermediate surfers who catch unbroken waves",
        extra=[("Surf Days", "6"), ("Longest Drive", "1–1.5 hours <small>each way</small><span class=\"stat-note\">Day 4: Imsouane</span>")],
        daily="2–4 hours in the water", sleep="Surf guesthouse, same place every night", terrain="Point breaks and beach breaks", estimate=True),
    # Figures from the itinerary
    "balkans-bikepacking": dict(
        level="Long climbs with your gear on the bike",
        km=695, gain=10100, longest=(12, 90, 800, "Žabljak to Foča"),
        daily="4–7 hours in the saddle", sleep="Family guesthouses", terrain="Gravel and quiet roads", estimate=True),
}


# Rooms and meals, first in the stats box (owner, 2026-12-29): it must be clear at a glance whether you sleep in a dorm,
# a private room or both, and which meals the price covers. Every trip and version needs an entry, or the build stops.
# (accommodation, small line below, meals, small line below, "When to Go"). Never list the huts here (owner, 2026-12-29);
# keep the months in line with the trip's dates or departures. Say "private" only when it's confirmed.
_HALF = ("Breakfast and dinner", "Half board. Lunch is on your own")
_BB = ("Breakfast", "Lunch and dinner are on your own")
_ALL = "All meals"
STAY = {
    "swiss-via-alpina/classic": ("Shared dorms", "3 nights in mountain huts", *_HALF, "June to September"),
    "swiss-via-alpina/bernese": ("Inn rooms and shared dorms", "2 nights in mountain inns, 3 in huts", *_HALF, "Late June to mid-September"),
    "swiss-via-alpina/full": ("Hotel and inn rooms, some shared dorms", "Dorms in the mountain huts", *_HALF, "Late June to September"),
    "dolomites-hut-to-hut/vajolet": ("Shared rooms or dorms", "3 nights in rifugios (mountain huts)", *_HALF, "June to early October"),
    "dolomites-hut-to-hut/alta-via-1": ("Shared rooms or dorms, 1 hotel night", "Rifugios (mountain huts) after the first night", "Breakfast and dinner", "Half board at the rifugios. Lunch is on your own", "June to September"),
    "dolomites-hut-to-hut/alta-via-2": ("Shared rooms or dorms, 1 hotel night", "Rifugios (mountain huts) after the first night", "Breakfast and dinner", "Half board at the rifugios. Lunch is on your own", "July to September"),
    "picos-de-europa/lakes": ("Shared bunk rooms", "2 nights in mountain refuges", *_HALF, "Mid-June to September"),
    "picos-de-europa/vindio": ("Shared bunk rooms, 1 guesthouse night", "3 nights in mountain refuges", "Breakfast and dinner", "Half board at the refuges. Lunch, and dinner in Caín, are on your own", "Mid-June to September"),
    "picos-de-europa/grand": ("Shared bunk rooms and guesthouse rooms", "Mountain refuges and village guesthouses", "Breakfast and dinner", "Half board at the refuges. Lunch, and dinner at guesthouses, are on your own", "Late June to mid-September"),
    "portugal-fishermens-trail/alentejo": ("Private rooms", "4 nights in guesthouses and small hotels", *_BB, "All year, best in spring and autumn"),
    "portugal-fishermens-trail/algarve": ("Private rooms", "7 nights in guesthouses and small hotels", *_BB, "All year, best in spring and autumn"),
    "portugal-fishermens-trail/full": ("Private rooms", "12 nights in guesthouses and small hotels", *_BB, "All year, best in spring and autumn"),
    "slovenia-julian-alps/lakes": ("Shared rooms or dorms", "2 nights in mountain huts", *_HALF, "Late June to September"),
    "slovenia-julian-alps/traverse": ("Shared rooms or dorms", "4 nights in mountain huts", *_HALF, "July to mid-September"),
    "slovenia-julian-alps/summit": ("Shared rooms or dorms", "5 nights in mountain huts", *_HALF, "July to mid-September"),
    "peru-huayhuash/5-day": ("Tents", "3 nights camping, 1 in Huayllapa village", _ALL, "From lunch on Day 1 to breakfast on Day 5", "January to September"),
    "peru-huayhuash/8-day": ("Tents", "6 nights camping, 1 in Huayllapa village", _ALL, "From lunch on Day 1 to breakfast on Day 8", "January to September"),
    "peru-huayhuash/14-day": ("Tents and hotel rooms", "9 nights camping, 4 in a Huaraz hotel", "All meals on the trek", "Breakfast in Huaraz", "January to September"),
    "ecuador-mountaineering/chimborazo": ("Tent", "1 night at high camp", _ALL, "Included on the mountain", "March to December"),
    "ecuador-mountaineering/cotopaxi": ("Shared mountain refuge", "1 night at the José Rivas refuge", _ALL, "Included on the mountain", "March to December"),
    "ecuador-mountaineering/combined": ("Hotel, lodge, refuge and tent", "5 nights", "Most meals", "All meals at the refuge, lodge and high camp. Breakfast in Quito", "March to December"),
    "dolomites-multisport": ("Hotel rooms, 1 rifugio night", "6 nights in hotels, 1 in a mountain hut", "7 breakfasts and 5 dinners", "Lunch is on your own", "July and September"),
    "morocco-surf-safari": ("Guesthouse rooms", "7 nights in Taghazout", "Breakfast and packed lunches", "Lunch on surf days. Dinner is on your own", "October to March"),
    "balkans-bikepacking": ("Guesthouse rooms", "13 nights in family guesthouses", *_BB, "Mid-May to June, September to mid-October"),
}


def stats_for(t, v=None):
    return STATS.get(f'{t["slug"]}/{v["key"]}' if v else t["slug"])


# Where each traced route is (tools/trip-sheets/), to check the website against it
_ROUTES = {
    "swiss-via-alpina/classic": "route.json",
    "picos-de-europa/lakes": "picos/route-lakes.json", "picos-de-europa/vindio": "picos/route-vindio.json", "picos-de-europa/grand": "picos/route-grand.json",
    "portugal-fishermens-trail/alentejo": "fishermens/route-alentejo.json", "portugal-fishermens-trail/algarve": "fishermens/route-algarve.json",
    "portugal-fishermens-trail/full": "fishermens/route-full.json", "slovenia-julian-alps/summit": "julian/route-summit.json",
}
# Day 4 of the Via Alpina: the trip sheet's 12 km leaves out part of the traced line
_ROUTE_SKIP = {("swiss-via-alpina/classic", 4)}


def check(trips, sheets):
    """Stop the build when a trip's own figures disagree (2026-12-30). Compares the itinerary's small lines with the stats box,
    the hours in the fitness answer and the traced route. sheets: the tools/trip-sheets folder."""
    import json
    import os
    import re
    bad = []
    rng = r"(\d+(?:\.\d+)?)(?:–(\d+(?:\.\d+)?))? hours"
    for t in trips:
        for v in t.get("variants") or [None]:
            x = {**t, **(v or {})}
            key = f'{t["slug"]}/{v["key"]}' if v else t["slug"]
            st = STATS.get(key)
            if not st or not st.get("level"):
                bad.append(f"{key}: needs figures and a level line in STATS")
                continue
            km, up, hours = {}, {}, []
            for n, day in enumerate(x["itinerary"], 1):
                for part in day[1].split(" · "):
                    if re.search(r"drive|transfer|train|from | to |lift", part):
                        continue
                    m = re.match(r"(?:approx\. |~)?(\d+(?:\.\d+)?) km", part, re.I)
                    if m:
                        km[n] = float(m[1])
                    m = re.search(r"\+([\d,]+) m", part)
                    if m:
                        up[n] = int(m[1].replace(",", ""))
                    m = re.search(rng, part)
                    if m and "hike" not in part.lower():
                        hours.append((float(m[1]), float(m[2] or m[1])))
            total = sum(km.values())
            if st.get("km") and len(km) >= 0.7 * (len(x["itinerary"]) - 2):
                if abs(total - st["km"]) > 0.03 * st["km"]:
                    bad.append(f'{key}: the days add up to {total:g} km, the stats box says {st["km"]} km')
                if st.get("longest") and st["longest"][1] and (km.get(st["longest"][0]) != st["longest"][1] or st["longest"][1] != max(km.values())):
                    bad.append(f"{key}: the longest day in the stats box isn't the longest in the itinerary")
                if st.get("gain") and len(up) >= len(km) - 1 and abs(sum(up.values()) - st["gain"]) > 0.05 * st["gain"]:
                    bad.append(f'{key}: the days climb {sum(up.values())} m, the stats box says {st["gain"]} m')
            daily = re.search(rng, st.get("daily", ""))
            if daily and "most days" not in st["daily"] and hours:
                lo, hi = float(daily[1]), float(daily[2] or daily[1])
                if min(a for a, _ in hours) < lo - 0.5 or max(b for _, b in hours) != hi:
                    bad.append(f'{key}: the itinerary has days of {min(a for a, _ in hours):g} to {max(b for _, b in hours):g} hours, the stats box says {st["daily"]}')
            for m in re.finditer(rng + " a day", x["fitness"]):
                if daily and m.groups() != daily.groups():
                    bad.append(f'{key}: the fitness answer says "{m[0]}", the stats box says {st["daily"]}')
            if key in _ROUTES:
                for i, r in enumerate(json.load(open(os.path.join(sheets, _ROUTES[key]), encoding="utf-8")), 1):
                    n = r.get("day", i)
                    if (key, n) not in _ROUTE_SKIP and abs(km.get(n, 0) - r["km"]) > 0.6:
                        bad.append(f'{key}: Day {n} says {km.get(n, 0):g} km, the traced route is {r["km"]:.1f} km')
    if bad:
        raise SystemExit("Trip details don't match:\n  " + "\n  ".join(bad))
