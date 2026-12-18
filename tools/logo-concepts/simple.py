import numpy as np, math, json, os, sys
sys.path.insert(0,os.path.dirname(__file__))
import build_logos as B
N=360
y,x=np.mgrid[-1:1:N*1j,-1:1:N*1j]
def bump(cx,cy,sx,sy,h,rot=0,p=2):
    c,s=math.cos(rot),math.sin(rot); u=(x-cx)*c+(y-cy)*s; v=-(x-cx)*s+(y-cy)*c
    return h*np.exp(-(np.abs(u/sx)**p+np.abs(v/sy)**p))
def cone(cx,cy,r,h,sk=(0,0)):
    d=np.hypot(x-cx-sk[0]*(y-cy), y-cy-sk[1]*(x-cx))
    return h*np.clip(1-d/r,0,None)**1.3
T={
 'lone-cone':('Lone cone','A single tidy summit with an off-centre slope, the simplest mark.', lambda: cone(0,0,1.25,1)+0.3*cone(0.25,0.35,0.9,1)),
 'long-ridge':('Long ridge','One summit on a ridge running corner to corner.', lambda: bump(0,0,0.9,0.32,1,0.5,1.6)+0.3*bump(0,0,1.2,0.8,1)),
 'twin-summits':('Twin summits','Two peaks joined by a saddle; the dot sits on the higher one.', lambda: bump(-0.18,-0.12,0.3,0.3,1)+bump(0.28,0.22,0.24,0.24,0.85)+0.2*bump(0.1,0.1,1.2,1.1,1)),
 'steep-face':('Steep face','Lines bunch tight on one side like a north face, then relax.', lambda: bump(0,0,0.6,0.6,1)*np.where(x<0,1,1)+0.0 if False else np.exp(-((np.where(x<0,x/0.35,x/0.95))**2+(y/0.7)**2))),
 'shoulder':('Summit and shoulder','A main peak with a rounded shoulder dropping away.', lambda: bump(0,0,0.5,0.5,1)+bump(-0.42,0.38,0.38,0.3,0.55,0.6)+0.2*bump(0,0,1.2,1.2,1)),
 'horn':('Three-sided horn','Three ridges meet at a sharp summit, like a carved horn.', lambda: sum(bump(0.42*math.cos(a),0.42*math.sin(a),0.6,0.16,0.55,a) for a in [-math.pi/2,math.pi/6,5*math.pi/6])+bump(0,0,0.35,0.35,0.7)),
}
out=sys.argv[1]; os.makedirs(out,exist_ok=True); meta={}
for k,(nm,desc,f) in T.items():
    g=1000+3000*f()
    m=B.make(k,g,nlines=2,sigma=3,tol=0.1,sub=3,arc=0.6)
    open(f'{out}/{k}.svg','w').write(B.svg(m))
    meta[k]=dict(name=nm,desc=desc,step=m['step'],top=0,nlines=len(m['levels']))
    print(k,len(m['levels']),len(m['paths']))
json.dump(meta,open(f'{out}/meta.json','w'),indent=1)
