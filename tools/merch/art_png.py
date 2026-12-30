"""Writes every print as a transparent PNG (build/art/*.png), ready for photos.py. Run topo.py first."""
import json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import art
from art import INK, RED, WHITE, BONE, topo, logo_print, logo_stitch, ridges, profile, T
OUT = os.path.join(art.HERE, "build", "art"); os.makedirs(OUT, exist_ok=True)
A = {}
for k in list(T["areas"]):
    A["hex-" + k] = (900, 1020, topo(k, 1000, thin=2.4, bold=5.5))
    A["line-" + k] = (900, 1040, topo(k, 980, fill="none", line=WHITE, border=WHITE, thin=2.6, bold=6))
    A["bottle-" + k] = (900, 1040, topo(k, 980, fill="none", line=WHITE, border=WHITE, thin=3, bold=6.5, accent=WHITE if False else "#e4694e", route_w=14))
    name = {"via-alpina": "Via Alpina", "vajolet": "Vajolet Towers", "triglav": "Triglav", "huayhuash": "Huayhuash", "chimborazo": "Chimborazo", "cotopaxi": "Cotopaxi", "picos": "Picos de Europa", "fishermens": "Fishermen's Trail", "balkans": "Durmitor", "multisport": "Sella Group", "morocco": "Taghazout"}[k]
    A["sticker-" + k] = (960, 1090, f'<g stroke-linejoin="round"><polygon points="{art.HEX}" fill="#fff" stroke="#fff" stroke-width="76"/></g>' + topo(k, 1000, thin=2.6, bold=6)
        + f'<polygon points="{art.HEX}" fill="none" stroke="{INK}" stroke-width="16" stroke-linejoin="round"/>')
    a = T["areas"][k]; keep = {**a, "lines": [x for x in a["lines"] if round(x[0] / a["step"]) % 5 == 0] if k not in ("fishermens", "morocco", "balkans", "multisport") else a["lines"][::2]}
    T["areas"]["_"] = keep; A["swatch-" + k] = (900, 1020, topo("_", 1000, bold=13, thin=13, route_w=34, border=INK)); del T["areas"]["_"]
A["logo"] = (300, 340, logo_print(330))
A["stitch-white"] = (300, 340, logo_stitch(320, WHITE))
A["stitch-ink"] = (300, 340, logo_stitch(320, INK))
A["stitch-ink-bone"] = (300, 340, logo_stitch(320, INK, fill="#f3eee2"))
A["patch"] = (340, 380, f'<rect x="-165" y="-165" width="330" height="330" rx="10" fill="#17181a"/><rect x="-153" y="-153" width="306" height="306" rx="6" fill="none" stroke="#4a4d50" stroke-width="2.5" stroke-dasharray="9 6"/>' + logo_stitch(240, WHITE))
A["ridges"] = (1200, 667, ridges(-590, 590, -190, 300, 7, 40, BONE, RED, w=3, bold=8, every=3, red=3))
p, _ = profile(1000, 330, INK, RED)
A["profile"] = (1060, 480, f'<g transform="translate(0 -210)">{p}</g>' + art.text("SWISS VIA ALPINA", 0, 185, 44, INK, 11) + art.text("LAUTERBRUNNEN TO KANDERSTEG", 0, 225, 21, "#4a535b", 5, 400))
via = topo("via-alpina", 1500, line="#8a9196", thin=1.5, bold=3, route_w=6).replace("<clipPath", "<clipPath")
A["giftcard"] = (1200, 780, f'<rect x="-600" y="-390" width="1200" height="780" fill="#fff"/><g transform="translate(400 -60)">{via}</g><defs><linearGradient id="fd"><stop offset="0" stop-color="#fff"/><stop offset=".72" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient></defs><rect x="-600" y="-390" width="560" height="780" fill="url(#fd)"/><g transform="translate(-430 -205)">{logo_print(190)}</g>'
    + art.text("CONTOUR EXPEDITIONS", -520, 180, 34, INK, 4, 500, "start") + art.text("GIFT CARD", -520, 290, 92, RED, 3, 500, "start"))
jobs = []
for n, (w, h, s) in A.items():
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="{-w/2} {-h/2} {w} {h}">{s}</svg>'
    jobs.append(dict(n=n, w=w, h=h, svg=svg))
json.dump(jobs, open(os.path.join(OUT, "jobs.json"), "w"))
if len(sys.argv) > 1: jobs = [j for j in jobs if j["n"].startswith(tuple(sys.argv[1:]))]; json.dump(jobs, open(os.path.join(OUT, "jobs.json"), "w"))
js = """const {chromium}=require('playwright'),fs=require('fs');(async()=>{const o=process.argv[2],J=JSON.parse(fs.readFileSync(o+'/jobs.json'));const b=await chromium.launch();
const p=await b.newPage({deviceScaleFactor:1.5});for(const j of J){await p.setViewportSize({width:j.w,height:j.h});
await p.setContent('<meta charset=utf-8><link rel=stylesheet href="https://fonts.googleapis.com/css2?family=Oswald:wght@400;500&display=swap"><style>*{margin:0}svg{display:block}</style>'+j.svg);
if(j.svg.includes('<text'))await p.evaluate(()=>document.fonts.ready);await p.screenshot({path:o+'/'+j.n+'.png',omitBackground:!j.n.startsWith('giftcard')})}await b.close()})()"""
open("/tmp/artpng.js", "w").write(js)
subprocess.run(["node", "/tmp/artpng.js", OUT], check=True)
print(len(jobs), "prints")
