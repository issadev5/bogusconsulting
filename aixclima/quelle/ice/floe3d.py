import numpy as np, sys
from multiprocessing import Pool
from skimage import measure
sys.path.insert(0,'src'); from noise import fbm
from berg2 import facets
v=.0062
def one(a):
    seed,rx,ry,small=a; r=np.random.default_rng(seed)
    x=np.arange(-1.5,1.5,v,dtype=np.float32); y=np.arange(-1.1,1.1,v,dtype=np.float32); z=np.arange(-.30,.20,v,dtype=np.float32)
    X2,Y2=np.meshgrid(x,y,indexing='ij'); O=X2*0+seed*3.1
    w1=fbm((X2,Y2,O),1.0,6,seed,.55); w2=fbm((X2,Y2,O),1.0,6,seed+50,.55); Xw=X2+.17*w1; Yw=Y2+.17*w2
    d=None; n=r.integers(5,8)
    for i in range(n):
        t=2*np.pi*(i+r.uniform(-.38,.38))/n; q=(Xw*np.cos(t)/rx+Yw*np.sin(t)/ry)-r.uniform(.84,1.04); d=q if d is None else np.maximum(d,q)
    d2=d*ry*.95
    # bites and broken-off pieces along the rim
    b=fbm((X2,Y2,O),2.4,4,seed+3,ridged=True); d2=d2+.05*np.clip(b-.45,0,1)*2*np.exp(-np.abs(d2)/.12)
    crack=np.abs(fbm((X2+.2*w2,Y2,O),.75,4,seed+9)); ck=0*np.exp(-(crack/.012)**2)*np.clip(1-((X2/.95)**2+(Y2/.58)**2),-.0,1)
    ck2=np.exp(-(crack/.012)**2)*(1-np.clip(1-((X2/1.0)**2+(Y2/.62)**2),0,1)**.35)
    calm=np.clip(1-((X2/1.05)**2+(Y2/.66)**2),0,1)**.5
    und=fbm((X2,Y2*1.5,O),1.0,4,seed+20); sas=fbm((X2+.25*w1,Y2*3.4,O),3.2,4,seed+21,.55); rdg=np.clip(fbm((X2+.2*w1,Y2+.2*w2,O),1.2,4,seed+22,ridged=True)-.58,0,1)
    top=.088+.018*und+.0065*sas*(1-.45*calm)+.10*rdg*(1-calm)**1.5-.05*ck2
    led=.055+.05*fbm((X2,Y2,O),1.6,4,seed+31)+.03
    X,Y,Z=np.meshgrid(x,y,z,indexing='ij'); q3=fbm((X,Y,Z*1.6),7,3,seed+40)
    ab=np.maximum(d2[...,None]+.020*q3+.10*np.clip(Z,0,1)*.6, Z-top[...,None])
    be=np.maximum(d2[...,None]-led[...,None]*np.clip(-Z/.05,0,1)+.03*q3+np.clip(-Z-.12,0,1)*.9, Z+.004)
    D=np.minimum(ab,be); m=np.abs(D)<.05; P=np.stack([X[m],Y[m],Z[m]],1); wall=np.clip((top[...,None]*np.ones_like(Z))[m]-P[:,2],0,.02)/.02
    rim=np.exp(-np.clip(-(d2[...,None]*np.ones_like(Z))[m],0,1)/.035); D[m]+=wall*rim*facets(P*np.array([1,1,.8],np.float32),9,seed+60,.012,.22)
    D[[0,-1]]=.1; D[:,[0,-1]]=.1; D[:,:,[0,-1]]=.1
    V,F,_,_=measure.marching_cubes(D,0.,spacing=(v,)*3); V=V+np.array([x[0],y[0],z[0]])
    np.savez(f'out/floe{seed}.npz',V=V.astype(np.float32),F=F[:,::-1].astype(np.int32)); return seed,V.shape,V.min(0),V.max(0)
if __name__=='__main__':
    with Pool(3) as p:
        for r in p.imap(one,[(1,1.22,.84,0),(2,1.20,.88,0),(3,1.24,.86,0),(4,1.2,.86,0),(5,.62,.5,1),(6,.42,.36,1)]): print(r,flush=True)
