import json,sys,os,subprocess,urllib.request
K=open('/home/claude/.eleven_key').read().strip()
G=json.load(open(os.environ.get('GJ','t1b.json')))
def tts(text,out,q=False):
    st=0.30 if q else 0.45
    body=json.dumps({"text":text,"model_id":"eleven_multilingual_v2","language_code":"es",
      "voice_settings":{"stability":st,"similarity_boost":0.8,"style":0.4,"speed":0.85}}).encode()
    r=urllib.request.Request("https://api.elevenlabs.io/v1/text-to-speech/MtGjP5XEFLx8KT5Rib9j?output_format=mp3_44100_128",data=body,headers={"xi-api-key":K,"Content-Type":"application/json"})
    open(out+'.raw.mp3','wb').write(urllib.request.urlopen(r,timeout=120).read())
    f=2**(-1.5/12)
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',out+'.raw.mp3','-af',f'asetrate=44100*{f},aresample=44100,atempo={1/f}',out+'.wav'],check=True)
temas=sys.argv[1:] or list(G)
for k in temas:
    os.makedirs(f't{k}',exist_ok=True)
    for i,s in enumerate(G[k]):
        o=f't{k}/s{i+1:02d}'
        if os.path.exists(o+'.wav'): continue
        tts(s,o,'¿' in s); print(o,flush=True)
