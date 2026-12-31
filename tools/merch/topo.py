"""Real trip topography inside the logo's hexagon.

Elevation: AWS Terrain Tiles (Terrarium), a free public elevation model. Routes: our traced trip routes.
Writes build/topo.json: per design, contour paths in a 1000-unit box, with the hexagon and the route.
"""
import time, io, json, math, os, urllib.request
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, label, zoom as nzoom
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
SHEETS = os.path.join(HERE, "..", "trip-sheets")
CACHE = "/tmp/terr"; os.makedirs(CACHE, exist_ok=True)

def route(f):
    d = json.load(open(os.path.join(SHEETS, f)))
    return [[(c[0], c[1]) for c in day["coords"]] for day in d]

# name: centre lat, lon, half-height km (None: fit route), contour step, bold every, smoothing, route file
AREAS = {
    "via-alpina":  dict(route="route.json", step=100, sigma=2.6),
    "vajolet":     dict(route="vajolet-loop/route.json", step=60, sigma=2.4),
    "triglav":     dict(route="julian/route-summit.json", step=80, sigma=2.6),
    "huayhuash":   dict(route="../business-kit/route-huayhuash-5-day.json", step=100, sigma=2.6),
    "huayhuash-card": dict(c=(-10.268, -76.905), half=9.0, step=100, sigma=2.6),   # only the background of the business cards
    "chimborazo":  dict(route="../merch/routes/chimborazo.json", c=(-1.469, -78.817), half=6.0, step=100, sigma=2.6),
    "cotopaxi":    dict(route="../merch/routes/cotopaxi.json", c=(-0.6806, -78.4378), half=5.0, step=80, sigma=2.4),
    "picos":       dict(route="picos/route-vindio.json", step=100, sigma=2.6),
    "fishermens":  dict(route="fishermens/route-alentejo.json", step=20, sigma=2.2, coast=True),
    "balkans":     dict(route="../merch/routes/balkans.json", z=9, step=200, sigma=2.4, coast=True),
    "multisport":  dict(route="../merch/routes/multisport.json", step=100, sigma=2.6),
    "morocco":     dict(route="../merch/routes/morocco.json", z=10, step=100, sigma=2.4, coast=True),
}

def px(lat, lon, z):
    n = 256 * 2 ** z
    return (lon + 180) / 360 * n, (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n

def back(x, y, z):
    n = 256 * 2 ** z
    return math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * y / n)))), x / n * 360 - 180

def tile(z, x, y):
    p = f"{CACHE}/{z}-{x}-{y}.png"
    if not os.path.exists(p):
        for i in range(4):   # the server drops a connection now and then
            try: urllib.request.urlretrieve(f"https://elevation-tiles-prod.s3.amazonaws.com/terrarium/{z}/{x}/{y}.png", p); break
            except OSError:
                if i == 3: raise
                time.sleep(1 + i)
    a = np.asarray(Image.open(p).convert("RGB")).astype(float)
    return a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768

# hexagon: same proportions as the logo (20,3.2 34.6,11.6 ... ), scaled so its height is 1000
HK = 1000 / 33.6
HEX = [((x - 20) * HK, (y - 20) * HK) for x, y in [(20, 3.2), (34.6, 11.6), (34.6, 28.4), (20, 36.8), (5.4, 28.4), (5.4, 11.6)]]

def sea(g, ax):
    """Outline of the open water on a coastal map: everything under 6 m that reaches the map's edge."""
    lab, n = label(g < 6)
    sizes = np.bincount(lab.ravel()); edge = set(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]])) - {0}
    m = np.isin(lab, [i for i in edge if sizes[i] > .02 * g.size])
    small = label(~m); hole = np.bincount(small[0].ravel()) < 900; hole[0] = False
    m |= hole[small[0]]                                   # specks of land where the elevation data is noisy
    cs = plt.contourf(ax, ax, np.where(m, np.minimum(g, 5.9), np.maximum(g, 6.1)), [-1e5, 6])
    out = ""
    for segs, kinds in zip(cs.allsegs, cs.allkinds):
        for s, k in zip(segs, kinds):
            out += "".join(("M" if c == 1 else "L") + f"{x:.1f} {y:.1f}" for (x, y), c in zip(s, k) if c in (1, 2))
    plt.close()
    return out

def build(name, a):
    z = a.get("z", 13)
    r = route(a["route"]) if "route" in a else []
    if r and "c" not in a:
        P = [px(la, lo, z) for d in r for la, lo in d]
        xs, ys = [p[0] for p in P], [p[1] for p in P]
        cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
        # smallest hexagon around the route with a margin
        m = 0
        for x, y in P:
            dx, dy = abs(x - cx), abs(y - cy)
            m = max(m, dx / (14.6 / 16.8), dy + dx * (8.4 / 14.6))
        half = m * 1.13 * a.get("wide", 1)   # wide: more country around the route (business cards)
    else:
        cx, cy = px(*a["c"], z)
        mpp = 156543.034 * math.cos(math.radians(a["c"][0])) / 2 ** z
        half = a["half"] * 1000 / mpp
    pad = 1.04
    x0, y0, x1, y1 = cx - half * pad, cy - half * pad, cx + half * pad, cy + half * pad
    tx0, ty0, tx1, ty1 = int(x0 // 256), int(y0 // 256), int(x1 // 256), int(y1 // 256)
    dem = np.vstack([np.hstack([tile(z, x, y) for x in range(tx0, tx1 + 1)]) for y in range(ty0, ty1 + 1)])
    dem = dem[int(y0 - ty0 * 256):int(y1 - ty0 * 256), int(x0 - tx0 * 256):int(x1 - tx0 * 256)]
    if a.get("coast"): dem = np.where(dem < 5, 0, dem)
    n = 700
    g = nzoom(dem, (n / dem.shape[0], n / dem.shape[1]), order=1)
    g = gaussian_filter(g, a["sigma"] * 1.6)
    lo = math.floor(g.min() / a["step"]) * a["step"]
    levels = np.arange(lo, g.max() + a["step"], a["step"])
    ax = np.linspace(-500 * pad, 500 * pad, n)
    if a.get("coast"): levels = np.concatenate([[6], levels[levels > 6]])  # 6 m: the coastline without the flat-water noise
    cs = plt.contour(ax, ax, g, levels)
    lines = []
    for lev, segs in zip(cs.levels, cs.allsegs):
        ds = []
        for s in segs:
            L = np.hypot(*np.diff(s, axis=0).T).sum()
            if L < (140 if a.get("coast") and lev == 6 else 34): continue
            s = s[::2] if len(s) > 12 else s
            ds.append("M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in s))
        if ds: lines.append([0 if a.get("coast") and lev == 6 else int(lev), "".join(ds)])
    plt.close()
    k = 500 / half
    rt = ["M" + "L".join(f"{(px(la, lo, z)[0]-cx)*k:.1f} {(px(la, lo, z)[1]-cy)*k:.1f}" for la, lo in d[::3] + d[-1:]) for d in r]
    ends = [[round((px(*d[-1], z)[0]-cx)*k, 1), round((px(*d[-1], z)[1]-cy)*k, 1)] for d in r]
    if r: ends.insert(0, [round((px(*r[0][0], z)[0]-cx)*k, 1), round((px(*r[0][0], z)[1]-cy)*k, 1)])
    la = r[0][0][0] if r else a["c"][0]
    print(name, "middle", [round(v, 2) for v in back(cx, cy, z)])
    km = 2 * half * 156543.034 * math.cos(math.radians(la)) / 2 ** z / 1000
    print(name, "height km %.1f" % km, "levels", len(lines), int(g.min()), int(g.max()))
    return dict(lines=lines, route=rt, ends=ends, sea=sea(g, ax) if a.get("coast") else "", step=a["step"], km=round(km, 1), lo=int(g.min()), hi=int(g.max()))

if __name__ == "__main__":
    import sys
    f = os.path.join(HERE, "build", "topo.json"); only = sys.argv[1:]   # name areas to redo just those
    out = json.load(open(f))["areas"] if only else {}
    out.update({k: build(k, a) for k, a in AREAS.items() if not only or k in only})
    json.dump(dict(hex=HEX, areas=out), open(f, "w"))
