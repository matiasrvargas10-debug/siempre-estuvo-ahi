import sys; sys.path.insert(0,'/home/claude/tools')
from tts import gen
for k,(st,sp) in enumerate([(0.30,0.93),(0.25,0.93)]):
    print(k,gen("Y tu calle, ¿está en negro, en rojo… o no sale?",f'aud/s6_{k}',st,0.6,sp))
