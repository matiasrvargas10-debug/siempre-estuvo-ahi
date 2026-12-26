import numpy as np, wave, sys
SR=44100;T=float(sys.argv[1]);n=int(SR*T);o=np.zeros(n);hz=lambda m:440*2**((m-69)/12)
def add(t0,x):
    i=int(t0*SR); L=min(len(x),n-i)
    if L>0:o[i:i+L]+=x[:L]
def pad(t0,m,d,a):
    t=np.arange(int(d*SR))/SR; e=np.minimum(1,t/1.4)*np.minimum(1,(d-t)/1.8); f=hz(m)
    add(t0,a*e*(np.sin(2*np.pi*f*t+.4*np.sin(2*np.pi*.23*t))+.35*np.sin(2*np.pi*f*2.003*t)+.12*np.sin(2*np.pi*f*3*t)))
def bell(t0,m,a,d=3.2):
    t=np.arange(int(d*SR))/SR; f=hz(m); add(t0,a*np.minimum(1,t/.006)*sum(g*np.sin(2*np.pi*f*k*t)*np.exp(-t*q) for k,g,q in((1,1,1.5),(2,.4,2.4),(3,.18,3.4),(4.02,.08,5))))
def drum(t0,a):
    t=np.arange(int(1.2*SR))/SR; add(t0,a*np.sin(2*np.pi*(52*t+7*(1-np.exp(-t*18))))*np.exp(-t*4.2))
ch=[[45,57,60,64],[41,53,57,60],[48,55,60,64],[43,55,59,62]]; mel=[[76,72,76],[77,76,72],[79,76,72],[74,71,74]]
b=.75;t=0;k=0
while t<T:
    c=ch[k%4]
    for m in c: pad(t,m,6*b+1.6,.13 if m<52 else .085)
    drum(t,.30)
    for j,m in enumerate(c[1:]+[c[2]+12,c[1]+12,c[3]]): bell(t+j*b,m+12,.075)
    if k: 
        for j,m in enumerate(mel[k%4]): bell(t+j*2*b,m+(12 if k%8>3 else 0),.12)
    t+=6*b;k+=1
for d,g in((.11,.28),(.23,.2),(.37,.14),(.61,.09)): s=int(d*SR); o[s:]+=g*o[:-s]
def whoosh(t0,d,a):
    k=int(d*SR); z=np.random.default_rng(3).normal(size=k); y=np.zeros(k); lp=0.; e=np.sin(np.pi*np.linspace(0,1,k))**2
    f=np.linspace(.02,.16,k)
    for i in range(k): lp+=f[i]*(z[i]-lp); y[i]=lp
    add(t0,a*e*y)
for w_ in sys.argv[2:]: whoosh(float(w_),1.3,2.6)
x=np.arange(n)/SR; o*=np.minimum(1,x/.6)*np.minimum(1,(T-x)/2.2); o/=abs(o).max()*1.1
st=np.stack([o,np.roll(o,500)],1); w=wave.open('aud/music2.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((st*32767).astype(np.int16).tobytes());w.close()
