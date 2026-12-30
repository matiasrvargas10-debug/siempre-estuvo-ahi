import bpy,numpy as np,math,random
from scipy.ndimage import map_coordinates
from mathutils import Vector
_r=np.random.default_rng(7); _V=_r.random((64,64,64)).astype(np.float32)
def vn(p,f):
    q=(p*f).T; return map_coordinates(_V,q,order=1,mode='grid-wrap')*2-1
def fbm(p,f=1.,o=4,g=.5):
    a=1.;s=0.;t=0.
    for i in range(o): s=s+a*vn(p+17.3*i,f); t+=a; a*=g; f*=2.03
    return s/t
from scipy.spatial import cKDTree as _KD
_fr=np.random.default_rng(21); _FP=_fr.uniform(0,16,(26000,3)); _FG=_fr.normal(size=(26000,3)); _FO=_fr.normal(size=26000); _FT=_KD(_FP,boxsize=16)
def facet(p,f=1.):
    '''caras planas de piedra arrancada'''
    q=p*f+.18*np.stack([fbm(p*1.7+j*5.,1.,2) for j in range(3)],1); q=np.mod(q,16.); d,k=_FT.query(q,workers=2); dv=np.mod(q-_FP[k]+8,16.)-8; return .5*_FO[k]+np.einsum('ij,ij->i',dv,_FG[k])*.9
def reset(engine_samples=24,w=720,h=1280):
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene
    s.render.engine='CYCLES'; c=s.cycles; c.device='CPU'; c.samples=engine_samples; c.use_adaptive_sampling=True; c.adaptive_threshold=.04
    c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=1; c.diffuse_bounces=1; c.glossy_bounces=1; c.transmission_bounces=0; c.use_light_tree=False; c.caustics_reflective=False; c.caustics_refractive=False; c.sample_clamp_indirect=4
    s.render.resolution_x=w; s.render.resolution_y=h; s.render.use_persistent_data=True; s.render.threads_mode='FIXED'; s.render.threads=2
    s.render.image_settings.file_format='JPEG'; s.render.image_settings.quality=95
    s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'
    W=bpy.data.worlds.new('w'); s.world=W; W.use_nodes=True; W.node_tree.nodes['Background'].inputs[0].default_value=(.004,.006,.012,1); W.node_tree.nodes['Background'].inputs[1].default_value=1
    return s
def link(o): bpy.context.scene.collection.objects.link(o); return o
def mesh(name,v,f,mat=None,smooth=True):
    m=bpy.data.meshes.new(name); m.from_pydata(v.tolist() if hasattr(v,'tolist') else v,[],f.tolist() if hasattr(f,'tolist') else f); m.update()
    if smooth: m.polygons.foreach_set('use_smooth',[True]*len(m.polygons))
    o=link(bpy.data.objects.new(name,m))
    if mat: m.materials.append(mat)
    return o
def grid(P,mat,name='g',closed=False,flip=False):
    a,b=P.shape[:2]; I=np.arange(a*b).reshape(a,b)
    if closed: I=np.hstack([I,I[:,:1]])
    F=np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,4)
    if flip: F=F[:,::-1]
    return mesh(name,P.reshape(-1,3),F,mat)
def stone(name='stone',c1=None,c2=(1,1,1),c3=None,scale=1.,bump=.55,rough=.93,tex='rock',vcol=False):
    """textura propia (tex.py) proyectada en caja; color por vértice opcional 'V'"""
    m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree.nodes; L=m.node_tree.links; b=n['Principled BSDF']; b.inputs['Roughness'].default_value=rough; b.inputs['Specular IOR Level'].default_value=.25
    tc=n.new('ShaderNodeTexCoord'); mp=n.new('ShaderNodeMapping'); k=.62*scale; mp.inputs['Scale'].default_value=(k,k,k); L.new(tc.outputs['Object'],mp.inputs['Vector'])
    def img(f,cs):
        i=n.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(f'/home/claude/r3d/{f}.png',check_existing=True); i.image.colorspace_settings.name=cs; i.projection='BOX'; i.projection_blend=.3; L.new(mp.outputs[0],i.inputs[0]); return i.outputs[0]
    v=n.new('ShaderNodeVectorMath'); v.operation='MULTIPLY'; L.new(img(tex+'_c','sRGB'),v.inputs[0]); v.inputs[1].default_value=c2; 
    if vcol:
        at=n.new('ShaderNodeAttribute'); at.attribute_name='V'; v2=n.new('ShaderNodeVectorMath'); v2.operation='MULTIPLY'; L.new(v.outputs[0],v2.inputs[0]); L.new(at.outputs['Color'],v2.inputs[1]); L.new(v2.outputs[0],b.inputs['Base Color'])
    else: L.new(v.outputs[0],b.inputs['Base Color'])
    bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=.055/scale; L.new(img(tex+'_h','Non-Color'),bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal']); return m
def clay(name,c=(.42,.19,.09),c2=None,scale=2.2,rough=.78,bump=.22):
    k=2.0; return stone(name,None,tuple(x*k for x in c),None,scale,bump,rough,'clay')
def plain(name,c,rough=.5,em=0,trans=0,spec=.5):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=rough
    if em: b.inputs['Emission Color'].default_value=(*c,1); b.inputs['Emission Strength'].default_value=em
    return m
def lathe(prof,mat,loc=(0,0,0),n=72,wob=.012,seed=0,rot=None,s=1.):
    pr=np.array(prof,float); t=np.r_[0,np.cumsum(np.hypot(*np.diff(pr,axis=0).T))]; from scipy.interpolate import PchipInterpolator as PI
    u=np.linspace(0,t[-1],90); r=np.maximum(PI(t,pr[:,0])(u),1e-4); z=PI(t,pr[:,1])(u); th=np.linspace(0,2*np.pi,n,endpoint=False)
    P=np.stack([r[:,None]*np.cos(th),r[:,None]*np.sin(th),np.repeat(z[:,None],n,1)],-1); H=pr[:,1].max()
    k=1+wob*fbm(P.reshape(-1,3)/H*2+seed*3.1,1.3,3).reshape(P.shape[:2]); k=k*(1+.0045*np.sin(P[...,2]/H*150)); P[...,:2]*=k[...,None]
    o=grid(P*s,mat,'lathe',closed=True,flip=True); o.location=loc
    if rot: o.rotation_euler=rot
    return o
def ball(r,mat,loc,sq=(1,1,1),seed=0,amp=.05):
    th=np.linspace(0,np.pi,26); ph=np.linspace(0,2*np.pi,36,endpoint=False); T,F=np.meshgrid(th,ph,indexing='ij'); P=np.stack([np.sin(T)*np.cos(F),np.sin(T)*np.sin(F),np.cos(T)],-1)
    P=P*(1+amp*fbm(P.reshape(-1,3)+seed*2.7,1.7,3).reshape(P.shape[:2]))[...,None]*np.array(sq)*r; o=grid(P,mat,'ball',closed=True,flip=False); o.location=loc; return o
def box(c,sz,mat,rot=0,n=14,amp=.012,seed=0):
    vs=[];fs=[];k=0; u=np.linspace(-.5,.5,n)
    for ax in range(3):
        for sg in (-1,1):
            A,B=np.meshgrid(u,u,indexing='ij'); P=np.zeros((n,n,3)); o=[i for i in range(3) if i!=ax]; P[...,ax]=.5*sg; P[...,o[0]]=A; P[...,o[1]]=B
            vs.append(P.reshape(-1,3)); I=np.arange(n*n).reshape(n,n)+k; k+=n*n; fs.append(np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,4))
    V=np.vstack(vs); R=np.linalg.norm(V,axis=1,keepdims=True); V=V*np.array(sz); W=V+np.array(c)
    V=V*(1-0.05*np.clip(R-.72,0,1)/.14)+amp*np.stack([fbm(W+j*9.1+seed,4.,3) for j in range(3)],1)
    o=mesh('box',V+np.array(c),np.vstack(fs),mat); return o
def light(loc,e,col=(1,.67,.40),r=.05):
    l=bpy.data.lights.new('l','POINT'); l.energy=e; l.color=col; l.shadow_soft_size=r; o=link(bpy.data.objects.new('l',l)); o.location=loc; return o
def camera(lens=20):
    c=bpy.data.cameras.new('c'); c.lens=lens; c.sensor_width=36; c.sensor_fit='VERTICAL'; c.sensor_height=36; c.clip_start=.02; o=link(bpy.data.objects.new('c',c)); bpy.context.scene.camera=o; return o
def look(o,p,q,roll=0):
    o.location=p; d=Vector(q)-Vector(p); e=d.to_track_quat('-Z','Y'); o.rotation_mode='QUATERNION'; from mathutils import Quaternion; o.rotation_quaternion=e@Quaternion((0,0,1),roll)
ez=lambda x:(lambda v:v*v*(3-2*v))(min(1,max(0,x)))
lin=lambda x:min(1,max(0,x))
def flick(t,s=0): return 1+.10*math.sin(t*9.1+s)+.07*math.sin(t*14.3+1.7+s)+.05*math.sin(t*5.2+s*2)
def spl(K,t):
    from scipy.interpolate import PchipInterpolator as PI
    K=np.array(K,float); return PI(K[:,0],K[:,1:])(min(max(t,K[0,0]),K[-1,0]))
