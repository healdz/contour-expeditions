"""Business cards: print-ready PDFs and preview pictures. cards.py CONTACT.json OUT
CONTACT.json (name, title, phone, email, web, place) is kept in the private project folder, not here.
US size, 3.5 x 2 in. Two PDFs per side: MOO's bleed (3.66 x 2.16) and the usual 1/8 in bleed (3.75 x 2.25).
Units below are 1/1000 inch, with 0,0 in the middle of the card. Needs tools/merch/build/topo.json and Oswald.ttf in FONTS."""
import json, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "merch"))
import art
from art import INK, RED, WHITE, T
FONTS = os.environ.get("FONTS", "/tmp/fonts")
C = json.load(open(sys.argv[1])); OUT = sys.argv[2]; os.makedirs(OUT, exist_ok=True)
NAME = re.search(r"<svg[^>]*>(.*)</svg>", open(os.path.join(HERE, "..", "..", "assets", "img", "logo-name.svg")).read(), re.S)[1]
W, H = 3750, 2250   # drawn to the larger bleed; the smaller one crops it
MAPS = {"via-alpina": ("Swiss Via Alpina", "46.55° N   7.79° E"), "vajolet": ("Vajolet Towers", "46.45° N   11.66° E"), "huayhuash": ("Huayhuash", "10.27° S   76.91° W"),
        "chimborazo": ("Chimborazo", "1.47° S   78.82° W"), "triglav": ("Triglav", "46.33° N   13.83° E"), "picos": ("Anillo de Picos", "43.21° N   4.95° W")}

# the four traced routes need more country around them than the merchandise maps have
WIDE = {"via-alpina": 160, "vajolet": 100, "triglav": 150, "picos": 180}
F = os.path.join(HERE, "maps.json")
if not os.path.exists(F):
    import topo
    json.dump({k: topo.build(k, dict(topo.AREAS[k], wide=2.75, z=12, step=s, sigma=2.2)) for k, s in WIDE.items()}, open(F, "w"))
AREAS = {**T["areas"], **json.load(open(F))}

def words(w, x, y, dark=False):
    """The logo's lettering, w wide, top left at x, y"""
    s = re.sub("#[0-9a-fA-F]{6}", WHITE, NAME) if dark else NAME
    return f'<g transform="translate({x} {y}) scale({w / 366:.4f}) translate(-255 -52)">{s}</g>'
def at(x, y, s): return f'<g transform="translate({x} {y})">{s}</g>'
def t(s, x, y, pt, fill=INK, ls=0, w=400, anchor="start", font="Inter"):
    return f'<text xml:space="preserve" x="{x}" y="{y}" font-family="{font}" font-size="{pt / 72 * 1000:.1f}" font-weight="{w}" letter-spacing="{ls}" fill="{fill}" text-anchor="{anchor}">{s}</text>'
def bg(c): return f'<rect x="{-W/2}" y="{-H/2}" width="{W}" height="{H}" fill="{c}"/>'
def contact(x, y, anchor="start", gap=165, col=INK):
    return "".join(t(C[k], x, y + i * gap, 8, col, 1, 400, anchor) for i, k in enumerate(("phone", "email", "web")))
def who(x, y, anchor="start"):
    return t(C["name"].upper(), x, y, 13.5, INK, 14, 500, anchor, "Oswald") + t(C["title"], x, y + 165, 8, RED, 4, 500, anchor)

def map_full(area, k=3.75, dy=0, line="#7f888e", thin=1.75, bold=2.9, route=True):
    """A trip's real contour lines across the whole card, with our route in red."""
    a = AREAS[area]; dx = 0
    p = "".join(f'<path d="{d}" stroke-width="{bold if round(l / a["step"]) % 5 == 0 else thin}"/>' for l, d in a["lines"])
    r = "".join(f'<path d="{d}"/>' for d in a["route"] if route)
    dots = "".join(f'<circle cx="{x}" cy="{y}" r="8" fill="{INK}" stroke="#e4694e" stroke-width="4"/>' for x, y in a["ends"] if route)
    return (f'<g transform="scale({k}) translate({dx} {dy})" fill="none" stroke-linejoin="round" stroke-linecap="round"><g stroke="{line}">{p}</g>'
            f'<g stroke="{INK}" stroke-width="17">{r}</g><g stroke="#e4694e" stroke-width="6.5">{r}</g>{dots}</g>')
def back_map(k):
    n, c = MAPS[k]
    band = '<defs><linearGradient id="g" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#1f2326" stop-opacity="0"/><stop offset=".62" stop-color="#1f2326"/></linearGradient></defs>' + f'<rect x="{-W/2}" y="330" width="{W}" height="{H/2-330}" fill="url(#g)"/>'
    return bg(INK) + map_full(k, dy=-62 if k in WIDE else -20) + band + t(n.upper(), -1500, 795, 10.5, WHITE, 30, 500, "start", "Oswald") + t(c, 1500, 795, 7, "#d5dadd", 12, 400, "end")

def ridges(y, amp, n, gap, col, red, w, bold):
    return art.ridges(-W / 2 - 60, W / 2 + 60, y, amp, n, gap, col, RED, w=w, bold=bold, every=3, red=red)

def red_line(y, amp, w):
    """One ridgeline from the logo, edge to edge, with a dark edge so the map lines don't touch it"""
    d = f'<path transform="translate({-W/2-60} {y}) scale({(W+120)/34:.4f} {amp/13:.4f})" d="M0 9{art.RIDGE}" fill="none" stroke-linejoin="round" vector-effect="non-scaling-stroke" '
    return d + f'stroke="{INK}" stroke-width="{w * 3}"/>' + d + f'stroke="{RED}" stroke-width="{w}"/>'
def lines(y):
    return t(f'{C["phone"]}   |   {C["email"]}', 0, y, 8, INK, 1, 400, "middle") + t(C["web"], 0, y + 170, 8, INK, 1, 400, "middle")
SIDES = {
 "A front": bg(WHITE) + at(-1160, -330, art.logo_print(760)) + words(1130, -640, -555) + who(-1490, 480) + contact(1490, 480, "end"),
 **{f"A back - {MAPS[k][0]}": back_map(k) for k in MAPS},
 "B front": bg(WHITE) + ridges(330, 560, 9, 105, "#a3abb0", 3, .55, 1.3) + words(900, -1490, -810) + who(-1490, -100) + contact(1490, -735, "end"),
 "B back": bg(INK) + at(0, -190, art.logo_print(900)) + words(900, -450, 380, True),
 # centered, the owner's pick (2026-12-30). Three white sides and two black ones; the owner is choosing the white side
 "C front": bg(WHITE) + at(0, -430, art.logo_print(620)) + who(0, 180, "middle") + lines(590),
 "C front - name beside logo": bg(WHITE) + at(-552, -420, art.logo_print(560)) + words(1000, -191, -592) + who(0, 180, "middle") + lines(590),
 "C front - name under logo": bg(WHITE) + at(0, -610, art.logo_print(440)) + words(640, -320, -345) + t(C["name"].upper(), 0, 235, 11.5, INK, 14, 500, "middle", "Oswald") + t(C["title"], 0, 390, 8, RED, 4, 500, "middle") + lines(625),
 "C back": bg(INK) + map_full("huayhuash", line="#4d555a", route=False) + words(1700, -850, -380, True) + t(C["tagline"], 0, 470, 8.5, WHITE, 3, 400, "middle"),
 "C back - red ridgeline": bg(INK) + map_full("huayhuash", line="#4d555a", route=False) + words(1600, -800, -690, True) + red_line(265, 330, 2.8) + t(C["tagline"], 0, 790, 8.5, WHITE, 3, 400, "middle"),
}
jobs = [dict(n=n, svg=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="VB" width="100%" height="100%">{s}</svg>') for n, s in SIDES.items()]
json.dump(jobs, open("/tmp/cards.json", "w"))
js = """const {chromium}=require('playwright'),fs=require('fs');(async()=>{const o=process.argv[2],F=process.argv[3],J=JSON.parse(fs.readFileSync('/tmp/cards.json'));
const f=fs.readFileSync(F+'/Oswald.ttf').toString('base64');const b=await chromium.launch(),p=await b.newPage({deviceScaleFactor:4});
const html=(s,w,h)=>'<meta charset=utf-8><style>@font-face{font-family:Oswald;font-weight:200 700;src:url(data:font/ttf;base64,'+f+')}@page{size:'+w+'in '+h+'in;margin:0}*{margin:0}svg{display:block;width:'+w+'in;height:'+h+'in;overflow:hidden}</style>'+s.replace('VB',[-w*500,-h*500,w*1000,h*1000].join(' '));
for(const j of J){for(const [d,w,h] of [['Print files for MOO',3.66,2.16],['Print files for other printers',3.75,2.25]]){fs.mkdirSync(o+'/'+d,{recursive:true});
await p.setContent(html(j.svg,w,h));await p.evaluate(()=>document.fonts.ready);await p.pdf({path:o+'/'+d+'/'+j.n+'.pdf',width:w+'in',height:h+'in',printBackground:true,pageRanges:'1'})}
fs.mkdirSync(o+'/Preview pictures',{recursive:true});await p.setViewportSize({width:336,height:192});await p.setContent(html(j.svg,3.5,2));await p.evaluate(()=>document.fonts.ready);await p.screenshot({path:o+'/Preview pictures/'+j.n+'.png'})}
await b.close()})()"""
open("/tmp/cards.js", "w").write(js); subprocess.run(["node", "/tmp/cards.js", OUT, FONTS], check=True); print(len(jobs), "sides")
