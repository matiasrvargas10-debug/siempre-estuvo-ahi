import sys; sys.path.insert(0,'/home/claude/lib')
from common import *
FOLD='/home/claude/textil/fol'; TOTAL=3.0
img=load_fit('/home/claude/textil/img/obrera.jpg')
def frame(t):
    fr=shade(kenburns(img,t/TOTAL,z0=1.1,z1=1.16),0.4,0.4)
    fr=box(fr,300,[("Síguenos",TITLE(110),OSCURO),("para más historias",TITLE(70),LADRILLO),("de Mataró",TITLE(70),LADRILLO)])
    return credit_txt(follow_button(fr,0.0,t),"La Obrera Mataronense, 1882 · Dominio público")
music(FOLD,TOTAL,[[45,52,57,60,64]])
import shutil
# silent voice track
import numpy as np, wave
w=wave.open(f'{FOLD}/aud/s0.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(44100); w.writeframes(np.zeros(4410,np.int16).tobytes()); w.close()
encode(frame,TOTAL,f'{FOLD}/video.mp4')
mix(FOLD,[0.0],TOTAL,'fol.mp4',click_t=1.35,music_vol=0.18)
