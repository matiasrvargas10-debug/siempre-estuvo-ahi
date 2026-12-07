import sys; sys.path.insert(0, '/home/claude/lib')
from common import *
FOLD = '/home/claude/reel28'
D, ST, TOTAL = timeline(FOLD)
I = {k: load_fit(f"{FOLD}/img/{k}.jpg") for k in ('i1', 'i2', 'i3', 'i5', 'i6', 'i7', 'i8', 'costa', 'cami', 'sjosep')}
CR = {'i1': "Basílica de Santa Maria · Foto: Martinge636 · CC BY-SA 4.0", 'i2': "Torre Llauder · Foto: Friviere · CC BY 3.0",
      'i3': "Torre Llauder · Foto: Friviere · CC BY 3.0", 'i5': "Torre Llauder · Foto: Friviere · CC BY 3.0",
      'i6': "Termas de Iluro, pl. de Can Xammar · Foto: Enric · CC BY-SA 4.0", 'i8': "Mosaico de Iluro · Foto: Albert Aymà", 'i7': "Can Serra · Foto: Martinge636 · CC BY-SA 4.0",
      'costa': "Costa del Maresme · Foto: Maria Rosa Ferré · CC BY-SA 2.0", 'cami': "Camí del Mig, Cabrera de Mar · Foto: Pere López Brosa · CC BY-SA 4.0",
      'sjosep': "Carrer de Sant Josep, Mataró · Foto: Enric · CC BY-SA 4.0"}
B0 = [0.0] + [s - 0.2 for s in ST[1:]] + [ST[-1] + D[-1] + 0.4, TOTAL]
T = TITLE; B = BODY

def photo(k, t, s, e, **z):
    p = (t - s) / max(0.1, e - s)
    return shade(kenburns(I[k], p, **z), 0.35, 0.35)

def maresme(t0, t):
    fr = crema_bg(); d = ImageDraw.Draw(fr)
    text_c(d, 220, "El centro del Maresme", TITLE(70), LADRILLO)
    # coast: diagonal from bottom-left to top-right; sea below-right
    d.polygon([(0, 1650), (W, 650), (W, H), (0, H)], fill=(150, 190, 210))
    d.text((W - 200, 1350), "Mar", font=BODY(48), fill=WHITE)
    pts = [("Baetulo", "Badalona", 0.12, False), ("Iluro", "Mataró", 0.5, True), ("Blanda", "Blanes", 0.88, False)]
    for j, (n, today, u, big) in enumerate(pts):
        p = ease((t - t0 - 0.2 - j * 0.4) / 0.4)
        if p <= 0: continue
        x = u * W; y = 1650 - u * 1000 - 40
        r = (34 if big else 20) * p
        d.ellipse((x - r, y - r, x + r, y + r), fill=LADRILLO if big else OSCURO)
        f = TITLE(80 if big else 50); lx = min(max(x - d.textlength(n, font=f) / 2, 30), W - 30 - d.textlength(n, font=f))
        d.text((lx, y - (150 if big else 110)), n, font=f, fill=LADRILLO if big else OSCURO)
        f2 = BODY(38 if big else 32); lx2 = min(max(x - d.textlength(today, font=f2) / 2, 30), W - 30 - d.textlength(today, font=f2))
        d.text((lx2, y - (60 if big else 55)), today, font=f2, fill=OSCURO)
    d.text((40, H - 120), "Esquema, no a escala", font=BODY(30), fill=(120, 100, 80))
    return fr

STOPS = ["Vía Augusta", "Camí del Mig", "carrer Biada", "carrer de Sant Josep", "Iluro"]
def route(t0, t):
    fr = crema_bg(); d = ImageDraw.Draw(fr)
    text_c(d, 220, "Así entraba la Vía Augusta", TITLE(64), LADRILLO)
    x = 260; y0 = 450; step = 230
    for j, n in enumerate(STOPS):
        tj = t0 + 0.2 + j * 0.8
        if t < tj: continue
        p = ease((t - tj) / 0.4); y = y0 + j * step
        if j > 0:
            yy = y0 + (j - 1) * step
            for k in range(int(yy + 40), int(yy + 40 + (step - 80) * p), 36): d.line((x, k, x, k + 20), fill=LADRILLO, width=10)
        last = j == len(STOPS) - 1
        d.ellipse((x - 26, y - 26, x + 26, y + 26), fill=LADRILLO if (j == 0 or last) else OSCURO)
        d.text((x + 70, y - 45), n, font=TITLE(76 if last or j == 0 else 64), fill=LADRILLO if (j == 0 or last) else OSCURO)
    return fr

def scene(i, t):
    s, e = B0[i], B0[i + 1]; a = ease((t - s) / 0.4)
    if i == 0:
        fr = photo('i8', t, s, e, z0=1.0, z1=1.15)
        fr = box(fr, 200, [("Parte 2", T(64), LADRILLO), ("Mataró no empezó", T(72), OSCURO), ("en Mataró…", T(72), OSCURO)])
        if t > 2.6: fr = box(fr, 1330, [("pero debajo hay", B(54), OSCURO), ("otra ciudad", T(100), LADRILLO)], ease((t - 2.6) / 0.3))
        return fr, 'i8'
    if i == 1:
        fr = photo('i1', t, s, e, z0=1.0, z1=1.12, fy=0.4)
        fr = box(fr, 200, [("Iluro", T(120), LADRILLO), ("fundada hacia el 80-70 a. C.", B(50), OSCURO)], a)
        if t > s + 3.6: fr = box(fr, 1380, [("en el cerro donde hoy", B(50), OSCURO), ("está el casco antiguo", T(66), OSCURO)], ease((t - s - 3.6) / 0.3))
        return fr, 'i1'
    if i == 2:
        fr = photo('costa', t, s, e, z0=1.0, z1=1.12, fx=0.55, fy=0.6)
        fr = box(fr, 200, [("El centro", T(80), OSCURO), ("del Maresme", T(80), LADRILLO)], a)
        if t > s + 0.6:
            fr = box(fr, 1250, [("Baetulo · Badalona", B(46), OSCURO), ("Iluro · Mataró", T(70), LADRILLO), ("Blanda · Blanes", B(46), OSCURO)], ease((t - s - 0.6) / 0.3))
        return fr, 'costa'
    if i == 3:
        if t < s + 3.0:
            fr = photo('cami', t, s, s + 3.0, z0=1.0, z1=1.12, fx=0.5, fy=0.55)
            fr = box(fr, 200, [("La Vía Augusta", T(84), LADRILLO), ("la gran calzada romana", B(48), OSCURO)], a)
            if t > s + 1.2: fr = box(fr, 1380, [("hoy, el Camí del Mig", T(68), OSCURO)], ease((t - s - 1.2) / 0.3))
            return fr, 'cami'
        fr = photo('sjosep', t, s + 3.0, e, z0=1.0, z1=1.1, fx=0.5, fy=0.4)
        fr = box(fr, 1380, [("y la calle", B(50), OSCURO), ("de Sant Josep", T(80), LADRILLO)], ease((t - s - 3.0) / 0.3))
        return fr, 'sjosep'
    if i == 4:
        fr = photo('i1', t, s, e, z0=1.15, z1=1.3, fy=0.55)
        fr = box(fr, 200, [("Donde hoy está", B(52), OSCURO), ("Santa Maria", T(90), LADRILLO)], a)
        if t > s + 2.6: fr = box(fr, 1380, [("probablemente", B(50), OSCURO), ("estaba el foro", T(84), LADRILLO)], ease((t - s - 2.6) / 0.3))
        fr = box(fr, 1640, [("Plaça de Santa Maria", T(56), OSCURO)], a)
        return fr, 'i1'
    if i == 5:
        fr = photo('i6', t, s, e, z0=1.0, z1=1.12, fx=0.3)
        fr = box(fr, 200, [("Cada obra en el centro…", T(66), OSCURO)], a)
        if t > s + 3.4: fr = box(fr, 1250, [("Termas romanas", T(76), LADRILLO), ("Plaça de Can Xammar", T(60), OSCURO)], ease((t - s - 3.4) / 0.3))
        return fr, 'i6'
    if i == 6:
        fr = photo('i7', t, s, e, z0=1.0, z1=1.1)
        fr = box(fr, 200, [("Museu de Mataró", B(54), OSCURO), ("Can Serra", T(96), LADRILLO)], a)
        fr = box(fr, 1400, [("El Carreró, 17", T(70), OSCURO)], a)
        return fr, 'i7'
    if i == 7:
        q = (t - s) / (e - s); k = 'i2' if q < 0.4 else ('i3' if q < 0.7 else 'i5')
        fr = photo(k, t, s, e, z0=1.0, z1=1.15)
        fr = box(fr, 200, [("Villa romana", B(54), OSCURO), ("Torre Llauder", T(96), LADRILLO)], a)
        fr = box(fr, 1380, [("Av. Lluís Companys", T(66), OSCURO)], a)
        if t > s + 4.6: fr = box(fr, 1600, [("mosaicos y termas", B(54), OSCURO)], ease((t - s - 4.6) / 0.3))
        return fr, k
    if i == 8:
        fr = photo('i8', t, s, e, z0=1.15, z1=1.35)
        fr = box(fr, 220, [("Caminas por Iluro", T(80), OSCURO), ("todos los días", B(54), OSCURO)], a)
        if t > s + 2.0: fr = box(fr, 1380, [("bajo tus pies", T(100), LADRILLO)], ease((t - s - 2.0) / 0.3))
        return fr, 'i8'
    if i == 9:
        fr = photo('i1', t, s, e, z0=1.1, z1=1.16)
        fr = box(fr, 240, [("¿Sabías que vivías", T(74), OSCURO), ("encima de una", T(74), OSCURO), ("ciudad romana?", T(84), LADRILLO)], a)
        fr = box(fr, 1420, [("Sí o no", HEAVY(72), OSCURO)], a)
        return fr, 'i1'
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
    mix(FOLD, ST, TOTAL, 'iluro_parte2_v3.mp4', click_t=B0[-2] + 1.35)
