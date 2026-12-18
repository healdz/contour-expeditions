import math, io, os, sys, json, urllib.request, numpy as np
from PIL import Image
PEAKS = {
 # key: (name, lat, lon, half-width km, zoom)
 'sopris':   ('Mt Sopris', 39.2614, -107.1640, 4.5, 13),
 'capitol':  ('Capitol Peak', 39.1503, -107.0829, 3.0, 14),
 'maroon':   ('Maroon Bells', 39.0730, -106.9885, 2.6, 14),
 'pyramid':  ('Pyramid Peak', 39.0716, -106.9502, 2.6, 14),
 'chimborazo':('Chimborazo', -1.4693, -78.8169, 9.0, 12),
 'denali':   ('Denali', 63.0692, -151.0070, 9.0, 12),
 'rainier':  ('Mt Rainier', 46.8529, -121.7604, 11.0, 12),
 'yotei':    ('Mt Yotei', 42.8270, 140.8113, 5.5, 13),
 'matterhorn':('Matterhorn', 45.9763, 7.6586, 3.2, 14),
 'cotopaxi': ('Cotopaxi', -0.6810, -78.4377, 8.0, 12),
 'teton':   ('Grand Teton', 43.7410, -110.8024, 3.0, 14),
 'yerupaja': ('Yerupajá', -10.2667, -76.9053, 4.0, 13),
}
def tile_xy(lat, lon, z):
    n=2**z; x=(lon+180)/360*n; y=(1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n; return x,y
def fetch(z,x,y):
    p=f'/tmp/tiles/{z}_{x}_{y}.png'
    if not os.path.exists(p):
        os.makedirs('/tmp/tiles',exist_ok=True)
        d=urllib.request.urlopen(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png',timeout=30).read()
        open(p,'wb').write(d)
    a=np.asarray(Image.open(p).convert('RGB')).astype(np.float64)
    return a[...,0]*256+a[...,1]+a[...,2]/256-32768
def grid(lat,lon,hw,z,N=360):
    # sample a square of +-hw km centered on (lat,lon), N x N, north up
    dlat=hw/111.32; dlon=hw/(111.32*math.cos(math.radians(lat)))
    lats=np.linspace(lat+dlat,lat-dlat,N); lons=np.linspace(lon-dlon,lon+dlon,N)
    LON,LAT=np.meshgrid(lons,lats)
    n=2**z; X=(LON+180)/360*n*256; Y=(1-np.arcsinh(np.tan(np.radians(LAT)))/np.pi)/2*n*256
    tx0,tx1=int(X.min()//256),int(X.max()//256); ty0,ty1=int(Y.min()//256),int(Y.max()//256)
    mos=np.zeros(((ty1-ty0+1)*256,(tx1-tx0+1)*256))
    for ty in range(ty0,ty1+1):
        for tx in range(tx0,tx1+1):
            mos[(ty-ty0)*256:(ty-ty0+1)*256,(tx-tx0)*256:(tx-tx0+1)*256]=fetch(z,tx,ty)
    from scipy.ndimage import map_coordinates
    return map_coordinates(mos,[Y-ty0*256,X-tx0*256],order=1)
if __name__=='__main__':
    os.makedirs('/tmp/dem',exist_ok=True)
    only=sys.argv[1:]
    for k,(nm,la,lo,hw,z) in PEAKS.items():
        if only and k not in only: continue
        g=grid(la,lo,hw,z); np.save(f'/tmp/dem/{k}.npy',g)
        i=np.unravel_index(g.argmax(),g.shape)
        print(k, round(g.max()), 'summit px', i)
