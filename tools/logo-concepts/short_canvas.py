import re
D='/tmp/short'
def sv(path,uid,size,raw=None):
    s=raw or open(path).read()
    s=re.sub(r'(hx-[\w-]+|logo-hex-[\w-]+)',lambda m:f'{m.group(1)}-{uid}',s)
    s=s.replace(' xmlns="http://www.w3.org/2000/svg"','')
    s=re.sub(r'<svg ',f'<svg width="{size}" height="{size}" style="display: block; flex: none" ',s,count=1)
    return s
cur=open('/root/contour-expeditions/index.html').read(); i=cur.find('<svg viewBox="0 0 40 40"'); cursvg=cur[i:cur.find('</svg>',i)+6]
cols=[('rise','Rise','Hexagon rings'),('twist','Twist','Hexagon rings'),('chimborazo','Chimborazo','Andes, Ecuador'),('sopris','Mt Sopris','Elk Mountains, CO'),('rainier','Mt Rainier','Cascades, WA'),('teton','Grand Teton','Teton Range, WY')]
cell='background: #ffffff; border: 1px solid #e3e5e6; border-radius: 6px; padding: 18px 8px; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 12px'
lab='font-family: Oswald, sans-serif; font-size: 13px; letter-spacing: 0.06em; text-transform: uppercase; color: #4a5258; display: flex; align-items: center'
head=f'<div></div><div style="display: flex; flex-direction: column; gap: 2px"><span style="font-family: Oswald, sans-serif; font-weight: 600; text-transform: uppercase; font-size: 20px">Current logo</span><span style="font-size: 12px; color: #5c656b">On the site today</span></div>'
for k,n,sub in cols: head+=f'<div style="display: flex; flex-direction: column; gap: 2px"><span style="font-family: Oswald, sans-serif; font-weight: 600; text-transform: uppercase; font-size: 20px">{n}</span><span style="font-size: 12px; color: #5c656b">{sub}</span></div>'
def small(p,u): return f'<div style="display: flex; align-items: center; gap: 10px">{sv(p,u+"a",32,None if p else cursvg)}{sv(p,u+"b",16,None if p else cursvg)}</div>'
rows=''
for mk,ml in [('hex','Hexagon summit'),('tri','Triangle summit'),('ring','Red top contour')]:
    rows+=f'<div style="{lab}">{ml}</div>'
    if mk=='hex':
        rows+=f'<div style="{cell}; grid-row: span 3; border-color: #c9cdd0">{sv(None,"cur",150,cursvg)}{small(None,"cur")}</div>'
    for k,n,sub in cols:
        p=f'{D}/{k}-{mk}.svg'
        rows+=f'<div style="{cell}">{sv(p,k+mk,150)}{small(p,k+mk)}</div>'
H=1140
html=f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Shortlist side by side</title>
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
<div style="width: 1600px; height: {H}px; box-sizing: border-box; padding: 56px 64px; background: #f6f7f7; font-family: Inter, sans-serif; color: #1f2326; display: flex; flex-direction: column; gap: 32px">
<div style="display: flex; flex-direction: column; gap: 10px">
<h1 style="margin: 0; font-family: Oswald, sans-serif; font-weight: 600; text-transform: uppercase; font-size: 48px; line-height: 1.05">Shortlist, side by side</h1>
<p style="margin: 0; font-size: 17px; line-height: 1.55; max-width: 820px">Your current logo next to each finalist, with a red hexagon summit on the first row, a red triangle summit on the second, and on the third one contour line part-way down drawn in red, with no marker. Under each one are the 32 px header size and the 16 px browser-tab size.</p>
</div>
<div style="display: grid; grid-template-columns: 120px repeat(7, minmax(0, 1fr)); gap: 16px">
{head}
{rows}
</div>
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
open('/home/user/canvas/project/Shortlist.dc.html','w').write(html)
print(len(html))
