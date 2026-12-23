"""Write the trip sheet map and profile configs for the three Fishermen's Trail walks:
daymaps-fishermens-<walk>.json, read by ../day_maps_own.js and ../profiles.py.

    python3 tools/trip-sheets/fishermens/daymaps.py

Places, nights and distances come from the routes, so re-run this after re-tracing. Edit the label sides here."""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
from content_fishermens import VERSIONS, build  # noqa: E402
from route_fishermens import P  # noqa: E402

# Places on the way that already show as a notable stop, so they get no dot of their own.
STOPS = {"Ilha do Pessegueiro", "Cabo Sardão", "Azenha do Mar", "Cabo de São Vicente", "Praia do Zavial", "Burgau"}
SHORT = {"Vila Nova de Milfontes": "Milfontes"}
# Label sides: places on the land side, notable stops on the sea side unless listed.
SIDE = {"Vila Nova de Milfontes": "left", "Odeceixe": "bottom", "Sagres": "right", "Salema": "top", "Lagos": "top", "Praia da Luz": "bottom", "Praia do Malhão": "right"}
SDIR = {"Praia do Zavial": "bottom", "Lunch in Burgau": "bottom", "Rocha Negra": "bottom", "Sagres fortress": "bottom", "Cabo de São Vicente": "bottom"}
CROWDED = {"Praia da Luz", "Praia do Amado"}  # left off the full route maps


def dist(a, b):
    return math.hypot((a[0] - b[0]) * 111, (a[1] - b[1]) * 111 * math.cos(math.radians(a[0])))


for key in VERSIONS:
    c = build(key)
    route = json.load(open(c["ROUTE_FILE"], encoding="utf-8"))
    total, nights = len(route) + 2, len(route) + 1
    first, last = route[0]["names"][0], route[-1]["names"][-1]
    pts, night = [], {first: 1}
    for r in route:
        night[r["names"][-1]] = r["day"]
    ele = {}
    for r in route:
        for i, n in enumerate(r["names"]):
            at = r["coords"][0] if i == 0 else r["coords"][-1] if i == len(r["names"]) - 1 else min(r["coords"], key=lambda q: dist(q, P[n]))
            if n in ele:
                continue
            ele[n] = round(at[2])
            if n in STOPS:
                continue
            sub = ("Start · Night 1" if n == first else f"Night {night[n]} · Finish" if n == last else f"Night {night[n]}" if n in night else "")
            pts.append([n, at[0], at[1], "start" if n in (first, last) else "hut" if n in night else "pass", sub])
    stop_names = [s["name"] for s in c["STOPS"]]
    dirs = {p[0]: SIDE.get(p[0], "right") for p in pts}
    sdirs = {n: SDIR.get(n, "left") for n in stop_names}
    walk = f"approx. {round(sum(r['km'] for r in route))} km · {total} days / {nights} nights"
    if key == "full":
        north = {"title": "Fishermen's Trail · North", "sub": "Porto Covo → Odeceixe · Days 2–5", "size": [600, 1000], "days": [2, 3, 4, 5]}
        south = {"title": "Fishermen's Trail · South", "sub": "Odeceixe → Lagos · Days 6–12", "size": [600, 1000], "days": [6, 7, 8, 9, 10, 11, 12]}
        for p, ds in ((north, (2, 5)), (south, (6, 12))):
            p["names"] = [n for r in route if ds[0] <= r["day"] <= ds[1] for n in r["names"] if n in dirs and n not in CROWDED]
            p.update(dirs=dirs, stopDirs=sdirs)
        south["dirs"] = {**dirs, "Vila do Bispo": "top", "Lagos": "left", "Odeceixe": "right"}
        south["stopDirs"] = {**sdirs, "Cabo de São Vicente": "left"}
        south["names"].append("São Teotónio")  # no place of ours: leaves its map label out, as it runs under the north arrow
        full = {"panels": [north, south]}
    else:
        full = {"title": c["TITLE"] + " · Full Route", "sub": f"{first} → {last} · {walk}", "size": [820, 1000], "names": [p[0] for p in pts if p[0] not in CROWDED], "dirs": dirs, "stopDirs": sdirs}
    days = []
    for d, r in zip(c["DAYS"], route):
        st = dict(d["stats"])
        days.append([r["day"], f"Day {r['day']} · {r['names'][0]} → {r['names'][-1]}", f"Approx. {st['Distance']} · {st['Ascent']} / {st['Descent']}",
                     [n for n in r["names"] if n in dirs], dirs, sdirs])
    marks = {str(r["day"]): [[0 if i == 0 else -1 if i == len(r["names"]) - 1 else None, SHORT.get(n, n)] for i, n in enumerate(r["names"])] for r in route}
    cfg = {
        "area": "portugal-fishermens-trail", "route": f"fishermens/route-{key}.json",
        "stops": f"../../app/src/data/stops/portugal-fishermens-trail-{key}.json",
        "skipStops": ["Vila Nova de Milfontes"],  # already labelled as an overnight village
        "hide": ["Arrifana", "Sagres", "Zavial", "Burgau", "Pessegueiro", "Azenha", "Cabo de S", "Luz"],
        "fit": {"pad": {"top": 95, "left": 90, "right": 90, "bottom": 60}, "east": -8.64, "sea": [-9.03, 36.98, 37.89, -8.796]},
        "pts": pts, "full": full, "days": days,
        "profile": {"ymin": 0, "ymax": 200, "step": 50, "xmax": 23, "marks": marks,
                    "official": {SHORT.get(n, n): e for n, e in ele.items()}, "places": {SHORT.get(n, n): P[n] for n in ele}},
    }
    out = os.path.join(os.path.dirname(HERE), f"daymaps-fishermens-{key}.json")
    json.dump(cfg, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(out)
