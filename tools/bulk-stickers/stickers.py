"""The stickers printed in bulk for guest packs, events and handouts (not the made-to-order ones in the shop).
  mkdir -p ../merch/build; python3 ../merch/topo.py   (once; makes the map lines)
  python3 stickers.py OUT               one print PDF and one transparent PNG (600 per inch) per sticker, and a preview picture
Everything is drawn in 1/300 in, from the middle. The white edge is the cut line; printers add their own bleed in the same white."""
import json, math, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "merch"))
import art
from art import INK
from art import logo_print
from art_png import A   # the shop's stickers
from hexmap import RED, badge, hexagon
NAME = re.search(r"<svg[^>]*>(.*)</svg>", open(os.path.join(HERE, "..", "..", "assets", "img", "logo-name.svg")).read(), re.S)[1]

def logo_name():
    """The logo with the name to its right, a little closer together than in our logo file so the name is larger, cut along its own outline."""
    g = 36; k = 1128 / (575.5 - g); e = 72   # e: twice the white edge, 0.12 in
    hx = '<path d="M111 35.5 176.2 73V148L111 185.5 45.8 148V73Z"/>'
    return 1200, 390, (f'<g transform="scale({k:.4f}) translate({-(45.8 + 621.3 - g) / 2} -110.5)"><g fill="#fff" stroke="#fff" stroke-width="{e / k:.2f}" stroke-linejoin="round">{hx}<rect x="111" y="52" width="{510 - g}" height="117"/></g>'
        f'<g transform="translate(111 110.5)">{logo_print(150)}</g><g transform="translate({-g} 0)">{NAME}</g></g>')

def logo_over_name():
    """The hexagon logo with the name below it, cut along its outline. 3 in high."""
    h, e = 600, 72   # hexagon height; twice the white edge, 0.12 in
    w = h * 29.2 / 33.6; W = w; H = W * 126 / 366; gap = 44; top = -(h + gap + H) / 2; cy = top + h / 2; y = top + h + gap
    pts = " ".join(f"{x * w / 2:.1f},{cy + t * h / 2:.1f}" for x, t in ((0, -1), (1, -.5), (1, .5), (0, 1), (-1, .5), (-1, -.5)))
    cut = f'<g fill="#fff" stroke="#fff" stroke-width="{e}" stroke-linejoin="round"><polygon points="{pts}"/><rect x="{-W / 2}" y="{y:.1f}" width="{W}" height="{H:.1f}"/><rect x="{-w / 2:.1f}" y="{cy:.1f}" width="{w:.1f}" height="{h / 2 + gap:.1f}"/></g>'
    name = f'<g transform="translate({-W / 2} {y:.1f}) scale({W / 366:.4f}) translate(-255 -52)">{NAME}</g>'
    return round(W + e + 4), round(h + gap + H + e + 4), cut + f'<g transform="translate(0 {cy:.1f})">{logo_print(h)}</g>' + name

def shop(name, w, h, inches, dy=0):
    """A sticker from the shop. w, h: its own size there; dy: moves it to the middle; inches: the longest side when printed."""
    k = inches * 300 / max(w, h); return round(w * k), round(h * k), f'<g transform="scale({k:.5f}) translate(0 {dy})">{A[name][2]}</g>'

S = {"1 Logo, name to the right": logo_name(), "2 Black rectangle": shop("st-words", 1220, 500, 4), "3 Logo, name below": logo_over_name(),
     "4 Vajolet Towers, white map": shop("sticker-vajolet", 956, 1472, 5.5, 25),   # 5.5 in high as in the shop, so the words can be read
     "4 Vajolet Towers, black map": shop("stickerdark-vajolet", 956, 1472, 5.5, 25), "4 Vajolet Towers, rectangle": shop("stickername-vajolet", 1220, 600, 4),
     "5 Vajolet hexagon, map only": hexagon("vajolet", False), "5 Vajolet hexagon, with route": hexagon("vajolet", True),
     "5 Vajolet hexagon, white, map only": hexagon("vajolet", False, False), "5 Vajolet hexagon, white, with route": hexagon("vajolet", True, False),
     "6 Fishermen's hexagon, color": hexagon("fishermens"), "6 Fishermen's hexagon, white": hexagon("fishermens", color=False),
     "7 Via Alpina hexagon, color, map only": hexagon("via-alpina-wide", False), "7 Via Alpina hexagon, color, with route": hexagon("via-alpina-wide"),
     "7 Via Alpina hexagon, white, map only": hexagon("via-alpina-wide", False, False), "7 Via Alpina hexagon, white, with route": hexagon("via-alpina-wide", True, False),
     **{f"8 Chimborazo hexagon, {n}, {c}": hexagon(a, False, v) for a, n in (("chimborazo", "smoothed lines"), ("chimborazo-real", "real lines"))
        for c, v in (("color", True), ("black on white", False), ("white on black", "black"))},
     "9 Vajolet hexagon, orange bar, smoothed lines": hexagon("vajolet", False, bar=RED), "9 Vajolet hexagon, orange bar, real lines": hexagon("vajolet-real", False, bar=RED),
     "10 Vajolet hexagon, color, real lines": hexagon("vajolet-real", False),
     **{f"11 Black badge, {n}": badge(a) for n, a in (("Fishermen's Trail", "fishermens-real"), ("Via Alpina", "via-alpina-real"), ("Vajolet Towers", "vajolet-real"))},
     **{f"12 {n}, {c}, {l}": badge(a, c == "black", l == "stacked name") for n, a in (("Vajolet Towers", "vajolet-real"), ("Fishermen's Trail", "fishermens-real"), ("Via Alpina", "via-alpina-real"))
        for c in ("black", "white") for l in ("name on one line", "stacked name") if (c, l) != ("black", "name on one line")}}   # 5 in high;   # 4 in high
# The five the owner picked to order (2026-12-31); copies of their print files are in print-files/Final five (print these)/
FINAL = ["1 Logo, name to the right", "2 Black rectangle", "3 Logo, name below", "8 Chimborazo hexagon, real lines, white on black", "10 Vajolet hexagon, color, real lines"]

if __name__ == "__main__":
    out = os.path.abspath(sys.argv[1]); os.makedirs(out, exist_ok=True); n = [0]
    def svg(w, h, s, css=""):
        n[0] += 1; s = re.sub(r'id="([\w]+)"', rf'id="\1_{n[0]}"', s); s = re.sub(r"url\(#(\w+)\)", rf"url(#\1_{n[0]})", s)   # every drawing on the preview needs its own ids
        return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{-w / 2} {-h / 2} {w} {h}" style="{css}">{s}</svg>'
    font = '<meta charset=utf-8><link rel=stylesheet href="https://fonts.googleapis.com/css2?family=Oswald:wght@400;500&family=Inter:wght@400;600&display=swap"><style>*{margin:0;box-sizing:border-box}svg{display:block}@page{margin:0}</style>'
    jobs = [dict(n=k, w=w / 300, h=h / 300, html=font + svg(w, h, s, f"width:{w / 300}in;height:{h / 300}in")) for k, (w, h, s) in S.items()]
    sh = "filter:drop-shadow(0 2px 3px rgba(0,0,0,.35));"
    cap = lambda t, d: f'<p style="font:500 24px Oswald;letter-spacing:1px;margin-top:26px">{t}</p><p style="font:400 17px Inter;margin-top:6px;opacity:.8">{d}</p>'
    px = 125   # pixels per printed inch: all of them at the same scale
    def fig(k, t): w, h, _ = S[k]; return f'<div style="display:flex;flex-direction:column;align-items:center;text-align:center">{svg(*S[k], f"width:{w / 300 * px:.0f}px;" + sh)}{cap(t, f"{w / 300:.1f} x {h / 300:.1f} in")}</div>'
    k = list(S); row = "display:flex;justify-content:space-evenly;align-items:flex-end;padding:0 30px"
    html = font + f'''<body style="width:1500px;height:1620px;color:{INK};background:#d5d9da"><div style="height:600px;{row};padding-bottom:60px">{fig(k[0], "1: LOGO, NAME TO THE RIGHT")}{fig(k[1], "2: BLACK, AS IN THE SHOP")}{fig(k[2], "3: LOGO, NAME BELOW")}</div>
<div style="height:1020px;background:#e4e6e4;padding-top:50px"><p style="font:500 30px Oswald;letter-spacing:1px;text-align:center">4: VAJOLET TOWERS, THREE VERSIONS FROM THE SHOP</p><div style="{row};padding-top:40px">{fig(k[3], "A: WHITE MAP")}{fig(k[4], "B: BLACK MAP")}{fig(k[5], "C: RECTANGLE")}</div></div></body>'''
    px = 170; hexes = font + f'''<body style="width:1500px;height:1860px;color:{INK};background:#d5d9da"><div style="{row};padding-top:70px">{fig(k[8], "C: WHITE, MAP ONLY")}{fig(k[9], "D: WHITE, WITH THE TREK'S ROUTE")}</div><div style="{row};padding-top:90px">{fig(k[6], "A: COLOR, MAP ONLY")}{fig(k[7], "B: COLOR, WITH THE TREK'S ROUTE")}</div></body>'''
    fish = font + f'''<body style="width:1500px;height:930px;color:{INK};background:#d5d9da"><div style="{row};padding-top:70px">{fig(k[10], "FISHERMEN'S TRAIL, COLOR")}{fig(k[11], "FISHERMEN'S TRAIL, WHITE")}</div></body>'''
    alps = font + f'''<body style="width:1500px;height:1760px;color:{INK};background:#d5d9da"><div style="{row};padding-top:60px">{fig(k[12], "A: COLOR, MAP ONLY")}{fig(k[13], "B: COLOR, WITH THE ROUTE")}</div><div style="{row};padding-top:70px">{fig(k[14], "C: BLACK AND WHITE, MAP ONLY")}{fig(k[15], "D: BLACK AND WHITE, WITH THE ROUTE")}</div></body>'''
    px = 138; line = "font:500 32px Oswald;letter-spacing:1px;text-align:center;padding-top:50px"; three = lambda i: "".join(fig(k[i + n], t) for n, t in enumerate(("COLOR", "BLACK ON WHITE", "WHITE ON BLACK")))
    chim = font + f'''<body style="width:1640px;height:1640px;color:{INK};background:#d5d9da"><p style="{line}">CHIMBORAZO, REAL LINES</p><div style="{row};padding-top:36px">{three(19)}</div><p style="{line};padding-top:80px">CHIMBORAZO, SMOOTHED LINES</p><div style="{row};padding-top:36px">{three(16)}</div></body>'''
    px = 170; bars = font + f'''<body style="width:1500px;height:930px;color:{INK};background:#d5d9da"><div style="{row};padding-top:70px">{fig(k[22], "A: SMOOTHED LINES")}{fig(k[23], "B: REAL LINES")}</div></body>'''
    px = 150; final = font + f'''<body style="width:1640px;height:1500px;color:{INK};background:#d5d9da"><div style="{row};padding-top:70px">{fig(FINAL[0], "1: LOGO, NAME TO THE RIGHT")}{fig(FINAL[1], "2: BLACK RECTANGLE")}{fig(FINAL[2], "3: LOGO, NAME BELOW")}</div><div style="{row};padding-top:90px">{fig(FINAL[3], "4: CHIMBORAZO, REAL LINES")}{fig(FINAL[4], "5: VAJOLET TOWERS, REAL LINES")}</div></body>'''
    px = 130; badges = font + f'''<body style="width:1500px;height:900px;color:{INK};background:#d5d9da"><div style="{row};padding-top:60px">{fig(k[25], "A: FISHERMEN'S TRAIL")}{fig(k[26], "B: VIA ALPINA")}{fig(k[27], "C: VAJOLET TOWERS")}</div></body>'''
    one = lambda n: fig(f"11 Black badge, {n}", "BLACK, ONE LINE"); rest = lambda n: fig(f"12 {n}, black, stacked name", "BLACK, STACKED") + fig(f"12 {n}, white, name on one line", "WHITE, ONE LINE") + fig(f"12 {n}, white, stacked name", "WHITE, STACKED")
    px = 108; stack = font + f'''<body style="width:1500px;height:2460px;color:{INK};background:#d5d9da">''' + "".join(f'<p style="{line}">{t}</p><div style="{row};padding-top:30px">{one(n)}{rest(n)}</div>' for t, n in (("VAJOLET TOWERS", "Vajolet Towers"), ("FISHERMEN’S TRAIL", "Fishermen's Trail"), ("VIA ALPINA", "Via Alpina"))) + "</body>"
    only = sys.argv[2] if len(sys.argv) > 2 else ""; jobs = [j for j in jobs if j["n"].startswith(only)]   # stickers.py OUT 6: print files for number 6 only
    json.dump(dict(jobs=jobs, board=html, hexes=hexes, fish=fish, alps=alps, chim=chim, bars=bars, final=final, badges=badges, stack=stack), open("/tmp/bulk.json", "w"))
    open("/tmp/bulk.js", "w").write("""const {chromium}=require('playwright'),fs=require('fs');(async()=>{const o=process.argv[2],D=JSON.parse(fs.readFileSync('/tmp/bulk.json'));const b=await chromium.launch();
const go=async(p,h)=>{await p.setContent(h,{waitUntil:'networkidle'});await p.evaluate(()=>document.fonts.ready);if(!await p.evaluate(()=>document.fonts.check('500 20px Oswald')&&[...document.fonts].some(f=>f.family.includes('Oswald')&&f.status=='loaded'))&&h.includes('<text'))throw 'Oswald did not load'};
for(const j of D.jobs){const p=await b.newPage({viewport:{width:Math.ceil(j.w*96),height:Math.ceil(j.h*96)},deviceScaleFactor:6.25});await go(p,j.html);
await p.screenshot({path:`${o}/${j.n}.png`,omitBackground:true,clip:{x:0,y:0,width:j.w*96,height:j.h*96}});await p.pdf({path:`${o}/${j.n}.pdf`,width:j.w+'in',height:j.h+'in',printBackground:true,pageRanges:'1'});await p.close()}
const p=await b.newPage({viewport:{width:1500,height:1620},deviceScaleFactor:2});await go(p,D.board);await p.screenshot({path:o+'/Bulk stickers, all four.png'});await p.setViewportSize({width:1500,height:1860});await go(p,D.hexes);await p.screenshot({path:o+'/Vajolet hexagon sticker.png'});await p.setViewportSize({width:1500,height:930});await go(p,D.fish);await p.screenshot({path:o+"/Fishermen's Trail hexagon sticker.png"});await p.setViewportSize({width:1500,height:1760});await go(p,D.alps);await p.screenshot({path:o+'/Via Alpina hexagon sticker.png'});await p.setViewportSize({width:1640,height:1640});await go(p,D.chim);await p.screenshot({path:o+'/Chimborazo hexagon sticker.png'});await p.setViewportSize({width:1500,height:930});await go(p,D.bars);await p.screenshot({path:o+'/Vajolet hexagon sticker, orange bar.png'});await p.setViewportSize({width:1640,height:1500});await go(p,D.final);await p.screenshot({path:o+'/Final five bulk stickers.png'});await p.setViewportSize({width:1500,height:900});await go(p,D.badges);await p.screenshot({path:o+'/Sixth sticker, black.png'});await p.setViewportSize({width:1500,height:2460});await go(p,D.stack);await p.screenshot({path:o+'/Sixth sticker, all versions.png'});await b.close()})()""")
    subprocess.run(["node", "/tmp/bulk.js", out], check=True)
