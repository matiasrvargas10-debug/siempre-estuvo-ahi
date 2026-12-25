import sys,time; sys.path.insert(0,'/home/claude/burriac_prueba')
from wm import get
T={'c1':"Vistes des de l'interior de la cova de les Encantades.jpg",'c2':"Entrades a la cova de les Encantades.jpg",'c3':"Boca inferior de la cova de les Encantades.jpg",'c4':"Boca superior de la cova de les Encantades.jpg",'c5':"Cova de les Encantades.jpg",'c6':"Alvèols d'erosió a la Cova de les Encantades.jpg",'m1':"Montcabrer - P1130781.jpg"}
for k,v in T.items():
    for w in (2560,1920,1280):
        r=get(v,w,f'/home/claude/cueva/img/{k}.jpg'); print(k,w,r); time.sleep(1)
        if r=='200': break
