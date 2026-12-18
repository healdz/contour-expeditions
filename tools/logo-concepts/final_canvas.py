import re
D='/tmp/final'
def sv(f,uid,size):
    s=open(f'{D}/{f}.svg').read()
    s=re.sub(r'(hx-[\w-]+)',lambda m:f'{m.group(1)}-{uid}',s).replace(' xmlns="http://www.w3.org/2000/svg"','')
    return re.sub(r'<svg ',f'<svg width="{size}" height="{size}" style="display: block; flex: none" ',s,count=1)
def lock(f,u):
    return f'<div style="display: flex; align-items: center; gap: 8px; color: #1f2326">{sv(f,u+"l",40)}<span style="font-family: Oswald, sans-serif; font-weight: 600; text-transform: uppercase; font-size: 17px; line-height: 1">Contour<br><span style="font-size: 10px; letter-spacing: 0.18em; font-weight: 400">Expeditions</span></span></div>'
def card(f,title,sub,extra=''):
    return f'''<div style="background: #ffffff; border: 1px solid #e3e5e6; border-radius: 6px; padding: 24px; display: flex; flex-direction: column; gap: 14px{extra}">
<div style="display: flex; justify-content: center; flex: 1; align-items: center">{sv(f,'a',220)}</div>
<div style="display: flex; flex-direction: column; gap: 3px"><h2 style="margin: 0; font-family: Oswald, sans-serif; font-weight: 600; text-transform: uppercase; font-size: 22px; line-height: 1.1">{title}</h2><span style="font-size: 13px; color: #4a5258">{sub}</span></div>
<div style="display: flex; align-items: center; gap: 14px; border-top: 1px solid #e3e5e6; padding-top: 14px">{lock(f,'b')}<div style="margin-left: auto; display: flex; align-items: center; gap: 8px">{sv(f,'c',20)}{sv(f,'d',16)}</div></div>
</div>'''
lab='font-family: Oswald, sans-serif; font-size: 13px; letter-spacing: 0.06em; text-transform: uppercase; color: #4a5258; display: flex; align-items: center'
grid=(f'<div></div><div style="{lab}">Rise / current</div><div style="{lab}">Maroon Bells</div><div style="{lab}">Capitol Peak</div><div style="{lab}">Mt Sopris</div>'
 f'<div style="{lab}">Red circle</div>'+card('rise-hex','Rise','Red hexagon summit')
 +card('maroon-circle','Maroon Bells','Red circle summit')+card('capitol-circle','Capitol Peak','Red circle summit')+card('sopris-circle','Mt Sopris','Red circle summit')
 +f'<div style="{lab}">Red hexagon</div>'+card('current','Current logo','On the site today')
 +card('maroon-hex','Maroon Bells','Red hexagon summit')+card('capitol-hex','Capitol Peak','Red hexagon summit')+card('sopris-hex','Mt Sopris','Red hexagon summit'))
H=1200
html=f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Rise and the Elk peaks</title>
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
<div style="width: 1500px; height: {H}px; box-sizing: border-box; padding: 56px 64px; background: #f6f7f7; font-family: Inter, sans-serif; color: #1f2326; display: flex; flex-direction: column; gap: 32px">
<div style="display: flex; flex-direction: column; gap: 10px">
<h1 style="margin: 0; font-family: Oswald, sans-serif; font-weight: 600; text-transform: uppercase; font-size: 48px; line-height: 1.05">Rise and the Elk peaks</h1>
<p style="margin: 0; font-size: 17px; line-height: 1.55; max-width: 860px">Rise with its red hexagon on the left, with your current logo under it for comparison. Maroon Bells, Capitol Peak and Mt Sopris with a red circle summit on the top row, then the same three with a red hexagon summit below.</p>
</div>
<div style="display: grid; grid-template-columns: 110px repeat(4, minmax(0, 1fr)); gap: 20px">
{grid}
</div>
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":1500,"height":{H}}}}}'>
class Component extends DCLogic {{
renderVals() {{
return {{}};
}}
}}
</script>
</body>
</html>'''
open('/home/user/canvas/project/Elk.dc.html','w').write(html)
print(len(html))
