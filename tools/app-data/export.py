#!/usr/bin/env python3
"""Export trip content for the Contour Expeditions app (app/src/data/).

- catalog.json: every trip on the website (for the Explore tab), from tools/site-builder/trips.py.
- trips/swiss-via-alpina.json: the full Via Alpina trip sheet and route, from tools/trip-sheets/.
- trips/vajolet-loop.json: the 4-day Vajolet loop (content_vajolet_loop.py, vajolet-loop/route.json).
- trips/dolomites-hut-to-hut.json: the Vajolet Towers trip sheet and route (content_vajolet.py, vajolet/route.json).
- trips/picos-de-europa-<loop>.json and stops/picos-de-europa-<loop>.json: the three Anillo de Picos loops (content_picos.py).
- trips/portugal-fishermens-trail-<walk>.json and stops/...: the three Fishermen's Trail walks (content_fishermens.py).
- trips/slovenia-julian-alps-<trek>.json and stops/...: the Julian Alps treks (content_julian.py), once julian/route-<trek>.json exists.

Run from the repo root: python3 -I tools/app-data/export.py
"""
import json
import math
import os
os.environ.pop("CE_CONTENT", None)  # a leftover trip-sheet setting must not leak into the Via Alpina export
import re
import tempfile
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


def _itinerary(rows):
    return [{"title": strip_html(r[0]), "meta": strip_html(r[1]) if len(r) > 2 else "", "text": strip_html(r[-1])} for r in rows or []]


def _photo_url(t, key, size="sm"):
    if not key:
        return f"{SITE}/assets/img/photos/{t['image']}"
    return f"{SITE}/assets/img/photos/{t['slug']}-{key}{'-sm' if size == 'sm' else ''}.jpg"


def catalog():
    """Every trip on the website, with enough detail for the in-app trip pages (Explore tab)."""
    trips = load("tools/site-builder", "trips").TRIPS
    faq = load("tools/site-builder", "trip_faqs")
    # The same support answer as the website, on unguided trips
    support = lambda t, x: [] if t["type"] == "guided" else [[faq.SUPPORT, strip_html(faq.support(x))]]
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
                "fitness": strip_html(v["fitness"]),
                "faqs": [[strip_html(q), strip_html(faq.answers(t, v).get(q, a))] for q, a in t.get("extra_faqs", [])] + support(t, v),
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
            "facts": facts,
            "fitness": strip_html(t.get("fitness", "")),
            "itinerary": _itinerary(t.get("itinerary")),
            "included": [strip_html(x) for x in t.get("included", [])],
            "excluded": [strip_html(x) for x in t.get("excluded", [])],
            "variants": variants,
            "faqs": [[strip_html(q), strip_html(a)] for q, a in t.get("extra_faqs", faq.EXTRA.get(t["slug"], []))] + ([] if t.get("variants") else support(t, t)),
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
    names = {s["name"] for s in getattr(c, "STOPS", [])}  # notable stops are shown separately (data/stops)
    points = [{"lat": la, "lon": lo, "ele": round(el), "name": n, "desc": de} for la, lo, el, n, de in gpx.pts_data if n not in names]
    return {
        "slug": "swiss-via-alpina",
        "name": "Swiss Alps: Via Alpina",
        "subtitle": "Best of the Bernese Oberland",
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


def vajolet(module="content_vajolet", slug="dolomites-hut-to-hut", subtitle="Hut to Hut in the Catinaccio"):
    """Dolomites: Vajolet Towers, from tools/trip-sheets: the 3-day trek, or the 4-day loop (content_vajolet_loop)."""
    c = load("tools/trip-sheets", module)
    route = json.load(open(c.ROUTE_FILE))
    days = [{
        "n": d["n"], "title": d["title"], "stats": d["stats"],
        "sections": [{"heading": h, "paragraphs": p} for h, p in d["sections"]],
        "stops": r["names"], "route": simplify(r["coords"]),
        **({"lift": r["lift"]} if r.get("lift") else {}),
    } for d, r in zip(c.DAYS, route)]
    gpx = load("tools/trip-sheets", "make_gpx")
    gpx.pts_data.clear()
    old = os.environ.get("CE_CONTENT")
    os.environ["CE_CONTENT"] = module
    import importlib
    importlib.reload(gpx)
    with tempfile.TemporaryDirectory() as tmp:
        gpx.main(os.path.join(tmp, "route.gpx"))
    if old is None:
        os.environ.pop("CE_CONTENT")
    else:
        os.environ["CE_CONTENT"] = old
    # Notable stops are shown separately in the app (data/stops), so keep only the route's own points here.
    names = {s["name"] for s in c.STOPS}
    points = [{"lat": la, "lon": lo, "ele": round(el), "name": n, "desc": de} for la, lo, el, n, de in gpx.pts_data if n not in names]
    return {
        "slug": slug,
        "name": c.TITLE,
        "subtitle": subtitle,
        "glance": c.GLANCE, "overview": c.OVERVIEW_ROWS, "days": days, "points": points,
        "before": c.BEFORE, "after": c.AFTER,
        "getting": [{"heading": h, "paragraphs": p} for h, p in c.GETTING],
        **({"gettingLabel": c.GETTING_LABEL} if getattr(c, "GETTING_LABEL", None) else {}),
        **({"safetyLabel": c.SAFETY_LABEL} if getattr(c, "SAFETY_LABEL", None) else {}),
        "packing": [{"heading": h, "items": items} for h, items in c.PACKING],
        "safety": c.SAFETY, "contact": c.CONTACT, "disclaimer": c.DISCLAIMER,
        **({"loop": True} if getattr(c, "GPX_LOOP", False) else {}),
        "emergency": {**getattr(c, "EMERGENCY", {"rescue": "112", "rescueName": "Emergency and mountain rescue (Italy)", "europe": "112"}),
                      "support": c.SUPPORT_PHONE, "line24": c.EMERGENCY_PHONE},
    }


def main():
    os.makedirs(os.path.join(OUT, "trips"), exist_ok=True)
    with open(os.path.join(OUT, "catalog.json"), "w", encoding="utf-8") as f:
        json.dump(catalog(), f, ensure_ascii=False, indent=1)
    va = via_alpina()
    with open(os.path.join(OUT, "trips", "swiss-via-alpina.json"), "w", encoding="utf-8") as f:
        json.dump(va, f, ensure_ascii=False)
    print("route points:", [len(d["route"]) for d in va["days"]], "packing groups:", len(va["packing"]))
    vt = vajolet()
    with open(os.path.join(OUT, "trips", "dolomites-hut-to-hut.json"), "w", encoding="utf-8") as f:
        json.dump(vt, f, ensure_ascii=False)
    vl = vajolet("content_vajolet_loop", "vajolet-loop", "Four-Day Loop in the Catinaccio")
    with open(os.path.join(OUT, "trips", "vajolet-loop.json"), "w", encoding="utf-8") as f:
        json.dump(vl, f, ensure_ascii=False)
    print("loop route points:", [len(d["route"]) for d in vl["days"]], [p["name"] for p in vl["points"]])
    print("vajolet route points:", [len(d["route"]) for d in vt["days"]])
    for module, slug in [(f"content_picos_{k}", f"picos-de-europa-{k}") for k in ("lakes", "vindio", "grand")] + \
            [(f"content_fishermens_{k}", f"portugal-fishermens-trail-{k}") for k in ("alentejo", "algarve", "full")] + \
            [(f"content_julian_{k}", f"slovenia-julian-alps-{k}") for k in ("summit",)]:
        if module.startswith("content_julian") and not os.path.exists(os.path.join(ROOT, "tools", "trip-sheets", "julian", f"route-{slug.rsplit('-', 1)[1]}.json")):
            print(slug, "skipped: no route yet (run julian/route_julian.py on the Mac)")
            continue
        c = load("tools/trip-sheets", module)
        with open(os.path.join(OUT, "stops", f"{slug}.json"), "w", encoding="utf-8") as f:
            f.write("[\n" + ",\n".join(" " + json.dumps(s, ensure_ascii=False) for s in c.STOPS) + "\n]\n")
        pt = vajolet(module, slug, c.APP_SUBTITLE)
        with open(os.path.join(OUT, "trips", f"{slug}.json"), "w", encoding="utf-8") as f:
            json.dump(pt, f, ensure_ascii=False)
        print(slug, "route points:", [len(d["route"]) for d in pt["days"]])


if __name__ == "__main__":
    main()
