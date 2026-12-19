"""Fetch the Vajolet Towers route from BRouter (hiking-mountain profile, OpenStreetMap trails) and write route.json
in the same shape as the Via Alpina one. Run: python3 -I route_brouter.py  (writes route.json next to this file).
Only the waypoint coordinates below are sent to brouter.de."""
import json, math, os, time, urllib.request

# Waypoints from OpenStreetMap. The 4-day loop from Vigo di Fassa (owner, 2026-12-18): day 1 starts at Ciampedie, the
# top of the Catinaccio cable car, and day 4 ends at the Mazzin bus stop (local bus back to Vigo).
DAYS = [
    (["Ciampedie", "Rifugio Roda di Vael"],
     [(46.43416, 11.66416), (46.42014, 11.63014)]),
    (["Rifugio Roda di Vael", "Christomannos eagle", "Kölner Hütte", "Passo delle Coronelle", "Rifugio Vajolet"],
     [(46.42014, 11.63014), (46.41383, 11.62302), (46.4428, 11.61189), (46.43984, 11.61934), (46.45865, 11.63267)]),
    (["Rifugio Vajolet", "Passo Principe", "Passo d'Antermoia", "Rifugio Antermoia"],
     [(46.45865, 11.63267), (46.47425, 11.63916), (46.47079, 11.64568), (46.47715, 11.66392)]),
    (["Rifugio Antermoia", "Passo Dona", "Mazzin"],
     [(46.47715, 11.66392), (46.47617, 11.66957), (46.45804, 11.70139)]),
]
# Day 1 starts with the Catinaccio cable car from Vigo di Fassa (line from OpenStreetMap, in lifts.json). Kept apart
# from the walking track so distances, climbs and profiles count walking only. lat, lon, approx. height.
LIFTS = {int(k): v for k, v in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "lifts.json"), encoding="utf-8")).items()}
SHOW = [["Vigo di Fassa", "Ciampedie", "Rifugio Roda di Vael"],
        ["Rifugio Roda di Vael", "Kölner Hütte", "Passo delle Coronelle", "Rifugio Vajolet"],
        ["Rifugio Vajolet", "Passo Principe", "Passo d'Antermoia", "Rifugio Antermoia"],
        ["Rifugio Antermoia", "Passo Dona", "Mazzin"]]


def fetch(pts):
    ll = "|".join(f"{lon},{lat}" for lat, lon in pts)
    url = f"https://brouter.de/brouter?lonlats={ll}&profile=hiking-mountain&alternativeidx=0&format=geojson"
    for attempt in range(5):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "contour-route-builder"})
            return json.load(urllib.request.urlopen(req, timeout=60))
        except Exception as e:
            print("retry", e); time.sleep(4 * (attempt + 1))
    raise SystemExit("BRouter failed")


def dist(a, b):
    return math.hypot((a[0] - b[0]) * 111000, (a[1] - b[1]) * 111000 * math.cos(math.radians(a[0])))


out = []
for n, ((names, pts), show) in enumerate(zip(DAYS, SHOW), 1):
    f = fetch(pts)["features"][0]
    coords = [[round(c[1], 6), round(c[0], 6), round(c[2], 1)] for c in f["geometry"]["coordinates"]]
    up = sum(max(0, b[2] - a[2]) for a, b in zip(coords, coords[1:]))
    down = sum(max(0, a[2] - b[2]) for a, b in zip(coords, coords[1:]))
    km = sum(dist(a, b) for a, b in zip(coords, coords[1:])) / 1000
    p = f["properties"]
    out.append({"day": n, "names": show, "km": round(km, 2), "ascent_filtered": int(p["filtered ascend"]),
                "up_raw": round(up), "down_raw": round(down), "max_ele": max(c[2] for c in coords),
                "min_ele": min(c[2] for c in coords), "coords": coords})
    print(n, round(km, 1), "km  up", p["filtered ascend"], "raw", round(up), "down", round(down), "max", out[-1]["max_ele"], "time", round(int(p["total-time"]) / 3600, 1), "h")
    time.sleep(2)
for d in out:
    if d["day"] in LIFTS:
        d["lift"] = LIFTS[d["day"]]
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "route.json"), "w"))
