import sys, json; sys.path.insert(0, '/home/claude/lib')
from common import *
FOLD = '/home/claude/reel24'
VT = json.load(open(f"{FOLD}/aud/voice_times.json")); LEAD = 0.8
S = [x + LEAD for x in VT['starts']]; E = [x + LEAD for x in VT['ends']]
TOTAL = LEAD + VT['dur'] + 3.8
I = {k: load_fit(f"{FOLD}/img/{k}.jpg") for k in ('luces1', 'f1', 'n2', 'n3')}
CR = {'luces1': "Mataró, diciembre 2026 · Foto: Siempre estuvo ahí", 'f1': "Foto: Robertorubinos20 · CC BY-SA 4.0",
      'n2': "Port de Mataró · Foto: Isaac Farrè Rico · CC BY 3.0", 'n3': "«Julaftonen», Carl Larsson (1904) · dominio público"}
T = TITLE; B = BODY; GOLD = (255, 214, 150)
# scenes: (start_segment, image, zoom kwargs)
SCN = [(0, 'luces1', dict(z0=1.0, z1=1.12, fx=0.55, fy=0.35)), (1, 'f1', dict(z0=1.0, z1=1.1, fx=0.5, fy=0.4)),
       (2, 'luces1', dict(z0=1.35, z1=1.45, fx=0.62, fy=0.38)), (4, 'f1', dict(z0=1.3, z1=1.45, fx=0.55, fy=0.72)),
       (5, 'n2', dict(z0=1.0, z1=1.1, fx=0.4)), (6, 'n3', dict(z0=1.0, z1=1.12, fx=0.85, fy=0.45)),
       (8, 'f1', dict(z0=1.12, z1=1.2, fx=0.45, fy=0.5)), (10, 'luces1', dict(z0=1.5, z1=1.65, fx=0.6, fy=0.27)),
       (11, 'f1', dict(z0=1.0, z1=1.06, fx=0.5, fy=0.45))]
BND = [0.0] + [S[s] - 0.5 for s, _, _ in SCN[1:]] + [E[-1] + 1.0, TOTAL]
LINES = {0: [("En Navidad, hay cosas", 70, WHITE), ("que siempre", 70, WHITE), ("estuvieron ahí", 84, GOLD)],
         1: [("La mesa larga,", 76, WHITE), ("aunque falten sillas", 76, GOLD)],
         2: [("El que llega tarde.", 72, WHITE)], 3: [("El que cuenta la misma", 64, WHITE), ("historia de cada año", 64, GOLD)],
         4: [("La receta de la abuela", 70, WHITE), ("que nadie hace igual", 70, GOLD)],
         5: [("Los que vinieron de lejos", 66, WHITE), ("y trajeron sus costumbres", 60, WHITE), ("a esta mesa", 72, GOLD)],
         6: [("Y los que ya no están…", 72, WHITE)], 7: [("pero siguen teniendo", 66, WHITE), ("su sitio", 86, GOLD)],
         8: [("Esta noche, no mires el móvil.", 58, WHITE)], 9: [("Mira alrededor.", 90, GOLD)],
         10: [("Eso también", 80, WHITE), ("siempre estuvo ahí", 84, GOLD)],
         11: [("Feliz Nochebuena,", 92, WHITE), ("Mataró", 116, GOLD)], 12: [("¿Quién no puede", 66, WHITE), ("faltar en tu mesa?", 66, GOLD)]}
YPOS = {3: 1420, 7: 1380, 9: 1380, 11: 300, 12: 1350}
def photo(k, t, s, e, z): return warm(shade(kenburns(I[k], (t - s) / max(.1, e - s), **z), 0.45, 0.5), 0.22)
def scene(i, t):
    s, e = BND[i], BND[i + 1]
    if i >= len(SCN):
        fr = bokeh(Image.new("RGB", (W, H), (20, 14, 10)), t, 60, 4, alpha=120)
        a = ease((t - s) / 0.8)
        fr = caption(fr, [(780, "Feliz Nochebuena", T(96), GOLD), (920, "Siempre estuvo ahí", B(52), WHITE)], a)
        return fr, None
    seg0, k, z = SCN[i]; fr = photo(k, t, s, e, z)
    if k in ('luces1', 'f1') and i in (0, 7, 8): fr = bokeh(fr, t, 35, i + 1, alpha=85)
    last = SCN[i + 1][0] if i + 1 < len(SCN) else len(S)
    for g in range(seg0, last):
        if t < S[g] - 0.15: continue
        a = ease((t - S[g] + 0.15) / 0.6)
        y = YPOS.get(g, 1250)
        spec = [(y + j * int(LINES[g][0][1] * 1.25), l, T(sz), c) for j, (l, sz, c) in enumerate(LINES[g])]
        fr = caption(fr, spec, a)
    return fr, k
def frame(t):
    i = max(j for j in range(len(BND) - 1) if t >= BND[j])
    fr, k = scene(i, t)
    if i > 0 and t - BND[i] < 0.8: fr = Image.blend(scene(i - 1, BND[i] - 0.001)[0], fr, ease((t - BND[i]) / 0.8))
    if t > TOTAL - 1.2: fr = Image.blend(fr, Image.new("RGB", (W, H), (0, 0, 0)), min(1, (t - TOTAL + 1.2) / 1.2))
    return credit_txt(fr, CR.get(k))
if __name__ == "__main__":
    if sys.argv[1:2] == ['stills']:
        for tt in map(float, sys.argv[2:]): frame(tt).save(f"{FOLD}/still_{tt:05.1f}.jpg", quality=80)
        print([round(b, 1) for b in BND], TOTAL); sys.exit()
    subprocess.run(['python3', f'{FOLD}/piano.py', str(TOTAL), f'{FOLD}/aud/piano.wav'], check=True)
    encode(frame, TOTAL, f"{FOLD}/video2.mp4")
    fc = (f'[1]adelay={int(LEAD*1000)}|{int(LEAD*1000)},aformat=channel_layouts=stereo,volume=1.0[v];'
          f'[2]atrim=0:{TOTAL:.2f},volume=0.32[m];[m][v]sidechaincompress=threshold=0.05:ratio=3:attack=20:release=600[md];'
          f'[1]adelay={int(LEAD*1000)}|{int(LEAD*1000)},aformat=channel_layouts=stereo[v2];[v2][md]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[a]')
    subprocess.run(f'cd {FOLD} && ffmpeg -y -v error -i video2.mp4 -i aud/voice.wav -i aud/piano.wav -filter_complex "{fc}" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -t {TOTAL:.2f} nochebuena_v2.mp4', shell=True, check=True)
