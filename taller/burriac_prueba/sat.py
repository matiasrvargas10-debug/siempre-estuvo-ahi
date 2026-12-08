import math, os, subprocess, io
from PIL import Image
Z = 17
def tile(lon, lat, z=Z):
    n = 2 ** z; x = (lon + 180) / 360 * n
    y = (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n
    return x, y
LON0, LON1, LAT0, LAT1 = 2.3780, 2.4000, 41.5280, 41.5450
x0, y0 = tile(LON0, LAT1); x1, y1 = tile(LON1, LAT0)
tx0, ty0, tx1, ty1 = int(x0), int(y0), int(x1), int(y1)
if __name__ == "__main__":
    os.makedirs('tiles', exist_ok=True)
    big = Image.new('RGB', ((tx1 - tx0 + 1) * 256, (ty1 - ty0 + 1) * 256))
    for tx in range(tx0, tx1 + 1):
        for ty in range(ty0, ty1 + 1):
            p = f'tiles/{Z}_{tx}_{ty}.jpg'
            if not os.path.exists(p):
                subprocess.run(['curl', '-s', '-m', '30', '-o', p, f'https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{Z}/{ty}/{tx}'])
            big.paste(Image.open(p), ((tx - tx0) * 256, (ty - ty0) * 256))
    big.save('img/sat.jpg', quality=92); print(big.size, tx0, ty0)
def px(lon, lat):
    x, y = tile(lon, lat); return (x - tx0) * 256, (y - ty0) * 256
