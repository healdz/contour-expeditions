"""Trace the three Anillo de Picos loops on OpenStreetMap trails and write route-lakes.json, route-vindio.json and
route-grand.json (same shape as the Via Alpina and Vajolet route files).

Run after tools/map-builder/build_map.py picos-de-europa (it leaves the trails and the height model in ~/contour-maps-data):
  ~/contour-maps-data/.venv/bin/python tools/trip-sheets/picos/route_picos.py

Two ways of tracing, chosen per leg:
- "brouter": BRouter's hiking-mountain profile, as for the other trips. Only waypoint coordinates are sent.
- "osm": shortest path on the same OpenStreetMap trails, worked out here. Needed where BRouter refuses the real route:
  the high route over the Western Massif (Vega Huerta, Collado del Burro) and the Canal de Trea are graded alpine (T4),
  so BRouter goes a long way round (32 km instead of 15 km, or up the Canal de Culiembro).

Heights: Copernicus 30 m model, smoothed. The Cares Gorge path is cut into a cliff where no height model is reliable,
so between Caín and the high point at Los Collados its height is interpolated (the path is close to level there).
Walking time: Swiss hiking formula style, 4 km/h on the flat + 400 m/h up + 800 m/h steep down, larger part plus half the smaller.
"""
import collections
import heapq
import json
import math
import os
import time
import urllib.request

from osgeo import gdal

gdal.UseExceptions()
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.expanduser("~/contour-maps-data/picos-de-europa")

# From OpenStreetMap.
P = {
    "Lagos de Covadonga": (43.27641, -4.98580),        # Buferrera, where the bus from Cangas de Onís stops
    "Lago Enol": (43.2690, -4.9965),
    "Refugio de Vegarredonda": (43.23441, -4.99301),
    "Mirador de Ordiales": (43.22429, -5.01204),
    "Refugio de Vega de Ario": (43.24293, -4.92318),
    "Lago de la Ercina": (43.2698, -4.9790),
    "Vega Huerta": (43.19187, -4.96068),
    "Collado del Burro": (43.17754, -4.96294),
    "Refugio de Vegabaño": (43.16597, -5.00493),
    "Posada de Valdeón": (43.15247, -4.92058),
    "Caín": (43.21337, -4.90524),
    "Puente Bolín": (43.22782, -4.89491),              # foot of the Canal de Trea
    "Cares trailhead": (43.25430, -4.83685),           # where the Cares and Bulnes paths meet the road
    "Poncebos": (43.25734, -4.83220),                  # guesthouses
    "Bulnes": (43.23531, -4.81979),
    "Collado de Pandébano": (43.23262, -4.78693),
    "Refugio de Vega de Urriellu": (43.20283, -4.82131),
}
LC, VRD, ORD, ARIO, VBN, URR = ("Lagos de Covadonga", "Refugio de Vegarredonda", "Mirador de Ordiales", "Refugio de Vega de Ario",
                                "Refugio de Vegabaño", "Refugio de Vega de Urriellu")
# Each day: the places shown, and its legs (method, waypoints).
D_START = ([LC, ORD, VRD], [("brouter", [LC, "Lago Enol", VRD, ORD, VRD])])
D_ARIO = ([VRD, ARIO], [("brouter", [VRD, ARIO])])
D_END = ([ARIO, "Lago de la Ercina", LC], [("brouter", [ARIO, "Lago de la Ercina", LC])])
D_HIGH = ([VRD, "Vega Huerta", "Collado del Burro", VBN], [("osm", [VRD, "Vega Huerta", "Collado del Burro", VBN])])
D_VALLEY = ([VBN, "Posada de Valdeón", "Caín"], [("osm", [VBN, "Posada de Valdeón", "Caín"])])
LOOPS = {
    "lakes": [D_START, D_ARIO, D_END],
    "vindio": [D_START, D_HIGH, D_VALLEY,
               (["Caín", "Puente Bolín", ARIO], [("brouter", ["Caín", "Puente Bolín"]), ("osm", ["Puente Bolín", ARIO])]), D_END],
    "grand": [D_START, D_HIGH, D_VALLEY,
              (["Caín", "Poncebos", "Bulnes"], [("brouter", ["Caín", "Cares trailhead", "Bulnes"])]),
              (["Bulnes", "Collado de Pandébano", URR], [("brouter", ["Bulnes", "Collado de Pandébano", URR])]),
              ([URR, "Collado de Pandébano", "Bulnes", "Poncebos"],
               [("brouter", [URR, "Collado de Pandébano", "Bulnes", "Cares trailhead"]), ("osm", ["Cares trailhead", "Poncebos"])]),
              (["Poncebos", "Puente Bolín", ARIO],
               [("osm", ["Poncebos", "Cares trailhead"]), ("brouter", ["Cares trailhead", "Puente Bolín"]), ("osm", ["Puente Bolín", ARIO])]),
              D_END],
}
# The Cares path between these two spots is levelled out (lat, lon, height).
CARES = [(43.21516, -4.90130, 447), (43.25220, -4.85480, 508)]


def dist(a, b):
    return math.hypot((a[0] - b[0]) * 111000, (a[1] - b[1]) * 111000 * math.cos(math.radians(a[0])))


# --- heights
_ds = gdal.Open(os.path.join(DATA, "dem.vrt"))
_gt, _A = _ds.GetGeoTransform(), _ds.GetRasterBand(1).ReadAsArray()


def height(la, lo):
    x, y = (lo - _gt[0]) / _gt[1] - .5, (la - _gt[3]) / _gt[5] - .5
    i, j = int(y), int(x)
    a, b = y - i, x - j
    return float((_A[i, j] * (1 - b) + _A[i, j + 1] * b) * (1 - a) + (_A[i + 1, j] * (1 - b) + _A[i + 1, j + 1] * b) * a)


# --- trails
W = {"demanding_mountain_hiking": 1.15, "alpine_hiking": 1.6, "demanding_alpine_hiking": 4, "difficult_alpine_hiking": 12}
G = collections.defaultdict(list)
with open(os.path.join(DATA, "area.geojsonseq"), encoding="utf-8") as _f:
    for _l in _f:
        if '"highway"' not in _l:
            continue
        _x = json.loads(_l.lstrip("\x1e"))
        _t = _x["properties"]
        if _x["geometry"]["type"] != "LineString" or _t.get("highway") in (None, "proposed", "construction"):
            continue
        _c = [(la, lo) for lo, la in _x["geometry"]["coordinates"]]
        for _a, _b in zip(_c, _c[1:]):
            G[_a].append((_b, _t))
            G[_b].append((_a, _t))


def osm_route(pts):
    out = []
    for a, b in zip(pts, pts[1:]):
        s, e = (min(G, key=lambda n: dist(n, p)) for p in (a, b))
        best, prev, q = {s: 0}, {}, [(0, s)]
        while q:
            x, n = heapq.heappop(q)
            if n == e:
                break
            if x > best[n]:
                continue
            for m, t in G[n]:
                c = x + dist(n, m) * W.get(t.get("sac_scale"), 1)
                if c < best.get(m, 1e18):
                    best[m], prev[m] = c, n
                    heapq.heappush(q, (c, m))
        leg = [e]
        while leg[-1] != s:
            leg.append(prev[leg[-1]])
        out += leg[::-1][1 if out else 0:]
    return out


CACHE = os.path.join(DATA, "brouter.json")  # BRouter's answers, kept so a re-run doesn't ask again
_cache = json.load(open(CACHE)) if os.path.exists(CACHE) else {}


def brouter(pts):
    ll = "|".join(f"{lo},{la}" for la, lo in pts)
    if ll in _cache:
        return _cache[ll]
    url = f"https://brouter.de/brouter?lonlats={ll}&profile=hiking-mountain&alternativeidx=0&format=geojson"
    for attempt in range(5):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "contour-route-builder"})
            g = json.load(urllib.request.urlopen(req, timeout=90))
            _cache[ll] = [(c[1], c[0]) for c in g["features"][0]["geometry"]["coordinates"]]
            json.dump(_cache, open(CACHE, "w"))
            time.sleep(1.5)
            return _cache[ll]
        except Exception as e:
            print("retry", e)
            time.sleep(4 * (attempt + 1))
    raise SystemExit("BRouter failed")


def with_heights(line):
    """Points every 25 m at most, heights averaged over approx. 100 m, and the Cares path levelled out."""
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
        r = min(50, s, S[-1] - s)  # a smaller window near the ends, so the start and finish keep their own height
        while S[lo] < s - r - 1e-6:
            lo += 1
        hi = max(hi, i)
        while hi + 1 < len(S) and S[hi + 1] <= s + r + 1e-6:
            hi += 1
        ele.append(sum(raw[lo:hi + 1]) / (hi + 1 - lo))
    ends = [min(range(len(pts)), key=lambda i: dist(pts[i], c)) for c in CARES]
    if all(dist(pts[i], c) < 60 for i, c in zip(ends, CARES)):
        (i0, h0), (i1, h1) = sorted(zip(ends, (c[2] for c in CARES)))
    elif any(dist(pts[i], c) < 60 for i, c in zip(ends, CARES)) and min(dist(p, P["Puente Bolín"]) for p in pts) < 60:
        # only part of the gorge is walked: from one fixed spot to the foot of the Canal de Trea (approx. 455 m)
        k = 0 if dist(pts[ends[0]], CARES[0]) < 60 else 1
        b = min(range(len(pts)), key=lambda i: dist(pts[i], P["Puente Bolín"]))
        (i0, h0), (i1, h1) = sorted([(ends[k], CARES[k][2]), (b, 455)])
    else:
        i0 = i1 = None
    if i0 is not None and i1 > i0:
        for i in range(i0, i1 + 1):
            ele[i] = h0 + (h1 - h0) * (S[i] - S[i0]) / (S[i1] - S[i0])
    return [[round(p[0], 6), round(p[1], 6), round(h, 1)] for p, h in zip(pts, ele)], S[-1] / 1000


def climbs(coords, tol=5):
    """Ascent and descent, ignoring wobbles smaller than tol metres."""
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
    for loop, days in LOOPS.items():
        out = []
        print(f"\n{loop}")
        for n, (names, legs) in enumerate(days, 1):
            line = []
            for how, pts in legs:
                leg = (brouter if how == "brouter" else osm_route)([P[x] for x in pts])
                line += [tuple(p) for p in leg][1 if line else 0:]
            coords, km = with_heights(line)
            up, down = climbs(coords)
            mx = max(c[2] for c in coords)
            out.append({"day": n, "names": names, "km": round(km, 2), "ascent_filtered": round(up), "down_filtered": round(down),
                        "hours": round(hours(km, up, down), 1), "max_ele": mx, "min_ele": min(c[2] for c in coords), "coords": coords})
            print(f"  day {n}: {km:5.1f} km  +{up:.0f} / -{down:.0f} m  {hours(km, up, down):.1f} h  high {mx:.0f}  {names[0]} > {names[-1]} "
                  f"({coords[0][2]:.0f} > {coords[-1][2]:.0f} m)")
        t = [sum(d[k] for d in out) for k in ("km", "ascent_filtered", "down_filtered", "hours")]
        print(f"  total: {t[0]:.1f} km  +{t[1]} / -{t[2]} m  {t[3]:.0f} h")
        json.dump(out, open(os.path.join(HERE, f"route-{loop}.json"), "w"))
