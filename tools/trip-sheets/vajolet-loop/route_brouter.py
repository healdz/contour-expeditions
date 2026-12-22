"""Build the 4-day Vajolet loop's route.json (owner, 2026-12-21: start in Vigo di Fassa, matching the website).
Day 1: Catinaccio cable car Vigo di Fassa -> Ciampedie, walk to Rifugio Roda di Vael. Day 2: Christomannos eagle ->
Kölner Hütte -> Passo delle Coronelle -> Rifugio Vajolet. Days 3 and 4 are days 2 and 3 of the 3-day trek
(../vajolet/route.json): over the passes to Rifugio Antermoia, then Passo Dona to Mazzin and the bus back to Vigo.
Days 1 and 2 come from BRouter (hiking-mountain profile). Run: python3 -I route_brouter.py.
Only the coordinates below go to brouter.de."""
import json, math, os, time, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
base = json.load(open(os.path.join(HERE, "..", "vajolet", "route.json")))
DAYS = {
    1: (["Vigo di Fassa", "Ciampedie", "Rifugio Roda di Vael"], [(46.43416, 11.66416), (46.42014, 11.63014)]),
    2: (["Rifugio Roda di Vael", "Kölner Hütte", "Passo delle Coronelle", "Rifugio Vajolet"],
        [(46.42014, 11.63014), (46.4428, 11.61189), (46.43984, 11.61934), (46.45865, 11.63267)]),
}
# Catinaccio cable car, line from OpenStreetMap (lat, lon, approx. height); kept apart from the walking track.
LIFT = {"name": "Catinaccio cable car", "from": "Vigo di Fassa", "to": "Ciampedie",
        "coords": [[46.421266, 11.671198, 1425], [46.433157, 11.665343, 1990], [46.433265, 11.665289, 1998], [46.434284, 11.664402, 1991.5]]}


def fetch(pts):
    ll = "|".join(f"{lon},{lat}" for lat, lon in pts)
    url = f"https://brouter.de/brouter?lonlats={ll}&profile=hiking-mountain&alternativeidx=0&format=geojson"
    for attempt in range(5):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "contour-route-builder"}), timeout=60))
        except Exception as e:
            print("retry", e); time.sleep(4 * (attempt + 1))
    raise SystemExit("BRouter failed")


def dist(a, b):
    return math.hypot((a[0] - b[0]) * 111000, (a[1] - b[1]) * 111000 * math.cos(math.radians(a[0])))


out = []
for n, (names, pts) in DAYS.items():
    f = fetch(pts)["features"][0]
    co = [[round(c[1], 6), round(c[0], 6), round(c[2], 1)] for c in f["geometry"]["coordinates"]]
    up = sum(max(0, b[2] - a[2]) for a, b in zip(co, co[1:]))
    down = sum(max(0, a[2] - b[2]) for a, b in zip(co, co[1:]))
    km = sum(dist(a, b) for a, b in zip(co, co[1:])) / 1000
    out.append({"day": n, "names": names, "km": round(km, 2), "ascent_filtered": int(f["properties"]["filtered ascend"]),
                "up_raw": round(up), "down_raw": round(down), "max_ele": max(c[2] for c in co), "min_ele": min(c[2] for c in co), "coords": co})
    print(n, round(km, 1), "km up", round(up), "down", round(down), "max", out[-1]["max_ele"])
out[0]["lift"] = LIFT
for n, d in ((3, base[1]), (4, base[2])):
    d = dict(d, day=n)
    out.append(d)
    print(n, d["km"], "km up", d["up_raw"], "down", d["down_raw"])
json.dump(out, open(os.path.join(HERE, "route.json"), "w"))
