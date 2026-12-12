import sys, glob, subprocess; sys.path.insert(0, '/home/claude/lib')
from common import *
FOLD = '/home/claude/reel07'
D, S, TOTAL = timeline(FOLD, gap=0.45, lead=0.35, tail=3.4)
E = [s + d for s, d in zip(S, D)]
I = {k: load_fit(f"{FOLD}/img/{k}.jpg") for k in ('calle', 'guirnaldas', 'farola', 'ayto_rojo', 'ayto_verde', 'fira', 'cartel', 'belen')}
V32 = sorted(glob.glob('/home/claude/nb/img/v32/*.jpg'))
GOLD = (255, 214, 150); T = TITLE; B = BODY
CR = "Mataró, diciembre 2026 · Foto: Siempre estuvo ahí"
# scene starts: at each voice segment (except question 2nd part), end card at E[-1]+0.4
SB = [0.0, S[1] - 0.3, S[2] - 0.3, S[3] - 0.3, S[4] - 0.3, S[5] - 0.3, S[6] - 0.3, S[7] - 0.3, E[7] + 0.6, TOTAL]
def bg(i, t):
    s, e = SB[i], SB[i + 1]; p = (t - s) / (e - s)
    if i == 0: return kenburns(load(V32[min(len(V32) - 1, int((t + 1.5) * 30))]), 0, 1.0, 1.0)
    if i == 1: return kenburns(I['calle'], p, 1.0, 1.12, 0.5, 0.35)
    if i == 2: return kenburns(I['guirnaldas'], p, 1.12, 1.0, 0.5, 0.3)
    if i == 3:
        a = kenburns(I['ayto_rojo'], p, 1.0, 1.08); b = kenburns(I['ayto_verde'], p, 1.0, 1.08)
        return Image.blend(a, b, ease((t - s - 1.2) / 1.0))
    if i == 4: return kenburns(I['farola'], p, 1.0, 1.15, 0.4, 0.55)
    if i == 5: return kenburns(I['fira'], p, 1.0, 1.12, 0.5, 0.45)
    if i == 7: return kenburns(I['belen'], p, 1.05, 1.18, 0.45, 0.45)
    if i == 6: return kenburns(I['cartel'], p, 1.0, 1.15, 0.55, 0.58)
    return kenburns(I['cartel'], p, 1.15, 1.25, 0.55, 0.58)
def texts(i, t):
    L = []
    def at(g, spec, y=1150):
        if t >= S[g] - 0.15:
            a = ease((t - S[g] + 0.15) / 0.5); L.append((a, [(y + k * int(sz * 1.2), s, f(sz), c) for k, (s, f, sz, c) in enumerate(spec)]))
    if i == 0: at(0, [("¿Sabías que la Navidad", T, 74, WHITE), ("ya llega a todos los", T, 74, WHITE), ("barrios de Mataró?", T, 86, GOLD)], 1080)
    if i == 1: at(1, [("En 2025 se empezaron", T, 70, WHITE), ("a colgar en pleno agosto", T, 80, GOLD)])
    if i == 2:
        if t >= S[2] - 0.15:
            n = int(1000 * ease((t - S[2]) / 1.6)); a = ease((t - S[2] + 0.15) / 0.5)
            L.append((a, [(1000, f"{n:,}".replace(',', '.'), T(190), GOLD), (1230, "puntos de luz", T(70), WHITE)]))
        if t >= S[2] + 1.7:
            L.append((ease((t - S[2] - 1.7) / 0.4), [(1340, "el doble que antes", B(56), WHITE)]))
    if i == 3: at(3, [("No son alquiladas:", T, 74, WHITE), ("se compraron", T, 96, GOLD)])
    if i == 4:
        at(4, [("27 de noviembre", T, 76, GOLD)], 300)
        at(4, [("Encendido de las luces", B, 50, WHITE)], 420)
        if t >= S[4] + 2.6:
            n = int(10000 * ease((t - S[4] - 2.6) / 1.6)); a = ease((t - S[4] - 2.6) / 0.4)
            L.append((a, [(1060, "+" + f"{n:,}".replace(',', '.'), T(150), GOLD), (1250, "personas en el encendido", B(52), WHITE)]))
    if i == 5:
        at(5, [("Fira de Nadal", T, 86, GOLD)], 1110)
        at(5, [("Plaça de Santa Anna", B, 54, WHITE), ("hasta el 23 de diciembre", B, 54, WHITE)], 1240)
    if i == 6:
        at(6, [("La ciudad ya está encendida.", T, 62, WHITE)], 400)
        if t >= S[6] + 1.9:
            L.append((ease((t - S[6] - 1.9) / 0.5), [(530, "Mañana, 8 de diciembre,", B(54), WHITE), (630, "le toca a tu casa", T(84), GOLD)]))
    if i == 7:
        at(7, [("¿Árbol…", T, 110, WHITE), ("o pessebre?", T, 110, GOLD)], 1000)
    return L
def scene(i, t):
    fr = warm(shade(bg(i, t), 0.45, 0.55), 0.1)
    if i == 8:
        fr = Image.blend(fr, Image.new("RGB", (W, H), (0, 0, 0)), 0.6)
        fr = caption(fr, [(520, "Siempre estuvo ahí", T(80), GOLD), (640, "Historias de Mataró", B(48), WHITE)])
        return credit_txt(follow_button(fr, SB[8] + 0.3, t), CR)
    k = max(0.0, min(1.0, (SB[8] - 0.1 - t) / 0.4)) if i == 7 else 1.0
    for a, spec in texts(i, t): fr = caption(fr, spec, a * k)
    return credit_txt(fr, CR)
def frame(t):
    i = max(j for j in range(len(SB) - 1) if t >= SB[j])
    fr = scene(i, t)
    if i > 0 and t - SB[i] < 0.4: fr = Image.blend(scene(i - 1, SB[i] - 0.001), fr, ease((t - SB[i]) / 0.4))
    return fr
if __name__ == "__main__":
    if sys.argv[1:2] == ['stills']:
        for tt in map(float, sys.argv[2:]): frame(tt).save(f"{FOLD}/still_{tt:05.1f}.jpg", quality=80)
        print([round(x, 1) for x in SB]); sys.exit()
    subprocess.run(['python3', '/home/claude/reel24/piano.py', str(TOTAL), f'{FOLD}/aud/music.wav'], check=True)
    encode(frame, TOTAL, f"{FOLD}/video.mp4")
    mix(FOLD, S, TOTAL, 'luces_navidad_mataro.mp4', click_t=SB[8] + 0.3 + 1.3, music_vol=0.2)
