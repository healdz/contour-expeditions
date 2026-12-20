#!/usr/bin/env python3
"""Make the Via Alpina GPX file for guests' offline map apps (Organic Maps, Gaia GPS, CalTopo...).

One track per day (from route.json, the trail-following route used for the trip sheet maps)
plus waypoints for the start, huts, passes and finish.

Usage: python3 make_gpx.py OUT.gpx    (CE_CONTENT=content_vajolet for the Vajolet Towers trip)
"""
import json
import math
import os
import sys
from xml.sax.saxutils import escape

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import importlib  # noqa: E402
content = importlib.import_module(os.environ.get("CE_CONTENT", "content"))

COLORS = ["C8553D", "3E5C4D", "2F6DB5", "8A4FB0"]  # one per day
# Points between huts that aren't a day's start or end (lat, lon): snapped to the nearest track point.
EXTRA = getattr(content, "GPX_EXTRA", {"Mürren": (46.559, 7.892), "Oeschinensee": (46.499, 7.727)})
PASSES = getattr(content, "GPX_PASSES", {2: "Sefinenfurgge", 3: "Hohtürli"})  # day -> pass at the day's highest point
ROUTE = getattr(content, "ROUTE_FILE", os.path.join(HERE, "route.json"))
NAME = getattr(content, "GPX_NAME", "Via Alpina: Lauterbrunnen to Kandersteg")
START = getattr(content, "GPX_START", ("Start: Lauterbrunnen", "Start of Day 1. Option: cable car and railway to Mürren to skip the first climb."))
STOP_SYM = {"food": "Restaurant", "swim": "Swimming Area", "sight": "Scenic Area"}


def nearest(coords, lat, lon):
    return min(coords, key=lambda c: (c[0] - lat) ** 2 + ((c[1] - lon) * math.cos(math.radians(lat))) ** 2)


pts_data = []


def wpt(lat, lon, ele, name, desc, sym):
    pts_data.append((lat, lon, ele, name, desc))
    return (f'  <wpt lat="{lat:.6f}" lon="{lon:.6f}"><ele>{ele:.0f}</ele><name>{escape(name)}</name>'
            f'<desc>{escape(desc)}</desc><sym>{sym}</sym></wpt>\n')


def main(out):
    days = json.load(open(ROUTE))
    info = {d["n"]: d for d in content.DAYS}
    pts, named = [], {START[0].split(': ')[-1]}  # named: places already marked, so a loop doesn't repeat them
    first = (days[0].get("lift") or days[0])["coords"][0]  # a lift ride before the walk, if there is one
    pts.append(wpt(first[0], first[1], first[2], START[0], START[1], "Flag, Green"))
    for d in days:
        n, c = d["day"], d["coords"]
        end = c[-1]
        if n in PASSES:
            top = max(c, key=lambda p: p[2])
            pts.append(wpt(top[0], top[1], top[2], PASSES[n], f"Day {n} high point (approx. {top[2]:,.0f} m).", "Summit"))
        for name in list(d["names"][1:-1]) + [k for k in EXTRA if k not in d["names"]]:
            # a place named in the day's list, or (Vajolet) any extra point the day's track passes within approx. 150 m
            if name in EXTRA and name not in named and (name in d["names"] or min((c_[0] - EXTRA[name][0]) ** 2 + (c_[1] - EXTRA[name][1]) ** 2 for c_ in c) < 3e-6):
                p = nearest(c, *EXTRA[name])
                pts.append(wpt(p[0], p[1], p[2], name, f"On Day {n}.", "Waypoint"))
                named.add(name)
        for s_ in getattr(content, "STOPS", []):
            if s_["day"] == n:
                pts.append(wpt(s_["lat"], s_["lon"], nearest(c, s_["lat"], s_["lon"])[2], s_["name"], f"Day {n}, approx. {s_['km']:.1f} km. {s_['text']}",
                               STOP_SYM.get(s_["kind"], "Waypoint")))
        last = n == len(days)
        if last and (d.get("lift") or {}).get("after"):
            break  # a loop: the last day ends with the ride back down to the start, already marked
        if last and getattr(content, "GPX_LOOP", False):
            break  # a loop on foot: the finish is the start, already marked
        stats = "; ".join(f"{k}: {v}" for k, v in info[n]["stats"])
        pts.append(wpt(end[0], end[1], end[2], ("Finish: " if last else "Night " + str(n) + ": ") + d["names"][-1],
                       f"End of Day {n}. {stats}", "Flag, Red" if last else "Lodge"))

    trks = ""
    lines = []
    for i, d in enumerate(days):
        n = d["day"]
        lift = d.get("lift")
        lift_trk = ""
        if lift:
            lseg = "".join(f'<trkpt lat="{la:.6f}" lon="{lo:.6f}"><ele>{el:.0f}</ele></trkpt>' for la, lo, el in lift["coords"])
            ltitle = f'{lift["name"]}, {lift["from"]} to {lift["to"]}'
            lift_trk = (f'  <trk><name>Day {n}: {escape(ltitle)}</name><desc>Lift ride, not a trail.</desc>\n'
                     f'    <trkseg>{lseg}</trkseg>\n  </trk>\n')
            if not lift.get("after"):
                trks += lift_trk
            lines.append((n, ltitle, "Lift ride, not a trail.", COLORS[i % len(COLORS)], lift["coords"]))
        seg = "".join(f'<trkpt lat="{la:.6f}" lon="{lo:.6f}"><ele>{el:.0f}</ele></trkpt>' for la, lo, el in d["coords"])
        stats = "; ".join(f"{k}: {v}" for k, v in info[n]["stats"])
        # Plain tracks with no style extensions: Organic Maps showed only the first track of the styled version.
        trks += (f'  <trk><name>Day {n}: {escape(info[n]["title"])}</name><desc>{escape(stats)}</desc>'
                 f'<number>{n}</number>\n    <trkseg>{seg}</trkseg>\n  </trk>\n')
        if lift and lift.get("after"):
            trks += lift_trk
        lines.append((n, info[n]["title"], stats, COLORS[i % len(COLORS)], d["coords"]))

    desc = getattr(content, "GPX_DESC", None) or (f"Contour Expeditions, Swiss Alps: Via Alpina (4 days / 3 nights). Support: {content.SUPPORT_PHONE}. "
            "Emergency: call Rega 1414 or 112 first. Route is a planning guide: always follow the marked trail and local conditions.")
    gpx = ('<?xml version="1.0" encoding="UTF-8"?>\n'
           '<gpx version="1.1" creator="Contour Expeditions" xmlns="http://www.topografix.com/GPX/1/1" '
           '>\n'
           f'  <metadata><name>{escape(NAME)}</name><desc>{escape(desc)}</desc>'
           '<author><name>Contour Expeditions</name></author>'
           '<link href="https://contour-expeditions.com"><text>contour-expeditions.com</text></link></metadata>\n'
           + "".join(pts) + trks + '</gpx>\n')
    with open(out, "w", encoding="utf-8") as f:
        f.write(gpx)
    print(f"wrote {out}: {len(pts)} waypoints, {sum(len(d['coords']) for d in days)} track points")
    kml_out = os.path.splitext(out)[0] + ".kml"
    write_kml(kml_out, pts_data, lines, desc)
    print(f"wrote {kml_out}")


def write_kml(out, points, lines, desc):
    """Same route as KML (Organic Maps' own format): one coloured line per day plus the points."""
    def abgr(hexrgb):
        return "ff" + hexrgb[4:6] + hexrgb[2:4] + hexrgb[0:2]
    styles = "".join(f'<Style id="day{n}"><LineStyle><color>{abgr(c)}</color><width>5</width></LineStyle></Style>\n'
                     for n, _, _, c, _ in lines)
    marks = "".join(
        f'<Placemark><name>{escape(name)}</name><description>{escape(d)}</description>'
        f'<Point><coordinates>{lon:.6f},{lat:.6f},{ele:.0f}</coordinates></Point></Placemark>\n'
        for lat, lon, ele, name, d in points)
    marks += "".join(
        f'<Placemark><name>Day {n}: {escape(title)}</name><description>{escape(stats)}</description>'
        f'<styleUrl>#day{n}</styleUrl><LineString><coordinates>'
        + " ".join(f"{lo:.6f},{la:.6f},{el:.0f}" for la, lo, el in coords)
        + '</coordinates></LineString></Placemark>\n'
        for n, title, stats, _, coords in lines)
    kml = ('<?xml version="1.0" encoding="UTF-8"?>\n<kml xmlns="http://www.opengis.net/kml/2.2"><Document>\n'
           f'<name>{escape(NAME)}</name><description>{escape(desc)}</description>\n'
           + styles + marks + '</Document></kml>\n')
    with open(out, "w", encoding="utf-8") as f:
        f.write(kml)


if __name__ == "__main__":
    main(sys.argv[1])
