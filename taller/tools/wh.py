import sys, wave, numpy as np, subprocess
from faster_whisper import WhisperModel
m = WhisperModel('large-v3-turbo', device='cpu', compute_type='int8')
for f in sys.argv[1:]:
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f,'-ar','16000','-ac','1','/tmp/w.wav'])
    w = wave.open('/tmp/w.wav'); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32)/32768
    for lang in ('ca','es'):
        s,_ = m.transcribe(a, language=lang, beam_size=5)
        print(f.split('/')[-1], lang, ' '.join(x.text for x in s))
