import sys,os,subprocess,math; sys.path.insert(0,'/home/claude'); os.chdir('/home/claude/bru')
from ov import *; from multiprocessing import Pool
V=dict(b0=.25,b1=3.05,b2=6.55,b3=9.75,b4=14.35,b5=20.35,b6=23.95)
CUT=[0,2.95,6.4,9.3,14.1,20.15,23.8]; FOL=27.9; TOTAL=30.9
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); VIG=(1-.5*np.clip(np.hypot((xx-W/2)/W,(yy-H/2)/H*1.05)*1.55-.40,0,1)**1.3)[...,None]
rng=np.random.default_rng(4)
def noise(seed,s1,h=960,w=1600):
    r=np.random.default_rng(seed); z=np.zeros((h,w),np.float32); a=1.
    for k in range(5): n=r.random((max(2,int(h/s1*2**k*2.2)),max(2,int(w/s1*2**k)))).astype(np.float32); z+=a*cv2.resize(n,(w,h),interpolation=cv2.INTER_CUBIC); a*=.52
    z-=z.min(); return z/z.max()
FG1=noise(1,520); FG2=noise(2,380); CL=noise(3,700)
def drift(n,dx,dy=0): M=np.float32([[1.35,0,-dx],[0,1.35,-dy]]); return cv2.warpAffine(n,M,(W//2,H//2),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
up=lambda a:cv2.resize(a,(W,H),interpolation=cv2.INTER_LINEAR)
# --- castillo
BE=rd('/home/claude/src/bE.jpg'); BE=np.vstack([BE[:1225],BE[560:1225][::-1]]); MK=cv2.GaussianBlur(cv2.imread('/home/claude/r3d/maskE.png',0),(0,0),.9); MK=np.vstack([MK[:1225],np.full((665,1920),255,np.uint8)])
def moon():
    m=rd('/home/claude/cueva/moon.jpg'); h,w=m.shape[:2]; n=460; v,u=np.mgrid[-1:1:n*1j,-1:1:n*1j].astype(np.float32); r=np.hypot(u,v); z=np.sqrt(np.clip(1-r*r,0,1)); lon=np.arctan2(u,z); lat=np.arcsin(np.clip(v,-1,1)); a=cv2.remap(m,((lon/np.pi*.5+.5)*w).astype(np.float32),((lat/np.pi+.5)*h).astype(np.float32),cv2.INTER_LINEAR).astype(np.float32); return a*np.array([1.18,1.13,.98]),np.clip((1-r)*n/3,0,1)[...,None]
MO=moon()
# brujas: siluetas sacadas de los grabados de Goya
G={k:rd(f'/home/claude/src/{k}.jpg') for k in('vola','linda','hilan')}
PL=[(0,530),(70,468),(98,490),(118,520),(95,600),(100,745),(178,760),(135,700),(165,520),(155,430),(225,375),(330,390),(245,480),(200,545),(300,582),(268,520),(350,430),(475,378),(470,345),(400,300),(350,290),(385,270),(400,225),(455,175),(495,155),(525,160),(578,170),(578,60),(520,75),(490,130),(440,170),(405,205),(345,215),(325,165),(352,135),(378,135),(400,90),(392,40),(340,12),(270,25),(200,75),(100,88),(70,130),(0,165),(30,215),(20,290),(45,345),(30,400),(75,462),(0,515)]
PV=[(35,75),(110,85),(130,80),(155,105),(210,150),(290,155),(300,130),(280,70),(330,60),(350,30),(395,30),(400,65),(450,80),(450,140),(480,175),(560,175),(600,165),(608,205),(570,240),(490,315),(400,325),(355,320),(385,430),(398,590),(480,550),(545,565),(560,525),(610,525),(622,580),(560,600),(530,630),(575,660),(560,740),(480,740),(425,720),(425,800),(365,860),(330,895),(250,895),(230,845),(175,840),(175,770),(125,735),(130,655),(170,640),(110,630),(105,590),(130,565),(100,560),(55,597),(110,540),(70,545),(170,380),(250,290),(150,220),(120,130),(60,120)]
def silm(P,sz,bl):
    P=np.array(P,float); P-=P.min(0); k=sz/P.max(); P=P*k+10; w,h=(P.max(0)+12).astype(int); m=np.zeros((h*4,w*4),np.uint8); cv2.fillPoly(m,[np.int32(P*4)],255,cv2.LINE_AA)
    if len(PL)==len(P): a_=(np.array([(-40,560),(520,150)])-np.array(PL).min(0))*k*4+40; cv2.line(m,tuple(int(v) for v in a_[0]),tuple(int(v) for v in a_[1]),255,int(sz*.13),cv2.LINE_AA); cv2.ellipse(m,tuple(int(v) for v in a_[1]+np.array([sz*.18,-sz*.12])),(int(sz*.42),int(sz*.20)),-36,0,360,255,-1,cv2.LINE_AA)
    return cv2.GaussianBlur(cv2.resize(m,(w,h),interpolation=cv2.INTER_AREA),(0,0),bl)
WT={'a':silm(PV,84,1.5),'b':silm(PL,128,1.3),'c':silm(PV,66,1.7),'d':silm(PL,54,1.8),'e':silm(PL,40,1.7)}
def sil(a,s,x,y,ang,k=1.):
    m=WT[s]; h,w=m.shape; M=cv2.getRotationMatrix2D((w/2,h/2),ang,1); M[:,2]+=np.array([x-w/2,y-h/2]); q=cv2.warpAffine(m,M,(W,H),flags=cv2.INTER_LINEAR).astype(np.float32)[...,None]/255*k; a[:]=a*(1-q)+np.array([12,16,32])*q
def S0(t,u,D):
    p=u/D; q=.5*p+.5*ease(p); w=1560-260*q; cx=1128; cy=600; z=W/w; yo=790; M=np.float32([[z,0,W/2-cx*z],[0,z,yo-cy*z]])
    ph=cv2.warpAffine(BE,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(np.float32); al=cv2.warpAffine(MK,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)[...,None]/255; al=np.where((yy>yo+(1200-cy)*z-4)[...,None],1,al)
    ny=(yy/H)[...,None]; a=np.array([13,20,44])*(1-.3*ny)+np.array([34,46,84])*np.clip(ny*1.7,0,1); mx,my=735-20*p,430+22*p; d=np.hypot(xx-mx,yy-my)[...,None]; a=a+np.array([120,140,185])*np.exp(-(d/420)**1.25)*.85
    c=up(drift(CL,120+u*26,60))[...,None]; c=np.clip((c-.42)*2.4,0,1); 
    im,m=MO; n=im.shape[0]; X,Y=int(mx-n/2),int(my-n/2); r=a[Y:Y+n,X:X+n]; r[:]=r*(1-m)+im*m; a=a*(1-.62*c)+np.array([46,58,92])*c*.62*(.6+1.1*np.exp(-(d/430)**2))
    for s_,x0,y0,vx,vy,ph0,k0 in(('b',560,430,95,-22,0,.90),('a',660,300,70,16,1.7,.72),('c',300,300,74,-8,3.1,.66),('d',210,420,70,14,4.4,.58),('e',420,210,60,4,.6,.5)): sil(a,s_,x0+vx*u,y0+vy*u+9*math.sin(u*2.2+ph0),5*math.sin(u*1.9+ph0),k0)
    f0=up(drift(FG2,90+u*38,150))[...,None]; f0=np.clip((f0-.44)*1.5,0,.55); a=a*(1-f0*.55)+np.array([70,84,122])*f0*.55
    L=ph.mean(2,keepdims=True)/255; hb=(L**1.35)*np.array([64,82,130])*1.25+np.array([5,7,15]); a=a*(1-al)+hb*al
    for X_,Y_,s,k0 in((1490,560,16,.9),(975,560,13,.7)): 
        gx,gy=(X_-cx)*z+W/2,(Y_-cy)*z+yo; glow(a,gx,gy,s*z*2.2,(255,140,50),k0*(.8+.2*math.sin(t*11+X_))*ease((u-.2)/.5)*.0)
    f=up(drift(FG1,60+u*70,40)*.6+drift(FG2,260-u*46,10)*.4)[...,None]; b=np.clip((yy-760)/560,0,1)[...,None]**1.1; f=np.clip((f-.30)*1.9,0,1)*b+np.clip((yy-1180)/330,0,1)[...,None]*.74; f=np.clip(f,0,.93); a=a*(1-f)+np.array([54,66,98])*f
    return (a*VIG).clip(0,255).astype(np.uint8)
SPK=[(rng.uniform(0,1),rng.uniform(0,1),rng.uniform(.14,.34),rng.uniform(1.6,4.6),rng.uniform(0,6.28),rng.uniform(20,80)) for _ in range(120)]
def sparks(a,t,n=120):
    L=np.zeros((H//2,W//2,3),np.float32)
    for x,y,v,r,ph,am in SPK[:n]:
        q=(y+t*v)%1; X=x*W+am*math.sin(t*2.2+ph)+30*math.sin(t*.9+ph*2); Y=H*(1.03-q*1.05); k=(1-q)**.7*(.65+.35*math.sin(t*17+ph)); glow(L,X/2,Y/2,r*1.9,(1.,.42,.10),.35*k); glow(L,X/2,Y/2,r*.62,(1.,.80,.42),1.3*k)
    a+=up(L)*235
def fire(a,t,lum):
    fl=.80+.11*math.sin(t*8.7)+.08*math.sin(t*13.9+1)+.05*math.sin(t*21); g=np.exp(-((xx-W*.5-60*math.sin(t*3.1))/820)**2)*np.exp(-np.maximum(H*.98-yy,0)/900); return a*(.20+1.18*g*fl)[...,None]*np.array([1.22,.80,.45])
def eng(k,cx,cy,w,ang,t):
    b=warp(G[k],cx,cy,w,ang=ang).astype(np.float32); b=255*np.clip((b/255-.06)/.86,0,1)**1.25; a=fire(b,t,None); 
    n=up(drift(FG2,200+30*t,(t*260)%300))[...,None]; a+=np.clip((n-.45)*1.5,0,1)*np.clip((yy-900)/1000,0,1)[...,None]*np.array([120,46,12]); sparks(a,t); return (a*VIG).clip(0,255).astype(np.uint8)
def S1(t,u,D): p=u/D; q=.6*p+.4*ease(p); return eng('vola',2250-90*q,2050-560*q,2500-900*q,2.2*math.sin(u*1.3),t)
def witchface(t,u,q):
    b=warp(G['linda'],2330-8*q,1880+7*math.sin(u*2.2),860-50*q,ang=1.6*math.sin(u*2.2+.4)).astype(np.float32); b=255*np.clip((b/255-.06)/.86,0,1)**1.25; a=fire(b,t,None)*1.05
    n=up(drift(FG2,200+30*t,(t*200)%300))[...,None]; k=np.clip((yy-1150-60*np.sin(xx/170.+t))/190,0,1)[...,None]; ks=np.clip((330-xx+ (yy-1000)*.30)/170,0,1)[...,None]*np.clip((yy-760)/170,0,1)[...,None]; k=np.maximum(k,ks); a=a*(1-.97*k)+(np.array([26,13,7])+n*np.array([70,30,12]))*k; sparks(a,t); return (a*VIG).clip(0,255).astype(np.uint8)
def S2(t,u,D): p=u/D; q=.6*p+.4*ease(p); return witchface(t,u,q)
DM=rd('/home/claude/src/dem1.jpg'); _f=DM.astype(np.float32); _l=cv2.GaussianBlur(_f.max(2),(0,0),3); _k=np.where(_l>118,(118+(_l-118)*.30)/np.maximum(_l,1),1); _yy,_xx=np.mgrid[0:DM.shape[0],0:DM.shape[1]]; _n=np.exp(-(((_xx-862)/75.)**2+((_yy-1215)/210.)**2)**2); _k=_k*(1-_n*.18*(_l>118)); DD=(_f*cv2.GaussianBlur(_k.astype(np.float32),(0,0),2.5)[...,None]).clip(0,255).astype(np.uint8)
def S3(t,u,D):
    if u<.55: return np.zeros((H,W,3),np.uint8)
    v=u-.55; p=v/(D-.55); b=warp(DD,868,1346+6*p,1110-90*p,border=cv2.BORDER_REPLICATE).astype(np.float32); z=W/(1130-190*p); k=ease(v/2.6); hy=H*(1.0-1.15*ease(v/2.15)); m=np.clip((yy-hy)/520,0,1)[...,None]; b=255*(b/255)**.86; fl=.9+.07*math.sin(t*8.1)+.04*math.sin(t*13)
    a=b*(.10*k+1.28*m)*fl*np.array([1.05,.96,.88]); a*=(1-np.clip((yy-1300)/420,0,1)*.78)[...,None]; return (a*VIG).clip(0,255).astype(np.uint8)
NF={k:len(os.listdir(f'/home/claude/r3d/f{k}')) if os.path.isdir(f'/home/claude/r3d/f{k}') else 0 for k in 'DE'}
def seq(k,u):
    i=min(NF[k]-1,int(u*30+.51)); a=rd(f'/home/claude/r3d/f{k}/{i:04d}.jpg').astype(np.float32); g=a.mean(2,keepdims=True); return ((g+(a-g)*.88)*(VIG*.85+.17)).clip(0,255).astype(np.uint8)
S4=lambda t,u,D:seq('D',u); S5=lambda t,u,D:seq('E',u)
# match cut: ojos de la bruja (Hilan delgado) sobre los ojos de la diosa
EW=((1888,1738),(2055,1711)); ED=((733,1121),(971,1130))  # se ajustan en pantalla
def face(im,E,dist,ang,cx=540,cy=800,border=cv2.BORDER_REPLICATE):
    (x0,y0),(x1,y1)=E; s=dist/math.hypot(x1-x0,y1-y0); th=math.degrees(math.atan2(y1-y0,x1-x0))-ang; M=cv2.getRotationMatrix2D(((x0+x1)/2,(y0+y1)/2),th,s); M[0,2]+=cx-(x0+x1)/2; M[1,2]+=cy-(y0+y1)/2; return cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_CUBIC if s>1 else cv2.INTER_AREA,borderMode=border)
FN={}; EWR=(2055,1711); EDR=(971,1130)
def put(im,e,sc,X,Y,ang=0): M=cv2.getRotationMatrix2D(e,ang,sc); M[0,2]+=X-e[0]; M[1,2]+=Y-e[1]; return cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
def S6(t,u,D):
    k=ease((u-1.15)/.75); q=ease(u/1.9); ey=735
    if u>=1.9 and 'fin' in FN: a0,b=FN['fin']
    else:
        sw=2.05-.60*q; a0=put(G['hilan'],EWR,sw,640-285*q,ey+30*(1-q)).astype(np.float32); a0=255*np.clip((a0/255-.05)/.86,0,1)**1.2; b=255*(put(DD,EDR,1.52,716,ey).astype(np.float32)/255)**.74*np.array([1.05,.97,.89])*1.62
        if u>=1.9: FN['fin']=(a0,b)
    fl=.95+.03*math.sin(t*6.3)+.02*math.sin(t*10.1); a=a0*np.array([1.16,.86,.56])*.98*fl; edge=1180-640*k; m=ease_np((xx-edge+46)/92)[...,None]*(1 if k>0 else 0); a=a*(1-m)+b*fl*m
    if u<1.9: sparks(a,t,int(60*(1-ease((u-1.)/.9))))
    a*=1-.45*ease((t-FOL)/.4); return (a*VIG).clip(0,255).astype(np.uint8)
def ease_np(x): x=np.clip(x,0,1); return x*x*(3-2*x)
SH=[S0,S1,S2,S3,S4,S5,S6]
K=[(0,(('Burriac','T',164),('el castillo','B',84),('de las brujas','B',84))),(2.95,(('Lo eligieron para','B',40),('sus hechizos','T',66))),(6.4,(('Bailaban junto a','B',40),('una cueva prohibida','T',58))),(9.85,(('Pero antes mandaba…','B',42),)),(12.35,(('una diosa','T',84),)),(14.1,(('Hace más de 2.000 años','T',52),('perfumes, vasijas y cuernos de barro','B',34))),(20.15,(('¿Un túnel secreto','T',56),('hasta el castillo?','T',56))),(23.8,(('¿Las guardianas','T',60),('de la diosa?','T',60))),(FOL-.05,(('Síguenos','T',62),('para más historias que','B',36),('siempre estuvieron ahí','B',36)))]
GO='Goya, Los Caprichos · Rijksmuseum · dominio público'; DC='Museo Castello Ursino, Catania · Foto: G. Dall’Orto · uso con atribución'
LG=[('Según la leyenda','Foto: Alexhj · CC BY-SA 3.0 ES · con efectos'),('Según la leyenda',GO),('Según la leyenda',GO),('Imagen ilustrativa: Diosa Deméter (terracota, s. V a. C.)',DC),('Recreación',''),('Recreación','Silueta: foto de Alexhj · CC BY-SA 3.0 ES'),('Imágenes ilustrativas','Goya, «Hilan delgado» · Busto de Deméter (Catania), foto: G. Dall’Orto')]
def frame(t):
    i=max(j for j,c in enumerate(CUT) if t>=c-1e-6); E=CUT[1:]+[TOTAL]; u=t-CUT[i]; fr=SH[i](t,u,E[i]-CUT[i])
    if i in(1,2,5,6) and u<.25: pv=SH[i-1](CUT[i]-.001,CUT[i]-.001-CUT[i-1],CUT[i]-CUT[i-1]); k=ease(u/.25); fr=cv2.addWeighted(pv,1-k,fr,k,0)
    fr=np.ascontiguousarray(fr); black=i==3 and u<.55
    if not black:
        j=[q for q,k in enumerate(K) if t>=k[0]-1e-6][-1]; a=1 if j==0 else ease((t-K[j][0])/.3); c=card(K[j][1])
        if a<1 and j not in(3,): o=card(K[j-1][1]); over(fr,o,56,CB-o.shape[0],1-ease((t-K[j][0])/.14))
        over(fr,c,56-(1-a)*24,CB-c.shape[0],a); putlegal(fr,*LG[i])
    if i==4 and u<4.7: follow(fr,(t-CUT[4]-1.6),a=1-ease((u-4.1)/.4),cy=330,W_=236,H_=66,fs=30,cx=196,s=.55)
    if t>=FOL: follow(fr,t-FOL,cy=1040)
    return fr
SEG=45; N=int(round(TOTAL*FPS))
def seg(k):
    if os.path.exists(f'seg/{k:03d}.mp4'): return
    p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','medium','-crf','18','-maxrate','14M','-bufsize','20M','-threads','1','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-f','mp4',f'seg/{k:03d}.tmp'],stdin=subprocess.PIPE)
    for n in range(k*SEG,min(N,(k+1)*SEG)): p.stdin.write(frame(n/FPS).tobytes())
    p.stdin.close(); assert p.wait()==0; os.rename(f'seg/{k:03d}.tmp',f'seg/{k:03d}.mp4')
if __name__=='__main__':
    os.makedirs('seg',exist_ok=True); K_=range(math.ceil(N/SEG))
    with Pool(2) as p: list(p.imap_unordered(seg,K_))
    open('seg/l.txt','w').write(''.join(f"file '{k:03d}.mp4'\n" for k in K_)); subprocess.run(['ffmpeg','-y','-v','error','-f','concat','-i','seg/l.txt','-i','aud/mix.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-t',str(TOTAL),'-movflags','+faststart',sys.argv[1]],check=True)
