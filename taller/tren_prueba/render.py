import sys, glob, subprocess; sys.path.insert(0, '/home/claude/lib')
import numpy as np, soundfile as sf
from common import *
F = '/home/claude/tren'
FR = sorted(glob.glob(f'{F}/fr/*.jpg')); N = len(FR)
OSC = (42, 30, 23); LAD = (181, 69, 46)
HOOK = 3.8
# pieces of the old reel kept: (src_start, src_end)
PIECES = [(0.0, 9.2), (9.6, 36.2), (36.6, 42.4)]
segs = []; t = HOOK
for a, b in PIECES: segs.append((t, a, b)); t += b - a
TOTAL = t
def src(tn):
    for t0, a, b in segs:
        if t0 <= tn < t0 + (b - a): return a + tn - t0
    return PIECES[-1][1] - 0.01
def oframe(ts): return load(FR[min(N - 1, int(ts * 30))])
LOCO = load(FR[int(24.5 * 30)])
FOLLOW_SRC = 40.0
def frame(tn):
    if tn < HOOK:
        p = tn / HOOK
        fr = kenburns(LOCO, p, 1.12, 1.0, 0.5, 0.45)
        fr = shade(fr, 0.35, 0.3)
        fr = box(fr, 330, [("¿Sabías que el primer tren", TITLE(66), OSC), ("de la Península", TITLE(84), LAD), ("fue a Mataró?", TITLE(84), OSC)], ease((tn - 0.05) / 0.35))
        fr = box(fr, 1330, [("1848", TITLE(110), LAD)], ease((tn - 1.6) / 0.4))
        fr = credit_txt(fr, "Réplica de la locomotora «Mataró» (centenario, 1948)")
        if tn > HOOK - 0.15: fr = Image.blend(fr, Image.new("RGB", (W, H)), 0.6 * (tn - HOOK + 0.15) / 0.15)
        return fr
    s = src(tn); fr = oframe(s)
    # jump cuts inside the old reel: short dip
    for t0, a, b in segs:
        if abs(tn - t0) < 0.12: fr = Image.blend(fr, Image.new("RGB", (W, H)), 0.5 * (1 - abs(tn - t0) / 0.12))
    if s >= FOLLOW_SRC:
        fr = follow_button(fr, segs[-1][0] + (FOLLOW_SRC - segs[-1][1]), tn)
    if tn > TOTAL - 0.5: fr = Image.blend(fr, Image.new("RGB", (W, H)), (tn - TOTAL + 0.5) / 0.5)
    return fr

def audio():
    x, sr = sf.read(f'{F}/v2.wav'); h, _ = sf.read(f'{F}/aud/hook.wav')
    if x.ndim == 1: x = np.stack([x, x], 1)
    if h.ndim == 1: h = np.stack([h, h], 1)
    S = lambda t: int(round(t * sr))
    out = np.zeros((S(TOTAL) + 10, 2))
    # hook: music bed made from the old reel's own quiet tail of each phrase gap is too short -> generated pad
    music('/home/claude/tren', HOOK + 0.5, [[45, 52, 57, 60, 64]], out='aud/pad.wav')
    m, _ = sf.read(f'{F}/aud/pad.wav'); m = m if m.ndim == 2 else np.stack([m, m], 1)
    m = m[:S(HOOK + 0.3)] * 0.22; f = S(0.3); m[-f:] *= np.linspace(1, 0, f)[:, None]
    out[:len(m)] += m
    rv = np.sqrt(np.mean(x[S(0.3):S(2.1)] ** 2)); rh = np.sqrt(np.mean(h[np.abs(h).max(1) > 0.02] ** 2))
    st = S(0.25); out[st:st + len(h)] += h * rv / rh * 0.9
    fd = S(0.05)
    for t0, a, b in segs:
        piece = x[S(a):S(b)].copy(); piece[:fd] *= np.linspace(0, 1, fd)[:, None]; piece[-fd:] *= np.linspace(1, 0, fd)[:, None]
        p0 = S(t0); out[p0:p0 + len(piece)] += piece[:len(out) - p0]
    e = S(TOTAL); fo = S(0.5); out[e - fo:e] *= np.linspace(1, 0, fo)[:, None]
    # click sound
    c, _ = sf.read('/home/claude/lib/click.wav'); c = c if c.ndim == 2 else np.stack([c, c], 1)
    ct = S(segs[-1][0] + (FOLLOW_SRC - segs[-1][1]) + 1.35); out[ct:ct + len(c)] += c * 0.6
    sf.write(f'{F}/new.wav', np.clip(out[:e], -1, 1), sr)

if __name__ == "__main__":
    if sys.argv[1:2] == ['stills']:
        for tt in map(float, sys.argv[2:]): frame(tt).save(f"{F}/still_{tt:05.1f}.jpg", quality=80)
        print(round(TOTAL, 2), segs); sys.exit()
    audio()
    encode(frame, TOTAL, f"{F}/video.mp4")
    subprocess.run(f'cd {F} && ffmpeg -y -v error -i video.mp4 -i new.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest tren_1848_prueba.mp4', shell=True, check=True)
