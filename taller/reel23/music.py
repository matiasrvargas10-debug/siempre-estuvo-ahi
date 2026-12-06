import numpy as np, wave
sr=44100; T=45.0; t=np.arange(int(sr*T))/sr
def note(f): return 440*2**((f-69)/12)
# slow chord progression, underwater pad
chords=[[45,52,57,60,64],[41,48,53,57,60],[43,50,55,59,62],[40,47,52,55,59]]
out=np.zeros_like(t)
seg=T/8
for k in range(8):
    ch=chords[k%4]; s=int(k*seg*sr); e=int(min((k+1)*seg+1.5,T)*sr)
    tt=t[s:e]-t[s]; env=np.minimum(1,tt/1.2)*np.minimum(1,(tt[-1]-tt)/1.5+1e-9)
    sig=sum(np.sin(2*np.pi*note(n)*tt+0.3*np.sin(2*np.pi*0.2*tt))*(0.5 if n<50 else 0.25) for n in ch)
    out[s:e]+=sig*env
# soft pulse
pulse=(np.sin(2*np.pi*note(33)*t))*np.exp(-((t%1.25))*4)*0.6
out+=pulse
# bubbles
rng=np.random.default_rng(3)
for _ in range(0):
    c=rng.uniform(0,T); f0=rng.uniform(600,1400); d=0.08
    m=(t>c)&(t<c+d); tt=t[m]-c
    out[m]+=0.15*np.sin(2*np.pi*(f0+6000*tt)*tt)*np.exp(-tt*40)
# lowpass-ish smoothing
k=np.ones(8)/8; out=np.convolve(out,k,'same')
out/=np.abs(out).max(); out*=0.9
fade=np.minimum(1,(T-t)/2); out*=fade
st=np.stack([out,np.roll(out,300)],1)
w=wave.open('aud/music.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(sr);w.writeframes((st*32767).astype(np.int16).tobytes());w.close()
