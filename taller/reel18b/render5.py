import sys, math; sys.path.insert(0, '/home/claude/lib')
from common import *
FOLD = '/home/claude/reel18b'
D, ST, TOTAL = timeline(FOLD, gap=0.5)
I = {k: load_fit(f"{FOLD}/img/{k}.jpg") for k in ('antiguo', 'm5', 'antonet', 'mercat', 'obrera', 'm3', 'm6', 'm7', 'm8', 'usarmy', 'mapa1957')}
CR = {'m3': "Antigua estación de Mataró, c. 1900 · J. Thomas · Dominio público", 'm6': "Can Marfà · Foto: Pere López Brosa · CC BY-SA 4.0",
      'm7': "Rocafonda al fondo · Foto: Pere López Brosa · CC BY-SA 4.0", 'm8': "Estación de Mataró · Foto: Martinge636 · CC BY-SA 4.0",
      'obrera': "La Obrera Mataronense, 1882 · Autor desconocido · Dominio público", 'mercat': "Plaça del Mercat, 1925 · Josep Salvany · Dominio público",
      'antonet': "Cal Antonet, 1926-27 · Jordi Audet · Dominio público", 'antiguo': "Mataró, principios del s. XX · Postal Zerkowitz · Dominio público", 'm5': "Antigua fábrica Ymbern · Foto: Martinge636 · CC BY-SA 4.0",
      'maps': "Mapas: US Army 1943 (dom. público) · A. Otero 1957 (CC BY-SA 3.0)"}
B0 = [0.0] + [s - 0.2 for s in ST[1:]] + [ST[-1] + D[-1] + 0.4, TOTAL]
def photo(k, t, s, e, **z):
    p = (t - s) / max(0.1, e - s)
    return shade(kenburns(I[k], p, **z), 0.3, 0.3)
def lerp(a, b, u): return a + (b - a) * u
def fmt(n): return f"{int(n):,}".replace(',', '.')
SUR = ["García", "Martínez", "Sánchez", "López", "Rodríguez", "Fernández", "González", "Pérez", "Gómez", "Ruiz", "Martín", "Jiménez", "Moreno", "Muñoz", "Hernández", "Díaz", "Navarro", "Torres", "Álvarez", "Romero", "Molina", "Gutiérrez", "Serra", "Serrano", "Ramos", "Vila", "Ferrer", "Soler", "Puig", "Vidal"]
from functools import lru_cache
@lru_cache(maxsize=None)
def TW(sz): return font("SpecialElite.ttf", int(sz))
TOP, BOT = 300, 1450
def build_sheet():
    rows = []; y = TOP
    c1 = [int(lerp(84, 50, j / 14)) for j in range(15)]; tot1 = sum(int(z * 1.12) for z in c1)
    for j in range(15):
        sz = c1[j]; lh = int(sz * 1.12) * (BOT - TOP) // tot1; rows.append((SUR[j], sz, 175, y, lh)); y += lh
    lh2 = (BOT - TOP) // 15
    for j in range(15):
        rows.append((SUR[15 + j], int(lerp(48, 32, j / 14)), 665, TOP + j * lh2, lh2))
    rng = np.random.default_rng(7)
    base = np.zeros((H, W, 3), np.float32); base[:] = (233, 220, 192)
    noise = rng.normal(0, 9, (H // 4, W // 4)).astype(np.float32)
    noise = np.asarray(Image.fromarray(np.clip(noise + 128, 0, 255).astype(np.uint8)).resize((W, H), Image.BILINEAR), np.float32)[:, :, None] - 128
    base += noise
    yy, xx = np.mgrid[0:H, 0:W]; base *= (1 - 0.18 * (((xx - W / 2) / (W / 2)) ** 2))[:, :, None]
    for k in range(6):
        cx, cy, r = rng.integers(0, W), rng.integers(0, H), rng.integers(80, 220)
        m = np.exp(-(((xx - cx) ** 2 + (yy - cy) ** 2) / (2 * r * r)))[:, :, None]; base -= m * np.array([18, 26, 40])
    sheet = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(sheet)
    for y in range(TOP - 10, BOT + 60, lh2 // 2 if lh2 > 60 else lh2): d.line((0, y, W, y), fill=(160, 168, 182), width=2)
    d.line((150, 0, 150, H), fill=(181, 69, 47), width=3); d.line((158, 0, 158, H), fill=(181, 69, 47), width=2)
    d.line((640, TOP - 20, 640, BOT + 40), fill=(181, 69, 47, 120), width=2)
    return sheet, rows
SHEET, ROWS = build_sheet()
_r = np.random.default_rng(11)
START = [(float(_r.uniform(200, 880)), float(_r.uniform(420, 1400))) for _ in ROWS]
RED = (0, 4, 9, 22, 28)
def padron(r):
    fr = SHEET.copy(); d = ImageDraw.Draw(fr)
    t0, step, fly = 0.45, 0.105, 0.32
    for j, (n, sz, x, y, lh) in enumerate(ROWS):
        tj = t0 + j * step
        if r < tj: break
        u = ease((r - tj) / fly); c = LADRILLO if j in RED else (38, 30, 26)
        big = 140; f = TW(lerp(big, sz, u))
        tw = d.textlength(n, font=f)
        sx, sy = START[j]; sx = min(max(sx - tw / 2, 40), W - 40 - tw) if u < 1 else 0
        px = lerp(sx, x, u) if u < 1 else x; py = lerp(sy, y + lh - 6 - sz, u) if u < 1 else y + lh - 6 - sz
        d.text((px, py), n, font=f, fill=c)
    ab = 1 - ease((r - 0.3) / 0.3)
    if ab > 0: fr = box(fr, 300, [("Tu apellido", TITLE(80), OSCURO), ("cuenta de dónde vienes", BODY(48), LADRILLO)], ab)
    dv = ImageDraw.Draw(fr); t2 = "Apellidos más comunes del Maresme · Idescat 2025"; f2 = BODY(30)
    dv.text(((W - dv.textlength(t2, font=f2)) / 2, H - 340), t2, font=f2, fill=(60, 45, 35))
    return fr
def scene(i, t):
    s, e = B0[i], B0[i + 1]; a = ease((t - s) / 0.4); r = t - ST[i] if i < len(ST) else 0
    if i == 0:
        fr = photo('antonet', t, s, e, z0=1.0, z1=1.08, fx=0.62)
        return box(fr, 300, [("¿Qué te hace", TITLE(90), OSCURO), ("de Mataró?", TITLE(100), LADRILLO)]), 'antonet'
    if i == 1:
        fr = photo('antiguo', t, s, e, z0=1.0, z1=1.1, fx=0.5)
        return box(fr, 300, [("¿Nacer aquí…", TITLE(86), OSCURO), ("o quedarte?", TITLE(86), LADRILLO)], a), 'antiguo'
    if i == 2:
        q = (e - s) / 3
        if t < s + q: fr = photo('mercat', t, s, s + q, z0=1.0, z1=1.08, fx=0.5); k = 'mercat'
        elif t < s + 2 * q: fr = photo('antonet', t, s + q, s + 2 * q, z0=1.7, z1=1.85, fx=0.78, fy=0.82); k = 'antonet'
        else: fr = photo('mercat', t, s + 2 * q, e, z0=1.5, z1=1.6, fx=0.35, fy=0.6); k = 'mercat'
        return box(fr, 300, [("Pregúntale a tu madre…", TITLE(70), OSCURO), ("o a tu abuela,", TITLE(70), OSCURO), ("de dónde es", TITLE(80), LADRILLO)], a), k
    if i == 3:
        q = (e - s) / 3
        if t < s + q: fr = photo('obrera', t, s, s + q, z0=1.0, z1=1.08, fx=0.5); k = 'obrera'
        elif t < s + 2 * q: fr = photo('m5', t, s + q, s + 2 * q, z0=1.0, z1=1.08); k = 'm5'
        else: fr = photo('obrera', t, s + 2 * q, e, z0=1.6, z1=1.75, fx=0.3, fy=0.55); k = 'obrera'
        return box(fr, 300, [("Principios del siglo XX", TITLE(66), LADRILLO), ("de otras comarcas de Cataluña", BODY(46), OSCURO), ("a las fábricas", BODY(46), OSCURO)], a), k
    if i == 4:
        fr = photo('m3', t, s, e, z0=1.05, z1=1.15)
        return box(fr, 300, [("Pero lo más grande", TITLE(80), OSCURO), ("vino después…", TITLE(80), LADRILLO)], a), 'm3'
    if i == 5:
        v = ease((r - 1.6) / 3.6); u = v
        m1 = shade(kenburns(I['usarmy'], 0, z0=1.7, z1=1.7, fx=0.47, fy=0.52), 0.3, 0.3)
        m2 = shade(kenburns(I['mapa1957'], 0, z0=1.05, z1=1.05, fx=0.53, fy=0.55), 0.3, 0.3)
        fr = Image.blend(m1, m2, u); dd = ImageDraw.Draw(fr)
        dd.text((60, 1520), "Mapa " + ("1943" if u < 0.5 else "1957"), font=BODY(34), fill=(255, 255, 255), stroke_width=3, stroke_fill=(0, 0, 0))
        n = lerp(41000, 73000, v)
        fr = box(fr, 300, [("1960" if v < 0.5 else "1970", TITLE(72), LADRILLO), (fmt(round(n / 100) * 100), TITLE(150), OSCURO), ("habitantes", BODY(46), OSCURO), ("Fuente: Gran Enciclopèdia Catalana", BODY(30), OSCURO)], ease((r - 1.2) / 0.4))
        return fr, 'maps'
    if i == 6:
        h = s + (e - s) / 2
        fr = photo('m3', t, s, h, z0=1.15, z1=1.22) if t < h else photo('m3', t, h, e, z0=1.6, z1=1.7, fx=0.7, fy=0.6)
        fr = box(fr, 300, [("Llegaban de…", BODY(54), OSCURO)], a)
        for j, n in enumerate(["Murcia", "Andalucía", "Extremadura"]):
            tj = 0.5 + j * 1.15
            if r > tj: fr = box(fr, 900 + j * 170, [(n, TITLE(78), LADRILLO)], ease((r - tj) / 0.3))
        return fr, 'm3'
    if i == 7:
        h = s + (e - s) / 2
        fr = photo('m8', t, s, h, z0=1.0, z1=1.06) if t < h else photo('m8', t, h, e, z0=1.5, z1=1.58, fx=0.7, fy=0.45)
        return box(fr, 300, [("y empezaron a escucharse", BODY(52), OSCURO), ("acentos del sur", TITLE(84), LADRILLO)], a), 'm8'
    if i == 8:
        h = s + (e - s) / 2
        fr = photo('m7', t, s, h, z0=1.25, z1=1.32, fx=0.3, fy=0.2) if t < h else photo('m7', t, h, e, z0=1.5, z1=1.58, fx=0.75, fy=0.35)
        fr = box(fr, 300, [("Barrios enteros", TITLE(80), OSCURO), ("como Rocafonda", TITLE(80), LADRILLO)], a)
        return box(fr, 1250, [("años 60", TITLE(70), OSCURO)], ease((r - 1.8) / 0.3)), 'm7'
    if i == 9:
        return padron(max(0, t - ST[i] + 0.2)), None
    if i == 10:
        h = ST[i] + 1.9; h2 = h + (e - h) / 2; k = 'm6' if (t < h or t >= h2) else 'm5'
        fr = photo('m6', t, s, h, z0=1.0, z1=1.08) if t < h else (photo('m5', t, h, h2, z0=1.2, z1=1.28, fx=0.6) if t < h2 else photo('m6', t, h2, e, z0=1.6, z1=1.7, fx=0.4, fy=0.5))
        fr = box(fr, 300, [("Mataró es catalana…", TITLE(76), OSCURO)], 1 if t >= h else a)
        if r > 1.9: fr = box(fr, 1100, [("y lleva sangre andaluza,", TITLE(62), LADRILLO), ("murciana y extremeña", TITLE(62), LADRILLO)], ease((r - 1.9) / 0.3))
        return fr, k
    if i == 11:
        h = s + (e - s) / 2
        fr = photo('antonet', t, s, h, z0=1.7, z1=1.8, fx=0.78, fy=0.8) if t < h else photo('antonet', t, h, e, z0=1.1, z1=1.16, fx=0.62)
        fr = box(fr, 300, [("Entonces…", BODY(54), OSCURO), ("¿qué te hace", TITLE(90), OSCURO), ("de Mataró?", TITLE(100), LADRILLO)], a)
        return box(fr, 1250, [("Cuéntanos", HEAVY(66), OSCURO)], ease((r - 1.8) / 0.3)), 'antonet'
    fr = photo('m7', t, s, e, z0=1.1, z1=1.16)
    fr = box(fr, 300, [("Síguenos", TITLE(110), OSCURO), ("para más historias", TITLE(70), LADRILLO), ("que siempre estuvieron ahí", TITLE(64), LADRILLO)], a)
    return follow_button(fr, s, t), 'm7'
def frame(t):
    i = max(j for j in range(len(B0) - 1) if t >= B0[j])
    fr, k = scene(i, t)
    if i > 0 and t - B0[i] < 0.35:
        prev, _ = scene(i - 1, B0[i] - 0.001)
        fr = Image.blend(prev, fr, (t - B0[i]) / 0.35)
    return credit_txt(fr, CR.get(k))
if __name__ == "__main__":
    if sys.argv[1:2] == ['stills']:
        for tt in map(float, sys.argv[2:]): frame(tt).save(f"{FOLD}/still_{tt:05.1f}.jpg", quality=80)
        print([round(x, 2) for x in B0], TOTAL); sys.exit()
    music(FOLD, TOTAL, [[45, 52, 57, 60, 64], [41, 48, 53, 57, 60], [43, 50, 55, 59, 62], [40, 47, 52, 55, 59]])
    encode(frame, TOTAL, f"{FOLD}/video.mp4")
    mix(FOLD, ST, TOTAL, 'mataronenses_v7.mp4', click_t=B0[-2] + 1.35)
