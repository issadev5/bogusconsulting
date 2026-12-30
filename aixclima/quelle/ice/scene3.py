import bpy, numpy as np, sys, math, argparse
from mathutils import Vector
p=argparse.ArgumentParser(); p.add_argument('--mode',default='above'); p.add_argument('--w',type=int,default=640); p.add_argument('--h',type=int,default=400)
p.add_argument('--spp',type=int,default=24); p.add_argument('--out',default='out/t.png'); p.add_argument('--cam',default='0,-9.5,.55'); p.add_argument('--look',default='0,0,.55')
p.add_argument('--lens',type=float,default=40); p.add_argument('--shifty',type=float,default=0); p.add_argument('--sun',default='14,-52'); p.add_argument('--threads',type=int,default=0)
p.add_argument('--rot',type=float,default=0); p.add_argument('--exposure',type=float,default=0); p.add_argument('--exr',default=''); p.add_argument('--hazeC',default='.55,.66,.76'); p.add_argument('--extras',type=int,default=1); p.add_argument('--keel',default='out/keel.npz'); p.add_argument('--haze',type=float,default=.011); p.add_argument('--clouds',type=float,default=.75); p.add_argument('--sunE',type=float,default=3.4); p.add_argument('--sunC',default='1,.84,.66'); p.add_argument('--skyE',type=float,default=.11)
a=p.parse_args()
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
sc.render.engine='CYCLES'; cy=sc.cycles; cy.device='CPU'; cy.samples=a.spp; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.03; cy.use_denoising=True
cy.max_bounces=8; cy.transparent_max_bounces=8; cy.caustics_reflective=False; cy.caustics_refractive=False
if a.threads: sc.render.threads_mode='FIXED'; sc.render.threads=a.threads
sc.render.resolution_x=a.w; sc.render.resolution_y=a.h; sc.render.resolution_percentage=100
def nodes(m): m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); return nt
def N(nt,t,**k):
    n=nt.nodes.new(t)
    for kk,v in k.items():
        if kk.startswith('i_'): n.inputs[kk[2:].replace('_',' ')].default_value=v
        else: setattr(n,kk,v)
    return n
def mesh(name,V,F,smooth=True):
    me=bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co',V.astype(np.float32).ravel())
    k=F.shape[1]; me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.astype(np.int32).ravel())
    me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,F.size,k,dtype=np.int32)); me.update(calc_edges=True)
    if smooth: me.polygons.foreach_set('use_smooth',np.ones(len(F),bool))
    me.validate(); o=bpy.data.objects.new(name,me); sc.collection.objects.link(o); return o
# ---------- ice
def ice(name='ice',bump=.35):
    m=bpy.data.materials.new(name); nt=nodes(m); L=nt.links.new
    out=N(nt,'ShaderNodeOutputMaterial'); b=N(nt,'ShaderNodeBsdfPrincipled'); L(b.outputs[0],out.inputs[0])
    geo=N(nt,'ShaderNodeNewGeometry'); sep=N(nt,'ShaderNodeSeparateXYZ'); L(geo.outputs['Normal'],sep.inputs[0])
    snow=N(nt,'ShaderNodeMapRange'); snow.inputs[1].default_value=.35; snow.inputs[2].default_value=.72; L(sep.outputs[2],snow.inputs[0])
    ao=N(nt,'ShaderNodeAmbientOcclusion',samples=6); ao.inputs['Distance'].default_value=.28
    aor=N(nt,'ShaderNodeMapRange'); aor.inputs[1].default_value=.25; aor.inputs[2].default_value=.95; L(ao.outputs['AO'],aor.inputs[0])
    tc=N(nt,'ShaderNodeTexCoord'); mp=N(nt,'ShaderNodeMapping'); mp.inputs['Rotation'].default_value=(.06,.2,0); L(tc.outputs['Object'],mp.inputs[0])
    st=N(nt,'ShaderNodeTexWave',bands_direction='Z'); st.inputs['Scale'].default_value=5.5; st.inputs['Distortion'].default_value=9; st.inputs['Detail'].default_value=3; L(mp.outputs[0],st.inputs[0])
    c1=N(nt,'ShaderNodeMix',data_type='RGBA'); c1.inputs[6].default_value=(.13,.42,.66,1); c1.inputs[7].default_value=(.74,.87,.95,1); L(aor.outputs[0],c1.inputs[0])
    c15=N(nt,'ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY'); c15.inputs[0].default_value=.10; L(c1.outputs[2],c15.inputs[6]); L(st.outputs['Color'],c15.inputs[7])
    c2=N(nt,'ShaderNodeMix',data_type='RGBA'); c2.inputs[7].default_value=(.93,.955,.98,1); L(snow.outputs[0],c2.inputs[0]); L(c15.outputs[2],c2.inputs[6])
    L(c2.outputs[2],b.inputs['Base Color'])
    b.inputs['Subsurface Weight'].default_value=.55; b.inputs['Subsurface Radius'].default_value=(.25,.62,1.); b.inputs['Subsurface Scale'].default_value=.07
    ro=N(nt,'ShaderNodeMapRange'); ro.inputs[3].default_value=.36; ro.inputs[4].default_value=.85; L(snow.outputs[0],ro.inputs[0]); L(ro.outputs[0],b.inputs['Roughness'])
    b.inputs['IOR'].default_value=1.31
    n1=N(nt,'ShaderNodeTexNoise'); n1.inputs['Scale'].default_value=16; n1.inputs['Detail'].default_value=9; n1.inputs['Roughness'].default_value=.62; L(tc.outputs['Object'],n1.inputs[0])
    vo=N(nt,'ShaderNodeTexVoronoi',feature='DISTANCE_TO_EDGE'); vo.inputs['Scale'].default_value=9; L(n1.outputs['Color'],vo.inputs[0]) if False else L(tc.outputs['Object'],vo.inputs[0])
    vr=N(nt,'ShaderNodeMapRange'); vr.inputs[2].default_value=.05; L(vo.outputs[0],vr.inputs[0])
    ad=N(nt,'ShaderNodeMath',operation='MULTIPLY_ADD'); ad.inputs[1].default_value=.22; L(vr.outputs[0],ad.inputs[0]); L(n1.outputs[0],ad.inputs[2])
    bu=N(nt,'ShaderNodeBump'); bu.inputs['Strength'].default_value=bump; bu.inputs['Distance'].default_value=.05; L(ad.outputs[0],bu.inputs['Height']); L(bu.outputs[0],b.inputs['Normal'])
    return m

top=np.load('out/top.npz'); keel=np.load(a.keel)
def put(name,src,loc,rot,sc_,mat):
    o=src if name is None else bpy.data.objects.new(name,src.data)
    if name: sc.collection.objects.link(o)
    o.location=loc; o.rotation_euler=(0,0,math.radians(rot)); o.scale=(sc_,)*3 if not isinstance(sc_,tuple) else sc_; return o
ICE=ice(); T=mesh('top',top['V'],top['F']); T.data.materials.append(ICE); K=mesh('keel',keel['V'],keel['F']); K.data.materials.append(ICE)
BX=.62; T.location.x=BX; K.location.x=BX; K.location.z=(-.075 if a.mode=='above' else 0); K.scale=(1.07,1.05,1.24)
if a.mode=='above' and a.extras:
    r=np.random.default_rng(5)
    put('b1',T,(-7.4,22,-.05),70,(1.1,1.1,.95),0); put('b2',T,(10.5,27,-.05),190,(1.5,1.5,1.0),0); put('b3',T,(-1.5,40,-.05),130,(1.5,1.5,.8),0); put('b4',T,(-13,38,0),250,(1.7,1.7,1.1),0)
    for k_ in range(46):
        d_=r.uniform(-4.2,9); x_=r.uniform(-1,1)*(2.2+.33*(d_+9.5))
        if abs(x_-BX)<1.7 and -1.7<d_<1.6: continue
        s_=r.uniform(.018,.075)*(1+.5*(d_>1)); put('g%d'%k_,T,(x_,d_,-s_*r.uniform(.35,.8)),r.uniform(0,360),(s_*1.5,s_*1.2,s_*r.uniform(.5,.9)),0)
    # mountain range
    nx,ny=900,160; gx=np.linspace(-52,52,nx); gy=np.linspace(0,26,ny); X,Y=np.meshgrid(gx,gy,indexing='ij')
    sys.path.insert(0,'src'); from noise import fbm
    n=fbm((X,Y,X*0),.055,8,77,.52,ridged=True); n2=fbm((X,Y,X*0+9),.03,3,78)
    H=np.clip((n*.5+.62+.5*n2),0,None)**1.7*7.0*np.clip(Y/9,0,1)**.8*(.55+.45*np.sin(X*.07+2.1)**2)-.12
    V=np.stack([X,Y+58,H],-1).reshape(-1,3); I=np.arange(nx*ny).reshape(nx,ny); F=np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,4)
    M=mesh('mt',V,F); mm=bpy.data.materials.new('mt'); nt=nodes(mm); L=nt.links.new; out=N(nt,'ShaderNodeOutputMaterial'); b=N(nt,'ShaderNodeBsdfPrincipled'); L(b.outputs[0],out.inputs[0]); b.inputs['Roughness'].default_value=.9
    g=N(nt,'ShaderNodeNewGeometry'); se=N(nt,'ShaderNodeSeparateXYZ'); L(g.outputs['Normal'],se.inputs[0]); mr=N(nt,'ShaderNodeMapRange'); mr.inputs[1].default_value=.70; mr.inputs[2].default_value=.86; L(se.outputs[2],mr.inputs[0])
    c=N(nt,'ShaderNodeMix',data_type='RGBA'); c.inputs[6].default_value=(.10,.13,.17,1); c.inputs[7].default_value=(.88,.92,.97,1); L(mr.outputs[0],c.inputs[0]); L(c.outputs[2],b.inputs['Base Color']); M.data.materials.append(mm)
# ---------- sun + sky
el,az=[math.radians(float(t)) for t in a.sun.split(',')]
w=bpy.data.worlds.new('w'); sc.world=w; nt=nodes(w); L=nt.links.new; wo=N(nt,'ShaderNodeOutputWorld'); bg=N(nt,'ShaderNodeBackground'); L(bg.outputs[0],wo.inputs[0])
sky=N(nt,'ShaderNodeTexSky'); sky.sun_disc=False; sky.sun_elevation=el; sky.sun_rotation=az+math.pi
for k,v in (('air_density',1.0),('ozone_density',2.2),('aerosol_density',.6),('altitude',50)):
    if hasattr(sky,k): setattr(sky,k,v)
bg.inputs[1].default_value=a.skyE
g=N(nt,'ShaderNodeTexCoord'); se=N(nt,'ShaderNodeSeparateXYZ'); L(g.outputs['Generated'],se.inputs[0])
zc=N(nt,'ShaderNodeMath',operation='ADD'); zc.inputs[1].default_value=.09; L(se.outputs[2],zc.inputs[0])
dx=N(nt,'ShaderNodeMath',operation='DIVIDE'); L(se.outputs[0],dx.inputs[0]); L(zc.outputs[0],dx.inputs[1]); dy=N(nt,'ShaderNodeMath',operation='DIVIDE'); L(se.outputs[1],dy.inputs[0]); L(zc.outputs[0],dy.inputs[1])
cb=N(nt,'ShaderNodeCombineXYZ'); L(dx.outputs[0],cb.inputs[0]); L(dy.outputs[0],cb.inputs[1]); mp=N(nt,'ShaderNodeMapping'); mp.inputs['Scale'].default_value=(.55,1.5,1); mp.inputs['Rotation'].default_value=(0,0,.38); mp.inputs['Location'].default_value=(3.3,1.7,0); L(cb.outputs[0],mp.inputs[0])
cn=N(nt,'ShaderNodeTexNoise'); cn.inputs['Scale'].default_value=.62; cn.inputs['Detail'].default_value=12; cn.inputs['Roughness'].default_value=.60; cn.inputs['Distortion'].default_value=.55; L(mp.outputs[0],cn.inputs[0])
cr=N(nt,'ShaderNodeMapRange',interpolation_type='SMOOTHSTEP'); cr.inputs[1].default_value=.46; cr.inputs[2].default_value=.78; cr.inputs[4].default_value=a.clouds; L(cn.outputs[0],cr.inputs[0])
cm=N(nt,'ShaderNodeMix',data_type='RGBA'); L(cr.outputs[0],cm.inputs[0]); L(sky.outputs[0],cm.inputs[6]); cm.inputs[7].default_value=(7.6,7.2,7.0,1); L(cm.outputs[2],bg.inputs[0])
s=bpy.data.lights.new('sun','SUN'); s.energy=a.sunE; s.angle=math.radians(1.2); s.color=[float(t) for t in a.sunC.split(',')]; so=bpy.data.objects.new('sun',s); sc.collection.objects.link(so)
dirv=Vector((math.sin(az)*math.cos(el),-math.cos(az)*math.cos(el) if False else -abs(math.cos(az))*math.cos(el),math.sin(el))); so.rotation_euler=dirv.to_track_quat('Z','Y').to_euler()
if hasattr(sky,'sun_rotation'): sky.sun_rotation=math.atan2(dirv.x,dirv.y)
if a.mode=='under':
    dirv=Vector((-.38,-.50,.78)); so.rotation_euler=dirv.to_track_quat('Z','Y').to_euler(); s.energy=3.2; s.color=(1,1,1); s.angle=.35
    nt.links.remove(bg.inputs[0].links[0]); bg.inputs[0].default_value=(.62,.86,1,1); bg.inputs[1].default_value=.42
# ---------- ocean
if a.mode=='above':
    bpy.ops.mesh.primitive_plane_add(size=1); oc=bpy.context.object; md=oc.modifiers.new('o','OCEAN'); md.geometry_mode='GENERATE'; md.repeat_x=1; md.repeat_y=1; md.resolution=16; md.spatial_size=40; md.wave_scale=.30; md.choppiness=1.0; md.wind_velocity=6; md.wave_scale_min=.02; md.random_seed=4
    k=.085; oc.scale=(k,k,k); oc.location=(0,0,0); bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(oc.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(oc)
    co_=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',co_); print('tile',co_.reshape(-1,3).min(0),co_.reshape(-1,3).max(0)); me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool))
    tl=40*k; oc=bpy.data.objects.new('oc0',me)
    for ix in range(-14,15):
        for iy in range(-4,19):
            if abs(ix)*tl>8+ (iy*tl+12)*.5: continue
            o=bpy.data.objects.new('oc',me); sc.collection.objects.link(o); o.scale=(k,k,k); o.location=(ix*tl,iy*tl,0)
    m=bpy.data.materials.new('sea'); nt=nodes(m); L=nt.links.new; out=N(nt,'ShaderNodeOutputMaterial'); b=N(nt,'ShaderNodeBsdfPrincipled'); L(b.outputs[0],out.inputs[0])
    b.inputs['Base Color'].default_value=(.004,.035,.062,1); b.inputs['Roughness'].default_value=.07; b.inputs['IOR'].default_value=1.33
    tc=N(nt,'ShaderNodeNewGeometry'); n1=N(nt,'ShaderNodeTexNoise'); n1.inputs['Scale'].default_value=9; n1.inputs['Detail'].default_value=6; L(tc.outputs['Position'],n1.inputs[0])
    bu=N(nt,'ShaderNodeBump'); bu.inputs['Strength'].default_value=.22; bu.inputs['Distance'].default_value=.03; L(n1.outputs[0],bu.inputs['Height']); L(bu.outputs[0],b.inputs['Normal'])
    oc.data.materials.append(m)
c=bpy.data.cameras.new('c'); c.lens=a.lens; c.sensor_fit='HORIZONTAL'; c.shift_y=a.shifty*a.w/max(a.w,a.h) if False else a.shifty; c.clip_end=2000; co=bpy.data.objects.new('c',c); sc.collection.objects.link(co); sc.camera=co
co.location=[float(t) for t in a.cam.split(',')]; co.rotation_euler=(Vector([float(t) for t in a.look.split(',')])-co.location).to_track_quat('-Z','Y').to_euler()
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=a.exposure
vl=sc.view_layers[0]; vl.use_pass_z=True; vl.use_pass_position=True; vl.use_pass_normal=True
import os,OpenEXR
ex=os.path.abspath(a.out.replace('.png','.exr')); sc.render.filepath=ex; ims=sc.render.image_settings
if hasattr(ims,'media_type'): ims.media_type='MULTI_LAYER_IMAGE'
ims.file_format='OPEN_EXR_MULTILAYER'; ims.color_depth='16'; bpy.ops.render.render(write_still=True)
def tonemap(rgb,path):
    h,w_=rgb.shape[:2]; im=bpy.data.images.new('o',w_,h,float_buffer=True,alpha=False); im.colorspace_settings.name='Linear Rec.709'
    px=np.ones((h,w_,4),np.float32); px[...,:3]=rgb[::-1]; im.pixels.foreach_set(px.ravel())
    if hasattr(ims,'media_type'): ims.media_type='IMAGE'
    ims.file_format='PNG'; ims.color_mode='RGB'; ims.color_depth='16'; im.save_render(os.path.abspath(path),scene=sc)
f=OpenEXR.File(ex); ch={k__:v__ for p__ in f.parts for k__,v__ in p__.channels.items()}; names=list(ch); print(names)
def get(sfx):
    for n_ in names:
        if n_.lower().endswith(sfx.lower()): return ch[n_].pixels
    raise KeyError((sfx,names))
def rgb(k_):
    p_=get(k_) if any(n_.lower().endswith(k_.lower()) for n_ in names) else None
    if p_ is not None and p_.ndim==3: return p_[...,:3].astype(np.float32)
    return np.stack([get(k_+'.'+c_) for c_ in ('RGB' if 'ombined' in k_ else 'XYZ')],-1).astype(np.float32)
C=rgb('Combined'); 
try: Z=get('Depth.Z')
except KeyError:
    try: Z=get('Depth.V')
    except KeyError: print(names); raise
Z=Z.astype(np.float32); Z=Z[...,0] if Z.ndim==3 else Z
if a.mode=='above':
    h=1-np.exp(-np.clip(Z-9,0,120)*a.haze); h[Z>900]=0; hc=np.array([float(t) for t in a.hazeC.split(',')]); C=C*(1-h[...,None])+hc*h[...,None]
    np.save(a.out.replace('.png','_z.npy'),Z.astype(np.float16)); tonemap(C,a.out)
else:
    P=rgb('Position'); Nn=rgb('Normal'); np.savez(a.out.replace('.png','_g.npz'),C=C.astype(np.float16),P=P.astype(np.float16),N=Nn.astype(np.float16),Z=Z.astype(np.float16)); tonemap(C,a.out)
