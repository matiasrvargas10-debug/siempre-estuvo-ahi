import sys; sys.path.insert(0, '/home/claude/lib'); sys.path.insert(0, '/home/claude/reel28v4')
from common import *
FOLD = '/home/claude/reel28v4'
D, ST, TOTAL = timeline(FOLD)
I = {k: load_fit(f"{FOLD}/img/{k}.jpg") for k in ('i1', 'i2', 'i3', 'i5', 'i6', 'i8', 'cami', 'sjosep')}
CR = {'i1': "Basílica de Santa Maria · Foto: Martinge636 · CC BY-SA 4.0", 'i2': "Torre Llauder · Foto: Friviere · CC BY 3.0",
      'i3': "Torre Llauder · Foto: Friviere · CC BY 3.0", 'i5': "Torre Llauder · Foto: Friviere · CC BY 3.0",
      'i6': "Termas de Iluro, pl. de Can Xammar · Foto: Enric · CC BY-SA 4.0", 'i8': "Mosaico de Iluro · Foto: Albert Aymà", 'i7': "Can Serra · Foto: Martinge636 · CC BY-SA 4.0",
      'costa': "Costa del Maresme · Foto: Maria Rosa Ferré · CC BY-SA 2.0", 'cami': "Camí del Mig, Cabrera de Mar · Foto: Pere López Brosa · CC BY-SA 4.0",
      'sjosep': "Carrer de Sant Josep, Mataró · Foto: Enric · CC BY-SA 4.0", 'sat': "Imagen: Esri, Maxar, Earthstar Geographics", 'grid': "Fotos: Martinge636, Pere López Brosa, Enric, Friviere"}
B0 = [0.0] + [s - 0.2 for s in ST[1:]] + [ST[-1] + D[-1] + 0.4, TOTAL]
T = TITLE; B = BODY

def photo(k, t, s, e, **z):
    p = (t - s) / max(0.1, e - s)
    return shade(kenburns(I[k], p, **z), 0.35, 0.35)

import math, sat
from PIL import ImageFilter
ANG = 63.4
_BIG = Image.open(f"{FOLD}/img/sat.jpg").convert("RGB")
ROT = _BIG.rotate(ANG, resample=Image.BICUBIC, expand=True)
_c = (_BIG.width / 2, _BIG.height / 2); _rc = (ROT.width / 2, ROT.height / 2)
def rp(lon, lat):
    x, y = sat.px(lon, lat); dx, dy = x - _c[0], y - _c[1]; th = math.radians(ANG)
    return (_rc[0] + dx * math.cos(th) + dy * math.sin(th), _rc[1] - dx * math.sin(th) + dy * math.cos(th))
ROUTE = [rp(*p) for p in [(2.421976,41.5327895),(2.4222762,41.5328667),(2.4250483,41.5340629),(2.4267575,41.5348389),(2.4290338,41.5361301),(2.4312918,41.5365223),(2.4332994,41.5369351),(2.4361878,41.5374836),(2.4394551,41.5380999),(2.442836,41.5392909),(2.4445714,41.5399917),(2.4463753,41.5409044)]]
SM = ROUTE[-1]; CM = rp(2.4255, 41.5343); SJ = rp(2.4437, 41.5396)
def cam(cx, cy, sc):
    w, h = W / sc, H / sc
    return ROT.crop((int(cx - w / 2), int(cy - h / 2), int(cx + w / 2), int(cy + h / 2))).resize((W, H), Image.BILINEAR)
def to_scr(p, cx, cy, sc): return ((p[0] - cx) * sc + W / 2, (p[1] - cy) * sc + H / 2)
def dot(d, p, r, col, a=1.0):
    d.ellipse((p[0] - r - 6, p[1] - r - 6, p[0] + r + 6, p[1] + r + 6), fill=(255, 255, 255, int(255 * a)))
    d.ellipse((p[0] - r, p[1] - r, p[0] + r, p[1] + r), fill=col + (int(255 * a),))
def label(d, p, txt, f, a=1.0, dx=40):
    w = d.textlength(txt, font=f); x = min(max(p[0] + dx, 30), W - 30 - w); y = p[1] - f.size * 0.6
    d.rounded_rectangle((x - 18, y - 10, x + w + 18, y + f.size * 1.25), radius=16, fill=(243, 235, 221, int(235 * a)))
    d.text((x, y), txt, font=f, fill=(42, 30, 23, int(255 * a)))
CENTER = ((ROUTE[0][0] + SM[0]) / 2, (ROUTE[0][1] + SM[1]) / 2 - 60)
RLEN = math.dist(ROUTE[0], SM); SC1 = 1000 / RLEN
def satscene(t, ta, tb):
    """ta: start of map (casco antiguo); tb: start of route line"""
    if t < tb:  # phase A: from SM close to whole route view
        k = ease((t - ta) / (tb - ta))
        cx = SM[0] * (1 - k) + CENTER[0] * k; cy = SM[1] * (1 - k) + CENTER[1] * k; sc = 0.95 * (1 - k) + SC1 * k
    else:
        cx, cy = CENTER; sc = SC1 * (1 + 0.04 * ease((t - tb) / 2.8))
    fr = cam(cx, cy, sc).convert("RGBA"); fr = Image.blend(fr, Image.new("RGBA", (W, H), (0, 0, 0, 255)), 0.15)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    if t >= tb:
        p = ease((t - tb - 0.2) / 2.0)
        pts = [to_scr(q, cx, cy, sc) for q in ROUTE]
        L = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]; tot = sum(L); lim = tot * p; acc = 0
        for i in range(len(pts) - 1):
            a0, a1 = pts[i], pts[i + 1]; seg = L[i]
            j = 0
            while j < seg and acc + j < lim:
                u = j / seg; x = a0[0] + (a1[0] - a0[0]) * u; y = a0[1] + (a1[1] - a0[1]) * u
                d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=(181, 69, 46, 255), outline=(255, 255, 255, 255), width=3)
                j += 34
            acc += seg
        dot(d, to_scr(CM, cx, cy, sc), 16, (181, 69, 46)); label(d, to_scr(CM, cx, cy, sc), "Camí del Mig", TITLE(48))
        if p > 0.75: label(d, to_scr(SJ, cx, cy, sc), "c. de Sant Josep", TITLE(44), ease((p - 0.75) / 0.2), dx=40)
    pulse = 1 + 0.15 * math.sin(t * 5)
    dot(d, to_scr(SM, cx, cy, sc), int(20 * pulse), (181, 69, 46))
    label(d, to_scr(SM, cx, cy, sc), "Santa Maria", TITLE(48), ease((t - ta) / 0.4), dx=-330)
    fr = Image.alpha_composite(fr, ov).convert("RGB")
    if t < tb:
        fr = box(fr, 220, [("en el cerro donde hoy", B(50), OSCURO), ("está el casco antiguo", T(66), LADRILLO)], ease((t - ta) / 0.4))
    else:
        fr = box(fr, 220, [("Así entraba", B(50), OSCURO), ("la Vía Augusta", T(80), LADRILLO)], ease((t - tb) / 0.4))
        fr = box(fr, 1560, [("trazado aproximado", B(36), OSCURO)], ease((t - tb) / 0.4))
    return fr

TA = ST[1] + 4.2
def grid(t, s0):
    fr = Image.new("RGB", (W, H), (243, 235, 221))
    items = [('i1', "Santa Maria"), ('cami', "Camí del Mig"), ('i6', "Termas de Can Xammar"), ('i2', "Torre Llauder")]
    cw, ch = 510, 520
    for j, (k, n) in enumerate(items):
        a = ease((t - s0 - 0.15 * j) / 0.35)
        if a <= 0: continue
        x = 20 + (j % 2) * (cw + 20); y = 500 + (j // 2) * (ch + 20)
        im = I[k]; r = max(cw / im.width, ch / im.height); im2 = im.resize((int(im.width * r) + 1, int(im.height * r) + 1))
        ox = (im2.width - cw) // 2; oy = (im2.height - ch) // 2; tile = im2.crop((ox, oy, ox + cw, oy + ch))
        fr.paste(Image.blend(Image.new("RGB", (cw, ch), (243, 235, 221)), tile, a), (x, y))
        d = ImageDraw.Draw(fr); f = TITLE(40); w = d.textlength(n, font=f)
        d.rounded_rectangle((x + 16, y + ch - 80, x + 16 + w + 32, y + ch - 20), radius=14, fill=(243, 235, 221))
        d.text((x + 32, y + ch - 76), n, font=f, fill=OSCURO)
    return fr
def scene(i, t):
    s, e = B0[i], B0[i + 1]; a = ease((t - s) / 0.4)
    if i == 0:
        fr = photo('i8', t, s, e, z0=1.0, z1=1.15)
        fr = box(fr, 200, [("Parte 2", T(64), LADRILLO), ("Mataró no empezó", T(72), OSCURO), ("en Mataró…", T(72), OSCURO)])
        if t > 2.6: fr = box(fr, 1330, [("pero debajo hay", B(54), OSCURO), ("otra ciudad", T(100), LADRILLO)], ease((t - 2.6) / 0.3))
        return fr, 'i8'
    if i == 1:
        if t >= TA:
            fr = satscene(t, TA, B0[2])
            if t - TA < 0.4: fr = Image.blend(photo('i1', TA, s, TA), fr, ease((t - TA) / 0.4))
            return fr, 'sat'
        fr = photo('i1', t, s, TA, z0=1.0, z1=1.12, fy=0.4)
        fr = box(fr, 200, [("Iluro", T(120), LADRILLO), ("fundada hacia el 80-70 a. C.", B(50), OSCURO)], a)
        return fr, 'i1'
    if i == 2:
        u = t - s
        if u < 2.9: return satscene(t, TA, s), 'sat'
        if u < 4.0:
            fr = photo('cami', t, s + 2.9, s + 4.0, z0=1.15, z1=1.0, fx=0.5, fy=0.55)
            fr = box(fr, 1380, [("hoy, el Camí del Mig", T(68), OSCURO)], ease((u - 2.9) / 0.3))
            if u < 3.2: fr = Image.blend(satscene(s + 2.9, TA, s), fr, ease((u - 2.9) / 0.3))
            return fr, 'cami'
        fr = photo('sjosep', t, s + 4.0, e, z0=1.12, z1=1.0, fx=0.5, fy=0.4)
        fr = box(fr, 1380, [("y la calle", B(50), OSCURO), ("de Sant Josep", T(80), LADRILLO)], ease((u - 4.0) / 0.3))
        if u < 4.3: fr = Image.blend(photo('cami', s + 4.0, s + 2.9, s + 4.0, z0=1.15, z1=1.0, fx=0.5, fy=0.55), fr, ease((u - 4.0) / 0.3))
        return fr, 'sjosep'
    if i == 3:
        fr = photo('i6', t, s, e, z0=1.0, z1=1.12, fx=0.3)
        fr = box(fr, 200, [("Cada obra en el centro…", T(66), OSCURO)], a)
        if t > s + 3.4: fr = box(fr, 1250, [("Termas romanas", T(76), LADRILLO), ("Plaça de Can Xammar", T(60), OSCURO)], ease((t - s - 3.4) / 0.3))
        return fr, 'i6'
    if i == 4:
        q = (t - s) / (e - s); k = 'i2' if q < 0.4 else ('i3' if q < 0.7 else 'i5')
        fr = photo(k, t, s, e, z0=1.0, z1=1.15)
        fr = box(fr, 200, [("Villa romana", B(54), OSCURO), ("Torre Llauder", T(96), LADRILLO)], a)
        fr = box(fr, 1380, [("Av. Lluís Companys", T(66), OSCURO)], a)
        if t > s + 4.6: fr = box(fr, 1600, [("mosaicos y termas", B(54), OSCURO)], ease((t - s - 4.6) / 0.3))
        return fr, k
    if i == 5:
        fr = photo('i8', t, s, e, z0=1.15, z1=1.35)
        fr = box(fr, 220, [("Caminas por Iluro", T(80), OSCURO), ("todos los días", B(54), OSCURO)], a)
        if t > s + 2.0: fr = box(fr, 1380, [("bajo tus pies", T(100), LADRILLO)], ease((t - s - 2.0) / 0.3))
        return fr, 'i8'
    if i == 6:
        fr = grid(t, s)
        fr = box(fr, 250, [("¿Cuál de estos lugares", T(70), OSCURO), ("ya conocías?", T(84), LADRILLO)], a)
        return fr, 'grid'
    fr = photo('i1', t, s, e, z0=1.16, z1=1.2)
    fr = box(fr, 300, [("Síguenos", T(110), OSCURO), ("para más historias", T(70), LADRILLO), ("de Mataró", T(70), LADRILLO)], a)
    return follow_button(fr, s, t), 'i1'

def frame(t):
    i = max(j for j in range(len(B0) - 1) if t >= B0[j])
    fr, k = scene(i, t)
    q = (t - B0[i]) / 0.4
    if i > 0 and q < 1:
        dark = Image.new("RGB", (W, H), (0, 0, 0))
        if q < 0.5:
            prev, k = scene(i - 1, B0[i] - 0.001)
            fr = Image.blend(prev, dark, q * 2 * 0.85)
        else:
            fr = Image.blend(fr, dark, (1 - (q - 0.5) * 2) * 0.85)
    return credit_txt(fr, CR.get(k))

if __name__ == "__main__":
    if sys.argv[1:2] == ['stills']:
        for tt in map(float, sys.argv[2:]): frame(tt).save(f"{FOLD}/still_{tt:05.1f}.jpg", quality=80)
        print(B0, TOTAL); sys.exit()
    music(FOLD, TOTAL, [[45, 52, 57, 60, 64], [43, 50, 55, 58, 62], [41, 48, 53, 57, 60], [40, 47, 52, 56, 59]])
    encode(frame, TOTAL, f"{FOLD}/video.mp4")
    mix(FOLD, ST, TOTAL, 'iluro_parte2_v4.mp4', click_t=B0[-2] + 1.35)
