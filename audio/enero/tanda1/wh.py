import sys,subprocess,numpy as np
from faster_whisper import WhisperModel
m=WhisperModel("large-v3-turbo",device="cpu",compute_type="int8",cpu_threads=2)
for f in sys.argv[1:]:
    a=np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i',f,'-ac','1','-ar','16000','-f','s16le','-'],capture_output=True).stdout,np.int16).astype(np.float32)/32768
    for lang in ("ca",):
        segs,_=m.transcribe(a,language=lang,beam_size=1)
        print(f,lang,"|"," ".join(s.text.strip() for s in segs),flush=True)
