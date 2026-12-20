import numpy as np, wave, sys
SR=44100; T=float(sys.argv[1]); out_path=sys.argv[2]; n=int(SR*T); out=np.zeros(n)
def hz(m): return 440*2**((m-69)/12)
def piano(t0,m,dur,amp):
    i0=int(t0*SR)
    if i0>=n: return
    L=min(int(dur*SR),n-i0); t=np.arange(L)/SR; f=hz(m)
    s=np.zeros(L)
    for k,a in ((1,1.0),(2,0.45),(3,0.22),(4,0.12),(5,0.06)):
        s+=a*np.sin(2*np.pi*f*k*(1+0.0004*k*k)*t)*np.exp(-t*(1.8+0.9*k))
    s*=np.minimum(1,t/0.006)
    out[i0:i0+L]+=amp*s
bpm=66; beat=60/bpm
# progresión cálida en Re mayor: D  Bm  G  A / D  F#m G  A
prog=[[50,62,66,69],[47,59,62,66],[43,59,62,67],[45,57,61,64],[50,62,66,69],[42,57,61,66],[43,59,62,67],[45,57,61,64]]
mel=[[78,76,74],[73,74,76],[74,71,74],[73,0,69],[78,76,78],[81,78,76],[74,76,79],[76,0,0]]
t=0.0;k=0
while t<T:
    c=prog[k%8]
    piano(t,c[0]-12,4.0,0.30)
    for j,x in enumerate(c[1:]): piano(t+0.05*j+beat*1,x,3.0,0.10); piano(t+beat*2+0.04*j,x,2.5,0.07)
    for j,x in enumerate(mel[k%8]):
        if x: piano(t+j*beat,x,2.2,0.16)
    t+=3*beat; k+=1
for d,g in ((0.09,0.3),(0.21,0.22),(0.34,0.15),(0.5,0.1),(0.75,0.06)):
    s=int(d*SR); out[s:]+=g*out[:-s]
tt=np.arange(n)/SR; out*=np.minimum(1,tt/1.5)*np.minimum(1,(T-tt)/2.5)
out/=np.max(np.abs(out))*1.05
st=np.stack([out,np.roll(out,int(0.015*SR))],1)
w=wave.open(out_path,'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st*32767).astype(np.int16).tobytes()); w.close()
