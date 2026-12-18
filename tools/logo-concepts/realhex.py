import numpy as np, sys, os
sys.path.insert(0,'/root/logo')
import build_logos as B
out=sys.argv[1]; os.makedirs(out,exist_ok=True)
for k in ['chimborazo','sopris','rainier']:
    m=B.make(k,np.load(f'/tmp/dem/{k}.npy'))
    open(f'{out}/{k}-hex.svg','w').write(B.svg(m,marker='hex',uid=k+'-hex'))
