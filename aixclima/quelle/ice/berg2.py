import numpy as np, sys
from multiprocessing import Pool
from skimage import measure
from scipy.spatial import cKDTree
from noise import fbm
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
def chunk(X,Y,Z,cx,cy,rx,ry,top,tilt,seed,n=11,lean=.16):
    r=np.random.default_rng(seed); d=None
    for i in range(n):
        a=2*np.pi*(i+r.uniform(-.35,.35))/n; nx,ny=np.cos(a),np.sin(a); nz=r.uniform(.02,lean*2); off=r.uniform(.8,1.08)
        q=((X-cx)*nx/rx+(Y-cy)*ny/ry-off)*min(rx,ry)+Z*nz; d=q if d is None else np.maximum(d,q)
    return np.maximum(d,Z-top-tilt[0]*(X-cx)-tilt[1]*(Y-cy))
def facets(P,scale,seed,amp,tilt):
    r=np.random.default_rng(seed); n=int(9*scale**3*3.2*1.0/ (1.0)); n=min(n,60000)
    lo=np.array([-2.,-1.7,-3.4]); hi=np.array([2.,1.7,1.8]); s=r.uniform(lo,hi,(n,3)); _,i=cKDTree(s).query(P,workers=1)
    nr=r.normal(size=(n,3)); nr/=np.linalg.norm(nr,axis=1)[:,None]; h=r.uniform(-1,1,n)
    return (amp*h[i]+tilt*np.einsum('ij,ij->i',P-s[i],nr[i])).astype(np.float32)
def field(args):
    x,y,z=args; X,Y,Z=np.meshgrid(x,y,z,indexing='ij'); Xm=-X
    w1=fbm((X,Y,Z),1.1,3,1); w2=fbm((X,Y,Z),1.1,3,2); Xw=Xm+.13*w1; Yw=Y+.13*w2
    a=chunk(Xw,Yw,Z,-.46,.05,.50,.50,1.40,(.62,-.15),3,9,.17)
    a2=chunk(Xw,Yw,Z,-.86,-.06,.40,.42,.86,(-.42,.2),8,8,.12)
    b=chunk(Xw,Yw,Z,.42,.12,.66,.50,.60,(-.16,.12),5,10,.07)
    c=chunk(Xw,Yw,Z,1.16,-.02,.50,.46,.40,(-.16,.2),6,9,.06)
    top=smin(smin(a,a2,.03),smin(b,c,.03),.04)
    hole=np.sqrt(((Xw-.80)/.21)**2+((Z-.02)/.36)**2)-1; top=np.maximum(top,-hole*.21); top=np.maximum(top,-(Z+.30))
    zz=np.clip(-Z,0,None)
    # massive keel: widest just below the surface, broken steps, tapering to an off-centre tip
    t=np.clip(zz/3.25,0,1); prof=1.62+.42*np.sin(np.clip(zz/.95,0,1)*np.pi*.62)-.12*np.clip(zz/.95,0,1)-1.88*np.clip((zz-.5)/2.75,0,1)**1.05
    prof=np.maximum(prof,.02); cx=-.06-.30*t-.18*t*t
    ang=np.arctan2(Yw,Xw-cx); rr=np.sqrt((Xw-cx)**2+(Yw*1.32)**2)
    lob=1+.13*np.sin(ang*3+1.1+zz*.9)+.08*np.sin(ang*5-.6-zz*1.7)+.04*np.sin(ang*9+zz*2.3)
    keel=(rr-prof*lob)*.78
    for (nx,ny,nz,o) in ((.86,-.36,-.36,1.62),(-.80,-.42,-.42,1.66),(.52,-.70,-.50,1.52),(-.28,-.80,-.53,1.40),(.70,-.20,-.68,2.05),(-.62,-.15,-.77,2.25),(.1,-.62,-.78,2.10)):
        keel=np.maximum(keel,(Xw-cx*.6)*nx+Yw*ny+Z*nz-o*1.0)
    keel=np.maximum(keel,Z+.05+.05*w2)
    d=smin(top,keel,.07); m=np.abs(d)<.2
    P=np.stack([X[m],Y[m],Z[m]],1); q=(P[:,0],P[:,1],P[:,2]); zc=P[:,2]; ab=np.clip((zc+.05)/.1,0,1); w1m=w1[m]; w2m=w2[m]
    cl=fbm(q,3.2,5,21,ridged=True,stretch=(1,1,.25)); ch=fbm(q,2.6,5,22,.55); ck=fbm((q[0]+.3*w2m,q[1],q[2]),1.8,4,23,ridged=True,stretch=(1,1,.4)); fi=fbm(q,14,4,25,.6)
    Pw=P+np.stack([w1m,w2m,w1m*.5],1)*.12; Pw[:,2]*=.62
    f1=facets(Pw,5.2,41,.020,.20); f2=facets(Pw+.012*fi[:,None],13,42,.007,.17)
    st=np.sin((zc-.2*P[:,0]-.1*P[:,1]+.09*w1m+.03*ch)*46)
    A=.020*cl+.022*ch+f1+f2+.045*np.clip(ck-.52,0,1)*2.6+.0016*st+.007*fi
    sc=fbm(q,4.2,3,31); f0=facets(Pw,2.6,51,.055,.24); rg=fbm(q,2.2,4,33,ridged=True,stretch=(1,1,.55)); B=.050*ch-.024*np.abs(sc)*2+.05*w1m+f0+.9*f1+.7*f2+.05*np.clip(rg-.45,0,1)*2.2+.012*cl
    dm=d[m]+A*ab+B*(1-ab)+.04*np.exp(-((zc-.02)/.03)**2); d[m]=dm; d[~m]=np.sign(d[~m])*.2
    return d.astype(np.float32)
def build(v,zr,name,p):
    x=np.arange(-2.55,2.55,v,dtype=np.float32); y=np.arange(-1.9,1.9,v,dtype=np.float32); z=np.arange(*zr,v,dtype=np.float32)
    parts=np.array_split(x,48); D=np.concatenate(p.map(field,[(q,y,z) for q in parts],chunksize=1)); D[[0,-1]]=.2; D[:,[0,-1]]=.2; D[:,:,[0,-1]]=.2
    V,F,_,_=measure.marching_cubes(D,0.,spacing=(v,)*3); V=V+np.array([x[0],y[0],z[0]])
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    n=len(V); e=np.concatenate([F[:,[0,1]],F[:,[1,2]]]); _,lab=connected_components(coo_matrix((np.ones(len(e),np.int8),(e[:,0],e[:,1])),(n,n)),False)
    cnt=np.bincount(lab); keep=cnt[lab]>max(400,cnt.max()*.002); idx=np.cumsum(keep)-1; F=idx[F[keep[F[:,0]]]]; V=V[keep]
    np.savez(f'out/{name}{SUF}.npz',V=V.astype(np.float32),F=F[:,::-1].astype(np.int32)); print(name,V.shape,F.shape,V.min(0),V.max(0),flush=True)
SUF=sys.argv[3] if len(sys.argv)>3 else ''
if __name__=='__main__':
    with Pool(4) as p:
        q=sys.argv[1]=='quick'
        
        if len(sys.argv)<3 or sys.argv[2]!='keel': build(.014 if q else .0068,(-.22,1.75),'top',p)
        build(.02 if q else .011,(-3.4,.12),'keel',p)
