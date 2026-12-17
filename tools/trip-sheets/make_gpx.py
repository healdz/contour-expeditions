#!/usr/bin/env python3
"""Make the Via Alpina GPX file for guests' offline map apps (Organic Maps, Gaia GPS, CalTopo...).

One track per day (from route.json, the trail-following route used for the trip sheet maps)
plus waypoints for the start, huts, passes and finish.

Usage: python3 make_gpx.py OUT.gpx
"""
import json
import math
import os
import sys
from xml.sax.saxutils import escape

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import content  # noqa: E402

COLORS = ["C8553D", "3E5C4D", "2F6DB5", "8A4FB0"]  # one per day
# Points between huts that aren't a day's start or end (lat, lon): snapped to the nearest track point.
EXTRA = {"Mürren": (46.559, 7.892), "Oeschinensee": (46.499, 7.727)}
PASSES = {2: "Sefinenfurgge", 3: "Hohtürli"}  # day -> pass at the day's highest point


def nearest(coords, lat, lon):
    return min(coords, key=lambda c: (c[0] - lat) ** 2 + ((c[1] - lon) * math.cos(math.radians(lat))) ** 2)


def wpt(lat, lon, ele, name, desc, sym):
    return (f'  <wpt lat="{lat:.6f}" lon="{lon:.6f}"><ele>{ele:.0f}</ele><name>{escape(name)}</name>'
            f'<desc>{escape(desc)}</desc><sym>{sym}</sym></wpt>\n')


def main(out):
    days = json.load(open(os.path.join(HERE, "route.json")))
    info = {d["n"]: d for d in content.DAYS}
    pts = []
    first = days[0]["coords"][0]
    pts.append(wpt(first[0], first[1], first[2], "Start: Lauterbrunnen", "Start of Day 1. Option: cable car and railway to Mürren to skip the first climb.", "Flag, Green"))
    for d in days:
        n, c = d["day"], d["coords"]
        end = c[-1]
        if n in PASSES:
            top = max(c, key=lambda p: p[2])
            pts.append(wpt(top[0], top[1], top[2], PASSES[n], f"Day {n} high point (approx. {top[2]:,.0f} m).", "Summit"))
        for name in d["names"][1:-1]:
            if name in EXTRA:
                p = nearest(c, *EXTRA[name])
                pts.append(wpt(p[0], p[1], p[2], name, f"On Day {n}.", "Waypoint"))
        last = n == len(days)
        stats = "; ".join(f"{k}: {v}" for k, v in info[n]["stats"])
        pts.append(wpt(end[0], end[1], end[2], ("Finish: " if last else "Night " + str(n) + ": ") + d["names"][-1],
                       f"End of Day {n}. {stats}", "Flag, Red" if last else "Lodge"))

    trks = ""
    for i, d in enumerate(days):
        n = d["day"]
        seg = "".join(f'<trkpt lat="{la:.6f}" lon="{lo:.6f}"><ele>{el:.0f}</ele></trkpt>' for la, lo, el in d["coords"])
        stats = "; ".join(f"{k}: {v}" for k, v in info[n]["stats"])
        trks += (f'  <trk><name>Day {n}: {escape(info[n]["title"])}</name><desc>{escape(stats)}</desc>\n'
                 f'    <extensions><gpx_style:line><gpx_style:color>{COLORS[i % len(COLORS)]}</gpx_style:color>'
                 f'<gpx_style:width>4</gpx_style:width></gpx_style:line></extensions>\n'
                 f'    <trkseg>{seg}</trkseg>\n  </trk>\n')

    desc = (f"Contour Expeditions, Swiss Alps: Via Alpina (4 days / 3 nights). Support: {content.SUPPORT_PHONE}. "
            "Emergency: call Rega 1414 or 112 first. Route is a planning guide: always follow the marked trail and local conditions.")
    gpx = ('<?xml version="1.0" encoding="UTF-8"?>\n'
           '<gpx version="1.1" creator="Contour Expeditions" xmlns="http://www.topografix.com/GPX/1/1" '
           'xmlns:gpx_style="http://www.topografix.com/GPX/gpx_style/0/2">\n'
           f'  <metadata><name>Via Alpina: Lauterbrunnen to Kandersteg</name><desc>{escape(desc)}</desc>'
           '<author><name>Contour Expeditions</name></author>'
           '<link href="https://contour-expeditions.com"><text>contour-expeditions.com</text></link></metadata>\n'
           + "".join(pts) + trks + '</gpx>\n')
    with open(out, "w", encoding="utf-8") as f:
        f.write(gpx)
    print(f"wrote {out}: {len(pts)} waypoints, {sum(len(d['coords']) for d in days)} track points")


if __name__ == "__main__":
    main(sys.argv[1])
