import sys, os, json, subprocess, numpy as np, cv2, math
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont
import legend as LG
cv2.setNumThreads(1)
W,H,FPS=1080,1920,30; F='/home/claude/fonts/'
fnt=lambda n,s:ImageFont.truetype(F+n,s); T=lambda s:fnt('Fraunces-Bold.ttf',s); B=lambda s:fnt('Inter-SemiBold.ttf',s); HV=lambda s:fnt('Inter-ExtraBold.ttf',s)
CREMA=(243,235,221); LAD=(181,69,47); OSC=(42,30,23)
ease=LG.ease
D=[float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'aud/s{i}.wav'],capture_output=True,text=True).stdout) for i in range(12)]
GAP=[.38,.38,.38,.40,.38,.30,.38,.38,.30,.38,.45]; S=[.15]
for i in range(11): S.append(S[-1]+D[i]+GAP[i])
FOL=S[11]+D[11]+.35; TOTAL=round((FOL+3.1)*FPS)/FPS
Q='Foto: Quico Iglesias · CC BY-SA 4.0'; PL='Foto: Pere López Brosa · CC BY-SA 4.0'
IM={k:cv2.cvtColor(cv2.imread(f'img/{k}.jpg'),cv2.COLOR_BGR2RGB) for k in('c1','c2','c3','c4','c5','c6','m1','m2','m6','b1','b4','b6','b5')}
def sharp(a): return cv2.addWeighted(a,1.35,cv2.GaussianBlur(a,(0,0),1.6),-.35,0)
IM={k:sharp(v) for k,v in IM.items()}
def cam(k,p,c0,c1):
    """c=(x,y,alto) en fracciones de la foto; ventana 9:16"""
    im=IM[k]; ih,iw=im.shape[:2]; q=.5*ease(p)+.5*p
    x,y,h=[a+(b-a)*q for a,b in zip(c0,c1)]; h=min(h,1)*ih; w=h*W/H
    if w>iw: w=iw; h=w*H/W
    x=min(max(x*iw-w/2,0),iw-w); y=min(max(y*ih-h/2,0),ih-h); z=W/w
    return cv2.warpAffine(im,np.float32([[z,0,-x*z],[0,z,-y*z]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
_y=np.linspace(0,1,H,dtype=np.float32); SH=(255*(1-np.clip((.3-_y)/.3,0,1)*.28-np.clip((_y-.55)/.45,0,1)*.38)).astype(np.uint8); SH=np.repeat(np.repeat(SH[:,None,None],W,1),3,2)
shade=lambda a:cv2.multiply(a,SH,scale=1/255)
NL=(np.linspace(0,1,256)**1.25*np.array([[.42],[.50],[.78]])*255+np.array([[4],[7],[18]])).clip(0,255).astype(np.uint8).T.reshape(256,1,3)
def nightp(a): return cv2.LUT(a,NL)
s=S
# (inicio, tipo, args, credito)
C=[(0,'c1',(.45,.50,1),(.45,.36,.74),Q),
 (s[1]-.12,'b4',(.49,.52,1),(.49,.42,.72),PL),
 (s[1]+1.75,'b1',(.49,.50,1),(.49,.48,.82),PL),
 (s[2]-.12,'m1',(.60,.42,.78),(.60,.46,.62),PL),
 (s[3]-.12,'c2',(.523,.48,.80),(.515,.50,.66),Q),
 (s[4]-.12,'c3',(.385,.52,1),(.405,.55,.80),Q),
 (s[4]+2.35,'c4',(.40,.60,.70),(.47,.62,.58),Q),
 (s[5]-.12,'NB',(.49,.42,.80),(.49,.36,.56),PL+' · Efecto de noche'),
 (s[5]+2.35,'SEA',0,0,'Animación: Siempre estuvo ahí'),
 (s[5]+4.70,'MAP',0,0,'Animación · Mapa: Natural Earth'),
 (s[6]-.05,'SEA2',0,0,'Animación: Siempre estuvo ahí'),
 (s[7]-.12,'c2',(.29,.67,.64),(.30,.64,.56),Q),
 (s[7]+1.85,'c4',(.52,.66,.56),(.47,.62,.66),Q),
 (s[8]-.12,'c5',(.813,.46,.88),(.805,.42,.78),Q),
 (s[8]+2.30,'c1',(.45,.42,.72),(.45,.46,.92),Q),
 (s[8]+4.75,'b5',(.47,.52,.98),(.49,.47,.80),PL),
 (s[9]-.10,'c3',(.40,.52,.62),(.40,.53,.86),Q),
 (s[10]-.12,'c6',(.33,.32,.64),(.345,.33,.56),Q),
 (s[10]+1.95,'c1',(.45,.37,.76),(.45,.50,1),Q),
 (s[11]-.12,'c2',(.515,.50,.66),(.523,.47,.80),Q),
 (s[11]+2.0,'b1',(.49,.48,.80),(.49,.50,1),PL),
 (FOL-.12,'c1',(.45,.45,.92),(.45,.42,.80),Q)]
E_=[c[0] for c in C[1:]]+[TOTAL]
MAPEND=E_[9]-C[9][0]
_r=np.random.default_rng(21); ST=[(_r.uniform(0,W),_r.uniform(0,820),_r.uniform(.8,2.2),_r.uniform(0,6)) for _ in range(130)]
_g=np.exp(-(np.hypot(*np.meshgrid(np.arange(W//4)-183,np.arange(H//4)-103))/70))[...,None]*np.array([92,84,70]); GLOW=cv2.resize(_g.astype(np.float32),(W,H)).astype(np.uint8)
cv2.circle(GLOW,(734,413),62,(255,243,216),-1,cv2.LINE_AA)
def stars(u):
    o=GLOW.copy()
    for x,y,q,ph in ST:
        if math.hypot(x-734,y-413)<150: continue
        v=(.45+.25*math.sin(3*u+ph))*(1-y/1100)*255; cv2.circle(o,(int(x*8),int(y*8)),int(q*8),(v,v,v*1.0),-1,cv2.LINE_AA,3)
    return o
def shot(i,t):
    st,k,a,b,_=C[i]; u=t-st; p=u/(E_[i]-st)
    if k=='SEA':
        L=E_[i]-st; return LG.night(u,lift=max(0,(u-L*.52)/(L*.48))**1.3*1.0),[]
    if k=='SEA2': return LG.night(u+.6,moonx=.70,leaves=True),[]
    if k=='MAP': return LG.mapa(min(1,p))
    if k=='NB': 
        f=shade(cv2.convertScaleAbs(nightp(cam('b1',p,a,b)),alpha=.82)); return cv2.add(f,stars(u)),[]
    fr=cam(k,p,a,b); fr=shade(fr)
    if i==len(C)-1: fr=cv2.convertScaleAbs(fr,alpha=1-.42*ease(u/.4))
    return fr,[]
def over(fr,rgba,x,y,al=1):
    h,w=rgba.shape[:2]; r=fr[y:y+h,x:x+w]; a=rgba[:,:,3:].astype(np.float32)/255*al
    fr[y:y+h,x:x+w]=(r*(1-a)+rgba[:,:,:3]*a+.5).astype(np.uint8)
_c={}
def card(lines):
    if lines not in _c:
        d=ImageDraw.Draw(Image.new('L',(8,8))); L=[]
        for tx,ty,sz in lines:
            f=(T if ty=='T' else B)(sz)
            while d.textlength(tx,font=f)>780: sz-=2; f=(T if ty=='T' else B)(sz)
            L.append((tx,f,LAD if ty=='T' else OSC,int(sz*1.2)))
        w=int(max(d.textlength(a,font=f) for a,f,_,_ in L))+64; h=sum(q[3] for q in L)+40
        im=Image.new('RGBA',(w,h),CREMA+(0,)); d=ImageDraw.Draw(im); d.rounded_rectangle((0,0,w-1,h-1),22,fill=CREMA+(232,)); d.rectangle((0,18,7,h-18),fill=LAD+(255,)); y=18
        for a,f,c,hh in L: d.text((34,y),a,font=f,fill=c+(255,)); y+=hh
        _c[lines]=np.array(im)
    return _c[lines]
K=[(0,s[1]-.12,(('La cueva de las brujas','T',72),('era un templo','T',72))),
 (s[1]-.12,s[2]-.12,(('Burriac','T',66),('el cerro que ves','B',38),('desde todo Mataró','B',38))),
 (s[2]-.12,s[3]-.12,(('Otra historia','T',62),('en el cerro de al lado','B',38))),
 (s[3]-.12,s[4]-.12,(('Pero lo más raro','B',40),('no es eso…','T',62))),
 (s[4]-.12,s[5]-.12,(('Cova de les Encantades','T',58),('«la cueva de las brujas»','B',38))),
 (s[5]-.12,s[5]+2.35,(('Otra leyenda','B',38),('Las brujas de Burriac','T',60))),
 (s[5]+2.35,s[5]+4.7,(('Perot, un pescador,','T',60),('y su barca','B',40))),
 (s[5]+4.7,s[6]-.05,(('Hasta América…','T',62),('en una sola noche','B',40))),
 (s[6]-.05,s[7]-.12,(('Brujas, Burriac','T',62),('y un viaje a América','B',40))),
 (s[7]-.12,s[8]-.12,(('Una historia más vieja','T',60),('que la leyenda','B',40))),
 (s[8]-.12,s[8]+4.75,(('Santuario íbero','T',64),('s. IV-I a. C.','B',42))),
 (s[8]+4.75,s[9]-.10,(('Santuario íbero','T',64),('s. IV-I a. C.','B',42),('al lado del poblado de Burriac','B',36))),
 (s[9]-.10,s[10]-.12,(('Más de','B',42),('2.000 años','T',78))),
 (s[10]-.12,s[11]-.12,(('Antes de las brujas,','B',42),('fue un templo','T',68))),
 (s[11]-.12,s[11]+2.0,(('¿Subiste alguna vez','T',60),('a esta cueva?','T',60))),
 (s[11]+2.0,FOL-.12,(('¿Te contaron','T',62),('la leyenda?','T',62))),
 (FOL-.12,TOTAL+1,(('Síguenos','T',66),('para más historias que','B',40),('siempre estuvieron ahí','B',40)))]
_cr={}
def credit(tx):
    if tx not in _cr:
        f=B(24); w=int(ImageDraw.Draw(Image.new('L',(8,8))).textlength(tx,font=f))+8; im=Image.new('RGBA',(w,40),(255,255,255,0)); ImageDraw.Draw(im).text((4,4),tx,font=f,fill=(255,255,255,200),stroke_width=1,stroke_fill=(0,0,0,150)); _cr[tx]=np.array(im)
    return _cr[tx]
def label(fr,tx,x,y,al,side):
    f=T(58 if tx=='América' else 40); w=int(ImageDraw.Draw(Image.new('L',(8,8))).textlength(tx,font=f))+40; h=int(f.size*1.5)
    im=Image.new('RGBA',(w,h),(255,235,200,0)); ImageDraw.Draw(im).text((20,4),tx,font=f,fill=(255,236,205,255),stroke_width=3,stroke_fill=(20,16,24,255))
    x=int(x-w if side=='r' else x); x=min(max(x,20),W-w-20); y=min(max(int(y),260),H-500)
    if al>0: over(fr,np.array(im),x,y,min(1,al))
def follow(fr,p):
    CX=316; bw,bh=520,130; x0,y0=56,1270; cl=p>1.4; sc=.92 if 1.25<p<1.45 else 1
    ov=Image.new('RGBA',(900,460),(0,0,0,0)); d=ImageDraw.Draw(ov); oy=1200
    a,b=x0+bw*(1-sc)/2,y0-oy+bh*(1-sc)/2; d.rounded_rectangle((a,b,a+bw*sc,b+bh*sc),28,fill=(60,60,60,255) if cl else (0,149,246,255))
    f=HV(56); tx='Siguiendo ✓' if cl else 'Seguir'; d.text((CX,b+bh*sc/2),tx,font=f,fill=(255,255,255,255),anchor='mm')
    hx=CX+300-88*ease(p/1.2); hy=y0-oy+300-205*ease(p/1.2); r=26 if 1.25<p<1.5 else 34
    if 1.3<p<1.9: q=40+(p-1.3)*200; d.ellipse((hx-q,hy-q,hx+q,hy+q),outline=(255,255,255,int(255*(1-(p-1.3)/.6))),width=6)
    d.ellipse((hx-r,hy-r,hx+r,hy+r),fill=(255,255,255,235),outline=(0,0,0,200),width=4)
    over(fr,np.array(ov),0,oy)
def frame(t):
    i=max(j for j,c in enumerate(C) if t>=c[0]-1e-6); st=C[i][0]; fr,lab=shot(i,t)
    if i and t-st<.3: fr=cv2.addWeighted(shot(i-1,min(t,E_[i-1]))[0] if C[i-1][1] not in('SEA','MAP') else shot(i-1,E_[i-1]-.001)[0],1-ease((t-st)/.3),fr,ease((t-st)/.3),0)
    fr=np.ascontiguousarray(fr)
    for l in lab: label(fr,*l)
    j=max(j for j,k in enumerate(K) if t>=k[0]-1e-6); a=1 if j==0 else ease((t-K[j][0])/.3)
    if j and a<1:
        c=card(K[j-1][2]); over(fr,c,56,1730-c.shape[0],1-ease((t-K[j][0])/.15))
    c=card(K[j][2]); over(fr,c,56,1730-c.shape[0],a)
    if t>=FOL: follow(fr,t-FOL)
    c=credit(C[i][4]); over(fr,c,W-c.shape[1]-32,H-66)
    return fr
N=round(TOTAL*FPS); SEG=60
def seg(k):
    out=f'seg/{k:03d}.mp4'
    p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','medium','-crf','19','-threads','1','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',out],stdin=subprocess.PIPE)
    for n in range(k*SEG,min(N,(k+1)*SEG)): p.stdin.write(frame(n/FPS).tobytes())
    p.stdin.close(); assert p.wait()==0; return k
if __name__=='__main__':
    m=sys.argv[1]
    if m=='info': print(TOTAL,[round(x,2) for x in S],round(FOL,2)); print([(c[1],round(c[0],2),round(e-c[0],2)) for c,e in zip(C,E_)])
    if m=='sheet':
        ts=[]; 
        for c,e in zip(C,E_): ts+= [c[0]+.45,e-.05]
        ts+=[C[9][0]+1.2,C[8][0]+1.7,FOL+1.45,FOL+.6]
        with Pool(2) as p: fs=p.map(frame,ts)
        w=300; th=[cv2.resize(f,(w,533),interpolation=cv2.INTER_AREA) for f in fs]
        for t,x in zip(ts,th): cv2.putText(x,f'{t:.1f}',(6,24),0,.7,(255,60,60),2)
        while len(th)%8: th.append(np.zeros_like(th[0]))
        rows=[np.hstack(th[i:i+8]) for i in range(0,len(th),8)]
        for q in range(0,len(rows),3): Image.fromarray(np.vstack(rows[q:q+3])).save(f'sh{q//3}.jpg',quality=88)
    if m=='segs':
        os.makedirs('seg',exist_ok=True); ks=list(map(int,sys.argv[2:])) or range(math.ceil(N/SEG))
        with Pool(2) as p:
            for k in p.imap_unordered(seg,ks): pass
    if m=='join':
        n=math.ceil(N/SEG); open('seg/l.txt','w').write(''.join(f"file '{k:03d}.mp4'\n" for k in range(n)))
        ins=sum([['-i',f'aud/s{i}.wav'] for i in range(12)],[]); fc=''.join(f'[{i+1}]adelay={int(S[i]*1000)}[a{i}];' for i in range(12))
        fc+=''.join(f'[a{i}]' for i in range(12))+f'amix=inputs=12:normalize=0,aformat=channel_layouts=stereo[v];[13]atrim=0:{TOTAL},volume=0.18[m];[14]adelay={int((FOL+1.35)*1000)},volume=.5,aformat=channel_layouts=stereo[c];[v][m][c]amix=inputs=3:normalize=0,apad,atrim=0:{TOTAL},alimiter=limit=.84:level=false[a]'
        subprocess.run(['ffmpeg','-y','-v','error','-f','concat','-i','seg/l.txt',*ins,'-i','aud/music.wav','-i','/home/claude/lib/click.wav','-filter_complex',fc,'-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-ar','44100','-movflags','+faststart','cueva_brujas.mp4'],check=True)
