import sys; sys.path.insert(0, '/home/claude/lib')
from common import *
FOLD = '/home/claude/reel16'
D, ST, TOTAL = timeline(FOLD, gap=0.35)
I = {k: load_fit(f"{FOLD}/img/{k}.jpg") for k in ('r1', 'r3', 'r4', 'r5', 'r7', 'preso', 'puig', 'mapa1957', 'antiguo', 'ss2')}
CR = {'r1': "La Riera, 98-100 · Foto: Enric · CC BY-SA 4.0", 'r3': "La Riera, 108 · Foto: Enric · CC BY-SA 4.0",
      'r4': "La Rambla, 40 · Foto: Enric · CC BY-SA 4.0", 'r5': "Riera de Sant Simó · Foto: Pere López Brosa · CC BY-SA 4.0",
      'r7': "La Riera, 85 · Foto: Enric · CC BY-SA 4.0", 'preso': "La Presó · Foto: Martinge636 · CC BY-SA 4.0", 'puig': "Monumento a Puig i Cadafalch · Foto: Joandrés · CC BY-SA 4.0",
      'mapa1957': "Mataró en 1957 · Mapa: Alex Otero · CC BY-SA 3.0", 'antiguo': "Mataró, principios del s. XX · Postal Zerkowitz · Dominio público",
      'ss2': "Riera de Sant Simó · Foto: Araceli Merino · CC BY-SA 3.0"}
B0 = [0.0] + [s - 0.2 for s in ST[1:]] + [ST[-1] + D[-1] + 0.4, TOTAL]
BLUE = (60, 120, 180)

def riera_pts(n=60):
    # curved band from top-center to bottom (sea), schematic
    pts = []
    for i in range(n + 1):
        u = i / n; y = 330 + u * 1150
        x = 540 + 150 * math.sin(u * 2.6 - 0.6) - 60 * u
        pts.append((x, y))
    return pts

def schematic(t0, t, mode):
    fr = crema_bg(); d = ImageDraw.Draw(fr)
    # straight grid streets
    for x in range(-200, W + 200, 150): d.line((x, 300, x + 60, 1500), fill=(214, 202, 184), width=10)
    for y in range(360, 1500, 140): d.line((0, y, W, y - 30), fill=(214, 202, 184), width=10)
    # sea
    d.rectangle((0, 1480, W, H), fill=(120, 170, 200))
    d.text((60, 1520), "Mar", font=BODY(44), fill=WHITE)
    pts = riera_pts(); p = ease((t - t0) / 2.0)
    k = max(2, int(len(pts) * p))
    if mode == 1:
        d.line(pts[:k], fill=LADRILLO, width=70, joint="curve")
        if p > 0.95:
            d.text((pts[25][0] + 60, pts[25][1] - 30), "La Riera", font=TITLE(64), fill=LADRILLO)
            d.text((pts[45][0] + 60, pts[45][1]), "curva y ancha", font=BODY(44), fill=OSCURO)
    else:
        d.line(pts, fill=(200, 160, 140), width=70, joint="curve")
        d.text((pts[45][0] + 60, pts[45][1]), "La Riera", font=TITLE(52), fill=LADRILLO)
        # cirera coming from the north
        d.line([(pts[0][0], 120), pts[0]], fill=BLUE, width=26)
        d.text((pts[0][0] + 30, 130), "Riera de Cirera", font=BODY(42), fill=BLUE)
        # canal to the east -> Sant Simó
        q = ease((t - t0 - 0.8) / 2.5)
        x0, y0 = pts[0][0], 300; x1 = x0 + (W - 40 - x0) * q
        for xx in range(int(x0), int(x1), 44): d.line((xx, y0, min(xx + 26, x1), y0), fill=BLUE, width=22)
        if q > 0.98:
            d.line((W - 60, 300, W - 60, 1480), fill=BLUE, width=26)
            d.text((W - 330, 360), "Riera de\nSant Simó", font=BODY(40), fill=BLUE, align="right", stroke_width=6, stroke_fill=CREMA)
            d.text((x0 + 40, 220), "Desviament", font=TITLE(58), fill=LADRILLO)
            d.text((x0 + 200, 320), "1.150 m", font=BODY(40), fill=BLUE)
    d.text((40, H - 120), "Esquema, no a escala", font=BODY(30), fill=(140, 120, 100))
    return fr

YEARS = [("1802", ""), ("1835", ""), ("1849", ""), ("1851", ""), ("1878", ""), ("1903", ""), ("1908", ""), ("1911", "también Puig i Cadafalch"), ("1912", "proyecto aprobado")]
def timeline_sc(t0, t):
    fr = crema_bg(); d = ImageDraw.Draw(fr)
    text_c(d, 200, "Proyectos para desviarla", TITLE(70), LADRILLO)
    span = (B0[4] - B0[3]) - 1.2
    for i, (y, lab) in enumerate(YEARS):
        ti = t0 + 0.3 + i * span / len(YEARS)
        if t < ti: continue
        a = ease((t - ti) / 0.3); yy = 380 + i * 125
        col = LADRILLO if lab else OSCURO
        d.text((300, yy), y, font=TITLE(80), fill=col + (int(255 * a),) if False else col)
        if lab: d.text((550, yy + 20), lab, font=BODY(48), fill=OSCURO)
        d.ellipse((230, yy + 35, 260, yy + 65), fill=col)
    return fr

def photo(k, t, s, e, **z):
    p = (t - s) / max(0.1, e - s)
    return shade(kenburns(I[k], p, **z), 0.35, 0.35)

def scene(i, t):
    s, e = B0[i], B0[i + 1]; a = ease((t - s) / 0.4)
    if i == 0:
        fr = photo('r1', t, s, e, z0=1.0, z1=1.14)
        fr = water(fr, t, level=1.0 - 0.45 * ease((t - 0.3) / 2.5), a=0.55)
        fr = box(fr, 220, [("Cuando llovía fuerte…", T(76), OSCURO)])
        if t > 1.6: fr = box(fr, 1300, [("La Riera", T(90), OSCURO), ("era un río", T(110), LADRILLO)], ease((t - 1.6) / 0.3))
        return fr, 'r1'
    if i == 1:
        p = ease((t - s) / max(0.1, e - s))
        fr = kenburns(I['mapa1957'], 0, z0=1.25, z1=1.25, fx=0.53, fy=0.02 + 0.6 * p)
        fr = box(fr, 300, [("Por aquí bajaba", B(52), OSCURO), ("la riera de Cirera", T(78), LADRILLO)], a)
        if t > s + 2.6: fr = box(fr, 1150, [("por eso La Riera", B(50), OSCURO), ("es curva y ancha", T(72), LADRILLO)], ease((t - s - 2.6) / 0.3))
        return fr, 'mapa1957'
    if i == 2:
        k = 'r7' if t < s + (e - s) * 0.5 else 'r4'
        fr = photo(k, t, s, e, z0=1.05, z1=1.15)
        fr = water(fr, t, level=0.95 - 0.35 * ease((t - s - 0.5) / 3.0), a=0.5)
        fr = box(fr, 200, [("La Riera y la Rambla", T(72), LADRILLO)], a)
        if t > s + 2.4: fr = box(fr, 1280, [("el agua entraba", B(52), OSCURO), ("en las casas", T(76), OSCURO)], ease((t - s - 2.4) / 0.3))
        return fr, k
    if i == 3:
        if t < s + 4.9:
            fr = photo('preso', t, s, s + 4.9, z0=1.0, z1=1.1)
            fr = box(fr, 200, [("Más de 100 años", T(80), LADRILLO), ("buscando la solución", B(52), OSCURO)], a)
            if t > s + 1.6: fr = box(fr, 1280, [("Elies Rogent", T(80), LADRILLO), ("el de la Presó", B(52), OSCURO)], ease((t - s - 1.6) / 0.3))
            return fr, 'preso'
        fr = photo('puig', t, s + 4.9, e, z0=1.0, z1=1.08, fy=0.3)
        fr = box(fr, 1150, [("y hasta", B(52), OSCURO), ("Puig i Cadafalch", T(80), LADRILLO)], ease((t - s - 3.9) / 0.3))
        return fr, 'puig'
    if i == 4:
        fr = photo('antiguo', t, s, e, z0=1.0, z1=1.12, fx=0.5)
        fr = box(fr, 260, [("1916", T(120), LADRILLO), ("empiezan a cavar", B(52), OSCURO), ("el Desviament", T(78), OSCURO)], a)
        return fr, 'antiguo'
    if i == 5:
        k5 = 'r5' if t < s + (e - s) * 0.5 else 'ss2'
        fr = photo(k5, t, s, e, z0=1.0, z1=1.1, fx=0.4 if k5 == 'r5' else 0.55)
        fr = box(fr, 200, [("Sigue ahí, escondido", T(70), OSCURO), ("bajo la avenida de América", B(50), LADRILLO)], a)
        if t > s + 2.6: fr = box(fr, 1280, [("hasta la", B(48), OSCURO), ("riera de Sant Simó", T(66), LADRILLO)], ease((t - s - 2.6) / 0.3))
        return fr, k5
    if i == 6:
        fr = photo('r3', t, s, e, z0=1.0, z1=1.12, fy=0.45)
        fr = water(fr, t, level=0.82, a=0.28)
        fr = box(fr, 220, [("La próxima vez que", B(52), OSCURO), ("bajes por La Riera…", T(74), LADRILLO)], a)
        if t > s + 2.6: fr = box(fr, 1280, [("estás caminando", B(54), OSCURO), ("por un río", T(90), LADRILLO)], ease((t - s - 2.6) / 0.3))
        return fr, 'r3'
    if i == 7:
        fr = photo('r1', t, s, e, z0=1.15, z1=1.22)
        a7 = ease((t - s - 0.4) / 0.4)
        fr = box(fr, 260, [("¿Te tocó ver alguna", T(74), OSCURO), ("riada en Mataró?", T(80), LADRILLO)], a7)
        fr = box(fr, 1300, [("Cuéntalo", HEAVY(72), OSCURO)], ease((t - s - 1.0) / 0.4))
        return fr, 'r1'
    fr = photo('r1', t, s, e, z0=1.22, z1=1.28)
    fr = box(fr, 300, [("Síguenos", T(110), OSCURO), ("para más historias", T(70), LADRILLO), ("de Mataró", T(70), LADRILLO)], a)
    return follow_button(fr, s, t), 'r1'

T = TITLE; B = BODY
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
    music(FOLD, TOTAL, [[45, 52, 57, 60, 64], [41, 48, 53, 57, 60], [43, 50, 55, 59, 62], [40, 47, 52, 55, 59]])
    encode(frame, TOTAL, f"{FOLD}/video.mp4")
    mix(FOLD, ST, TOTAL, 'la_riera_era_un_rio_v3.mp4', click_t=B0[-2] + 1.35)
