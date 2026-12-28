import numpy as np,wave
sr=44100;T=34.6;n=int(sr*T);t=np.arange(n)/sr;hz=lambda m:440*2**((m-69)/12);rng=np.random.default_rng(5)
o=np.zeros(n);bpm=96;b=60/bpm
def add(s,x,g=1):
    i=int(s*sr)
    if i<n: x=x[:n-i]; o[i:i+len(x)]+=g*x
def pluck(m,d=1.1):
    x=np.arange(int(d*sr))/sr;f=hz(m);return (np.sin(2*np.pi*f*x)+.45*np.sin(4*np.pi*f*x)*np.exp(-x*6)+.2*np.sin(6*np.pi*f*x)*np.exp(-x*12))*np.exp(-x*4.2)*np.minimum(1,x/.004)
CH=[[45,52,57,60,64,69],[41,48,53,57,60,65],[48,52,55,60,64,67],[43,50,55,59,62,67]]
bar=4*b;k=0
while k*bar<T:
    ch=CH[k%4];s=k*bar;x=np.arange(int((bar+1.2)*sr))/sr;env=np.minimum(1,x/.9)*np.clip((bar+1.2-x)/1.2,0,1)
    add(s,sum(np.sin(2*np.pi*hz(m)*x+.4*np.sin(2*np.pi*.23*x+i))*(.32 if m<50 else .13) for i,m in enumerate(ch[:5]))*env)
    pat=[2,4,3,5,4,3,5,4]
    for j,p in enumerate(pat): add(s+j*b/2,pluck(ch[p]+12),.16 if j%2 else .24)
    for q in range(4):
        x=np.arange(int(.35*sr))/sr;add(s+q*b,np.sin(2*np.pi*(48*x+18*(1-np.exp(-x*22))/22))*np.exp(-x*11),.5 if q%2==0 else .28)
    k+=1
def swell(c,d,g):  # aire que sube hasta el cambio
    m=int(d*sr);x=np.linspace(0,1,m);z=rng.normal(size=m);z=np.convolve(z,np.ones(14)/14,'same');add(c-d,z*x**3,g)
swell(1.05,.9,.9);swell(13.2,.8,.9)
o=np.convolve(o,np.ones(4)/4,'same');o*=np.clip((T-t)/1.6,0,1)*np.minimum(1,t/.05);o/=np.abs(o).max();o*=.9
st=np.stack([o,np.roll(o,260)],1);w=wave.open('aud/music.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(sr);w.writeframes((st*32767).astype(np.int16).tobytes())
