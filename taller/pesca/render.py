import sys, math; sys.path.insert(0, '/home/claude/lib')
from common import *
FOLD = '/home/claude/pesca'
D, ST, TOTAL = timeline(FOLD, gap=0.45)
I = {k: load_fit(f"{FOLD}/img/{k}.jpg") for k in ('tapa', 'barre', 'cudons', 'doble6', 'castells', 'stamaria', 'varador')}
MAS = "Llibretes de Mariano Castellà · Museu Arxiu de Santa Maria · CC BY 4.0"
CR = {'tapa': MAS, 'barre': MAS, 'cudons': MAS, 'doble6': MAS, 'castells': MAS,
      'stamaria': "Santa Maria de Mataró · Foto: 1997 · CC BY-SA 2.5", 'varador': "Playa del Varador · Foto: Alberto-g-rovi · CC BY 3.0"}
B0 = [0.0] + [s - 0.2 for s in ST[1:]] + [ST[-1] + D[-1] + 0.4, TOTAL]
MAR = (11, 46, 46); AQUA = (127, 216, 201)

def kb_rect(img, z, fx, fy):
    iw, ih = img.size; base = max(W / iw, H / ih); zz = base * z; cw, ch = W / zz, H / zz
    x0 = min(max(fx * iw - cw / 2, 0), iw - cw); y0 = min(max(fy * ih - ch / 2, 0), ih - ch)
    return x0, y0, cw, ch
def kb(img, z, fx, fy):
    x0, y0, cw, ch = kb_rect(img, z, fx, fy)
    return img.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.LANCZOS), (x0, y0, W / cw)
def photo(k, t, s, e, **z):
    p = (t - s) / max(0.1, e - s)
    return shade(kenburns(I[k], p, **z), 0.3, 0.3)
def lerp(a, b, u): return a + (b - a) * u

# ---------- animation ----------
def boat_view(t, u, aligned):
    fr = Image.new('RGB', (W, H), MAR); d = ImageDraw.Draw(fr, 'RGBA')
    for y in range(0, 900, 6):
        c = int(lerp(30, 70, y / 900)); d.rectangle((0, y, W, y + 6), fill=(c, c + 40, c + 50))
    hz = 900
    d.polygon([(0, hz), (0, 800), (160, 760), (330, 700), (480, 690), (620, 720), (800, 680), (W, 740), (W, hz)], fill=(36, 70, 62))
    for x in range(30, W, 70): d.rectangle((x, hz - 40 - (x * 7) % 30, x + 46, hz), fill=(70, 96, 88))
    xb = lerp(540 - 70, 540, u); xf = lerp(540 + 300, 540, u)
    # back point: castle on hill
    d.rectangle((xb - 28, 610, xb + 28, 690), fill=(210, 200, 170)); d.polygon([(xb - 34, 612), (xb + 34, 612), (xb, 580)], fill=(210, 200, 170))
    # front point: bell tower
    d.rectangle((xf - 32, 640, xf + 32, hz), fill=(235, 225, 200)); d.polygon([(xf - 40, 642), (xf + 40, 642), (xf, 570)], fill=(181, 69, 47))
    for x in range(-40, W + 40, 90):
        yy = hz + 40 + (t * 40 + x) % 60; d.line((x, yy, x + 50, yy), fill=(127, 216, 201, 70), width=4)
    if aligned > 0:
        a = int(255 * aligned)
        for y in range(560, H, 40): d.line((540, y, 540, y + 22), fill=AQUA + (a,), width=8)
    d.polygon([(380, H), (540, 1560), (700, H)], fill=(120, 80, 50))
    d.polygon([(420, H), (540, 1610), (660, H)], fill=(150, 100, 64))
    return fr

PA = ((330, 300), (420, 540)); PB = ((900, 330), (770, 545))
def ext(P, L=1500):
    (x0, y0), (x1, y1) = P; dx, dy = x1 - x0, y1 - y0; n = math.hypot(dx, dy)
    return (x1 + dx / n * L, y1 + dy / n * L)
def inter(P, Q):
    (x1, y1), (x2, y2) = P; (x3, y3), (x4, y4) = Q
    den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    px = ((x1 * y2 - y1 * x2) * (x3 - x4) - (x1 - x2) * (x3 * y4 - y3 * x4)) / den
    py = ((x1 * y2 - y1 * x2) * (y3 - y4) - (y1 - y2) * (x3 * y4 - y3 * x4)) / den
    return px, py
X = inter(PA, PB)
def top_view(t, pa, pb, px, rock):
    fr = Image.new('RGB', (W, H), MAR); d = ImageDraw.Draw(fr, 'RGBA')
    coast = [(0, 0), (W, 0), (W, 560)] + [(x, 560 + 25 * math.sin(x / 90)) for x in range(W, -1, -20)]
    d.polygon(coast, fill=(44, 76, 66))
    for x in range(-40, W + 40, 120):
        for k in range(8):
            yy = 700 + k * 150 + (t * 30 + x) % 40; d.line((x, yy, x + 60, yy), fill=(127, 216, 201, 45), width=4)
    if rock > 0:
        rx, ry = X; d.ellipse((rx - 120, ry - 50, rx + 120, ry + 50), fill=(30, 30, 26, int(150 * rock)))
    for P, p in ((PA, pa), (PB, pb)):
        if p > 0:
            e = ext(P); s = P[0]
            end = (lerp(s[0], e[0], p), lerp(s[1], e[1], p))
            d.line((s, end), fill=AQUA + (230,), width=10)
        for q in P: d.ellipse((q[0] - 22, q[1] - 22, q[0] + 22, q[1] + 22), fill=(243, 235, 221))
    if px > 0:
        x, y = X; r = 50 * px; c = (181, 69, 47, int(255 * px))
        d.line((x - r, y - r, x + r, y + r), fill=c, width=18); d.line((x - r, y + r, x + r, y - r), fill=c, width=18)
    return fr

SM = [(2320, 800, 2481 - 1240 + 2320 - 2320, 0)]
def scene(i, t):
    s, e = B0[i], B0[i + 1]; a = ease((t - s) / 0.4); r = t - ST[i] if i < len(ST) else 0
    if i == 0:
        fr = photo('tapa', t, s, e, z0=1.0, z1=1.12, fx=0.5, fy=0.45)
        return box(fr, 300, [("Este cuaderno de Mataró", BODY(52), OSCURO), ("funcionaba", TITLE(86), OSCURO), ("como un GPS", TITLE(104), LADRILLO)]), 'tapa'
    if i == 1:
        fr = photo('barre', t, s, e, z0=1.05, z1=1.18, fx=0.5, fy=0.4)
        fr = box(fr, 300, [("Lo escribió a mano", BODY(50), OSCURO), ("Mariano Castellà Quellus", TITLE(66), LADRILLO), ("(1898-1942)", BODY(46), OSCURO)], a)
        if r > 2.4: fr = box(fr, 1250, [("Hoy lo guarda el", BODY(44), OSCURO), ("Museu Arxiu de Santa Maria", TITLE(56), OSCURO)], ease((r - 2.4) / 0.3))
        return fr, 'barre'
    if i == 2:
        fr = photo('cudons', t, s, e, z0=1.15, z1=1.35, fx=0.5, fy=0.3)
        return box(fr, 300, [("Pero lo más raro", TITLE(84), OSCURO), ("no es eso…", TITLE(84), LADRILLO)], a), 'cudons'
    if i == 3:
        u = ease((r - 2.4) / 0.8); v = ease((r - 3.6) / 0.8)
        fx = lerp(lerp(0.95, 0.75, u), 0.3, v); fy = lerp(lerp(0.75, 0.05, u), 0.45, v)
        fr = shade(kenburns(I['varador'], 0, z0=1.35, z1=1.35, fx=fx, fy=fy), 0.25, 0.25)
        if r > 1.4: fr = box(fr, 300, [("No miraba el agua", TITLE(70), OSCURO)], ease((r - 1.4) / 0.3))
        if r > 2.7: fr = box(fr, 470, [("No miraba el cielo", TITLE(70), OSCURO)], ease((r - 2.7) / 0.3))
        if r > 3.9: fr = box(fr, 1250, [("Miraba la tierra", TITLE(86), LADRILLO)], ease((r - 3.9) / 0.3))
        return fr, 'varador'
    if i == 4:
        if r < 4.1:
            u = ease(r / 3.4); al = ease((r - 3.4) / 0.4)
            fr = boat_view(t, u, al)
            fr = box(fr, 300, [("Dos puntos de la costa,", BODY(52), OSCURO), ("uno detrás del otro", TITLE(70), LADRILLO)], a)
            return fr, None
        fr = top_view(t, ease((r - 4.4) / 1.4), 0, 0, 0)
        fr = box(fr, 1250, [("una línea invisible", TITLE(76), LADRILLO)], ease((r - 4.8) / 0.3))
        return fr, None
    if i == 5:
        fr = top_view(t, 1, ease(r / 1.1), ease((r - 1.2) / 0.3), ease((r - 2.2) / 0.5))
        fr = box(fr, 1250, [("Otra línea más…", BODY(52), OSCURO), ("el cruce: la roca", TITLE(76), LADRILLO)], a)
        return fr, None
    if i == 6:
        p = (t - s) / (e - s)
        fr = shade(kenburns(I['doble6'], 0, z0=1.2, z1=1.2, fx=lerp(0.3, 0.7, p), fy=0.45), 0.3, 0.3)
        fr = box(fr, 300, [("Apuntó sus señas", BODY(52), OSCURO), ("1898 – 1942", TITLE(110), LADRILLO)], a)
        return fr, 'doble6'
    if i == 7:
        if r < 4.0:
            fr = photo('castells', t, s, ST[i] + 4.0, z0=1.0, z1=1.08, fx=0.5, fy=0.4)
            names = [("Premià", 0.9), ("el Masnou", 1.3), ("Vilassar", 1.7), ("Castell de Malgrat", 3.2)]
            for j, (n, tj) in enumerate(names):
                if r > tj: fr = box(fr, 300 + j * 150, [(n, TITLE(62), OSCURO if j < 3 else LADRILLO)], ease((r - tj) / 0.3))
            return fr, 'castells'
        if r < 5.8:
            u = ease((r - 4.0) / 0.6)
            bg = shade(kenburns(I['castells'], 0, z0=1.3, z1=1.3, fx=0.5, fy=0.47), 0.6, 0.6)
            bg = Image.blend(bg, Image.new('RGB', (W, H), (20, 16, 12)), 0.55)
            C = I['castells']; pieces = [((600, 760, 1241, 875), (1070, 790, 1241, 862)), ((0, 838, 640, 953), (40, 852, 220, 930))]
            dd = ImageDraw.Draw(bg, 'RGBA'); yy = 720
            for (cx0, cy0, cx1, cy1), (ax, ay, bx, by) in pieces:
                sc = 1000 / (cx1 - cx0) * lerp(0.92, 1.0, u); pw, ph = int((cx1 - cx0) * sc), int((cy1 - cy0) * sc)
                px = (W - pw) // 2; bg.paste(C.crop((cx0, cy0, cx1, cy1)).resize((pw, ph), Image.LANCZOS), (px, yy))
                dd = ImageDraw.Draw(bg, 'RGBA')
                if u > 0.9: dd.rounded_rectangle((px + (ax - cx0) * sc, yy + (ay - cy0) * sc, px + (bx - cx0) * sc, yy + (by - cy0) * sc), 16, outline=(181, 69, 47, 255), width=8)
                yy += ph + 24
            fr = box(bg, 300, [("algo que ves", BODY(52), OSCURO), ("todos los días…", TITLE(76), OSCURO)])
            fr = box(fr, 1250, [("«Sante Maria»", TITLE(70), LADRILLO)], ease((r - 4.6) / 0.3))
            return fr, 'castells'
        fr = photo('stamaria', t, ST[i] + 5.8, e, z0=1.0, z1=1.08, fx=0.45, fy=0.4)
        return box(fr, 300, [("Santa Maria", TITLE(110), LADRILLO)], ease((r - 5.8) / 0.3)), 'stamaria'
    if i == 8:
        fr = photo('stamaria', t, s, e, z0=1.08, z1=1.16, fx=0.45, fy=0.35)
        fr = box(fr, 300, [("¿Desde tu barrio", TITLE(80), OSCURO), ("se ve Santa Maria?", TITLE(80), LADRILLO)], a)
        if r > 2.2: fr = box(fr, 1250, [("Cuéntanos desde dónde", BODY(50), OSCURO)], ease((r - 2.2) / 0.3))
        return fr, 'stamaria'
    fr = photo('varador', t, s, e, z0=1.3, z1=1.36, fx=0.8, fy=0.4)
    fr = box(fr, 300, [("Síguenos", TITLE(110), OSCURO), ("para más historias", TITLE(70), LADRILLO), ("de Mataró", TITLE(70), LADRILLO)], a)
    return follow_button(fr, s, t), 'varador'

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
        print([round(x,2) for x in B0], TOTAL); sys.exit()
    music(FOLD, TOTAL, [[45, 52, 57, 60, 64], [41, 48, 53, 57, 60], [43, 50, 55, 59, 62], [40, 47, 52, 55, 59]])
    encode(frame, TOTAL, f"{FOLD}/video.mp4")
    mix(FOLD, ST, TOTAL, 'pesca_sin_gps.mp4', click_t=B0[-2] + 1.35)
