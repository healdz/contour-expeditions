"""A trip's map, in color or white, cut to the hexagon, with our name across it (owner, 2026-12-31).
Used by stickers.py; needs ../merch/build/topo.json (see stickers.py)
The land is colored by height, with soft shading, from the same elevation data as the contour lines."""
import base64, io, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "merch"))
import numpy as np
from PIL import Image
import topo as T
from art import INK, RED, T as MAPS, text, topo
from art_png import CAP, COUNTRY, NAME as LOGO_NAME

# maps only these stickers use. Via Alpina: zoomed out and moved north, so the route sits below our name (owner, 2026-12-31). lakes: their heights in m
T.AREAS["via-alpina-wide"] = dict(route="route.json", c=(46.682, 7.771), half=27.4, z=12, step=200, sigma=2.2)
T.AREAS["chimborazo-real"] = T.AREAS["chimborazo"]
T.AREAS["vajolet-real"] = T.AREAS["vajolet"]
T.AREAS["via-alpina-real"] = T.AREAS["via-alpina"]
T.AREAS["fishermens-real"] = T.AREAS["fishermens"] | dict(step=50)   # a line every 50 m: with 20 m the hills fill in when printed
REAL = {"chimborazo-real", "vajolet-real", "via-alpina-real", "fishermens-real"}   # lines straight from the elevation data, not smoothed (owner, 2026-12-31). The other maps blur the data by approx. 75 m so the lines flow
LAKES = {"via-alpina-wide": (557, 560)}   # Lake Thun, Lake Brienz

def heights(name, done={}):
    """The elevation grid of a map; also draws the maps that only these stickers use."""
    if name in done: return done[name]
    grab = {}; real = T.gaussian_filter
    def keep(g, s): out = real(g, s); grab.setdefault("g", out); grab.setdefault("raw", g); return out
    T.gaussian_filter = keep; area = T.build(name, T.AREAS[name]); T.gaussian_filter = real
    if name in REAL:
        g = grab["raw"]; g = grab["g"] = np.where(grab["g"] < 6, np.minimum(g, 5), g) if area.get("sea") else g; ax = np.linspace(-520, 520, g.shape[0]); st = area["step"]; cs = T.plt.contour(ax, ax, g, np.arange(g.min() // st * st, g.max() + st, st))
        area["lines"] = [[int(l), d] for l, segs in zip(cs.levels, cs.allsegs) if (d := "".join("M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in q) for q in segs if np.hypot(*np.diff(q, axis=0).T).sum() > 14))]; T.plt.close()
    if name in LAKES:   # lakes are perfectly flat in the elevation data
        flat = np.any([np.abs(grab["raw"] - h) < .2 for h in LAKES[name]], 0); lab, _ = T.label(flat); n = np.bincount(lab.ravel()); n[0] = 0
        ax = np.linspace(-520, 520, flat.shape[0]); cs = T.plt.contourf(ax, ax, real(np.isin(lab, np.where(n > 1000)[0]).astype(float), .8), [.5, 2])
        area["sea"] = "".join(("M" if c == 1 else "L") + f"{x:.1f} {y:.1f}" for segs, kinds in zip(cs.allsegs, cs.allkinds) for q, t in zip(segs, kinds) for (x, y), c in zip(q, t) if c in (1, 2)); T.plt.close()
    MAPS["areas"].setdefault(name, area); done[name] = grab["g"]; return grab["g"]

def land(name, stops):
    """Elevation as a colored, shaded picture, square, covering -520..520 of the map's own units."""
    real = T.gaussian_filter
    g = T.nzoom(heights(name), 3, order=1); lo, hi = np.percentile(g, 1), np.percentile(g, 99.5)
    t = np.clip((g - lo) / (hi - lo), 0, 1); rgb = lambda h: [int(h[i:i + 2], 16) for i in (1, 3, 5)]
    c = np.stack([np.interp(t, [s[0] for s in stops], [rgb(s[1])[i] for s in stops]) for i in range(3)], -1)
    dy, dx = np.gradient(real(g, 4)); sh = 1 + np.clip((dx + dy) / np.percentile(np.hypot(dx, dy), 97), -1, 1) * .10   # light from the top left
    b = io.BytesIO(); Image.fromarray(np.clip(c * sh[..., None], 0, 255).astype("uint8")).save(b, "PNG")
    return "data:image/png;base64," + base64.b64encode(b.getvalue()).decode()

ALPS = [(0, "#a9c08a"), (.3, "#c6d3a0"), (.52, "#e6dfb9"), (.72, "#e3cdb0"), (.88, "#dcd6cf"), (1, "#f4f2ee")]   # meadow, pasture, scree, rock, snow

COAST = [(0, "#efe3bd"), (.1, "#e3dfb0"), (.3, "#c9d5a0"), (.6, "#a9c08a"), (1, "#8fac78")]   # sand, fields, wooded hills
VOLCANO = [(0, "#b3c088"), (.18, "#d3cf98"), (.34, "#dfc8a0"), (.48, "#d2b9a0"), (.58, "#d9d5d0"), (.7, "#eef3f5"), (1, "#ffffff")]   # grassland, dry slopes, rock, then ice from approx. 5,100 m
STOPS = {"vajolet-real": ALPS, "chimborazo": VOLCANO, "chimborazo-real": VOLCANO, "vajolet": ALPS, "via-alpina-wide": ALPS, "fishermens": COAST}

NAME = open(os.path.join(HERE, "name-block.svg")).read().split(">", 1)[1].rsplit("</svg>", 1)[0]   # CONTOUR, a bar, EXPEDITIONS: Oswald Bold, outlined, 1000 x 441

def hexagon(area="vajolet", route=True, color=True, bar=None, h=1087, name_w=.84):
    """color: True, False (grey lines on white) or "black" (light lines on black, white name and edge).
    bar: color of the bar between the words, if not the same as the words.
    h: height of the map in 1/300 in; the black edge and the white cut edge are outside it."""
    black = color == "black"; color = color is True; paper, ink = (INK, "#fff") if black else ("#fff", INK); heights(area); k = h / 1000; n = 866 * name_w / 1000; hx = "0,-500 433,-250 433,250 0,500 -433,250 -433,-250"
    m = topo(area, 1000, fill="none", line="#6d6250" if color else "#a3abaf" if black else "#8a9196", thin=1.5, bold=3.2, route=route, route_w=8 if area in LAKES else 10, accent=RED).replace("#17181a", "#f6f1e4" if color else paper)   # a light edge beside the route
    sea = MAPS["areas"][area].get("sea")   # the ocean: blue with fine blue lines in color, only pale grey lines on white
    if sea: m = re.sub(r'(<path clip-path="url\(#\w+\)" d="M-500 [^"]*" stroke=")[^"]*', r"\1" + ("#86aebb" if color else "#5d666b" if black else "#bcc3c7"), m)
    back = f'<image href="{land(area, STOPS[area])}" x="-520" y="-520" width="1040" height="1040" preserveAspectRatio="none"/>' + (f'<path d="{sea}" fill="#a9ccd6" fill-rule="evenodd"/>' if sea else "") if color else ""   # without color: grey lines on white
    return round(966 * k), round(1104 * k), (f'<g transform="scale({k:.4f})"><polygon points="{hx}" fill="{paper}" stroke="{paper}" stroke-width="86" stroke-linejoin="round"/>'
        f'<clipPath id="hx"><polygon points="{hx}"/></clipPath><g clip-path="url(#hx)">{back}{m}</g>'
        f'<polygon points="{hx}" fill="none" stroke="{ink}" stroke-width="30" stroke-linejoin="round"/>'
        f'<g fill="{ink}" transform="translate({-500 * n:.1f} {-220.5 * n:.1f}) scale({n:.4f})">{NAME.replace('<rect ', f'<rect fill="{bar or ink}" ')}</g></g>')

def badge(area, black=True, stacked=False):
    """With the trek's route, 3.1 in wide: our name above the hexagon; the trip's name, country and coordinates below it (owner, 2026-12-31).
    black: white on black, or black on white. stacked: CONTOUR over EXPEDITIONS, lettered as in our logo, instead of one line."""
    heights(area); trip = area.removesuffix("-real"); n, c = CAP[trip]; W = 980; top = -850 if stacked else -720; bottom = 840; H = bottom - top; k = 1500 / 1560; hx = "0,-500 433,-250 433,250 0,500 -433,250 -433,-250"
    paper, ink = (INK, "#fff") if black else ("#fff", INK); t = lambda *a: text(*a).replace("<text", '<text xml:space="preserve"')
    m = topo(area, 1000, fill="none", line="#dfe3e5" if black else "#5b6166", thin=1.7, bold=3.8, route=True, route_w=12, accent="#e4694e" if black else RED)
    m = re.sub(r'(<path clip-path="url\(#\w+\)" d="M-500 [^"]*" stroke=")[^"]*', r"\1" + ("#7d878c" if black else "#a3abaf"), m).replace("#17181a", paper)   # the ocean lines are greyer than the land
    name = f'<g transform="translate(-290 -770) scale({580 / 366:.4f}) translate(-255 -52)">{re.sub('fill="[^"]*"', 'fill="#fff"', LOGO_NAME) if black else LOGO_NAME}</g>' if stacked else t("CONTOUR EXPEDITIONS", 0, -565, 78, ink, 6, 600)
    return round(W * k), round(H * k), (f'<g transform="scale({k:.4f}) translate(0 {-(top + bottom) / 2})"><rect x="{-W / 2}" y="{top}" width="{W}" height="{H}" rx="70" fill="{paper}"/>{name}{m}'
        + f'<polygon points="{hx}" fill="none" stroke="{ink}" stroke-width="18" stroke-linejoin="round"/>'
        + t(n.upper().replace("'", "’"), 0, 640, min(112, round(112 * 15.5 / len(n))), ink, 5, 500) + t(COUNTRY[trip].upper(), 0, 712, 54, ink, 8, 400) + t(c, 0, 778, 50, ink, 5, 400) + "</g>")
