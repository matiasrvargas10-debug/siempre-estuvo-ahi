import numpy as np,cv2
N=2048; rng=np.random.default_rng(11); fx=np.fft.fftfreq(N)[:,None]*N; fy=np.fft.fftfreq(N)[None]*N
def pn(beta,lo,hi,ax=1.,ay=1.):
    k=np.hypot(fx*ax,fy*ay); k[0,0]=1; a=k**-beta*(k>=lo)*np.exp(-(k/hi)**2); z=np.fft.ifft2(np.fft.fft2(rng.normal(size=(N,N)))*a).real; return z/z.std()
def picks(n,L=(26,75),w=(5,11),ang=(-.9,-.5)):
    """marcas de pico: surcos oblicuos en mosaico continuo"""
    im=np.zeros((N,N),np.float32)
    for i in range(n):
        x,y=rng.uniform(0,N,2); a=rng.uniform(*ang); l=rng.uniform(*L); ww=int(rng.uniform(*w)); v=rng.uniform(.4,1); dx,dy=np.cos(a)*l,np.sin(a)*l
        for ox in (-N,0,N):
            for oy in (-N,0,N):
                if -150<x+ox<N+150 and -150<y+oy<N+150: cv2.line(im,(int(x+ox),int(y+oy)),(int(x+ox+dx),int(y+oy+dy)),float(v),ww,cv2.LINE_AA)
    p=np.pad(im,40,mode='wrap'); return cv2.GaussianBlur(p,(0,0),3.2)[40:-40,40:-40]
def norm(z): return (z-z.min())/(z.max()-z.min())
def save(name,h,c): cv2.imwrite(f'/home/claude/r3d/{name}_h.png',(norm(np.clip(h,h.mean()-3.5*h.std(),h.mean()+3.5*h.std()))*65535).astype(np.uint16)); cv2.imwrite(f'/home/claude/r3d/{name}_c.png',(np.clip(c,0,1)[...,::-1]*255).astype(np.uint8))
# --- tierra y piedra excavada: caras de golpe, marcas de pico, grietas y cantos. Sin fibras.
from scipy.spatial import cKDTree
yy,xx=np.mgrid[0:N,0:N].astype(np.float32)
def cells(n,seed,warp=None):
    r=np.random.default_rng(seed); P=r.uniform(0,N,(n,2)); ids=np.arange(n); Q=np.vstack([P+[i*N,j*N] for i in(-1,0,1) for j in(-1,0,1)]); I=np.tile(ids,9); T=cKDTree(Q); wx,wy=(warp if warp is not None else (0,0)); X=np.stack([(yy+wy).ravel(),(xx+wx).ravel()],1); d,k=T.query(X,2,workers=2); dv=X-Q[k[:,0]]; return d[:,0].reshape(N,N),d[:,1].reshape(N,N),I[k[:,0]].reshape(N,N),dv.reshape(N,N,2),r
w1=(pn(1.5,2,30)*22,pn(1.5,2,30)*22)
def facets(n,seed,tilt,off):
    d1,d2,i,dv,r=cells(n,seed,w1); g=r.normal(size=(n,2))*tilt; o=r.normal(size=n)*off; return o[i]+g[i,0]*dv[...,0]+g[i,1]*dv[...,1],d2-d1
f1,e1=facets(150,1,.0085,.55); f2,e2=facets(900,2,.012,.30); f1=cv2.GaussianBlur(f1.astype(np.float32),(0,0),2.2); f2=cv2.GaussianBlur(f2.astype(np.float32),(0,0),3.2)
def gouges(n):
    """golpes de pico: cuña corta, honda en un extremo, con reborde"""
    im=np.zeros((N,N),np.float32); r=np.random.default_rng(5); base=pn(2.,1,4)*.35
    for _ in range(n):
        x,y=r.uniform(0,N,2); a=1.05+base[int(y),int(x)]+r.normal()*.22; L=r.uniform(75,150); w=r.uniform(11,20); R=int(L)+30; u=np.arange(-R,R); X,Y=np.meshgrid(u,u); s_=(X*np.cos(a)+Y*np.sin(a))/L; q=(-X*np.sin(a)+Y*np.cos(a))/w; m=np.clip(1-np.abs(s_*2)**2.4,0,1)*(.55+.45*s_*2); g=-m*np.exp(-(q**2)*1.3)*r.uniform(.7,1.2)+.28*np.clip(1-np.abs(s_*2)**2,0,1)*np.exp(-((np.abs(q)-1.7)/.55)**2); 
        iy=(int(y)+u)%N; ix=(int(x)+u)%N; im[np.ix_(iy,ix)]+=g.astype(np.float32)
    return im
Gg=gouges(330); d1,d2,ci,_,_=cells(26,9,(pn(1.25,2,120)*26,pn(1.25,2,120)*26)); crm=np.clip(pn(1.6,1,8)*1.2+.35,0,1); crk=np.exp(-((d2-d1)/5.5)**2)*crm
gr=pn(.25,140,520); md=pn(1.35,12,160); lo=pn(1.8,1,9)
pb=np.zeros((N,N),np.float32); pc=np.zeros((N,N),np.float32); r=np.random.default_rng(3)
for _ in range(120):
    x,y=r.uniform(0,N,2); a=r.uniform(7,30)*(1 if r.uniform()<.85 else 1.8); b_=a*r.uniform(.6,.95); t=r.uniform(0,3.14); R=int(a*1.4)+3; u=np.arange(-R,R); X,Y=np.meshgrid(u,u); e=np.sqrt(((X*np.cos(t)+Y*np.sin(t))/a)**2+((-X*np.sin(t)+Y*np.cos(t))/b_)**2); g=np.sqrt(np.clip(1-e**2,0,1))*min(a/16,1.4); ix=np.ix_((int(y)+u)%N,(int(x)+u)%N); pb[ix]=np.maximum(pb[ix],g); pc[ix]=np.where(e<1,r.uniform(.6,1.5),pc[ix])
h=.80*f1+.38*f2+1.75*Gg-1.9*cv2.GaussianBlur(crk.astype(np.float32),(0,0),1.6)+.16*md+.055*gr+.55*pb
cav=norm(np.clip(cv2.GaussianBlur(h.astype(np.float32),(0,0),1.5)-cv2.GaussianBlur(h.astype(np.float32),(0,0),34),-1.6,1.5))
c=np.array([.50,.415,.33])*(.40+.85*cav)[...,None]; c=c*(1+.13*lo[...,None]*np.array([.75,1.,1.2])); c*=(1+.07*md+.075*gr)[...,None]; pm=(pb>0)[...,None]; c=np.where(pm,np.array([.45,.39,.325])*((.7+.3*pc)*(.62+.38*np.clip(pb,0,1)))[...,None],c); c*=(1-.72*crk)[...,None]
save('rock',h,c)
# --- barro cocido
R=pn(1.2,2,40,1.,1.); g=pn(.5,60,700); s=pn(1.7,1,10); r=pn(1.2,6,200,.12,1.); h=.35*g+.25*r+.3*R
c=np.ones((N,N,3))*np.array([.78,.78,.78])*(1+.10*s+.05*g+.07*r)[...,None]; c=np.where((pn(1.4,3,50)>2.0)[...,None],c*.62,c); save('clay',h,c)
