from render import *
C=cam(1010,560,900); a=smp('sat',C); b=smp('13',C); a=cv2.convertScaleAbs(a,alpha=1.08)
x=W*.5+(H*.5-yy)*.16; m=np.clip((xx-x)*60+127,0,255).astype(np.uint8); im=mix(a,b,m)
cv2.line(im,(int(W*.5+H*.08),0),(int(W*.5-H*.08),H),(255,248,235),10,cv2.LINE_AA)
o=Image.fromarray(im).convert("RGBA");ov=Image.new("RGBA",(W,H),(0,0,0,0));d=ImageDraw.Draw(ov)
d.rounded_rectangle((90,1150,990,1530),30,fill=CREMA+(242,));d.rectangle((90,1180,102,1500),fill=LAD+(255,))
for s,y in (("¿QUÉ HABÍA",1182),("ANTES?",1332)): f=T(122); d.text((W/2+6-d.textlength(s,font=f)/2,y),s,font=f,fill=LAD+(255,))
for s,cx in (("HOY",290),("1813",800)):
    f=T(84);w=d.textlength(s,font=f);d.rounded_rectangle((cx-w/2-34,330,cx+w/2+34,456),22,fill=(42,30,23,225));d.text((cx-w/2,336),s,font=f,fill=CREMA+(255,))
o.alpha_composite(ov);o.convert("RGB").save('mapas_prueba_portada.jpg',quality=93)
