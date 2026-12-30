import sys,importlib.util,cv2,numpy as np; sys.path.insert(0,'/home/claude'); from ov import *
def ld(w): s=importlib.util.spec_from_file_location(w,f'/home/claude/{w}/render.py'); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
Y=(255,214,120);B=(255,255,255)
R=ld('tun'); a=np.ascontiguousarray(R.S0(5.3,5.3,5.95)); t=big((('MATARÓ','T',196,Y),('ES UN','H',92,B),('QUESO','H',190,B),('GRUYER','H',176,B)),8); over(a,t,0,(H-t.shape[0])//2); putlegal(a,'Ubicaciones ilustrativas','Imagen: Esri, Maxar'); cv2.imwrite('/home/claude/mataro_queso_gruyer_portada.jpg',cv2.cvtColor(a,cv2.COLOR_RGB2BGR),[1,94])
R=ld('bru'); a=np.ascontiguousarray(R.S0(1.45,1.45,2.95)); t=big((('EL CASTILLO','T',138,Y),('DE LAS','H',92,B),('BRUJAS','H',214,B)),8); over(a,t,0,890); putlegal(a,'Según la leyenda','Foto: Alexhj · CC BY-SA 3.0 ES'); cv2.imwrite('/home/claude/burriac_brujas_portada.jpg',cv2.cvtColor(a,cv2.COLOR_RGB2BGR),[1,94])
