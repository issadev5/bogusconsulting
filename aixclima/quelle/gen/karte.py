import numpy as np, sys, json
sys.path.insert(0,'.'); sys.path.insert(0,'ice'); from noise import fbm; from daten import ORTE; from skimage.measure import find_contours, approximate_polygon
from scipy.ndimage import gaussian_filter
W,H=1200,900; kx=np.cos(np.radians(50.85)); la0,lo0=50.857,6.165; sc=3050
P={n:(W*.46+(lo-lo0)*kx*sc,H*.5-(la-la0)*sc) for n,la,lo in ORTE}
X,Y=np.meshgrid(np.arange(-80,W+81,4.),np.arange(-80,H+81,4.)); O=X*0
d=np.full(X.shape,1e9)
for n,(x,y) in P.items(): d=np.minimum(d,np.hypot(X-x,(Y-y)*1.08)*{'Herzogenrath':.62,'Aachen':.66}.get(n,1.)+(0 if n in('Herzogenrath','Aachen') else 26))
d=gaussian_filter(d,5)+42*fbm((X/300,Y/300,O),.9,4,5)+10*fbm((X/60,Y/60,O),.9,3,6)
farben=['#c3dbe6','#d2e4ec','#dfecf2','#eaf3f7','#f5fafc']; stufen=[168,128,94,64,38]; out=[]
for lv,c in zip(stufen,farben):
    p=''
    for q in find_contours(np.pad(d,1,constant_values=1e4),lv):
        q=approximate_polygon(q,.35)
        if len(q)<8: continue
        p+='M'+'L'.join(f'{(b-1)*4-80:.0f} {(a-1)*4-80:.0f}' for a,b in q)+'Z'
    out.append(f'<path d="{p}" fill="{c}" fill-rule="evenodd"/>')
json.dump(dict(pfade=''.join(out),punkte={k:[round(v[0]),round(v[1])] for k,v in P.items()}),open('gen/karte.json','w')); print({k:[round(v[0]),round(v[1])] for k,v in P.items()},len(''.join(out)))
