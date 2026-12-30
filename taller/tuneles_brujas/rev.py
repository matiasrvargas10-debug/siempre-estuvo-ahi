import cv2,sys,numpy as np; c=cv2.VideoCapture(sys.argv[1]); p=None; D=[]; L=[]; T=[]; n=0; st=int(sys.argv[2])
while 1:
    ok,f=c.read()
    if not ok: break
    s=cv2.resize(f,(108,192),interpolation=cv2.INTER_AREA).astype(float); L.append(s.mean()); D.append(0 if p is None else np.abs(s-p).mean()); p=s
    if n%st==st//2: T.append(cv2.resize(f,(180,320),interpolation=cv2.INTER_AREA))
    n+=1
D=np.array(D); med=np.array([np.median(D[max(0,i-6):i+7]) for i in range(n)]); print('frames',n,'saltos',[(round(i/30,2),round(D[i],1)) for i in range(n) if D[i]>max(4,3.2*med[i])],'negros',[round(i/30,2) for i in range(n) if L[i]<4],'congelados',sum(D[1:]<.02))
while len(T)%10: T.append(T[0]*0)
cv2.imwrite('/tmp/c.jpg',np.vstack([np.hstack(T[i:i+10]) for i in range(0,len(T),10)]),[1,82])
