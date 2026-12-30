"""interpola las secuencias 3D a 30 fps con flujo óptico, amplía a 1080x1920, nitidez y grano fino"""
import sys,os,cv2,numpy as np; k=sys.argv[1]; FR={'C':10,'D':10}.get(k,15); q=30//FR; src=f'/home/claude/r3d/out{k}'; dst=f'/home/claude/r3d/f{k}'; os.makedirs(dst,exist_ok=True)
[os.remove(f'{dst}/{f}') for f in os.listdir(dst)]; fs=sorted(os.listdir(src)); I=[cv2.imread(f'{src}/{f}') for f in fs]; h,w=I[0].shape[:2]; yy,xx=np.mgrid[0:h,0:w].astype(np.float32); D=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); g=lambda a:cv2.createCLAHE(3,(8,8)).apply(cv2.cvtColor(a,cv2.COLOR_BGR2GRAY)); rng=np.random.default_rng(0); n=0
GR=[cv2.GaussianBlur(rng.normal(size=(1920,1080)).astype(np.float32),(0,0),.7)*4.2 for _ in range(6)]
def out(a):
    global n
    b=cv2.resize(a,(1080,1920),interpolation=cv2.INTER_LANCZOS4).astype(np.float32); b+=.55*(b-cv2.GaussianBlur(b,(0,0),1.8)); l=b.mean(2,keepdims=True)/255; b+=(GR[n%6]*(.35+1.1*np.sqrt(np.clip(l[...,0],0,1))))[...,None]; cv2.imwrite(f'{dst}/{n:04d}.jpg',b.clip(0,255).astype(np.uint8),[1,94]); n+=1
for a,b in zip(I,I[1:]):
    F=D.calc(g(a),g(b),None); B=D.calc(g(b),g(a),None); out(a)
    for j in range(1,q):
        rp=f'{src}30/{n:04d}.jpg'
        if os.path.exists(rp): out(cv2.imread(rp)); continue
        t=j/q; A=cv2.remap(a,xx-t*F[...,0],yy-t*F[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); C=cv2.remap(b,xx-(1-t)*B[...,0],yy-(1-t)*B[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); out(cv2.addWeighted(A,1-t,C,t,0))
out(I[-1]); print(k,n)
