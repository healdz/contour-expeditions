"""Logo marks and topography artwork as SVG snippets (all centred on 0,0; 1000 units = hexagon height)."""
import json, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
T = json.load(open(os.path.join(HERE, "build", "topo.json")))
HEX = " ".join(f"{x:.1f},{y:.1f}" for x, y in T["hex"])
INK, RED, GREEN, BONE, TAN, WHITE = "#1f2326", "#c8553d", "#3e5c4d", "#ebe5d8", "#c3a67f", "#ffffff"
RIDGE = "c3-2.5 5.5-5.5 8-7 1.6 1 2.6 2.4 3.8 3.2 2.2-3.7 4.2-7.2 6.7-9.2 2.6 2.3 4.6 5 6.6 7.3 1.2-.9 2.3-1.6 3.4-1.9 1.7 1.4 3.4 3 5.5 4.6"
LOGO = re.sub(r"^<svg[^>]*>|</svg>\s*$", "", open(os.path.join(HERE, "..", "..", "assets", "img", "favicon.svg")).read())
_n = [0]
def uid():
    _n[0] += 1; return f"u{_n[0]}"

def logo_print(h):
    """The full logo, exactly as on the website, on its own white hexagon. For printing."""
    c = uid(); k = h / 33.6
    return f'<g transform="scale({k:.4f}) translate(-20 -20)"><path d="M20 3.2 34.6 11.6v16.8L20 36.8 5.4 28.4V11.6z" fill="#fff"/>{LOGO.replace("url(#c)", f"url(#{c})").replace(chr(34)+"c"+chr(34), chr(34)+c+chr(34))}</g>'

def logo_stitch(h, line, accent=RED, fill="none"):
    """Embroidery version: outline and the three bold ridgelines only. The logo's thin grey lines are too fine to stitch."""
    c = uid(); k = h / 33.6
    return (f'<g transform="scale({k:.4f}) translate(-20 -20)" fill="none" stroke="{line}" stroke-linecap="round" stroke-linejoin="round">'
            f'<clipPath id="{c}"><path d="M20 3.2 34.6 11.6v16.8L20 36.8 5.4 28.4V11.6z"/></clipPath><path d="M20 3.2 34.6 11.6v16.8L20 36.8 5.4 28.4V11.6z" fill="{fill}" stroke="none"/>'
            f'<g clip-path="url(#{c})" stroke-width="1.15"><path d="M3 23.5{RIDGE}"/><path d="M3 30.1{RIDGE}" stroke="{accent}" stroke-width="1.35"/><path d="M3 36.7{RIDGE}"/></g>'
            f'<path d="M20 3.2 34.6 11.6v16.8L20 36.8 5.4 28.4V11.6z" stroke-width="1.9"/></g>')

SEA, SEA_LINE = "#bfd0d8", "#8aa5b1"
def topo(area, h, fill="#fff", line=INK, accent=RED, border=None, thin=1.9, bold=5, route=True, route_w=11, every=5):
    a = T["areas"][area]; c = uid(); k = h / 1000
    p = "".join(f'<path d="{d}" stroke-width="{bold if round(l / a["step"]) % every == 0 else thin}"/>' for l, d in a["lines"])
    r = ""
    if route and a["route"]:
        halo = f'<g stroke="{fill if fill != "none" else "#17181a"}" stroke-width="{route_w * 2.3}">' + "".join(f'<path d="{d}"/>' for d in a["route"]) + "</g>"
        r = halo + f'<g stroke="{accent}" stroke-width="{route_w}">' + "".join(f'<path d="{d}"/>' for d in a["route"]) + "</g>"
        r += "".join(f'<circle cx="{x}" cy="{y}" r="{route_w*1.25}" fill="{fill if fill != "none" else "#17181a"}" stroke="{accent}" stroke-width="{route_w*.75}"/>' for x, y in a["ends"])
    w = ""
    if a.get("sea"):   # the ocean: blue-grey with fine lines, or only the lines on one-colour prints
        rows = "".join(f"M-500 {y}H500" for y in range(-494, 500, 13))
        tint = f'<path d="{a["sea"]}" fill="{SEA}" fill-rule="evenodd" stroke="none"/>' if fill != "none" else ""
        w = (f'<clipPath id="{c}s"><path d="{a["sea"]}" clip-rule="evenodd"/></clipPath>{tint}'
             f'<path clip-path="url(#{c}s)" d="{rows}" stroke="{SEA_LINE if fill != "none" else line}" stroke-width="{2 if fill != "none" else 2.4}"/>')
    b = f'<polygon points="{HEX}" fill="none" stroke="{border}" stroke-width="26" stroke-linejoin="miter"/>' if border else ""
    return (f'<g transform="scale({k:.5f})" stroke-linejoin="round" stroke-linecap="round" fill="none"><clipPath id="{c}"><polygon points="{HEX}"/></clipPath>'
            f'<polygon points="{HEX}" fill="{fill}" stroke="none"/><g clip-path="url(#{c})" stroke="{line}">{w}{p}{r}</g>{b}</g>')

def text(s, x, y, size, fill, ls=2, w=500, anchor="middle", font="Oswald"):
    return f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" font-weight="{w}" letter-spacing="{ls}" fill="{fill}" text-anchor="{anchor}">{s}</text>'

def ridges(x0, x1, y, amp, n, gap, col, accent=None, w=2.2, bold=5, every=3, red=None):
    """The logo's ridgeline, stretched wide and stacked."""
    k = (x1 - x0) / 34; o = ""
    for i in range(n):
        b = i % every == 0
        c, sw = (accent, bold * 1.15) if (red is not None and i == red) else (col, bold if b else w)
        o += f'<path transform="translate({x0} {y + i * gap}) scale({k:.4f} {amp / 13.0:.4f})" d="M0 9{RIDGE}" fill="none" stroke="{c}" stroke-width="{sw}" vector-effect="non-scaling-stroke" stroke-linejoin="round" stroke-linecap="round"/>'
    return o

def profile(w, h, col, accent):
    """The real elevation profile of the 4-day Via Alpina, from the traced route."""
    import math
    d = json.load(open(os.path.join(HERE, "..", "trip-sheets", "route.json"))); pts = []; s = 0; prev = None; nights = []
    for day in d:
        for la, lo, e in day["coords"]:
            if prev: s += math.hypot((la - prev[0]) * 111.2, (lo - prev[1]) * 111.2 * math.cos(math.radians(la)))
            prev = (la, lo); pts.append((s, e))
        nights.append(s)
    lo_, hi = 700, max(e for _, e in pts)
    q = []; last = -1
    for x, e in pts:
        if x - last > s / 260: q.append((x / s * w - w / 2, h - (e - lo_) / (hi - lo_) * h)); last = x
    path = "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in q); c = uid()
    o = f'<clipPath id="{c}"><path d="{path}L{w/2} {h+4}L{-w/2} {h+4}Z"/></clipPath><g clip-path="url(#{c})">'
    o += "".join(f'<path d="{path}" transform="translate(0 {i * h / 9:.1f})" fill="none" stroke="{col}" stroke-width="{2.4 if i % 3 == 0 else 1}" stroke-linejoin="round"/>' for i in range(1, 10)) + "</g>"
    o += f'<path d="{path}" fill="none" stroke="{accent}" stroke-width="4.5" stroke-linejoin="round" stroke-linecap="round"/>'
    return o, [n / s * w - w / 2 for n in nights]
