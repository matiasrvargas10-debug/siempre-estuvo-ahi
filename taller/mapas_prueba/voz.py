import sys,json; sys.path.insert(0,'/home/claude/tools')
from tts import gen
L=[("Donde hoy está tu casa, ¿qué había antes?",1),
("En mil ochocientos trece, la ciudad de Mataró cabía en esta mancha rosa.",0),
("Este otro mapa, de mil ochocientos setenta y ocho, esconde algo.",0),
("En negro, lo que ya existía. En rojo, lo que solo era un plan.",0),
("Puede que tu calle naciera así: dibujada en rojo, antes de existir.",0),
("Y barrios enteros ni salen: llegaron después.",0),
("Y tu calle, ¿está en negro, en rojo… o no sale?",1),
("Escribe tu calle y la buscamos en los mapas.",0),
("Con las más curiosas haremos otro reel. Síguenos para verlo.",0)]
print(sum(len(t) for t,_ in L))
for i,(t,q) in enumerate(L):
    d=gen(t,f'aud/s{i}',0.30 if q else 0.45,0.6 if q else 0.4,0.95 if q else 0.93); print(i,round(d,2),t,flush=True)
