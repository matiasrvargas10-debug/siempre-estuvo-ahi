import sys, subprocess
sys.path.insert(0, "/home/claude/v2")
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
from common import *

def read(p):
    cap = cv2.VideoCapture(p); fr = []
    while True:
        ok, f = cap.read()
        if not ok: break
        fr.append(cv2.cvtColor(f, cv2.COLOR_BGR2RGB))
    return fr
V = {k: read(f"c/{k}.mp4") for k in ["caja", "abuelo", "cara", "v0", "v2"]}
P = cv2.cvtColor(cv2.imread("c/foto.jpg"), cv2.COLOR_BGR2RGB)
# envejecer solo la copia de papel: amarillo, colores lavados, grano
f = P.astype(np.float32); g = f.mean(axis=2, keepdims=True)
old = (f * 0.62 + g * 0.38) * np.array([1.08, 0.98, 0.74]) * 0.92 + np.array([22, 14, 0])
rng = np.random.default_rng(3); old += rng.normal(0, 7, old.shape[:2])[..., None]
m = np.zeros(P.shape[:2], np.float32); m[660:2096, 264:1272] = 1; m = cv2.GaussianBlur(m, (0, 0), 6)[..., None]
PHOTO = np.clip(f * (1 - m) + old * m, 0, 255).astype(np.uint8)

def vf(k, t):
    x = t * 24; a = int(x); q = x - a; fr = V[k]
    a = min(a, len(fr) - 1); b = min(a + 1, len(fr) - 1)
    return cv2.addWeighted(fr[a], 1 - q, fr[b], q, 0)
def up(fr, z=1.0, fx=0.5, fy=0.5):
    s = 1.5 * z
    M = np.float32([[s, 0, W / 2 - 720 * fx * s], [0, s, H / 2 - 1280 * fy * s]])
    return cv2.warpAffine(fr, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

# (inicio, fin, tipo, (clip, offset, velocidad, z0, z1, fx, fy))
SH = [
    (0.0, 2.4, "v", ("caja", 3.6, 1.0, 1.00, 1.04, .5, .5)),     # 1 busca en la caja y se gira
    (2.4, 4.8, "v", ("abuelo", 0.8, 1.0, 1.02, 1.06, .5, .5)),   # 2 el abuelo le da la estrella
    (4.8, 7.3, "v", ("abuelo", 3.6, 1.6, 1.06, 1.10, .5, .5)),   # 3 se desvanece, plano vacío
    (7.3, 9.3, "p", (1.0, 2.4, .5, .5, .56, .50)),               # 4 foto vieja, zoom al abuelo y la nena
    (9.3, 10.8, "v", ("cara", 6.3, 1.0, 1.28, 1.33, .60, .44)),  # 5 ella mirando la foto
    (10.8, 13.1, "v", ("v2", 2.0, 1.0, 1.00, 1.04, .5, .5)),     # 6 pone la estrella
    (13.1, 16.2, "v", ("v0", 3.0, 1.0, 1.00, 1.05, .5, .47)),    # 7 árbol + texto + cierre
]
TXT0, TXT1 = 13.3, 14.4
FOLLOW0 = 14.2
TOTAL = 16.2

def shot(sh, t):
    s, e, k, p = sh; lt = t - s; pr = lt / (e - s)
    if k == "v":
        c, off, sp, z0, z1, fx, fy = p
        return up(vf(c, off + lt * sp), z0 + (z1 - z0) * pr, fx, fy)
    z0, z1, a, b, c, d = p
    return kb(PHOTO, pr, z0, z1, a, b, c, d)

def shadow_text(img, lines, y0, size, a):
    if a <= 0: return img
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov); f = TITLE(size)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
    y = y0
    for s in lines:
        tw = d.textlength(s, font=f); x = CX - tw / 2
        ds.text((x + 3, y + 5), s, font=f, fill=(0, 0, 0, int(190 * a)))
        d.text((x, y), s, font=f, fill=(255, 255, 255, int(255 * a)))
        y += int(size * 1.2)
    sh = sh.filter(ImageFilter.GaussianBlur(9))
    img = img.convert("RGBA"); img.alpha_composite(sh); img.alpha_composite(ov); return img.convert("RGB")

def frame(t, n):
    i = max(j for j, s in enumerate(SH) if t >= s[0])
    a = shot(SH[i], t)
    if i > 0 and t - SH[i][0] < 0.25:
        k = ease((t - SH[i][0]) / 0.25); a = cv2.addWeighted(a, k, shot(SH[i - 1], t), 1 - k, 0)
    pil = Image.fromarray(finish(a, n, grain=False))
    if TXT0 <= t < TXT1 + 0.4:
        al = ease((t - TXT0) / 0.4) * (1 - ease((t - TXT1) / 0.4))
        pil = shadow_text(pil, ["Hay cosas que", "siempre", "estuvieron ahí."], 700, 92, al)
    if t >= FOLLOW0:
        pil = closing(pil, FOLLOW0, t)
    return pil

if __name__ == "__main__":
    if sys.argv[1:2] == ["stills"]:
        import os; os.makedirs("st", exist_ok=True)
        for x in map(float, sys.argv[2:]): frame(x, 0).save(f"st/{x:05.2f}.jpg", quality=85)
        sys.exit()
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-map", "0:v", "-map", "1:a",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "22", "-maxrate", "9M", "-bufsize", "18M", "-pix_fmt", "yuv420p",
                          "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart", "nochebuena_estrella_v2.mp4"], stdin=subprocess.PIPE)
    for k in range(int(TOTAL * FPS)):
        p.stdin.write(frame(k / FPS, k).tobytes())
    p.stdin.close(); p.wait()
