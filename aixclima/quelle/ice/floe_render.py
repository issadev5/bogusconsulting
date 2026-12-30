import sys,re; seed=sys.argv[1]; W,H,spp=[int(t) for t in sys.argv[2:5]]; sys.argv=['x','--mode','floe','--w',str(W),'--h',str(H),'--spp',str(spp),'--extras','0','--out',f'out/floe{seed}.png','--cam','0,-1.2,6','--look','0,-.02,0','--lens','70','--sun=27,-55','--sunE','9.5','--sunC','1,.90,.80','--skyE','.21','--keel',f'out/floe{seed}.npz','--threads','3']
s=open('src/scene3.py').read(); s=s.replace("ad.inputs[1].default_value=.22","ad.inputs[1].default_value=.02")
i=s.index("top=np.load('out/top.npz')"); j=s.index("def put("); s=s[:i]+"keel=np.load(a.keel)\n"+s[j:]
s=s.replace("ICE=ice(); T=mesh('top',top['V'],top['F']); T.data.materials.append(ICE); K=mesh(","ICE=ice(bump=.10); K=mesh(")
s=s.replace("BX=.62; T.location.x=BX; K.location.x=BX;","BX=0;"); s=re.sub(r"K\.location\.z=\(.*?\); K\.scale=\(.*?\)","pass",s)
s=s.replace("sc.render.filepath=ex;","sc.render.film_transparent=True; sc.render.filepath=ex;")
k=s.index("C=rgb('Combined')"); s=s[:k]+'''
A=ch['ViewLayer.Combined'].pixels.astype(np.float32); C=A[...,:3]; al=np.clip(A[...,3],0,1); P=rgb('Position'); dep=np.clip(-P[...,2],0,1)
under=np.clip((dep-.004)/.012,0,1)[...,None]; T=np.exp(-dep[...,None]*np.array([26.,5.2,3.6])); sea=np.array([.004,.045,.075])
C2=C*(1-under)+under*((C*.55+.10)*np.array([.55,.98,1.05])*T+sea*(1-T)); fade=1-np.clip((dep-.05)/.13,0,1); a2=al*np.where(dep>.004,fade**1.2,1)
w3=np.exp(-((dep-.004)/.006)**2)[...,None]*(dep>0)[...,None]; C2=C2*(1-.35*w3)+.35*w3*np.array([.5,.8,.85])
tonemap(np.where(al[...,None]>.001,C2/np.maximum(al[...,None],.05),C2)*1.0,a.out)
from PIL import Image
import numpy as _n
im=_n.asarray(bpy.data.images.load(os.path.abspath(a.out)).pixels[:],_n.float32).reshape(a.h,a.w,4)[::-1][...,:3]
Image.fromarray((_n.dstack([im,a2])*255+.5).clip(0,255).astype(_n.uint8)).save(f'assets/floe{SEED}.png')
'''.replace('SEED',seed)
exec(compile(s,'floe','exec'))
