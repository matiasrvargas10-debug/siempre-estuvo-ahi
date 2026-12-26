import render4 as Q, render as R, numpy as np, cv2, math
from PIL import Image, ImageDraw
W,H=1080,1920; c=(.484,.520,.62); a=Q.blend(Q.warp(Q.IM['b4'],c),Q.warp(Q.N4,c),.80); z,x0,y0=Q.mat(Q.IM['b4'],c)
P=Q.cr(np.array([(.4825,.405),(.478,.44),(.488,.475),(.480,.510),(.488,.545),(.515,.560),(.545,.556),(.575,.572),(.63,.568)])); X=(P[:,0]*3840-x0)*z; Y=(P[:,1]*2880-y0)*z; n=len(X)
l=np.zeros((H,W),np.uint8); k=l.copy()
for i in range(1,n):
    f=.55+.45*i/n; p=(int(X[i-1]*8),int(Y[i-1]*8)); q=(int(X[i]*8),int(Y[i]*8)); cv2.line(l,p,q,int(215*f),30,cv2.LINE_AA,3); cv2.line(k,p,q,int(255*f),13,cv2.LINE_AA,3)
b=lambda im,s:cv2.GaussianBlur(im,(0,0),s).astype(np.float32)[...,None]
g=b(l,8)*np.array([.62,.34,.10])+b(l,50)*np.array([1.,.5,.16])+b(k,3)*np.array([.42,.40,.26]); a=(a+g).clip(0,255).astype(np.uint8); Q.glow(a,X[0],Y[0]-8,45,(255,170,80),.6)
im=Image.fromarray(a).convert('RGBA'); o=Image.new('RGBA',im.size,(0,0,0,0)); d=ImageDraw.Draw(o); L=[('¿Sabías lo de',R.OSC),('los túneles',R.LAD),('de Burriac?',R.LAD)]; f=R.T(120); w=max(d.textlength(t,font=f) for t,_ in L)+92; y=1170
d.rounded_rectangle((56,y,56+w,y+490),28,fill=R.CREMA+(240,)); d.rectangle((56,y+26,68,y+464),fill=R.LAD+(255,))
for i,(t,col) in enumerate(L): d.text((104,y+22+i*142),t,font=f,fill=col+(255,))
im.alpha_composite(o); a=np.array(im.convert('RGB')); cr=R.credit(R.PL+' · Recreación'); R.over(a,cr,W-cr.shape[1]-32,H-66); Image.fromarray(a).save('burriac_tuneles_portada.jpg',quality=93)
