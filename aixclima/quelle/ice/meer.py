"""Meeresoberflaeche von oben, dunkel und ruhig. Aufruf: meer.py <ziel.webp>"""
import numpy as np, sys, os
sys.path.insert(0, os.path.dirname(__file__)); from noise import fbm
from PIL import Image
W,H=1600,2000; y,x=np.mgrid[0:H,0:W].astype(np.float32)/W; z=np.zeros_like(x)
wx=fbm((x*2,y*2,z),1.6,3,3)*.10; wy=fbm((x*2+5,y*2,z),1.6,3,4)*.10; X,Y=x+wx,y+wy
h=0
for i,(f,a,st) in enumerate(((6,1.,1.9),(13,.50,1.6),(29,.24,1.3),(61,.12,1.15),(120,.05,1.))):
    n=fbm((X*f/ (1.),Y*f*st,z+i*3.1),1.0,2,20+i); h=h+a*(1-np.abs(n)*1.8)
gy,gx=np.gradient(h); s=W/1600*7.; nx,ny=-gx*s,-gy*s; nz=1/np.sqrt(nx*nx+ny*ny+1); nx*=nz; ny*=nz
L=np.array([-.55,-.62,.56]); d=np.clip(nx*L[0]+ny*L[1]+nz*L[2],0,1); sp=np.clip(d,0,1)**9
gross=np.clip(.5+fbm((x*1.4,y*1.4,z),1.,3,9)*.9,0,1)
c0=np.array([4,32,47])/255; c1=np.array([14,88,120])/255; c2=np.array([92,176,200])/255
k=np.clip((d-.30)*1.25,0,1)[...,None]; c=c0+(c1-c0)*k*(.55+.85*gross[...,None]); c=c+(c2-c)*(sp*.60*(.30+.9*gross))[...,None]
c+=np.random.default_rng(1).normal(0,.004,(H,W,1)); Image.fromarray((np.clip(c,0,1)*255).astype(np.uint8)).save(sys.argv[1],quality=72,method=6); print(os.path.getsize(sys.argv[1])//1024,'KB')
