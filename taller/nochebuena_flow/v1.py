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
A = read("vid_a.mp4")   # 2026: móviles -> se ríen, luz cálida
Bv = read("vid_b.mp4")  # 1986: risas y brindis
SRC_FPS = 24
SPEED = 0.66
SPLIT_END = 12.0       # hasta aquí pantalla partida
MERGE = 1.0            # fundido a una sola mesa
TXT0 = 12.4
FOLLOW0 = 14.3
TOTAL = 17.0

def vframe(frames, t):
    x = t * SPEED * SRC_FPS
    i = int(x); k = x - i
    i = min(i, len(frames) - 1); j = min(i + 1, len(frames) - 1)
    return cv2.addWeighted(frames[i], 1 - k, frames[j], k, 0)

def up(f, zoom=1.0):
    # 720x1280 -> 1080x1920 con zoom leve centrado
    z = 1.5 * zoom
    M = np.float32([[z, 0, W / 2 - 360 * z], [0, z, H / 2 - 640 * z]])
    return cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

def grade_86(a):
    f = a.astype(np.float32)
    g = f.mean(axis=2, keepdims=True); f = f * 0.8 + g * 0.2            # menos saturación
    f = f * np.array([1.07, 1.0, 0.84], np.float32) * 0.92 + 18           # cálido, negros levantados
    return np.clip(f, 0, 255).astype(np.uint8)
def grade_26(a, w):
    f = a.astype(np.float32)
    cold = f * np.array([0.72, 0.86, 1.18], np.float32) * 0.85
    warm = f * np.array([1.05, 1.0, 0.9], np.float32)
    return np.clip(cold * w + warm * (1 - w), 0, 255).astype(np.uint8)

GRN = [np.repeat(np.repeat(np.random.default_rng(i).normal(0, 11, (H // 2, W // 4)).astype(np.int16), 2, 0), 2, 1)[:, :, None] for i in range(6)]

def split_frame(t, n):
    z = 1.0 + 0.04 * min(t, 12) / 12
    left = up(vframe(Bv, t), z)[:, W // 2 - 270:W // 2 + 270]
    right = up(vframe(A, t), z)[:, W // 2 - 270:W // 2 + 270]
    left = np.clip(grade_86(left).astype(np.int16) + GRN[n % 6], 0, 255).astype(np.uint8)
    w = 1.0 - ease((t - 8.0) / 3.5)
    right = grade_26(right, w)
    return np.concatenate([left, right], axis=1), w

def frame(t, n):
    if t < SPLIT_END + MERGE:
        sp, w = split_frame(min(t, SPLIT_END + MERGE), n)
        img = sp
        if t > SPLIT_END:
            k = ease((t - SPLIT_END) / MERGE)
            full = grade_26(up(vframe(A, t), 1.04 + 0.03 * (t - SPLIT_END)), 0)
            img = cv2.addWeighted(sp, 1 - k, full, k, 0)
    else:
        full = grade_26(up(vframe(A, min(t, 12.1)), 1.04 + 0.03 * (t - SPLIT_END)), 0)
        img = full
    img = finish(img, n, grain=False)
    pil = Image.fromarray(img)
    # línea de luz al medio
    la = 1.0 if t < SPLIT_END else max(0.0, 1 - (t - SPLIT_END) / 0.6)
    if la > 0:
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        for r, a in ((14, 40), (8, 90), (3, 255)):
            d.rectangle((W // 2 - r, 0, W // 2 + r, H), fill=(255, 236, 200, int(a * la)))
        pil = pil.convert("RGBA"); pil.alpha_composite(ov); pil = pil.convert("RGB")
        ya = ease(t / 0.6) * la
        pil = big_text_at(pil, "1986", W // 4, 300, 120, ya, (255, 226, 170))
        pil = big_text_at(pil, "2026", 3 * W // 4, 300, 120, ya, (200, 225, 255) if w > 0.5 else (255, 226, 170))
    if TXT0 <= t < FOLLOW0 + 0.3:
        a = ease((t - TXT0) / 0.5) * (1 - ease((t - FOLLOW0) / 0.3))
        pil = big_text_at(pil, "Esta noche,", W // 2, 640, 104, a)
        pil = big_text_at(pil, "guárdalo.", W // 2, 770, 104, a)
    if t >= FOLLOW0:
        pil = closing(pil, FOLLOW0, t)
    return pil

def big_text_at(img, s, cx, y, size, a, col=(255, 255, 255)):
    if a <= 0: return img
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov); f = TITLE(size)
    tw = d.textlength(s, font=f)
    d.text((cx - tw / 2, y), s, font=f, fill=col + (int(255 * a),), stroke_width=4, stroke_fill=(0, 0, 0, int(150 * a)))
    img = img.convert("RGBA"); img.alpha_composite(ov); return img.convert("RGB")

if __name__ == "__main__":
    if sys.argv[1:2] == ["stills"]:
        import os; os.makedirs("st", exist_ok=True)
        for x in map(float, sys.argv[2:]): frame(x, 0).save(f"st/{x:05.2f}.jpg", quality=85)
        sys.exit()
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", "/home/claude/v2/piano_v1.wav", "-af", f"volume=0.75,afade=t=out:st={TOTAL-2.5}:d=2.5", "-t", str(TOTAL), "mix_v1.wav"], check=True)
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", "mix_v1.wav",
                          "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "22", "-maxrate", "9M", "-bufsize", "18M", "-pix_fmt", "yuv420p",
                          "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", "nochebuena_V1_mesa.mp4"], stdin=subprocess.PIPE)
    for k in range(int(TOTAL * FPS)):
        p.stdin.write(frame(k / FPS, k).tobytes())
    p.stdin.close(); p.wait()
