import json, os, re, sys, wave, subprocess, unicodedata, difflib
import numpy as np, parselmouth
from tts import gen
from faster_whisper import WhisperModel
M = WhisperModel('large-v3-turbo', device='cpu', compute_type='int8')
def wh(path, lang='es'):
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',path,'-ar','16000','-ac','1','/tmp/w.wav'])
    w=wave.open('/tmp/w.wav'); a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
    s,_=M.transcribe(a,language=lang,beam_size=5); return ' '.join(x.text for x in s).strip()
def norm(s):
    s=re.sub(r'<[^>]+>','',s); s=unicodedata.normalize('NFD',s.lower()); s=''.join(ch for ch in s if unicodedata.category(ch)!='Mn')
    return re.sub(r'[^a-z0-9 ]',' ',s).split()
NUM={'12':'doce','8':'ocho','6':'seis','23':'veintitres'}
def j(x): return ''.join(NUM.get(w,w) for w in norm(x))
def sim(a,b): return difflib.SequenceMatcher(None,j(a),j(b)).ratio()
def voz(t): return t.replace('…',' <break time="0.6s"/> ').replace('  ',' ').strip()
def rise(p):
    s=parselmouth.Sound(p); pi=s.to_pitch_ac(pitch_floor=70,pitch_ceiling=260); f=pi.selected_array['frequency']; t=pi.xs(); v=f>0; f,t=f[v],t[v]; d=t[-1]
    return 12*np.log2(np.median(f[t>d*0.8])/np.median(f[(t>d*0.2)&(t<d*0.6)]))
SP=0.75
def run(tema, lines, alt=None):
    os.makedirs(f'out/{tema}',exist_ok=True); res=[]; chars=0
    for i,txt in enumerate(lines):
        base=f'out/{tema}/s{i+1:02d}'; q=txt.strip().startswith('¿')
        forms=(alt or {}).get(i,[txt])
        best=None
        for fv in forms:
            vt=voz(fv)
            takes=3 if q else 2
            for k in range(takes):
                o=f'{base}_f{forms.index(fv)}_t{k}'
                d=gen(vt,o,0.30 if q else 0.45,0.6 if q else 0.4,SP); chars+=len(vt)
                w=wh(o+'.wav'); sc=sim(txt,w); r=rise(o+'.wav') if q else 0
                print(tema,i+1,'form',forms.index(fv),'take',k,round(d,2),'sim',round(sc,2),'rise',round(r,1),'|',w,flush=True)
                key=(sc>=0.85, r if q else sc)
                if best is None or key>best[0]: best=(key,o,d,w,fv)
                if not q and sc>=0.9: break
            if best[0][0] and len(forms)>1 and 'santes' in ' '.join(norm(best[3])): break
        if True:
            for ext in ('.wav','.mp3'): subprocess.run(['cp',best[1]+ext,base+ext])
        res.append({'n':i+1,'pantalla':txt,'voz':voz(best[4]),'archivo':f's{i+1:02d}.wav','dur':round(best[2],2),'whisper':best[3]})
    json.dump({'tema':tema,'ajustes':'Narrador siempre, speed 0.75, stability 0.45, style 0.4; preguntas stability 0.30 style 0.6 (mejor de 3 tomas por subida de tono); -1.5 semitonos; <break 0.6s> en cada …','pausa_entre_frases_s':1.0,'frases':res},open(f'out/{tema}/guiones_voz.json','w'),ensure_ascii=False,indent=1)
    print(tema,'chars',chars,flush=True)
