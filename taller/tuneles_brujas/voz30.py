import sys,json,os
sys.path.insert(0,'tools')
from tts import gen
L={'tun':[("a0","Mataró es un queso gruyer."),("a1","Debajo hay ciento treinta y tres galerías ocultas."),("a2","Y puede que una esté debajo de tu casa."),("a3","Una está junto a la muralla."),("a4","Pensaron que era un túnel de escape."),("a5","En otras hay cruces grabadas en la pared."),("a6","Cuentan que bajo una plaza del centro hay una sala enorme."),("a7","La han buscado. Y no aparece."),("a8","¿Para qué las hicieron?"),("a9","Unos dicen pasadizos; otros, escondites."),("a10","Lo más probable es que guardaran la comida."),("a11","¿Y si la entrada está en tu casa?")],
'bru':[("b0","Burriac era el castillo de las brujas."),("b1","Cuenta la leyenda que lo eligieron para sus hechizos..."),("b2","y que bailaban junto a una cueva prohibida."),("b3","Pero en esa cueva, antes, mandaba otra: una diosa."),("b4","Hace más de dos mil años le llevaban perfumes, vasijas y cuernos de toro hechos de barro."),("b5","Y dicen que un túnel secreto une la cueva con el castillo."),("b6","¿Y si las brujas eran las guardianas de la diosa?")]}
only=sys.argv[1:]; tot=0
for d,ls in L.items():
    for k,t in ls:
        if only and k not in only: continue
        q=t.startswith('¿'); s=gen(t,f'{d}/aud/{k}',.30 if q else .45,.6 if q else .4,.88); tot+=len(t); print(k,round(s,2),t,flush=True)
print('CREDITOS',tot); open('creditos.log','a').write(f'{tot}\n')
