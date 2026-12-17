import json,subprocess,sys,os
K=open("/home/claude/.eleven_key").read().strip();V="MtGjP5XEFLx8KT5Rib9j"
f=2**(-1.5/12)
def gen(text,out,stab=0.45,style=0.4,speed=0.85):
    b=json.dumps({'text':text,'model_id':'eleven_multilingual_v2','language_code':'es','voice_settings':{'stability':stab,'similarity_boost':0.8,'style':style,'speed':speed}})
    subprocess.run(['curl','-s','-m','120','-X','POST',f'https://api.elevenlabs.io/v1/text-to-speech/{V}?output_format=mp3_44100_128','-H',f'xi-api-key: {K}','-H','Content-Type: application/json','-d',b,'-o',out+'.mp3'],check=True)
    subprocess.run(['ffmpeg','-y','-v','error','-i',out+'.mp3','-af',f'asetrate=44100*{f},aresample=44100,atempo={1/f},silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse',out+'.wav'],check=True)
    d=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',out+'.wav'],capture_output=True,text=True).stdout)
    return d
if __name__=='__main__':
    lines=json.load(open(sys.argv[1])); tot=0; res=[]
    for i,(t,s) in enumerate(lines):
        d=gen(t,f'aud/s{i}',s); tot+=len(t); res.append(d); print(i,round(d,2),t[:40],flush=True)
    json.dump(res,open('aud/durs.json','w')); print('chars',tot)
