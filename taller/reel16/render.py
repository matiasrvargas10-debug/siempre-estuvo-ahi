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

PATH = [(1090,170),(1110,300),(1140,450),(1150,560),(1145,640),(1110,720),(1080,790),(1050,860),(1010,940),(960,965),(900,985),(875,1050),(870,1180)]
def _plen(P):
    L=[0]
    for (x0,y0),(x1,y1) in zip(P,P[1:]): L.append(L[-1]+math.hypot(x1-x0,y1-y0))
    return L
PL = _plen(PATH)
def map_water(t, p, z=1.0, label=None):
    m = I['mapa1957']; iw, ih = m.size
    base = max(W/iw, H/ih); zz = base*z; cw, ch = W/zz, H/zz
    cx = 1010; cy = 680
    x0 = min(max(cx-cw/2,0),iw-cw); y0 = min(max(cy-ch/2,0),ih-ch)
    fr = m.crop((int(x0),int(y0),int(x0+cw),int(y0+ch))).resize((W,H), Image.LANCZOS)
    tf = lambda q: ((q[0]-x0)*W/cw, (q[1]-y0)*H/ch)
    tot = PL[-1]*max(0,min(1,p)); pts=[tf(PATH[0])]
    for j in range(1,len(PATH)):
        if PL[j] <= tot: pts.append(tf(PATH[j]))
        else:
            r=(tot-PL[j-1])/(PL[j]-PL[j-1]); q=(PATH[j-1][0]+(PATH[j][0]-PATH[j-1][0])*r, PATH[j-1][1]+(PATH[j][1]-PATH[j-1][1])*r)
            pts.append(tf(q)); break
    ov = Image.new('RGBA',(W,H),(0,0,0,0)); d = ImageDraw.Draw(ov)
    if len(pts) > 1:
        d.line(pts, fill=(40,110,200,150), width=44, joint='curve')
        d.line(pts, fill=(70,150,235,235), width=24, joint='curve')
        ph = (t*2.2) % 1.0
        for j in range(len(pts)-1):
            (ax,ay),(bx,by) = pts[j],pts[j+1]
            for k in range(3):
                u = (k+ph)/3; d.ellipse((ax+(bx-ax)*u-5, ay+(by-ay)*u-5, ax+(bx-ax)*u+5, ay+(by-ay)*u+5), fill=(220,240,255,220))
        hx,hy = pts[-1]; d.ellipse((hx-20,hy-20,hx+20,hy+20), fill=(70,150,235,255))
    d.text((40, H-125), "Recorrido aproximado", font=BODY(28), fill=(110,90,70,230))
    fr = fr.convert('RGBA'); fr.alpha_composite(ov); return fr.convert('RGB')

def scene(i, t):
    s, e = B0[i], B0[i + 1]; a = ease((t - s) / 0.4)
    if i == 0:
        fr = photo('r1', t, s, e, z0=1.0, z1=1.1)
        fr = box(fr, 280, [("¿Por qué La Riera", T(80), OSCURO), ("es curva y tan ancha?", T(80), LADRILLO)])
        return fr, 'r1'
    if i == 1:
        p = 0.45 * ease((t - s - 0.8) / max(0.1, e - s - 0.8))
        fr = map_water(t, p, z=1.0 + 0.05 * (t - s) / (e - s))
        fr = box(fr, 280, [("Por aquí bajaba un río:", B(50), OSCURO), ("la riera de Cirera", T(78), LADRILLO)], a)
        return fr, 'mapa1957'
    if i == 2:
        sw = s + 2.9
        if t < sw:
            p = 0.45 + 0.55 * ease((t - s) / 2.6)
            fr = map_water(t, p, z=1.05)
            fr = box(fr, 280, [("La Riera y la Rambla", T(72), LADRILLO)], a)
            return fr, 'mapa1957'
        fr = photo('r4', t, sw, e, z0=1.05, z1=1.15)
        fr = water(fr, t, level=0.95 - 0.35 * ease((t - sw) / 2.0), a=0.5)
        fr = box(fr, 1280, [("el agua entraba", B(52), OSCURO), ("en las casas", T(76), OSCURO)], ease((t - sw) / 0.3))
        return fr, 'r4'
    if i == 3:
        fr = photo('r7', t, s, e, z0=1.05, z1=1.15)
        fr = box(fr, 280, [("Y lo que hicieron para frenarla…", B(50), OSCURO), ("sigue escondido hoy", T(78), LADRILLO)], a)
        return fr, 'r7'
    if i == 4:
        if t < s + 4.6:
            fr = photo('preso', t, s, s + 4.6, z0=1.0, z1=1.1)
            fr = box(fr, 280, [("Más de 100 años", T(80), LADRILLO), ("buscando la solución", B(52), OSCURO)], a)
            if t > s + 2.8: fr = box(fr, 1280, [("Elies Rogent", T(80), LADRILLO), ("el de la Presó", B(52), OSCURO)], ease((t - s - 2.8) / 0.3))
            return fr, 'preso'
        fr = photo('puig', t, s + 4.6, e, z0=1.0, z1=1.08, fy=0.3)
        fr = box(fr, 1150, [("y también", B(52), OSCURO), ("Puig i Cadafalch", T(80), LADRILLO)], ease((t - s - 4.6) / 0.3))
        return fr, 'puig'
    if i == 5:
        fr = photo('antiguo', t, s, e, z0=1.0, z1=1.12, fx=0.5)
        fr = box(fr, 280, [("1916", T(120), LADRILLO), ("empiezan a cavar", B(52), OSCURO), ("el Desviament", T(78), OSCURO)], a)
        return fr, 'antiguo'
    if i == 6:
        k5 = 'r5' if t < s + (e - s) * 0.5 else 'ss2'
        fr = photo(k5, t, s, e, z0=1.0, z1=1.1, fx=0.4 if k5 == 'r5' else 0.55)
        fr = box(fr, 280, [("Sigue ahí, escondido", T(70), OSCURO), ("bajo la avenida de América", B(50), LADRILLO)], a)
        if t > s + 2.6: fr = box(fr, 1280, [("hasta la", B(48), OSCURO), ("riera de Sant Simó", T(66), LADRILLO)], ease((t - s - 2.6) / 0.3))
        return fr, k5
    if i == 7:
        fr = photo('r3', t, s, e, z0=1.0, z1=1.12, fy=0.45)
        fr = water(fr, t, level=0.82, a=0.28)
        fr = box(fr, 280, [("La próxima vez que", B(52), OSCURO), ("bajes por La Riera…", T(74), LADRILLO)], a)
        if t > s + 2.6: fr = box(fr, 1280, [("estás caminando", B(54), OSCURO), ("por un río", T(90), LADRILLO)], ease((t - s - 2.6) / 0.3))
        return fr, 'r3'
    if i == 8:
        fr = photo('r1', t, s, e, z0=1.15, z1=1.22)
        fr = box(fr, 280, [("¿Te tocó ver alguna", T(74), OSCURO), ("riada en Mataró?", T(80), LADRILLO)], ease((t - s - 0.4) / 0.4))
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
    mix(FOLD, ST, TOTAL, 'la_riera_era_un_rio_v5.mp4', click_t=B0[-2] + 1.35)
