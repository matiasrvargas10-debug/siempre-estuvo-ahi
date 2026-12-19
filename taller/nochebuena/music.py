import numpy as np, wave
SR=44100; T=46.5; n=int(SR*T); out=np.zeros(n)
def hz(m): return 440*2**((m-69)/12)
def note(t0,m,dur,amp,kind):
    i0=int(t0*SR); L=int(dur*SR); 
    if i0>=n: return
    L=min(L,n-i0); t=np.arange(L)/SR; f=hz(m)
    if kind=='box':
        s=(np.sin(2*np.pi*f*t)+0.35*np.sin(2*np.pi*2*f*t)+0.12*np.sin(2*np.pi*4.02*f*t))*np.exp(-t*2.6)
        s*=np.minimum(1,t/0.004)
    else:
        env=np.minimum(1,t/1.2)*np.minimum(1,(dur-t)/1.2)
        s=sum(np.sin(2*np.pi*f*d*t+ph) for d,ph in ((1,0),(1.003,1),(0.997,2)))/3*env
        s+=0.25*np.sin(2*np.pi*f*2*t)*env
    out[i0:i0+L]+=amp*s
bpm=72; beat=60/bpm; bar=3*beat
# acordes D  Bm  G  A  (x4)
ch=[[50,57,62,66],[47,54,59,62],[43,50,55,59],[45,52,57,61]]
mel=[[74,73,71],[69,71,73],[71,69,67],[69,0,66],[74,76,78],[76,74,73],[71,74,73],[74,0,0]]
t=0.0; k=0
while t<T:
    c=ch[k%4]
    note(t,c[0]-12,bar*1.05,0.22,'pad'); note(t,c[1],bar*1.05,0.10,'pad'); note(t,c[2],bar*1.05,0.08,'pad')
    m=mel[k%8]
    for j,x in enumerate(m):
        if x: note(t+j*beat,x+12,1.8,0.16,'box')
    note(t+beat*1.5,c[3]+12,1.2,0.05,'box')
    t+=bar; k+=1
# reverb sencillo
for d,g in ((0.11,0.35),(0.23,0.25),(0.37,0.18),(0.53,0.12)):
    s=int(d*SR); out[s:]+=g*out[:-s]
out*=np.minimum(1,np.arange(n)/SR/1.5)*np.minimum(1,(T-np.arange(n)/SR)/2.5)
out/=np.max(np.abs(out))*1.05
st=np.stack([out,np.roll(out,int(0.012*SR))],1)
w=wave.open('music.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st*32767).astype(np.int16).tobytes()); w.close()
