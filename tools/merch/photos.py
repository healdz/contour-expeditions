"""Puts our prints onto photos of blank garments: realistic pictures for the shop, before any real sample exists.

    python3 topo.py && python3 art_png.py && python3 photos.py OUT_DIR [name ...]

Photos are free stock (Pexels and Unsplash licences: commercial use, changes allowed). Faces are cropped out.
They are NOT photos of the products we will sell: replace them with photos of real samples before the shop opens."""
import json, math, os, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ART = os.path.join(HERE, "build", "art"); SRC = os.path.join(HERE, "build", "src")
W, H = 960, 1200
PX = lambda i: f"https://images.pexels.com/photos/{i}/pexels-photo-{i}.jpeg?auto=compress&w=2400"
US = lambda i: f"https://images.unsplash.com/photo-{i}?w=2400&fm=jpg&q=88"
INK, TAN, FOREST, BLACK, OAT, SLATE = (31, 35, 38), (196, 164, 120), (58, 84, 70), (30, 31, 33), (232, 223, 203), (92, 104, 114)

# url; crop: left, top, width in the 2400px photo (height is width x 1.25)
BASES = {
    "hoodie-men":   dict(url=PX(6311506), crop=(440, 1175, 1600)),
    "hoodie-women": dict(url=PX(6311644), crop=(210, 1185, 1610)),
    "hoodie-front": dict(url=PX(8217400), crop=(478, 1610, 1340), recolor=BLACK, seed="light"),
    "tee-men":      dict(url=PX(12738126), crop=(270, 935, 1640), neutral=True),
    "tee-women":    dict(url=PX(16048095), crop=(330, 895, 1620), neutral=True),
    "tee-front":    dict(url=US("1571455786673-9d9d6c194f90"), crop=(590, 0, 1280), neutral=True),
    "tee-oat":      dict(url=US("1622445275463-afa2ab738c34"), crop=(420, 1075, 1760), recolor=OAT, seed="light"),
    "crew":         dict(url=US("1620799140408-edc6dcb6d633"), crop=(440, 0, 1442), recolor=FOREST, seed="light"),
    "quarterzip":   dict(url=US("1793055840883-65ac35599c2e"), crop=(470, 1290, 1620), grey_bg=True),
    "fivepanel-tan": dict(url=US("1622445275576-721325763afe"), crop=(420, 860, 1430), recolor=TAN, seed="light"),
    "fivepanel-black": dict(url=US("1622445275576-721325763afe"), crop=(420, 860, 1430), recolor=BLACK, seed="light"),
    "trucker":      dict(url=US("1678721938524-1a3ee398de2a"), crop=(610, 0, 1280)),
    "beanie-rust":  dict(url=US("1612887726773-e64e20cf08fe"), crop=(700, 0, 1280)),
    "beanie-black": dict(url=US("1612887726773-e64e20cf08fe"), crop=(700, 0, 1280), orange_to_black=True),
    "bottle":       dict(url=US("1602143407151-7111542de6e8"), crop=(120, 880, 2160)),
    "laptop":       dict(url=US("1663354027456-ce6a7e07d212"), crop=(520, 0, 1440)),
    "card":         dict(url=US("1627618998627-70a92a874cc2"), crop=(690, 0, 1280)),
}
# foreground box (or polygon) in 2400px photo coordinates, for the garments we recolour
POLY = json.load(open(os.path.join(HERE, "masks.json"))) if os.path.exists(os.path.join(HERE, "masks.json")) else {}

HAND = [(850, 0), (1500, 0), (1495, 150), (1440, 160), (1420, 205), (1390, 215), (1290, 180), (1240, 215), (1150, 250), (1040, 400), (1000, 420)]
def lum(a): return a @ np.array([.114, .587, .299])

def crop(name):
    b = BASES[name]; key = b["url"].split("/")[-1].split("?")[0]; p = os.path.join(SRC, key.replace(".jpeg", "") + ".jpg")
    if not os.path.exists(p):
        os.makedirs(SRC, exist_ok=True); subprocess.run(["curl", "-sf", "-o", p, b["url"]], check=True)
    im = cv2.imread(p); x, y, w = b["crop"]; h = int(w * 1.25); k = W / w
    im = im[y:y + h, x:x + w]
    if im.shape[0] < h - 3 or im.shape[1] < w - 3: print("crop outside photo", name, im.shape, w, h)
    return cv2.resize(im, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255, (x, y, k)

def mask_for(name, im, M):
    """Garment mask: a rough outline (masks.json) sharpened with GrabCut."""
    x, y, k = M; key = name.split("-")[0] if name.startswith("fivepanel") else name
    m = np.full((H, W), cv2.GC_BGD, np.uint8)
    outer = np.zeros((H, W), np.uint8); 
    for poly in POLY[key]["in"]: cv2.fillPoly(outer, [np.int32([((a - x) * k, (b - y) * k) for a, b in poly])], 1)
    m[outer > 0] = cv2.GC_PR_FGD
    r = POLY[key].get("band", 14); el = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
    m[(cv2.dilate(outer, el) > 0) & (outer == 0)] = cv2.GC_PR_BGD
    m[cv2.erode(cv2.copyMakeBorder(outer, 40, 40, 40, 40, cv2.BORDER_REPLICATE), el)[40:-40, 40:-40] > 0] = cv2.GC_FGD
    for poly in POLY[key].get("out", []): cv2.fillPoly(m, [np.int32([((a - x) * k, (b - y) * k) for a, b in poly])], cv2.GC_BGD)
    if POLY[key].get("grab", True):
        cv2.grabCut((im * 255).astype(np.uint8), m, None, np.zeros((1, 65)), np.zeros((1, 65)), 4, cv2.GC_INIT_WITH_MASK)
    a = ((m == cv2.GC_FGD) | (m == cv2.GC_PR_FGD)).astype(np.uint8)
    a = cv2.morphologyEx(cv2.morphologyEx(a, cv2.MORPH_OPEN, np.ones((3, 3))), cv2.MORPH_CLOSE, np.ones((5, 5)))
    if max(BASES[name]["recolor"]) < 60 and POLY[key].get("grab", True): a = cv2.dilate(a, np.ones((5, 5)))   # no light rim around black cloth
    return cv2.GaussianBlur(a.astype(np.float32), (0, 0), 1.1)[..., None]

def recolor(im, m, rgb):
    c = np.array(rgb[::-1], np.float32) / 255; L = lum(im)
    inside = L[m[..., 0] > .9]; hi = np.percentile(inside, 80); dark = max(rgb) < 60
    s = L / hi
    if dark:   # white cloth to black: keep the folds, and let the brightest edges catch a little light
        cl = cv2.createCLAHE(3.2, (5, 5)).apply((np.clip(L, 0, 1) * 255).astype(np.uint8)).astype(np.float32) / 255
        q = cl[m[..., 0] > .9]; t = np.clip((cl - np.percentile(q, 2)) / (np.percentile(q, 98) - np.percentile(q, 2)), 0, 1.1)
        t = cv2.GaussianBlur(t, (0, 0), .7)[..., None]; out = c * (.30 + .95 * t ** 1.5) + .008
    else:
        t = np.clip(s, 0, 1.12)[..., None]; out = c * t ** 1.45
    return im * (1 - m) + out * m

def load(name):
    im, M = crop(name); b = BASES[name]
    if b.get("neutral"):   # black garments with a colour cast
        L = lum(im)[..., None]; w = np.clip((.30 - L) / .14, 0, 1); im = im * (1 - w) + (L * np.array([1.02, 1, .98])) * w
        if name.startswith("tee-m"):
            hsv = cv2.cvtColor(np.clip(im, 0, 1).astype(np.float32), cv2.COLOR_BGR2HSV); b2 = (np.clip((.62 - hsv[..., 2]) / .12, 0, 1) * np.clip((hsv[..., 1] - .22) / .12, 0, 1) * ((hsv[..., 0] > 170) & (hsv[..., 0] < 240)))
            b2 = cv2.GaussianBlur(b2.astype(np.float32), (0, 0), 1.5)[..., None]; im = im * (1 - b2) + lum(im)[..., None] * .8 * b2
        if name == "tee-men":   # the photo is blue all over: balance it on the wall behind
            bg = im[:260, :200].reshape(-1, 3).mean(0); im = im * (1 - .6 * (1 - bg.mean() / bg))
    if b.get("grey_bg"):
        hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV); w = np.clip((hsv[..., 1] - .28) / .12, 0, 1) * ((hsv[..., 0] > 48) & (hsv[..., 0] < 72))
        w = cv2.GaussianBlur(w.astype(np.float32), (0, 0), 1.2)[..., None]; L = lum(im)[..., None]
        im = im * (1 - w) + (L ** .8 * np.array([.80, .84, .78])) * w
    if b.get("orange_to_black"):
        hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV); x, y, k = M
        hand = np.zeros((H, W), np.uint8); cv2.fillPoly(hand, [np.int32([((a - x) * k, (c - y) * k) for a, c in HAND])], 1)
        w = np.clip((hsv[..., 1] - .20) / .10, 0, 1) * ((hsv[..., 0] < 60) | (hsv[..., 0] > 345)) * (hand == 0)
        w = cv2.GaussianBlur(w.astype(np.float32), (0, 0), 1.5)[..., None]; L = lum(im)[..., None]
        im = im * (1 - w) + (np.clip(L * .42, 0, 1) * np.array([1.05, 1, .97])) * w
    if "recolor" in b: im = recolor(im, mask_for(name, im, M), b["recolor"])
    return np.clip(im, 0, 1).astype(np.float32), M

def quad(cx, cy, h, aspect, rot=0, skew=0.0, yaw=0.0):
    """Corners for a print: centre and height in photo pixels; yaw narrows the far side (+ = right side further away)."""
    w = h * aspect; P = []
    for sx, sy in [(-1, -1), (1, -1), (1, 1), (-1, 1)]:
        px = sx * w / 2 * (1 - abs(yaw) * .5); py = sy * h / 2 * (1 - yaw * sx * .12) + skew * px
        r = math.radians(rot); P.append((cx + px * math.cos(r) - py * math.sin(r), cy + px * math.sin(r) + py * math.cos(r)))
    return P

def put(im, M, art, q, fold=1.0, warp=5, alpha=.97, thread=False, gloss=0, shadow=0, cyl=None, lift=.0):
    x, y, k = M; a = cv2.imread(os.path.join(ART, art + ".png"), cv2.IMREAD_UNCHANGED).astype(np.float32) / 255
    if a.shape[2] == 3: a = np.dstack([a, np.ones(a.shape[:2], np.float32)])
    a[..., :3] *= a[..., 3:]
    if cyl:   # wrap round a bottle: compress towards the sides
        hh, ww = a.shape[:2]; gx = np.linspace(-1, 1, ww); src = (np.arcsin(gx * cyl) / math.asin(cyl) + 1) / 2 * (ww - 1)
        mx = np.tile(src.astype(np.float32), (hh, 1)); my = np.tile(np.arange(hh, dtype=np.float32)[:, None], (1, ww)); a = cv2.remap(a, mx, my, cv2.INTER_AREA)
    P = np.float32([((u - x) * k, (v - y) * k) for u, v in q]); h, w = a.shape[:2]
    # shrink first, so fine lines stay clean
    s = max(np.linalg.norm(P[1] - P[0]) / w, np.linalg.norm(P[3] - P[0]) / h) * 2
    if s < 1: a = cv2.resize(a, None, fx=s, fy=s, interpolation=cv2.INTER_AREA); h, w = a.shape[:2]
    S = 2; m = cv2.getPerspectiveTransform(np.float32([(0, 0), (w, 0), (w, h), (0, h)]), P * S)
    A = cv2.warpPerspective(a, m, (W * S, H * S), flags=cv2.INTER_AREA)
    A = cv2.resize(A, (W, H), interpolation=cv2.INTER_AREA)
    L = lum(im); g = np.sqrt(np.clip(L, 0, 1)); f = cv2.GaussianBlur(g, (0, 0), 7); base = cv2.GaussianBlur(g, (0, 0), 70)
    d = f - base
    if warp:
        gy, gx = np.gradient(cv2.GaussianBlur(d, (0, 0), 6)); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); n = np.percentile(np.hypot(gx, gy), 97) + 1e-4
        A = cv2.remap(A, (xx + np.clip(gx / n, -1.5, 1.5) * warp).astype(np.float32), (yy + np.clip(gy / n, -1.5, 1.5) * warp).astype(np.float32), cv2.INTER_LINEAR)
    al = A[..., 3:] * alpha; box = A[..., 3] > .5; sd = (np.std(d[box]) if box.any() else 0) + 1e-4
    sh = 1 + np.clip(d / (sd * 2.6), -1, 1) * .13 * fold
    big = base / (np.mean(base[box]) if box.any() else 1); sh *= np.clip(big, .75, 1.2) ** .5
    rng = np.random.default_rng(3); weave = cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), .8) * .022 * fold
    if thread:   # embroidery: fine diagonal stitches and a soft edge
        yy, xx = np.mgrid[0:H, 0:W]; weave = weave + .10 * np.sin((xx * .9 + yy * .55) * 1.9)
        e = cv2.GaussianBlur(A[..., 3], (0, 0), 1.3); gy, gx = np.gradient(e); weave = weave - (gx + gy) * .9
    col = A[..., :3] * (np.clip(sh + weave, 0, 1.3))[..., None] * alpha * (.955 if not gloss else 1)
    out = im
    if shadow:
        s_ = cv2.GaussianBlur(np.roll(np.roll(A[..., 3], shadow, 0), shadow // 2, 1), (0, 0), max(1.0, shadow * .8))[..., None]; out = out * (1 - .5 * s_)
    out = out * (1 - al) + col
    if gloss:
        yy, xx = np.mgrid[0:H, 0:W]; hl = np.clip(1 - np.abs((xx * .8 + yy) / 1500 - .55) * 5, 0, 1)[..., None]; out = out + al * hl * gloss
    return np.clip(out, 0, 1).astype(np.float32)

HX, LN = 900 / 1020, 900 / 1040
def hoodie_men(a, r): return lambda im, M: put(im, M, a, quad(1345, 1990, 830, r, rot=0.6, yaw=.06), warp=4)
def hoodie_women(a, r): return lambda im, M: put(im, M, a, quad(915, 1960, 800, r, rot=-.6, yaw=-.05), warp=4)
def tee_men(a, r): return lambda im, M: put(im, M, a, quad(1090, 1690, 800, r, rot=.4), warp=5, fold=1.1)
def tee_women(a, r): return lambda im, M: put(im, M, a, quad(1115, 1790, 800, r, rot=.8), warp=5, fold=1.1)
def bottle(a, r): return lambda im, M: put(im, M, a, quad(1200, 2180, 780, r), warp=0, fold=.15, cyl=.86, alpha=.95)
def laptop(a, r):
    def f(im, M):
        im = put(im, M, a, quad(1245, 905, 640, r, rot=-15.5), warp=0, fold=.1, shadow=4, gloss=.05)
        return im
    return f

def jobs():
    trips = list(json.load(open(os.path.join(HERE, "build", "topo.json")))["areas"]); J = {}
    for t in trips:
        J[f"hoodie-hex-men-{t}"] = ("hoodie-men", hoodie_men("hex-" + t, HX)); J[f"hoodie-hex-women-{t}"] = ("hoodie-women", hoodie_women("hex-" + t, HX))
        J[f"hoodie-line-men-{t}"] = ("hoodie-men", hoodie_men("line-" + t, LN)); J[f"hoodie-line-women-{t}"] = ("hoodie-women", hoodie_women("line-" + t, LN))
        J[f"tee-hex-men-{t}"] = ("tee-men", tee_men("hex-" + t, HX)); J[f"tee-hex-women-{t}"] = ("tee-women", tee_women("hex-" + t, HX))
        J[f"bottle-{t}"] = ("bottle", bottle("bottle-" + t, LN)); J[f"sticker-{t}"] = ("laptop", laptop("sticker-" + t, 960 / 1090))
    lg = 300 / 340; st = dict(thread=True, warp=1, fold=.5, alpha=1, shadow=1)
    J["hoodie-front"] = ("hoodie-front", lambda im, M: put(im, M, "logo", quad(1372, 2030, 185, lg), warp=2, fold=.6, alpha=1))
    J["tee-front"] = ("tee-front", lambda im, M: put(im, M, "logo", quad(1530, 640, 205, lg, rot=1), warp=2, fold=.6, alpha=1))
    J["tee-profile"] = ("tee-oat", lambda im, M: put(im, M, "profile", quad(1530, 1960, 400, 1060 / 480, rot=.5), warp=6, alpha=.93))
    J["crew-ridge"] = ("crew", lambda im, M: put(im, M, "ridges", quad(1225, 750, 470, 1.8, rot=-1), warp=4, alpha=.95))
    J["quarterzip"] = ("quarterzip", lambda im, M: put(im, M, "stitch-ink", quad(1500, 1800, 165, lg, rot=2), **st))
    J["fivepanel-tan"] = ("fivepanel-tan", lambda im, M: put(im, M, "stitch-ink-bone", quad(1330, 1960, 400, lg, rot=1.5), **st))
    J["fivepanel-black"] = ("fivepanel-black", lambda im, M: put(im, M, "stitch-white", quad(1330, 1960, 400, lg, rot=1.5), **st))
    J["trucker"] = ("trucker", lambda im, M: put(im, M, "stitch-ink", quad(1190, 690, 370, lg, rot=2), **st))
    for c in ("rust", "black"): J["beanie-" + c] = ("beanie-" + c, lambda im, M: put(im, M, "patch", quad(1320, 1062, 262, 340 / 380, rot=1), warp=0, fold=.3, shadow=2, alpha=1))
    J["giftcard"] = ("card", lambda im, M: put(im, M, "giftcard", [(805, 765), (1702, 484), (1882, 1110), (1010, 1385)], warp=0, fold=.05, alpha=1))
    return J

def run(n):
    b, f = jobs()[n]; im, M = load(b); im = f(im, M)
    cv2.imwrite(os.path.join(sys.argv[1], n + ".jpg"), (np.clip(im, 0, 1) * 255).round().astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 82, cv2.IMWRITE_JPEG_PROGRESSIVE, 1, cv2.IMWRITE_JPEG_OPTIMIZE, 1]); return n

if __name__ == "__main__":
    os.makedirs(sys.argv[1], exist_ok=True); J = [n for n in jobs() if len(sys.argv) < 3 or any(n.startswith(a) for a in sys.argv[2:])]
    for b in {jobs()[n][0] for n in J}: crop(b)
    with ProcessPoolExecutor(4) as e: print(len(list(e.map(run, J))), "photos")
