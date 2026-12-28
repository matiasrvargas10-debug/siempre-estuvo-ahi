# registro 1878 -> satelite girado (vsat): correlacion tejado(rojo) vs manzana dibujada
import cv2,numpy as np
from scipy.optimize import minimize
s=cv2.imread('/tmp/vsat.jpg'); lab=cv2.cvtColor(s,cv2.COLOR_BGR2LAB).astype(np.float32)
f=lab[...,1]+0.35*lab[...,0]; f=cv2.GaussianBlur(f,(0,0),1.2); f-=cv2.GaussianBlur(f,(0,0),14)
m=cv2.imread('img/m1878.png'); g=m.min(2).astype(np.float32)
bg=cv2.GaussianBlur(g,(0,0),25)
ink=(bg-g>28).astype(np.float32); d=cv2.GaussianBlur(ink,(0,0),5); d=np.clip(d/0.3,0,1)
sm=cv2.resize(d,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA)  # 1056x741
hp=sm-cv2.GaussianBlur(sm,(0,0),9)
zone=np.zeros_like(sm); 
zone[250:560,330:760]=1  # nucleo y ensanche ya construido
k=.25
def A(p): # x_m(full)-> vsat ; params: cx,cy of Sta Anna, scale, rot, 
    a,b,tx,ty,c,e=p; return np.array([[a,b,tx],[c,e,ty]],np.float64)
def score(p,sig=0):
    M=A(p); # m1056 -> vsat: warp vsat to m frame
    w=cv2.warpAffine(F,M,(sm.shape[1],sm.shape[0]),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP)
    x=w[zone>0];y=H[zone>0]; x=x-x.mean();y=y-y.mean();return -(x*y).sum()/np.sqrt((x*x).sum()*(y*y).sum()+1e-9)
# inicial: g2 (762,655) -> /0.4*.25 ; vsat=(560+548/1.6,380+548/1.6)
p0=np.array([762*.625,655*.625]);q0=np.array([560+548/1.6,380+548/1.6]); 
best=None
import itertools
F=cv2.GaussianBlur(f,(0,0),3);H=cv2.GaussianBlur(hp,(0,0),2)
res=[]
for sc in np.arange(1.0,1.45,.02):
  for r in np.radians(np.arange(-10,10.1,1)):
    a,b=sc*np.cos(r),-sc*np.sin(r);L=np.array([[a,b],[-b,a]])
    for dx,dy in itertools.product((-12,-6,0,6,12),repeat=2):
      t=q0+[dx,dy]-L@p0; p=[a,b,t[0],t[1],-b,a]; res.append((score(p),sc,np.degrees(r),dx,dy,p))
res.sort(key=lambda z:z[0]); 
for z in res[:6]: print([round(float(v),3) for v in z[:5]])
fin=None
for z in res[:4]:
  p=np.array(z[5])
  for sg,sh in ((2,1.5),(1,.8),(.01,.01)):
    F=cv2.GaussianBlur(f,(0,0),sg);H=cv2.GaussianBlur(hp,(0,0),sh)
    S=np.array([500,500,1,1,500,500.])
    r=minimize(lambda u:score(p+u/S),np.zeros(6),method='Powell',options=dict(maxiter=40,xtol=.02)); p=p+r.x/S
  print('ref',z[1:5],round(r.fun,3)); 
  if fin is None or r.fun<fin[0]: fin=(r.fun,p)
p=fin[1];print(fin)
M=A(p); M[:,:2]*=.25; np.save('img/M78_vsat.npy',M)
w=cv2.warpAffine(m,M,(1800,1200),flags=cv2.INTER_AREA,borderValue=(255,255,255))
cv2.imwrite('/tmp/ov.jpg',cv2.addWeighted(cv2.resize(s[380:1000,560:1560],None,fx=1.5,fy=1.5),.5,cv2.resize(w[380:1000,560:1560],None,fx=1.5,fy=1.5),.5,0))
