import json, math, numpy as np, cairocffi as cairo, cv2
W,H=1080,1920
def ease(x): x=max(0,min(1,x)); return x*x*(3-2*x)
# ---------- mapa ----------
def merc(lon,lat): return lon, math.degrees(math.log(math.tan(math.pi/4+math.radians(lat)/2)))
def rings(f,box):
    out=[]
    for ft in json.load(open(f))['features']:
        g=ft['geometry']; ps=g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]
        for p in ps:
            for r in p:
                a=np.array(r,float)[:,:2]
                if a[:,0].max()<box[0] or a[:,0].min()>box[2] or a[:,1].max()<box[1] or a[:,1].min()>box[3]: continue
                a[:,1]=np.degrees(np.log(np.tan(np.pi/4+np.radians(np.clip(a[:,1],-80,84))/2)))
                out.append(a)
    return out
L10=rings('geo/ne_10m_land.json',(-12,30,14,52)); L50=rings('geo/ne_50m_land.json',(-130,-60,60,80))
WP=[(2.43,41.49),(2.6,40.6),(1.2,38.6),(-1.2,36.8),(-4,36.05),(-5.7,35.95),(-9.5,34.8),(-20,30),(-35,25),(-50,21),(-61,19.2),(-68,19.4),(-74,20.9),(-79.2,23.6)]
P=np.array([merc(*p) for p in WP])
def catmull(P,n=60):
    Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); o=[]
    for i in range(1,len(Q)-2):
        for t in np.linspace(0,1,n,endpoint=False):
            a,b,c,d=Q[i-1:i+3]; o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    o.append(P[-1]); return np.array(o)
R=catmull(P); cum=np.r_[0,np.cumsum(np.hypot(*np.diff(R,axis=0).T))]
def at(s): d=s*cum[-1]; return np.array([np.interp(d,cum,R[:,0]),np.interp(d,cum,R[:,1])])
def boat(c,x,y,s,rot=0,col=(0.02,0.03,0.07),rim=(1,.86,.6)):
    """barca de pesca de perfil, silueta con filo de luz"""
    c.save(); c.translate(x,y); c.rotate(rot); c.scale(s,s)
    c.move_to(-1.05,-.34); c.curve_to(-.8,-.12,-.3,-.09,0,-.09); c.curve_to(.35,-.09,.8,-.14,1.12,-.42)
    c.curve_to(1.0,-.02,.82,.24,.6,.28); c.line_to(-.62,.28); c.curve_to(-.85,.22,-1.0,0,-1.05,-.34); c.close_path()
    c.set_source_rgb(*col); c.fill_preserve(); c.new_path()
    c.move_to(-1.05,-.34); c.curve_to(-.8,-.12,-.3,-.09,0,-.09); c.curve_to(.35,-.09,.8,-.14,1.12,-.42); c.set_line_width(.035); c.set_source_rgba(*rim,.95); c.stroke()
    c.set_source_rgb(*col); c.set_line_width(.05); c.move_to(.12,.1); c.line_to(.02,-1.55); c.stroke()       # mástil
    c.set_line_width(.04); c.move_to(-.75,-.62); c.line_to(.62,-1.62); c.stroke()                            # antena (vela latina)
    c.move_to(-.72,-.62); c.curve_to(-.2,-.72,.4,-1.1,.6,-1.58); c.line_to(-.72,-.62); c.set_source_rgba(col[0]+.05,col[1]+.06,col[2]+.1,1); c.fill()
    c.restore()
def surf(): 
    s=cairo.ImageSurface(cairo.FORMAT_RGB24,W,H); return s,cairo.Context(s)
def arr(s): return np.frombuffer(s.get_data(),np.uint8).reshape(H,W,4)[:,:,2::-1].copy()
def lerp(a,b,k): return a+(b-a)*k
def mapa(u,f_label=None):
    """u 0..1: viaje entero"""
    s=ease(u*1.02)**1.05 if u<1 else 1
    s=max(0,min(1,(u-.06)/.84)); s=ease(s)*.6+s*.4
    head=at(s); 
    w=np.interp(u,[0,.12,.45,.72,1],[7,10,46,58,44])       # grados de ancho
    k=W/w; cx=head[0]; cy=head[1]+w*.10                      # la barca queda un poco más abajo del centro
    X=lambda a:(a[...,0]-cx)*k+W/2; Y=lambda a:H*.42-(a[...,1]-head[1])*k
    sf,c=surf(); g=cairo.LinearGradient(0,0,0,H); g.add_color_stop_rgb(0,.035,.07,.15); g.add_color_stop_rgb(1,.015,.03,.08); c.set_source(g); c.paint()
    rg=cairo.RadialGradient(W/2,H*.42,20,W/2,H*.42,900); rg.add_color_stop_rgba(0,.16,.3,.48,.55); rg.add_color_stop_rgba(1,.1,.2,.4,0); c.set_source(rg); c.paint()
    # meridianos y paralelos
    st=1 if w<12 else 10; c.set_line_width(1.2); c.set_source_rgba(.6,.75,1,.10)
    for lo in np.arange(-180,60,st):
        x=(lo-cx)*k+W/2
        if 0<x<W: c.move_to(x,0); c.line_to(x,H)
    for la in np.arange(-60,80,st):
        y=H*.42-(merc(0,la)[1]-head[1])*k
        if 0<y<H: c.move_to(0,y); c.line_to(W,y)
    c.stroke()
    for a in (L10 if w<16 else L50):
        x=X(a); y=Y(a)
        if x.max()<-50 or x.min()>W+50 or y.max()<-50 or y.min()>H+50: continue
        keep=np.r_[True,(np.abs(np.diff(np.round(x)))+np.abs(np.diff(np.round(y))))>0]; x=x[keep]; y=y[keep]
        if len(x)<3: continue
        c.move_to(x[0],y[0])
        for p,q in zip(x[1:],y[1:]): c.line_to(p,q)
        c.close_path()
    c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    c.set_source_rgb(.235,.205,.19); c.fill_preserve()
    c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_line_width(9); c.set_source_rgba(.96,.66,.30,.13); c.stroke_preserve(); c.set_line_width(2.2); c.set_source_rgba(.97,.76,.48,.85); c.stroke()
    # estela
    d=np.linspace(0,s,160); T=np.array([at(q) for q in d]); x=X(T); y=Y(T)
    for lw,al in ((26,.10),(13,.22),(5,.95)):
        c.set_line_width(lw); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_source_rgba(1,.80,.45,al); c.move_to(x[0],y[0])
        for p,q in zip(x[1:],y[1:]): c.line_to(p,q)
        c.stroke()
    ox,oy=X(P[0]),Y(P[0]); c.arc(ox,oy,11,0,7); c.set_source_rgb(1,.9,.7); c.fill()
    hx,hy=W/2,H*.42; rg=cairo.RadialGradient(hx,hy,5,hx,hy,190); rg.add_color_stop_rgba(0,1,.85,.5,.75); rg.add_color_stop_rgba(1,1,.7,.3,0); c.set_source(rg); c.arc(hx,hy,190,0,7); c.fill()
    c.save(); c.translate(hx,hy); c.scale(-1,1); boat(c,0,0,62,-.06+.05*math.sin(u*40)); c.restore()
    out=arr(sf); lab=[]
    if u<.30: lab.append(("Burriac",int(ox-20),int(oy-64),1-ease((u-.2)/.1),"r"))
    am=merc(-92,36.5); axx=(am[0]-cx)*k+W/2; ayy=H*.42-(am[1]-head[1])*k
    if u>.72: lab.append(("América",150,int(H*.42-330),ease((u-.72)/.1),"l"))
    return out,lab
# ---------- mar de noche ----------
HW,HH=W//2,H//2; HZ=int(HH*.50)
yy,xx=np.mgrid[0:HH-HZ,0:HW].astype(np.float32); XW=(xx-HW/2)/(yy+16)*3.2; LZ=np.log(yy+16)*13
rng=np.random.default_rng(5); WV=[(rng.uniform(-.55,.55)*f, f, 1/f**.75, rng.uniform(0,6), 1.1*f**.5) for f in np.geomspace(1.2,26,18)]
def night(t,moonx=.68,lift=0,leaves=False,hill=True,flip=1):
    """barca en el mar bajo la luna. lift: 0 en el agua → 1 sale volando"""
    sy=np.linspace(0,1,HZ,dtype=np.float32)[:,None,None]; sky=np.array([12,16,38],np.float32)*(1-sy)+np.array([46,58,98],np.float32)*sy
    sky=np.repeat(sky,HW,1); mx,my=HW*moonx,HH*.215
    Yg,Xg=np.mgrid[0:HZ,0:HW]; r=np.hypot(Xg-mx,Yg-my).astype(np.float32)
    sky+=np.array([255,232,190],np.float32)*(np.exp(-r/75)*.34)[...,None]
    im=np.zeros((HH,HW,3),np.float32); im[:HZ]=sky
    sx=np.zeros_like(yy); 
    for a,b,am,ph,om in WV: sx+=1.45*am*np.cos(a*XW+b*LZ+ph-om*t*2.0)*np.clip((yy+16)/(b*2.2),0,1)
    sx*=np.clip(yy/26,.25,1)/2.0
    base=np.array([16,24,50],np.float32); far=np.array([44,56,94],np.float32); fz=np.exp(-yy/70)[...,None]; sea=base*(1-fz)+far*fz
    sea=sea*(1+.38*sx[...,None])
    off=(xx-mx)/(16+yy*.17); gl=np.exp(-off**2)*np.clip(sx*1.9-.15,0,1.5); sea+=np.array([255,226,175],np.float32)*(gl*.7)[...,None]
    im[HZ:]=sea; im=np.clip(im,0,255).astype(np.uint8); im=cv2.resize(im,(W,H),interpolation=cv2.INTER_CUBIC)
    b=np.zeros((H,W,4),np.uint8); b[:,:,2::-1]=im; b[:,:,3]=255; b=np.ascontiguousarray(b)
    sf=cairo.ImageSurface(cairo.FORMAT_RGB24,W,H,memoryview(b.reshape(-1))); c=cairo.Context(sf)
    r2=np.random.default_rng(9)
    for _ in range(170):
        x,y,q,ph=r2.uniform(0,W),r2.uniform(0,HZ*2-120)**1.0,r2.uniform(.7,2.1),r2.uniform(0,6)
        if math.hypot(x-mx*2,y-my*2)<170: continue
        c.arc(x,y,q,0,7); c.set_source_rgba(.95,.95,1,(.35+.4*q/2)*(0.75+.25*math.sin(t*3+ph))*(1-y/(HZ*2)*.7)); c.fill()
    c.arc(mx*2,my*2,62,0,7); c.set_source_rgb(1,.955,.85); c.fill()
    for dx,dy,q in ((-18,-14,15),(14,10,20),(-6,26,10),(24,-20,8)): c.arc(mx*2+dx,my*2+dy,q,0,7); c.set_source_rgba(.80,.76,.70,.35); c.fill()
    if hill:  # silueta de la costa con Burriac (torre y muro)
        hz=HZ*2+2; c.move_to(0,hz)
        for x,y in ((0,120),(70,140),(140,175),(205,225),(255,290),(272,306),(272,344),(296,344),(296,312),(318,310),(318,326),(334,326),(334,306),(360,290),(420,215),(500,165),(590,128),(660,140),(740,96),(860,60),(980,32),(1080,16)): c.line_to(x,hz-y*.9)
        c.line_to(W,hz); c.close_path(); c.set_source_rgb(.045,.055,.115); c.fill()
    bx=W*.5+(lift**2)*flip*760; by=H*.60+8*math.sin(t*1.7)-lift**1.6*640; rot=.03*math.sin(t*1.3)-lift*.42*flip
    if lift>0:
        for i in range(26):
            q=max(0,lift-i*.018); xx_=W*.5+q*q*flip*760; y_=H*.60-q**1.6*640; rr=(120-i*3)*min(1,lift*3)
            g=cairo.RadialGradient(xx_,y_,2,xx_,y_,rr+1); g.add_color_stop_rgba(0,1,.82,.45,.13); g.add_color_stop_rgba(1,1,.7,.3,0); c.set_source(g); c.arc(xx_,y_,rr+1,0,7); c.fill()
    if lift<.04:
        c.save(); c.translate(bx,by+62); c.scale(1,.16); c.arc(0,0,190,0,7); c.set_source_rgba(0,.01,.04,.55); c.fill(); c.restore()
    c.save(); c.translate(bx,by); c.scale(flip,1); boat(c,0,0,170,rot*flip); c.restore()
    if leaves:
        r3=np.random.default_rng(4)
        for i in range(16):
            x0,ph,v,s0=r3.uniform(-300,300),r3.uniform(0,6),r3.uniform(130,230),r3.uniform(16,28); y=(r3.uniform(-900,-150)+v*t)
            if y>-40: 
                continue
            x=W*.5+x0*(.35+.65*min(1,-y/700))+26*math.sin(t*2+ph); c.save(); c.translate(x,H*.60+y); c.rotate(ph+t*1.6*math.sin(ph)); c.scale(s0,s0*.42)
            c.move_to(-1.4,0); c.curve_to(-.5,-1.3,.7,-1,1.4,0); c.curve_to(.7,1,-.5,1.3,-1.4,0); c.set_source_rgba(.30,.45,.34,.95); c.fill(); c.restore()
    sf.flush(); return b[:,:,2::-1].copy()
if __name__=='__main__':
    import time; from PIL import Image
    a=time.time(); fr=[night(.5),night(1.8,lift=.45),mapa(.03)[0],mapa(.3)[0],mapa(.6)[0],mapa(1)[0],night(1.5,leaves=True,moonx=.3,flip=-1)]; print((time.time()-a)/7)
    Image.fromarray(np.hstack([cv2.resize(f,(360,640),interpolation=cv2.INTER_AREA) for f in fr])).save('leg.jpg',quality=88)
