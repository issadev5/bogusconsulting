import numpy as np, sys
from PIL import Image
from scipy.ndimage import gaussian_filter
sys.path.insert(0,'src'); from noise import fbm
src,out=sys.argv[1:3]; g=np.load(src); C=g['C'].astype(np.float32); P=g['P'].astype(np.float32); Z=g['Z'].astype(np.float32); N=g['N'].astype(np.float32)
h,w=Z.shape; bg=(Z>500)|~np.isfinite(Z); Z=np.where(bg,30,Z)
ztop,zbot=float(sys.argv[3]),float(sys.argv[4]); yy=np.linspace(ztop,zbot,h)[:,None]*np.ones((1,w)); xx=np.linspace(-2.8,2.8,w)[None]*np.ones((h,1))
def hexl(s): c=np.array([int(s[i:i+2],16)/255 for i in (0,2,4)]); return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
stops=[(.15,'8fdde6'),(-.25,'4fbccf'),(-.8,'1f8fb0'),(-1.6,'0f6389'),(-2.6,'083f60'),(-3.6,'052740'),(-4.4,'041a2d')]
zs=np.array([s[0] for s in stops])[::-1]; cs=np.array([hexl(s[1]) for s in stops])[::-1]
fog=np.stack([np.interp(yy,zs,cs[:,i]) for i in range(3)],-1)
glow=np.exp(-((xx+1.1-.12*(yy))**2)/3.2)*np.exp(np.clip(yy,-9,0)*.55); fog=fog*(1+.55*glow[...,None])
depth=np.clip(-np.where(bg,0,P[...,2]),0,9); path=np.clip(Z-8.0,0,30)
kd=np.array([1.05,.30,.17]); kp=np.array([.55,.15,.09]); T=np.exp(-depth[...,None]*kd-path[...,None]*kp)
pc=(P[...,0]*1.0+P[...,2]*.32,P[...,1]+P[...,2]*.3,P[...,2]*.15)
c1=np.abs(fbm(pc,3.4,2,5)); c2=np.abs(fbm((pc[0]+.3,pc[1]+.2,pc[2]),5.1,2,6)); ca=np.exp(-c1*13)+.7*np.exp(-c2*13); ca=ca*np.clip(N[...,2]*.7+.55,0,1.2)*np.exp(-depth*1.05)
L=C*(1+1.25*ca[...,None])*T*1.35
f=1-np.exp(-path*.20-.0*depth); f=np.clip(f+.05,0,1)[...,None]
rgb=np.where(bg[...,None],fog,L*(1-f)+fog*f)
# distant keels as soft shapes in the haze
for cx,ww,dd,st in ((-2.25,.55,1.5,.30),(2.72,.5,1.2,.26),(-1.35,.22,.7,.14)):
    prof=ww*np.clip(1-(np.clip(-yy,0,None)/dd)**1.6,0,1)**.7*(1+.12*np.sin(yy*9+cx*5)); m=1/(1+np.exp((np.abs(xx-cx-.06*yy)-prof)/.02))*(yy<.02); m=gaussian_filter(m,h/260)*st*np.exp(np.clip(yy,-9,0)*.5); m=np.where(bg,m,0); rgb=rgb*(1-m[...,None])+(fog*np.array([1.05,1.22,1.18])+.05)*m[...,None]
# plankton / fine particles
r=np.random.default_rng(1); pt=np.zeros((h,w),np.float32); n=int(w*h/5200); pt[r.integers(0,h,n),r.integers(0,w,n)]=r.uniform(.2,1,n)**3; pt=gaussian_filter(pt,w/2560*1.1); pt/=pt.max(); rgb=rgb+pt[...,None]*fog*.9
s=np.clip(rgb,0,1); s=np.where(s<=.0031308,s*12.92,1.055*s**(1/2.4)-.055); s+=r.uniform(-1,1,(h,w,1))/255*1.2
Image.fromarray((np.clip(s,0,1)*255+.5).astype(np.uint8)).save(out)
