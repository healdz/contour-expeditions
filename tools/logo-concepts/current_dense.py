import re
s=open('/tmp/final/current.svg').read()
d0=re.findall(r'<path d="M3 23.5(c[^"]+)"',s)[0]
HEX="M20 3.2 34.6 11.6v16.8L20 36.8 5.4 28.4V11.6z"; RED="#c8553d"
def mk(uid,gap=2.2,between=2,n_bold=3,fill_below=True,red_mid=False):
    step=gap; out_g=[]; out_b=[]
    k=0; y=23.5; bolds=0
    while y<23.5+28:
        is_bold = k%(between+1)==0 and bolds<n_bold
        p=f'<path d="M3 {y:.2f}{d0}"/>'
        if is_bold:
            if red_mid and bolds==1: p=p.replace('<path ','<path stroke="#c8553d" stroke-width="1.0" ')
            out_b.append(p); bolds+=1
        elif bolds<n_bold or fill_below: out_g.append(p)
        k+=1; y+=step
    return (f'<svg viewBox="0 0 40 40" xmlns="http://www.w3.org/2000/svg"><defs><clipPath id="hx-{uid}"><path d="{HEX}"/></clipPath></defs>'
     f'<g fill="none" stroke-linecap="round" stroke-linejoin="round"><g clip-path="url(#hx-{uid})"><g stroke="#8a9196" stroke-width="0.3">{"".join(out_g)}</g><g stroke="#1f2326" stroke-width="0.9">{"".join(out_b)}</g></g>'
     f'<path d="{HEX}" stroke="#1f2326" stroke-width="1.8"/></g>'+('' if red_mid else f'<circle cx="21.5" cy="10.5" r="1.7" fill="{RED}"/>')+'</svg>')
V={'dense-a':dict(gap=2.2,between=2),'dense-b':dict(gap=1.8,between=2),'dense-c':dict(gap=1.6,between=3)}
V.update({'dense-a-red':dict(gap=2.2,between=2,red_mid=True),'dense-b-red':dict(gap=1.8,between=2,red_mid=True),'dense-c-red':dict(gap=1.6,between=3,red_mid=True)})
for k,v in V.items(): open(f'/tmp/final/current-{k}.svg','w').write(mk('cur-'+k,**v))
