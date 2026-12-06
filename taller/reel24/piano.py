import numpy as np, wave, sys
sr=44100; T=float(sys.argv[1]); out=sys.argv[2]
t=np.arange(int(sr*T))/sr; o=np.zeros_like(t)
note=lambda m:440*2**((m-69)/12)
def key(m,st,dur=3.0,v=0.3):
    s=int(st*sr); n=int(dur*sr); tt=np.arange(n)/sr
    if s>=len(o): return
    f=note(m); env=np.exp(-tt*2.2)*(1-np.exp(-tt*200))
    sig=(np.sin(2*np.pi*f*tt)+0.45*np.sin(2*np.pi*2*f*tt)*np.exp(-tt*3)+0.2*np.sin(2*np.pi*3*f*tt)*np.exp(-tt*5)+0.08*np.sin(2*np.pi*4.01*f*tt)*np.exp(-tt*7))
    seg=sig*env*v; e=min(len(o),s+n); o[s:e]+=seg[:e-s]
# C  Am  F  G  (warm), 4 s per chord, arpeggio in 8ths at 72bpm-ish
prog=[[48,55,60,64,67],[45,52,57,60,64],[41,48,53,57,60],[43,50,55,59,62]]
beat=0.83; bar=4*beat; k=0; tt0=0.0
while tt0<T:
    ch=prog[k%4]
    key(ch[0]-12,tt0,4.0,0.35); key(ch[0],tt0,4.0,0.25)
    patt=[2,3,4,3,2,3,4,3]
    for j,p in enumerate(patt): key(ch[p]+12 if j==2 else ch[p],tt0+j*beat/2,2.5,0.16)
    if k%2==1: key(ch[4]+12,tt0+bar-beat,2.5,0.12)
    tt0+=bar; k+=1
# simple reverb: few delayed copies
r=o.copy()
for d,g in [(0.031,0.35),(0.047,0.3),(0.071,0.25),(0.113,0.2),(0.173,0.15),(0.241,0.1)]:
    n=int(d*sr); r[n:]+=o[:-n]*g
r=np.convolve(r,np.ones(4)/4,'same'); r/=np.abs(r).max(); r*=0.9
r*=np.minimum(1,(T-t)/3)*np.minimum(1,t/1.5)
st=np.stack([r,np.roll(r,400)],1)
w=wave.open(out,'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(sr);w.writeframes((st*32767).astype(np.int16).tobytes());w.close()
