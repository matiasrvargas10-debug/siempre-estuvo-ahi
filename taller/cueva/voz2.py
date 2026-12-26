import json,subprocess,sys
K=open("/home/claude/.eleven_key").read().strip();V="MtGjP5XEFLx8KT5Rib9j"
L=[("a","Brujas, un castillo y un viaje a América… en segundos."),("b","Esto es Burriac: un cerro frente al mar, en Cabrera de Mar."),("c","Al lado hay una cueva que fue un templo íbero."),("d","Hoy la llaman… la cueva de las brujas."),("e","Y hay una leyenda."),("f","Una barca. Un pescador dormido: Perót."),("g","Y unas brujas, que la vieron desde el cerro."),("h","Se subieron… y en un segundo, Perót despertó en América."),("i","Y volvió… con la prueba en la barca."),("j1","¿Conoces la leyenda?"),("j2","¿Conoces la leyenda?"),("k","Envíasela a ese amigo, a ver si la conoce. Y cuéntanosla en comentarios.")]
def gen(n,t,prev,nxt,stab=.42,style=.45,speed=.87):
    b={'text':t,'model_id':'eleven_multilingual_v2','language_code':'es','voice_settings':{'stability':stab,'similarity_boost':.8,'style':style,'speed':speed}}
    if prev:b['previous_text']=prev
    if nxt:b['next_text']=nxt
    subprocess.run(['curl','-s','-m','120','-X','POST',f'https://api.elevenlabs.io/v1/text-to-speech/{V}?output_format=mp3_44100_128','-H',f'xi-api-key: {K}','-H','Content-Type: application/json','-d',json.dumps(b),'-o',f'v2/{n}.mp3'],check=True)
    s=open(f'v2/{n}.mp3','rb').read(2000)
    if s[:1]==b'{': print(n,s); sys.exit(1)
    subprocess.run(['ffmpeg','-y','-v','error','-i',f'v2/{n}.mp3','-af','silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse','-ac','1','-ar','44100',f'v2/{n}.wav'],check=True)
if __name__=='__main__':
    print(sum(len(t) for _,t in L))
    for i,(n,t) in enumerate(L):
        q=n[0]=='j'
        if q: gen(n,t,None,None,.30,.6,.9)
        else: gen(n,t,' '.join(x for m,x in L[max(0,i-2):i] if m!='j1') or None,L[i+1][1] if i+1<len(L) and L[i+1][0]!='j1' else None)
