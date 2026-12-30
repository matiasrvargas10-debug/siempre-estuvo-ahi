import sys,os,math,time; sys.path.insert(0,'/home/claude/r3d')
from lib3 import *
import bpy,numpy as np
def section(n,w,h,floor=True):
    """arco cerrado: suelo y paredes con boveda; devuelve (y,z) y normal hacia dentro"""
    sp=h-w/2; pts=[]
    a=np.linspace(-w/2,w/2,60); pts+= [(x,0) for x in a[:-1]]
    pts+=[(w/2,z) for z in np.linspace(0,sp,60)[:-1]]; pts+=[(w/2*math.cos(t),sp+w/2*math.sin(t)) for t in np.linspace(0,math.pi,80)[:-1]]; pts+=[(-w/2,z) for z in np.linspace(sp,0,60)[:-1]]
    p=np.array(pts); d=np.r_[0,np.cumsum(np.hypot(*np.diff(np.vstack([p,p[:1]]),axis=0).T))]; q=np.vstack([p,p[:1]]); u=np.linspace(0,d[-1],n,endpoint=False)
    return np.stack([np.interp(u,d,q[:,0]),np.interp(u,d,q[:,1])],1)
def niche(s,z,s0,z0,w,h):
    """1 dentro de hornacina con arco"""
    x=(s-s0)/(w/2); zz=z-z0; top=h-w/2; ins=np.where(zz<top,1-np.abs(x),1-np.sqrt(x**2+(np.maximum(zz-top,0)/(w/2))**2))*(w/2); ins=np.minimum(ins,zz)
    return np.clip(ins/.035,0,1)
def cross(s,z,s0,zc,L=.255,b=.036):
    d1=np.maximum(np.abs(s-s0)-b,np.abs(z-zc)-L); d2=np.maximum(np.abs(z-(zc+L*.32))-b,np.abs(s-s0)-L*.66); return np.clip(-np.minimum(d1,d2)/.010+.45,0,1)
def corridor(mat,x0,x1,w,h,ns,nt,zf=lambda x:0*x,nich=(),crosses=False,amp=.05,bend=lambda x:0*x):
    sec=section(nt,w,h); X=np.linspace(x0,x1,ns); S=np.repeat(X[:,None],nt,1); Y=np.repeat(sec[None,:,0],ns,0).copy(); Z=np.repeat(sec[None,:,1],ns,0).copy()
    ny=np.where(np.abs(Y)>w/2-1e-3,np.sign(Y),0.); nz=np.where(Z<1e-6,-1.,0.); arc=Z>h-w/2; R=np.hypot(Y,Z-(h-w/2))+1e-6; ny=np.where(arc,Y/R,ny); nz=np.where(arc,(Z-(h-w/2))/R,nz)
    P=np.stack([S,Y,Z],-1).reshape(-1,3); N=fbm(P,1.6,3).reshape(S.shape)*amp+fbm(P+5,7.,4,.55).reshape(S.shape)*amp*.42
    D=N*.75+facet(P,3.1).reshape(S.shape)*amp*.55+facet(P+3,8.).reshape(S.shape)*amp*.16; D=np.where(Z<1e-6,D*.45,D)
    GV=np.zeros(S.shape)
    for (s0,z0,nw,nh,dep,side) in nich:
        m=niche(S,Z,s0,z0,nw,nh)*(np.sign(Y)==side)*(~(Z<1e-6)); D=D*(1-(.93 if crosses else .55)*m)+dep*m
        if crosses: g_=cross(S,Z,s0,z0+nh*.50)*m; D=D+.075*g_; GV=np.maximum(GV,g_)
    Y=Y+ny*D+bend(S); Z=Z+nz*D+zf(S); o=grid(np.stack([S,Y,Z],-1),mat,'corr',closed=True,flip=True)
    if crosses:
        at=o.data.color_attributes.new('V','FLOAT_COLOR','POINT'); k=1-.80*GV.reshape(-1); at.data.foreach_set('color',np.stack([k,k*.95,k*.9,k*0+1],1).astype(np.float32).ravel())
    return o
def blind(mat,x,w,h,z=0,amp=.10,y=0):
    a=np.linspace(-w,w,170); b=np.linspace(-.3,h+.4,200); A,B=np.meshgrid(a,b,indexing='ij'); P=np.stack([0*A+x,A,B],-1).reshape(-1,3); D=fbm(P,1.8,3)*amp+fbm(P+8,7.,4)*amp*.5+facet(P,3.4)*amp*.35
    P[:,0]+=D-.05; P[:,2]+=z; P[:,1]+=y; return grid(P.reshape(170,200,3),mat,'wall',flip=True)
def A():  # escalera, pasillo, muro ciego
    s=reset(SP); st=stone('p1'); st2=stone('p2',None,(.92,.9,.88),scale=1.2); W_,H_=1.02,1.95; run,rise,n=.27,.205,14; Lx=run*n
    zf=lambda x:np.where(x<Lx,-(np.clip(x,-1.2,Lx))*rise/run,-n*rise)
    corridor(st,-1.3,Lx+3.3,W_,H_,980,360,zf,[(Lx+.75,.72,.40,.55,.26,1),(Lx+.75,.72,.40,.55,.26,-1),(Lx+1.65,.72,.40,.55,.26,1),(Lx+1.65,.72,.40,.55,.26,-1),(Lx+2.5,.72,.40,.55,.26,1),(Lx+2.5,.72,.40,.55,.26,-1)])
    for i in range(-3,n): box((i*run+run/2,.0,-i*rise-.13),(run+.05,W_+.12,rise+.12),st2,0,16,.013,i)
    blind(st,Lx+3.2,W_,H_,-n*rise,.12); z0=-n*rise
    c=camera(19); l=light((0,0,0),1); l2=light((0,0,0),1,(1,.42,.12),.12)
    def f(t,T):
        p=t/T; x=float(spl([(0,-.9),(.18,-.1),(.5,2.35),(.68,3.75),(.88,5.0),(1,5.28)],p)[0]); zc=float(np.interp(x,[-1.2,0,Lx,9],[rise/run*1.2,0,z0,z0]))+1.52; bob=.018*math.sin(t*2*math.pi*1.7); lookd=float(np.interp(x,[-1,2.2,3.9,5.3],[-.70,-.66,-.13,-.06]))
        look(c,(x,.03*math.sin(t*5),zc+bob),(x+1,.03*math.sin(t*2.4),zc+bob+lookd),.012*math.sin(t*4))
        l.location=(x+.55,-.27,zc-.05-(.35 if x<3.2 else .12)); l.data.energy=(24+16*ez((p-.55)/.25))*flick(t); l2.location=(x-.1,.2,zc-.2); l2.data.energy=11*flick(t,2)
    return f
def B():  # hornacinas con cruces
    s=reset(SP); st=stone('p1',bump=.6,vcol=True); s0_=stone('p0'); W_,H_=1.25,2.0; N=[(1.0+i*.86,.78,.58,.82,.23,sd) for i in range(6) for sd in(1,-1)]
    corridor(st,-1.2,6.4,W_,H_,1150,430,nich=N,crosses=True,amp=.045); blind(s0_,6.3,W_,H_)
    c=camera(24); l=light((0,0,0),1,r=.035); l2=light((0,0,0),1,(1,.45,.15),.1)
    def f(t,T):
        p=t/T; x=.0+2.05*(.75*p+.25*ez(p)); look(c,(x,-.50,1.36+.012*math.sin(t*9)),(x+.62,.62,1.06),.01*math.sin(t*3)); lx=.55+2.35*(.7*p+.3*ez(p))
        l.location=(lx-.02,-.02,1.52); l.data.energy=21*flick(t)*(.25+.75*ez(t/.7)); l2.location=(x+.2,-.35,.9); l2.data.energy=6.0*flick(t,1)
    return f
JAR=[(0,0),(.10,0),(.13,.03),(.24,.25),(.27,.42),(.22,.60),(.13,.69),(.115,.73),(.15,.765),(.145,.785),(.10,.76),(.10,.70),(.19,.58),(.22,.42),(.0,.40)]
BOWL=[(0,0),(.05,0),(.07,.015),(.13,.06),(.155,.10),(.148,.105),(.12,.07),(0,.03)]
JUG=[(0,0),(.055,0),(.09,.07),(.10,.14),(.07,.21),(.038,.25),(.036,.29),(.052,.31),(.046,.31),(.03,.28),(.06,.2),(0,.1)]
def C():  # sala redonda
    s=reset(SP); st=stone('p1'); fl=stone('fl',None,(.62,.58,.55),scale=1.1); bm=stone('bm',None,(1.0,.97,.93),scale=1.0); R=2.05; zb=1.25
    th=np.linspace(0,2*np.pi,620,endpoint=False); v=np.linspace(0,1,330); prof=[]
    for q in v:
        if q<.42: prof.append((R,zb*q/.42))
        else: a=(q-.42)/.58*math.pi/2; prof.append((max(R*math.cos(a),.002),zb+1.45*math.sin(a)))
    pr=np.array(prof); T_,I=np.meshgrid(th,np.arange(330)); r=pr[I,0]; z=pr[I,1]; P=np.stack([r*np.cos(T_),r*np.sin(T_),z],-1).reshape(-1,3); el=np.where(I<139,0,(I-139)/191.*math.pi/2); D=(fbm(P,1.5,3)*.05+fbm(P+4,7,4,.55)*.018+facet(P,3.)*.022).reshape(r.shape)+np.where(I>=139,.040*np.abs(np.sin(el*2.05/.21*math.pi/2+.25*np.sin(T_*5)))*np.clip(1.25-el,0,1)-.085*np.clip(1-(el-.02)/.05,0,1),0)
    # hueco de entrada en theta=pi (camara)
    k=1+D/np.maximum(r,.3)*np.where(I<139,1,1); ang=np.abs((T_-np.pi)); door=(ang<.27)&(z<1.75); Q=np.stack([r*k*np.cos(T_),r*k*np.sin(T_),z+np.where(I>=139,D,0)],-1); Q[...,0]=np.where(door,Q[...,0]-1.6,Q[...,0]); od=grid(Q,stone('pd',bump=.42,vcol=True),'dome',closed=True,flip=False)
    ph=el*2.05/.245+.10*np.sin(T_*4)+.06*fbm(P,2.,3).reshape(r.shape); gv=np.exp(-((ph-np.round(ph))/.085)**2)*(I>=139)*np.clip((1.50-el)/.15,0,1); jr=np.exp(-np.maximum(np.abs(I-141.),0)**2/14.); kk=(1-.62*gv)*(1-.80*jr)*(1.12-.35*np.clip(el/1.3,0,1)); at=od.data.color_attributes.new('V','FLOAT_COLOR','POINT'); kk=kk.reshape(-1); at.data.foreach_set('color',np.stack([kk,kk*.98,kk*.95,kk*0+1],1).astype(np.float32).ravel())
    a=np.linspace(-2.2,2.2,240); A_,B_=np.meshgrid(a,a,indexing='ij'); PP=np.stack([A_*1.6,B_,0*A_],-1).reshape(-1,3); PP[:,2]=fbm(PP,3,4)*.03; grid(PP.reshape(240,240,3),fl,'floor')
    # banco corrido
    tb=np.linspace(-math.pi+.42,math.pi-.42,420); bp=np.array([(1.50,0)]*1+[(1.50,x) for x in np.linspace(.02,.40,18)]+[(1.52,.43)]+[(x,.44) for x in np.linspace(1.55,2.2,18)]); G=np.stack([bp[None,:,0]*np.cos(tb)[:,None],bp[None,:,0]*np.sin(tb)[:,None],np.repeat(bp[None,:,1],420,0)],-1); g=G.reshape(-1,3); d=(fbm(g,3,4)*.035).reshape(420,-1); G[...,0]-=d*np.cos(tb)[:,None]; G[...,1]-=d*np.sin(tb)[:,None]; G[...,2]+=d*.4; grid(G,bm,'bench',flip=True)
    c1=clay('c1'); c2=clay('c2',(.50,.27,.14),(.30,.15,.08)); c3=clay('c3',(.36,.21,.13),(.19,.10,.06)); dk=plain('dk',(.012,.008,.006),.9)
    def pol(r,a,z): a=math.radians(a); return (r*math.cos(a),r*math.sin(a),z)
    for i,(r,a,z,sc,m) in enumerate([(1.16,40,0,1.12,c1),(1.12,63,0,.92,c2),(1.17,-34,0,1.10,c2),(1.12,-58,0,.98,c3),(1.20,86,0,1.02,c1),(1.20,-84,0,1.0,c1),(1.80,3,.43,.98,c2),(1.80,23,.43,.80,c3),(1.80,-17,.43,.84,c1),(1.80,45,.43,.90,c2),(1.80,-40,.43,.92,c3),(1.80,68,.43,.78,c1),(1.80,-64,.43,.80,c2),(1.80,96,.43,.85,c3),(1.80,-94,.43,.86,c1)]):
        x,y,_=pol(r,a,0); lathe(JAR,m,(x,y,z),seed=i,s=sc); ball(.095*sc,dk,(x,y,z+.69*sc),(1,1,.05),amp=0)
    c=camera(16.5); l=light((0,0,0),1,r=.05); l2=light((0,0,0),1,(1,.45,.16),.15)
    def f(t,T):
        p=t/T; q=.6*p+.4*ez(p); x,y,z=spl([(0,-2.6,0,1.30),(.35,-1.75,-.08,1.28),(.7,-1.62,-.16,1.25),(1,-1.52,-.22,1.22)],q); tx,ty,tz=spl([(0,1.0,.0,1.95),(.35,1.0,.0,1.72),(.7,1.0,.04,1.34),(1,1.0,.05,1.20)],q)
        look(c,(x,y,z+.010*math.sin(t*6)),(tx,ty,tz),.008*math.sin(t*2.2)); k=ez(t/1.5); l.location=(-.35+.25*q,-.10-.62*math.cos(q*3.0),.62); l.data.energy=(8+70*k)*flick(t); l2.location=(-.5,.35,1.35); l2.data.energy=20*k*flick(t,2)
    return f
def D():  # ofrendas
    s=reset(SP); sl=stone('sl',None,(.5,.47,.46),scale=3.,bump=.6); T1=clay('t1',(.46,.22,.115),None,6.); T2=clay('t2',(.52,.33,.2),None,6.); T3=clay('t3',(.30,.165,.10),None,6.)
    a=np.linspace(-1.2,1.2,300); A_,B_=np.meshgrid(a,a,indexing='ij'); P=np.stack([A_,B_,0*A_],-1).reshape(-1,3); P[:,2]=fbm(P,4,5)*.014; grid(P.reshape(300,300,3),sl,'slab')
    UF=[(0,0),(.020,0),(.022,.006),(.010,.022),(.012,.05),(.034,.105),(.036,.125),(.016,.175),(.010,.20),(.0095,.245),(.021,.262),(.020,.268),(.007,.262),(.006,.24),(0,.2)]
    UB=[(0,0),(.022,0),(.036,.02),(.038,.045),(.022,.075),(.011,.095),(.010,.14),(.022,.152),(.021,.157),(.007,.15),(0,.12)]
    CUP=[(0,0),(.018,0),(.02,.006),(.034,.03),(.036,.055),(.041,.062),(.038,.063),(.032,.052),(.03,.03),(0,.012)]
    POT=[(0,0),(.022,0),(.045,.03),(.047,.055),(.030,.08),(.029,.09),(.038,.10),(.036,.102),(.025,.092),(.025,.08),(.04,.055),(0,.05)]
    for i,(pf,m,x,y,sc,r) in enumerate([(UF,T1,-.17,.00,1.0,None),(UF,T2,-.105,.07,.92,None),(UB,T3,-.235,.07,1.0,None),(UB,T1,-.12,-.075,.8,None),(UF,T3,-.30,-.01,.85,None),
        (POT,T2,.035,.03,1.0,None),(CUP,T1,.085,-.055,.95,None),(POT,T3,.125,.06,.8,None),(CUP,T3,.01,-.085,.8,None),(CUP,T2,.17,-.02,.9,None),(POT,T1,.06,.13,.9,None),(CUP,T1,-.03,.1,.85,None),(UB,T2,.20,.11,1.0,None)]): lathe(pf,m,(x,y,.004),seed=i+1,s=sc,wob=.03)
    def horn(x,y,sg,m,H_=.21,r0=.034,rz=0.):
        """cuerno de barro de pie sobre su base plana: sube y se curva hasta la punta"""
        u=np.linspace(0,1,120); fi=np.radians(12+98*u**.9); d_=H_*1.25/119; C_=np.stack([sg*np.cumsum(np.cos(fi))*d_,0*u,np.cumsum(np.sin(fi))*d_+.045],1); r=r0*(1-u)**.78+.0010; th=np.linspace(0,2*np.pi,48,endpoint=False)
        Tn=np.gradient(C_,axis=0); Tn/=np.linalg.norm(Tn,axis=1,keepdims=True); N2=np.cross(Tn,[0,1,0]); r=r*(1+.035*np.sin(u*62)*(1-u)); P=C_[:,None]+r[:,None,None]*(np.cos(th)[None,:,None]*N2[:,None]+np.sin(th)[None,:,None]*np.array([0,1,0])); P=P+(fbm(P.reshape(-1,3)*30+x*50,1.,3).reshape(120,48)*.0024)[...,None]*N2[:,None]
        o=grid(P,m,'horn',closed=True,flip=True); o.location=(x,y,.002); o.rotation_euler=(0,0,rz)
    def par(x,y,m,k,rz,sd):
        horn(x+.030*k*math.cos(rz),y+.030*k*math.sin(rz),1,m,.21*k,.031*k,rz); horn(x-.030*k*math.cos(rz),y-.030*k*math.sin(rz),-1,m,.21*k,.031*k,rz)
        lathe([(0,0),(.072,0),(.074,.008),(.060,.022),(.046,.050),(.040,.068),(.028,.080),(0,.083)],m,(x,y,.002),seed=sd,s=k,wob=.05)
    par(.42,.0,T1,.92,.0,3); par(.62,.24,T3,.72,.35,5); par(.235,.27,T2,.66,-.3,7)
    c=camera(42); l=light((0,0,0),1,(1,.60,.30),.03); rim=light((0,0,0),1,(.45,.58,1.),.05); l3=light((0,0,0),1,(1,.42,.14),.04)
    def f(t,T):
        p=t/T; q=.5*p+.5*ez(p); x=float(spl([(0,-.21),(.36,-.17),(.52,.03),(.70,.10),(.86,.42),(1,.44)],p)[0])-.03*0; dist=float(spl([(0,-.66),(.4,-.60),(.7,-.62),(.86,-.80),(1,-.86)],p)[0])
        look(c,(x+.08-.10*p,dist,.24),(x,.02,.055),0); k=ez((t-.05)/.9); l.location=(x-.28,-.30,.42); l.data.energy=5.5*k*flick(t); rim.location=(x+.30,.42,.40); rim.data.energy=2.2*k; l3.location=(x+.30,-.24,.08); l3.data.energy=.9*k*flick(t,3)
        s.world.node_tree.nodes['Background'].inputs[1].default_value=.15
    return f
def E():  # tunel hacia Burriac
    s=reset(SP); st=stone('p1',None,(.72,.70,.70),scale=.9,bump=.8); L=15.; W_,H_=1.7,2.15; bend=lambda x:.42*np.sin(x*.42)*np.clip((L-x)/6,0,1)
    corridor(st,-1.5,L,W_,H_,1100,300,amp=.125,bend=bend,zf=lambda x:.0*x)
    r=np.random.default_rng(3)
    for i in range(34):
        x=r.uniform(0,L-1); sd=r.choice([-1,1]); ball(r.uniform(.07,.2),st,(x,sd*r.uniform(.5,.82)+float(bend(np.array(x))),.02),(1,1,.7),i,.35)
    im=bpy.data.images.load('/home/claude/r3d/burriac_silueta.png'); m=bpy.data.materials.new('sky'); m.use_nodes=True; n=m.node_tree.nodes; n.clear(); e=n.new('ShaderNodeEmission'); tx=n.new('ShaderNodeTexImage'); tx.image=im; o=n.new('ShaderNodeOutputMaterial'); m.node_tree.links.new(tx.outputs[0],e.inputs[0]); e.inputs[1].default_value=2.6; m.node_tree.links.new(e.outputs[0],o.inputs[0])
    YY=2.15; D_=26.; hw=4.49; hh=hw*im.size[1]/im.size[0]; me=bpy.data.meshes.new('pl'); zc=2.0-hw*(im.size[1]-1271)/im.size[0]; me.from_pydata([(D_,hw-.85+YY,zc-hh),(D_,-hw-.85+YY,zc-hh),(D_,-hw-.85+YY,zc+hh),(D_,hw-.85+YY,zc+hh)],[],[(0,1,2,3)]); uv=me.uv_layers.new(); 
    for i,c_ in enumerate([(0,0),(1,0),(1,1),(0,1)]): uv.data[i].uv=c_
    me.materials.append(m); link(bpy.data.objects.new('pl',me)); al=light((L+1.2,0,2.2),60,(.35,.5,1.),.8)
    c=camera(24); l=light((0,0,0),1,r=.05); l2=light((0,0,0),1,(1,.42,.12),.1)
    def f(t,T):
        p=t/T; x=.2+11.6*(.55*p+.45*p*p); by=float(bend(np.array(x))); ty=float(bend(np.array(x+3.0))); tz=1.30; bob=.035*math.sin(t*2*math.pi*1.9); look(c,(x,by,1.42+bob),(x+3.0,ty*(1-.6*p),tz+.30*p+bob*.4),.018*math.sin(t*6)); l.location=(x+.7,by-.35,1.55+bob); l.data.energy=34*flick(t)*(1-.35*ez((p-.6)/.4)); l2.location=(x+.1,by+.3,1.1); l2.data.energy=8*flick(t,2)
    return f
DUR=dict(A=5.0,B=3.8,C=8.3,D=6.2,E=4.0); SP=int(os.environ.get('SP','20')); FR={'C':10,'D':10}.get(sys.argv[1] if len(sys.argv)>1 else '',15)
if __name__=='__main__':
    k=sys.argv[1]; mode=sys.argv[2]; f=globals()[k](); T=DUR[k]; s=bpy.context.scene; s.view_settings.exposure={'A':.45,'B':1.15,'C':.75,'D':.35,'E':1.0}[k]; s.render.resolution_percentage=80; out=f'/home/claude/r3d/out{k}'; os.makedirs(out,exist_ok=True)
    N=int(round(T*FR))+1
    s.view_settings.exposure={'A':.45,'B':1.15,'C':.75,'D':.35,'E':1.0}[k]
    if mode=='test':
        s.render.resolution_percentage=int(os.environ.get('PCT','50'))
        for q in map(float,sys.argv[3:]): t0=time.time(); f(q*T,T); s.render.filepath=f'/tmp/t{k}_{int(q*100):03d}.jpg'; bpy.ops.render.render(write_still=True); print('TT',k,q,round(time.time()-t0,1),flush=True)
    else:
        os.makedirs(out+'30',exist_ok=True); g0,g1=map(int,sys.argv[3:5])
        for i in range(g0,g1):
            p=f'{out}30/{i:04d}.jpg'
            if i%(30//FR)==0 or os.path.exists(p): continue
            f(i/30,T); s.render.filepath=p; bpy.ops.render.render(write_still=True)
