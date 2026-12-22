#!/usr/bin/env python3
"""Find the trail junctions along a trip's route and draft directions for each one (for the app's map).

A junction is where the route meets another trail or road that leads away from it. For each one we work out
which way the route goes (straight on, bear or turn left/right), what the other trails do, the next place the
route heads for, the nearest yellow signpost (OpenStreetMap guidepost) and the trail markings (from the trail's
difficulty grade). Only junctions where a wrong turn is likely are kept.

The text is a DRAFT made from map data: the owner reviews it before guests see it.

Usage (after build_map.py has run for the area, which leaves the OpenStreetMap extract in --data):
  python3 junctions.py swiss-via-alpina
Output: app/src/data/junctions/<area>.json
"""
import argparse
import json
import math
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))

ROUTES = {"swiss-via-alpina": os.path.join(ROOT, "tools", "trip-sheets", "route.json"),
          "dolomites-hut-to-hut": os.path.join(ROOT, "tools", "trip-sheets", "vajolet", "route.json"),
          "vajolet-loop": os.path.join(ROOT, "tools", "trip-sheets", "vajolet-loop", "route.json"),
          **{f"picos-de-europa-{k}": os.path.join(ROOT, "tools", "trip-sheets", "picos", f"route-{k}.json") for k in ("lakes", "vindio", "grand")},
          **{f"portugal-fishermens-trail-{k}": os.path.join(ROOT, "tools", "trip-sheets", "fishermens", f"route-{k}.json") for k in ("alentejo", "algarve", "full")},
          **{f"slovenia-julian-alps-{k}": os.path.join(ROOT, "tools", "trip-sheets", "julian", f"route-{k}.json") for k in ("summit",)}}
MAP_AREA = {"vajolet-loop": "dolomites-hut-to-hut",  # trips that share another trip's map area
            **{f"picos-de-europa-{k}": "picos-de-europa" for k in ("lakes", "vindio", "grand")},
            **{f"portugal-fishermens-trail-{k}": "portugal-fishermens-trail" for k in ("alentejo", "algarve", "full")},
            **{f"slovenia-julian-alps-{k}": "slovenia-julian-alps" for k in ("summit",)}}
TRIP = os.path.join(ROOT, "app", "src", "data", "trips", "{}.json")
OUT = os.path.join(ROOT, "app", "src", "data", "junctions", "{}.json")

# Junctions added by hand where the map data doesn't show the turn.
MANUAL = {"vajolet-loop": [dict(day=1, n=0, lat=46.433358, lon=11.661116, km=0.3, ele=1983, title="Straight toward Rifugio Roda di Vael",
                               text="At Rifugio Negritella, keep straight on along the trail toward Rifugio Roda di Vael. Don't take the track to the right, "
                                    "which leads to Gardeccia. Follow the red-and-white waymarks.", signpost=None, draft=True),
                              # Via ferratas are not in WALKABLE, so a split where one leaves the route has to be added here.
                              dict(day=2, n=0, lat=46.442395, lon=11.613831, km=5.8, ele=2440, title="Keep right toward Passo delle Coronelle",
                                   text="Above the Kölner Hütte, the path divides. Keep right toward the Passo delle Coronelle (Tschager Joch). Don't go left toward the "
                                        "Passo Santner, which is a via ferrata and needs climbing equipment. Follow the red-and-white waymarks.", signpost=None, draft=True)],
          "dolomites-hut-to-hut": [dict(day=1, n=0, lat=46.442395, lon=11.613831, km=0.2, ele=2440, title="Keep right toward Passo delle Coronelle",
                                        text="Above the Kölner Hütte, the path divides. Keep right toward the Passo delle Coronelle (Tschager Joch). Don't go left toward the "
                                             "Passo Santner, which is a via ferrata and needs climbing equipment. Follow the red-and-white waymarks.", signpost=None, draft=True)],
          # The turn off the Cares path is too close to the footbridge for the automatic check on the way from Poncebos.
          "picos-de-europa-grand": [dict(day=7, n=0, lat=43.22782, lon=-4.894913, km=9.0, ele=460, title="Turn right up the Canal de Trea",
                                         text="Just before the Puente Bolín footbridge, leave the Cares path and turn right onto the steep path up the Canal de Trea toward Refugio de Vega de Ario. "
                                              "If you cross the bridge, you've gone too far. Don't start the climb in rain or on wet rock.", signpost=None, draft=True)]}

WALKABLE = {"path", "footway", "track", "bridleway", "steps", "pedestrian", "living_street", "residential",
            "unclassified", "service", "tertiary", "secondary", "primary", "road"}
TRAILS = {"path", "footway", "track", "bridleway", "steps"}
ON = 12      # m: a way vertex this close to the route is on the route
LEAVE = 60   # m: a branch must get this far from the route to count
PER_DAY = 8
PER_DAY_TRIP = {"vajolet-loop": 20}  # a long day with many forest tracks needs more
SPACING = 250  # m between kept junctions


class Proj:
    def __init__(self, lat0):
        self.kx = 111320 * math.cos(math.radians(lat0))
        self.ky = 110540

    def xy(self, lon, lat):
        return np.column_stack([np.asarray(lon) * self.kx, np.asarray(lat) * self.ky])


def seg_dist(p, a, b):
    """Distance from points p (n,2) to each segment a->b (m,2): returns (n, m) distances and the t along each."""
    ab = b - a
    l2 = np.maximum((ab ** 2).sum(1), 1e-9)
    ap = p[:, None, :] - a[None, :, :]
    t = np.clip((ap * ab[None]).sum(2) / l2[None], 0, 1)
    d = np.linalg.norm(ap - t[..., None] * ab[None], axis=2)
    return d, t


def bearing(v):
    return math.degrees(math.atan2(v[0], v[1])) % 360  # 0 = north, clockwise


def turn(delta):
    d = (delta + 180) % 360 - 180
    a = abs(d)
    side = "right" if d > 0 else "left"
    if a < 25:
        return "straight", "Continue straight on"
    if a < 60:
        return f"bear {side}", f"Bear {side}"
    if a < 135:
        return f"turn {side}", f"Turn {side}"
    return f"sharp {side}", f"Turn sharp {side}"


def side_word(delta):
    d = (delta + 180) % 360 - 180
    if abs(d) < 25:
        return "straight ahead"
    if abs(d) > 135:
        return "sharply back to the right" if d > 0 else "sharply back to the left"
    return "to the right" if d > 0 else "to the left"


# Italian trails (CAI/SAT) all use red-and-white paint marks and white signposts, whatever the grade.
ITALY = {"dolomites-hut-to-hut", "vajolet-loop"}
SPAIN = {"picos-de-europa-lakes", "picos-de-europa-vindio", "picos-de-europa-grand"}  # patchy paint marks, and cairns on the high limestone
SLOVENIA = {"slovenia-julian-alps-summit"}  # Knafelc marks: a red circle with a white centre
PORTUGAL = {"portugal-fishermens-trail-alentejo", "portugal-fishermens-trail-algarve", "portugal-fishermens-trail-full"}  # Fishermen's Trail: blue-and-green paint stripes
STYLE = {"it": False, "es": False, "pt": False, "si": False}  # set in main()
END_GAP = {"it": 300, "ch": 60}  # metres before a day's end where a junction is just the hut's own doorstep

MARKS = {"T1": "yellow trail signs", "hiking": "yellow trail signs",
         "T2": "white-red-white markings", "mountain_hiking": "white-red-white markings",
         "T3": "white-red-white markings", "demanding_mountain_hiking": "white-red-white markings",
         "T4": "white-blue-white markings", "alpine_hiking": "white-blue-white markings"}


def kind_words(tags):
    hw = tags.get("highway")
    sac = tags.get("sac_scale")
    if hw in ("track",):
        return "farm track"
    if hw in TRAILS and sac in ("mountain_hiking", "demanding_mountain_hiking"):
        return "mountain trail"
    if hw in TRAILS and sac in ("alpine_hiking", "demanding_alpine_hiking"):
        return "alpine route"
    if hw in TRAILS:
        return "trail"
    return "road"


def load_ways(seq, bbox):
    w, s, e, n = bbox
    ways, posts = [], []
    with open(seq, encoding="utf-8") as f:
        for line in f:
            line = line.lstrip("\x1e")
            if '"highway"' not in line and '"guidepost"' not in line:
                continue
            ft = json.loads(line)
            g, p = ft["geometry"], ft["properties"]
            if g["type"] == "Point" and p.get("information") == "guidepost":
                lon, lat = g["coordinates"]
                if w <= lon <= e and s <= lat <= n:
                    posts.append((lon, lat, p.get("name"), p.get("ele")))
            elif g["type"] == "LineString" and p.get("highway") in WALKABLE:
                c = np.array(g["coordinates"])
                if c[:, 0].max() < w or c[:, 0].min() > e or c[:, 1].max() < s or c[:, 1].min() > n:
                    continue
                ways.append((c, p))
    return ways, posts


def junctions_for_day(day, route, places, ways, posts, pj):
    r = np.array(route["coords"])  # lat, lon, ele
    R = pj.xy(r[:, 1], r[:, 0])
    seglen = np.linalg.norm(np.diff(R, axis=0), axis=1)
    S = np.concatenate([[0], np.cumsum(seglen)])
    total = S[-1]
    A, B = R[:-1], R[1:]

    def at(s):
        i = int(np.clip(np.searchsorted(S, s) - 1, 0, len(R) - 2))
        t = (s - S[i]) / max(seglen[i], 1e-9)
        return R[i] + t * (R[i + 1] - R[i]), i

    def route_dir(s, ahead):
        p0, _ = at(np.clip(s, 0, total))
        p1, _ = at(np.clip(s + ahead, 0, total))
        return p1 - p0

    events = []  # (s, branch bearing vector, way tags)
    for c, tags in ways:
        P = pj.xy(c[:, 0], c[:, 1])
        d, t = seg_dist(P, A, B)
        k = d.argmin(1)
        dmin = d[np.arange(len(P)), k]
        if dmin.min() > ON or dmin.max() < LEAVE:
            continue
        on = dmin <= ON
        spos = S[k] + t[np.arange(len(P)), k] * seglen[k]
        # Every place where the way steps off the route: a branch leaving in that direction.
        for i in range(len(P)):
            if not on[i]:
                continue
            for step in (1, -1):
                j = i + step
                if not (0 <= j < len(P)) or on[j]:
                    continue
                # follow the branch until it is LEAVE m from the route (or ends)
                m, far = j, None
                while 0 <= m < len(P):
                    if dmin[m] >= LEAVE:
                        far = m
                        break
                    m += step
                if far is None:
                    continue
                if tags.get("highway") in ("service",) and tags.get("service") in ("driveway", "parking_aisle"):
                    continue
                vec = P[min(j + 2 * step, far) if 0 <= j + 2 * step < len(P) else j] - P[i]
                if np.linalg.norm(vec) < 5:
                    vec = P[far] - P[i]
                events.append((float(spos[i]), vec, tags, P[i]))

    # Group events within 40 m along the route into one junction.
    events.sort(key=lambda e: e[0])
    groups = []
    for ev in events:
        if groups and ev[0] - groups[-1][-1][0] < 40:
            groups[-1].append(ev)
        else:
            groups.append([ev])

    out = []
    for g in groups:
        s = float(np.mean([e[0] for e in g]))
        if s < 60 or s > total - END_GAP["it" if STYLE["it"] else "ch"]:
            continue  # the start and the finish are not junctions
        vin, vout = route_dir(s - 40, 40), route_dir(s, 50)
        b_in, b_out = bearing(vin), bearing(vout)
        rturn, rphrase = turn(b_out - b_in)
        branches = []
        for _, vec, tags, _p in g:
            bb = bearing(vec)
            # a branch that is really the route itself (going on or coming back) is not a choice
            if abs((bb - b_out + 180) % 360 - 180) < 20:
                continue
            # pointing back the way you came (within 40 degrees): not a real choice
            if abs((bb - (b_in + 180) + 180) % 360 - 180) < 40:
                continue
            branches.append((bb, tags))
        if not branches:
            continue
        trail_branches = [b for b in branches if b[1].get("highway") in TRAILS or b[1].get("highway") == "track"]
        p, i = at(s)
        lat = float(np.interp(s, S, r[:, 0]))
        lon = float(np.interp(s, S, r[:, 1]))
        ele = float(np.interp(s, S, r[:, 2]))
        # nearest signpost within 60 m
        post = None
        if posts:
            Q = pj.xy([q[0] for q in posts], [q[1] for q in posts])
            dd = np.linalg.norm(Q - p, axis=1)
            q = int(dd.argmin())
            if dd[q] < 60 and posts[q][2]:
                post = posts[q]
        # where the route heads next
        # (a place right at the junction, like a pass, is where you are, not where you're heading)
        here = next((pl for pl in places if abs(pl["s"] - s) < 250), None)
        nxt = next((pl for pl in places if pl["s"] > max(s + 150, here["s"] if here else 0)), places[-1])
        # the trail the route takes after the junction
        ahead_tags = None
        best = 1e9
        pa, _ = at(min(s + 40, total))
        for c, tags in ways:
            if tags.get("highway") not in WALKABLE:
                continue
            P = pj.xy(c[:, 0], c[:, 1])
            if len(P) < 2:
                continue
            dd, _ = seg_dist(pa[None], P[:-1], P[1:])
            if dd.min() < best:
                best, ahead_tags = dd.min(), tags
        score = (2 if rturn != "straight" else 0) + (1 if post else 0) + len(trail_branches) + (0.5 * len(branches))
        out.append(dict(s=s, lat=lat, lon=lon, ele=ele, turn=rturn, phrase=rphrase, branches=branches,
                        b_out=b_out, post=post, next=nxt["name"], ahead=ahead_tags or {}, score=score, here=here["name"] if here else None))

    # Keep the likeliest wrong turns, spaced out, in route order.
    keep = []
    for j in sorted(out, key=lambda j: -j["score"]):
        if len(keep) >= PER_DAY:
            break
        if all(abs(j["s"] - k["s"]) > SPACING for k in keep):
            keep.append(j)
    keep.sort(key=lambda j: j["s"])

    res = []
    for n, j in enumerate(keep, 1):
        ahead = j["ahead"]
        what = kind_words(ahead)
        marks = MARKS.get(ahead.get("sac_scale", "")) or ("yellow trail signs" if ahead.get("highway") in TRAILS else None)
        if STYLE["it"] and marks:
            marks = "red-and-white waymarks"
        if STYLE["es"] and marks:
            marks = ("paint marks and cairns, and check the route on your phone" if ahead.get("sac_scale") in ("demanding_mountain_hiking", "alpine_hiking", "demanding_alpine_hiking")
                     else "signposts and paint marks")
        if STYLE["pt"]:
            marks = "blue-and-green stripes of the Fishermen's Trail"
        if STYLE["si"] and marks:
            marks = "red-and-white circle marks"
        where = f" at {j['here']}" if j["here"] and not j["post"] else ""
        sign = f"At the {'' if STYLE['it'] or STYLE['es'] or STYLE['pt'] or STYLE['si'] else 'yellow '}signpost “{j['post'][2]}”" + (f" ({int(float(j['post'][3])):,} m)" if j["post"][3] else "") if j["post"] else f"At the junction{where}"
        if j["turn"] == "straight":
            first = f"{sign}, continue straight on along the {what} toward {j['next']}."
        else:
            dest = ("the refuge" if STYLE["es"] else "the finish") if j["next"] == j["here"] else j["next"]
            first = f"{sign}, {j['phrase'].lower()} onto the {what} toward {dest}."
        others = []
        for bb, tags in j["branches"]:
            others.append(f"the {kind_words(tags)} {side_word(bb - j['b_out'])}" + (f" ({tags['name']})" if tags.get("name") else ""))
        uniq = list(dict.fromkeys(others))
        second = ("Don't take " + (", ".join(uniq[:-1]) + " or " + uniq[-1] if len(uniq) > 1 else uniq[0]) + ".") if uniq else ""
        third = f"Follow the {marks}." if marks else ""
        res.append(dict(
            day=day, n=n, lat=round(j["lat"], 6), lon=round(j["lon"], 6),
            km=round(j["s"] / 1000, 1), ele=int(round(j["ele"], -1)),
            title=f"{j['turn'].capitalize()} toward {j['next']}" if j["next"] != j["here"] else f"{j['turn'].capitalize()} to the finish",
            text=" ".join(t for t in (first, second, third) if t),
            signpost=j["post"][2] if j["post"] else None,
            draft=True,
        ))
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("area", choices=sorted(ROUTES))
    ap.add_argument("--data", default=os.path.expanduser("~/contour-maps-data"))
    a = ap.parse_args()
    STYLE["it"], STYLE["es"], STYLE["pt"], STYLE["si"] = a.area in ITALY, a.area in SPAIN, a.area in PORTUGAL, a.area in SLOVENIA
    global PER_DAY
    PER_DAY = PER_DAY_TRIP.get(a.area, PER_DAY)
    routes = json.load(open(ROUTES[a.area], encoding="utf-8"))
    trip = json.load(open(TRIP.format(a.area), encoding="utf-8"))
    allc = np.concatenate([np.array(r["coords"]) for r in routes])
    pad = 0.01
    bbox = [allc[:, 1].min() - pad, allc[:, 0].min() - pad, allc[:, 1].max() + pad, allc[:, 0].max() + pad]
    pj = Proj(float(allc[:, 0].mean()))
    ways, posts = load_ways(os.path.join(a.data, MAP_AREA.get(a.area, a.area), "area.geojsonseq"), bbox)
    print(f"{len(ways)} ways, {len(posts)} signposts near the route")

    result = []
    for r in routes:
        rr = np.array(r["coords"])
        R = pj.xy(rr[:, 1], rr[:, 0])
        S = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(R, axis=0), axis=1))])
        places = []
        for p in trip["points"]:
            q = pj.xy([p["lon"]], [p["lat"]])[0]
            dd = np.linalg.norm(R - q, axis=1)
            i = int(dd.argmin())
            if dd[i] < 400:
                name = p["name"].split(": ", 1)[-1]
                places.append(dict(name=name, s=float(S[i])))
                if a.area in SPAIN:  # out-and-back days pass the same place twice: add each later visit too
                    for k in np.flatnonzero(dd < max(60, dd[i] + 30)):
                        if all(abs(S[k] - q_["s"]) > 1000 for q_ in places if q_["name"] == name):
                            places.append(dict(name=name, s=float(S[k])))
        if a.area in SPAIN:  # viewpoints and passes named in the day's list that are stored as notable stops
            for p in json.load(open(os.path.join(ROOT, "app", "src", "data", "stops", f"{a.area}.json"), encoding="utf-8")):
                if p["day"] == r["day"] and p["name"] in r["names"]:
                    places.append(dict(name=p["name"], s=p["km"] * 1000))
        places.sort(key=lambda x: x["s"])
        js = junctions_for_day(r["day"], r, places, ways, posts, pj)
        print(f"day {r['day']}: {len(js)} junctions")
        result += js

    for m in MANUAL.get(a.area, []):
        result.append(dict(m))
    result.sort(key=lambda j: (j["day"], j["km"]))
    for d in {j["day"] for j in result}:
        for n, j in enumerate([j for j in result if j["day"] == d], 1):
            j["n"] = n
    os.makedirs(os.path.dirname(OUT.format(a.area)), exist_ok=True)
    with open(OUT.format(a.area), "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=1)
    print("wrote", OUT.format(a.area))


if __name__ == "__main__":
    main()
