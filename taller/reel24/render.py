import sys; sys.path.insert(0, '/home/claude/lib')
from common import *
FOLD = '/home/claude/reel24'
D, ST, TOTAL = timeline(FOLD, gap=0.7, lead=0.6, tail=4.0)
I = {k: load_fit(f"{FOLD}/img/{k}.jpg") for k in ('n1', 'n2', 'n3', 'n4', 'n5')}
CR = {'n1': "Parc Central de Mataró · Foto: Pitxiquin · CC BY-SA 3.0", 'n2': "Port de Mataró · Foto: Isaac Farrè Rico · CC BY 3.0",
      'n3': "«Julaftonen», Carl Larsson (1904) · dominio público", 'n4': "Foto: National Cancer Institute · dominio público",
      'n5': "Foto: Miia Ranta · CC BY-SA 2.0"}
B0 = [0.0] + [s - 0.25 for s in ST[1:]] + [ST[-1] + D[-1] + 0.6, TOTAL]
T = TITLE; B = BODY
GOLD = (255, 214, 150)

def photo(k, t, s, e, kw=0.25, **z):
    p = (t - s) / max(0.1, e - s)
    return warm(shade(kenburns(I[k], p, **z), 0.45, 0.5), kw)

def sub(fr, lines, a, y=1300):
    return caption(fr, [(y + j * 0, l, f, c) for j, (l, f, c) in enumerate(lines)], a) if len(lines) == 1 else caption(fr, [(y + j * int(lines[0][1].size * 1.25), l, f, c) for j, (l, f, c) in enumerate(lines)], a)

def scene(i, t):
    s, e = B0[i], B0[i + 1]; a = ease((t - s) / 0.6)
    if i == 0:
        fr = bokeh(photo('n1', t, s, e, 0.3, z0=1.0, z1=1.1), t, 45, 1)
        fr = sub(fr, [("En Navidad, hay cosas", T(70), WHITE), ("que siempre", T(70), WHITE), ("estuvieron ahí", T(84), GOLD)], ease(t / 0.8), 1150)
        return fr, 'n1'
    if i == 1:
        fr = photo('n5', t, s, e, 0.15, z0=1.0, z1=1.12)
        return sub(fr, [("La mesa larga,", T(76), WHITE), ("aunque falten sillas", T(76), GOLD)], a, 1250), 'n5'
    if i == 2:
        fr = photo('n4', t, s, e, 0.25, z0=1.0, z1=1.08, fx=0.72)
        fr = sub(fr, [("El que llega tarde.", T(72), WHITE)], a, 1250)
        if t > s + 1.6: fr = sub(fr, [("El que cuenta la misma", T(64), WHITE), ("historia de cada año", T(64), GOLD)], ease((t - s - 1.6) / 0.5), 1400)
        return fr, 'n4'
    if i == 3:
        fr = photo('n4', t, s, e, 0.25, z0=1.08, z1=1.16, fx=0.28)
        return sub(fr, [("La receta de la abuela", T(72), WHITE), ("que nadie hace igual", T(72), GOLD)], a, 1250), 'n4'
    if i == 4:
        fr = bokeh(photo('n2', t, s, e, 0.2, z0=1.0, z1=1.1, fx=0.4), t, 30, 2, alpha=80)
        return sub(fr, [("Los que vinieron de lejos", T(68), WHITE), ("y trajeron sus costumbres", T(62), WHITE), ("a esta mesa", T(72), GOLD)], a, 1200), 'n2'
    if i == 5:
        fr = photo('n3', t, s, e, 0.1, z0=1.0, z1=1.1, fx=0.85, fy=0.45)
        fr = sub(fr, [("Y los que ya no están…", T(72), WHITE)], a, 1200)
        if t > s + 1.8: fr = sub(fr, [("pero siguen teniendo", T(68), WHITE), ("su sitio", T(84), GOLD)], ease((t - s - 1.8) / 0.5), 1330)
        return fr, 'n3'
    if i == 6:
        fr = photo('n5', t, s, e, 0.2, z0=1.15, z1=1.25, fx=0.4)
        fr = sub(fr, [("Esta noche, no mires el móvil.", T(60), WHITE)], a, 1250)
        if t > s + 1.6: fr = sub(fr, [("Mira alrededor.", T(88), GOLD)], ease((t - s - 1.6) / 0.5), 1380)
        return fr, 'n5'
    if i == 7:
        fr = photo('n4', t, s, e, 0.3, z0=1.0, z1=1.06)
        return sub(fr, [("Eso también", T(80), WHITE), ("siempre estuvo ahí", T(84), GOLD)], a, 1250), 'n4'
    if i == 8:
        fr = bokeh(photo('n4', t, s, e, 0.35, z0=1.06, z1=1.1), t, 40, 3, alpha=90)
        fr = sub(fr, [("Feliz Nochebuena,", T(90), WHITE), ("Mataró", T(110), GOLD)], a, 300)
        if t > s + 1.4: fr = sub(fr, [("¿Quién no puede", T(66), WHITE), ("faltar en tu mesa?", T(66), GOLD)], ease((t - s - 1.4) / 0.5), 1350)
        return fr, 'n4'
    # closing card
    fr = Image.new("RGB", (W, H), (20, 14, 10)); fr = bokeh(fr, t, 60, 4, alpha=120)
    fr = sub(fr, [("Feliz Nochebuena", T(96), GOLD)], a, 780)
    fr = sub(fr, [("Siempre estuvo ahí", B(52), WHITE)], a, 920)
    return fr, None

def frame(t):
    i = max(j for j in range(len(B0) - 1) if t >= B0[j])
    fr, k = scene(i, t)
    if i > 0 and t - B0[i] < 0.6:
        prev, _ = scene(i - 1, B0[i] - 0.001)
        fr = Image.blend(prev, fr, ease((t - B0[i]) / 0.6))
    if t > TOTAL - 1.0: fr = Image.blend(fr, Image.new("RGB", (W, H), (0, 0, 0)), (t - TOTAL + 1.0))
    return credit_txt(fr, CR.get(k))

if __name__ == "__main__":
    if sys.argv[1:2] == ['stills']:
        for tt in map(float, sys.argv[2:]): frame(tt).save(f"{FOLD}/still_{tt:05.1f}.jpg", quality=80)
        print(B0, TOTAL); sys.exit()
    music(FOLD, TOTAL, [[48, 55, 60, 64, 67], [45, 52, 57, 60, 64], [41, 48, 53, 57, 60], [43, 50, 55, 59, 62]], pulse=False, bright=True)
    encode(frame, TOTAL, f"{FOLD}/video.mp4")
    mix(FOLD, ST, TOTAL, 'nochebuena_siempre_estuvo_ahi.mp4', music_vol=0.2)
