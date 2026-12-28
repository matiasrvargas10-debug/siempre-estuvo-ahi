# version lenta: estira la voz sin cambiar el tono, alarga pausas y re-sincroniza la imagen
import subprocess,sys,json,numpy as np
K=.90; S=[0.25,3.0,7.4,11.5,15.5,19.7,22.7,26.8,29.4]; OLD=34.6
dur=lambda f:float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout)
rb='rubberband' in subprocess.run(['ffmpeg','-v','error','-filters'],capture_output=True,text=True).stdout
D=[dur(f'aud/s{i}.wav') for i in range(9)]
import parselmouth
from parselmouth.praat import call
for i in range(9):  # PSOLA: el estirado que mejor conserva la voz
    x=parselmouth.Sound(f'aud/s{i}.wav'); m=call(x,'To Manipulation',.01,55,320); d=call('Create DurationTier','d',0,x.duration); call(d,'Add point',0,1/K); call([d,m],'Replace duration tier')
    y=call(m,'Get resynthesis (overlap-add)'); call(y,'Scale peak',.9); y.save(f'aud/L{i}.wav','WAV')
L=[dur(f'aud/L{i}.wav') for i in range(9)]
gap=[.60,.55,.60,.55,.60,.55,.50,.50]; N=[.25]
for i in range(8): N.append(N[-1]+L[i]+gap[i])
T=round(N[-1]+L[-1]+2.0,1); a=[0.];b=[0.]
for i in range(9): a+= [N[i],N[i]+L[i]]; b+=[S[i],min(S[i]+D[i],(S+[OLD])[i+1]-.02)]
a.append(T);b.append(OLD); assert all(np.diff(a)>0) and all(np.diff(b)>0),(a,b)
old=lambda t:float(np.interp(t,a,b)); new=lambda t:float(np.interp(t,b,a))
if __name__=='__main__':
    print('voz',[round(x,2) for x in N],'total',T)
    s=open('musica.py').read().replace('T=34.6','T=%.1f'%T).replace('bpm=96','bpm=80').replace('swell(1.05','swell(%.2f'%new(1.05)).replace('swell(13.2','swell(%.2f'%new(13.2)); exec(s,{})
    import render as R
    p=subprocess.Popen("ffmpeg -y -v error -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -c:v libx264 -preset veryfast -crf 20 -pix_fmt yuv420p video.mp4".split(),stdin=subprocess.PIPE)
    for n in range(int(T*30)): p.stdin.write(R.frame(old(n/30)).tobytes())
    p.stdin.close();p.wait()
    ck=new(R.FT0+1.35); m=open('mix.py').read()
    m=m.replace('S=[0.25,3.0,7.4,11.5,15.5,19.7,22.7,26.8,29.4]',f'S={N}').replace('T=34.6',f'T={T}').replace('ck=30.15+1.35',f'ck={ck}').replace('aud/s{k}.wav','aud/L{k}.wav'); exec(m,{})
