"""The stickers printed in bulk for guest packs, events and handouts (not the made-to-order ones in the shop).
  python3 ../merch/topo.py via-alpina   (once, needs ../merch/build/; makes the map lines)
  python3 stickers.py OUT               one print PDF and one transparent PNG (600 per inch) per sticker, and a preview picture
Everything is drawn in 1/300 in, from the middle. The white edge is the cut line; printers add their own bleed in the same white."""
import json, math, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "merch"))
import art
from art import INK, WHITE, topo, logo_print, text
NAME = re.search(r"<svg[^>]*>(.*)</svg>", open(os.path.join(HERE, "..", "..", "assets", "img", "logo-name.svg")).read(), re.S)[1]

def logo_name():
    """The logo with the name to its right, a little closer together than in our logo file so the name is larger, cut along its own outline."""
    g = 36; k = 1128 / (575.5 - g); e = 72   # e: twice the white edge, 0.12 in
    hx = '<path d="M111 35.5 176.2 73V148L111 185.5 45.8 148V73Z"/>'
    return 1200, 390, (f'<g transform="scale({k:.4f}) translate({-(45.8 + 621.3 - g) / 2} -110.5)"><g fill="#fff" stroke="#fff" stroke-width="{e / k:.2f}" stroke-linejoin="round">{hx}<rect x="111" y="52" width="{510 - g}" height="117"/></g>'
        f'<g transform="translate(111 110.5)">{logo_print(150)}</g><g transform="translate({-g} 0)">{NAME}</g></g>')

def rectangle(l1, l2, size, dx=0, dy=0, zoom=1500):
    """The map rectangle from the shop's Trip Name Sticker. l1 and l2 are the two lines in the black band."""
    m = topo("via-alpina", zoom, line="#5b6166", thin=2.2, bold=4.2, route_w=9 * 1500 / zoom)
    sp = lambda t: t.replace("<text", '<text xml:space="preserve"')
    return 1200, 592, ('<g transform="scale(.98361)"><rect x="-610" y="-300" width="1220" height="600" rx="70" fill="#fff"/><clipPath id="r"><rect x="-585" y="-275" width="1170" height="550" rx="48"/></clipPath>'
        f'<g clip-path="url(#r)"><rect x="-600" y="-300" width="1200" height="600" fill="#fff"/><clipPath id="m"><rect x="-600" y="-300" width="1200" height="390"/></clipPath><g clip-path="url(#m)"><g transform="translate({dx} {dy})">{m}</g></g><rect x="-600" y="85" width="1200" height="220" fill="{INK}"/></g>'
        + text(l1, 0, 178, size, WHITE, 8) + sp(text(l2, 0, 236, 40, WHITE, 6, 400)) + '</g>')

S = {"1 Logo with name": logo_name(),
     "2 Map rectangle, our name": rectangle("CONTOUR EXPEDITIONS", "CONTOUR-EXPEDITIONS.COM", 78, -70, -245, 1750),
     "2 Map rectangle, Swiss Via Alpina": rectangle("SWISS VIA ALPINA", "46.55° N   7.79° E", 78)}

if __name__ == "__main__":
    out = os.path.abspath(sys.argv[1]); os.makedirs(out, exist_ok=True); n = [0]
    def svg(w, h, s, css=""):
        n[0] += 1; s = re.sub(r'id="([\w]+)"', rf'id="\1_{n[0]}"', s); s = re.sub(r"url\(#(\w+)\)", rf"url(#\1_{n[0]})", s)   # every drawing on the preview needs its own ids
        return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{-w / 2} {-h / 2} {w} {h}" style="{css}">{s}</svg>'
    font = '<meta charset=utf-8><link rel=stylesheet href="https://fonts.googleapis.com/css2?family=Oswald:wght@400;500&family=Inter:wght@400;600&display=swap"><style>*{margin:0;box-sizing:border-box}svg{display:block}@page{margin:0}</style>'
    jobs = [dict(n=k, w=w / 300, h=h / 300, html=font + svg(w, h, s, f"width:{w / 300}in;height:{h / 300}in")) for k, (w, h, s) in S.items()]
    sh = "filter:drop-shadow(0 2px 3px rgba(0,0,0,.35));"
    cap = lambda t, d: f'<p style="font:500 24px Oswald;letter-spacing:1px;margin-top:26px">{t}</p><p style="font:400 17px Inter;margin-top:6px;opacity:.8">{d}</p>'
    fig = lambda k, W, t, d: f'<div style="display:flex;flex-direction:column;align-items:center;text-align:center">{svg(*S[k], f"width:{W}px;" + sh)}{cap(t, d)}</div>'
    a, b, c = S
    html = font + f'''<body style="width:1400px;height:1180px;color:{INK};background:#cfd4d6"><div style="height:480px;display:flex"><div style="width:700px;display:grid;place-items:center">{fig(a, 560, "STICKER 1: LOGO WITH NAME", "4 x 1.3 in, cut along its outline")}</div>
<div style="width:700px;background:#2b3033;color:#fff;display:grid;place-items:center">{fig(a, 560, "THE SAME STICKER ON A DARK SURFACE", "For example a black laptop or bottle")}</div></div>
<div style="height:700px;background:#dfe2e0;display:flex"><div style="width:700px;display:grid;place-items:center">{fig(b, 600, "STICKER 2, OPTION A: OUR NAME", "4 x 2 in, with our name and web address")}</div><div style="width:700px;display:grid;place-items:center">{fig(c, 600, "STICKER 2, OPTION B: AS IN THE SHOP", "4 x 2 in, with the trip name and coordinates")}</div></div></body>'''
    json.dump(dict(jobs=jobs, board=html), open("/tmp/bulk.json", "w"))
    open("/tmp/bulk.js", "w").write("""const {chromium}=require('playwright'),fs=require('fs');(async()=>{const o=process.argv[2],D=JSON.parse(fs.readFileSync('/tmp/bulk.json'));const b=await chromium.launch();
const go=async(p,h)=>{await p.setContent(h,{waitUntil:'networkidle'});await p.evaluate(()=>document.fonts.ready);if(!await p.evaluate(()=>document.fonts.check('500 20px Oswald')&&[...document.fonts].some(f=>f.family.includes('Oswald')&&f.status=='loaded'))&&h.includes('<text'))throw 'Oswald did not load'};
for(const j of D.jobs){const p=await b.newPage({viewport:{width:Math.ceil(j.w*96),height:Math.ceil(j.h*96)},deviceScaleFactor:6.25});await go(p,j.html);
await p.screenshot({path:`${o}/${j.n}.png`,omitBackground:true,clip:{x:0,y:0,width:j.w*96,height:j.h*96}});await p.pdf({path:`${o}/${j.n}.pdf`,width:j.w+'in',height:j.h+'in',printBackground:true,pageRanges:'1'});await p.close()}
const p=await b.newPage({viewport:{width:1400,height:1180},deviceScaleFactor:2});await go(p,D.board);await p.screenshot({path:o+'/Bulk sticker designs.png'});await b.close()})()""")
    subprocess.run(["node", "/tmp/bulk.js", out], check=True)
