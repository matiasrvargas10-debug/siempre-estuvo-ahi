import sys, subprocess
sys.path.insert(0, "/home/claude/v2")
import numpy as np, cv2
from PIL import Image, ImageDraw
from common import *

def read(p):
    cap = cv2.VideoCapture(p); fr = []
    while True:
        ok, f = cap.read()
        if not ok: break
        fr.append(cv2.cvtColor(f, cv2.COLOR_BGR2RGB))
    return fr
C = {i: read(f"clips/c{i}.mp4") for i in range(9)}
SF = 24

def vf(i, t):
    x = t * SF; a = int(x); k = x - a; fr = C[i]
    a = min(a, len(fr) - 1); b = min(a + 1, len(fr) - 1)
    return cv2.addWeighted(fr[a], 1 - k, fr[b], k, 0)

def up(f, z=1.0, fx=0.5):
    s = 1.5 * z
    M = np.float32([[s, 0, W * fx * 2 / 2 - 720 * fx * s], [0, s, H / 2 - 640 * s]])
    return cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

GR = [np.repeat(np.repeat(np.random.default_rng(i).normal(0, 13, (H // 2, 270)).astype(np.int16), 2, 0), 2, 1)[:, :, None] for i in range(6)]
def g86(a, n):
    f = a.astype(np.float32)
    g = f.mean(axis=2, keepdims=True); f = f * 0.72 + g * 0.28
    f = f * np.array([1.08, 1.0, 0.80], np.float32) * 0.88 + 22
    f = f + GR[n % 6][:, :f.shape[1]]
    return np.clip(f, 0, 255).astype(np.uint8)
def g26(a, w=1.0):
    f = a.astype(np.float32)
    cold = f * np.array([0.80, 0.92, 1.15], np.float32) * 0.9
    warm = f * np.array([1.06, 1.0, 0.88], np.float32)
    return np.clip(cold * w + warm * (1 - w), 0, 255).astype(np.uint8)

# escenas: (inicio, fin, clipL, offL, clipR, offR)
SC = [(0.0, 3.0, 3, 1.0, 4, 1.0),
      (3.0, 6.0, 2, 1.0, 7, 1.0),
      (6.0, 9.5, 8, 1.0, 1, 2.5),
      (9.5, 12.5, 5, 0.4, 0, 1.0)]
S5 = 12.5; EXP0 = 13.4; EXP1 = 14.2; TXT0 = 14.2; FOLLOW0 = 15.4; TOTAL = 18.0
LEFT5 = (5, 3.4)   # el lado 1986 sigue con la foto de familia

def half(img):
    return img[:, W // 2 - 270:W // 2 + 270]

def frame(t, n):
    if t < S5:
        s, e, cl, ol, cr, orr = [x for x in SC if x[0] <= t < x[1]][0]
        lt = t - s
        z = 1.0 + 0.05 * lt / (e - s)
        L = g86(half(up(vf(cl, ol + lt), z)), n)
        R = g26(half(up(vf(cr, orr + lt), z)))
        img = np.concatenate([L, R], axis=1)
        if t - s < 0.25 and s > 0:   # fundido corto entre escenas
            pass
        la = 1.0; w26 = 1.0
    else:
        lt = t - S5
        w26 = 1.0 - ease((t - 13.0) / 2.0)
        z = 1.0 + 0.03 * lt + (0.12 if t >= FOLLOW0 else 0.0)
        full = g26(up(vf(6, min(lt, 7.9)), z), w26)
        L = g86(half(up(vf(LEFT5[0], LEFT5[1] + lt), 1.05)), n)
        p = ease((t - EXP0) / (EXP1 - EXP0))
        pw = int(540 + 540 * p); x0 = W - pw
        img = np.empty((H, W, 3), np.uint8)
        img[:, :x0] = L[:, :x0] if x0 > 0 else img[:, :0]
        cx0 = W // 2 - pw // 2
        img[:, x0:] = full[:, cx0:cx0 + pw]
        la = 1.0 - ease((t - EXP0) / 0.5)
    img = finish(img, n, grain=False)
    pil = Image.fromarray(img)
    if la > 0:
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        for r, a in ((16, 35), (9, 80), (3, 255)):
            d.rectangle((W // 2 - r, 0, W // 2 + r, H), fill=(255, 245, 225, int(a * la)))
        pil = pil.convert("RGBA"); pil.alpha_composite(ov); pil = pil.convert("RGB")
        ya = ease(t / 0.5) * la
        pil = yt(pil, "1986", W // 4, 290, 118, ya, (255, 228, 175))
        pil = yt(pil, "2026", 3 * W // 4 - 30, 290, 118, ya, (205, 228, 255))
    if TXT0 <= t < FOLLOW0 + 0.3:
        a = ease((t - TXT0) / 0.5) * (1 - ease((t - FOLLOW0) / 0.3))
        pil = yt(pil, "Esta noche,", CX, 400, 108, a)
        pil = yt(pil, "guárdalo.", CX, 535, 108, a)
    if t >= FOLLOW0:
        pil = closing(pil, FOLLOW0, t)
    return pil

def yt(img, s, cx, y, size, a, col=(255, 255, 255)):
    if a <= 0: return img
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov); f = TITLE(size)
    tw = d.textlength(s, font=f)
    d.text((cx - tw / 2, y), s, font=f, fill=col + (int(255 * a),), stroke_width=5, stroke_fill=(0, 0, 0, int(170 * a)))
    img = img.convert("RGBA"); img.alpha_composite(ov); return img.convert("RGB")

if __name__ == "__main__":
    if sys.argv[1:2] == ["stills"]:
        import os; os.makedirs("st", exist_ok=True)
        for x in map(float, sys.argv[2:]): frame(x, 0).save(f"st/{x:05.2f}.jpg", quality=85)
        sys.exit()
    subprocess.run(["python3", "/home/claude/v2/piano.py", str(TOTAL + 0.5), "piano.wav"], check=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", "piano.wav", "-af", f"volume=0.75,afade=t=out:st={TOTAL-2.5}:d=2.5", "-t", str(TOTAL), "mix.wav"], check=True)
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", "mix.wav",
                          "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "22", "-maxrate", "9M", "-bufsize", "18M", "-pix_fmt", "yuv420p",
                          "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", "nochebuena_1986_2026_v2.mp4"], stdin=subprocess.PIPE)
    for k in range(int(TOTAL * FPS)):
        p.stdin.write(frame(k / FPS, k).tobytes())
    p.stdin.close(); p.wait()
