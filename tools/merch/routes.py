"""Red lines for the merchandise maps of trips we haven't traced for the app: writes routes/<trip>.json.

    python3 routes.py RAW_DIR

For drawing only, never for navigation: nobody has checked them on the ground. RAW_DIR holds BRouter tracks (OpenStreetMap roads and trails):
cotopaxi (parking area, refuge, summit), multisport (Sella Ronda by road bike), morocco (coast road, Anza to Imsouane), balk1 to balk4 (the whole ride).
Chimborazo isn't mapped as a trail, so its line follows the easiest ground between the points of the normal route (Carrel and Whymper refuges, the
saddle at El Castillo, Veintimilla, Whymper summit) on the elevation model. Huayhuash comes from business-kit/route-huayhuash-5-day.json."""
import heapq, json, math, os, sys
import numpy as np
from topo import tile, px, HERE
RAW = sys.argv[1]; OUT = os.path.join(HERE, "routes"); os.makedirs(OUT, exist_ok=True)
raw = lambda n: [[round(p[1], 5), round(p[0], 5), round(p[2])] for p in json.load(open(f"{RAW}/r-{n}.json"))]
def km(a, b): return math.hypot((a[0] - b[0]) * 111.2, (a[1] - b[1]) * 111.2 * math.cos(math.radians(a[0])))
def split(c, stops):
    """Cut a track into days at the points nearest to the overnight stops, in order."""
    days = []; i = 0
    for s in stops:
        j = min(range(i, len(c)), key=lambda k: km(c[k], s)); days.append({"coords": c[i:j + 1]}); i = j
    return days + [{"coords": c[i:]}]
def save(n, d):
    json.dump(d, open(f"{OUT}/{n}.json", "w"), separators=(",", ":")); print(n, len(d), "parts", [round(sum(map(km, x["coords"], x["coords"][1:])), 1) for x in d], "km")

def easiest(pts, z=14):
    n = 256 * 2 ** z; P = [px(a, b, z) for a, b in pts]; m = 60
    x0, y0 = int(min(p[0] for p in P)) - m, int(min(p[1] for p in P)) - m; x1, y1 = int(max(p[0] for p in P)) + m, int(max(p[1] for p in P)) + m
    X, Y = x0 // 256, y0 // 256; D = np.vstack([np.hstack([tile(z, x, y) for x in range(X, x1 // 256 + 1)]) for y in range(Y, y1 // 256 + 1)])[y0 - Y * 256:y1 - Y * 256, x0 - X * 256:x1 - X * 256]
    mpp = 156543.034 * math.cos(math.radians(pts[0][0])) / 2 ** z; H, W = D.shape; out = []
    for a, b in zip(P, P[1:]):
        s, e = [(int(p[1]) - y0, int(p[0]) - x0) for p in (a, b)]; best = {s: 0}; prev = {}; q = [(0, s)]
        while q:
            c, u = heapq.heappop(q)
            if u == e: break
            if c > best[u]: continue
            for dy, dx in ((0, 1), (1, 0), (0, -1), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)):
                v = (u[0] + dy, u[1] + dx)
                if not (0 <= v[0] < H and 0 <= v[1] < W): continue
                l = math.hypot(dy, dx) * mpp; g = abs(D[v] - D[u]) / l; w = c + l * (1 + (g / .45) ** 2)
                if w < best.get(v, 1e18): best[v] = w; prev[v] = u; heapq.heappush(q, (w, v))
        t = [e]
        while t[-1] != s: t.append(prev[t[-1]])
        t = np.array(t[::-1], float); k = np.ones(9) / 9; p = np.pad(t, ((4, 4), (0, 0)), "edge"); t = np.stack([np.convolve(p[:, i], k, "valid") for i in (0, 1)], 1)
        out.append({"coords": [[round(math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * (y + y0) / n)))), 5), round((x + x0) / n * 360 - 180, 5), round(float(D[int(y), int(x)]))] for y, x in t]})
    return out

save("cotopaxi", split(raw("cotopaxi"), [(-0.6636, -78.4386)]))
save("multisport", split(raw("multisport"), [(46.5067, 11.7579), (46.5479, 11.8066), (46.5222, 11.8745)]))
save("morocco", split(raw("morocco"), [(30.512, -9.683), (30.545, -9.709), (30.695, -9.825)]))
ride = raw("balk1") + raw("balk2")[1:] + raw("balk3")[1:] + raw("balk4")[1:]
save("balkans", split(ride, [(43.651, 17.961), (43.343, 17.808), (43.084, 17.958), (42.712, 18.344), (42.424, 18.771), (42.393, 18.914), (42.773, 18.945), (43.153, 18.84), (43.155, 19.123), (43.506, 18.778)]))
save("chimborazo", [dict(coords=sum((d["coords"] for d in e), [])) for e in (lambda r: (r[:2], r[2:]))(easiest([(-1.4727, -78.8478), (-1.4700, -78.8412), (-1.4650, -78.8356), (-1.4665, -78.8228), (-1.46892, -78.81789)]))])
