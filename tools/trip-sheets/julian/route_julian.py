"""Trace the Julian Alps treks (Triglav National Park, Slovenia) on OpenStreetMap trails and write route-<trek>.json
(same shape as the other trips' route files). Only the Triglav Summit trek for now (owner, 2026-12-22); the Seven Lakes
Loop and the Triglav Traverse reuse its days and can be added to TREKS later.

Run on the owner's Mac after tools/map-builder/build_map.py slovenia-julian-alps (it leaves the trails and the height
model in ~/contour-maps-data/slovenia-julian-alps):
  ~/contour-maps-data/.venv/bin/python tools/trip-sheets/julian/route_julian.py

Each hut is snapped to the OpenStreetMap hut of that name (tourism=alpine_hut or wilderness_hut) when one is found
near the approximate point below; other places snap to the nearest trail. The line is a shortest path on the trails,
with harder grades (sac_scale) made dearer so the route keeps to the normal hut paths. The summit leg from Dom Planika
is the via ferrata to Triglav and back, so via ferratas are allowed (at a cost) on every leg. Faint paths (trail_visibility) cost more too: without that, Day 1
leaves the signed Voje trail for a barely visible short cut.

Heights: Copernicus 30 m model, smoothed. Walking time: 4 km/h on the flat + 400 m/h up + 800 m/h down, larger part
plus half the smaller (the Swiss hiking formula style used for the other trips).
"""
import collections
import heapq
import json
import math
import os
import unicodedata

from osgeo import gdal

gdal.UseExceptions()
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.expanduser("~/contour-maps-data/slovenia-julian-alps")

# Approximate points (lat, lon) and, for huts, the name to look for in OpenStreetMap.
P = {
    "Stara Fužina": ((46.28793, 13.89366), None),
    "Mostnica falls": ((46.32928, 13.87829), None),  # the hut by the falls: keeps Day 1 in the Voje valley
    "Vodnikov dom": ((46.35590, 13.86125), "vodnikov dom"),
    "Dom Planika": ((46.37132, 13.84602), "planika"),
    "Mali Triglav": ((46.37697, 13.84295), None),  # keeps the summit leg on the normal ridge route
    "Triglav": ((46.37830, 13.83658), None),
    "Tržaška koča na Doliču": ((46.36480, 13.81940), "dolic"),
    "Hribarice": ((46.35507, 13.81590), None),  # Sedlo Hribarice
    "Koča pri Triglavskih jezerih": ((46.31885, 13.77905), "triglavskih jezerih"),
    "Dom na Komni": ((46.28446, 13.77333), "komni"),
    "Savica waterfall": ((46.28969, 13.79920), None),  # the hut and bus stop below the falls
    "Ribčev Laz": ((46.27663, 13.88882), None),
}
SUMMIT = [  # days: places shown, waypoints
    (["Stara Fužina", "Vodnikov dom"], ["Stara Fužina", "Mostnica falls", "Vodnikov dom"]),
    (["Vodnikov dom", "Dom Planika"], ["Vodnikov dom", "Dom Planika"]),
    (["Dom Planika", "Triglav", "Dom Planika", "Tržaška koča na Doliču"], ["Dom Planika", "Mali Triglav", "Triglav", "Mali Triglav", "Dom Planika", "Tržaška koča na Doliču"]),
    (["Tržaška koča na Doliču", "Hribarice", "Koča pri Triglavskih jezerih"], ["Tržaška koča na Doliču", "Hribarice", "Koča pri Triglavskih jezerih"]),
    (["Koča pri Triglavskih jezerih", "Dom na Komni"], ["Koča pri Triglavskih jezerih", "Dom na Komni"]),
    (["Dom na Komni", "Savica waterfall", "Ribčev Laz"], ["Dom na Komni", "Savica waterfall", "Ribčev Laz"]),
]
TREKS = {"summit": SUMMIT}
W = {"demanding_mountain_hiking": 1.1, "alpine_hiking": 1.3, "demanding_alpine_hiking": 2.5, "difficult_alpine_hiking": 4}
VIA_FERRATA = 3
ROAD = {"secondary": 3, "tertiary": 3, "unclassified": 1.3}  # keep to the paths where there is one (the lake shore on Day 6)


VISIBILITY = {"bad": 3, "horrible": 5, "no": 5}  # stay off faint paths, even when they are shorter


def dist(a, b):
    return math.hypot((a[0] - b[0]) * 111000, (a[1] - b[1]) * 111000 * math.cos(math.radians(a[0])))


def plain(s):
    return unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()


# --- trails and huts
G = collections.defaultdict(list)
HUTS = []
with open(os.path.join(DATA, "area.geojsonseq"), encoding="utf-8") as _f:
    for _l in _f:
        _x = json.loads(_l.lstrip("\x1e"))
        _t, _g = _x["properties"], _x["geometry"]
        if _t.get("tourism") in ("alpine_hut", "wilderness_hut"):
            c = _g["coordinates"]
            while isinstance(c[0], list):  # huts drawn as building outlines: take the first corner
                c = c[0]
            if c:
                HUTS.append((plain(_t.get("name")), (c[1], c[0])))
        hw = _t.get("highway")
        if _g["type"] != "LineString" or hw in (None, "proposed", "construction", "motorway", "trunk", "primary"):
            continue
        w = VIA_FERRATA if hw == "via_ferrata" else W.get(_t.get("sac_scale"), ROAD.get(hw, 1)) * VISIBILITY.get(_t.get("trail_visibility"), 1)
        _c = [(la, lo) for lo, la in _g["coordinates"]]
        for _a, _b in zip(_c, _c[1:]):
            G[_a].append((_b, w))
            G[_b].append((_a, w))
NODES = list(G)


def place(name):
    (pt, key) = P[name]
    if key:
        near = [(dist(c, pt), n, c) for n, c in HUTS if key in n and dist(c, pt) < 1500]
        if near:
            d, n, c = min(near)
            print(f"  {name}: OpenStreetMap hut '{n}' ({d:.0f} m from the rough point)")
            pt = c
        else:
            print(f"  {name}: no OpenStreetMap hut found, using the rough point")
    return pt


def route(pts):
    out = []
    for a, b in zip(pts, pts[1:]):
        s, e = (min(NODES, key=lambda n: dist(n, p)) for p in (a, b))
        best, prev, q = {s: 0}, {}, [(0, s)]
        while q:
            x, n = heapq.heappop(q)
            if n == e:
                break
            if x > best[n]:
                continue
            for m, w in G[n]:
                c = x + dist(n, m) * w
                if c < best.get(m, 1e18):
                    best[m], prev[m] = c, n
                    heapq.heappush(q, (c, m))
        leg = [e]
        while leg[-1] != s:
            leg.append(prev[leg[-1]])
        out += leg[::-1][1 if out else 0:]
    return out


_ds = gdal.Open(os.path.join(DATA, "dem.vrt"))
_gt, _A = _ds.GetGeoTransform(), _ds.GetRasterBand(1).ReadAsArray()


def height(la, lo):
    x, y = (lo - _gt[0]) / _gt[1] - .5, (la - _gt[3]) / _gt[5] - .5
    i, j = int(y), int(x)
    a, b = y - i, x - j
    return float((_A[i, j] * (1 - b) + _A[i, j + 1] * b) * (1 - a) + (_A[i + 1, j] * (1 - b) + _A[i + 1, j + 1] * b) * a)


def with_heights(line):
    pts = [line[0]]
    for a, b in zip(line, line[1:]):
        n = max(1, math.ceil(dist(a, b) / 25))
        pts += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(1, n + 1)]
    S = [0.0]
    for a, b in zip(pts, pts[1:]):
        S.append(S[-1] + dist(a, b))
    raw = [height(*p) for p in pts]
    ele, lo, hi = [], 0, 0
    for i, s in enumerate(S):
        r = min(50, s, S[-1] - s)
        while S[lo] < s - r - 1e-6:
            lo += 1
        hi = max(hi, i)
        while hi + 1 < len(S) and S[hi + 1] <= s + r + 1e-6:
            hi += 1
        ele.append(sum(raw[lo:hi + 1]) / (hi + 1 - lo))
    return [[round(p[0], 6), round(p[1], 6), round(h, 1)] for p, h in zip(pts, ele)], S[-1] / 1000


def climbs(coords, tol=5):
    up = down = 0
    ref = coords[0][2]
    for c in coords:
        d = c[2] - ref
        if abs(d) >= tol:
            up, down = (up + d, down) if d > 0 else (up, down - d)
            ref = c[2]
    return up, down


def hours(km, up, down):
    a, b = km / 4, up / 400 + down / 800
    return max(a, b) + min(a, b) / 2


if __name__ == "__main__":
    print(f"{len(G)} trail nodes, {len(HUTS)} huts")
    where = {k: place(k) for k in P}
    for trek, days in TREKS.items():
        out = []
        for n, (names, way) in enumerate(days, 1):
            coords, km = with_heights(route([where[x] for x in way]))
            up, down = climbs(coords)
            out.append({"day": n, "names": names, "km": round(km, 2), "ascent_filtered": round(up), "down_filtered": round(down),
                        "hours": round(hours(km, up, down), 1), "max_ele": max(c[2] for c in coords), "min_ele": min(c[2] for c in coords), "coords": coords})
            print(f"  day {n}: {km:5.1f} km  +{up:.0f} / -{down:.0f} m  {hours(km, up, down):.1f} h  high {max(c[2] for c in coords):.0f}  {names[0]} > {names[-1]}")
        json.dump(out, open(os.path.join(HERE, f"route-{trek}.json"), "w"))
        print(trek, f"{sum(d['km'] for d in out):.1f} km")
