import math, json, os, sys
HEX_R={"rise":1.76}; SHAPE=None
HEX="M20 3.2 34.6 11.6v16.8L20 36.8 5.4 28.4V11.6z"; RED="#c8553d"
def hexpath(cx,cy,r,rot,round_):
    pts=[(cx+r*math.sin(math.radians(60*k+rot)),cy-r*math.cos(math.radians(60*k+rot))) for k in range(6)]
    d=""
    for k in range(6):
        p0,p1,p2=pts[k-1],pts[k],pts[(k+1)%6]
        a=(p1[0]+(p0[0]-p1[0])*round_,p1[1]+(p0[1]-p1[1])*round_); b=(p1[0]+(p2[0]-p1[0])*round_,p1[1]+(p2[1]-p1[1])*round_)
        d+=("M" if k==0 else "L")+f"{a[0]:.2f} {a[1]:.2f}Q{p1[0]:.2f} {p1[1]:.2f} {b[0]:.2f} {b[1]:.2f}"
    return d+"z"
def make(marker='hex',n=7,dx=0,dy=0,twist=0,ease=1.0,rmax=13.8,rmin=3.6,round_=0.18,sub=3):
    cx0,cy0=20,20; sx,sy=20+dx,20+dy  # summit
    out=[]
    for i in range(n):
        t=i/(n-1)                         # 0 = outermost, 1 = innermost
        r=rmax+(rmin-rmax)*t
        f=t**ease
        out.append((hexpath(cx0+(sx-cx0)*f,cy0+(sy-cy0)*f,r,twist*t,round_),(n-1-i)%sub==0))
    return out,(sx,sy,twist,marker)
def dotpath(dot,r=2.2):
    # upright summit triangle centred on the summit
    cx,cy,rot,marker=dot
    if marker=='hex':
        r=HEX_R.get(SHAPE,1.6); pts=[(cx+r*math.sin(math.radians(60*k+rot)),cy-r*math.cos(math.radians(60*k+rot))) for k in range(6)]
    else:
        pts=[(cx+r*math.sin(math.radians(120*k)),cy+0.15-r*math.cos(math.radians(120*k))) for k in range(3)]
    return "M"+"L".join(f"{x:.2f} {y:.2f}" for x,y in pts)+"z"
def svg(rings,dot,uid,color="#1f2326",grey="#9ea5a9"):
    ring=''
    if dot[3]=='ring':
        j=len(rings)//2; ring=f'<path d="{rings[j][0]}" stroke="{RED}" stroke-width="1.05"/>'; rings=rings[:j]+rings[j+1:]
    thin="".join(f'<path d="{d}"/>' for d,ix in rings if not ix); bold="".join(f'<path d="{d}"/>' for d,ix in rings if ix)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 40 40" aria-hidden="true"><defs><clipPath id="hx-{uid}"><path d="{HEX}"/></clipPath></defs>'
      f'<g fill="none" stroke-linecap="round" stroke-linejoin="round"><g clip-path="url(#hx-{uid})"><g stroke="{grey}" stroke-width="0.5">{thin}</g><g stroke="{color}" stroke-width="0.9">{bold}</g>{ring}</g>'
      f'<path d="{HEX}" stroke="{color}" stroke-width="1.8"/></g>'+('' if dot[3]=='ring' else f'<path d="{dotpath(dot)}" fill="{RED}"/>')+'</svg>')
V={
 'hex-drift':('Drift','Each ring steps up and to the right, so the slope is gentle on one side and steep on the other.',dict(dx=3.4,dy=-3.4,ease=1.0)),
 'hex-rise':('Rise','The rings climb straight up, putting the red dot near the top of the hexagon.',dict(dy=-5.0,ease=1.0)),
 'hex-rise-hex':('Rise, hexagon summit','Rise with a red hexagon at the top, echoing the frame.',dict(dy=-5.0,ease=1.0)),
 'hex-twist':('Twist','The rings drift and turn a few degrees each, like a spiralling ridge.',dict(dx=2.8,dy=-3.2,twist=24,ease=1.0)),
 'hex-tight':('Tight','Fewest rings, with the stagger saved for the inner ones, for the cleanest small icon.',dict(n=6,dx=2.4,dy=-3.8,ease=1.3,round_=0.12)),
}
ONLY=sys.argv[2] if len(sys.argv)>2 else None
out=sys.argv[1]; os.makedirs(out,exist_ok=True); meta={}
for k,(nm,desc,kw) in V.items():
    if ONLY and k!=ONLY: continue
    rings,dot=make(**kw); open(f'{out}/{k}.svg','w').write(svg(rings,dot,k))
    meta[k]=dict(name=nm,desc=desc,step=0,top=0)
json.dump(meta,open(f'{out}/meta.json','w'),indent=1)
