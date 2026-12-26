import cv2, numpy as np, math, cairocffi as cairo
import render as R, legend as LG
W,H=1080,1920
im=cv2.cvtColor(cv2.imread('img/b4.jpg'),cv2.COLOR_BGR2RGB); h0,w0=im.shape[:2]
# máscara del cerro (primer plano)
g=cv2.GaussianBlur(cv2.cvtColor(im,cv2.COLOR_RGB2LAB)[:,:,0],(0,0),1)
gc=np.full((h0,w0),cv2.GC_PR_BGD,np.uint8); gc[g<105]=cv2.GC_PR_FGD; gc[:int(h0*.355)]=cv2.GC_BGD; gc[int(h0*.80):]=cv2.GC_FGD; gc[(g>165)]=cv2.GC_BGD
yy,xx=np.mgrid[0:h0,0:w0]; gc[(xx>.73*w0)&(yy<.62*h0)&(g>95)]=cv2.GC_BGD
cv2.grabCut(im,gc,None,np.zeros((1,65)),np.zeros((1,65)),4,cv2.GC_INIT_WITH_MASK)
M=((gc==1)|(gc==3)).astype(np.uint8); n,l,st,_=cv2.connectedComponentsWithStats(M); M=(l==1+st[1:,4].argmax()).astype(np.uint8)
inv=1-M; n,l,st,_=cv2.connectedComponentsWithStats(inv); M[(l>0)&(st[l,4]<4000)]=1
A=cv2.GaussianBlur(M.astype(np.float32),(0,0),.9)[...,None]
f=im.astype(np.float32)/255; L=f.mean(2,keepdims=True)
sky=np.clip((L-.35)/.62,0,1)**1.7; ny=(yy/h0)[...,None]
nsky=np.array([.022,.036,.088])*(1-.2*ny)+sky*np.array([.115,.145,.255])*(1.1-.4*ny)
nh=(L**1.25)*np.array([.17,.22,.36])+np.array([.008,.012,.03])
NI=((nsky*(1-A)+nh*A)*255).clip(0,255).astype(np.float32); DAY=im.astype(np.float32)
AL=A[...,0].astype(np.float32)
# luna
mt=cv2.cvtColor(cv2.imread('moon.jpg'),cv2.COLOR_BGR2GRAY).astype(np.float32); D=460
v,u=np.mgrid[0:D,0:D].astype(np.float32); X=(u-D/2+.5)/(D/2-3); Y=(v-D/2+.5)/(D/2-3); r=np.hypot(X,Y); Zc=np.sqrt(np.clip(1-r*r,0,1)); lon=np.arctan2(X,Zc); lat=np.arcsin(np.clip(Y,-1,1))
tx=cv2.remap(mt,((lon/(2*np.pi)+.5)*(mt.shape[1]-1)).astype(np.float32),((lat/np.pi+.5)*(mt.shape[0]-1)).astype(np.float32),cv2.INTER_LINEAR)
MO=(np.clip(tx/175,0,1.12)**.7)[...,None]*np.array([255,240,212])*(.80+.20*Zc[...,None]); MA=np.clip((1-r)*D/4,0,1)[...,None]
TW=(.482,.385)  # torre
def opening(n,c,boat=None,moon=(690,560),fire=0,S=None):
    """n 0 día→1 noche; c=(x,y,alto); boat 0..1 recorrido; """
    x,y,h=c; h*=h0; w=h*W/H; x0=min(max(x*w0-w/2,0),w0-w); y0=min(max(y*h0-h/2,0),h0-h); z=W/w; MX=np.float32([[z,0,-x0*z],[0,z,-y0*z]])
    q=lambda a:cv2.warpAffine(a,MX,(W,H),flags=cv2.INTER_CUBIC)
    bg=q(DAY)*(1-n)+q(NI)*n; al=np.clip(q(AL),0,1)[...,None]; k=LG.ease((n-.35)/.65)
    if k>0:
        yv,xv=np.mgrid[0:H,0:W].astype(np.float32); rr=np.hypot(xv-moon[0],yv-moon[1]); gl=(np.exp(-rr/190)*.42+np.exp(-rr/560)*.13)[...,None]
        lay=np.zeros((H,W,3),np.float32); lay+=gl*np.array([205,205,235])
        X0,Y0=moon[0]-D//2,moon[1]-D//2; ys=slice(max(Y0,0),Y0+D); xs=slice(max(X0,0),min(X0+D,W)); mo=MO[ys.start-Y0:,xs.start-X0:xs.stop-X0]; ma=MA[ys.start-Y0:,xs.start-X0:xs.stop-X0]
        bg2=bg+lay; bg2[ys,xs]=bg2[ys,xs]*(1-ma)+mo*ma; bg=bg*(1-k*(1-al*.93))+bg2*k*(1-al*.93)
    bg=bg.clip(0,255).astype(np.uint8)
    b=np.zeros((H,W,4),np.uint8); b[:,:,2::-1]=bg; b[:,:,3]=255; b=np.ascontiguousarray(b); c_=cairo.Context(cairo.ImageSurface(cairo.FORMAT_RGB24,W,H,memoryview(b.reshape(-1))))
    tx_,ty_=(TW[0]*w0-x0)*z,(TW[1]*h0-y0)*z
    if fire:
        for rad,a in ((34,.5),(120,.22)):
            gr=cairo.RadialGradient(tx_+12,ty_+22,1,tx_+12,ty_+22,rad); gr.add_color_stop_rgba(0,1,.72,.32,a*fire); gr.add_color_stop_rgba(1,1,.5,.15,0); c_.set_source(gr); c_.arc(tx_+12,ty_+22,rad,0,7); c_.fill()
    if boat is not None:
        P0=np.array([tx_+12,ty_+10]); P1=np.array([tx_-300,ty_-60]); P2=np.array([moon[0]-330,moon[1]+60]); P3=np.array([moon[0]+20,moon[1]+25]); P4=np.array([W+260,moon[1]-190])
        def bz(t):
            if t<.6: s=t/.6; return (1-s)**3*P0+3*(1-s)**2*s*P1+3*(1-s)*s*s*P2+s**3*P3
            s=(t-.6)/.4; return P3+(P4-P3)*s+np.array([0,-60])*s*(1-s)
        T=np.array([bz(t) for t in np.linspace(max(0,boat-.62),boat,120)]); n_=len(T)
        for i in range(1,n_):
            a=(i/n_)**1.6
            for lw,al_ in ((34,.07),(16,.20),(6,.9)):
                c_.set_line_width(lw*(.35+.65*i/n_)); c_.set_line_cap(cairo.LINE_CAP_BUTT); c_.set_source_rgba(1,.82,.5,al_*a); c_.move_to(*T[i-1]); c_.line_to(*T[i]); c_.stroke()
        boat2(c_,T[-1][0],T[-1][1]-16,80,-.12)
    return b[:,:,2::-1].copy()
def boat2(c,x,y,s,rot,per=0,rim=(1,.90,.70)):
    '''barca de pesca más detallada; per=1: Perot dormido en el fondo, de lejos y sin cara'''
    c.save(); c.translate(x,y); c.rotate(rot); c.scale(s,s); K=(.022,.028,.055)
    c.set_source_rgb(*K); c.set_line_width(.05); c.move_to(.22,.1); c.line_to(.12,-1.7); c.stroke(); c.set_line_width(.045); c.move_to(-.62,-.80); c.line_to(.74,-1.82); c.stroke()
    c.move_to(-.60,-.80); c.curve_to(-.1,-.86,.5,-1.2,.72,-1.78); c.curve_to(.55,-1.52,0,-1.12,-.60,-.80); c.set_source_rgb(.10,.12,.20); c.fill()
    c.set_line_width(.012); c.set_source_rgba(.5,.55,.7,.5); c.move_to(.12,-1.7); c.line_to(1.05,-.40); c.move_to(.12,-1.7); c.line_to(-1.0,-.34); c.stroke()
    if per:  # recostado contra la popa, rodilla doblada, sombrero de paja sobre la cara
        c.move_to(-.90,-.10); c.curve_to(-.90,-.36,-.74,-.45,-.56,-.38); c.curve_to(-.42,-.33,-.28,-.27,-.18,-.24); c.line_to(-.02,-.50); c.curve_to(.03,-.57,.12,-.54,.12,-.46); c.line_to(.17,-.05); c.line_to(-.90,-.05); c.close_path()
        g=cairo.LinearGradient(0,-.55,0,-.1); g.add_color_stop_rgb(0,.30,.33,.46); g.add_color_stop_rgb(1,.07,.08,.14); c.set_source(g); c.fill()
        c.move_to(-.66,-.36); c.curve_to(-.56,-.24,-.44,-.20,-.32,-.25); c.set_line_width(.075); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_source_rgb(.22,.25,.36); c.stroke()
        c.save(); c.translate(-.80,-.43); c.rotate(-.50); c.save(); c.scale(1,.24); c.arc(0,0,.215,0,7); c.restore(); c.set_source_rgb(.50,.42,.29); c.fill()
        c.move_to(-.105,-.01); c.curve_to(-.10,-.15,.09,-.15,.105,-.01); c.close_path(); c.set_source_rgb(.62,.53,.37); c.fill(); c.move_to(-.104,-.02); c.line_to(.104,-.02); c.set_line_width(.026); c.set_source_rgb(.20,.12,.10); c.stroke(); c.restore()
    hull=lambda:(c.move_to(-1.08,-.40),c.curve_to(-.8,-.14,-.3,-.10,0,-.10),c.curve_to(.35,-.10,.8,-.16,1.18,-.52),c.curve_to(1.08,-.05,.86,.24,.6,.29),c.line_to(-.62,.29),c.curve_to(-.88,.22,-1.04,0,-1.08,-.40),c.close_path())
    hull(); g=cairo.LinearGradient(0,-.4,0,.3); g.add_color_stop_rgb(0,.085,.09,.14); g.add_color_stop_rgb(1,.012,.016,.035); c.set_source(g); c.fill()
    for k in (.05,.13):
        c.move_to(-1.0+k*.6,-.26+k*1.2); c.curve_to(-.7,-.06+k,-.3,-.03+k,0,-.03+k); c.curve_to(.35,-.03+k,.75,-.08+k,1.05-k*.6,-.34+k*1.2); c.set_line_width(.012); c.set_source_rgba(.45,.5,.65,.35); c.stroke()
    c.move_to(-1.08,-.40); c.curve_to(-.8,-.14,-.3,-.10,0,-.10); c.curve_to(.35,-.10,.8,-.16,1.18,-.52); c.set_line_width(.032); c.set_source_rgba(*rim,.9); c.stroke(); c.restore()
HZ=1080
def base_sea(zoom=1.0,cx=.485):
    sc=1371/h0*zoom; X0=W/2-(cx*w0)*sc; Y0=HZ-.615*h0*sc; MX=np.float32([[sc,0,X0],[0,sc,Y0]])
    bg=cv2.warpAffine(NI,MX,(W,H),flags=cv2.INTER_AREA if sc<1 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT); al=cv2.warpAffine(AL,MX,(W,H),borderMode=cv2.BORDER_CONSTANT)
    m=(810,430); yv,xv=np.mgrid[0:H,0:W].astype(np.float32); rr=np.hypot(xv-m[0],yv-m[1]); a=np.clip(al,0,1)[...,None]
    s=cv2.resize(cv2.GaussianBlur(np.dstack([MO*1.0,MA*255]).astype(np.float32),(0,0),.8),(250,250),interpolation=cv2.INTER_AREA); ys=slice(m[1]-125,m[1]+125); xs=slice(m[0]-125,m[0]+125)
    o=bg*(.92)+((np.exp(-rr/130)*.42+np.exp(-rr/480)*.14)[...,None]*np.array([205,205,235])); o[ys,xs]=o[ys,xs]*(1-s[...,3:]/255)+s[...,:3]*s[...,3:]/255
    o=bg*a*.75+o*(1-a); mist=np.clip(1-np.abs(yv-HZ)/150,0,1)[...,None]**2*.38; o=o*(1-mist)+np.array([40,52,92])*mist
    return o.clip(0,255).astype(np.uint8)
_bs={}
def sea(t,lift=0,per=0,leaves=False,s=150,zoom=1.0,by=1265,fire=0,cam=1.0,fy=1200):
    if zoom not in _bs: _bs[zoom]=base_sea(zoom)
    im=_bs[zoom].copy(); hh=(H-HZ)//2; yy_,xx_=np.mgrid[0:hh,0:W//2].astype(np.float32); XW=(xx_-W/4)/(yy_+16)*3.2; LZ=np.log(yy_+16)*13; sx=np.zeros_like(yy_)
    for a,b,am,ph,om in LG.WV: sx+=1.45*am*np.cos(a*XW+b*LZ+ph-om*t*2.0)*np.clip((yy_+16)/(b*2.2),0,1)
    sx*=np.clip(yy_/26,.25,1)/2.0; fz=np.exp(-yy_/60)[...,None]; q=(np.array([11,17,38],np.float32)*(1-fz)+np.array([38,49,86],np.float32)*fz)*(1+.38*sx[...,None])
    gl=np.exp(-((xx_-405)/(20+yy_*.18))**2)*np.clip(sx*1.9-.15,0,1.5); q+=np.array([255,232,190],np.float32)*(gl*.62)[...,None]
    im[HZ:HZ+2*hh]=cv2.resize(q.clip(0,255).astype(np.uint8),(W,2*hh),interpolation=cv2.INTER_CUBIC); im[HZ-3:HZ+4]=cv2.GaussianBlur(im[HZ-12:HZ+13],(1,15),0)[9:16]
    b=np.zeros((H,W,4),np.uint8); b[:,:,2::-1]=im; b[:,:,3]=255; b=np.ascontiguousarray(b); c=cairo.Context(cairo.ImageSurface(cairo.FORMAT_RGB24,W,H,memoryview(b.reshape(-1))))
    pos=lambda l:(W*.47+l*l*800,by+6*math.sin(t*1.7)-l**1.5*720)
    if lift>0:
        for i in range(60):
            l=lift-i*.012
            if l<=0: break
            x,y=pos(l); r=(46-i*.55)*min(1,lift*4); g=cairo.RadialGradient(x,y+20,1,x,y+20,r+1); g.add_color_stop_rgba(0,1,.84,.52,.20*(1-i/60)); g.add_color_stop_rgba(1,1,.7,.3,0); c.set_source(g); c.arc(x,y+20,r+1,0,7); c.fill()
    x,y=pos(lift)
    if lift<.03:
        c.save(); c.translate(x,y+s*.33); c.scale(1,.15); g=cairo.RadialGradient(0,0,1,0,0,s*1.25); g.add_color_stop_rgba(0,0,.005,.02,.8); g.add_color_stop_rgba(1,0,.01,.03,0); c.set_source(g); c.arc(0,0,s*1.25,0,7); c.fill(); c.restore()
    boat2(c,x,y,s,.03*math.sin(t*1.3)-lift*.40,per)
    if leaves:
        r3=np.random.default_rng(4)
        for i in range(13):
            x0,ph,v_,s0=r3.uniform(-1,1),r3.uniform(0,6),r3.uniform(150,240),r3.uniform(13,22); yl=-r3.uniform(200,900)+v_*t
            rest=-(.16+.05*math.sin(ph*3))*s; q=min(1,max(0,-(yl-rest)/160)); q=q*q*(3-2*q)
            yl=min(yl,rest); xl=x+x0*s*(.62+min(1,max(0,-(yl-rest))/700)*1.2)+22*math.sin(t*2+ph)*q; c.save(); c.translate(xl,by+yl+(1-q)*6*math.sin(t*1.7)); c.rotate((ph+1.2*math.sin(t*1.8+ph))*q+(1-q)*.5*math.sin(ph)); c.scale(s0,s0*.40)
            c.move_to(-1.4,0); c.curve_to(-.5,-1.3,.7,-1,1.4,0); c.curve_to(.7,1,-.5,1.3,-1.4,0); c.set_source_rgb(.23,.36,.27); c.fill_preserve(); c.set_line_width(.10); c.set_source_rgba(.75,.85,.65,.5); c.stroke(); c.restore()
    o=b[:,:,2::-1].copy()
    if cam!=1: 
        z=cam; o=cv2.warpAffine(o,np.float32([[z,0,W*.47*(1-z)],[0,z,fy*(1-z)]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    return o
def lights(a,c,t,k):
    '''luces que se encienden en la cima, una a una'''
    x,y,h=c; h*=h0; w=h*W/H; x0=min(max(x*w0-w/2,0),w0-w); y0=min(max(y*h0-h/2,0),h0-h); z=W/w
    for i,(px,py) in enumerate(((.4895,.399),(.455,.425),(.522,.420),(.472,.452),(.505,.448))):
        q=LG.ease((k*6-i)/1.0); 
        if q<=0: continue
        q*=.85+.15*math.sin(t*9+i*2); X=(px*w0-x0)*z; Y=(py*h0-y0)*z; r=70; g=np.zeros((2*r,2*r,3),np.float32); v,u=np.mgrid[-r:r,-r:r]; d=np.hypot(u,v); g+=(np.exp(-(d/5.5)**2)*1.0+np.exp(-d/16)*.38)[...,None]*np.array([255,190,95]); X=int(X);Y=int(Y); a[Y-r:Y+r,X-r:X+r]=(a[Y-r:Y+r,X-r:X+r]+g*q).clip(0,255).astype(np.uint8)
    return a
if __name__=='__main__':
    from PIL import Image
    cv2.imwrite('mask.png',M*255)
    fs=[opening(0,(.485,.50,.92)),opening(.55,(.485,.47,.80)),opening(1,(.485,.44,.70),.60,fire=1),opening(1,(.485,.45,.52),None,fire=1,moon=(800,520))]
    Image.fromarray(np.hstack([cv2.resize(a,(540,960),interpolation=cv2.INTER_AREA) for a in fs])).save('op.jpg',quality=90)
