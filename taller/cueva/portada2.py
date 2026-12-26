import numpy as np, cv2, render as R, legend as LG, importlib.util as iu
from PIL import Image, ImageDraw
sp=iu.spec_from_file_location('op','open2.py'); O=iu.module_from_spec(sp); sp.loader.exec_module(O)
def fin(a,card,cr,foll=False):
    a=np.ascontiguousarray(a); c=R.card(card); R.over(a,c,56,1730-c.shape[0])
    if foll: R.follow(a,2.1)
    c=R.credit(cr); R.over(a,c,1080-c.shape[1]-32,1920-66); return a
PN=R.PL+' · Efecto de noche'; AN='Animación: Siempre estuvo ahí'
P=O.opening(1,(.485,.44,.70),.60,fire=1,moon=(690,560)); im=Image.fromarray(P).convert('RGBA'); ov=Image.new('RGBA',im.size,(0,0,0,0)); d=ImageDraw.Draw(ov)
L=[('Brujas,',R.OSC),('un castillo y un',R.OSC),('viaje a América',R.LAD)]; f=R.T(112); w=max(d.textlength(a,font=f) for a,_ in L)+92; y0=1190
d.rounded_rectangle((56,y0,56+w,y0+460),28,fill=R.CREMA+(238,)); d.rectangle((56,y0+26,68,y0+434),fill=R.LAD+(255,))
for i,(a,c) in enumerate(L): d.text((104,y0+22+i*134),a,font=f,fill=c+(255,))
im.alpha_composite(ov); a=np.array(im.convert('RGB')); c=R.credit(PN); R.over(a,c,1080-c.shape[1]-32,1920-66); Image.fromarray(a).save('cueva_brujas_portada.jpg',quality=93)
