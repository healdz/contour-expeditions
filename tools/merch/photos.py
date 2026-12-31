"""Puts our prints onto photos of blank garments: realistic pictures for the shop, before any real sample exists.

    python3 topo.py && python3 art_png.py && python3 photos.py OUT_DIR [name ...]

Photos are free stock (Pexels and Unsplash licences: commercial use, changes allowed). Faces are cropped out (the trucker hat shows only closed eyes).
They are NOT photos of the products we will sell: replace them with photos of real samples before the shop opens."""
import json, math, os, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ART = os.path.join(HERE, "build", "art"); SRC = os.path.join(HERE, "build", "src")
W, H = 960, 1200
PX = lambda i: f"https://images.pexels.com/photos/{i}/pexels-photo-{i}.jpeg?auto=compress&w=2400"
US = lambda i: f"https://images.unsplash.com/photo-{i}?w=2400&fm=jpg&q=88"
INK, TAN, FOREST, BLACK, OAT, SLATE, RUST = (31, 35, 38), (212, 181, 137), (58, 84, 70), (30, 31, 33), (232, 223, 203), (92, 104, 114), (184, 84, 52)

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
    "fivepanel-tan": dict(url=US("1737438696465-516c17c5e0f8"), crop=(575, 0, 1280), recolor=TAN, seed="light"),
    "fivepanel-black": dict(url=US("1737438696465-516c17c5e0f8"), crop=(575, 0, 1280), recolor=BLACK, seed="light"),
    "closeup-tan": dict(url=US("1737438696465-516c17c5e0f8"), crop=(790, 330, 760), recolor=TAN, seed="light"),
    "closeup-black": dict(url=US("1737438696465-516c17c5e0f8"), crop=(790, 330, 760), recolor=BLACK, seed="light"),
    "trucker":      dict(url=PX(9558708).replace("w=2400", "w=4800"), crop=(1830, 170, 1480)),
    "beanie-rust":  dict(url=US("1618354691792-d1d42acfd860"), crop=(205, 430, 2000), recolor=RUST),
    "beanie-black": dict(url=US("1618354691792-d1d42acfd860"), crop=(205, 430, 2000)),
    "bottle":       dict(url=US("1602143407151-7111542de6e8"), crop=(120, 880, 2160)),
    "bottle-wide":  dict(url=US("1787920814270-15fb7cadf3c3").replace("w=2400", "w=4800"), crop=(1420, 270, 2000)),
    "laptop":       dict(url=US("1663354027456-ce6a7e07d212"), crop=(520, 0, 1440)),
    # closer and other views of the Contour Merch items (big: fetch the photo at twice the size; mask: outline to use)
    "hoodie-front-close": dict(url=PX(8217400), big=1, crop=(1010, 1740, 700), recolor=BLACK, mask="hoodie-front"),
    "tee-front-close": dict(url=US("1571455786673-9d9d6c194f90"), big=1, crop=(1160, 330, 700), neutral=True),
    "tee-hang":     dict(url=PX(8532616), crop=(560, 60, 1230)),
    "crew-close":   dict(url=US("1620799140408-edc6dcb6d633"), big=1, crop=(800, 330, 860), recolor=FOREST, mask="crew"),
    "crew-worn":    dict(url=US("1595211877493-41a4e5f236b3"), crop=(330, 1150, 1760), recolor=FOREST, mask="crew-worn"),
    "quarterzip-close": dict(url=US("1793055840883-65ac35599c2e"), big=1, crop=(1180, 1440, 640), grey_bg=True),
    "quarterzip-worn": dict(url=US("1788169709821-8800cc91284b"), crop=(480, 1500, 1720), recolor=(250, 247, 241), unblue=True, mask="quarterzip-worn"),
    "trucker-close": dict(url=PX(9558708).replace("w=2400", "w=4800"), crop=(2100, 830, 920)),
    "trucker-flat": dict(url=US("1678721938524-1a3ee398de2a"), crop=(610, 100, 1190)),
    "beanie-rust-close": dict(url=US("1618354691792-d1d42acfd860"), crop=(800, 1640, 780), recolor=RUST),
    "beanie-black-close": dict(url=US("1618354691792-d1d42acfd860"), crop=(800, 1640, 780)),
    "beanie-rust-held": dict(url=US("1612887726773-e64e20cf08fe"), crop=(700, 0, 1280), recolor=RUST, mask="beanie-held"),
    "beanie-black-held": dict(url=US("1612887726773-e64e20cf08fe"), crop=(700, 0, 1280), recolor=(46, 45, 46), mask="beanie-held"),
    "bottle-close": dict(url=US("1602143407151-7111542de6e8"), crop=(740, 1610, 920)),
    "bottle-cap":   dict(url=US("1602143407151-7111542de6e8"), crop=(700, 900, 1000)),
    "bottle-wide-close": dict(url=US("1787920814270-15fb7cadf3c3").replace("w=2400", "w=4800"), crop=(1900, 1080, 1040)),
    "bottle-wide-cap": dict(url=US("1787920814270-15fb7cadf3c3").replace("w=2400", "w=4800"), crop=(1820, 330, 1130)),
    "laptop-close": dict(url=US("1663354027456-ce6a7e07d212"), crop=(845, 405, 800)),
    # plain cloth and paper, drawn, for the designs up close
    "cloth-black":  dict(solid=(27, 28, 30)), "paper": dict(solid=(226, 223, 216)),
    "card":         dict(url=US("1627618998627-70a92a874cc2"), crop=(690, 0, 1280)),
}
# foreground box (or polygon) in 2400px photo coordinates, for the garments we recolour
POLY = json.load(open(os.path.join(HERE, "masks.json"))) if os.path.exists(os.path.join(HERE, "masks.json")) else {}

def lum(a): return a @ np.array([.114, .587, .299])

def wide_bottle(im):
    """Sample bottle: take the old print and the clutter inside it away, and make the blue cap charcoal."""
    im=im.astype(np.float32); x0,x1,y0,y1=1964,2876,905,2470; H=y1-y0
    prof=im[2462:2492,x0:x1].mean(0); prof=cv2.GaussianBlur(prof[None],(0,0),9)[0]
    u=np.linspace(-1,1,x1-x0)[:,None]; t=np.linspace(0,1,H)[:,None,None]
    glow=1+.16*np.exp(-((u-.05)/.45)**2)-.10*np.exp(-((u+.62)/.10)**2)+.55*np.exp(-((u+.74)/.035)**2)+.22*np.exp(-((u-.80)/.03)**2)-.28*np.abs(u)**7
    fill=prof[None]*glow[None]*(.80+.20*t)
    rng=np.random.default_rng(2); n=cv2.GaussianBlur(rng.normal(0,1,(H,x1-x0)).astype(np.float32),(0,0),1.1)*4+cv2.GaussianBlur(rng.normal(0,1,(H,x1-x0)).astype(np.float32),(0,0),60)*120
    fill=np.clip(fill+n[...,None],0,255)
    m=np.zeros(im.shape[:2],np.float32); cv2.rectangle(m,(x0+16,y0+75),(x1-5,y1-30),1,-1); m=cv2.GaussianBlur(m,(0,0),sigmaX=7,sigmaY=26)[...,None]
    full=im.copy(); full[y0:y1,x0:x1]=fill; full[:y0]=im[:y0]; im=im*(1-m)+full*m
    hsv=cv2.cvtColor((im/255).astype(np.float32),cv2.COLOR_BGR2HSV); r=np.zeros(im.shape[:2],np.float32); r[400:905,1880:2830]=1
    w=np.clip((hsv[...,1]-.32)/.12,0,1)*((hsv[...,0]>190)&(hsv[...,0]<320))*r; w=cv2.GaussianBlur(w.astype(np.float32),(0,0),2)[...,None]
    g=im.max(2,keepdims=True); return (im*(1-w)+np.clip((g/255)**1.7*78,0,255)*np.array([1.02,1,.97])*w).clip(0,255).astype(np.uint8)

def clean(im, key):
    """Take the stock item's own label off, so only our logo is on it: copy plain cloth from beside it."""
    if "1612887726773" in key:   # leather patch on the cuff of the held beanie
        q = im.astype(np.float32); m = np.zeros(im.shape[:2], np.float32); m[968:1158, 1222:1420] = 1; m = cv2.GaussianBlur(m, (0, 0), 6)[..., None]
        return np.clip(q * (1 - m) + np.roll(q, (-3, 215), (0, 1)) * m, 0, 255).astype(np.uint8)
    def copy(dst, off, feather=9):
        x0, y0, x1, y1 = dst; m = np.zeros(im.shape[:2], np.float32); m[y0:y1, x0:x1] = 1; m = cv2.GaussianBlur(m, (0, 0), feather)[..., None]
        src = np.roll(im, (off[1], off[0]), (0, 1)).astype(np.float32); f = lambda a: cv2.GaussianBlur(a, (0, 0), 40)
        w = np.zeros(im.shape[:2], np.float32); w[y0 - 60:y1 + 60, x0 - 60:x1 + 60] = 1; w[y0 - 8:y1 + 8, x0 - 8:x1 + 8] = 0
        d = ((im - src) * w[..., None]).sum((0, 1)) / w.sum(); return np.clip(im * (1 - m) + (src + d) * m, 0, 255).astype(np.uint8)
    if "1737438696465" in key: im = copy((972, 812, 1316, 926), (15, 122))
    if "1663354027456" in key: im = copy((1095, 755, 1310, 975), (260, -70), 12)
    if "1618354691792" in key: im = copy((1012, 2080, 1354, 2440), (-400, 4), 12)
    if "1787920814270" in key: im = wide_bottle(im)
    return im

def crop(name):
    b = BASES[name]
    if "solid" in b:
        g = np.random.default_rng(1); im = np.ones((H, W, 3), np.float32) * np.float32(b["solid"][::-1]) / 255; yy, xx = np.mgrid[0:H, 0:W]
        n = cv2.GaussianBlur(g.normal(0, 1, (H, W)).astype(np.float32), (0, 0), .8) * .5 + (np.sin(xx * 1.9) * np.sin(yy * 1.5) * .35 if name == "cloth-black" else 0)
        im *= (1 + .10 * n * (1 if name == "cloth-black" else .12) + .16 * (.5 - np.hypot(xx - W * .4, yy - H * .3) / 1100))[..., None]; return np.clip(im, 0, 1).astype(np.float32), (0, 0, 1)
    if b.get("big"): b = dict(b, url=b["url"].replace("w=2400", "w=4800"))
    key = ("big-" if b.get("big") else "") + b["url"].split("/")[-1].split("?")[0]; p = os.path.join(SRC, key.replace(".jpeg", "") + ".jpg")
    if not os.path.exists(p):
        os.makedirs(SRC, exist_ok=True); subprocess.run(["curl", "-sf", "-o", p, b["url"]], check=True)
    im = clean(cv2.imread(p), key); x, y, w = b["crop"]; h = int(w * 1.25); k = W / w
    if b.get("big"): z = im.shape[1] / 2400; im = im[round(y * z):round((y + h) * z), round(x * z):round((x + w) * z)]; w, h = im.shape[1], im.shape[0]
    else: im = im[y:y + h, x:x + w]
    if im.shape[0] < h - 3 or im.shape[1] < w - 3: print("crop outside photo", name, im.shape, w, h)
    return cv2.resize(im, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255, (x, y, k)

def mask_for(name, im, M):
    """Garment mask: a rough outline (masks.json) sharpened with GrabCut."""
    x, y, k = M; key = BASES[name]["mask"] if "mask" in BASES[name] else "fivepanel" if name.startswith(("fivepanel", "closeup")) else name.split("-")[0] if name.startswith("beanie") else name
    m = np.full((H, W), cv2.GC_BGD, np.uint8)
    outer = np.zeros((H, W), np.uint8); 
    for poly in POLY[key]["in"]: cv2.fillPoly(outer, [np.int32([((a - x) * k, (b - y) * k) for a, b in poly])], 1)
    m[outer > 0] = cv2.GC_PR_FGD
    r = POLY[key].get("band", 14); el = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
    m[(cv2.dilate(outer, el) > 0) & (outer == 0)] = cv2.GC_PR_BGD
    m[cv2.erode(cv2.copyMakeBorder(outer, 40, 40, 40, 40, cv2.BORDER_REPLICATE), el)[40:-40, 40:-40] > 0] = cv2.GC_FGD
    for poly in POLY[key].get("out", []): cv2.fillPoly(m, [np.int32([((a - x) * k, (b - y) * k) for a, b in poly])], cv2.GC_BGD)
    if POLY[key].get("grab", True) and (outer == 0).mean() > .02:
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
        if hi < .5:   # dark cloth to light: soften the shadows, or the folds turn muddy
            hi = np.percentile(inside, 98); g = np.clip(L / hi, 0, 1.15)[..., None]; out = np.clip((c * 1.06) ** (1 + .35 * (1 - g)) * g ** .62, 0, .96)
        else: t = np.clip(s, 0, 1.12)[..., None]; out = c * t ** 1.45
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
    if b.get("unblue"):
        hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV); w = (((hsv[..., 0] > 180) & (hsv[..., 0] < 250)) * .8).astype(np.float32); w = cv2.GaussianBlur(w, (0, 0), 2)[..., None]; im = im * (1 - w) + lum(im)[..., None] * 1.05 * w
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

_st = {}
def sew(im, M, line, accent, cx, cy, h, rot=0, R=99., phi=0., sag=0., soft=.55, lit=1.0):
    """Embroidery on a curved surface. R: radius of the curve (in half logo widths), phi: how far the middle is turned
    away (degrees, + = to the right), sag: how much lower the middle sits than the sides."""
    from stitch import stitch
    x, y, k = M; S = 3; key = (line, accent); st = _st.setdefault(key, stitch(line, accent)); hh, ww = st.shape[:2]; hp = h * k; wp = hp * ww / hh / 2
    cx, cy = (cx - x) * k, (cy - y) * k; r = math.radians(rot); f0 = math.radians(phi)
    q = max(1, hh / (hp * S)); a = cv2.GaussianBlur(np.dstack([st[..., :3] * st[..., 3:], st[..., 3]]), (0, 0), q * .45) if q > 1 else np.dstack([st[..., :3] * st[..., 3:], st[..., 3]])
    yy, xx = np.mgrid[0:H * S, 0:W * S].astype(np.float32) / S; dx, dy = xx - cx, yy - cy; u = (dx * math.cos(r) + dy * math.sin(r)) / wp; v = (-dx * math.sin(r) + dy * math.cos(r)) / wp
    t = np.arcsin(np.clip(u / R + math.sin(f0), -.999, .999)) - f0; vv = v + sag * (t * R) ** 2; uu = t * R * math.cos(f0) ** 0
    A = cv2.remap(a.astype(np.float32), (uu * ww / 2 + ww / 2).astype(np.float32), (vv * ww / 2 + hh / 2).astype(np.float32), cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))
    A = cv2.GaussianBlur(cv2.resize(A, (W, H), interpolation=cv2.INTER_AREA), (0, 0), soft); al = A[..., 3:]
    L = cv2.GaussianBlur(lum(im), (0, 0), 14); ref = L[A[..., 3] > .5].mean(); sh = (np.clip(L / ref, .6, 1.35) ** .7)[..., None] * lit
    drop = lambda dx_, dy_, b: cv2.GaussianBlur(cv2.warpAffine(A[..., 3], np.float32([[1, 0, dx_], [0, 1, dy_]]), (W, H)), (0, 0), b)[..., None]
    out = im * (1 - .20 * drop(0, 0, hp * .022)) * (1 - .48 * drop(1.6, 2.2, 1.6))      # cloth pulled in round the stitches, and their small shadow
    g = np.random.default_rng(5).normal(0, .008, (H, W, 1)).astype(np.float32)
    return np.clip(out * (1 - al) + A[..., :3] * sh + g * al, 0, 1).astype(np.float32)
INKT, WHT, REDT = (40, 44, 48), (243, 241, 234), (203, 80, 54)

HX, LN = 900 / 1240, 900 / 1240   # backs: map, trip name and coordinates
LB = 900 / 1240
def hoodie_men(a, r): return lambda im, M: put(im, M, a, quad(1345, 2035, 985, r, rot=0.6, yaw=.06), warp=4)
def hoodie_women(a, r): return lambda im, M: put(im, M, a, quad(915, 2005, 950, r, rot=-.6, yaw=-.05), warp=4)
def tee_men(a, r): return lambda im, M: put(im, M, a, quad(1090, 1735, 950, r, rot=.4), warp=5, fold=1.1)
def tee_women(a, r): return lambda im, M: put(im, M, a, quad(1115, 1835, 950, r, rot=.8), warp=5, fold=1.1)
def bottle(a, r, h=780, y=2180): return lambda im, M: put(im, M, a, quad(1200, y, h, r), warp=0, fold=.15, cyl=.86, alpha=.95)
def laptop(a, r, h=640):
    def f(im, M):
        im = put(im, M, a, quad(1245, 905, h, r, rot=-15.5), warp=0, fold=.1, shadow=4, gloss=.05)
        return im
    return f

def jobs():
    trips = [t for t in json.load(open(os.path.join(HERE, "build", "topo.json")))["areas"] if not t.endswith("-card")]; J = {}
    for t in trips:
        J[f"hoodie-hex-men-{t}"] = ("hoodie-men", hoodie_men("hex-" + t, HX)); J[f"hoodie-hex-women-{t}"] = ("hoodie-women", hoodie_women("hex-" + t, HX))
        J[f"hoodie-line-men-{t}"] = ("hoodie-men", hoodie_men("line-" + t, LN)); J[f"hoodie-line-women-{t}"] = ("hoodie-women", hoodie_women("line-" + t, LN))
        J[f"tee-hex-men-{t}"] = ("tee-men", tee_men("hex-" + t, HX)); J[f"tee-hex-women-{t}"] = ("tee-women", tee_women("hex-" + t, HX))
        J[f"bottle-{t}"] = ("bottle", bottle("bottle-" + t, LB, 960, 2200)); J[f"stickerdark-{t}"] = ("laptop", laptop("stickerdark-" + t, 960 / 1090)); J[f"stickername-{t}"] = ("laptop", laptop("stickername-" + t, 2, 430)); J[f"sticker-{t}"] = ("laptop", laptop("sticker-" + t, 960 / 1090))
    def trio(t):
        def f(im, M):
            for n, a, h, x, y, r in (("sticker-", 960 / 1090, 440, 1010, 720, -19), ("stickerdark-", 960 / 1090, 440, 1560, 600, -11), ("stickername-", 2, 330, 1390, 1110, -15.5)): im = put(im, M, n + t, quad(x, y, h, a, rot=r), warp=0, fold=.1, shadow=3, gloss=.05)
            return im
        return f
    for t in trips: J["stickerset-" + t] = ("laptop", trio(t))
    lg = 300 / 340; st = dict(thread=True, warp=1, fold=.5, alpha=1, shadow=1)
    J["hoodie-front"] = ("hoodie-front", lambda im, M: put(im, M, "lockup", quad(1372, 2070, 300, 400 / 560), warp=2, fold=.6, alpha=1))
    J["tee-front"] = ("tee-front", lambda im, M: put(im, M, "lockup", quad(1530, 680, 325, 400 / 560, rot=1), warp=2, fold=.6, alpha=1))
    J["tee-profile"] = ("tee-oat", lambda im, M: put(im, M, "profile", quad(1530, 1960, 400, 1060 / 480, rot=.5), warp=6, alpha=.93))
    J["crew-ridge"] = ("crew", lambda im, M: put(im, M, "ridges", quad(1225, 750, 470, 1.8, rot=-1), warp=4, alpha=.95))
    J["quarterzip"] = ("quarterzip", lambda im, M: sew(im, M, INKT, REDT, 1500, 1800, 190, rot=2, R=4, phi=12))
    J["fivepanel-tan"] = ("fivepanel-tan", lambda im, M: sew(im, M, INKT, REDT, 1150, 822, 285, rot=7, R=2.6, phi=-9, sag=.10))
    J["fivepanel-black"] = ("fivepanel-black", lambda im, M: sew(im, M, WHT, REDT, 1150, 822, 285, rot=7, R=2.6, phi=-9, sag=.10, lit=.93))
    for c, l, g in (("tan", INKT, 1), ("black", WHT, .93)): J["fivepanel-close-" + c] = ("closeup-" + c, lambda im, M, l=l, g=g: sew(im, M, l, REDT, 1150, 822, 285, rot=7, R=2.6, phi=-9, sag=.10, lit=g))
    J["trucker"] = ("trucker", lambda im, M: sew(im, M, INKT, REDT, 2560, 1180, 430, rot=-3, R=2.4, phi=0, sag=.06))
    J["beanie-rust"] = ("beanie-rust", lambda im, M: sew(im, M, WHT, INKT, 1190, 2262, 400, R=6, lit=.97))
    J["beanie-black"] = ("beanie-black", lambda im, M: sew(im, M, WHT, REDT, 1190, 2262, 400, R=6, lit=.95))
    J["bottlewide-logo"] = ("bottle-wide", lambda im, M: put(im, M, "bottle-logo", quad(2420, 1680, 760, 400 / 560), warp=0, fold=.1, cyl=.7, alpha=.96))
    # closer looks and other views, so every item has a few pictures
    J["hoodie-front-close"] = ("hoodie-front-close", J["hoodie-front"][1]); J["tee-front-close"] = ("tee-front-close", J["tee-front"][1])
    J["hoodie-plain-men"] = ("hoodie-men", lambda im, M: im); J["hoodie-plain-women"] = ("hoodie-women", lambda im, M: im); J["tee-plain"] = ("tee-men", lambda im, M: im)
    J["tee-hang"] = ("tee-hang", lambda im, M: put(im, M, "lockup", quad(1430, 640, 215, 400 / 560), warp=1, fold=.6, alpha=1))
    J["crew-close"] = ("crew-close", J["crew-ridge"][1]); J["crew-worn"] = ("crew-worn", lambda im, M: put(im, M, "ridges", quad(1190, 1960, 560, 1.8), warp=3, alpha=.95))
    J["quarterzip-close"] = ("quarterzip-close", J["quarterzip"][1]); J["quarterzip-worn"] = ("quarterzip-worn", lambda im, M: sew(im, M, INKT, REDT, 1690, 2110, 215, rot=1, R=5, phi=6))
    J["trucker-close"] = ("trucker-close", J["trucker"][1]); J["trucker-flat"] = ("trucker-flat", lambda im, M: sew(im, M, INKT, REDT, 1225, 690, 330, rot=2, R=2.6, phi=6, sag=.10))
    for c, a in (("rust", INKT), ("black", REDT)):
        J["beanie-close-" + c] = (f"beanie-{c}-close", J["beanie-" + c][1]); J["beanie-held-" + c] = (f"beanie-{c}-held", lambda im, M, a=a: sew(im, M, WHT, a, 1335, 1045, 205, rot=1, R=6, lit=.95))
    J["bottle-close"] = ("bottle-close", bottle("bottle-logo", 400 / 560)); J["bottle-cap"] = ("bottle-cap", bottle("bottle-logo", 400 / 560))
    J["bottlewide-close"] = ("bottle-wide-close", J["bottlewide-logo"][1]); J["bottlewide-cap"] = ("bottle-wide-cap", J["bottlewide-logo"][1])
    flat = lambda a, r, w: (lambda im, M: put(im, M, a, (lambda h: quad(480, 600, h, r, rot=-4))(w / r), warp=0, fold=.05, alpha=1, shadow=7))
    onb = lambda a, r, w: (lambda im, M: put(im, M, a, quad(1200, 2150, w / r, r, rot=-3), warp=0, fold=.1, cyl=.72, alpha=1, shadow=2, gloss=.04))
    for n, r in (("logo", 960 / 1090), ("words", 1240 / 520), ("ridges", 1240 / 520), ("round", 1), ("topo", 960 / 1090)):
        J["st-flat-" + n] = ("paper", flat("st-" + n, r, 840 if r > 2 else 720)); J["st-bottle-" + n] = ("bottle", onb("st-" + n, r, 780 if r > 2 else 610)); J["st-close-" + n] = ("laptop-close", laptop("st-" + n, r, 370 if r > 2 else 620 if r == 1 else 640))
    # each trip item's own design up close (never another item's design: the white map used to stand in for all of them)
    for t in trips:
        J["close-hex-" + t] = ("cloth-black", lambda im, M, t=t: put(im, M, "hex-" + t, quad(480, 600, 1110, HX), warp=0, fold=.8))
        J["close-line-" + t] = ("cloth-black", lambda im, M, t=t: put(im, M, "line-" + t, quad(480, 600, 1110, LN), warp=0, fold=.8))
        J["close-bottle-" + t] = ("bottle-close", bottle("bottle-" + t, LB, 960, 2200))
        for n, r, w in (("sticker", 960 / 1090, 830), ("stickerdark", 960 / 1090, 830), ("stickername", 2, 880)): J[f"close-{n}-{t}"] = ("paper", flat(f"{n}-{t}", r, w))
    J["bottle-logo"] = ("bottle", bottle("bottle-logo", 400 / 560))
    for n, a, h in (("logo", 960 / 1090, 640), ("words", 1240 / 520, 370), ("ridges", 1240 / 520, 370), ("round", 1, 620), ("topo", 960 / 1090, 640)): J["st-" + n] = ("laptop", laptop("st-" + n, a, h))
    def pack(im, M):
        for n, a, h, x, y, t in (("st-words", 1240 / 520, 235, 1020, 560, -20), ("st-logo", 960 / 1090, 360, 1610, 510, -8), ("st-round", 1, 390, 950, 1010, -24), ("st-ridges", 1240 / 520, 225, 1500, 930, -12), ("st-topo", 960 / 1090, 330, 1400, 1235, -18)):
            im = put(im, M, n, quad(x, y, h, a, rot=t), warp=0, fold=.1, shadow=3, gloss=.05)
        return im
    J["st-pack"] = ("laptop", pack)
    J["giftcard"] = ("card", lambda im, M: put(im, M, "giftcard", [(805, 765), (1702, 484), (1882, 1110), (1010, 1385)], warp=0, fold=.05, alpha=1))
    return J

def run(n):
    b, f = jobs()[n]; im, M = load(b); im = f(im, M)
    cv2.imwrite(os.path.join(sys.argv[1], n + ".jpg"), (np.clip(im, 0, 1) * 255).round().astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 82, cv2.IMWRITE_JPEG_PROGRESSIVE, 1, cv2.IMWRITE_JPEG_OPTIMIZE, 1]); return n

if __name__ == "__main__":
    os.makedirs(sys.argv[1], exist_ok=True); J = [n for n in jobs() if len(sys.argv) < 3 or any(n.startswith(a) for a in sys.argv[2:])]
    for b in {jobs()[n][0] for n in J}: crop(b)
    with ProcessPoolExecutor(4) as e: print(len(list(e.map(run, J))), "photos")
    if len(sys.argv) < 3:   # the maps themselves, for the trip buttons and the close-up on each product page
        from PIL import Image
        for a in ("pick-", "map-"):
            for f in sorted(os.listdir(ART)):
                if f.startswith(a): im = Image.open(os.path.join(ART, f)); im.resize((900, 1020) if a == "map-" else (420, 476), Image.LANCZOS).save(os.path.join(sys.argv[1], f[:-4] + ".webp"), quality=86)
