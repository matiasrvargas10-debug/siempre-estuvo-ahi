import sys, json, glob, subprocess; sys.path.insert(0, '/home/claude/lib')
from common import *
FOLD = '/home/claude/nb'; AUD = '/home/claude/reel24/aud'
VT = json.load(open(f"{AUD}/voice_times.json")); LEAD = 0.8
S = [x + LEAD for x in VT['starts']]; E = [x + LEAD for x in VT['ends']]
TOTAL = LEAD + VT['dur'] + 3.8
img = lambda k: load_fit(f"{FOLD}/img/{k}.jpg")
I = {k: img(k) for k in ('mesas_b', 'calle_b', 'flores_b', 'belen_b', 'farola', 'ayto_rojo_b', 'ayto_verde_b', 'arco_b', 'guirnaldas')}
VID = {v: sorted(glob.glob(f"{FOLD}/img/{v}/*.jpg")) for v in ('v04', 'v32', 'v43')}
def vframe(v, t, off=0.0):
    fs = VID[v]; i = min(len(fs) - 1, max(0, int((t + off) * 30)))
    return kenburns(load(fs[i]), 0, 1.0, 1.0)
CR = "Mataró, diciembre 2026 · Foto: Siempre estuvo ahí"
T = TITLE; GOLD = (255, 214, 150)
# (scene start, kind, source, params)
SC = [(0.0, 'v', 'v04', 0.0), (4.5, 'p', 'mesas_b', dict(z0=1.05, z1=1.18, fx=0.5, fy=0.55)),
      (8.0, 'p', 'calle_b', dict(z0=1.0, z1=1.12, fx=0.5, fy=0.5)), (13.6, 'p', 'flores_b', dict(z0=1.0, z1=1.12, fx=0.5, fy=0.6)),
      (17.9, 'p', 'belen_b', dict(z0=1.08, z1=1.22, fx=0.45, fy=0.45)), (23.1, 'p', 'farola', dict(z0=1.0, z1=1.14, fx=0.4, fy=0.55)),
      (28.8, 'v', 'v32', 2.0), (34.6, 'ay', None, None), (38.9, 'v', 'v43', 0.0),
      (41.9, 'p', 'arco_b', dict(z0=1.0, z1=1.1, fx=0.5, fy=0.5)), (45.0, 'end', 'guirnaldas', None)]
BND = [s for s, *_ in SC] + [TOTAL]
LINES = {0: [("En Navidad, hay cosas", 70, WHITE), ("que siempre", 70, WHITE), ("estuvieron ahí", 84, GOLD)],
         1: [("La mesa larga,", 76, WHITE), ("aunque falten sillas", 76, GOLD)],
         2: [("El que llega tarde.", 72, WHITE)], 3: [("El que cuenta la misma", 64, WHITE), ("historia de cada año", 64, GOLD)],
         4: [("La receta de la abuela", 70, WHITE), ("que nadie hace igual", 70, GOLD)],
         5: [("Los que vinieron de lejos", 66, WHITE), ("y trajeron sus costumbres", 60, WHITE), ("a esta mesa", 72, GOLD)],
         6: [("Y los que ya no están…", 72, WHITE)], 7: [("pero siguen teniendo", 66, WHITE), ("su sitio", 86, GOLD)],
         8: [("Esta noche, no mires el móvil.", 58, WHITE)], 9: [("Mira alrededor.", 90, GOLD)],
         10: [("Eso también", 80, WHITE), ("siempre estuvo ahí", 84, GOLD)],
         11: [("Feliz Nochebuena,", 92, WHITE), ("Mataró", 116, GOLD)], 12: [("¿Quién no puede", 66, WHITE), ("faltar en tu mesa?", 66, GOLD)]}
YPOS = {2: 1120, 3: 1300, 6: 1120, 7: 1300, 8: 1120, 9: 1260, 11: 1150, 12: 1150}
SEG_SC = {}
for g in range(len(S)):
    SEG_SC[g] = max(i for i in range(len(SC)) if S[g] - 0.3 >= SC[i][0])
def base(i, t):
    s, kind, src, prm = SC[i]; e = BND[i + 1]; p = (t - s) / max(.1, e - s)
    if kind == 'v': fr = vframe(src, t - s, prm)
    elif kind == 'p': fr = kenburns(I[src], p, **prm)
    elif kind == 'ay':
        a = kenburns(I['ayto_rojo_b'], p, 1.0, 1.08, 0.5, 0.5); b = kenburns(I['ayto_verde_b'], p, 1.0, 1.08, 0.5, 0.5)
        fr = Image.blend(a, b, ease((t - s - 1.6) / 1.2))
    else:
        fr = kenburns(I[src], p, 1.1, 1.15, 0.5, 0.3).filter(ImageFilter.GaussianBlur(14))
        fr = Image.blend(fr, Image.new("RGB", (W, H), (0, 0, 0)), 0.55)
    return warm(shade(fr, 0.4, 0.5), 0.12)
def scene(i, t):
    fr = base(i, t)
    if SC[i][1] == 'end':
        fr = bokeh(fr, t, 50, 4, alpha=110)
        a = ease((t - SC[i][0]) / 0.8)
        return caption(fr, [(800, "Feliz Nochebuena", T(100), GOLD), (940, "Bon Nadal", T(64), WHITE)], a)
    if i in (0, 5, 9): fr = bokeh(fr, t, 30, i + 1, alpha=70)
    for g, si in SEG_SC.items():
        if si != i or t < S[g] - 0.15: continue
        if g in (2, 6, 8) and t > S[g + 1] - 0.15: continue  # first line leaves when second arrives
        a = ease((t - S[g] + 0.15) / 0.6); y = YPOS.get(g, 1120)
        spec = [(y + j * int(LINES[g][0][1] * 1.25), l, T(sz), c) for j, (l, sz, c) in enumerate(LINES[g])]
        fr = caption(fr, spec, a)
    return credit_txt(fr, CR)
def frame(t):
    i = max(j for j in range(len(SC)) if t >= BND[j])
    fr = scene(i, t)
    if i > 0 and t - BND[i] < 0.7: fr = Image.blend(scene(i - 1, BND[i] - 0.001), fr, ease((t - BND[i]) / 0.7))
    if t > TOTAL - 1.2: fr = Image.blend(fr, Image.new("RGB", (W, H), (0, 0, 0)), min(1, (t - TOTAL + 1.2) / 1.2))
    return fr
if __name__ == "__main__":
    if sys.argv[1:2] == ['stills']:
        for tt in map(float, sys.argv[2:]): frame(tt).save(f"{FOLD}/still_{tt:05.1f}.jpg", quality=80)
        print(round(TOTAL, 2)); sys.exit()
    subprocess.run(['python3', '/home/claude/reel24/piano.py', str(TOTAL), f'{FOLD}/piano.wav'], check=True)
    encode(frame, TOTAL, f"{FOLD}/video3.mp4")
    L = int(LEAD * 1000)
    fc = (f'[1]adelay={L}|{L},aformat=channel_layouts=stereo,volume=1.0[v];'
          f'[2]atrim=0:{TOTAL:.2f},volume=0.32[m];[m][v]sidechaincompress=threshold=0.05:ratio=3:attack=20:release=600[md];'
          f'[1]adelay={L}|{L},aformat=channel_layouts=stereo[v2];[v2][md]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[a]')
    subprocess.run(f'cd {FOLD} && ffmpeg -y -v error -i video3.mp4 -i {AUD}/voice.wav -i piano.wav -filter_complex "{fc}" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -t {TOTAL:.2f} nochebuena_v3.mp4', shell=True, check=True)
