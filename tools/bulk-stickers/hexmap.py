"""A trip's map, in color or white, cut to the hexagon, with our name across it (owner, 2026-12-31).
Used by stickers.py; needs ../merch/build/topo.json (see stickers.py)
The land is colored by height, with soft shading, from the same elevation data as the contour lines."""
import base64, io, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "merch"))
import numpy as np
from PIL import Image
import topo as T
from art import INK, RED, T as MAPS, topo

def land(name, stops):
    """Elevation as a colored, shaded picture, square, covering -520..520 of the map's own units."""
    grab = {}; real = T.gaussian_filter
    def keep(g, s): r = real(g, s); grab.setdefault("g", r); return r
    T.gaussian_filter = keep; T.build(name, T.AREAS[name]); T.gaussian_filter = real
    g = T.nzoom(grab["g"], 3, order=1); lo, hi = np.percentile(g, 1), np.percentile(g, 99.5)
    t = np.clip((g - lo) / (hi - lo), 0, 1); rgb = lambda h: [int(h[i:i + 2], 16) for i in (1, 3, 5)]
    c = np.stack([np.interp(t, [s[0] for s in stops], [rgb(s[1])[i] for s in stops]) for i in range(3)], -1)
    dy, dx = np.gradient(real(g, 4)); sh = 1 + np.clip((dx + dy) / np.percentile(np.hypot(dx, dy), 97), -1, 1) * .10   # light from the top left
    b = io.BytesIO(); Image.fromarray(np.clip(c * sh[..., None], 0, 255).astype("uint8")).save(b, "PNG")
    return "data:image/png;base64," + base64.b64encode(b.getvalue()).decode()

ALPS = [(0, "#a9c08a"), (.3, "#c6d3a0"), (.52, "#e6dfb9"), (.72, "#e3cdb0"), (.88, "#dcd6cf"), (1, "#f4f2ee")]   # meadow, pasture, scree, rock, snow

COAST = [(0, "#efe3bd"), (.1, "#e3dfb0"), (.3, "#c9d5a0"), (.6, "#a9c08a"), (1, "#8fac78")]   # sand, fields, wooded hills
VOLCANO = [(0, "#b3c088"), (.18, "#d3cf98"), (.34, "#dfc8a0"), (.48, "#d2b9a0"), (.58, "#d9d5d0"), (.7, "#eef3f5"), (1, "#ffffff")]   # grassland, dry slopes, rock, then ice from approx. 5,100 m
STOPS = {"chimborazo": VOLCANO, "vajolet": ALPS, "via-alpina": ALPS, "fishermens": COAST}

NAME = open(os.path.join(HERE, "name-block.svg")).read().split(">", 1)[1].rsplit("</svg>", 1)[0]   # CONTOUR, a bar, EXPEDITIONS: Oswald Bold, outlined, 1000 x 441

def hexagon(area="vajolet", route=True, color=True, h=1087, name_w=.84):
    """h: height of the map in 1/300 in; the black edge and the white cut edge are outside it."""
    k = h / 1000; n = 866 * name_w / 1000; hx = "0,-500 433,-250 433,250 0,500 -433,250 -433,-250"
    m = topo(area, 1000, fill="none", line="#6d6250" if color else "#8a9196", thin=1.5, bold=3.2, route=route, route_w=10, accent=RED).replace("#17181a", "#f6f1e4" if color else "#fff")   # a light edge beside the route
    sea = MAPS["areas"][area].get("sea")   # the ocean: blue with fine blue lines in color, only pale grey lines on white
    if sea: m = re.sub(r'(<path clip-path="url\(#\w+\)" d="M-500 [^"]*" stroke=")[^"]*', r"\1" + ("#86aebb" if color else "#bcc3c7"), m)
    back = f'<image href="{land(area, STOPS[area])}" x="-520" y="-520" width="1040" height="1040" preserveAspectRatio="none"/>' + (f'<path d="{sea}" fill="#a9ccd6" fill-rule="evenodd"/>' if sea else "") if color else ""   # without color: grey lines on white
    return round(966 * k), round(1104 * k), (f'<g transform="scale({k:.4f})"><polygon points="{hx}" fill="#fff" stroke="#fff" stroke-width="86" stroke-linejoin="round"/>'
        f'<clipPath id="hx"><polygon points="{hx}"/></clipPath><g clip-path="url(#hx)">{back}{m}</g>'
        f'<polygon points="{hx}" fill="none" stroke="{INK}" stroke-width="30" stroke-linejoin="round"/>'
        f'<g fill="{INK}" transform="translate({-500 * n:.1f} {-220.5 * n:.1f}) scale({n:.4f})">{NAME}</g></g>')
