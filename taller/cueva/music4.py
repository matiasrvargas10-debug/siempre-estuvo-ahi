import numpy as np, wave, sys
SR=44100; T,TL,TD,TC=map(float,sys.argv[1:5]); n=int(SR*T); hz=lambda m:440*2**((m-69)/12)
A=np.zeros(n); B=np.zeros(n); X=np.zeros(n)
def add(o,t0,x):
    i=int(t0*SR); L=min(len(x),n-i)
    if L>0:o[i:i+L]+=x[:L]
def pad(o,t0,m,d,a,at=1.6,br=.3):
    t=np.arange(int(d*SR))/SR; e=np.minimum(1,t/at)*np.minimum(1,np.maximum(0,(d-t))/2.0); f=hz(m)
    for det in (.998,1.002): add(o,t0,a*.5*e*(np.sin(2*np.pi*f*det*t+.5*np.sin(2*np.pi*.17*t+m))+br*np.sin(4*np.pi*f*det*t)+br*.35*np.sin(6*np.pi*f*det*t)))
def bell(o,t0,m,a,d=4):
    t=np.arange(int(d*SR))/SR; f=hz(m); add(o,t0,a*np.minimum(1,t/.008)*sum(g*np.sin(2*np.pi*f*k*t)*np.exp(-t*q) for k,g,q in((1,1,1.2),(2,.45,2.1),(3,.14,3.2),(4.02,.07,5))))
def low(o,t0,a):
    t=np.arange(int(1.6*SR))/SR; add(o,t0,a*np.sin(2*np.pi*(46*t+6*(1-np.exp(-t*16))))*np.exp(-t*3.2))
def whoosh(t0,d,a,lo=.01,hi=.09):
    k=int(d*SR); z=np.random.default_rng(int(t0*10)).normal(size=k); y=np.zeros(k); lp=0.; e=np.sin(np.pi*np.linspace(0,1,k)**.8)**2; f=np.linspace(lo,hi,k)
    for i in range(k): lp+=f[i]*(z[i]-lp); y[i]=lp
    add(X,t0,a*e*y)
# misterio: re menor, pocas notas, latido bajo
t=0;k=0; ch=[[38,50,57,62],[34,53,58,62],[43,55,58,62],[45,57,61,64]]; ml=[(74,.0),(77,1.5),(69,3.0)],[(70,.0),(74,1.6)],[(74,.0),(70,1.5),(67,3.0)],[(73,.0),(76,1.5)]
while t<TL+1:
    for m in ch[k%4]: pad(A,t,m,6.4,.20 if m<48 else .07)
    low(A,t,.5); low(A,t+.42,.28); low(A,t+2.4,.30)
    for m,q in ml[k%4]: bell(A,t+q,m+(12 if k%2 else 0),.10)
    t+=4.8;k+=1
# luz: re mayor / sol mayor, piano cálido
t=TL;k=0; ch=[[38,57,62,66],[43,59,62,67],[35,59,62,66],[45,57,61,64],[43,59,62,67],[38,57,62,66]]; arp=(0,1,2,3,2,1)
while t<T:
    c=ch[k%6]
    for m in c: pad(B,t,m,5.2,.17 if m<48 else .075,1.0)
    for j in range(6): bell(B,t+j*.62,(c+[c[1]+12])[1:][arp[j]%4]+12,.085,3)
    bell(B,t,c[3]+12,.13); t+=3.72;k+=1
def rev(o):
    r=o.copy()
    for d,g in((.13,.32),(.29,.24),(.47,.17),(.73,.11),(1.05,.07)): q=int(d*SR); r[q:]+=g*o[:-q]
    return r
x=np.arange(n)/SR; A=rev(A)*np.clip((TL+.5-x)/1.6,0,1); B=rev(B)*np.clip((x-TL+.2)/1.2,0,1)
whoosh(TD,2.4,2.0); whoosh(TC-1.3,1.6,2.6,.01,.14); whoosh(TL-1.2,1.8,1.8,.02,.2)
A/=abs(A).max(); B/=abs(B).max(); o=.62*A+.62*B; o*=np.minimum(1,x/.5)*np.clip((T-x)/2.2,0,1); X/=max(1e-6,abs(X).max())
L=.205*o+.10*X; R_=np.roll(.205*o,420)+.10*np.roll(X,-300)
w=wave.open('aud/music4.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.stack([L,R_],1).clip(-1,1)*32767).astype(np.int16).tobytes());w.close()
