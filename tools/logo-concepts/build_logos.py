import numpy as np, json, os, math, sys
from scipy.ndimage import gaussian_filter
from skimage.measure import find_contours, approximate_polygon
from matplotlib.path import Path
sys.path.insert(0,os.path.dirname(__file__))
from dem import PEAKS
HEX="M20 3.2 34.6 11.6v16.8L20 36.8 5.4 28.4V11.6z"
HEXPTS=[(20,3.2),(34.6,11.6),(34.6,28.4),(20,36.8),(5.4,28.4),(5.4,11.6)]
RED="#c8553d"
def made_up(N=360):
    # an invented peak: main summit, a long west ridge, a sharp north-east spur and a saddle to a sub-peak
    y,x=np.mgrid[-1:1:N*1j,-1:1:N*1j]
    def bump(cx,cy,sx,sy,h,rot=0):
        c,s=math.cos(rot),math.sin(rot); u=(x-cx)*c+(y-cy)*s; v=-(x-cx)*s+(y-cy)*c
        return h*np.exp(-(u/sx)**2-(v/sy)**2)
    z=(bump(0,0,0.42,0.34,1.0)+bump(-0.35,0.12,0.55,0.13,0.55,0.25)+bump(0.28,-0.3,0.35,0.1,0.45,-0.85)
       +bump(0.55,0.42,0.2,0.18,0.48)+bump(0.3,0.25,0.25,0.12,0.25,0.9)+bump(-0.1,0.55,0.5,0.14,0.22,-0.2))
    rng=np.random.default_rng(7); n=gaussian_filter(rng.standard_normal((N,N)),14); z+=n/np.abs(n).max()*0.06
    return 1200+z*2800
def nice(step):
    for s in [10,20,25,50,100,150,200,250,300,400,500,600,750,800,1000]:
        if s>=step: return s
    return 1000
def smooth_path(pts,closed):
    # Catmull-Rom spline through the simplified points, written as cubic Beziers
    P=pts[:-1] if closed else pts
    n=len(P)
    if n<3: return "M"+" L".join(f"{x:.2f} {y:.2f}" for x,y in P)
    def g(i):
        if closed: return P[i%n]
        return P[min(max(i,0),n-1)]
    d=f"M{P[0][0]:.2f} {P[0][1]:.2f}"
    for i in range(n if closed else n-1):
        p0,p1,p2,p3=g(i-1),g(i),g(i+1),g(i+2)
        c1=(p1[0]+(p2[0]-p0[0])/6,p1[1]+(p2[1]-p0[1])/6); c2=(p2[0]-(p3[0]-p1[0])/6,p2[1]-(p3[1]-p1[1])/6)
        d+=f"C{c1[0]:.2f} {c1[1]:.2f} {c2[0]:.2f} {c2[1]:.2f} {p2[0]:.2f} {p2[1]:.2f}"
    return d+("z" if closed else "")
def smooth_line(p,closed,arc):
    # resample at even spacing, then gaussian-smooth along the line (in logo units)
    from scipy.ndimage import gaussian_filter1d
    seg=np.hypot(*np.diff(p,axis=0).T); L=np.r_[0,np.cumsum(seg)]
    if L[-1]<(1.0 if closed else 3.0): return None
    n=max(int(L[-1]/0.15),8); t=np.linspace(0,L[-1],n)
    q=np.c_[np.interp(t,L,p[:,0]),np.interp(t,L,p[:,1])]
    sg=arc/0.15
    if closed:
        q=q[:-1]; q=gaussian_filter1d(q,sg,axis=0,mode='wrap'); q=np.vstack([q,q[:1]])
    else:
        q=gaussian_filter1d(q,sg,axis=0,mode='nearest')
    return q
def in_hex(xs,ys): return Path(HEXPTS).contains_points(np.c_[xs,ys])
def make(key,g,nlines=4,sigma=6,tol=0.1,sub=3,arc=0.75,center=None):
    N=g.shape[0]; g=gaussian_filter(g,sigma)
    si=np.unravel_index(g.argmax(),g.shape) if center is None else center
    # map: summit -> (20,20), grid half width -> 18 units
    sc=36.0/N
    def tx(r,c): return 20+(c-si[1])*sc, 20+(r-si[0])*sc
    rr,cc=np.mgrid[0:N,0:N]; X,Y=tx(rr,cc)
    mask=in_hex(X.ravel(),Y.ravel()).reshape(g.shape)
    top=g.max(); low=g[mask].min()
    thin=nice((top-low)/(nlines+0.5)/sub); step=thin*sub
    levels=np.arange(math.floor(top/thin)*thin,low-thin,-thin)
    if top-levels[0]<step*0.25: levels=levels[1:]
    idx=[abs(l/step-round(l/step))<1e-6 for l in levels]
    paths=[]; polys=[]
    for i,lv in enumerate(levels):
        for cnt in find_contours(g,lv):
            closed=np.allclose(cnt[0],cnt[-1])
            cnt=smooth_line(np.array([tx(r,c) for r,c in cnt]),closed,arc)
            if cnt is None: continue
            cnt=approximate_polygon(cnt,tolerance=tol)
            pts=[tuple(p) for p in cnt]
            if not in_hex(*zip(*pts)).any(): continue
            xs,ys=zip(*pts)
            if closed and max(max(xs)-min(xs),max(ys)-min(ys))<3 and not Path(pts).contains_point(tx(*si)): continue
            d=smooth_path(pts,closed)
            paths.append((i,d,idx[i])); polys.append((i,closed,pts))
    dot=tx(*si)
    return dict(key=key,sub=sub,polys=polys,paths=paths,dot=dot,step=step,levels=[float(l) for l in levels],top=float(top))
def tri(cx,cy,r=2.2):
    # upright summit triangle centred on the summit
    return "M"+"L".join(f"{cx+r*math.sin(math.radians(120*k)):.2f} {cy+0.15-r*math.cos(math.radians(120*k)):.2f}" for k in range(3))+"z"
def hexm(cx,cy,r=1.6):
    return "M"+"L".join(f"{cx+r*math.sin(math.radians(60*k)):.2f} {cy-r*math.cos(math.radians(60*k)):.2f}" for k in range(6))+"z"
def svg(m,marker="tri",uid=None,frame=1.8,color="#1f2326",grey="#9ea5a9",w_idx=0.9,w_int=0.5):
    uid=uid or m['key']
    cx,cy=m['dot']; P=m['paths']; ring=''
    if marker=="ring":
        # highest closed contour around the summit, drawn in red
        cand=[(i,j) for j,(i,cl,pts) in enumerate(m['polys']) if cl and Path(pts).contains_point((cx,cy)) and max(np.ptp([p[0] for p in pts]),np.ptp([p[1] for p in pts]))>=4]
        if cand:
            j=min(cand)[1]; ring=f'<path d="{P[j][1]}" stroke="{RED}" stroke-width="{w_idx*1.15:.2f}"/>'
            rp=Path(m['polys'][j][2]); li=m['polys'][j][0]
            # drop the red ring and any higher contours inside it, so the summit stays clean
            P=[p for q,(p,(i,cl,pts)) in enumerate(zip(P,m['polys'])) if q!=j and not (i<li and rp.contains_points(pts).all())]
    thin="".join(f'<path d="{d}"/>' for i,d,ix in P if not ix)
    bold="".join(f'<path d="{d}"/>' for i,d,ix in P if ix)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 40 40" aria-hidden="true"><defs><clipPath id="hx-{uid}"><path d="{HEX}"/></clipPath></defs>'
     f'<g fill="none" stroke-linecap="round" stroke-linejoin="round"><g clip-path="url(#hx-{uid})"><g stroke="{grey}" stroke-width="{w_int}">{thin}</g><g stroke="{color}" stroke-width="{w_idx}">{bold}</g>{ring}</g>'
     f'<path d="{HEX}" stroke="{color}" stroke-width="{frame}"/></g>'+('</svg>' if marker=="ring" else f'<path d="{tri(cx,cy) if marker=="tri" else hexm(cx,cy)}" fill="{RED}" stroke="#ffffff" stroke-width="0.8" stroke-linejoin="round" paint-order="stroke"/></svg>'))
if __name__=='__main__':
    out=sys.argv[1]; os.makedirs(out,exist_ok=True); meta={}
    for k in list(PEAKS)+['made-up']:
        g=made_up() if k=='made-up' else np.load(f'/tmp/dem/{k}.npy')
        m=make(k,g)
        open(f'{out}/{k}.svg','w').write(svg(m))
        meta[k]=dict(name='Made-up peak' if k=='made-up' else PEAKS[k][0],step=m['step'],top=round(m['top']),nlines=len(m['levels']),step_thin=m['step']//m['sub'])
        print(k,meta[k],len(m['paths']))
    json.dump(meta,open(f'{out}/meta.json','w'),indent=1)
