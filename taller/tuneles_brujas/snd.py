"""música propia de misterio + efectos sintetizados + mezcla.  uso: snd.py tun|bru"""
import sys,os,subprocess,numpy as np,wave
from scipy.signal import butter,sosfilt,fftconvolve
SR=44100; W=sys.argv[1]; os.chdir('/home/claude/'+W); sys.path.insert(0,'/home/claude/'+W)
import render as R
T=R.TOTAL; n=int(SR*T); hz=lambda m:440*2**((m-69)/12); rng=np.random.default_rng(6)
bp=lambda x,a,b:sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),x); lp=lambda x,b:sosfilt(butter(2,b,'low',fs=SR,output='sos'),x); hp=lambda x,b:sosfilt(butter(2,b,'high',fs=SR,output='sos'),x)
def add(o,t0,x,g=1.):
    i=int(t0*SR); 
    if i<0: x=x[-i:]; i=0
    L=min(len(x),n-i)
    if L>0:o[i:i+L]+=g*x[:L]
tt=lambda d:np.arange(int(d*SR))/SR
M=np.zeros(n); X=np.zeros(n)
def pad(t0,m,d,a):
    t=tt(d); e=np.minimum(1,t/1.8)*np.clip((d-t)/2.2,0,1); f=hz(m); y=sum(np.sin(2*np.pi*f*k*(1+dt)*t+p)/k**1.5 for k in(1,2,3) for dt,p in((-.0018,0),(.0021,1.3))); add(M,t0,a*e*y*(1+.12*np.sin(2*np.pi*.21*t)))
def bell(t0,m,a,d=4.5):
    t=tt(d); f=hz(m); add(M,t0,a*np.minimum(1,t/.006)*sum(g*np.sin(2*np.pi*f*k*t)*np.exp(-t*q) for k,g,q in((1,1,.95),(2.01,.38,1.9),(3.02,.13,3.),(5.4,.05,5))))
def beat(t0,a): t=tt(1.2); add(M,t0,a*np.sin(2*np.pi*(44*t+3.2*(1-np.exp(-t*22))))*np.exp(-t*4.6))
def hit(t0,a=1.):
    t=tt(3.2); y=np.sin(2*np.pi*(36*t+9*(1-np.exp(-t*9))))*np.exp(-t*1.5)+.5*np.sin(2*np.pi*(72*t+9*(1-np.exp(-t*9))))*np.exp(-t*2.6)+.5*lp(rng.normal(size=len(t)),240)*np.exp(-t*4); add(X,t0,a*np.minimum(1,t/.004)*y)
def whoosh(t0,d,a,f0=250,f1=1800):
    t=tt(d); z=rng.normal(size=len(t)); y=bp(z,f0,f1)*np.sin(np.pi*np.linspace(0,1,len(t))**.8)**2; add(X,t0,a*y)
def torch(t0,d,a):
    t=tt(d); y=lp(rng.normal(size=len(t)),420)*1.0*(1+.5*np.sin(2*np.pi*7*t+2*np.sin(2*np.pi*1.3*t))); 
    for _ in range(int(d*13)): i=int(rng.uniform(0,len(t)-900)); q=np.arange(700)/SR; y[i:i+700]+=hp(rng.normal(size=700),1500)*np.exp(-q*rng.uniform(250,900))*rng.uniform(.4,2.6)
    add(X,t0,a*y*np.clip(t/.35,0,1)*np.clip((d-t)/.4,0,1))
def wind(t0,d,a): t=tt(d); z=rng.normal(size=len(t)); y=bp(z,180,520)*(.55+.45*np.sin(2*np.pi*.33*t+1))+.6*bp(z,600,900)*(.5+.5*np.sin(2*np.pi*.23*t)); add(X,t0,a*y*np.clip(t/.6,0,1)*np.clip((d-t)/.8,0,1))
def stone(t0,d,a):
    t=tt(d); y=lp(rng.normal(size=len(t)),170)*2.2+bp(rng.normal(size=len(t)),300,1300)*(.3+.7*np.abs(np.sin(2*np.pi*8.5*t+3*np.sin(5*t))))*.5; add(X,t0,a*y*np.sin(np.pi*np.linspace(0,1,len(t))**.6))
def tick(t0,a,f=1900): t=tt(.12); add(X,t0,a*np.sin(2*np.pi*f*t)*np.exp(-t*55))
def step(t0,a): t=tt(.22); add(X,t0,a*(lp(rng.normal(size=len(t)),500)*np.exp(-t*26)*2+np.sin(2*np.pi*78*t)*np.exp(-t*30)))
def latch(t0,a):
    for dt,g,f in((0,.6,2300),(.055,.5,1500),(.40,1.,900),(.43,.8,1900)):
        t=tt(.3); add(X,t0+dt,a*g*(bp(rng.normal(size=len(t)),700,5200)*np.exp(-t*85)*1.5+np.sin(2*np.pi*f*t)*np.exp(-t*48)*.6+np.sin(2*np.pi*190*t)*np.exp(-t*38)*.8))
def riser(t0,d,a): t=tt(d); u=t/d; add(X,t0,a*u**2.4*(np.sin(2*np.pi*(90*t+70*t*u))*.4+bp(rng.normal(size=len(t)),300,2600)*.8))
CH=[[38,45,53,57],[34,46,53,58],[31,43,50,58],[33,45,52,57]] if W=='tun' else [[36,43,51,55],[32,44,51,56],[29,41,48,56],[31,43,47,55]]
ME=[(69,.6),(72,2.1),(65,3.4)],[(70,.6),(65,2.4)],[(67,.6),(70,1.8),(62,3.3)],[(69,.6),(61,2.5)]
if W=='bru': ME=[[(m-2,q) for m,q in L] for L in ME]
t=0;k=0
while t<T:
    for m in CH[k%4]: pad(t,m,6.6,.24 if m<40 else .085)
    for q in(0,.40,2.3,2.7): beat(t+q,.55 if q in(0,2.3) else .3)
    for m,q in ME[k%4]: bell(t+q,m+12,.10)
    t+=4.6;k+=1
if W=='tun':
    hit(0,.75); 
    for i,h in enumerate(R.HT): h>0 and tick(h,.05 if i%2 else .035,1500+(i*37)%900)
    whoosh(5.7,.7,.5); stone(6.75,1.7,.30); whoosh(8.0,1.1,.45); torch(8.4,9.1,.10); wind(8.6,8.5,.10)
    for q in np.arange(9.2,12.6,.56): step(q,.22)
    riser(17.35,.95,.16); hit(18.3,1.15); torch(24.1,8.4,.10); whoosh(24.0,.6,.35); wind(32.3,5.3,.13); latch(34.45,.55); hit(32.4,.35)
else:
    hit(0,.7); wind(0,6.6,.22)
    for q in(.35,1.1,1.9): whoosh(q,.75,.30,300,1500)
    torch(2.8,6.5,.16); whoosh(2.75,.6,.4); whoosh(6.15,.6,.4); hit(9.3,1.3); wind(9.8,4.4,.10); riser(11.4,1.0,.10); hit(12.45,.5); torch(14.1,6.0,.08); stone(20.0,1.0,.22); torch(20.1,3.9,.11); wind(20.3,4.0,.18)
    for q in np.arange(20.4,23.7,.40): step(q,.20)
    torch(23.8,7.0,.12); riser(24.0,1.2,.10); hit(25.35,.6)
ir=np.random.default_rng(1).normal(size=int(SR*1.9))*np.exp(-np.arange(int(SR*1.9))/SR*3.2); ir=lp(ir,3800); ir/=np.sqrt((ir**2).sum())
rev=lambda o,w:o*(1-w)+w*fftconvolve(o,ir)[:n]
M=rev(M,.35); X=rev(X,.22); x=np.arange(n)/SR; M*=np.minimum(1,x/.25)*np.clip((T-x)/1.6,0,1); X*=np.clip((T-x)/.5,0,1)
if W=='bru': M*=1-np.clip(1-np.abs(x-9.65)/.42,0,1)*.9
M/=np.abs(M).max(); X/=np.abs(X).max()
def save(f,a): 
    s=np.stack([a,np.roll(a,310)],1); w=wave.open(f,'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((s.clip(-1,1)*32767).astype(np.int16).tobytes()); w.close()
def rd(f):
    b=subprocess.run(['ffmpeg','-v','error','-i',f,'-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout; return np.frombuffer(b,np.float32).astype(float)
V=np.zeros(n)
for k,t0 in R.V.items():
    v=hp(rd(f'aud/{k}.wav'),70); r=np.sqrt((v[np.abs(v)>.02]**2).mean()); add(V,t0,v*.125/r)
V=V+.05*fftconvolve(V,ir)[:n]
# atenuar música y efectos bajo la voz
env=lp((np.abs(V)>.012).astype(float),2.2).clip(0,1); O=V*1.55+M*(.205 if W=="tun" else .18)*(1-.30*env)+X*.62*(1-.42*env)
rm=lambda a:20*np.log10(np.sqrt((a**2).mean())+1e-9); m_=env>.6; print('voz',round(rm((V*1.55)[m_]),1),'musica bajo voz',round(rm((M*(.205 if W=="tun" else .18)*(1-.30*env))[m_]),1),'efectos',round(rm((X*.62*(1-.42*env))[m_]),1),'relación música/voz',round((M*(.205 if W=="tun" else .18)*(1-.3*env))[m_].std()/(V*1.55)[m_].std(),2))
save('aud/mix_raw.wav',np.tanh(O*1.0)); ck=[(R.FOL+1.25,.5),((R.CUT[3]+.35+1.25) if W=='tun' else (R.CUT[4]+1.6+1.25),.16)]
subprocess.run(['ffmpeg','-y','-v','error','-i','aud/mix_raw.wav','-i','/home/claude/lib/click.wav','-filter_complex',f'[1]asplit[p][q];[p]adelay={int(ck[0][0]*1000)}:all=1,volume={ck[0][1]}[c];[q]adelay={int(ck[1][0]*1000)}:all=1,volume={ck[1][1]}[d];[0][c][d]amix=inputs=3:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=9,aresample=44100[o]','-map','[o]','aud/mix.wav'],check=True)
