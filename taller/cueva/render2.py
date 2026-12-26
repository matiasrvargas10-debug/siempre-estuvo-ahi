import sys, os, math, subprocess, numpy as np, cv2
from multiprocessing import Pool
from PIL import Image
import render as R, open2 as O, legend as LG
cv2.setNumThreads(1); W,H,FPS=1080,1920,30; ease=LG.ease
IDS=['a','b','c','d','e','f','g','h','i','j2','k']
D={n:float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'v2/o_{n}.wav'],capture_output=True,text=True).stdout) for n in IDS}
GAP=dict(a=.55,b=.45,c=.35,d=.60,e=.50,f=.45,g=.50,h=.50,i=.65,j2=.40)
S={};t=.35
for n in IDS: S[n]=t; t+=D[n]+GAP.get(n,0)
FOL=S['k']+D['k']+.30; TOTAL=round((FOL+2.9)*FPS)/FPS
R.IM['b7']=R.sharp(cv2.cvtColor(cv2.imread('img/b7.jpg'),cv2.COLOR_BGR2RGB))
Q=R.Q; PL=R.PL; PN=PL+' · Efecto de noche'; AN=PL+' · Animación'; s=S
ph=lambda k,a,b:(lambda u,p:(R.shade(R.cam(k,p,a,b)),[]))
def lerp(a,b,p): q=.5*ease(p)+.5*p; return tuple(x+(y-x)*q for x,y in zip(a,b))
def A_(u,p):
    n=ease((u-.45)/1.35); b=(u-1.75)/2.9; return O.opening(n,lerp((.485,.50,.92),(.485,.44,.68),p),boat=b if 0<b<1 else None,fire=ease((u-1.3)/.5)),[]
def SEA1(u,p): return O.sea(u,cam=1+.10*p),[]
def SEA2(u,p): return O.sea(u+3,per=1,s=300,by=1230,zoom=1.35,cam=1+.14*p),[]
def G_(u,p):
    c=lerp((.485,.44,.66),(.485,.44,.54),p); a=O.opening(1,c,moon=(800,440)); return O.lights(a,c,u,min(1,(u+.1)/1.9)),[]
def H1(u,p): return O.sea(u,per=1,s=190,lift=max(0,(u-.35)/(p and u/p-.35 or 1))**1.35*1.0),[]
def H2(u,p): return LG.mapa(min(1,.10+.90*p))
def I_(u,p): return O.sea(u+.9,per=1,s=230,leaves=True,cam=1+.08*p),[]
def J_(u,p): return O.opening(1,lerp((.485,.44,.56),(.485,.45,.62),p),moon=(800,480),fire=1),[]
def K_(u,p): return O.opening(1,lerp((.485,.45,.62),(.485,.46,.70),p),moon=(800,480),fire=1,boat=min(.99,.05+p*.9)),[]
def END(u,p): f,_=ph('c1',(.45,.45,.92),(.45,.42,.80))(u,p); return cv2.convertScaleAbs(f,alpha=1-.42*ease(u/.4)),[]
kE=s['f']+1.24; hc=s['h']+1.30; kc=s['k']+2.35
C=[(0,A_,PN),(s['b']-.2,ph('b5',(.47,.52,.98),(.49,.47,.80)),PL),(s['b']+1.55,ph('b7',(.10,.46,.92),(.205,.44,.84)),PL),
 (s['c']-.15,ph('c3',(.385,.52,1),(.405,.55,.78)),Q),(s['d']-.15,ph('c4',(.40,.60,.70),(.47,.62,.58)),Q),(s['d']+1.0,ph('c1',(.45,.40,.78),(.45,.48,.98)),Q),
 (s['e']-.25,SEA1,AN),(kE+.05,SEA2,AN),(s['g']-.2,G_,PN),(s['h']-.2,H1,AN),(hc,H2,'Animación · Mapa: Natural Earth'),(s['i']-.15,I_,AN),
 (s['j2']-.25,J_,PN),(s['k']-.15,K_,PN+' · Animación'),(FOL-.12,END,Q)]
E_=[c[0] for c in C[1:]]+[TOTAL]
K=[(0,(('Brujas, un castillo','T',66),('y un viaje a América','T',66),('en segundos','B',42))),
 (s['b']-.2,(('Burriac','T',66),('Cabrera de Mar','B',40))),
 (s['c']-.15,(('Una cueva que fue','B',40),('un templo íbero','T',62),('s. IV-I a. C.','B',36))),
 (s['d']-.15,(('La cueva de las brujas','T',60),('Cova de les Encantades','B',38))),
 (s['e']-.25,(('Una leyenda','T',62),('una barca…','B',40))),
 (kE+.05,(('Perot','T',66),('un pescador dormido','B',40))),
 (s['g']-.2,(('Las brujas','T',64),('lo vieron desde el cerro','B',40))),
 (s['h']-.2,(('Se subieron…','T',64),)),
 (hc,(('América','T',66),('en un segundo','B',42))),
 (s['i']-.15,(('Y volvió','T',62),('con la prueba en la barca','B',38))),
 (s['j2']-.25,(('¿Conoces','T',66),('la leyenda?','T',66))),
 (s['k']-.15,(('Envíasela a ese amigo','T',56),('a ver si la conoce','B',40))),
 (kc,(('Cuéntanosla','T',64),('en comentarios','B',42))),
 (FOL-.12,R.K[-1][2])]
K[6]=(K[6][0],(('Las brujas','T',64),('la vieron desde el cerro','B',40)))
def shot(i,t): st=C[i][0]; L=E_[i]-st; u=t-st; return C[i][1](u,min(1,max(0,u/L)))
def frame(t):
    i=max(j for j,c in enumerate(C) if t>=c[0]-1e-6); st=C[i][0]; fr,lab=shot(i,t)
    if i and t-st<.3: k=ease((t-st)/.3); fr=cv2.addWeighted(np.ascontiguousarray(shot(i-1,st-.001)[0]),1-k,np.ascontiguousarray(fr),k,0)
    fr=np.ascontiguousarray(fr)
    for l in lab: R.label(fr,*l)
    j=max(j for j,k in enumerate(K) if t>=k[0]-1e-6); a=1 if j==0 else ease((t-K[j][0])/.3)
    if j and a<1: c=R.card(K[j-1][1]); R.over(fr,c,56,1730-c.shape[0],1-ease((t-K[j][0])/.15))
    c=R.card(K[j][1]); R.over(fr,c,56,1730-c.shape[0],a)
    if t>=FOL: R.follow(fr,t-FOL)
    c=R.credit(C[i][2]); R.over(fr,c,W-c.shape[1]-32,H-66); return fr
N=round(TOTAL*FPS); SEG=60
def seg(k):
    p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','veryfast','-crf','18','-maxrate','14M','-bufsize','20M','-threads','1','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',f'seg2/{k:03d}.mp4'],stdin=subprocess.PIPE)
    for n in range(k*SEG,min(N,(k+1)*SEG)): p.stdin.write(frame(n/FPS).tobytes())
    p.stdin.close(); assert p.wait()==0
if __name__=='__main__':
    m=sys.argv[1]
    if m=='info': print(TOTAL,{k:round(v,2) for k,v in S.items()},round(FOL,2)); print([(i,round(c[0],2),round(e-c[0],2)) for i,(c,e) in enumerate(zip(C,E_))])
    if m=='sheet':
        ts=[.2,1.2,1.9,2.6]+sum([[c[0]+.4,(c[0]+e)/2+.1,e-.04] for c,e in list(zip(C,E_))[1:]],[])
        with Pool(2) as p: fs=p.map(frame,ts)
        w=300; th=[cv2.resize(f,(w,533),interpolation=cv2.INTER_AREA) for f in fs]
        for t,x in zip(ts,th): cv2.putText(x,f'{t:.1f}',(6,24),0,.7,(255,60,60),2)
        while len(th)%8: th.append(np.zeros_like(th[0]))
        rows=[np.hstack(th[i:i+8]) for i in range(0,len(th),8)]
        for q in range(0,len(rows),3): Image.fromarray(np.vstack(rows[q:q+3])).save(f'sh{q//3}.jpg',quality=88)
    if m=='segs':
        os.makedirs('seg2',exist_ok=True); ks=list(map(int,sys.argv[2:])) or range(math.ceil(N/SEG))
        with Pool(2) as p:
            for _ in p.imap_unordered(seg,ks): pass
    if m=='join':
        n=math.ceil(N/SEG); open('seg2/l.txt','w').write(''.join(f"file '{k:03d}.mp4'\n" for k in range(n))); I=len(IDS)
        ins=sum([['-i',f'v2/o_{x}.wav'] for x in IDS],[]); fc=''.join(f'[{i+1}]adelay={int(S[x]*1000)}[a{i}];' for i,x in enumerate(IDS))
        fc+=''.join(f'[a{i}]' for i in range(I))+f'amix=inputs={I}:normalize=0,aformat=channel_layouts=stereo[v];[{I+1}]atrim=0:{TOTAL},volume=0.17[m];[{I+2}]adelay={int((FOL+1.35)*1000)},volume=.5,aformat=channel_layouts=stereo[c];[v][m][c]amix=inputs=3:normalize=0,apad,atrim=0:{TOTAL},alimiter=limit=.84:level=false[a]'
        subprocess.run(['ffmpeg','-y','-v','error','-f','concat','-i','seg2/l.txt',*ins,'-i','aud/music2.wav','-i','/home/claude/lib/click.wav','-filter_complex',fc,'-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-ar','44100','-movflags','+faststart','brujas2.mp4'],check=True)
