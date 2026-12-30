import sys,os,math,subprocess,random; sys.path.insert(0,'/home/claude'); os.chdir('/home/claude/tun')
from ov import *; from multiprocessing import Pool
V=dict(a0=.25,a1=2.7,a2=6.15,a3=9.1,a4=11.0,a5=14.0,a6=17.45,a7=21.25,a8=24.5,a9=26.35,a10=29.55,a11=32.75)
CUT=[0,5.95,8.95,13.8,17.35,24.25,32.4]; FOL=34.6; TOTAL=37.6
rng=np.random.default_rng(5)
SAT=rd('img/sat18.jpg'); SC=(1900,2300)
R0=cv2.getRotationMatrix2D((2600,2440),-42,1); R0[:,2]+=np.array(SC)-np.array((2600,2440)); SAT=cv2.warpAffine(SAT,R0,(3800,5000),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def spread(n,rad,dmin):
    P=[(0.,-30.)]; 
    while len(P)<n:
        a=rng.uniform(0,2*math.pi); r=rad*math.sqrt(rng.uniform(0,1)); p=(r*math.cos(a)*.95,r*math.sin(a)*1.25)
        if all(math.hypot(p[0]-q[0],p[1]-q[1])>dmin for q in P): P.append(p)
    return P
HP=[(SC[0]+x,SC[1]+y) for x,y in spread(133,640,74)]; HR=[float(np.clip(rng.lognormal(3.14,.26),16,38)) for _ in HP]; HR[0]=40
order=sorted(range(133),key=lambda i:(0 if abs(HP[i][1]-SC[1]-10)>330 and HR[i]>22 else 1)*400+rng.uniform(0,300)); HT=[0]*133
for k,i in enumerate(order): HT[i]=-.75+.055*k if k<14 else (.5+(k-14)*.105 if k<34 else 2.75+2.35*((k-34)/98)**.85)
SHP=[[rng.uniform(.03,.085,3),rng.uniform(0,6.28,3)] for _ in HP]
def hole(a,X,Y,r,k,t,i):
    """agujero en el suelo: borde roto y oscuro, paredes de tierra en sombra y luz que sube desde el fondo"""
    R=r*ease(k)*(1+.12*math.sin(min(k,1)*math.pi))
    if R<1.5: return
    B=int(R*2.6)+5; x0,x1,y0,y1=max(0,int(X)-B),min(W,int(X)+B),max(0,int(Y)-B),min(H,int(Y)+B)
    if x1<=x0 or y1<=y0: return
    v,u=np.mgrid[y0:y1,x0:x1].astype(np.float32); u-=X; v-=Y; d=np.sqrt(u*u+v*v); th=np.arctan2(v,u); am,ph=SHP[i]; ro=sum(am[j]*1.35*np.sin((j+2)*th+ph[j]) for j in range(3)); e=R*(1+ro+.030*np.sin(5*th+ph[0]*3)+.028*np.sin(8*th+ph[1]*5)+.020*np.sin(13*th+ph[2]*2)); e2=R*(1.42+ro*1.5+.07*np.sin(6*th+ph[1]*2)+.06*np.sin(11*th+ph[2]*4))
    fl=.86+.10*math.sin(t*9+i*1.7)+.06*math.sin(t*15.7+i); q=a[y0:y1,x0:x1]
    m2=np.clip((e2-d)/(R*.20),0,1)[...,None]; crumb=np.array([34,25,18],np.float32)*(.75+.5*np.sin(17*th+ph[0])*np.sin(d*.9+ph[1]))[...,None]; q[:]=q*(1-.88*m2)+crumb*.62*m2
    q+=(np.exp(-np.maximum(d-e,0)/(R*.55))*(d>e)*np.clip(.5-.5*v/(d+1e-3),0,1)*fl*.16)[...,None]*np.array([255,140,52],np.float32)
    m=np.clip((e-d)/1.3+.5,0,1)[...,None]; ox,oy=u-R*.08,v-R*.62; core=np.clip(1-np.sqrt((ox/(R*1.05))**2+(oy/(R*.95))**2),0,1)**1.6; core*=np.clip((e-d)/(R*.14),0,1); wall=np.clip((v/R+.55)/1.4,0,1)**1.4; dep=np.clip((e-d)/(R*.34),0,1)
    c=np.array([14,7,3])+(wall*dep*fl)[...,None]*np.array([168,78,24])+(core**.75*fl)[...,None]*np.array([255,196,112])*.95; q[:]=q*(1-m)+c.clip(0,255)*m
    lip=np.exp(-((d-e)/1.7)**2)*np.clip(-v/R*.8-.1,0,1); q+=lip[...,None]*np.array([255,170,90])*.16*fl
def S0(t,u,D):
    w=1500*(1180/1500)**(u/D)-60*ease(u/.5)*0; cx,cy=SC[0]+30,SC[1]+110*0+20; ang=3.2*(u/D)-1.6; z=W/w; a=warp(SAT,cx,cy,w,ang=ang).astype(np.float32)
    dk=.72-.30*ease(t/1.2); a=a*dk*np.array([1-.18*(1-dk),1-.10*(1-dk),1.03],np.float32); M=cv2.getRotationMatrix2D((cx,cy),ang,z); M[0,2]+=W/2-cx; M[1,2]+=H/2-cy
    for i in range(133):
        k=(t-HT[i])/.38
        if k>0: X,Y=M@np.array([*HP[i],1]); hole(a,X,Y,HR[i]*z,min(k,1),t,i)
    a*=VIG; return a.clip(0,255).astype(np.uint8)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); VIG=(1-.42*np.clip(np.hypot((xx-W/2)/W,(yy-H/2)/H*1.05)*1.55-.42,0,1)**1.4)[...,None]
def seq(k,u,D):
    p=f'/home/claude/r3d/f{k}'; n=NF[k]; i=min(n-1,int(u*30+.51)); a=rd(f'{p}/{i:04d}.jpg').astype(np.float32); g=a.mean(2,keepdims=True); return ((g+(a-g)*.84)*(VIG*.85+.17)).clip(0,255).astype(np.uint8)
NF={k:len(os.listdir(f'/home/claude/r3d/f{k}')) if os.path.isdir(f'/home/claude/r3d/f{k}') else 0 for k in 'ABCDE'}
# calle + corte del terreno
def strata():
    P=rd('/home/claude/src/pujol.jpg'); P=cv2.resize(P,None,fx=.75,fy=.75,interpolation=cv2.INTER_AREA); P=P[:1920,150:1230]; r=np.random.default_rng(2)
    T=rd('/home/claude/r3d/rock_c.png').astype(np.float32); T=np.tile(T,(2,1,1))[:2700,:1080]; Y=np.arange(2700)[:,None]; X=np.arange(1080)[None]; wv=lambda s,a,f:a*np.sin(X/f+s)+a*.5*np.sin(X/f*2.7+s*2)
    base=T*np.array([1.05,.98,.92]); g=lambda y:np.clip((Y-(y+wv(y,14,170)))/14,0,1)[...,None]
    c=T*np.array([.46,.44,.44]); c=c*(1-g(150))+T*np.array([.50,.40,.33])*g(150); c=c*(1-g(520))+T*np.array([.78,.62,.47])*g(520); c=c*(1-g(1000))+base*g(1000)
    for _ in range(420):
        y=r.uniform(170,1100); x=r.uniform(0,1080); a=8+26*r.uniform()**2.2; b=a*r.uniform(.55,.85); an=r.uniform(-60,60); col=np.array([128,116,102])*r.uniform(.40,.78); q=np.zeros((2700,1080),np.uint8) if 0 else None
        cv2.ellipse(c,(int(x),int(y+4)),(int(a),int(b)),an,0,360,(col*.30).tolist(),-1,cv2.LINE_AA); cv2.ellipse(c,(int(x),int(y)),(int(a),int(b)),an,0,360,col.tolist(),-1,cv2.LINE_AA); cv2.ellipse(c,(int(x-a*.15),int(y-b*.25)),(int(a*.6),int(b*.45)),an,0,360,(col*1.10).tolist(),-1,cv2.LINE_AA)
    c=c+(T-cv2.GaussianBlur(T,(0,0),6))*.7
    for k in range(8): x=int(k*150-40); cv2.rectangle(c,(x,0),(x+142,86),(np.array([118,114,112])*r.uniform(.85,1.1)).tolist(),-1); cv2.line(c,(x+146,0),(x+146,90),(38,33,30),7)
    cv2.line(c,(0,91),(1080,91),(30,25,22),12); c*=(1-.62*np.clip(Y/1500,0,1))[...,None]; return np.vstack([P.astype(np.float32),c]).clip(0,255).astype(np.uint8)
ST=None
def S1(t,u,D):
    global ST
    if ST is None: ST=strata()
    p1=ease((u-.75)/1.35); cy=960+p1*2560; w=1080-90*ease(u/1.0)-160*p1*0; z=ease((u-1.95)/.98); w=math.exp(math.log(w)*(1-z)+math.log(320)*z); C=ST
    if p1>0:
        C=ST[int(max(0,cy-1000)):int(cy+1000)]; oy=int(max(0,cy-1000))
    else: oy=0
    a=warp(C,540,cy-oy,w).astype(np.float32)
    if p1>.05: a*=1-.35*p1
    if p1>.35 and NF['A']+1:
        s=W/w; cz=1+1.35*(1-z)*(z>0); cz=min(cz,1.25) if z>.5 else 1+.5*z; iw,ih=int(320*s*cz)+2,int(320*16/9*s*cz)+4; X,Y=W/2,(3520-cy)*s+H/2; im=cv2.resize(seq('A',0,0) if NF['A'] else np.zeros((H,W,3),np.uint8),(iw,ih),interpolation=cv2.INTER_AREA); x0,y0=int(X-iw/2),int(Y-ih/2); big_=cv2.warpAffine(im,np.float32([[1,0,x0],[0,1,y0]]),(W,H),borderMode=cv2.BORDER_REPLICATE).astype(np.float32); X0,Y0,X1,Y1=max(0,x0),max(0,y0),min(W,x0+iw),min(H,y0+ih)
        if Y1>Y0 and X1>X0:
            dx=(xx-X)/(iw*.47); dy=(yy-Y)/(ih*.49); d=np.maximum(np.abs(dx),np.where(dy<-.45,np.hypot(dx,(dy+.45)/.55),np.abs(dy))); n=.03*np.sin(np.arctan2(dy,dx)*9)+.02*np.sin(np.arctan2(dy,dx)*17+1); e=1.0+1.2*ease((z-.90)/.10); m=np.clip((e+n-d)/.05,0,1)[...,None]
            a+=np.exp(-np.maximum(d-1,0)*2.4)[...,None]*np.array([150,74,24])*.8*(1-m); a=a*(1-m)+big_*m
    if u<.8: a*=1
    return a.clip(0,255).astype(np.uint8)
S2=lambda t,u,D:seq('A',u,D); S3=lambda t,u,D:seq('B',u,D); S5=lambda t,u,D:seq('C',u,D)
MP=rd('/home/claude/mapas_prueba/img/m1813.jpg'); MP=cv2.resize(MP,None,fx=2,fy=2,interpolation=cv2.INTER_LANCZOS4); MP=cv2.addWeighted(MP,1.5,cv2.GaussianBlur(MP,(0,0),2.4),-.5,0); lab=cv2.cvtColor(MP,cv2.COLOR_RGB2LAB); PK=(cv2.GaussianBlur(lab[...,1],(0,0),2)>140); PK[:2050]=0; PK[2500:]=0; PK[:,:700]=0; PK[:,1560:]=0
PZ=(1168,2262); yp,xp=np.nonzero(PK); r2=np.random.default_rng(8); MD=[]
TWN=cv2.dilate(PK.astype(np.uint8),np.ones((61,61),np.uint8)); yp,xp=np.nonzero(TWN)
while len(MD)<46:
    j=r2.integers(len(xp)); q=(xp[j],yp[j])
    if math.hypot(q[0]-PZ[0],(q[1]-PZ[1])*1.1)>128 and all(math.hypot(q[0]-m[0],q[1]-m[1])> 41 for m in MD): MD.append(q)
def S4(t,u,D):
    p=.6*u/D+.4*ease(u/D); w=1010-450*p; cx=1190-14*p; cy=2305-10*p; z=W/w; b=warp(MP,cx,cy,w).astype(np.float32); X=lambda q:((q[0]-cx)*z+W/2,(q[1]-cy)*z+H/2)
    a=b*np.array([.34,.31,.31])
    for i,q in enumerate(MD): x,y=X(q); hole(a,x,y,8.6*z*(.8+.5*((i*37%10)/10)),min(1,max(0,(u-.12-.017*i)/.3)),t,i)
    zx,zy=X(PZ); th=np.arctan2(yy-zy,xx-zx); R=(104*z)*(1+.05*np.sin(3*th+1)+.035*np.sin(5*th+2))*(.3+.7*ease((u-.95)/.35)); d=np.hypot(xx-zx,(yy-zy)*1.08); g0=ease((u-.95)/.3); m=np.clip((R-d)/(26),0,1)*g0; a=a*(1-m[...,None])+np.array([2,2,4])*m[...,None]
    e=np.exp(-((d-R+8)/9)**2)*g0*(.55+.45*math.sin((u-.95)*4.2)**2); a+=e[...,None]*np.array([255,96,40])*.75
    v=u-(V['a7']-17.35)
    if v>-.1: # linterna que busca y no encuentra
        lx=zx+math.sin(v*2.1)*70*z; ly=zy+math.cos(v*3.1)*44*z; q=np.exp(-((xx-lx)**2+(yy-ly)**2)/(2*(30*z)**2))*ease((v+.1)/.4)*(1-ease((v-2.4)/.5)); a+=(q*m)[...,None]*np.array([74,68,56])
    if .95<u<1.35: a*=1+.5*(1-(u-.95)/.4)*0
    return (a*VIG).clip(0,255).astype(np.uint8)
DR=rd('/home/claude/src/beata.jpg').astype(np.float32)
def S6(t,u,D):
    p=u/D; h=2130-330*(.5*p+.5*ease(p)); w=h*9/16; cx,cy=1048,1500+30*p; b=warp(DR,cx,cy,w); z=W/w; X=lambda x,y:((x-cx)*z+W/2,(y-cy)*z+H/2); lum=b.mean(2,keepdims=True)/255
    n=b*np.array([.27,.30,.42])*1.3; k=(.35+.65*ease((u-.1)/1.3))*(.88+.08*math.sin(t*8.3)+.05*math.sin(t*13.1)); _,yb=X(0,2262); L=np.zeros((H,W),np.float32); xl,_=X(400,0); xr,_=X(1690,0); ins=np.clip((xx-xl)/50,0,1)*np.clip((xr-xx)/50,0,1)
    L+=np.exp(-np.maximum(yy-yb,0)/(210*z))*(yy>yb)*1.5*ins+np.exp(-np.maximum(yb-yy,0)/(110*z))*(yy<=yb)*.75*ins; xs,_=X(1087,0); _,yt=X(0,480); L+=np.exp(-np.abs(xx-xs)/(20*z))*.40*np.clip((yy-yt)/(300*z),0,1)*(yy<yb); gx,gy=X(1298,870); L+=np.exp(-(((xx-gx)/(150*z))**2+((yy-gy)/(200*z))**2))*.55
    a=n+b*(L*k)[...,None]*np.array([1.75,1.02,.42]); s=(np.exp(-((yy-yb)/(7*z))**2)*ins*(.8+.2*np.sin(xx/37.)*np.sin(xx/91.))+.42*np.exp(-((xx-xs)/(3.2*z))**2)*(yy>yt)*(yy<yb)); a+=(s*k)[...,None]*np.array([255,190,100])
    return (a*VIG).clip(0,255).astype(np.uint8)
SH=[S0,S1,S2,S3,S4,S5,S6]; T_='T';B_='B'
K=[(5.95,(('¿Debajo de','T',60),('tu casa?','T',60))),(8.95,(('Junto a la muralla','T',58),)),(10.9,(('¿Un túnel','T',62),('de escape?','T',62))),(13.8,(('Cruces grabadas','T',58),('en la pared','B',38))),(17.35,(('Plaça Gran','T',70),('¿una sala enorme debajo?','B',36))),(21.15,(('La han buscado.','B',42),('Y no aparece.','T',62))),
 (24.25,(('¿Para qué','T',62),('las hicieron?','T',62))),(26.3,(('¿Pasadizos?','T',58),('¿Escondites?','T',58))),(29.45,(('Lo más probable:','B',38),('guardar la comida','T',56))),(32.4,(('¿Y si la entrada','T',58),('está en tu casa?','T',58))),(FOL-.05,(('Síguenos','T',62),('para más historias que','B',36),('siempre estuvieron ahí','B',36)))]
LG=[('Ubicaciones ilustrativas','Imagen: Esri, Maxar'),('','Foto: Enric · CC BY 4.0 · Wikimedia'),('Recreación',''),('Recreación',''),('Ubicaciones ilustrativas','Mapa de 1813: Clemente Tor · BVPB · CC BY 4.0'),('Recreación',''),('','Foto: Josep Ramis · CC BY-SA 3.0 · con efecto de noche')]
def frame(t):
    i=max(j for j,c in enumerate(CUT) if t>=c-1e-6); E=CUT[1:]+[TOTAL]; u=t-CUT[i]; fr=SH[i](t,u,E[i]-CUT[i]); 
    if i in (3,4,5,6) and u<.28:
        pv=SH[i-1](CUT[i]-.001,CUT[i]-.001-CUT[i-1],CUT[i]-CUT[i-1]); k=ease(u/.28); fr=cv2.addWeighted(pv,1-k,fr,k,0)
    fr=np.ascontiguousarray(fr)
    if i==0:
        if t<2.75: over(fr,big((('133','T',330,(255,214,120)),('TÚNELES','H',148,(255,255,255)),('BAJO MATARÓ','H',118,(255,255,255)))),0,560+0*t,1-ease((t-2.6)/.15))
        else:
            n=int(round(133*(ease((t-2.75)/2.4)*.5+.5*min(1,(t-2.75)/2.4)))); pp=1+0*n; over(fr,big(((str(n),'T',360,(255,214,120)),('galerías ocultas','H',92,(255,255,255)))),0,610,ease((t-2.7)/.12))
    j=[q for q,k in enumerate(K) if t>=k[0]-1e-6]
    if j:
        j=j[-1]; a=ease((t-K[j][0])/.3); c=card(K[j][1])
        if j and a<1: o=card(K[j-1][1]); over(fr,o,56,CB-o.shape[0],1-ease((t-K[j][0])/.14))
        over(fr,c,56+(1-a)*-24,CB-c.shape[0],a)
    if any(LG[i]): putlegal(fr,*(('Recreación','') if i==1 and u>1.45 else LG[i]))
    if i==3 and u<3.3: follow(fr,(t-CUT[3]-.35),a=1-ease((u-2.75)/.4),cy=330,W_=236,H_=66,fs=30,cx=196,s=.55)
    if t>=FOL: follow(fr,t-FOL)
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
