import sys, subprocess, json; sys.path.insert(0,'/home/claude/lib')
from common import *
F='/home/claude/iluro_p'
def dur(f): return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f]))
D=[dur(f'{F}/aud/s{i}.wav') for i in range(6)]
ST=[0.35]
for d in D[:-1]: ST.append(ST[-1]+d+0.45)
B=[0]+[s-0.2 for s in ST[1:]]
OLD=[(5.46,13.68),(13.68,19.34),(19.34,27.05),(27.05,34.9),(39.1,44.92)]
TOTAL=B[5]+(OLD[4][1]-OLD[4][0])
img=load_fit(f'{F}/img/canal.jpg')
def frame(t):
    fr=shade(kenburns(img,t/B[1],z0=1.0,z1=1.12,fx=0.5,fy=0.55),0.35,0.3)
    fr=box(fr,300,[("¿Qué hay debajo",TITLE(90),OSCURO),("de tus pies?",TITLE(100),LADRILLO)])
    return credit_txt(fr,"Canal romano de Iluro, pl. Can Xammar · Foto: Enric · CC BY-SA 4.0")
if sys.argv[1:2]==['still']: frame(1).save('/tmp/ih.jpg'); print(B,TOTAL); sys.exit()
encode(frame,B[1],f'{F}/hook.mp4')
parts=[]; fc=''; 
for k,(a,b) in enumerate(OLD):
    new=(B[k+2]-B[k+1]) if k<4 else (b-a)
    f=new/(b-a)
    fc+=f'[1:v]trim={a}:{b},setpts=(PTS-STARTPTS)*{f:.5f},fps=30,format=yuv420p,setsar=1[v{k}];'
fc+='[0:v]fps=30,format=yuv420p,setsar=1[h];[h][v0][v1][v2][v3][v4]concat=n=6:v=1:a=0[v]'
subprocess.run(['ffmpeg','-v','error','-y','-i',f'{F}/hook.mp4','-i',f'{F}/v4.mp4','-filter_complex',fc,'-map','[v]','-c:v','libx264','-preset','veryfast','-crf','20','-an',f'{F}/video.mp4'],check=True)
music(F,TOTAL,[[45,52,57,60,64],[41,48,53,57,60],[43,50,55,59,62],[40,47,52,55,59]])
mix(F,ST,TOTAL,'iluro_prueba.mp4',click_t=B[5]+3.95)
print(B,TOTAL)
