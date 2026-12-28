# mosaico satelite Esri World Imagery (sin rotulos)
import math,subprocess,os,sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
def xy(lat,lon,z):
    n=2**z; return (lon+180)/360*n,(1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n
def mos(lat0,lon0,lat1,lon1,z,out):
    x0,y0=xy(lat1,lon0,z);x1,y1=xy(lat0,lon1,z);X0,Y0,X1,Y1=map(int,(x0,y0,x1,y1));os.makedirs(f'img/t{z}',exist_ok=True)
    def g(a):
        x,y=a;f=f'img/t{z}/{y}_{x}.jpg'
        if not(os.path.exists(f) and os.path.getsize(f)>200): subprocess.run(['curl','-s','--retry','3','-m','40','-o',f,f'https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}'])
        return a,f
    im=Image.new('RGB',((X1-X0+1)*256,(Y1-Y0+1)*256));bad=0
    with ThreadPoolExecutor(8) as ex:
        for (x,y),f in ex.map(g,[(x,y) for x in range(X0,X1+1) for y in range(Y0,Y1+1)]):
            try: im.paste(Image.open(f),((x-X0)*256,(y-Y0)*256))
            except Exception: bad+=1
    im.save(out,quality=92);print(out,im.size,X0,Y0,'bad',bad)
mos(41.505,2.39,41.585,2.50,16,'img/sat16.jpg')
