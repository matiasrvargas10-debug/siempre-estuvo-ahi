import cv2,numpy as np,sys,glob,json
det=cv2.FaceDetectorYN.create('/home/claude/yunet.onnx','',(320,320),0.6,0.3,5000)
def faces(im,thr):
    h,w=im.shape[:2];out=[]
    for s in (1.0,2.0):
        im2=cv2.resize(im,(int(w*s),int(h*s)));det.setInputSize((im2.shape[1],im2.shape[0]))
        _,fa=det.detect(im2)
        if fa is not None: out+=[[v/s for v in r[:4]] for r in fa if r[-1]>=thr]
    return out
def blur(im,boxes):
    for x,y,w,h in boxes:
        cx,cy=x+w/2,y+h/2;w*=1.6;h*=1.7
        x0,y0=int(max(0,cx-w/2)),int(max(0,cy-h/2));x1,y1=int(min(im.shape[1],cx+w/2)),int(min(im.shape[0],cy+h/2))
        if x1<=x0 or y1<=y0: continue
        roi=im[y0:y1,x0:x1];k=max(3,(int(max(w,h)/2)|1))
        b=cv2.GaussianBlur(roi,(k,k),0);b=cv2.GaussianBlur(b,(k,k),0)
        m=np.zeros(roi.shape[:2],np.float32);cv2.ellipse(m,((x1-x0)//2,(y1-y0)//2),((x1-x0)//2,(y1-y0)//2),0,0,360,1,-1)
        m=cv2.GaussianBlur(m,(0,0),max(1,(x1-x0)/10))[...,None]
        im[y0:y1,x0:x1]=(b*m+roi*(1-m)).astype(np.uint8)
    return im
if __name__=="__main__":
    THR={'arco':0.8,'ayto_rojo':0.85,'ayto_verde':0.85,'belen':0.85,'calle':0.75,'fira':0.75,'flores':0.7,'mesas':0.75,'rambla':0.75}
    for n,t in THR.items():
        im=cv2.imread(f'img/{n}.jpg');cv2.imwrite(f'img/{n}_b.jpg',blur(im,faces(im,t)),[cv2.IMWRITE_JPEG_QUALITY,93])
    # videos -> frames, blur faces
    for v,thr in (('v04',None),('v32',0.75),('v43',0.75)):
        cap=cv2.VideoCapture(f'img/{v}.mp4');fr=[]
        import os;os.makedirs(f'img/{v}',exist_ok=True);i=0
        while True:
            ok,im=cap.read()
            if not ok: break
            if thr: im=blur(im,faces(im,thr))
            cv2.imwrite(f'img/{v}/{i:04d}.jpg',im,[cv2.IMWRITE_JPEG_QUALITY,90]);i+=1
        print(v,i,im.shape)
