import cv2,glob,numpy as np
D=glob.glob('/tmp/claude-tool-results/*')[0]+'/'
r=lambda s:cv2.imread(glob.glob(D+f'*{s}*')[0])
T={(0,0):'b31803ca',(1,0):'33a52ce7',(2,0):'3d9c8da9',(0,1):'a2e576ea',(1,1):'fb3c6aec',(2,1):'b47bc109',(0,2):'ce1462ac',(1,2):'115d237b',(2,2):'8e9e2817',(0,3):'30a06bf5',(1,3):'88fa61b7',(2,3):'fcb4d27f'}
X=[0,5450/4,10896/4];Y=[0,728,1456,2184]
M=np.zeros((2965,4224,3),np.uint8)
for (i,j),s in sorted(T.items(),key=lambda a:(a[0][1],a[0][0])):
    im=r(s);print(s,im.shape);x=round(X[i]);M[Y[j]:Y[j]+780,x:x+1500]=im[:min(780,2965-Y[j]),:min(1500,4224-x)]
cv2.imwrite('img/m1878.png',M)
S={k:r(s)[60:622,:1484] for k,s in dict(A='7f9e85b1',C='0a789973',D='9733ca22',B='162e30c6').items()}
def off(a,b): # b position rel to a : a top strip appears in b lower
    t=a[3:73,300:1200];res=cv2.matchTemplate(b,t,cv2.TM_CCOEFF_NORMED);_,v,_,p=cv2.minMaxLoc(res);return p[0]-300,p[1]-3,v
ca=off(S['A'],S['C']);dc=off(S['C'],S['D']);ab=off(S['B'],S['A']);print(ca,dc,ab)
yD=0;yC=dc[1];yA=yC+ca[1];yB=yA+ab[1];xC=dc[0];xA=xC+ca[0];xB=xA+ab[0];print(xC,xA,xB)
N=np.zeros((yB+562,1484,3),np.uint8)
for k,y in (('D',yD),('C',yC),('B',yB),('A',yA)): N[y:y+562]=S[k]
cv2.imwrite('img/m1813.png',N);print(N.shape)
cv2.imwrite('/tmp/v1813.jpg',N)
import math
s=cv2.imread('img/sat16.jpg')
# giro ~40 grados centrado en Santa Maria
def px(lat,lon,z=16):
    n=2**z*256;return (lon+180)/360*n-33203*256,(1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n-24429*256
c=px(41.5385,2.4445);R=cv2.getRotationMatrix2D(c,-42,.75);R[:,2]+=np.array([900,700])-np.array(c)
cv2.imwrite('/tmp/vsat.jpg',cv2.warpAffine(s,R,(1800,1200)))
