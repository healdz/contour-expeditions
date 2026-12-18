import json,re,sys
d='/tmp/logos2'; meta=json.load(open(f'{d}/meta.json'))
meta['hex-rise-hex']=dict(name='Rise, hexagon summit',step=0)
for _k,_n,_b in [('chimborazo','Chimborazo','chimborazo'),('sopris','Mt Sopris','sopris'),('rainier','Mt Rainier','rainier')]: meta[_k+'-hex']=dict(name=_n+', hexagon summit',step=meta[_b]['step'])
meta['teton-hex']=dict(name='Grand Teton, hexagon summit',step=450)
info={
 'sopris':('Elk Mountains, Colorado','12,965 ft','yours'),
 'capitol':('Elk Mountains, Colorado','14,130 ft','yours'),
 'maroon':('Elk Mountains, Colorado','14,163 ft','yours'),
 'pyramid':('Elk Mountains, Colorado','14,018 ft','yours'),
 'chimborazo':('Andes, Ecuador','20,548 ft','yours'),
 'denali':('Alaska Range, Alaska','20,310 ft','yours'),
 'rainier':('Cascades, Washington','14,411 ft','yours'),
 'yotei':('Hokkaido, Japan','6,227 ft','yours'),
 'matterhorn':('Pennine Alps, Switzerland','14,692 ft','mine'),
 'cotopaxi':('Andes, Ecuador','19,347 ft','mine'),
 'yerupaja':('Cordillera Huayhuash, Peru','21,768 ft','mine'),
 'made-up':('Invented terrain','No real summit','made'),
 'hex-rise-hex':('Invented, hexagon rings','Geometric','made'),
 'chimborazo-hex':('Andes, Ecuador','20,548 ft','yours'),
 'sopris-hex':('Elk Mountains, Colorado','12,965 ft','yours'),
 'rainier-hex':('Cascades, Washington','14,411 ft','yours'),
 'teton-hex':('Teton Range, Wyoming','13,775 ft','yours'),
}
tag={'yours':'[ YOUR PICK ]','mine':'[ MY PICK ]','made':'[ MADE UP ]'}
why={'matterhorn':'The classic Alpine pyramid, in the same Swiss Alps as your Via Alpina trip.','cotopaxi':'Your Ecuador trip, and the cleanest cone of the set.','yerupaja':'The high point of the Huayhuash trek.','chimborazo-hex':'The same real contours, with the red hexagon summit.','sopris-hex':'The same real contours, with the red hexagon summit.','rainier-hex':'The same real contours, with the red hexagon summit.','teton-hex':'New: real contours of the Grand Teton, with the red hexagon summit.','hex-rise-hex':'Rings drawn as hexagons that climb toward a small red hexagon summit.','made-up':'A long west ridge, a sharp spur and a sub-peak, drawn to read well small.'}
def sv(k,uid,size):
    s=open(f'{d}/{k}.svg').read().replace(f'hx-{k}',f'hx-{k}-{uid}')
    s=s.replace(' xmlns="http://www.w3.org/2000/svg"','').replace('aria-hidden="true"',f'aria-hidden="true" width="{size}" height="{size}" style="display: block; flex: none"')
    return s
cards=''
for k,v in meta.items():
    reg,ht,who=info[k]
    note=f'<p style="margin: 0; font-size: 13px; line-height: 1.45; color: #4a5258">{why[k]}</p>' if k in why else ''
    tagc='#c8553d' if who!='yours' else '#3e5c4d'
    cards+=f'''<div style="background: #ffffff; border: 1px solid #e3e5e6; border-radius: 6px; padding: 24px; display: flex; flex-direction: column; gap: 14px">
<div style="display: flex; justify-content: center; padding: 8px 0">{sv(k,'a',200)}</div>
<div style="display: flex; flex-direction: column; gap: 4px">
<span style="font-family: Oswald, sans-serif; font-size: 12px; letter-spacing: 0.08em; color: {tagc}">{tag[who]}</span>
<h2 style="margin: 0; font-family: Oswald, sans-serif; font-weight: 600; text-transform: uppercase; font-size: 24px; line-height: 1.1">{v['name']}</h2>
<p style="margin: 0; font-size: 13px; color: #4a5258">{reg} · {ht}{'' if k in ('made-up','hex-rise-hex') else ' · bold line every '+str(v['step'])+' m'}</p>
{note}
</div>
<div style="margin-top: auto; display: flex; align-items: center; gap: 14px; border-top: 1px solid #e3e5e6; padding-top: 14px">
<div style="display: flex; align-items: center; gap: 8px; color: #1f2326">{sv(k,'b',40)}<span style="font-family: Oswald, sans-serif; font-weight: 600; text-transform: uppercase; font-size: 17px; line-height: 1">Contour<br><span style="font-size: 10px; letter-spacing: 0.18em; font-weight: 400">Expeditions</span></span></div>
<div style="margin-left: auto; display: flex; align-items: center; gap: 6px; font-size: 11px; color: #5c656b">{sv(k,'c',20)}<span>tab icon</span></div>
</div>
</div>'''
cur=open('/home/user/contour-expeditions/index.html').read()
i=cur.find('<svg viewBox="0 0 40 40"'); cursvg=cur[i:cur.find('</svg>',i)+6].replace('<svg ','<svg width="48" height="48" style="display: block; flex: none" ').replace('logo-hex-h','logo-hex-cur')
H=2680
html=f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Contour logo concepts</title>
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
<div style="width: 1440px; height: {H}px; box-sizing: border-box; padding: 56px 64px; background: #f6f7f7; font-family: Inter, sans-serif; color: #1f2326; display: flex; flex-direction: column; gap: 36px">
<div style="display: flex; align-items: flex-end; gap: 48px">
<div style="display: flex; flex-direction: column; gap: 12px; flex: 1">
<h1 style="margin: 0; font-family: Oswald, sans-serif; font-weight: 600; text-transform: uppercase; font-size: 48px; line-height: 1.05">Real summits in the hexagon, round 2</h1>
<p style="margin: 0; font-size: 17px; line-height: 1.55; max-width: 760px">Each mark traces the actual contour lines of the peak from elevation data, centred on the summit, with a red summit triangle on the high point. Bold black index lines mark every third contour, with thin grey lines between, like a topo map. Below each one: the logo as it would sit in the site header, and at browser-tab size.</p>
</div>
<div style="display: flex; align-items: center; gap: 12px; background: #ffffff; border: 1px solid #e3e5e6; border-radius: 6px; padding: 14px 18px; color: #1f2326">{cursvg}<span style="font-size: 13px; color: #4a5258">Current logo,<br>for comparison</span></div>
</div>
<div style="display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 24px">
{cards}
</div>
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":1440,"height":{H}}}}}'>
class Component extends DCLogic {{
renderVals() {{
return {{}};
}}
}}
</script>
</body>
</html>'''
open(sys.argv[1]+'/project/Main.dc.html','w').write(html)
pass  # canvas.json is managed separately
print(len(html))
