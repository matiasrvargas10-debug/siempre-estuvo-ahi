import cv2,sys,math,subprocess,numpy as np
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(2)
W,H,FPS=1080,1920,30; F="/home/claude/fonts/"
font=lambda n,s:ImageFont.truetype(F+n,s)
T=lambda s:font("Fraunces-Bold.ttf",s);B=lambda s:font("Inter-SemiBold.ttf",s);HV=lambda s:font("Inter-ExtraBold.ttf",s)
CREMA=(243,235,221);LAD=(181,69,47);OSC=(42,30,23)
ease=lambda x:(lambda v:v*v*(3-2*v))(max(0.,min(1.,x)))
rd=lambda p:cv2.cvtColor(cv2.imread(p),cv2.COLOR_BGR2RGB)
to3=lambda M:np.vstack([M,[0,0,1]])
# ---------- capas, todas en el sistema V (satelite girado, mar abajo)
def gpx(lat,lon,z=16):
    n=2**z*256;return (lon+180)/360*n,(1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n
SX=int((2.365+180)/360*2**16);SY=int((1-math.asinh(math.tan(math.radians(41.600)))/math.pi)/2*2**16)
c=gpx(41.5385,2.4445);R=cv2.getRotationMatrix2D((0,0),-42,.75)
off=np.array([900,700.])-R[:,:2]@np.array(c)+R[:,:2]@np.array([SX*256,SY*256.])
MS=np.hstack([R[:,:2],off[:,None]])
M78=np.load('img/M78_vsat.npy'); M13=np.array([[1.665,0,20.],[0,1.665,-1234.]])
def mips(im,n=4):
    L=[im]
    for _ in range(n): L.append(cv2.resize(L[-1],None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA))
    return L
sat=rd('img/satg.jpg'); sat=cv2.LUT(sat,np.clip((np.arange(256)/255.)**.92*265,0,255).astype(np.uint8))
m78=rd('img/m1878.png')[62:2905,62:4180]; O78=np.array([62,62.])
# version solo negro
f=m78.astype(np.int16); red=f[...,0]-(f[...,1]+f[...,2])//2
red0=red-cv2.GaussianBlur(np.clip(red,0,30).astype(np.float32),(0,0),40)
mk=(red0>13).astype(np.uint8); mk=cv2.dilate(mk,np.ones((5,5),np.uint8))
ink=(cv2.GaussianBlur(m78[...,1].astype(np.float32),(0,0),30)-m78[...,1]>14).astype(np.uint8); ink=cv2.dilate(ink,np.ones((5,5),np.uint8))
wt=(1-ink).astype(np.float32); pap=np.zeros(m78.shape,np.float32); den=cv2.GaussianBlur(wt,(0,0),14)+1e-3
for k in range(3): pap[...,k]=cv2.GaussianBlur(m78[...,k]*wt,(0,0),14)/den
rat=np.clip((m78[...,0]/(pap[...,0]+1)-.0),0,1.); rat=np.where(rat>.74,1,rat*1.15).clip(0,1)
nr=np.clip(pap*rat[...,None],0,255); a=cv2.GaussianBlur(mk.astype(np.float32),(0,0),1.)[...,None]
blk=(m78*(1-a)+nr*a).astype(np.uint8)
m78=m78.astype(np.float32); m78[...,1:]*=1-.24*a*np.clip((red0-24)/22,0,1)[...,None]; m78=m78.clip(0,255).astype(np.uint8)
m13=rd('img/m1813.png')[:1738]
lab=cv2.cvtColor(m13,cv2.COLOR_RGB2LAB); pk=((lab[...,1]>139)).astype(np.uint8); z=np.zeros_like(pk); z[1035:1255,355:770]=1; pk*=z
pk=cv2.morphologyEx(pk,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8)); n,lb,st,_=cv2.connectedComponentsWithStats(pk)
pk=(np.isin(lb,[i for i in range(1,n) if st[i,4]>60])).astype(np.uint8)*255; pk=cv2.GaussianBlur(cv2.dilate(pk,np.ones((5,5),np.uint8)),(0,0),2.5)
m13=cv2.addWeighted(m13,1.35,cv2.GaussianBlur(m13,(0,0),1.6),-.35,0)
shift=lambda M,o:np.hstack([M[:,:2],(M[:,:2]@o+M[:,2])[:,None]])
LAY={'sat':(mips(sat),MS),'78':(mips(m78),shift(M78,O78)),'blk':(mips(blk),shift(M78,O78)),'13':(mips(m13,2),M13),'pk':(mips(pk,2),M13)}
AL=np.full(m78.shape[:2],255,np.uint8);LAY['al']=(mips(AL),shift(M78,O78))
def cam(cx,cy,w): s=W/w; return np.array([[s,0,W/2-s*cx],[0,s,H/2-s*cy]])
def smp(n,C,border=cv2.BORDER_CONSTANT):
    L,M=LAY[n]; A=(to3(C)@to3(M)); s=math.hypot(A[0,0],A[1,0]); l=0
    while s<.6 and l<len(L)-1: s*=2;l+=1
    k=2.**l; A=A@np.array([[k,0,(k-1)/2],[0,k,(k-1)/2],[0,0,1]])
    return cv2.warpAffine(L[l],A[:2],(W,H),flags=cv2.INTER_CUBIC if s>1.2 else cv2.INTER_LINEAR,borderMode=border)
def mix(a,b,m): # m uint8 mono
    m3=cv2.merge([m,m,m]); return cv2.add(cv2.multiply(a,255-m3,scale=1/255.),cv2.multiply(b,m3,scale=1/255.))
dim=lambda im,k:cv2.convertScaleAbs(im,alpha=k)
G=lambda x,y:(M78[:,:2]@np.array([x,y])/.4+M78[:,2])       # coord del plano (0.4) -> V
P=lambda x,y:(M78[:,:2]@np.array([x,y])+M78[:,2])          # coord plano 1/4 -> V
def path(keys,t):  # [(t,cx,cy,w)]
    if t<=keys[0][0]: return keys[0][1:]
    for a,b in zip(keys,keys[1:]):
        if t<=b[0]:
            u=(t-a[0])/(b[0]-a[0]); u=u*.35+ease(u)*.65
            return a[1]+(b[1]-a[1])*u,a[2]+(b[2]-a[2])*u,math.exp(math.log(a[3])+(math.log(b[3])-math.log(a[3]))*u)
    return keys[-1][1:]
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
def radial(cx,cy,r,s=26): return np.clip((r-np.sqrt((xx-cx)**2+(yy-cy)**2))/s*127+127,0,255).astype(np.uint8)
def ring(im,cx,cy,r,col=(255,236,200),w=5): cv2.circle(im,(int(cx),int(cy)),int(max(r,1)),col,w,cv2.LINE_AA)
S=[0.25,3.0,7.4,11.5,15.5,19.7,22.7,26.8,29.4]; TOTAL=34.6
city=(1010,650)
BORD=np.array([G(*p) for p in [(240,712),(272,600),(300,345),(455,168),(540,235),(905,243),(955,275),(1040,205),(1205,205),(1283,318),(1200,345),(1128,445),(1265,448),(1515,428),(1512,470),(1320,890),(1302,985),(1000,950),(650,935),(290,912),(290,715)]])
ROC=np.array([[1435,318],[1437,520],[1262,541],[1178,546],[1222,489],[1287,464],[1240,390],[1350,338]],np.float32)
def on78(C,kind,bgk=.55):
    al=smp('al',C); im=smp(kind,C)
    if al.min()==255: return im
    bg=cv2.GaussianBlur(cv2.resize(smp('sat',C),(270,480)),(0,0),2); bg=dim(cv2.resize(bg,(W,H)),bgk); return mix(bg,im,al)
NAMES=[P(1925,1362),P(1190,1888),P(2590,2126),P(2262,1888),P(2960,2412)]
def scene(t):
    if t<7.1:
        k=path([(0,1010,560,820),(1.5,1000,440,1290),(3.0,1000,440,1240),(5.4,1010,610,800),(7.4,1010,640,700)],t); C=cam(*k)
        u=(t-1.0)/1.45
        if u<=0: return smp('sat',C)
        b=smp('13',C)
        if t>5.2:
            q=ease((t-5.4)/.5); pm=smp('pk',C); d=cv2.addWeighted(cv2.cvtColor(cv2.cvtColor(b,cv2.COLOR_RGB2GRAY),cv2.COLOR_GRAY2RGB),.45*q,b,1-.0*q-.45*q,0); d=dim(d,1-.38*q); 
            hi=cv2.convertScaleAbs(b,alpha=1+.12*q); b=mix(d,hi,pm)
            e=cv2.morphologyEx((pm>127).astype(np.uint8),cv2.MORPH_GRADIENT,np.ones((7,7),np.uint8))*255; e=cv2.GaussianBlur(e,(0,0),1.5); pul=q*(.65+.35*math.sin((t-5.4)*6)); b=mix(b,np.full_like(b,(255,248,230)),dim(e,pul))
        if u>=1: return b
        p=(C@np.array([*city,1])); r=ease(u)*1500; im=mix(smp('sat',C),b,radial(*p,r)); ring(im,*p,r); return im
    if t<11.3:
        k=path([(7.1,1010,640,715),(8.5,962,690,1250),(10.0,962,685,1175),(11.5,*G(700,560),345)],t);C=cam(*k); return on78(C,'blk')
    if t<15.3:
        k=path([(11.3,*G(695,562),365),(11.5,*G(700,560),345),(13.2,*G(715,555),300),(15.5,*G(690,520),245)],t);C=cam(*k)
        b=on78(C,'blk'); u=(t-13.15)/.8
        if u<=0: return b
        r_=on78(C,'78'); r_=r_ if u>=1 else r_
        if u>=1: return r_
        p=(W*.5,H*.45); im=mix(b,r_,radial(*p,ease(u)*1300)); ring(im,*p,ease(u)*1300,(205,70,50),7); return im
    if t<17.4: return on78(cam(*path([(15.3,*G(455,800),215),(17.4,*G(575,560),190)],t)),'78')
    if t<19.5: return on78(cam(*path([(17.4,*G(1190,640),240),(19.5,*G(1090,470),200)],t)),'78')
    if t<22.5:
        C=cam(*path([(19.5,980,640,860),(21.0,1010,470,1270),(22.5,1050,450,1150)],t)); s=smp('sat',C); q=ease((t-20.1)/.6)
        pts=(C[:,:2]@BORD.T+C[:,2:]).T
        m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.int32(pts*16)],255,cv2.LINE_AA,4); s2=mix(s,dim(s,1-.55*q),m)
        im=mix(s2,smp('78',C),dim(smp('al',C),1-q))
        if q>0:
            ov=im.copy(); cv2.polylines(ov,[np.int32(pts*16)],True,(255,214,120),7,cv2.LINE_AA,4); im=cv2.addWeighted(ov,q,im,1-q,0)
        q2=ease((t-20.95)/.35)
        if q2>0:
            rp=(C[:,:2]@ROC.T+C[:,2:]).T; ov=im.copy(); cv2.fillPoly(ov,[np.int32(rp*16)],(226,84,56),cv2.LINE_AA,4); im=cv2.addWeighted(ov,.42*q2,im,1-.42*q2,0); cv2.polylines(im,[np.int32(rp*16)],True,(255,240,225),5,cv2.LINE_AA,4)
            p=rp.mean(0); v=((t-20.95)%1.0); ov=im.copy(); ring(ov,*p,40+190*v,(255,255,255),6); im=cv2.addWeighted(ov,1-v,im,v,0)
        return im
    if t<26.6:
        C=cam(*path([(22.5,*G(860,600),560),(23.75,*G(860,600),500),(24.3,*G(905,640),235),(24.6,*G(905,650),225),(25.1,*G(1150,560),235),(25.45,*G(1155,555),228),(26.0,*G(1420,300),240),(26.6,*G(1440,285),225)],t)); return on78(C,'78')
    if t<29.2:
        d=.52; i=min(int((t-26.6)/d),4); u=(t-26.6)/d-i; a=NAMES[i]; w=132
        if i<4 and u>.62: # latigazo
            v=ease((u-.62)/.38); b=NAMES[i+1]; pos=a+(b-a)*v; w=132+150*math.sin(math.pi*v); im=on78(cam(*pos,w),'78'); L=np.hypot(*(b-a)); k=int(6+60*math.sin(math.pi*v)); ang=math.degrees(math.atan2(*(b-a)[::-1])); K=np.zeros((k,k),np.float32); K[k//2]=1; K=cv2.warpAffine(K,cv2.getRotationMatrix2D((k/2,k/2),-ang,1),(k,k)); 
            sm=cv2.resize(im,(W//2,H//2)); kk=max(3,k//2); K=cv2.resize(K,(kk,kk)); return cv2.resize(cv2.filter2D(sm,-1,K/K.sum()),(W,H))
        return on78(cam(*a,w*(1-.05*min(u,1) if i<4 else 1-.06*u)),'78')
    C=cam(*path([(29.2,980,560,900),(TOTAL,1000,600,640)],t)); x=W*(.5+.46*math.sin((t-29.2)*1.15-1.2)); x=int(x)
    im=smp('sat',C); m=on78(C,'78',1.0); im[:,:x]=m[:,:x]; cv2.line(im,(x,0),(x,H),(255,248,235),6); return im
CUT=[(7.1,.35),(15.3,.25),(17.4,.25),(19.5,.3),(22.5,.3),(26.6,.2),(29.2,.3)]
# ---------- tarjetas
def text_layer(lines,ex=None,bottom=1730):
    ov=Image.new("RGBA",(W,H),(0,0,0,0));d=ImageDraw.Draw(ov); hs=[int(f.size*1.2) for _,f,_ in lines]; ws=[d.textlength(s,font=f) for s,f,_ in lines]
    assert max(ws)<=800,(lines,ws)
    bw=max(ws)+68;bh=sum(hs)+42;y0=bottom-bh
    d.rounded_rectangle((56,y0,56+bw,bottom),22,fill=CREMA+(230,)); d.rectangle((56,y0+18,63,bottom-18),fill=LAD+(255,)); y=y0+18
    for (s,f,c),h in zip(lines,hs):
        if s: d.text((90,y),s,font=f,fill=c+(255,))
        y+=h
    return ov
CR={'s':"Satélite: Esri, Maxar",'13':"Clemente Tor · Biblioteca Virtual del Patrimonio Bibliográfico · CC BY 4.0",'78':"Fuente: ICGC",'m':"Fuente: ICGC · Satélite: Esri, Maxar"}
def cred(k):
    ov=Image.new("RGBA",(W,H),(0,0,0,0));d=ImageDraw.Draw(ov);f=B(24);d.text((W-d.textlength(CR[k],font=f)-36,H-62),CR[k],font=f,fill=(255,255,255,225),stroke_width=2,stroke_fill=(0,0,0,170));return ov
arr=lambda o:np.asarray(o)
CARDS=[(0,2.75,[("¿QUÉ HABÍA",T(96),LAD),("ANTES?",T(96),LAD)]),
(2.75,7.1,[("1813",T(150),LAD)]),(7.1,11.3,[("1878",T(150),LAD)]),
(11.3,13.15,[("NEGRO: existía",T(66),OSC),("",T(66),LAD)]),(13.15,15.3,[("NEGRO: existía",T(66),OSC),("ROJO: un plan",T(66),LAD)]),
(15.3,19.5,[("DIBUJADA ANTES",T(66),LAD),("DE EXISTIR",T(66),LAD)]),(19.5,22.5,[("Rocafonda",T(84),LAD)]),
(22.5,26.6,[("¿NEGRO, ROJO",T(72),LAD),("O NO SALE?",T(72),LAD)]),(26.6,29.2,[("ESCRIBE TU CALLE",T(66),LAD),("",T(66),LAD)]),
(29.2,99,[("Síguenos",T(70),OSC),("para más historias que",B(40),LAD),("siempre estuvieron ahí",B(40),LAD)])]
CL=[(a,b,arr(text_layer(l))) for a,b,l in CARDS]; CRL={k:arr(cred(k)) for k in CR}
CT=[(0,1.7,'s'),(1.7,7.1,'13'),(7.1,19.5,'78'),(19.5,22.5,'m'),(22.5,29.2,'78'),(29.2,99,'m')]
def over(im,ov,a=1.,dy=0):
    ys=np.where(ov[...,3].any(1))[0]; y0,y1=ys[0],ys[-1]+1; o=ov[y0:y1]; y0+=dy;y1+=dy; m=(o[...,3].astype(np.float32)*a).astype(np.uint8); im[y0:y1]=mix(im[y0:y1],o[...,:3].copy(),m)
SH=np.repeat(np.clip(255*(1-np.clip((np.arange(H)/H-.86)/.14,0,1)*.45),0,255).astype(np.uint8)[:,None],W,1); SH=cv2.merge([SH]*3)
CX=495
def follow(fr,t0,t):
    ov=Image.new("RGBA",(W,H),(0,0,0,0));d=ImageDraw.Draw(ov);p=t-t0;bw,bh=520,130;x0,y0=CX-bw/2,1270;ck=p>1.4
    sc=.92 if 1.25<p<1.45 else 1.;bx=x0+bw*(1-sc)/2;by=y0+bh*(1-sc)/2
    d.rounded_rectangle((bx,by,bx+bw*sc,by+bh*sc),28,fill=(60,60,60,255) if ck else (0,149,246,255)); s="Siguiendo ✓" if ck else "Seguir";f=HV(56)
    d.text((CX-d.textlength(s,font=f)/2,by+bh*sc/2-36),s,font=f,fill=(255,255,255,255))
    hx=CX+300-120*ease(p/1.2);hy=y0+300-190*ease(p/1.2);r=26 if 1.25<p<1.5 else 34
    d.ellipse((hx-r,hy-r,hx+r,hy+r),fill=(255,255,255,235),outline=(0,0,0,200),width=4)
    if 1.3<p<1.9: rr=40+(p-1.3)*200;d.ellipse((hx-rr,hy-rr,hx+rr,hy+rr),outline=(255,255,255,int(255*(1-(p-1.3)/.6))),width=6)
    over(fr,arr(ov),min(1,p/.25))
FT0=30.15
def frame(t):
    im=scene(t)
    for c,d in CUT:
        if c<=t<c+d: im=cv2.addWeighted(scene(c-.001),1-ease((t-c)/d),im,ease((t-c)/d),0)
    im=cv2.multiply(im,SH,scale=1/255.)
    for a,b,o in CL:
        if a<=t<b:
            q=1 if a in(0,13.15) else ease((t-a)/.28); over(im,o,q,int((1-q)*26))
    if 26.6<=t<29.2: # flecha hacia los comentarios
        y=1668+int(5*math.sin((t-26.6)*9)); cv2.arrowedLine(im,(120,y-24),(120,y+30),LAD[:],11,cv2.LINE_AA,tipLength=.5)
    for a,b,k in CT:
        if a<=t<b: over(im,CRL[k])
    if t>=FT0: follow(im,FT0,t)
    return im
if __name__=="__main__":
    if sys.argv[1]=='st':
        ts=list(map(float,sys.argv[3:]));n=len(ts);sheet=np.zeros((640*((n+5)//6),360*6,3),np.uint8)
        for i,t in enumerate(ts): sheet[640*(i//6):640*(i//6)+640,360*(i%6):360*(i%6)+360]=cv2.resize(frame(t),(360,640),interpolation=cv2.INTER_AREA)
        cv2.imwrite(sys.argv[2],cv2.cvtColor(sheet,cv2.COLOR_RGB2BGR));sys.exit()
    p=subprocess.Popen(f"ffmpeg -y -v error -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -preset fast -crf 22 -pix_fmt yuv420p video.mp4".split(),stdin=subprocess.PIPE)
    for n in range(int(TOTAL*FPS)): p.stdin.write(frame(n/FPS).tobytes())
    p.stdin.close();p.wait()
