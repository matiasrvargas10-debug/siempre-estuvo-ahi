import sys; sys.path.insert(0,'/home/claude/lib')
from common import *
F='/home/claude/preso_p'; TOTAL=3.5
img=load_fit(f'{F}/img/b.jpg')
def frame(t):
    fr=shade(kenburns(img,t/TOTAL,z0=1.05,z1=1.18,fx=0.45,fy=0.5),0.35,0.3)
    fr=box(fr,300,[("Un guardia,",TITLE(86),OSCURO),("todas las celdas.",TITLE(80),OSCURO),("Sin moverse.",TITLE(96),LADRILLO)])
    return credit_txt(fr,"La Presó desde La Riera · Foto: Enric · CC BY-SA 4.0")
music(F,TOTAL,[[45,52,57,60,64],[41,48,53,57,60]])
encode(frame,TOTAL,f'{F}/video.mp4')
mix(F,[0.3],TOTAL,'hook.mp4',music_vol=0.18)
