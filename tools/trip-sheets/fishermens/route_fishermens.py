"""Trace the Fishermen's Trail (Rota Vicentina, Portugal) day by day and write route-alentejo.json, route-northern.json
and route-full.json (same shape as the other trips' route files).

Days are numbered as on the website: Day 1 is the airport transfer, so the first walking day is Day 2. DAYS uses the full
trail's numbers; the shorter walks take a run of those days and number them from 2 again.

Two ways of tracing:
- On the owner's Mac, after tools/map-builder/build_map.py portugal-fishermens-trail (it leaves the OpenStreetMap
  extract and the height model in ~/contour-maps-data/portugal-fishermens-trail):
    ~/contour-maps-data/.venv/bin/python tools/trip-sheets/fishermens/route_fishermens.py
  Every stage of the trail is its own relation in OpenStreetMap ("Rota Vicentina - Trilho dos Pescadores"), one
  line, and each day follows its stage from end to end. The waypoints below are not used. Heights: Copernicus.
- Anywhere else (no extract): BRouter's hiking-mountain profile through the same waypoints, with BRouter's heights.
  This is a provisional line: it can cut inland where the trail runs along the beach or the cliff edge.
    python3 tools/trip-sheets/fishermens/route_fishermens.py --brouter

Walking time: 4 km/h on the flat + 400 m/h up + 800 m/h down, larger part plus half the smaller, plus 15% for sand.
"""
import collections
import heapq
import json
import math
import os
import re
import subprocess
import sys
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.expanduser("~/contour-maps-data/portugal-fishermens-trail")

# Villages where the nights are, and points the trail passes (lat, lon). Approximate centres; used by BRouter only.
P = {
    "Porto Covo": (37.8527, -8.7930),
    "Ilha do Pessegueiro": (37.8330, -8.7905),
    "Praia do Malhão": (37.7800, -8.8000),
    "Vila Nova de Milfontes": (37.7240, -8.7830),
    "Almograve": (37.6535, -8.7915),
    "Cabo Sardão": (37.5975, -8.8150),
    "Zambujeira do Mar": (37.5250, -8.7860),
    "Entrada da Barca": (37.5150, -8.7920),
    "Azenha do Mar": (37.4657, -8.7955),
    "Odeceixe": (37.4320, -8.7700),
    "Praia de Odeceixe": (37.4410, -8.7980),
    "Rogil": (37.3694, -8.8006),
    "Aljezur": (37.3180, -8.8030),
    "Monte Clérigo": (37.3400, -8.8530),
    "Praia da Arrifana": (37.2940, -8.8660),
    "Carrapateira": (37.1910, -8.9040),
    "Praia do Amado": (37.1700, -8.9020),
    "Vila do Bispo": (37.0830, -8.9120),
    "Cabo de São Vicente": (37.0230, -8.9960),
    "Sagres": (37.0090, -8.9400),
    "Praia do Martinhal": (37.0190, -8.9260),
    "Praia do Zavial": (37.0463, -8.8722),
    "Salema": (37.0650, -8.8240),
    "Burgau": (37.0720, -8.7740),
    "Praia da Luz": (37.0870, -8.7300),
    "Lagos": (37.1020, -8.6730),
}
# Each walking day: website day number, places shown, waypoints.
DAYS = [
    (2, ["Porto Covo", "Ilha do Pessegueiro", "Praia do Malhão", "Vila Nova de Milfontes"], ["Porto Covo", "Ilha do Pessegueiro", "Praia do Malhão", "Vila Nova de Milfontes"]),
    (3, ["Vila Nova de Milfontes", "Almograve"], ["Vila Nova de Milfontes", "Almograve"]),
    (4, ["Almograve", "Cabo Sardão", "Zambujeira do Mar"], ["Almograve", "Cabo Sardão", "Zambujeira do Mar"]),
    (5, ["Zambujeira do Mar", "Azenha do Mar", "Odeceixe"], ["Zambujeira do Mar", "Entrada da Barca", "Azenha do Mar", "Odeceixe"]),
    (6, ["Odeceixe", "Rogil", "Aljezur"], ["Odeceixe", "Praia de Odeceixe", "Rogil", "Aljezur"]),
    (7, ["Aljezur", "Monte Clérigo", "Praia da Arrifana"], ["Aljezur", "Monte Clérigo", "Praia da Arrifana"]),
    (8, ["Praia da Arrifana", "Carrapateira"], ["Praia da Arrifana", "Carrapateira"]),
    (9, ["Carrapateira", "Praia do Amado", "Vila do Bispo"], ["Carrapateira", "Praia do Amado", "Vila do Bispo"]),
    (10, ["Vila do Bispo", "Cabo de São Vicente", "Sagres"], ["Vila do Bispo", "Cabo de São Vicente", "Sagres"]),
    (11, ["Sagres", "Praia do Zavial", "Salema"], ["Sagres", "Praia do Martinhal", "Praia do Zavial", "Salema"]),
    (12, ["Salema", "Burgau", "Praia da Luz", "Lagos"], ["Salema", "Burgau", "Praia da Luz", "Lagos"]),
]
WALKS = {"alentejo": [3, 4, 5], "algarve": [7, 8, 9, 10, 11, 12], "full": list(range(2, 13))}  # full-trail days of each version (owner, 2026-12-22)


def dist(a, b):
    return math.hypot((a[0] - b[0]) * 111000, (a[1] - b[1]) * 111000 * math.cos(math.radians(a[0])))


# --- BRouter (provisional)
CACHE = os.path.join(HERE, "brouter-cache.json")
_cache = json.load(open(CACHE)) if os.path.exists(CACHE) else {}


def brouter(pts):
    ll = "|".join(f"{lo},{la}" for la, lo in pts)
    if ll not in _cache:
        url = f"https://brouter.de/brouter?lonlats={ll}&profile=hiking-mountain&alternativeidx=0&format=geojson"
        for attempt in range(5):
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "contour-route-builder"})
                g = json.load(urllib.request.urlopen(req, timeout=90))
                _cache[ll] = [(c[1], c[0], c[2] if len(c) > 2 else 0) for c in g["features"][0]["geometry"]["coordinates"]]
                json.dump(_cache, open(CACHE, "w"))
                time.sleep(1.5)
                break
            except Exception as e:  # noqa: BLE001
                print("retry", e)
                time.sleep(4 * (attempt + 1))
        else:
            raise SystemExit("BRouter failed")
    return [tuple(p) for p in _cache[ll]]


# --- OpenStreetMap trail (on the Mac)
# Each stage of the trail is its own relation in OpenStreetMap, found by its "from" tag. The last day is two stages.
STAGES = {2: ["porto covo"], 3: ["vila nova de milfontes"], 4: ["almograve"], 5: ["zambujeira do mar"], 6: ["odeceixe"],
          7: ["aljezur"], 8: ["arrifana"], 9: ["carrapateira"], 10: ["vila do bispo"], 11: ["sagres"], 12: ["salema", "luz"]}


def stage_ways(pbf):
    """{stage's "from" place: ids of its ways} for the Fishermen's Trail stages in the extract."""
    rels = os.path.join(DATA, "hiking-relations.opl")
    subprocess.run(["osmium", "tags-filter", "-R", pbf, "r/route=hiking", "-f", "opl", "-o", rels, "--overwrite"], check=True)
    out = {}
    for line in open(rels, encoding="utf-8"):
        if not line.startswith("r"):
            continue
        raw = re.search(r" T(\S*)", line)
        tags = dict(kv.split("=", 1) for kv in raw.group(1).split(",") if "=" in kv) if raw else {}
        tags = {k: re.sub(r"%([0-9a-f]+)%", lambda m: chr(int(m.group(1), 16)), v).lower() for k, v in tags.items()}
        if "trilho dos pescadores" in tags.get("name", "") and "from" in tags:
            mem = re.search(r" M(\S*)", line)
            out[tags["from"]] = {int(m) for m in re.findall(r"w(\d+)@", mem.group(1) if mem else "")}
    return out


def load_ways():
    """Coordinates (lat, lon) of every road and path in the extract, by way id, and the ways of each stage."""
    pbf = os.path.join(DATA, "area.osm.pbf")
    stages = stage_ways(pbf)
    missing = [x for names in STAGES.values() for x in names if x not in stages]
    if missing:
        raise SystemExit(f"No Fishermen's Trail relation in the extract for the stages from: {missing}")
    seq = os.path.join(DATA, "ways-with-ids.geojsonseq")
    subprocess.run(["osmium", "export", pbf, "-f", "geojsonseq", "--add-unique-id=type_id", "--geometry-types=linestring",
                    "-o", seq, "--overwrite"], check=True)
    on_trail = set().union(*(stages[x] for names in STAGES.values() for x in names))
    ways = {}
    with open(seq, encoding="utf-8") as f:
        for line in f:
            x = json.loads(line.lstrip("\x1e"))
            wid = int(str(x["id"])[1:])
            if wid in on_trail or x["properties"].get("highway") not in (None, "proposed", "construction", "motorway", "trunk"):
                ways[wid] = [(la, lo) for lo, la in x["geometry"]["coordinates"]]
    return ways, stages


def shortest(G, s, e):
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
    return leg[::-1]


def osm_route(ways, ids, start, finish):
    """The stage from its end nearest `start` to its end nearest `finish`. Other paths cost 50 times as much, so they
    only bridge gaps in the relation. A spur of the stage (Cabo de São Vicente) is walked out and back."""
    G, ends = collections.defaultdict(list), collections.Counter()
    for wid, c in ways.items():
        w = 1.0 if wid in ids else 50.0
        if wid in ids:
            ends[c[0]] += 1
            ends[c[-1]] += 1
        for a, b in zip(c, c[1:]):
            G[a].append((b, w))
            G[b].append((a, w))
    loose = [n for n, k in ends.items() if k == 1]
    s = min(loose, key=lambda n: dist(n, start))
    e = min((n for n in loose if n != s), key=lambda n: dist(n, finish))
    leg = shortest(G, s, e)
    for tip in loose:
        i = min(range(len(leg)), key=lambda k: dist(leg[k], tip))
        if dist(leg[i], tip) > 30:
            leg = shortest(G, s, tip) + shortest(G, tip, e)[1:]
            print(f"  spur out and back to {tip[0]:.4f}, {tip[1]:.4f}")
    length = sum(dist(a, b) for a, b in zip(leg, leg[1:]))
    whole = sum(dist(a, b) for w in ids if w in ways for a, b in zip(ways[w], ways[w][1:]))
    if abs(length - whole) > 0.03 * whole:
        print(f"  check: line {length / 1000:.1f} km, but the stage's ways add up to {whole / 1000:.1f} km")
    return leg


def dem_height():
    from osgeo import gdal
    gdal.UseExceptions()
    ds = gdal.Open(os.path.join(DATA, "dem.vrt"))
    gt, A = ds.GetGeoTransform(), ds.GetRasterBand(1).ReadAsArray()

    def h(la, lo):
        x, y = (lo - gt[0]) / gt[1] - .5, (la - gt[3]) / gt[5] - .5
        i, j = int(y), int(x)
        a, b = y - i, x - j
        return float((A[i, j] * (1 - b) + A[i, j + 1] * b) * (1 - a) + (A[i + 1, j] * (1 - b) + A[i + 1, j + 1] * b) * a)
    return h


def with_heights(line, height=None):
    """Points every 25 m at most, heights averaged over approx. 100 m (never below sea level)."""
    pts = [line[0]]
    for a, b in zip(line, line[1:]):
        n = max(1, math.ceil(dist(a, b) / 25))
        for i in range(1, n + 1):
            f = i / n
            pts.append(tuple(a[k] + (b[k] - a[k]) * f for k in range(len(a))))
    S = [0.0]
    for a, b in zip(pts, pts[1:]):
        S.append(S[-1] + dist(a, b))
    raw = [height(p[0], p[1]) if height else p[2] for p in pts]
    ele, lo, hi = [], 0, 0
    for i, s in enumerate(S):
        r = min(50, s, S[-1] - s)
        while S[lo] < s - r - 1e-6:
            lo += 1
        hi = max(hi, i)
        while hi + 1 < len(S) and S[hi + 1] <= s + r + 1e-6:
            hi += 1
        ele.append(max(0.0, sum(raw[lo:hi + 1]) / (hi + 1 - lo)))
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
    return (max(a, b) + min(a, b) / 2) * 1.15


if __name__ == "__main__":
    use_osm = "--brouter" not in sys.argv and os.path.exists(os.path.join(DATA, "area.osm.pbf"))
    ways, stages = load_ways() if use_osm else (None, None)
    height = dem_height() if use_osm else None
    print("tracing with", "OpenStreetMap trail ways" if use_osm else "BRouter (provisional)")
    traced = {}
    for n, names, way in DAYS:
        pts = [P[x] for x in way]
        if use_osm:
            line = []
            for i, x in enumerate(STAGES[n]):
                start = line[-1] if line else traced[n - 1]["coords"][-1] if n - 1 in traced else pts[0]
                leg = osm_route(ways, stages[x], start, pts[-1] if i == len(STAGES[n]) - 1 else P["Praia da Luz"])
                line += leg[1:] if line and line[-1] == leg[0] else leg
        else:
            line = brouter(pts)
        coords, km = with_heights(line, height)
        up, down = climbs(coords)
        traced[n] = {"day": n, "names": names, "km": round(km, 2), "ascent_filtered": round(up), "down_filtered": round(down),
                     "hours": round(hours(km, up, down), 1), "max_ele": max(c[2] for c in coords), "min_ele": min(c[2] for c in coords),
                     "source": "osm-trail" if use_osm else "brouter", "coords": coords}
        print(f"  day {n:2d}: {km:5.1f} km  +{up:.0f} / -{down:.0f} m  {hours(km, up, down):.1f} h  {names[0]} > {names[-1]}")
    for key, days in WALKS.items():
        out = [dict(traced[n], day=i) for i, n in enumerate(days, 2)]
        json.dump(out, open(os.path.join(HERE, f"route-{key}.json"), "w"))
        print(f"{key}: {sum(d['km'] for d in out):.1f} km, {len(out)} walking days")
