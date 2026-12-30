"""Eiskante als SVG (Schelf unter Wasser, Abbruch, Schneeflaeche). Schreibt kante.svg"""
import numpy as np
from pathlib import Path
W,H=2400,260; r=np.random.default_rng(7)
def linie(n,amp,seed):
    r=np.random.default_rng(seed); x=np.cumsum(r.gamma(1.4,1,n)); x=x/x[-1]*(W+80)-40; b=np.interp(x,np.linspace(-40,W+40,9),r.uniform(-1,1,9))*amp; return x,b+r.normal(0,amp*.16,n)+np.where(r.random(n)<.12,r.uniform(-.5,.9,n)*amp*.5,0)
x,y=linie(118,46,5); y=y+120
def pfad(x,y): return 'M'+'L'.join(f'{a:.0f} {b:.0f}' for a,b in zip(x,y))+f'L{W+40} {H+4}L-40 {H+4}Z'
sx=x[::2]; schelf=y[::2]-34-np.abs(r.normal(0,16,len(sx))); schelf2=y[::2]-15-np.abs(r.normal(0,7,len(sx)))
wand=y+0; oben=y+13+np.abs(r.normal(0,8,len(x)))+np.where(r.random(len(x))<.15,14,0)
fac=''.join(f'<path d="M{x[i]:.0f} {y[i]:.0f}L{x[i+1]:.0f} {y[i+1]:.0f}L{x[i+1]:.0f} {oben[i+1]:.0f}L{x[i]:.0f} {oben[i]:.0f}Z" fill="{["#5f9fc4","#7db6d4","#4b8db6","#97c8df"][r.integers(4)]}"/>' for i in range(len(x)-1))
s=f'<svg class="kante" viewBox="0 0 {W} {H}" preserveAspectRatio="none" aria-hidden="true"><path d="{pfad(sx,schelf)}" fill="#2d86a5" opacity=".38"/><path d="{pfad(sx,schelf2)}" fill="#4fb0c8" opacity=".55"/><path d="{pfad(x,wand)}" fill="#6ea9c9"/>{fac}<path d="{pfad(x,oben)}" fill="#fff"/></svg>'
Path(__file__).with_name('kante.svg').write_text(s); print(len(s))
