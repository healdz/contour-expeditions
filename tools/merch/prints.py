"""Print files at the size Printful prints them, one PNG per print area (tools/merch/prints/). Run topo.py first.
  python3 prints.py [name ...]     name beginnings, to redo a few"""
import json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import art
from art import INK, RED, WHITE, BONE, topo, logo_print, logo_stitch, ridges
from art_png import A as ART, CAP, words
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "prints"); os.makedirs(OUT, exist_ok=True)
A = {}   # name: (width in, height in, pixels per inch, drawing in units of 1/100 in, from the middle)
def put(s, x, y, k): return f'<g transform="translate({x} {y}) scale({k:.4f})">{s}</g>'
def tx(t, y, size, col, ls, w): return art.text(t, 0, y, size, col, ls, w).replace("<text", '<text xml:space="preserve"')
def trip(k, fill, line, col, accent=RED, thin=2.6, bold=6, route_w=12, border=None):   # map, name and coordinates; 1240 high, 900 wide, from the middle
    n, c = CAP[k]; return f'<g transform="translate(0 -110)">{topo(k, 980, fill=fill, line=line, accent=accent, border=border, thin=thin, bold=bold, route_w=route_w)}</g>' + tx(n.upper(), 497, 66, col, 7, 500) + tx(c, 560, 38, col, 5, 400)
def lockup(col): return f'<g transform="translate(0 -95)">{logo_print(330)}</g>' + words(330, col, 0, 100)   # 520 high, 330 wide
SOFT = "#e4694e"
CHEST_DOWN = {"a": 150, "c": 150}   # how far down the chest logo sits, in 1/100 in, 175 on T-shirts and the women's hoodie (owner, 2026-12-31: it sat too high)
for w, h, n in ((12, 12, "a"), (12, 16, "b"), (14, 14, "c"), (10, 12, "d")):   # left chest, on each front print area
    A["chest-" + n] = (w, h, 100, put(lockup(WHITE), min(w * 50 - 175, 350), -h * 50 + 235 + CHEST_DOWN.get(n, 175), .84))
for k in CAP:
    A["back-hex-" + k] = (12, 16, 120, put(trip(k, "#fff", INK, WHITE), 0, -60, 1.12)); A["back-line-" + k] = (12, 16, 120, put(trip(k, "none", WHITE, WHITE, RED, border=WHITE), 0, -60, 1.12))
    A["back-linec-" + k] = (12, 16, 120, put(trip(k, "none", WHITE, WHITE, SOFT, border=WHITE), 0, -60, 1.12))   # grey, green and navy: a lighter red, so the route stands out
    A["back-hexink-" + k] = (12, 16, 120, put(trip(k, "#fff", INK, INK, border=INK), 0, -60, 1.12)); A["back-lineink-" + k] = (12, 16, 120, put(trip(k, "none", INK, INK, RED, border=INK), 0, -60, 1.12))   # dark ink for light grey fabric
    two = lambda W, H, col, s, f, line, acc: put(trip(k, f, line, col, acc, 3.4, 7.5, 15, line), -W * 25, 0, s) + put(lockup(col), W * 25, 0, s * 1.9)
    A["back-hexw-" + k] = (10, 12, 120, put(trip(k, "#fff", INK, WHITE), 0, -20, .92))
    A["bottle-" + k] = (8.523, 5.273, 220, two(8.523, 5.273, WHITE, .335, "none", WHITE, SOFT))
    A["mug-" + k] = (8, 2.4, 300, two(8, 2.4, INK, .186, "#fff", INK, RED))
A["chest-d-ink"] = (10, 12, 100, put(lockup(INK), min(10 * 50 - 175, 350), -12 * 50 + 235 + 175, .84))
A["bottle-logo"] = (8.523, 5.273, 220, put(lockup(WHITE), 0, 0, .72)); A["mug-logo"] = (8, 2.4, 300, put(lockup(INK), -200, 0, .4) + put(lockup(INK), 200, 0, .4))
A["straw-logo"] = (11.34, 6.97, 200, put(lockup(INK), 0, 0, .95))
A["back-ridges"] = (12, 16, 120, put(ridges(-590, 590, -190, 300, 7, 40, BONE, SOFT, w=4.5, bold=11, every=3, red=3), 0, -170, 1))
A["front-ridges"] = (12, 16, 120, put(ridges(-590, 590, -190, 300, 7, 40, BONE, SOFT, w=4.5, bold=11, every=3, red=3), 0, -330, 1))
A["front-profile"] = (12, 16, 120, put(ART["profile"][2], 0, -350, 1.08))
A["front-profile-light"] = (12, 16, 120, put(ART["profile-light"][2], 0, -350, 1.08))
for n, (w, h, s) in ART.items():   # stickers, on a square the size Printful sells
    if n.startswith(("st-", "sticker")): d = 5.5 if n.startswith(("sticker-", "stickerdark-")) else 4; A[n] = (d, d, 300, put(s, 0, 0, d * 98 / max(w, h)))   # the map stickers are 5.5 in high, so the words can be read
def st(h):   # a white edge around the black outline, so the hexagon shows on black fabric too
    return put(f'<polygon points="{art.HEX}" fill="#FFFFFF"/>', 0, 0, h / 1000) + logo_stitch(h * .88, "#000000", "#CC3333", "#FFFFFF")   # Printful's own thread colours
A["stitch-trucker"] = (5.5, 2, 300, st(185)); A["stitch-fivepanel"] = (4, 1.75, 300, st(160)); A["stitch-beanie"] = (5, 1.75, 300, st(155)); A["stitch-chest"] = (4, 4, 300, st(260))
for n, dy, f, k in (("a1", 90, "hex", 1.12), ("a2", 140, "hex", 1.12), ("a3", 190, "hex", 1.05)): A["test-back-" + n] = (12, 16, 120, put(trip("via-alpina", "#fff", INK, WHITE), 0, -60 + dy, k))
for n, y, k in (("w1", 60, .85), ("w2", 125, .8)): A["test-back-" + n] = (10, 12, 120, put(trip("via-alpina", "#fff", INK, WHITE), 0, y, k))
A["test-ink"] = (12, 16, 120, put(trip("via-alpina", "#fff", INK, INK, border=INK), 0, 60, 1.05))
if __name__ == "__main__":
    jobs = [dict(n=n, W=round(w * d), H=round(h * d), w=w * 100, h=h * 100, svg=s) for n, (w, h, d, s) in A.items() if len(sys.argv) < 2 or n.startswith(tuple(sys.argv[1:]))]
    json.dump(jobs, open("/tmp/prints.json", "w"))
    open("/tmp/prints.js", "w").write("""const {chromium}=require('playwright'),fs=require('fs');(async()=>{const J=JSON.parse(fs.readFileSync('/tmp/prints.json'));const b=await chromium.launch();const p=await b.newPage();
for(const j of J){await p.setViewportSize({width:j.W,height:j.H});await p.setContent('<meta charset=utf-8><link rel=stylesheet href="https://fonts.googleapis.com/css2?family=Oswald:wght@400;500&display=swap"><style>*{margin:0}svg{display:block}</style>'+`<svg xmlns="http://www.w3.org/2000/svg" width="${j.W}" height="${j.H}" viewBox="${-j.w/2} ${-j.h/2} ${j.w} ${j.h}">${j.svg}</svg>`);
await p.evaluate(()=>document.fonts.ready);await p.screenshot({path:process.argv[2]+'/'+j.n+'.png',omitBackground:true})}await b.close()})()""")
    subprocess.run(["node", "/tmp/prints.js", OUT], check=True); print(len(jobs), "print files")
