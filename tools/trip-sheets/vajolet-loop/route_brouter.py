"""Build the 4-day Vajolet loop's route.json (owner, 2026-12-18: start and end in Nova Levante, extra night at
Rifugio Roda di Vael). Days 1 and 2 are the same as the 3-day trek (../vajolet/route.json); days 3 and 4 come from
BRouter (hiking-mountain profile). Run: python3 -I route_brouter.py. Only the coordinates below go to brouter.de."""
import json, math, os, time, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
base = json.load(open(os.path.join(HERE, "..", "vajolet", "route.json")))
DAYS = {
    3: (["Rifugio Antermoia", "Passo d'Antermoia", "Passo Principe", "Rifugio Vajolet", "Rifugio Gardeccia", "Rifugio Roda di Vael"],
        [(46.47715, 11.66392), (46.47079, 11.64568), (46.47425, 11.63916), (46.45865, 11.63267), (46.44707, 11.64), (46.42014, 11.63014)]),
    4: (["Rifugio Roda di Vael", "Kölner Hütte", "Nova Levante"], [(46.42014, 11.63014), (46.4428, 11.61189)]),
}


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


out = base[:2]
for n, (names, pts) in DAYS.items():
    f = fetch(pts)["features"][0]
    co = [[round(c[1], 6), round(c[0], 6), round(c[2], 1)] for c in f["geometry"]["coordinates"]]
    up = sum(max(0, b[2] - a[2]) for a, b in zip(co, co[1:]))
    down = sum(max(0, a[2] - b[2]) for a, b in zip(co, co[1:]))
    km = sum(dist(a, b) for a, b in zip(co, co[1:])) / 1000
    out.append({"day": n, "names": names, "km": round(km, 2), "ascent_filtered": int(f["properties"]["filtered ascend"]),
                "up_raw": round(up), "down_raw": round(down), "max_ele": max(c[2] for c in co), "min_ele": min(c[2] for c in co), "coords": co})
    print(n, round(km, 1), "km up", round(up), "down", round(down), "max", out[-1]["max_ele"])
# The same gondolas back down to Nova Levante, after the walk on day 4.
up = base[0]["lift"]
out[3]["lift"] = {"name": up["name"], "from": up["to"], "to": up["from"], "coords": up["coords"][::-1], "after": True}
json.dump(out, open(os.path.join(HERE, "route.json"), "w"))
