#!/usr/bin/env python3
"""Export trip content for the Contour Expeditions app (app/src/data/).

- catalog.json: every trip on the website (for the Explore tab), from tools/site-builder/trips.py.
- trips/swiss-via-alpina.json: the full Via Alpina trip sheet and route, from tools/trip-sheets/.

Run from the repo root: python3 -I tools/app-data/export.py
"""
import json
import math
import os
import re
import tempfile
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "app", "src", "data")
SITE = "https://contour-expeditions.com"


def load(folder, name):
    sys.path.insert(0, os.path.join(ROOT, folder))
    mod = __import__(name)
    sys.path.pop(0)
    return mod


def strip_html(s):
    return re.sub(r"<[^>]+>", "", s or "").strip()


def simplify(coords, tol_m=8):
    """Douglas-Peucker on lat/lon/ele points (tolerance in metres), keeps the shape with far fewer points."""
    if len(coords) < 3:
        return coords
    lat0 = math.radians(coords[0][0])
    pts = [((c[1]) * 111320 * math.cos(lat0), c[0] * 110540) for c in coords]
    keep = [False] * len(coords)
    keep[0] = keep[-1] = True
    stack = [(0, len(coords) - 1)]
    while stack:
        a, b = stack.pop()
        ax, ay = pts[a]
        bx, by = pts[b]
        dx, dy = bx - ax, by - ay
        norm = math.hypot(dx, dy) or 1e-9
        best, idx = 0, None
        for i in range(a + 1, b):
            d = abs(dy * (pts[i][0] - ax) - dx * (pts[i][1] - ay)) / norm
            if d > best:
                best, idx = d, i
        if idx is not None and best > tol_m:
            keep[idx] = True
            stack += [(a, idx), (idx, b)]
    return [[round(c[0], 6), round(c[1], 6), round(c[2])] for c, k in zip(coords, keep) if k]


def _itinerary(rows):
    return [{"title": strip_html(r[0]), "meta": strip_html(r[1]) if len(r) > 2 else "", "text": strip_html(r[-1])} for r in rows or []]


def _photo_url(t, key, size="sm"):
    if not key:
        return f"{SITE}/assets/img/photos/{t['image']}"
    return f"{SITE}/assets/img/photos/{t['slug']}-{key}{'-sm' if size == 'sm' else ''}.jpg"


def catalog():
    """Every trip on the website, with enough detail for the in-app trip pages (Explore tab)."""
    trips = load("tools/site-builder", "trips").TRIPS
    out = []
    for t in trips:
        photo = t.get("thumb") or t.get("image")
        facts = [(k, strip_html(str(t[f]))) for k, f in [
            ("Duration", "duration"), ("Group size", "group"), ("Start / finish", "start_end"),
            ("Accommodation", "accommodation"), ("Activities", "activities"), ("Highest point", "max_elev"),
        ] if t.get(f)]
        variants = []
        for v in t.get("variants", []):
            variants.append({
                "key": v["key"], "label": v.get("label", ""), "name": strip_html(v.get("name", "")),
                "blurb": strip_html(v.get("blurb", "")), "duration": v.get("duration", ""), "price": v.get("price", ""),
                "difficulty": v.get("difficulty"), "max_elev": v.get("max_elev", ""),
                "accommodation": strip_html(v.get("accommodation", "")),
                "itinerary": _itinerary(v.get("itinerary")), "included": [strip_html(x) for x in v.get("included", [])],
                "excluded": [strip_html(x) for x in v.get("excluded", [])],
                "book": f"{SITE}/reserve?trip={v.get('value', t['slug'])}",
            })
        out.append({
            "slug": t["slug"],
            "type": t["type"],
            "name": t["name"],
            "subtitle": t.get("subtitle", ""),
            "price": t.get("price", ""),
            "price_confirmed": bool(t.get("price_confirmed")),
            "duration": t.get("duration", ""),
            "difficulty": t.get("difficulty"),
            "summary": strip_html(t.get("card", "")),
            "overview": strip_html(t.get("overview", "")),
            "why": [[strip_html(a), strip_html(b)] for a, b in t.get("why", [])],
            "facts": facts,
            "fitness": strip_html(t.get("fitness", "")),
            "itinerary": _itinerary(t.get("itinerary")),
            "included": [strip_html(x) for x in t.get("included", [])],
            "excluded": [strip_html(x) for x in t.get("excluded", [])],
            "variants": variants,
            "faqs": [[strip_html(q), strip_html(a)] for q, a in t.get("extra_faqs", [])],
            "image": f"{SITE}/assets/img/photos/{photo}" if photo else None,
            "hero": f"{SITE}/assets/img/photos/{t['image']}" if t.get("image") else None,
            "gallery": [{"url": _photo_url(t, k), "alt": alt} for k, alt in t.get("gallery", [])],
            "url": f"{SITE}/trips/{t['slug']}",
            "book": f"{SITE}/reserve?trip={t['slug']}",
        })
    # Same order as the website listing pages: Swiss first, then Dolomites hut to hut.
    first = ["swiss-via-alpina", "dolomites-hut-to-hut"]
    out.sort(key=lambda x: (x["type"] != "unguided", first.index(x["slug"]) if x["slug"] in first else 9))
    return out


# The huts are half board (dinner and breakfast), so lunches and snacks come first on the app's packing list.
LUNCH = {
    "heading": "Lunch and snacks",
    "note": "Your huts include dinner and breakfast (half board). Lunch and snacks each day are up to you.",
    "items": [
        "Day 1 lunch — Buy it in Lauterbrunnen or Mürren (your last shops and cash machines), or eat at the Spielbodenalp farm restaurant when it's open",
        "Day 1 snacks — Bars, nuts or chocolate for the long climb (+1,500 m)",
        "Day 2 lunch — Order a packed lunch at the Rotstockhütte the evening before",
        "Day 2 snacks — There are no shops and no reliable water between the huts: carry 1.5–2 litres",
        "Day 3 lunch — Order a packed lunch at the Gspaltenhornhütte the evening before",
        "Day 3 snacks — Extra energy for the long climb over the Hohtürli",
        "Day 4 lunch — Lakeside restaurants at the Oeschinensee, or a packed lunch from the Blüemlisalphütte",
        "Day 4 snacks — For the long descent to Kandersteg",
    ],
}


# Offline topo map for the app: swisstopo's national map (free to use with credit), downloaded to the phone
# when the guest adds their trip. Zooms 11-14 cover the whole area; 15-16 a corridor along the route.
SWISSTOPO = "https://wmts.geo.admin.ch/1.0.0/ch.swisstopo.pixelkarte-farbe/default/current/3857/{z}/{x}/{y}.jpeg"


def tile_xy(lat, lon, z):
    n = 2 ** z
    x = int((lon + 180) / 360 * n)
    y = int((1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n)
    return x, y


def map_tiles(coords, pad_km=3.0, corridor_m=900):
    lats = [c[0] for c in coords]
    lons = [c[1] for c in coords]
    dlat = pad_km / 110.54
    dlon = pad_km / (111.32 * math.cos(math.radians(sum(lats) / len(lats))))
    tiles = set()
    for z in range(11, 15):
        x0, y0 = tile_xy(max(lats) + dlat, min(lons) - dlon, z)
        x1, y1 = tile_xy(min(lats) - dlat, max(lons) + dlon, z)
        tiles |= {(z, x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)}
    clat = corridor_m / 110540
    clon = corridor_m / (111320 * math.cos(math.radians(lats[0])))
    for z in (15, 16):
        for la, lo, *_ in coords:
            x0, y0 = tile_xy(la + clat, lo - clon, z)
            x1, y1 = tile_xy(la - clat, lo + clon, z)
            tiles |= {(z, x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)}
    return sorted(tiles)


def via_alpina():
    c = load("tools/trip-sheets", "content")
    route = json.load(open(os.path.join(ROOT, "tools", "trip-sheets", "route.json")))
    days = []
    for d, r in zip(c.DAYS, route):
        days.append({
            "n": d["n"], "title": d["title"], "stats": d["stats"],
            "sections": [{"heading": h, "paragraphs": p} for h, p in d["sections"]],
            "stops": r["names"],
            "route": simplify(r["coords"]),
        })
    # Waypoints shared with the GPX file.
    gpx = load("tools/trip-sheets", "make_gpx")
    gpx.pts_data.clear()
    with tempfile.TemporaryDirectory() as tmp:
        gpx.main(os.path.join(tmp, "route.gpx"))
    points = [{"lat": la, "lon": lo, "ele": round(el), "name": n, "desc": de} for la, lo, el, n, de in gpx.pts_data]
    return {
        "slug": "swiss-via-alpina",
        "name": "Swiss Alps: Via Alpina",
        "subtitle": "Hut to Hut Beneath the Jungfrau",
        "glance": c.GLANCE,
        "overview": c.OVERVIEW_ROWS,
        "days": days,
        "points": points,
        "before": c.BEFORE,
        "after": c.AFTER,
        "getting": [{"heading": h, "paragraphs": p} for h, p in c.GETTING],
        "packing": [LUNCH] + [{"heading": h, "items": items} for h, items in c.PACKING if h != "Food"],
        "map": {
            "id": "swisstopo-va1",
            "template": SWISSTOPO,
            "attribution": "Map © swisstopo",
            "tiles": map_tiles([p for r in route for p in r["coords"]]),
        },
        "safety": c.SAFETY,
        "contact": c.CONTACT,
        "disclaimer": c.DISCLAIMER,
        "emergency": {"rescue": "1414", "europe": "112", "support": c.SUPPORT_PHONE, "line24": c.EMERGENCY_PHONE},
    }


def main():
    os.makedirs(os.path.join(OUT, "trips"), exist_ok=True)
    with open(os.path.join(OUT, "catalog.json"), "w", encoding="utf-8") as f:
        json.dump(catalog(), f, ensure_ascii=False, indent=1)
    va = via_alpina()
    with open(os.path.join(OUT, "trips", "swiss-via-alpina.json"), "w", encoding="utf-8") as f:
        json.dump(va, f, ensure_ascii=False)
    print("route points:", [len(d["route"]) for d in va["days"]], "packing groups:", len(va["packing"]),
          "map tiles:", len(va["map"]["tiles"]))


if __name__ == "__main__":
    main()
