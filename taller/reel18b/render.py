import sys; sys.path.insert(0, '/home/claude/lib')
from common import *
FOLD = '/home/claude/reel18b'
KEEP = [0, 2, 3, 4, 5, 7, 8]
D, ST, TOTAL = timeline(FOLD)
I = {k: load_fit(f"{FOLD}/img/{k}.jpg") for k in ('m1', 'm2', 'm3', 'm5', 'm6', 'm7', 'm8')}
CR = {'m1': "Burriac · Foto: Pere López Brosa · CC BY-SA 4.0", 'm2': "Mosaico de Iluro · Foto: Albert Aymà",
      'm3': "Antigua estación de Mataró, c. 1900 · J. Thomas · dominio público", 'm5': "Antigua fábrica Ymbern · Foto: Martinge636 · CC BY-SA 4.0",
      'm6': "Can Marfà · Foto: Pere López Brosa · CC BY-SA 4.0", 'm7': "Rocafonda al fondo · Foto: Pere López Brosa · CC BY-SA 4.0",
      'm8': "Estación de Mataró · Foto: Martinge636 · CC BY-SA 4.0"}
B0 = [0.0] + [s - 0.2 for s in ST[1:]] + [ST[-1] + D[-1] + 0.4, TOTAL]
T = TITLE; B = BODY

def photo(k, t, s, e, **z):
    p = (t - s) / max(0.1, e - s)
    return shade(kenburns(I[k], p, **z), 0.35, 0.35)

POP = [("1955", 34287), ("1960", 41128), ("1970", 73129), ("1975", 91587), ("1979", 100099)]
def chart(t0, t):
    fr = crema_bg(); d = ImageDraw.Draw(fr)
    text_c(d, 220, "Habitantes de Mataró", TITLE(76), LADRILLO)
    base = 1450; maxh = 900; bw = 150; gap = 40; x0 = (W - (5 * bw + 4 * gap)) / 2
    for i, (y, v) in enumerate(POP):
        ti = t0 + 0.2 + i * 0.9; p = ease((t - ti) / 0.8)
        if p <= 0: continue
        h = maxh * v / 100099 * p; x = x0 + i * (bw + gap)
        hl = y in ("1960", "1970")
        col = LADRILLO if hl else (190, 160, 140)
        d.rounded_rectangle((x, base - h, x + bw, base), 14, fill=col)
        lab = f"{int(v * p):,}".replace(",", ".")
        f = BODY(36); w_ = d.textlength(lab, font=f)
        d.text((x + (bw - w_) / 2, base - h - 50), lab, font=f, fill=OSCURO)
        f2 = TITLE(48); w2 = d.textlength(y, font=f2)
        d.text((x + (bw - w2) / 2, base + 20), y, font=f2, fill=OSCURO)
    if t > t0 + 5.5:
        a = ease((t - t0 - 5.5) / 0.3)
        fr = box(fr, 1620, [("Casi el doble en 10 años", T(64), LADRILLO)], a)
    d = ImageDraw.Draw(fr)
    d.text((40, H - 70), "Fuente: Gran Enciclopèdia Catalana", font=BODY(28), fill=(140, 120, 100))
    return fr

def person(d, cx, cy, s, col):
    d.ellipse((cx - 38 * s, cy - 150 * s, cx + 38 * s, cy - 74 * s), fill=col)
    d.rounded_rectangle((cx - 62 * s, cy - 62 * s, cx + 62 * s, cy + 110 * s), int(40 * s), fill=col)

def fifth(t0, t):
    fr = crema_bg(); d = ImageDraw.Draw(fr)
    text_c(d, 300, "Hoy, casi", BODY(60), OSCURO)
    text_c(d, 390, "1 de cada 5", TITLE(130), LADRILLO)
    for i in range(5):
        p = ease((t - t0 - 0.3 - i * 0.25) / 0.3)
        if p <= 0: continue
        col = LADRILLO if (i == 2 and t > t0 + 2.0) else (190, 170, 150)
        person(d, 140 + i * 200, 1050, 1.1 * p, col)
    if t > t0 + 2.0:
        fr = box(fr, 1330, [("mataronenses nació", B(56), OSCURO), ("fuera de España", T(80), LADRILLO)], ease((t - t0 - 2.0) / 0.3))
    d = ImageDraw.Draw(fr)
    d.text((40, H - 70), "Fuente: Ajuntament de Mataró, padrón 2022 (19,5 %)", font=BODY(28), fill=(140, 120, 100))
    return fr

def scene(i, t):
    s, e = B0[i], B0[i + 1]; a = ease((t - s) / 0.4); i = KEEP[i] if i < len(KEEP) else 99
    if i == 0:
        fr = photo('m7', t, s, e, z0=1.0, z1=1.12, fx=0.4, fy=0.35)
        fr = box(fr, 220, [("¿Tu familia", T(90), OSCURO), ("es de Mataró?", T(90), LADRILLO)])
        if t > 2.05: fr = box(fr, 1330, [("Lo más probable…", B(56), OSCURO), ("es que no", T(96), LADRILLO)], ease((t - 2.05) / 0.3))
        return fr, 'm7'
    if i == 1:
        if t < s + 3.2:
            fr = photo('m1', t, s, s + 3.2, z0=1.0, z1=1.1)
            fr = box(fr, 220, [("Hace más de 2.000 años", B(52), OSCURO), ("Burriac", T(100), LADRILLO)], a)
            return fr, 'm1'
        fr = photo('m2', t, s + 3.2, e, z0=1.0, z1=1.1)
        fr = box(fr, 220, [("Después, los romanos", B(52), OSCURO), ("Iluro", T(110), LADRILLO)], ease((t - s - 3.2) / 0.3))
        return fr, 'm2'
    if i == 2:
        k = 'm3' if t < s + 3.6 else 'm5'
        fr = photo(k, t, s, e, z0=1.0, z1=1.1, fx=0.45)
        fr = box(fr, 220, [("Principios del siglo XX", T(70), LADRILLO), ("familias de otras comarcas", B(50), OSCURO), ("de Cataluña", B(50), OSCURO)], a)
        if t > s + 3.6: fr = box(fr, 1400, [("a trabajar en las fábricas", T(62), OSCURO)], ease((t - s - 3.6) / 0.3))
        return fr, k
    if i == 3:
        fr = photo('m8', t, s, e, z0=1.0, z1=1.12)
        fr = box(fr, 220, [("Desde finales de los 40", T(72), OSCURO), ("llegan familias de…", B(52), OSCURO)], a)
        names = ["Murcia", "Andalucía", "Extremadura"]
        for j, n in enumerate(names):
            tj = s + 3.6 + j * 0.9
            if t > tj: fr = box(fr, 1150 + j * 190, [(n, T(78), LADRILLO)], ease((t - tj) / 0.3))
        return fr, 'm8'
    if i == 4: return chart(s, t), None
    if i == 5:
        fr = photo('m7', t, s, e, z0=1.25, z1=1.4, fx=0.3, fy=0.2)
        fr = box(fr, 220, [("Barrios enteros", T(80), OSCURO), ("como Rocafonda", T(80), LADRILLO)], a)
        fr = box(fr, 1400, [("años 60", T(70), OSCURO)], a)
        return fr, 'm7'
    if i == 6: return fifth(s, t), None
    if i == 7:
        fr = warm(photo('m6', t, s, e, z0=1.0, z1=1.1), 0.2)
        fr = box(fr, 300, [("Gente de mil sitios.", T(80), OSCURO), ("Todos mataronenses.", T(84), LADRILLO)], a)
        return fr, 'm6'
    if i == 8:
        fr = photo('m7', t, s, e, z0=1.1, z1=1.16)
        fr = box(fr, 260, [("¿Y tu familia?", T(96), OSCURO), ("¿De dónde vino?", T(90), LADRILLO)], a)
        fr = box(fr, 1420, [("Cuéntalo", HEAVY(72), OSCURO)], a)
        return fr, 'm7'
    fr = photo('m7', t, s, e, z0=1.16, z1=1.2)
    fr = box(fr, 300, [("Síguenos", T(110), OSCURO), ("para más historias", T(70), LADRILLO), ("de Mataró", T(70), LADRILLO)], a)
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
        print(B0, TOTAL); sys.exit()
    music(FOLD, TOTAL, [[45, 52, 57, 60, 64], [41, 48, 53, 57, 60], [48, 55, 60, 64, 67], [43, 50, 55, 59, 62]])
    encode(frame, TOTAL, f"{FOLD}/video.mp4")
    mix(FOLD, ST, TOTAL, 'mataronenses_v2.mp4', click_t=B0[-2] + 1.35)
