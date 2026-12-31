"""Writes every print as a transparent PNG (build/art/*.png), ready for photos.py. Run topo.py first."""
import json, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import art
from art import INK, RED, WHITE, BONE, topo, logo_print, ridges, profile, T
OUT = os.path.join(art.HERE, "build", "art"); os.makedirs(OUT, exist_ok=True)
A = {}
# the words printed under the map on every back: trip name and the middle of the map
CAP = {"via-alpina": ("Swiss Via Alpina", "46.55° N   7.79° E"), "vajolet": ("Vajolet Towers", "46.45° N   11.66° E"), "triglav": ("Triglav", "46.33° N   13.83° E"), "huayhuash": ("Huayhuash", "10.31° S   76.92° W"),
       "chimborazo": ("Chimborazo", "1.47° S   78.82° W"), "cotopaxi": ("Cotopaxi", "0.68° S   78.44° W"), "picos": ("Anillo de Picos", "43.21° N   4.95° W"), "fishermens": ("Fishermen's Trail", "37.58° N   8.79° W"),
       "balkans": ("Balkans Bikepacking", "43.13° N   18.42° E"), "multisport": ("Dolomites Multisport", "46.52° N   11.82° E"), "morocco": ("Moroccan Surf Safari", "30.65° N   9.77° W")}
NAME = re.search(r"<svg[^>]*>(.*)</svg>", open(os.path.join(art.HERE, "..", "..", "assets", "img", "logo-name.svg")).read(), re.S)[1]
def words(w, col, x=0, y=0):
    """The words Contour Expeditions in the logo's own lettering, w wide, centred on x, top at y."""
    k = w / 366; return f'<g transform="translate({x - w / 2} {y}) scale({k:.4f}) translate(-255 -52)">{re.sub("#[0-9a-fA-F]{6}", col, NAME)}</g>'
def under(s, k, col=WHITE):
    n, c = CAP[k]; return f'<g transform="translate(0 -110)">{s}</g>' + art.text(n.upper(), 0, 497, 66, col, 7, 500).replace("<text", '<text xml:space="preserve"') + art.text(c, 0, 560, 38, col, 5, 400).replace("<text", '<text xml:space="preserve"')
COUNTRY = dict.fromkeys(CAP, "") | {"via-alpina": "Switzerland", "vajolet": "Italy", "triglav": "Slovenia", "huayhuash": "Peru", "chimborazo": "Ecuador", "cotopaxi": "Ecuador", "picos": "Spain", "fishermens": "Portugal", "balkans": "Bosnia and Montenegro", "multisport": "Italy", "morocco": "Morocco"}
def tag(k, m, bg, col):
    """A map sticker: the hexagon, and below it the trip's name, country, coordinates and our name (owner, 2026-12-31). The sticker's edge follows the top of the hexagon and runs straight down."""
    n, c = CAP[k]; sp = lambda t: t.replace("<text", '<text xml:space="preserve"'); size = min(104, round(104 * 15.5 / len(n)))
    return (f'<g transform="translate(0 -215)"><path d="M0 -500L433 -250V880H-433V-250Z" fill="{bg}" stroke="{bg}" stroke-width="90" stroke-linejoin="round"/>' + m + f'<polygon points="{art.HEX}" fill="none" stroke="{col}" stroke-width="16" stroke-linejoin="round"/>'
        + art.text(n.upper(), 0, 622, size, col, 5, 500) + art.text(COUNTRY[k].upper(), 0, 690, 50, col, 8, 400) + sp(art.text(c, 0, 752, 46, col, 5, 400)) + words(270, col, 0, 790) + '</g>')
for k in CAP:
    A["hex-" + k] = (900, 1240, under(topo(k, 1000, thin=2.4, bold=5.5), k)); A["pick-" + k] = (900, 1020, topo(k, 990, thin=3, bold=7.5, route_w=17, border=INK)); A["map-" + k] = (900, 1020, topo(k, 990, thin=2.4, bold=5.5, border=INK))
    A["line-" + k] = (900, 1240, under(topo(k, 980, fill="none", line=WHITE, border=WHITE, thin=2.6, bold=6), k))
    A["bottle-" + k] = (900, 1240, under(topo(k, 980, fill="none", line=WHITE, border=WHITE, thin=3, bold=6.5, accent="#e4694e", route_w=14), k))
    A["sticker-" + k] = (1040, 1520, tag(k, topo(k, 1000, thin=2.6, bold=6), "#fff", INK)); A["stickerdark-" + k] = (1040, 1520, tag(k, topo(k, 1000, fill="none", line=WHITE, thin=2.6, bold=6, accent="#e4694e"), "#17181a", WHITE))
    n, c = CAP[k]; lines = topo(k, 1500, line="#5b6166", thin=2.2, bold=4.2, route_w=9)
    A["stickername-" + k] = (1240, 620, f'<rect x="-610" y="-300" width="1220" height="600" rx="70" fill="#fff"/><clipPath id="r{k}"><rect x="-585" y="-275" width="1170" height="550" rx="48"/></clipPath><g clip-path="url(#r{k})"><rect x="-600" y="-300" width="1200" height="600" fill="#f4f1ea"/>{lines}<rect x="-600" y="85" width="1200" height="220" fill="{INK}"/></g>'
        + art.text(n.upper(), 0, 178, 78, WHITE, 8) + art.text(c, 0, 236, 40, WHITE, 6, 400).replace("<text", '<text xml:space="preserve"'))
A["logo"] = (300, 340, logo_print(330))
A["lockup"] = (400, 560, f'<g transform="translate(0 -95)">{logo_print(330)}</g>' + words(330, WHITE, 0, 100))
A["bottle-logo"] = A["lockup"]
# stickers that aren't about one trip
def cut(shape, pad=38, bg="#fff"): return f'<g fill="{bg}" stroke="{bg}" stroke-width="{pad * 2}" stroke-linejoin="round">{shape}</g>'
H5 = f'<g transform="scale(.93)"><polygon points="{art.HEX}"/></g>'
A["st-logo"] = (960, 1090, cut(H5) + logo_print(900))
A["st-words"] = (1240, 520, f'<rect x="-610" y="-250" width="1220" height="500" rx="80" fill="#fff"/><rect x="-582" y="-222" width="1164" height="444" rx="58" fill="{INK}"/><g transform="translate(-375 0)">{logo_print(330)}</g>' + words(640, WHITE, 165, -110))
A["st-ridges"] = (1240, 520, f'<rect x="-610" y="-250" width="1220" height="500" rx="250" fill="#fff"/><clipPath id="sr"><rect x="-584" y="-224" width="1168" height="448" rx="224"/></clipPath><g clip-path="url(#sr)"><rect x="-600" y="-250" width="1200" height="500" fill="#33483d"/>{ridges(-620, 620, -150, 210, 9, 38, BONE, "#e8745a", w=4, bold=10, every=3, red=3)}</g>')
sun = f'<circle r="500" fill="#fff"/><clipPath id="sc"><circle r="352"/></clipPath><circle r="472" fill="{INK}"/><g clip-path="url(#sc)"><rect x="-400" y="-400" width="800" height="800" fill="#f0e7d6"/><circle cx="70" cy="-95" r="120" fill="{RED}"/><path transform="translate(-420 -60) scale({840/34:.4f} {250/13:.4f})" d="M0 9{art.RIDGE}V60H0Z" fill="#f0e7d6"/>{ridges(-420, 420, -60, 250, 10, 46, INK, None, w=5, bold=12, every=3)}</g><circle r="352" fill="none" stroke="{BONE}" stroke-width="10"/>'
A["st-round"] = (1040, 1040, sun + f'<path id="ca" d="M-392 0A392 392 0 0 1 392 0" fill="none"/><path id="cb" d="M-440 0A440 440 0 0 0 440 0" fill="none"/><g font-family="Oswald" font-weight="500" fill="{WHITE}" text-anchor="middle"><text font-size="68" letter-spacing="13"><textPath href="#ca" startOffset="50%">CONTOUR EXPEDITIONS</textPath></text><text font-size="40" letter-spacing="5"><textPath href="#cb" startOffset="50%">WE PLAN THE ROUTE, YOU MAKE THE MEMORIES</textPath></text></g>')
A["st-topo"] = (960, 1090, cut(H5) + f'<g transform="scale(.93)">{topo("chimborazo", 1000, route=False, fill="#33483d", line=BONE, thin=3.4, bold=8)}</g>' + f'<g transform="translate(0 0)">{logo_print(300)}</g>')
A["ridges"] = (1200, 667, ridges(-590, 590, -190, 300, 7, 40, BONE, RED, w=3, bold=8, every=3, red=3))
p, _ = profile(1000, 330, INK, RED)
pl, _ = profile(1000, 330, WHITE, "#e4694e")
A["profile-light"] = (1060, 480, f'<g transform="translate(0 -210)">{pl}</g>' + art.text("SWISS VIA ALPINA", 0, 185, 44, WHITE, 11) + art.text("LAUTERBRUNNEN TO KANDERSTEG", 0, 225, 21, "#d5d9dc", 5, 400))   # for dark shirts
A["profile"] = (1060, 480, f'<g transform="translate(0 -210)">{p}</g>' + art.text("SWISS VIA ALPINA", 0, 185, 44, INK, 11) + art.text("LAUTERBRUNNEN TO KANDERSTEG", 0, 225, 21, "#4a535b", 5, 400))
via = topo("via-alpina", 1500, line="#8a9196", thin=1.5, bold=3, route_w=6).replace("<clipPath", "<clipPath")
A["giftcard"] = (1200, 780, f'<rect x="-600" y="-390" width="1200" height="780" fill="#fff"/><g transform="translate(400 -60)">{via}</g><defs><linearGradient id="fd"><stop offset="0" stop-color="#fff"/><stop offset=".72" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient></defs><rect x="-600" y="-390" width="560" height="780" fill="url(#fd)"/><g transform="translate(-430 -205)">{logo_print(190)}</g>'
    + art.text("CONTOUR EXPEDITIONS", -520, 180, 34, INK, 4, 500, "start") + art.text("GIFT CARD", -520, 290, 92, RED, 3, 500, "start"))
if __name__ == "__main__":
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
