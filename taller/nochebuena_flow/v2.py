import json, math, subprocess, sys
import numpy as np, cv2
from PIL import Image
from common import *

VD = "/home/claude/siempre-estuvo-ahi/audio/diciembre/nochebuena_v3/"
G = json.load(open(VD + "guiones_voz.json"))
LINES = [f["pantalla"] for f in G["frases"]]
DUR = [float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", VD + f["archivo"]], capture_output=True, text=True).stdout) for f in G["frases"]]
GAP = 0.6
ST = []; t = 0.4
for d in DUR: ST.append(t); t += d + GAP
VOICE_END = ST[-1] + DUR[-1]
FOLLOW0 = VOICE_END + 0.5
TOTAL = FOLLOW0 + 2.9
B = [0.0] + [s - 0.25 for s in ST[1:]] + [FOLLOW0]

def load(n):
    return cv2.cvtColor(cv2.imread(f"img/{n}.jpg"), cv2.COLOR_BGR2RGB)
IMG = {n: load(n) for n in ["e01", "e02", "e03", "e04", "e05", "e06", "e07", "e08", "e09", "e10", "e11b", "e12", "e13"]}
DARK = (IMG["e01"].astype(np.float32) * 0.55).astype(np.uint8)
IMG["q"] = DARK

# (imagen, z0, z1, fx0, fy0, fx1, fy1)
SC = [
    [("e01", 1.0, 1.08, .5, .5, .5, .45), ("e01", 1.7, 1.9, .57, .2, .57, .2)],
    [("e02", 1.0, 1.08, .5, .5, .5, .5), ("e02", 1.5, 1.6, .5, .5, .5, .55)],
    [("e03", 1.0, 1.08, .5, .5, .45, .5), ("e03", 1.6, 1.75, .22, .5, .22, .5)],
    [("e04", 1.0, 1.07, .5, .55, .5, .55), ("e04", 1.5, 1.6, .3, .38, .5, .62)],
    [("e05", 1.0, 1.08, .5, .5, .5, .45), ("e05", 1.5, 1.6, .45, .42, .45, .4)],
    [("e06", 1.0, 1.06, .5, .5, .5, .5), ("e06", 1.3, 1.4, .45, .5, .6, .5)],
    [("e07", 1.0, 1.08, .5, .45, .55, .45), ("e07", 1.4, 1.5, .6, .42, .6, .42)],
    [("e08", 1.0, 1.08, .5, .5, .5, .5), ("e08", 1.5, 1.6, .55, .72, .55, .72)],
    [("e09", 1.0, 1.08, .5, .4, .5, .35), ("e09", 1.8, 2.0, .61, .14, .61, .14)],
    [("e10", 1.0, 1.08, .5, .5, .5, .5), ("e10", 1.4, 1.5, .45, .62, .45, .62)],
    [("e11b", 1.0, 1.08, .45, .6, .5, .6), ("e11b", 1.0, 1.08, .55, .6, .6, .6)],
    [("e12", 1.0, 1.2, .4, .65, .38, .72)],
    [("e13", 1.0, 1.08, .5, .5, .5, .45), ("e13", 1.7, 1.9, .64, .14, .64, .14)],
    [("q", 1.08, 1.14, .5, .4, .5, .38), ("q", 1.15, 1.2, .55, .35, .55, .33)],
]
SHOTS = []
for i, fr in enumerate(SC):
    s, e = B[i], B[i + 1]
    n = max(1, math.ceil((e - s) / 3.0)); fr = (fr * 3)[:n]
    for k, f in enumerate(fr): SHOTS.append((s + (e - s) * k / n, s + (e - s) * (k + 1) / n, f))
SHOTS.append((FOLLOW0, TOTAL + 0.01, ("q", 1.2, 1.24, .55, .33, .55, .32)))

def shot(sh, t):
    s, e, (n, z0, z1, a, b, c, d) = sh
    return kb(IMG[n], (t - s) / (e - s), z0, z1, a, b, c, d)

def frame(t, fn):
    i = max(j for j, sh in enumerate(SHOTS) if t >= sh[0])
    a = shot(SHOTS[i], t)
    if i > 0 and t - SHOTS[i][0] < 0.35:
        k = ease((t - SHOTS[i][0]) / 0.35); a = cv2.addWeighted(a, k, shot(SHOTS[i - 1], t), 1 - k, 0)
    img = Image.fromarray(finish(a, fn))
    if t < FOLLOW0:
        li = max([0] + [j for j in range(len(ST)) if t >= ST[j] - 0.25])
        al = 1.0 if li == 0 else ease((t - (ST[li] - 0.25)) / 0.3)
        if li == len(ST) - 1:
            img = card(img, [(x, TITLE(60), ROJO) for x in wrap(LINES[li], TITLE(60))], al)
        else:
            img = card(img, [(x, BODY(42), OSCURO) for x in wrap(LINES[li], BODY(42))], al)
    else:
        img = closing(img, FOLLOW0, t)
    return img

if __name__ == "__main__":
    if sys.argv[1:2] == ["info"]:
        print("TOTAL", round(TOTAL, 2), "voz", round(VOICE_END, 2)); [print(round(s, 2), round(e - s, 2), f[0]) for s, e, f in SHOTS]; sys.exit()
    if sys.argv[1:2] == ["stills"]:
        import os; os.makedirs("st", exist_ok=True)
        for x in map(float, sys.argv[2:]): frame(x, 0).save(f"st/{x:05.2f}.jpg", quality=85)
        sys.exit()
    # audio
    inputs = []; filt = []
    for i, s in enumerate(ST):
        inputs += ["-i", VD + G["frases"][i]["archivo"]]
        filt.append(f"[{i}:a]aresample=44100,aformat=channel_layouts=stereo,adelay={int(s*1000)}|{int(s*1000)}[v{i}]")
    n = len(ST)
    filt.append("".join(f"[v{i}]" for i in range(n)) + f"amix=inputs={n}:normalize=0[voz]")
    filt.append(f"[{n}:a]volume=0.18,afade=t=out:st={TOTAL-2.5}:d=2.5[mus]")
    filt.append(f"[voz][mus]amix=inputs=2:normalize=0,alimiter=limit=0.95,atrim=0:{TOTAL}[out]")
    subprocess.run(["ffmpeg", "-y", "-v", "error"] + inputs + ["-i", "piano_v2.wav", "-filter_complex", ";".join(filt), "-map", "[out]", "-ar", "44100", "mix_v2.wav"], check=True)
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", "mix_v2.wav",
                          "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                          "-shortest", "-movflags", "+faststart", "nochebuena_V2_8anos.mp4"], stdin=subprocess.PIPE)
    for k in range(int(TOTAL * FPS)):
        p.stdin.write(frame(k / FPS, k).tobytes())
    p.stdin.close(); p.wait()
