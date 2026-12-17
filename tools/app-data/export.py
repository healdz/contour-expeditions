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
import sys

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


def catalog():
    trips = load("tools/site-builder", "trips").TRIPS
    out = []
    for t in trips:
        photo = t.get("thumb") or t.get("image")
        out.append({
            "slug": t["slug"],
            "type": t["type"],
            "name": t["name"],
            "subtitle": t.get("subtitle", ""),
            "price": t.get("price", ""),
            "duration": t.get("duration", ""),
            "difficulty": t.get("difficulty"),
            "summary": strip_html(t.get("card", "")),
            "image": f"{SITE}/assets/img/photos/{photo}" if photo else None,
            "url": f"{SITE}/trips/{t['slug']}",
        })
    # Same order as the website listing pages: Swiss first, then Dolomites hut to hut.
    first = ["swiss-via-alpina", "dolomites-hut-to-hut"]
    out.sort(key=lambda x: (x["type"] != "unguided", first.index(x["slug"]) if x["slug"] in first else 9))
    return out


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
    gpx.main(os.devnull)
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
        "packing": [{"heading": h, "items": items} for h, items in c.PACKING],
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
    print("route points:", [len(d["route"]) for d in va["days"]], "packing groups:", len(va["packing"]))


if __name__ == "__main__":
    main()
