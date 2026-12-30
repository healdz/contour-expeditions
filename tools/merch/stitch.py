"""Draws the logo as real embroidery: every line is a row of raised, shiny threads. Used by art_png.py.

    stitch(line, accent, px)  ->  RGBA picture (0..1, BGR) of the stitched logo, light from the top left."""
import cv2, numpy as np
from shapely.geometry import LineString, Polygon, box
HEXP = [(20, 3.2), (34.6, 11.6), (34.6, 28.4), (20, 36.8), (5.4, 28.4), (5.4, 11.6)]
def bez(p0, p1, p2, p3, n=14):
    t = np.linspace(0, 1, n)[1:, None]; p0, p1, p2, p3 = map(np.array, (p0, p1, p2, p3))
    return (1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t ** 2 * p2 + t ** 3 * p3
R = [(3, -2.5, 5.5, -5.5, 8, -7), (1.6, 1, 2.6, 2.4, 3.8, 3.2), (2.2, -3.7, 4.2, -7.2, 6.7, -9.2), (2.6, 2.3, 4.6, 5, 6.6, 7.3), (1.2, -.9, 2.3, -1.6, 3.4, -1.9), (1.7, 1.4, 3.4, 3, 5.5, 4.6)]
def ridge(y):
    p = np.array([3., y]); o = [p[None]]
    for a in R: o.append(bez(p, p + a[:2], p + a[2:4], p + a[4:])); p = p + a[4:]
    return LineString(np.vstack(o))

def stitch(line, accent, px=1500, thread=.27, line_w=1.35, border_w=2.0, seed=4):
    """line/accent: RGB 0..255. thread: thickness of one thread, in logo units (the logo is 33.6 high)."""
    k = px / 37.0; W, H = int(33 * k), px; ox, oy = 3.5, 1.5; rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); X, Y = xx / k + ox, yy / k + oy
    col = np.zeros((H, W, 3), np.float32); al = np.zeros((H, W), np.float32)
    def satin(poly, tdir, rgb):
        """Fill a shape with threads running along tdir."""
        nonlocal col, al
        m = np.zeros((H, W), np.uint8)
        for g in getattr(poly, "geoms", [poly]): cv2.fillPoly(m, [np.int32((np.array(g.exterior.coords) - (ox, oy)) * k * 16)], 1, shift=4)
        if not m.any(): return
        tx, ty = tdir / np.hypot(*tdir); q = X * -ty + Y * tx; s = X * tx + Y * ty            # q: across the threads, s: along them
        n = np.floor(q / thread).astype(int); f = q / thread - n; n -= n.min(); N = n.max() + 1
        jit = rng.normal(0, .055, N)[n].astype(np.float32); tone = rng.normal(1, .045, N)[n].astype(np.float32)
        d = cv2.distanceTransform(m, cv2.DIST_L2, 5) / k; out = cv2.distanceTransform(1 - m, cv2.DIST_L2, 5) / k; sd = d - out
        cov = np.clip((sd + jit + .06 - .10 * (2 * f - 1) ** 2) * k / 1.5 + .5, 0, 1)            # every thread ends a little sooner or later: the soft sawtooth edge
        full = max(d.max(), .2); t = np.clip(sd / full, 0, 1); dome = np.sqrt(np.clip(1 - (1 - t) ** 2, 0, 1)); dome = cv2.GaussianBlur(dome, (0, 0), .12 * k)
        gy, gx = np.gradient(dome * full * .62 * k); r = 2 * f - 1                                          # raised satin, and each thread round
        nx, ny = -gx + r * -ty * .75, -gy + r * tx * .75; nz = np.ones_like(nx); l = np.sqrt(nx * nx + ny * ny + 1); nx, ny, nz = nx / l, ny / l, nz / l
        L = np.array([-.45, -.62, .64]); diff = np.clip(nx * L[0] + ny * L[1] + nz * L[2], 0, 1)
        # thread shines where it runs across the light
        along = np.abs(L[0] * tx + L[1] * ty + (-(gx * tx + gy * ty)) * L[2]); sheen = np.clip(1 - along ** 2, 0, 1) ** 5 * (1 - r * r) ** 1.2
        gap = .50 + .50 * np.sqrt(np.clip(1 - np.abs(r) ** 3.0, 0, 1))
        c = np.array(rgb[::-1], np.float32) / 255
        v = (c[None, None] * (.36 + .92 * diff)[..., None] * tone[..., None] + .20 * sheen[..., None] * (.25 + .75 * c.max())) * gap[..., None]
        a = cov[..., None]; col = col * (1 - a) + v * a; al = np.maximum(al, cov)
    inner = Polygon(HEXP).buffer(-border_w * .35, join_style=2)
    for y, rgb in ((23.5, line), (36.7, line), (30.1, accent)):
        w = line_w * (1.1 if rgb is accent else 1); g = ridge(y).buffer(w / 2, cap_style=2, join_style=1).intersection(inner)
        if y > 36: g = g.intersection(box(15.1, 0, 27.5, 40))                                              # the lowest ridge: only its peak, no crumbs beside the border
        parts = [p for p in getattr(g, "geoms", [g]) if p.area > 6]                                          # drop crumbs in the corners
        for p in parts: satin(p, np.array([.16, 1.]), rgb)
    P = np.array(HEXP); c = P.mean(0); d = border_w / 2 / np.cos(np.pi / 6)
    O = c + (P - c) * (1 + d / np.linalg.norm(P - c, axis=1))[:, None]; I = c + (P - c) * (1 - d / np.linalg.norm(P - c, axis=1))[:, None]
    for i in range(6):
        j = (i + 1) % 6; e = P[j] - P[i]; satin(Polygon([O[i], O[j], I[j], I[i]]), np.array([-e[1], e[0]]), rgb=line)
    return np.dstack([col, al])

if __name__ == "__main__":
    for n, l, bg in (("ink", (38, 42, 46), (120, 164, 196)), ("white", (244, 243, 238), (34, 32, 31))):
        a = stitch(l, (205, 82, 56)); b = np.float32(bg) / 255; cv2.imwrite(f"/tmp/st-{n}.png", (np.clip(a[..., :3] * a[..., 3:] + b * (1 - a[..., 3:]), 0, 1) * 255).astype(np.uint8))
