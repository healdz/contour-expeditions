"""Draws every product in the merchandise proposal. python3 mockups.py OUT_DIR  ->  one SVG per product, plus render list."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from art import *; from art import T
from garments import *
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
BLACK, OAT, FOREST, RUST, SLATE = "#17181a", "#e7e0d1", "#33483d", "#b5512f", "#5b646a"
BG = "#e4e6e6"
def at(x, y, s): return f'<g transform="translate({x} {y})">{s}</g>'
def two(a, b, w=1640, h=790): return (w, h, at(10, 10, a) + at(830, 10, b))
def one(a, w=820, h=940): return (w, h, at(10, 10, a))
CHEST = (482, 300)
P = {}
def back_caption(name, l2, col, y): return text(name, 400, y, 20, col, 5, 500) + text(l2, 400, y + 22, 11.5, col, 2.4, 400)
def topo_back(area, name, l2, y=482, h=292, cap=True, **k):
    return at(400, y, topo(area, h, **k)) + (back_caption(name, l2, "#ffffff", y + h/2 + 32) if cap else "")

VA = ("Via Alpina", "46.55° N · 7.79° E")
P["01-hoodie-topo-black"] = two(hoodie(BLACK, art=at(496, 312, logo_print(72))), hoodie(BLACK, True, topo_back("via-alpina", *VA, y=420)))
P["02-tee-topo-black"] = two(tee(BLACK, art=at(496, 250, logo_print(72))), tee(BLACK, True, topo_back("cotopaxi", "Cotopaxi", "5,897 m · 0.68° S · 78.44° W", y=326)))
P["03-hoodie-line-black"] = two(hoodie(BLACK, art=at(496, 312, logo_stitch(72, "#fff"))), hoodie(BLACK, True, topo_back("huayhuash", "Huayhuash", "10.27° S · 76.91° W", y=420, fill="none", line="#fff", border="#fff", bold=4.6, thin=1.8)))
W = lambda **k: tee(OAT, women=True, **k)
P["04-tee-women-oat"] = two(W(art=at(482, 244, logo_stitch(62, INK))), W(back=True, art=at(400, 312, topo("chimborazo", 270, fill="none", border=INK)) + text("Chimborazo", 400, 484, 19, INK, 5) + text("6,263 m · 1.47° S · 78.82° W", 400, 505, 11, INK, 2.2, 400)))
clip = uid()
rid = f'<clipPath id="{clip}"><path d="M268 240H532V640H268Z"/></clipPath><g clip-path="url(#{clip})">{ridges(262, 538, 318, 96, 10, 15, OAT, "#d8694f", w=1.5, bold=3.6, red=3)}</g>'
P["05-crew-ridgeline-forest"] = two(crew(FOREST, art=rid), crew(FOREST, True, at(400, 200, logo_stitch(58, OAT, "#d8694f"))))
P["06-quarterzip-slate"] = two(crew(SLATE, art=at(498, 304, logo_stitch(68, "#fff", "#f08a70")), zipc="#d9dcde"), crew("#22262a", art=at(498, 304, logo_stitch(68, "#fff")), zipc=RED))
pr, nights = profile(262, 100, INK, RED)
prof = at(400, 300, pr) + text("Lauterbrunnen", 269, 424, 11, INK, 1.4, 400, "start") + text("Kandersteg", 531, 424, 11, INK, 1.4, 400, "end") + text("Via Alpina", 400, 462, 25, INK, 7) + text("4 days · 39 km · +3,350 m", 400, 485, 12.5, INK, 2.6, 400)
P["07-tee-profile-oat"] = two(tee(OAT, art=prof), tee(OAT, True, at(400, 178, logo_stitch(52, INK))))
P["08-tee-women-black"] = two(W(art="").replace(OAT, BLACK) if 0 else tee(BLACK, women=True, art=at(482, 244, logo_print(66))), tee(BLACK, True, women=True, art=topo_back("vajolet", "Vajolet Towers", "46.45° N · 11.66° E", y=312, h=272)))
hat = lambda s, x=0: at(x, 0, s)
P["09-five-panel-tan"] = (1640, 560, at(10, 10, five_panel(TAN, at(400, 232, logo_stitch(116, INK, RED)))) + at(830, 10, five_panel(TAN, at(400, 232, logo_stitch(116, INK, RED, "#f4f0e6")), cord="#33483d")))
P["10-five-panel-black"] = (820, 560, at(10, 10, five_panel(BLACK, at(400, 232, logo_stitch(116, "#fff", RED)))))
P["11-truckers"] = (1640, 560, at(10, 10, trucker("#ece7db", FOREST, FOREST, at(400, 222, logo_stitch(132, "#33483d", RED)))) + at(830, 10, trucker(BLACK, BLACK, BLACK, at(400, 222, logo_stitch(132, "#fff", RED)))))
P["12-beanies"] = (1640, 560, at(10, 10, beanie(BLACK, at(400, 420, logo_stitch(108, "#fff", RED)))) + at(830, 10, beanie("#a44c33", at(400, 420, logo_stitch(108, "#fff", "#1f2326")))))
def strip(area, col, acc, k=1.0):
    a = T["areas"][area]; return f'<g transform="translate(200 560) scale({k})" fill="none" stroke="{col}" stroke-linejoin="round">' + "".join(f'<path d="{d}" stroke-width="{4 if round(l/a["step"])%5==0 else 1.6}"/>' for l, d in a["lines"]) + "</g>"
def bcut(area, col, y0=440, y1=880):
    c = uid(); return f'<clipPath id="{c}"><rect x="96" y="{y0}" width="208" height="{y1-y0}"/></clipPath><g clip-path="url(#{c})">{at(0, 100, strip(area, col, RED, .72))}</g>'
P["13-bottles"] = (1240, 940, at(10, 10, bottle(BLACK, bcut("huayhuash", "#fff") + at(200, 330, logo_stitch(112, "#fff")))) + at(420, 10, bottle("#f3f3f0", at(200, 330, logo_print(112)) + bcut("cotopaxi", INK), "#1b1c1e")) + at(830, 10, bottle(FOREST, at(200, 400, topo("chimborazo", 200, fill="none", line=OAT, border=OAT, bold=6, thin=2.6)) + text("Contour", 200, 560, 25, OAT, 6) + text("Expeditions", 200, 586, 15, OAT, 5.2, 400), "#1b1c1e")))
def stk(s, x, y, r=0): return f'<g transform="translate({x} {y}) rotate({r})" filter="url(#stk)">{s}</g>'
def stick_topo(area, name, h=270):
    k = h/1000
    return f'<g transform="scale({k*1.085})"><polygon points="{HEX}" fill="#fff"/></g>' + topo(area, h, border=INK, bold=5.5, thin=2.3) + f'<rect x="{-len(name)*6.6-14}" y="{h*.30}" width="{len(name)*13.2+28}" height="32" fill="#1f2326"/>' + text(name, 1, h*.30+23, 19, "#fff", 2.4)
sk = f'<defs><filter id="stk" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="0" dy="4" stdDeviation="5" flood-opacity=".28"/></filter></defs>'
big = f'<g transform="scale(.3255)"><polygon points="{HEX}" fill="#fff"/></g>' + logo_print(284)
sk += stk(big, 215, 200, -4)
for i, (a, n) in enumerate([("via-alpina", "Via Alpina"), ("vajolet", "Vajolet"), ("triglav", "Triglav"), ("huayhuash", "Huayhuash"), ("chimborazo", "Chimborazo"), ("cotopaxi", "Cotopaxi")]):
    x, y, r = [(530, 200, 3), (840, 200, -2), (1150, 200, 4), (215, 540, 3), (530, 540, -3), (840, 540, 2)][i]; sk += stk(stick_topo(a, n), x, y, r)
wide = '<rect x="-160" y="-62" width="320" height="124" rx="62" fill="#fff"/><rect x="-152" y="-54" width="304" height="108" rx="54" fill="#33483d"/>'
c = uid(); wide += f'<clipPath id="{c}"><rect x="-152" y="-54" width="304" height="108" rx="54"/></clipPath><g clip-path="url(#{c})">{ridges(-170, 170, -30, 44, 9, 9, "#ebe5d8", "#e8745a", w=1, bold=2.6, red=3)}</g>'
sk += stk(wide, 1185, 560, -5)
P["14-stickers"] = (1370, 740, sk)
def card(bg, ink, area, amount, acc=RED):
    c = uid(); a = T["areas"][area]
    lines = f'<g transform="translate(610 215) scale(.62)" fill="none" stroke="{ink}" stroke-linejoin="round" opacity=".55">' + "".join(f'<path d="{d}" stroke-width="{4.6 if round(l/a["step"])%5==0 else 1.8}"/>' for l, d in a["lines"]) + "</g>"
    rt = f'<g transform="translate(610 215) scale(.62)" fill="none" stroke="{acc}" stroke-width="11" stroke-linecap="round" stroke-linejoin="round">' + "".join(f'<path d="{d}"/>' for d in a["route"]) + "</g>"
    fade = uid()
    return (f'<clipPath id="{c}"><rect width="780" height="470" rx="26"/></clipPath><linearGradient id="{fade}"><stop offset=".38" stop-color="{bg}"/><stop offset=".72" stop-color="{bg}" stop-opacity="0"/></linearGradient><g filter="url(#stk)"><rect width="780" height="470" rx="26" fill="{bg}"/></g><g clip-path="url(#{c})">{lines}{rt}<rect width="780" height="470" fill="url(#{fade})"/></g>'
            + at(96, 100, logo_print(100) if bg == "#ffffff" else logo_stitch(100, ink, acc)) + text("Gift Card", 44, 350, 58, ink, 2, 600, "start") + text("Good for any Contour trip or shop item", 46, 390, 19, ink, .2, 400, "start", "Inter") + text(amount, 46, 430, 24, acc, 1, 500, "start"))
P["15-gift-cards"] = (1680, 540, f'<defs><filter id="stk" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="0" dy="6" stdDeviation="9" flood-opacity=".28"/></filter></defs>' + at(40, 32, card("#ffffff", INK, "vajolet", "$250")) + at(860, 32, card("#17181a", "#ffffff", "triglav", "$500", "#e2694f")))
six = "".join(at(300 + (i % 3) * 560, 300 + (i // 3) * 640, topo(a, 500) + text(n, 0, 296, 32, "#fff", 6) + text(l, 0, 326, 17, "#fff", 2, 400)) for i, (a, n, l) in enumerate([("via-alpina", "Via Alpina", "Switzerland"), ("vajolet", "Vajolet Towers", "Dolomites, Italy"), ("triglav", "Triglav", "Julian Alps, Slovenia"), ("huayhuash", "Huayhuash", "Peru"), ("chimborazo", "Chimborazo", "Ecuador"), ("cotopaxi", "Cotopaxi", "Ecuador")]))
P["00-topo-set"] = (1720, 1300, f'<rect width="1720" height="1300" fill="#17181a"/>' + six)
if __name__ == "__main__":
    for k, (w, h, s) in P.items():
        s = s.replace(">Via Alpina<", ">VIA ALPINA<")
        import re
        s = re.sub(r'(<text[^>]*font-family="Oswald"[^>]*>)([^<]*)', lambda m: m[1] + (m[2].upper() if not re.search(r"\d (days|km|m)\b", m[2]) else m[2]), s)
        open(f"{OUT}/{k}.html", "w").write(f'<!doctype html><meta charset=utf-8><link href="https://fonts.googleapis.com/css2?family=Oswald:wght@400;500;600&family=Inter:wght@400;500" rel="stylesheet"><body style="margin:0;background:{BG}"><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" style="display:block">{s}</svg>')
    json.dump({k: [w, h] for k, (w, h, _) in P.items()}, open(f"{OUT}/sizes.json", "w"))
