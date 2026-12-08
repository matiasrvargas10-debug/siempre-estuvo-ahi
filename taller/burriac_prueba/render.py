import sys, json, math, subprocess; sys.path.insert(0, '/home/claude/lib'); sys.path.insert(0, '/home/claude/burr')
from common import *
from PIL import ImageDraw, ImageFilter
import sat
F = '/home/claude/burr'
D, S, TOTAL = timeline(F, gap=0.45, lead=0.35, tail=3.2)
E = [s + d for s, d in zip(S, D)]
OSC = (42, 30, 23); LAD = (181, 69, 46)
T = TITLE; B = BODY
IM = {k: Image.open(f'{F}/img/{k}.jpg').convert('RGB') for k in ('lejos', 'cima2', 'sat', 'moneda1', 'moneda2', 'vista', 'mosaico', 'agell1')}
PLB = "Foto: Pere López Brosa · CC BY-SA 4.0"
CR = {'lejos': "Burriac desde Cabrera de Mar · " + PLB, 'cima2': "Castillo de Burriac · " + PLB, 'sat': "Imagen: Esri, Maxar, Earthstar Geographics",
      'moneda1': "Moneda de Ilturo · BnF · Dominio público", 'moneda2': "Moneda de Ilturo · BnF · Dominio público",
      'vista': "Vista desde Burriac · " + PLB, 'mosaico': "Mosaico de Iluro · Foto: Albert Aymà",
      'agell1': "Mataró desde Burriac · " + PLB}

def cam(img, cx, cy, h):
    """crop a 9:16 window of source-height h centered at (cx, cy) (pixels)"""
    w = h * W / H; cx = min(max(cx, w / 2), img.width - w / 2); cy = min(max(cy, h / 2), img.height - h / 2)
    return img.crop((int(cx - w / 2), int(cy - h / 2), int(cx + w / 2), int(cy + h / 2))).resize((W, H), Image.LANCZOS)
def lerp(a, b, k): return a + (b - a) * k
def coin(img, z, fy=0.5):
    bg = Image.new("RGB", (W, H), (28, 22, 18)); w = int(1000 * z); h = int(img.height * w / img.width)
    c = img.resize((w, h), Image.LANCZOS); x = (W - w) // 2; y = int(H * 0.5 - h * fy)
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).ellipse((int(w * 0.05), int(h * 0.05), int(w * 0.95), int(h * 0.95)), fill=255)
    m = m.filter(ImageFilter.GaussianBlur(3)); bg.paste(c, (x, y), m); return bg

SB = [0.0] + [S[i] - 0.25 for i in range(1, 8)] + [E[7] + 0.5, TOTAL]
def scene(i, t):
    s, e = SB[i], SB[i + 1]; p = (t - s) / (e - s); a = ease((t - s) / 0.4)
    if i == 0:
        L = IM['lejos']; k = ease(min(1, t / 3.3) ** 1.2)
        fr = cam(L, lerp(560, 330, k), lerp(720, 360, k), lerp(1440, 520, k))
        fr = box(fr, 300, [("La ves todos los días…", T(68), OSC)], ease((t - 0.1) / 0.35))
        if t > S[0] + 1.55: fr = box(fr, 1330, [("y no sabes", B(54), OSC), ("qué hay arriba", T(84), LAD)], ease((t - S[0] - 1.55) / 0.35))
        return fr, 'lejos'
    if i == 1:
        C = IM['cima2']; fr = cam(C, 900, lerp(1300, 1050, ease(p)), lerp(2500, 1900, ease(p)))
        fr = box(fr, 260, [("Burriac", T(110), LAD)], a)
        if t > S[1] + 1.4: fr = box(fr, 1330, [("castillo medieval", T(64), OSC), ("a unos 400 m", B(54), OSC)], ease((t - S[1] - 1.4) / 0.35))
        return fr, 'cima2'
    if i == 2:
        M = IM['sat']; cx, cy = sat.px(2.3881, 41.5366); fr = cam(M, cx, cy + 60, lerp(1900, 1500, ease(p)))
        h = lerp(1900, 1500, ease(p)); sc = H / h; w = h * W / H
        ox = min(max(cx, w / 2), M.width - w / 2) - w / 2; oy = min(max(cy + 60, h / 2), M.height - h / 2) - h / 2
        def scr(lon, lat): x, y = sat.px(lon, lat); return ((x - ox) * sc, (y - oy) * sc)
        ov = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(ov)
        for (lon, lat), lab, st in [((2.38717, 41.53752), "Castillo", 0.2), ((2.3893467, 41.5355731), "Poblado íbero", 1.3)]:
            q = ease((t - S[2] - st) / 0.4)
            if q <= 0: continue
            x, y = scr(lon, lat); r = 18 + (4 * math.sin(t * 6) if st > 1 else 0)
            d.ellipse((x - r - 7, y - r - 7, x + r + 7, y + r + 7), fill=(255, 255, 255, int(255 * q)))
            d.ellipse((x - r, y - r, x + r, y + r), fill=LAD + (int(255 * q),))
            f = T(46 if st > 1 else 40); tw = d.textlength(lab, font=f); lx = x + 40 if st > 1 else x - tw - 40
            d.rounded_rectangle((lx - 16, y - 34, lx + tw + 16, y + 30), radius=14, fill=(243, 235, 221, int(235 * q)))
            d.text((lx, y - 30), lab, font=f, fill=OSC + (int(255 * q),))
        fr = Image.alpha_composite(fr.convert("RGBA"), ov).convert("RGB")
        fr = box(fr, 260, [("En su ladera…", B(54), OSC), ("un poblado íbero", T(80), LAD)], a)
        return fr, 'sat'
    if i == 3:
        fr = coin(IM['moneda1'], lerp(0.95, 1.08, ease(p)))
        fr = box(fr, 260, [("Más de 500 años", T(80), LAD)], a)
        if t > S[3] + 2.2: fr = box(fr, 1380, [("con su propia lengua", T(62), OSC)], ease((t - S[3] - 2.2) / 0.35))
        return fr, 'moneda1'
    if i == 4:
        C = IM['moneda2']; k = ease(p)
        fr = coin(C, lerp(0.95, 1.9, k), lerp(0.5, 0.8, k))
        fr = box(fr, 260, [("Hicieron monedas", B(54), OSC), ("con su nombre", T(72), OSC)], a)
        if t > S[4] + 2.0: fr = box(fr, 1420, [("ILTURO", HEAVY(96), LAD)], ease((t - S[4] - 2.0) / 0.35))
        return fr, 'moneda2'
    if i == 5:
        V = IM['vista']; fr = cam(V, lerp(520, 640, ease(p)), 700, 1250)
        fr = box(fr, 260, [("Hace unos 2.100 años", T(72), LAD), ("se fue vaciando poco a poco", B(48), OSC), ("sin guerra", B(48), OSC)], a)
        return fr, 'vista'
    if i == 6:
        u = t - s
        if u < 2.7:
            M = IM['mosaico']; fr = cam(M, M.width / 2, M.height / 2, lerp(M.height, M.height * 0.8, u / 2.7))
            fr = box(fr, 260, [("Junto al mar", B(54), OSC), ("una ciudad romana", T(72), OSC)], a)
            if u > 1.5: fr = box(fr, 1380, [("Iluro", T(110), LAD)], ease((u - 1.5) / 0.35))
            return fr, 'mosaico'
        A = IM['agell1']; q = (u - 2.7) / (e - s - 2.7)
        fr = cam(A, A.width * 0.55, lerp(A.height * 0.3, A.height * 0.22, ease(q)), lerp(A.height * 0.75, A.height * 0.45, ease(q)))
        fr = box(fr, 1380, [("Hoy,", B(54), OSC), ("Mataró", T(120), LAD)], ease((u - 2.9) / 0.35))
        if u < 3.0: fr = Image.blend(scene_cache(6, s + 2.699), fr, (u - 2.7) / 0.3)
        return fr, 'agell1'
    if i == 7:
        L = IM['lejos']; fr = cam(L, lerp(360, 560, ease(p)), lerp(420, 720, ease(p)), lerp(700, 1440, ease(p)))
        fr = box(fr, 300, [("¿Desde dónde", T(84), OSC), ("lo ves tú?", T(100), LAD)], a)
        return fr, 'lejos'
    L = IM['lejos']; fr = cam(L, 560, 720, 1440)
    fr = Image.blend(fr, Image.new("RGB", (W, H)), 0.45)
    fr = box(fr, 300, [("Siempre estuvo ahí", T(80), LAD), ("Historias de Mataró", B(50), OSC)], a)
    return follow_button(fr, s + 0.2, t), 'lejos'
def scene_cache(i, t): return scene(i, t)[0]

def frame(t):
    i = max(j for j in range(len(SB) - 1) if t >= SB[j])
    fr, k = scene(i, t)
    q = (t - SB[i]) / 0.4
    if i > 0 and q < 1:
        dark = Image.new("RGB", (W, H))
        if q < 0.5: fr, k = scene(i - 1, SB[i] - 0.001); fr = Image.blend(fr, dark, q * 2 * 0.85)
        else: fr = Image.blend(fr, dark, (1 - (q - 0.5) * 2) * 0.85)
    if t > TOTAL - 0.4: fr = Image.blend(fr, Image.new("RGB", (W, H)), (t - TOTAL + 0.4) / 0.4)
    return credit_txt(fr, CR[k])

if __name__ == "__main__":
    if sys.argv[1:2] == ['stills']:
        for tt in map(float, sys.argv[2:]): frame(tt).save(f"{F}/still_{tt:05.1f}.jpg", quality=80)
        print([round(x, 1) for x in SB], round(TOTAL, 2)); sys.exit()
    music(F, TOTAL, [[45, 52, 57, 60, 64], [41, 48, 53, 57, 60], [43, 50, 55, 59, 62], [40, 47, 52, 55, 59]])
    encode(frame, TOTAL, f"{F}/video.mp4")
    mix(F, S, TOTAL, 'burriac_prueba_1.mp4', click_t=SB[8] + 0.2 + 1.35)
