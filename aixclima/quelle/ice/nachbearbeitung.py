"""Rendert -> Web-Bilder. Aufruf: nachbearbeitung.py <render-ordner> <ziel> [namen...]"""
import numpy as np, sys, os
from PIL import Image
from scipy.ndimage import gaussian_filter
R,Z=sys.argv[1:3]; nur=set(sys.argv[3:]); w=lambda n: not nur or n in nur
def rd(p): 
    im=Image.open(p); a=np.asarray(im).astype(np.float32); return a/(65535. if a.max()>255 else 255.)
def save(a,p,size=None,q=82,**k):
    im=Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8)); 
    if size: im=im.resize(size,Image.LANCZOS)
    im.save(p,quality=q,method=6,**k); print(p,im.size,os.path.getsize(p)//1024,'KB')
def grade(a,kon=1.10,sat=1.16,licht=1.0,gamma=1.0):
    a=np.clip(a*licht,0,1)**gamma; l=(a@np.array([.3,.59,.11],np.float32))[...,None]; a=l+(a-l)*sat; return np.clip((a-.5)*kon+.5+.015,0,1)
if w('oben'):
    a=grade(rd(f'{R}/final/above.png')[...,:3],1.10,1.18,1.04); save(a,f'{Z}/eis-oben.webp',q=86)
if w('maske'):
    import OpenEXR
    ch={k:v for p in OpenEXR.File(f'{R}/final/above.exr').parts for k,v in p.channels.items()}
    g=lambda n: np.nan_to_num(ch['ViewLayer.'+n].pixels.astype(np.float32),nan=0,posinf=1e4)
    D,x,y,z=g('Depth.Z'),g('Position.X'),g('Position.Y'),g('Position.Z'); h,wd=D.shape
    near=((D<13)&(D>0)&(z>.045)).astype(np.float32); rows=np.linspace(3.35,-.45,h)[:,None]*np.ones((1,wd)); water=((D<900)&(D>0)&(z<.045)&(rows<.225)).astype(np.float32)
    dep=np.where(D>900,0,np.clip(1-(D-6)/40,.05,1))*1.; dep=gaussian_filter(dep,6)
    m=np.dstack([gaussian_filter(near,.7),dep,gaussian_filter(water,1.2)]); save(m,f'{Z}/eis-maske.webp',(1600,round(1600*h/wd)),q=88)
if w('unten') and os.path.exists(f'{R}/final/under_c.png'): save(grade(rd(f'{R}/final/under_c.png'),1.10,1.08,.90,1.06),f'{Z}/eis-unten.webp',(2200,round(2200*2012/2560)),q=84)
for i in range(1,7):
    if w('schollen') and os.path.exists(f'{R}/assets/floe{i}.png'):
        a=rd(f'{R}/assets/floe{i}.png'); c=a[...,:3]; l=c.max(-1,keepdims=True); up=np.clip((l-.45)/.3,0,1); c=c*(1+.24*up); c=c+(np.clip(c,0,1)*np.array([.97,1.0,1.025])-c)*up; save(np.dstack([np.clip(c,0,1),a[...,3]]),f'{Z}/scholle-{i}.webp',q=84,alpha_quality=88)
for n,q in (('dusk','abend'),('duskw','abend-weit'),('pano','pano'),('wall','wand')):
    if w(q) and os.path.exists(f'{R}/final/{n}.png'): save(grade(rd(f'{R}/final/{n}.png')[...,:3],1.10,1.18,1.03),f'{Z}/{q}.webp',q=82)
