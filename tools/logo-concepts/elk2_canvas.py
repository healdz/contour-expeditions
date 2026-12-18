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
P=[('rise','Rise'),('maroon','Maroon Bells'),('capitol','Capitol Peak'),('sopris','Mt Sopris')]
R=[('hex','Hexagon, as is','Red hexagon, current line weights'),('hexthin','Hexagon, finer lines','Red hexagon, thinner grey lines'),('tri','Triangle, as is','Red triangle, current line weights'),('trithin','Triangle, finer lines','Red triangle, thinner grey lines')]
grid=f'<div></div>'+''.join(f'<div style="{lab}">{n}</div>' for k,n in P)
for r,lb,sub in R:
    grid+=f'<div style="{lab}">{lb}</div>'+''.join(card(f'{k}-{r}',n,sub) for k,n in P)

grid+=f'<div style="{lab}">Current logo, finer lines</div>'+card('current-orig','Current logo','As on the site today')+card('current-thin-circle','Current, finer lines','Red circle summit')+card('current-thin-tri','Current, finer lines','Red triangle summit')+card('current-thin-hex','Current, finer lines','Red hexagon summit')
grid+=f'<div style="{lab}">Current logo, closer lines</div>'+card('current-thin-circle','Previous step','Finer lines, red circle')+card('current-dense-a','Closer lines A','3 bold lines, 2 grey between')+card('current-dense-b','Closer lines B','Tighter spacing, 2 grey between')+card('current-dense-c','Closer lines C','Tightest, 3 grey between')
grid+=f'<div style="{lab}">Red middle line, no dot</div>'+card('current-dense-a','Closer lines A','With the red dot, for comparison')+card('current-dense-a-red','Closer lines A, red line','Middle ridgeline red, no dot')+card('current-dense-b-red','Closer lines B, red line','Middle ridgeline red, no dot')+card('current-dense-c-red','Closer lines C, red line','Middle ridgeline red, no dot')
grid+=f'<div style="{lab}">Grey sky</div>'+card('current-dense-a-red','Closer lines A, red line','White sky, as before')+card('current-dense-a-red-sky-light','Red line, light grey sky','Very light grey above the top ridge')+card('current-dense-a-red-sky-mid','Red line, grey sky','A shade darker above the top ridge')+'<div></div>'
grid+=f'<div style="{lab}">Mountain shapes</div>'+card('ridge-twin','Twin peaks','Two summits and a saddle')+card('ridge-volcano','Volcano','One broad, even cone')+card('ridge-shoulder','Shoulder','Summit off to the right, long shoulder')+card('ridge-range','Range','Three peaks in a row')
grid+=f'<div style="{lab}">Less curved</div>'+card('current-dense-a-red-sky-light','Red line, light grey sky','Current shape, as is')+card('ridge-original-soft','Same shape, less curved','Sharper peaks, gentler bends')+card('ridge-original-straight','Same shape, straight lines','Straight lines, crisp corners')+'<div></div>'
grid+=f'<div style="{lab}">Final pick</div>'+card('current-dense-a-red-sky-light','Red line, light grey sky','Before: three bold lines')+card('logo-final','Final logo','Fourth bold line added at the bottom')+'<div></div><div></div>'
H=4900
html=f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Elk peaks: lines and summit</title>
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
<div style="width: 1860px; height: {H}px; box-sizing: border-box; padding: 56px 64px; background: #f6f7f7; font-family: Inter, sans-serif; color: #1f2326; display: flex; flex-direction: column; gap: 32px">
<div style="display: flex; flex-direction: column; gap: 10px">
<h1 style="margin: 0; font-family: Oswald, sans-serif; font-weight: 600; text-transform: uppercase; font-size: 48px; line-height: 1.05">Elk peaks: lines and summit</h1>
<p style="margin: 0; font-size: 17px; line-height: 1.55; max-width: 860px">Rise, Maroon Bells, Capitol Peak and Mt Sopris four ways: the red hexagon summit as it is now, the same with thinner, crisper grey contour lines, the red triangle summit as it is now, and the triangle with the finer grey lines. The bottom row redraws your current logo with the finer lines, with a circle, triangle and hexagon summit, and the last row brings its lines closer together with three bold ridgelines and thin grey lines between.</p>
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
open('/home/user/canvas/project/ElkLines.dc.html','w').write(html)
print(len(html))
