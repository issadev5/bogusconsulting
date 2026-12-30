import numpy as np
from scipy.ndimage import map_coordinates
def fbm(P, freq, octaves, seed, gain=.5, ridged=False, stretch=(1,1,1)):
    """P: tuple of broadcastable coord arrays -> float32 fbm approx in [-1,1]"""
    rng=np.random.default_rng(seed); out=0; amp=1; tot=0
    for o in range(octaves):
        g=rng.uniform(-1,1,(32,32,32)).astype(np.float32)
        f=freq*2**o
        c=[ (p*f*s+rng.uniform(0,32)).astype(np.float32) for p,s in zip(P,stretch)]
        n=map_coordinates(g,c,order=1 if o>2 else 2,mode='grid-wrap',prefilter=False)*1.6
        if ridged: n=1-2*np.abs(n)
        out=out+n*amp; tot+=amp; amp*=gain
    return (out/tot).astype(np.float32)
