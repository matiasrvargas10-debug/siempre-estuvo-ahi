import json,subprocess,sys
sys.argv=[sys.argv[0]]+sys.argv[1:]
K=open("/home/claude/.eleven_key").read().strip();V="MtGjP5XEFLx8KT5Rib9j"
# id, texto, stability, style, speed, prev, next
L=[("1a","Seguro que conoces el castillo de Burriac.",.45,.4,.86,None,"Pero, ¿sabías lo de los túneles?"),
("1b","Pero… ¿sabías lo de los túneles?",.32,.55,.86,"Seguro que conoces el castillo de Burriac.",None),
("2a","El rey Juan se lo dio a un barón, Pere Joan.",.45,.4,.86,None,"Y cuentan que, debajo, hay un túnel secreto."),
("2b","Y cuentan que, debajo… hay un túnel secreto.",.40,.5,.82,"El rey Juan se lo dio a un barón.","¿Y adónde lleva?"),
("3","¿Y adónde lleva?",.30,.6,.84,None,None),
("4","A la cueva de las brujas.",.40,.55,.78,"¿Y adónde lleva?",None),
("5","Dice la leyenda que la magia oscura la hacían arriba… en el castillo.",.42,.5,.82,"A la cueva de las brujas.",None),
("6","Pero antes de ser de las brujas… la cueva era de una diosa.",.42,.5,.82,None,"Un templo íbero, sagrado."),
("7a","Un templo íbero, sagrado.",.45,.45,.80,"La cueva era de una diosa.","El templo de la fertilidad."),
("7b","El templo de la fertilidad.",.45,.45,.80,"Un templo íbero, sagrado.",None),
("8a","¿Tú la conoces?",.30,.6,.88,None,None),
("8b","Cuéntanosla. Y envíala a ese amigo al que le gustan las leyendas.",.45,.4,.88,"¿Tú la conoces?",None)]
def gen(n,t,st,sy,sp,pr,nx,out):
    b={'text':t,'model_id':'eleven_multilingual_v2','language_code':'es','voice_settings':{'stability':st,'similarity_boost':.8,'style':sy,'speed':sp}}
    if pr:b['previous_text']=pr
    if nx:b['next_text']=nx
    subprocess.run(['curl','-s','-m','120','-X','POST',f'https://api.elevenlabs.io/v1/text-to-speech/{V}?output_format=mp3_44100_128','-H',f'xi-api-key: {K}','-H','Content-Type: application/json','-d',json.dumps(b),'-o',f'v3/{out}.mp3'],check=True)
    if open(f'v3/{out}.mp3','rb').read(1)==b'{': print(open(f'v3/{out}.mp3').read()[:300]); sys.exit(1)
    f=2**(-1.5/12)
    subprocess.run(['ffmpeg','-y','-v','error','-i',f'v3/{out}.mp3','-af',f'asetrate=44100*{f},aresample=44100,atempo={1/f},silenceremove=start_periods=1:start_threshold=-42dB,areverse,silenceremove=start_periods=1:start_threshold=-42dB,areverse','-ac','1','-ar','44100',f'v3/{out}.wav'],check=True)
if __name__=='__main__':
    ids=sys.argv[1:]; tot=0
    for l in L:
        if ids and l[0] not in ids: continue
        n=1
        import os
        while os.path.exists(f'v3/{l[0]}_{n}.wav'): n+=1
        gen(*l,f'{l[0]}_{n}'); tot+=len(l[1])
    print('créditos',tot)
