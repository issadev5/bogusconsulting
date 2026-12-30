import numpy as np, sys
from PIL import Image; from scipy.ndimage import distance_transform_edt as edt, gaussian_filter
from skimage.graph import MCP_Geometric
sys.path.insert(0,'/tmp/claude-0/s/053035927906/scratchpad/ice/src'); from noise import fbm
a=np.asarray(Image.open('gen/digits.png').convert('L'))>127
sd=edt(a)-edt(~a); R=56; s=np.clip(sd/R*.5+.5,0,1)
im=Image.fromarray((s*255).astype(np.uint8)).resize((2048,1280),Image.BOX); im.save('gen/digits_sdf.png',optimize=True)
# frost: arrival time of crystals growing inwards from the rim (r), sparkle relief (g)
n=512; r=np.random.default_rng(3); X,Y=np.meshgrid(np.linspace(0,1,n),np.linspace(0,1,n)); O=X*0
cost=np.ones((n,n))
g=np.abs(fbm((X,Y,O),9,4,1)); g2=np.abs(fbm((X,Y,O+4),17,3,2)); cost=.10+6*np.clip(g,0,.5)+4*np.clip(g2,0,.5)
# straight crystal needles: cheap paths
from skimage.draw import line
for _ in range(1500):
    x,y=r.uniform(0,n,2); t=r.choice([0,60,120])*np.pi/180+r.normal(0,.16)+ (x+y)*.004; L=r.uniform(12,64); rr,cc=line(int(y),int(x),int(y+np.sin(t)*L),int(x+np.cos(t)*L)); k=(rr>=0)&(rr<n)&(cc>=0)&(cc<n); cost[rr[k],cc[k]]=.035
seeds=[(0,i) for i in range(0,n,1)]+[(n-1,i) for i in range(0,n)]+[(i,0) for i in range(n)]+[(i,n-1) for i in range(n)]
T,_=MCP_Geometric(cost).find_costs(seeds); T=T/np.percentile(T,99.5); T=np.clip(T,0,1)**.8
gx=np.hypot(*np.gradient(T)); rel=np.clip(gx/np.percentile(gx,97),0,1)
Image.fromarray(np.dstack([(T*255).astype(np.uint8),(rel*255).astype(np.uint8),np.zeros((n,n),np.uint8)])).save('gen/frost.png',optimize=True)
