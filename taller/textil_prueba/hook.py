import sys; sys.path.insert(0,'/home/claude/lib')
from common import *
FOLD='/home/claude/textil'; TOTAL=4.5
img=load_fit(f'{FOLD}/img/m6.jpg')
def frame(t):
    fr=shade(kenburns(img,t/TOTAL,z0=1.05,z1=1.18,fx=0.5,fy=0.45),0.35,0.35)
    fr=box(fr,300,[("En tu casa,",BODY(60),OSCURO),("¿quién trabajó",TITLE(88),OSCURO),("en el textil?",TITLE(96),LADRILLO)])
    return credit_txt(fr,"Can Marfà · Foto: Pere López Brosa · CC BY-SA 4.0")
if sys.argv[1:2]==['still']: frame(1.0).save('/tmp/hook.jpg'); sys.exit()
music(FOLD,TOTAL,[[45,52,57,60,64],[41,48,53,57,60]])
encode(frame,TOTAL,f'{FOLD}/video.mp4')
mix(FOLD,[0.25],TOTAL,'hook.mp4',music_vol=0.18)
