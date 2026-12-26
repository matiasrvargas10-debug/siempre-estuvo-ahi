import sys, os, math, subprocess, numpy as np, cv2, cairocffi as cairo
from multiprocessing import Pool
from PIL import Image
import render as R
cv2.setNumThreads(1); W,H,FPS=1080,1920,30; ease=R.ease
IDS=['1a','1b1','1b2','2a','2b','3','4','5','6a','6b','7a','7b','8a','8b1','8b2']
GAP={'1a':.45,'1b1':.40,'1b2':1.05,'2a':.95,'2b':.75,'3':1.35,'4':1.25,'5':1.25,'6a':.60,'6b':1.15,'7a':.70,'7b':1.15,'8a':.75,'8b1':.45}
D={n:float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'v3/o_{n}.wav'],capture_output=True,text=True).stdout) for n in IDS}
S={};t=.45
for n in IDS: S[n]=t; t+=D[n]+GAP.get(n,0)
s=S; FOL=S['8b2']+D['8b2']+.35; TOTAL=round((FOL+3.0)*FPS)/FPS
rd=lambda p:cv2.cvtColor(cv2.imread(p),cv2.COLOR_BGR2RGB)
def den(a,k): return cv2.GaussianBlur(a,(0,0),k)
IM={k:den(rd(f'hd/{k}.jpg'),.9) for k in('b4','b5','b1','b3','b7')}; IM.update({k:R.sharp(rd(f'hd/{k}.jpg')) for k in('c1','c3','c5')})
def lerp(a,b,p): q=.35*ease(p)+.65*p; return tuple(x+(y-x)*q for x,y in zip(a,b))
def mat(im,c):
    x,y,h=c; ih,iw=im.shape[:2]; h=min(h,1)*ih; w=h*W/H; x0=min(max(x*iw-w/2,0),iw-w); y0=min(max(y*ih-h/2,0),ih-h); z=W/w
    return z,x0,y0
def warp(im,c): z,x0,y0=mat(im,c); return cv2.warpAffine(im,np.float32([[z,0,-x0*z],[0,z,-y0*z]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
# --- noche por máscara (b4 y b3)
def nightify(im,gcf,skyc=1.0):
    sm=cv2.resize(im,(1280,960),interpolation=cv2.INTER_AREA); g=cv2.GaussianBlur(cv2.cvtColor(sm,cv2.COLOR_RGB2LAB)[:,:,0],(0,0),.8); gc=gcf(g,sm)
    cv2.grabCut(sm,gc,None,np.zeros((1,65)),np.zeros((1,65)),4,cv2.GC_INIT_WITH_MASK); M=((gc==1)|(gc==3)).astype(np.uint8)
    n,l,st,_=cv2.connectedComponentsWithStats(M); M=(l==1+st[1:,4].argmax()).astype(np.uint8)
    A=cv2.resize(cv2.GaussianBlur(M.astype(np.float32),(0,0),.8),im.shape[1::-1],interpolation=cv2.INTER_CUBIC).clip(0,1)[...,None]
    f=im.astype(np.float32)/255; L=f.mean(2,keepdims=True); lo,hi=np.percentile(L[A<.1],[2,98]); k=np.clip((L-lo)/(hi-lo+1e-4),0,1)**1.4; ny=np.linspace(0,1,im.shape[0],dtype=np.float32)[:,None,None]
    sky=(np.array([.030,.045,.105])*(1-.25*ny)+k*np.array([.125,.155,.27])*(1.15-.45*ny))*skyc
    hil=(L**1.2)*np.array([.22,.27,.42])+np.array([.008,.012,.03])
    return ((sky*(1-A)+hil*A)*255).clip(0,255).astype(np.uint8),A[...,0].astype(np.float32)
def g4(g,sm):
    h,w=g.shape; yy,xx=np.mgrid[0:h,0:w]; m=np.full((h,w),cv2.GC_PR_BGD,np.uint8); m[g<105]=cv2.GC_PR_FGD; m[:int(h*.355)]=0; m[int(h*.80):]=1; m[g>165]=0; m[(xx>.73*w)&(yy<.62*h)&(g>95)]=0; return m
def g3(g,sm):
    h,w=g.shape; m=np.full((h,w),cv2.GC_PR_BGD,np.uint8); m[g<120]=cv2.GC_PR_FGD; m[g>150]=0; m[:int(h*.36)]=0; m[int(h*.86):]=1; return m
N4,A4=nightify(IM['b4'],g4); N3,A3=nightify(IM['b3'],g3,1.0)
def blend(a,b,k): return cv2.addWeighted(a,1-k,b,k,0)
def glow(a,x,y,r,col,k):
    """suma un resplandor suave"""
    R_=int(r*3); x,y=int(x),int(y); x0,x1,y0,y1=max(0,x-R_),min(W,x+R_),max(0,y-R_),min(H,y+R_)
    if x1<=x0 or y1<=y0 or k<=0: return
    v,u=np.mgrid[y0:y1,x0:x1].astype(np.float32); g=np.exp(-((u-x)**2+(v-y)**2)/(2*r*r))[...,None]*np.array(col,np.float32)*k; a[y0:y1,x0:x1]=(a[y0:y1,x0:x1]+g).clip(0,255).astype(np.uint8)
def A_(u,p):
    n=ease((u-(s['1b1']-.1))/2.3)*.96; c=lerp((.484,.425,.66),(.484,.400,.48),p); return blend(warp(IM['b4'],c),warp(N4,c),n)
def B_(u,p): return warp(IM['b5'],lerp((.585,.36,.62),(.590,.33,.50),p))
# --- túnel dentro del cerro (foto b1)
B1=IM['b1']; L1=B1.astype(np.float32).mean(2,keepdims=True)/255; DUSK=((L1**1.25)*np.array([.40,.50,.80])*.62*255+np.array([3,5,13])).clip(0,255).astype(np.uint8)
TP=np.array([(.4815,.440),(.478,.49),(.489,.545),(.482,.60),(.497,.645),(.530,.672),(.565,.668),(.605,.695),(.650,.700),(.700,.722),(.760,.720),(.82,.735)])
def cr(P,n=40):
    Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); o=[]
    for i in range(1,len(Q)-2):
        for t in np.linspace(0,1,n,endpoint=False): a,b,c,d=Q[i-1:i+3]; o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.array(o+[P[-1]])
TR=cr(TP); TC=np.r_[0,np.cumsum(np.hypot(*np.diff(TR*[4/3,1],axis=0).T))]; TC/=TC[-1]
rng=np.random.default_rng(3); JW=cv2.GaussianBlur(rng.normal(size=(1,len(TR))).astype(np.float32),(0,0),5)[0]*2.2
def C_(u,p):
    q=ease((u-.9)/4.7)*.55+np.clip((u-.9)/4.7,0,1)*.45; hx=np.interp(q,TC,TR[:,0]); hy=np.interp(q,TC,TR[:,1])
    cx=np.interp(q,[0,.42,1],[.485,.492,.735]); cy=np.interp(q,[0,.45,1],[.50,.555,.60]); h=np.interp(p,[0,1],[.76,.62]); c=(cx,cy,h)
    a=blend(warp(B1,c),warp(DUSK,c),ease(u/1.1)*.97); z,x0,y0=mat(B1,c); ih,iw=B1.shape[:2]
    if q>0:
        n=max(2,int(np.searchsorted(TC,q))); X=(TR[:n,0]*iw-x0)*z; Y=(TR[:n,1]*ih-y0)*z; sc=.5; lay=np.zeros((H//2,W//2),np.uint8); core=lay.copy()
        for i in range(1,n):
            fl=(.80+.20*math.sin(u*7+i*.21))*(.42+.58*(i/n)**1.3); w=15+4.5*JW[i]
            cv2.line(lay,(int(X[i-1]*sc*8),int(Y[i-1]*sc*8)),(int(X[i]*sc*8),int(Y[i]*sc*8)),int(200*fl),max(2,int(w*sc*2)),cv2.LINE_AA,3); cv2.line(core,(int(X[i-1]*sc*8),int(Y[i-1]*sc*8)),(int(X[i]*sc*8),int(Y[i]*sc*8)),int(255*fl),max(1,int(w*sc*.85)),cv2.LINE_AA,3)
        f1=cv2.GaussianBlur(lay,(0,0),4).astype(np.float32); f2=cv2.GaussianBlur(lay,(0,0),26).astype(np.float32); f3=cv2.GaussianBlur(core,(0,0),1.6).astype(np.float32)
        g=f1[...,None]*np.array([.62,.34,.10])+f2[...,None]*np.array([1.0,.50,.16])+f3[...,None]*np.array([.42,.40,.26]); g=cv2.resize(g.astype(np.float32),(W,H),interpolation=cv2.INTER_LINEAR)
        tex=cv2.resize(warp(L1[...,0],c)[::2,::2],(W,H)); tex=np.clip(.55+1.5*tex,0,1.25)[...,None]; a=(a+g*tex).clip(0,255).astype(np.uint8)
        X_,Y_=(hx*iw-x0)*z,(hy*ih-y0)*z; fl=.9+.1*math.sin(u*13); glow(a,X_,Y_,70,(255,165,70),.42*fl); glow(a,X_,Y_,20,(255,225,160),.85*fl)
    glow(a,(.4815*iw-x0)*z,(.432*ih-y0)*z,26,(255,170,80),.55*ease((u-.5)/.6))
    k=ease((p-.90)/.10); return cv2.convertScaleAbs(a,alpha=1-k)
def D_(u,p):
    a=R.shade(warp(IM['c3'],lerp((.402,.545,.66),(.408,.560,.52),p))); k=ease((u-.15)/1.5); a=cv2.convertScaleAbs(a,alpha=.92*k); z,x0,y0=mat(IM['c3'],lerp((.402,.545,.66),(.408,.560,.52),p)); 
    fl=.85+.15*math.sin(u*8); glow(a,(.415*1920-x0)*z,(.60*1440-y0)*z,130,(255,140,50),.30*fl*ease((u-.4)/1.2)); return a
OP=((.5545,.5055,30),(.655,.507,30)) # ventana y arco
def E(u,p):
    c=lerp((.520,.52,.80),(.535,.50,.66),p); a=blend(warp(IM['b3'],c),warp(N3,c),ease((u+.2)/1.5)); z,x0,y0=mat(IM['b3'],c); al=warp(A3,c); add=np.zeros_like(a); L=[]
    for i,(x,y,r) in enumerate(OP):
        k=ease((u-1.4-.7*i)/.8)*(.82+.18*math.sin(u*(9+i*2)+i)); X,Y=(x*3840-x0)*z,(y*2880-y0)*z; glow(add,X,Y,58,(255,150,55),.95*k); glow(add,X,Y,150,(200,90,30),.30*k)
    k=ease((u-2.6)/1.2); X,Y=(.475*3840-x0)*z,(.545*2880-y0)*z; glow(add,X,Y,75,(235,120,45),.55*k*(.85+.15*math.sin(u*7)))
    m=(1-al*.55)[...,None]; return (a+add*m).clip(0,255).astype(np.uint8)
def F(u,p):
    a=warp(IM['c5'],lerp((.813,.47,.87),(.805,.42,.74),p)); k=ease((u-.2)/3.6); a=a.astype(np.float32); a=a*(.42+.66*k); a*=np.array([1,.97+.03*k,.90+.08*k]); a=a.clip(0,255).astype(np.uint8); z,x0,y0=mat(IM['c5'],lerp((.813,.47,.87),(.805,.42,.74),p)); glow(a,(.735*1920-x0)*z,(.17*1440-y0)*z,300,(255,225,170),.42*k); return a
def G_(u,p):
    c=lerp((.45,.44,.70),(.45,.50,1.0),p); a=warp(IM['c1'],c); a=cv2.convertScaleAbs(a,alpha=1.05+.03*p); z,x0,y0=mat(IM['c1'],c); glow(a,(.40*1920-x0)*z,(.33*2560-y0)*z,330,(255,226,176),.20); return R.shade(a)
def H_(u,p):
    a=R.shade(warp(IM['b7'],lerp((.115,.46,.90),(.255,.46,.90),p))); t=u+C[7][0]; k=ease((t-FOL+.1)/.5); return cv2.convertScaleAbs(a,alpha=1-.34*k)
Q=R.Q; PL=R.PL; PN=PL+' · Efecto de noche'
C=[(0,A_,PN),(s['2a']-.45,B_,PL),(s['2b']-.35,C_,PL+' · Recreación'),(s['4']-.55,D_,Q),(s['5']-.45,E,PN),(s['6a']-.45,F,Q),(s['7a']-.45,G_,Q),(s['8a']-.45,H_,PL)]
E_=[c[0] for c in C[1:]]+[TOTAL]
K=[(0,(('Seguro que conoces','T',64),('este castillo','T',64))),(s['1b2']-.1,(('¿Y sus','T',68),('túneles?','T',68))),(C[1][0],(('Del rey Juan II','T',60),('al barón Pere Joan Ferrer · 1471','B',36))),
 (C[2][0],(('Cuentan que hay','B',42),('un túnel secreto','T',64))),(s['3']-.1,(('¿Y adónde','T',66),('lleva?','T',66))),(C[3][0]+.35,(('La cueva de las brujas','T',60),('Cova de les Bruixes','B',38))),
 (C[4][0],(('Magia oscura','T',66),('en el castillo, dice la leyenda','B',36))),(C[5][0],(('Antes de las brujas…','B',42),)),(s['6b']-.1,(('Era de','B',42),('una diosa','T',76))),
 (C[6][0],(('Templo íbero','T',66),('s. IV-I a. C.','B',42))),(s['7b']-.1,(('El templo','T',64),('de la fertilidad','T',64),('s. IV-I a. C.','B',36))),(C[7][0],(('¿Tú la','T',68),('conoces?','T',68))),
 (s['8b1']-.1,(('Cuéntanosla','T',64),('en comentarios','B',42))),(s['8b2']-.05,(('Envíala','T',64),('a ese amigo al que le','B',38),('gustan las leyendas','B',38))),(FOL-.1,R.K[-1][2])]
FADE=[0,.6,.6,.01,.8,.8,.9,.8]
def shot(i,t): st=C[i][0]; L=E_[i]-st; u=t-st; return np.ascontiguousarray(C[i][1](u,min(1,max(0,u/L))))
def frame(t):
    i=max(j for j,c in enumerate(C) if t>=c[0]-1e-6); st=C[i][0]; fr=shot(i,t); fd=FADE[i]
    if i and t-st<fd: k=ease((t-st)/fd); fr=blend(shot(i-1,st-.001),fr,k)
    fr=np.ascontiguousarray(fr); j=max(j for j,k in enumerate(K) if t>=k[0]-1e-6); a=1 if j==0 else ease((t-K[j][0])/.4)
    if j and a<1: c=R.card(K[j-1][1]); R.over(fr,c,56,1730-c.shape[0],1-ease((t-K[j][0])/.2))
    c=R.card(K[j][1]); R.over(fr,c,56,1730-c.shape[0],a)
    if t>=FOL: R.follow(fr,t-FOL)
    c=R.credit(C[i][2]); R.over(fr,c,W-c.shape[1]-32,H-66); return fr
N=round(TOTAL*FPS); SEG=60
def seg(k):
    p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','veryfast','-crf','17','-maxrate','15M','-bufsize','22M','-threads','1','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',f'seg4/{k:03d}.mp4'],stdin=subprocess.PIPE)
    for n in range(k*SEG,min(N,(k+1)*SEG)): p.stdin.write(frame(n/FPS).tobytes())
    p.stdin.close(); assert p.wait()==0
if __name__=='__main__':
    m=sys.argv[1]
    if m=='info': print(TOTAL,round(FOL,2),{k:round(v,2) for k,v in S.items()}); print([(i,round(c[0],2),round(e-c[0],2)) for i,(c,e) in enumerate(zip(C,E_))])
    if m=='sheet':
        ts=[.1,3.2,4.6,5.6]+sum([[c[0]+.9,(c[0]+e)/2,e-.7] for c,e in list(zip(C,E_))[1:]],[])
        ts=sorted(ts+[C[2][0]+2.2,C[2][0]+4.2,FOL+1.7]+list(map(float,sys.argv[2:])))
        with Pool(2) as p: fs=p.map(frame,ts)
        th=[cv2.resize(f,(330,587),interpolation=cv2.INTER_AREA) for f in fs]
        for t,x in zip(ts,th): cv2.putText(x,f'{t:.1f}',(6,24),0,.7,(255,60,60),2)
        while len(th)%7: th.append(np.zeros_like(th[0]))
        Image.fromarray(np.vstack([np.hstack(th[i:i+7]) for i in range(0,len(th),7)])).save('sh.jpg',quality=90)
    if m=='segs':
        os.makedirs('seg4',exist_ok=True); ks=list(map(int,sys.argv[2:])) or range(math.ceil(N/SEG))
        with Pool(2) as p:
            for _ in p.imap_unordered(seg,ks): pass
    if m=='join':
        n=math.ceil(N/SEG); open('seg4/l.txt','w').write(''.join(f"file '{k:03d}.mp4'\n" for k in range(n))); I=len(IDS)
        ins=sum([['-i',f'v3/o_{x}.wav'] for x in IDS],[]); fc=''.join(f'[{i+1}]adelay={int(S[x]*1000)}[a{i}];' for i,x in enumerate(IDS))
        fc+=''.join(f'[a{i}]' for i in range(I))+f'amix=inputs={I}:normalize=0,aformat=channel_layouts=stereo[v];[{I+1}]atrim=0:{TOTAL}[m];[{I+2}]adelay={int((FOL+1.35)*1000)},volume=.45,aformat=channel_layouts=stereo[c];[v][m][c]amix=inputs=3:normalize=0,apad,atrim=0:{TOTAL},alimiter=limit=.84:level=false[a]'
        subprocess.run(['ffmpeg','-y','-v','error','-f','concat','-i','seg4/l.txt',*ins,'-i','aud/music4.wav','-i','/home/claude/lib/click.wav','-filter_complex',fc,'-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-ar','44100','-movflags','+faststart','brujas3.mp4'],check=True)
