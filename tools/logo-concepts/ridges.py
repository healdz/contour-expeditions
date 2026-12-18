import re
HEX="M20 3.2 34.6 11.6v16.8L20 36.8 5.4 28.4V11.6z"; RED="#c8553d"; SKY="#eef0f1"
SH={
 'original':[(3,23.5),(11,16.5),(14.8,19.7),(21.5,10.5),(28.1,17.8),(31.5,15.9),(37,20.5)],
 'twin':[(3,24),(9.5,17.5),(13.5,13),(17,17.5),(20,15.5),(25,10.5),(30.5,17.5),(37,21)],
 'volcano':[(3,26),(9,21.5),(15,15),(19,11),(23,11),(27,15),(31,21),(37,25)],
 'shoulder':[(3,21),(8,18.5),(12,19.5),(16,15.5),(19,15.8),(25,10),(30.5,16.5),(37,21.5)],
 'range':[(3,21.5),(7.5,16.5),(11,19.5),(15.5,13.5),(19,17),(23.5,10.5),(28,17),(32,14),(37,19)],
}
def pts_off(P,dy): 
    P=[(-2,P[0][1])]+P+[(42,P[-1][1])]
    return [(x,y+dy) for x,y in P]
def path(P,mode,t=1.0):
    if mode=='straight':
        return "M"+" L".join(f"{x:.2f} {y:.2f}" for x,y in P)
    d=f"M{P[0][0]:.2f} {P[0][1]:.2f}"
    for i in range(len(P)-1):
        p0=P[i-1] if i>0 else P[i]; p1=P[i]; p2=P[i+1]; p3=P[i+2] if i+2<len(P) else p2
        c1=(p1[0]+(p2[0]-p0[0])/6*t, p1[1]+(p2[1]-p0[1])/6*t); c2=(p2[0]-(p3[0]-p1[0])/6*t, p2[1]-(p3[1]-p1[1])/6*t)
        d+=f" C{c1[0]:.2f} {c1[1]:.2f} {c2[0]:.2f} {c2[1]:.2f} {p2[0]:.2f} {p2[1]:.2f}"
    return d
def mk(uid,shape,mode='curve',t=1.0,gap=2.2,between=2,n_bold=3):
    P=SH[shape]; g=[]; b=[]; bolds=0; k=0; dy=0
    while dy<30:
        d=path(pts_off(P,dy),mode,t)
        if k%(between+1)==0 and bolds<n_bold:
            col,w=(RED,1.0) if bolds==1 else ("#1f2326",0.9)
            b.append(f'<path d="{d}" stroke="{col}" stroke-width="{w}"/>'); bolds+=1
        else: g.append(f'<path d="{d}"/>')
        k+=1; dy+=gap
    top=path(pts_off(P,0),mode,t)
    sky=f'<path d="{top} V-1 H-2 Z" fill="{SKY}" stroke="none"/>'
    join='miter' if mode=='straight' else 'round'
    return (f'<svg viewBox="0 0 40 40" xmlns="http://www.w3.org/2000/svg"><defs><clipPath id="hx-{uid}"><path d="{HEX}"/></clipPath></defs>'
     f'<g fill="none" stroke-linecap="round" stroke-linejoin="{join}"><g clip-path="url(#hx-{uid})">{sky}<g stroke="#8a9196" stroke-width="0.3">{"".join(g)}</g>{"".join(b)}</g>'
     f'<path d="{HEX}" stroke="#1f2326" stroke-width="1.8" stroke-linejoin="round"/></g></svg>')
out={}
for s in ['twin','volcano','shoulder','range']: out[f'ridge-{s}']=mk(f'rg-{s}',s,t=0.55)
out['ridge-original-soft']=mk('rg-orig-soft','original',t=0.45)
out['ridge-original-straight']=mk('rg-orig-straight','original',mode='straight')
for k,v in out.items(): open(f'/tmp/final/{k}.svg','w').write(v)
print(list(out))
