import cv2,math,numpy as np
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1); W,H,FPS=1080,1920,30; F='/home/claude/fonts/'
fT=lambda s:ImageFont.truetype(F+'Fraunces-Bold.ttf',s); fB=lambda s:ImageFont.truetype(F+'Inter-SemiBold.ttf',s); fH=lambda s:ImageFont.truetype(F+'Inter-ExtraBold.ttf',s)
CREMA=(243,235,221);LAD=(181,69,47);OSC=(42,30,23); ease=lambda x:(lambda v:v*v*(3-2*v))(max(0.,min(1.,x)))
rd=lambda p:cv2.cvtColor(cv2.imread(p),cv2.COLOR_BGR2RGB)
def over(fr,im,x,y,a=1.):
    h,w=im.shape[:2]; x,y=int(x),int(y); x0,y0,x1,y1=max(x,0),max(y,0),min(x+w,W),min(y+h,H)
    if a<=0 or x1<=x0 or y1<=y0: return
    s=im[y0-y:y1-y,x0-x:x1-x]; al=s[...,3:].astype(np.float32)/255*a; r=fr[y0:y1,x0:x1]; r[:]=(r*(1-al)+s[...,:3]*al).astype(np.uint8)
_c={}
def card(lines):
    k=('c',lines)
    if k not in _c:
        fs=[(s,(fT if t=='T' else fB)(z),LAD if t=='T' else OSC) for s,t,z in lines]; w=int(max(f.getlength(s) for s,f,_ in fs))+76; hs=[int(f.size*1.16) for _,f,_ in fs]; h=sum(hs)+46
        im=Image.new('RGBA',(w,h)); d=ImageDraw.Draw(im); d.rounded_rectangle((0,0,w-1,h-1),22,fill=CREMA+(238,)); d.rounded_rectangle((0,18,7,h-19),3,fill=LAD+(255,)); y=20
        for (s,f,c),q in zip(fs,hs): d.text((36,y),s,font=f,fill=c); y+=q
        _c[k]=np.asarray(im)
    return _c[k]
def legal(tag,cred):
    """rótulo legal + crédito, por encima del 25 % inferior"""
    k=('l',tag,cred)
    if k not in _c:
        f1,f2=fH(27),fB(23); cs=cred.split('#') if cred else []; w1=f1.getlength(tag) if tag else 0; w2=max([f2.getlength(c) for c in cs] or [0]); two=len(cs)>1 or bool(tag and cs and w1+w2>760); w=int((max(w1,w2) if two else w1+w2+(22 if tag and cs else 0))+36); h=(50+30*len(cs)) if two else 44
        im=Image.new('RGBA',(w,h)); d=ImageDraw.Draw(im); d.rounded_rectangle((0,0,w-1,h-1),12,fill=(8,6,5,120))
        if tag: d.text((18,5),tag,font=f1,fill=(255,214,140))
        for i,c in enumerate(cs): d.text((18,42+30*i) if two else (18+w1+(22 if tag else 0),8),c,font=f2,fill=(255,255,255,235))
        from PIL import ImageFilter; big_=Image.new('RGBA',(w+60,h+60)); ImageDraw.Draw(big_).rounded_rectangle((22,22,w+38,h+38),22,fill=(0,0,0,215)); big_=big_.filter(ImageFilter.GaussianBlur(11)); big_.alpha_composite(im,(30,30)); _c[k]=np.asarray(big_)
    return _c[k]
def putlegal(fr,tag,cred):
    l=legal(tag,cred); h=l.shape[0]-60; over(fr,l,26,LB-h-30+(2 if h>60 else 0)+(34 if h>100 else 0)-(34 if h>100 else 0))
CB,LB=1352,1436
def big(lines,stroke=7,shadow=True):
    k=('b',lines)
    if k not in _c:
        fs=[(s,(fT if t=='T' else fH)(z),c) for s,t,z,c in lines]; hs=[int(f.size*1.03) for _,f,_ in fs]; im=Image.new('RGBA',(W,sum(hs)+70)); d=ImageDraw.Draw(im); y=20
        sh=Image.new('RGBA',im.size); ds=ImageDraw.Draw(sh)
        for (s,f,c),q in zip(fs,hs):
            x=(W-f.getlength(s))/2; ds.text((x,y+6),s,font=f,fill=(0,0,0,230),stroke_width=stroke+10,stroke_fill=(0,0,0,230)); d.text((x,y),s,font=f,fill=c+(255,),stroke_width=stroke,stroke_fill=(20,10,5,255)); y+=q
        from PIL import ImageFilter; sh=sh.filter(ImageFilter.GaussianBlur(14)); sh.alpha_composite(im); _c[k]=np.asarray(sh)
    return _c[k]
def hand(s=1.):
    k=('h',s)
    if k not in _c:
        q=4; im=Image.new('RGBA',(120*q,150*q)); d=ImageDraw.Draw(im); 
        def sh(o,c):
            d.rounded_rectangle((38*q-o,8*q-o,60*q+o,95*q+o),11*q+o,fill=c)
            for i,(x,y) in enumerate(((60,52),(80,57),(99,64))): d.rounded_rectangle((x*q-o,y*q-o,(x+20)*q+o,112*q+o),10*q+o,fill=c)
            d.rounded_rectangle((38*q-o,76*q-o,119*q-4*q+o,142*q+o),24*q+o,fill=c); d.line((24*q,84*q,48*q,116*q),fill=c,width=20*q+2*o); d.ellipse((14*q-o,74*q-o,34*q+o,94*q+o),fill=c)
        sh(4*q,(25,25,25,255)); sh(0,(255,255,255,255)); 
        for x in (61,80,99): d.line((x*q,72*q,x*q,98*q),fill=(190,190,190,255),width=2*q)
        _c[k]=np.asarray(im.resize((int(120*s),int(150*s)),Image.LANCZOS))
    return _c[k]
def pill(txt,col,w,h,fs):
    k=('p',txt,col,w,h)
    if k not in _c:
        im=Image.new('RGBA',(w*2,h*2)); d=ImageDraw.Draw(im); d.rounded_rectangle((0,0,2*w-1,2*h-1),int(h*.44),fill=col+(255,)); f=fH(fs*2); d.text((w,h),txt,font=f,fill=(255,255,255),anchor='mm'); _c[k]=np.asarray(im.resize((w,h),Image.LANCZOS))
    return _c[k]
def follow(fr,p,cy=860,W_=520,H_=132,fs=56,cx=W//2,s=1.,a=1.,txt2='Siguiendo'):
    """p: segundos desde que aparece; clic a 1,25"""
    if p<0: return
    a*=ease(p/.3); pr=1-.07*(ease((p-1.12)/.1)-ease((p-1.27)/.14)); w,h=int(W_*pr),int(H_*pr); ck=p>1.25
    over(fr,pill(txt2 if ck else 'Seguir',(62,62,66) if ck else (0,122,255),w,h,int(fs*pr)),cx-w/2,cy-h/2,a)
    if 1.22<p<1.8:
        q=(p-1.22)/.58; o=fr.copy(); cv2.circle(o,(int(cx+W_*.40),int(cy+H_*.18)),int((30+150*q)*s),(255,255,255),max(2,int(7*s)),cv2.LINE_AA); cv2.addWeighted(o,(1-q)*a,fr,1-(1-q)*a,0,fr)
    m=ease((p-.35)/.75); hx=cx+W_*.40+(1-m)*200*s; hy=cy+H_*.18+(1-m)*330*s; hd=hand(1.05*s); over(fr,hd,hx-50*1.05*s,hy-6*s,a*ease((p-.3)/.2)*(1-ease((p-2.4)/.4)))
def glow(a,x,y,r,col,k):
    R=int(r*3); x0,x1,y0,y1=max(0,int(x)-R),min(a.shape[1],int(x)+R),max(0,int(y)-R),min(a.shape[0],int(y)+R)
    if x1<=x0 or y1<=y0 or k<=0: return
    v,u=np.mgrid[y0:y1,x0:x1].astype(np.float32); g=np.exp(-((u-x)**2+(v-y)**2)/(2*r*r))[...,None]*np.array(col,np.float32)*k; a[y0:y1,x0:x1]+=g
def warp(im,cx,cy,w,border=cv2.BORDER_REPLICATE,ang=0):
    z=W/w; M=cv2.getRotationMatrix2D((cx,cy),ang,z); M[0,2]+=W/2-cx; M[1,2]+=H/2-cy; return cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_CUBIC if z>1 else cv2.INTER_AREA,borderMode=border)
