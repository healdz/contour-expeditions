import subprocess, re, json
R='/root/contour-expeditions'; T='tools/logo-concepts/'
def ls(c,d): return [p for p in subprocess.run(['git','-C',R,'ls-tree','--name-only',f'{c}:{T}{d}'],capture_output=True,text=True).stdout.split() if p.endswith('.svg')]
def show(c,d,f): return subprocess.run(['git','-C',R,'show',f'{c}:{T}{d}/{f}'],capture_output=True,text=True).stdout
NM={'sopris':'Mt Sopris','capitol':'Capitol Peak','maroon':'Maroon Bells','pyramid':'Pyramid Peak','chimborazo':'Chimborazo','denali':'Denali','rainier':'Mt Rainier','yotei':'Mt Yotei','matterhorn':'Matterhorn','cotopaxi':'Cotopaxi','yerupaja':'Yerupajá','made-up':'Made-up peak','teton':'Grand Teton',
 'lone-cone':'Lone cone','long-ridge':'Long ridge','twin-summits':'Twin summits','steep-face':'Steep face','shoulder':'Summit and shoulder','horn':'Three-sided horn',
 'hex-drift':'Drift','hex-rise':'Rise','hex-twist':'Twist','hex-tight':'Tight','hex-rise-hex':'Rise','twist-45':'Twist 45°','twist-60':'Spiral 60°','twist-90':'Twist 90°','twist-150':'Vortex 150°','rise':'Rise','twist':'Twist'}
ORDER=['sopris','capitol','maroon','pyramid','chimborazo','denali','rainier','yotei','teton','matterhorn','cotopaxi','yerupaja','made-up','lone-cone','long-ridge','twin-summits','steep-face','shoulder','horn','hex-drift','hex-rise','hex-twist','hex-tight','twist-45','twist-60','twist-90','twist-150','rise','twist']
def key(f):
    b=re.sub(r'-(hex|tri|ring)\.svg$|\.svg$','',f); return ORDER.index(b) if b in ORDER else 99
def name(f):
    b=re.sub(r'\.svg$','',f); b2=re.sub(r'-(hex|tri|ring)$','',b)
    return NM.get(b,NM.get(b2,b))
G=[
 ('Round 1: real peaks, red dot','Faded lines traced from elevation data.','56a967c','svg',None),
 ('Round 2: smoother lines, bold index contours','Grey lines with every third contour in black.','f013170','svg',None),
 ('Simpler made-up peaks','Fewer lines, no small bumps.','42200a1','svg-simple',None),
 ('Staggered hexagon contours','Hexagon rings stepping toward the summit.','1007325','svg-hexagons',None),
 ('Stronger twists','45° to 150° of turn.','bb42bce','svg-twist',None),
 ('Hexagon rings, first red hexagon summit','Hexagon summit at full size.','bc0393c','svg-hexagons',None),
 ('Hexagon rings, red triangle summit','Upright triangle like a map summit mark.','6aca41f','svg-hexagons',None),
 ('Real peaks, red triangle summit','Round 2 lines with the triangle.','96f8558','svg',lambda f: not f.endswith('-hex.svg')),
 ('Simpler made-up peaks, red triangle summit','','96f8558','svg-simple',None),
 ('Rise, hexagon summit: full size, then 20% smaller','','f1d347a','svg-hexagons',lambda f: f=='hex-rise-hex.svg'),
 ('','', '5aa3a8f','svg-hexagons',lambda f: f=='hex-rise-hex.svg'),
 ('Smaller red hexagon summit everywhere','Hexagon rings, twists, and Chimborazo, Sopris, Rainier and Grand Teton.','351a2f9','svg-hexagons',lambda f: f!='hex-rise-hex.svg'),
 ('','','351a2f9','svg-twist',None),
 ('','','351a2f9','svg',lambda f: f.endswith('-hex.svg')),
 ('Shortlist, red triangle summit','The triangle versions made for the side-by-side board.','d0ce01b','svg-shortlist',lambda f: f.endswith('-tri.svg') and f.split('-')[0] in ('rise','twist','teton')),
 ('Red top contour, no marker','The highest contour around the summit in red.','269e685','svg-shortlist',lambda f: f.endswith('-ring.svg')),
 ('Red contour part-way down, no marker','The latest version.','91557b9','svg-shortlist',lambda f: f.endswith('-ring.svg')),
]
groups=[]; n=0
for title,sub,c,d,flt in G:
    fs=sorted([f for f in ls(c,d) if (flt is None or flt(f))],key=key)
    items=[]
    for f in fs:
        n+=1; s=show(c,d,f)
        s=re.sub(r'(hx-[\w-]+)',lambda m:f'{m.group(1)}-g{n}',s).replace(' xmlns="http://www.w3.org/2000/svg"','')
        s=re.sub(r'<svg ','<svg width="96" height="96" style="display: block; flex: none" ',s,count=1)
        items.append((name(f),s))
    if title or not groups: groups.append([title,sub,items])
    else: groups[-1][2]+=items
cell='display: flex; flex-direction: column; align-items: center; gap: 6px; background: #ffffff; border: 1px solid #e3e5e6; border-radius: 6px; padding: 12px 4px 10px'
body=''; total=0; rows=0
for i,(t,sub,items) in enumerate(groups):
    total+=len(items); rows+=-(-len(items)//12)
    cells=''.join(f'<div style="{cell}">{s}<span style="font-size: 11px; color: #4a5258; text-align: center; line-height: 1.2">{nm}</span></div>' for nm,s in items)
    body+=f'''<div style="display: flex; flex-direction: column; gap: 10px">
<div style="display: flex; align-items: baseline; gap: 12px"><span style="font-family: Oswald, sans-serif; font-size: 13px; color: #c8553d">{i+1:02d}</span><h2 style="margin: 0; font-family: Oswald, sans-serif; font-weight: 600; text-transform: uppercase; font-size: 20px">{t}</h2><span style="font-size: 13px; color: #5c656b">{sub} {len(items)} designs</span></div>
<div style="display: grid; grid-template-columns: repeat(12, minmax(0, 1fr)); gap: 10px">{cells}</div>
</div>'''
H=56*2+150+len(groups)*(28+10+28)+rows*(96+12+10+28+10)
H=int(H-210)
html=f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Every version</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500&amp;family=Oswald:wght@400;600&amp;display=swap">
<style>
body{{margin:0}}
</style>
</helmet>
<div style="width: 1600px; height: {H}px; box-sizing: border-box; padding: 56px 64px; background: #f6f7f7; font-family: Inter, sans-serif; color: #1f2326; display: flex; flex-direction: column; gap: 28px">
<div style="display: flex; flex-direction: column; gap: 10px">
<h1 style="margin: 0; font-family: Oswald, sans-serif; font-weight: 600; text-transform: uppercase; font-size: 48px; line-height: 1.05">Every version, in order</h1>
<p style="margin: 0; font-size: 17px; line-height: 1.55; max-width: 860px">All {total} logo designs from this thread, oldest first, grouped by round. Each one is shown exactly as it was when you saw it.</p>
</div>
{body}
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":1600,"height":{H}}}}}'>
class Component extends DCLogic {{
renderVals() {{
return {{}};
}}
}}
</script>
</body>
</html>'''
open('/home/user/canvas/project/All.dc.html','w').write(html)
print(total,len(groups),rows,H,len(html))
