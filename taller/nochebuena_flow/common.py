import math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
CREMA = (0xF3, 0xEB, 0xDD); ROJO = (0xB5, 0x45, 0x2F); OSCURO = (0x2A, 0x1E, 0x17)
F = "/home/claude/w/fonts/"
def font(n, s): return ImageFont.truetype(F + n, s)
TITLE = lambda s: font("Fraunces-Bold.ttf", s)
BODY = lambda s: font("Inter-SemiBold.ttf", s)
HEAVY = lambda s: font("Inter-ExtraBold.ttf", s)
CX = 495

def ease(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)

def kb(img, p, z0, z1, fx0, fy0, fx1=None, fy1=None):
    """Ken Burns con cv2: img np RGB; zoom z relativo a 'cubrir'; centro (fx,fy) relativo"""
    ih, iw = img.shape[:2]
    fx1 = fx0 if fx1 is None else fx1; fy1 = fy0 if fy1 is None else fy1
    e = ease(p) * 0.6 + p * 0.4
    z = max(W / iw, H / ih) * (z0 + (z1 - z0) * e)
    fx = fx0 + (fx1 - fx0) * e; fy = fy0 + (fy1 - fy0) * e
    cw, ch = W / z, H / z
    x0 = min(max(fx * iw - cw / 2, 0), iw - cw); y0 = min(max(fy * ih - ch / 2, 0), ih - ch)
    M = np.float32([[z, 0, -x0 * z], [0, z, -y0 * z]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

rng = np.random.default_rng(5)
GR = [np.repeat(np.repeat(rng.normal(0, 6, (H // 2, W // 2)).astype(np.int16), 2, 0), 2, 1)[:, :, None] for _ in range(4)]
yy, xx = np.mgrid[0:H, 0:W]
VIG = (1 - 0.32 * np.clip(((xx - W / 2) ** 2 / (W * 0.75) ** 2 + (yy - H / 2) ** 2 / (H * 0.7) ** 2), 0, 1)).astype(np.float32)[:, :, None]
def finish(a, n, grain=True):
    a = a.astype(np.float32) * VIG
    if grain: a = a + GR[n % 4]
    return np.clip(a, 0, 255).astype(np.uint8)

def wrap(s, f, maxw=760):
    d = ImageDraw.Draw(Image.new("RGB", (10, 10))); out, cur = [], ""
    for w_ in s.split():
        t = (cur + " " + w_).strip()
        if d.textlength(t, font=f) <= maxw: cur = t
        else: out.append(cur); cur = w_
    out.append(cur); return out

def card(img, lines, a=1.0, bottom=1730):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    L = []
    for s_, f, col in lines:
        while d.textlength(s_, font=f) > 780: f = font(f.path.split("/")[-1], f.size - 2)
        L.append((s_, f, col))
    hs = [int(f.size * 1.22) for (_, f, _) in L]; ws = [d.textlength(s_, font=f) for (s_, f, _) in L]
    bw = max(ws) + 64; bh = sum(hs) + 40; x0 = 56; y0 = bottom - bh
    d.rounded_rectangle((x0, y0, x0 + bw, bottom), 22, fill=CREMA + (int(228 * a),))
    d.rectangle((x0, y0 + 18, x0 + 7, bottom - 18), fill=ROJO + (int(255 * a),))
    y = y0 + 18
    for (s_, f, col), h in zip(L, hs):
        d.text((x0 + 34, y), s_, font=f, fill=col + (int(255 * a),)); y += h
    img = img.convert("RGBA"); img.alpha_composite(ov); return img.convert("RGB")

def big_text(img, s, y, size, a=1.0, col=(255, 255, 255)):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov); f = TITLE(size)
    tw = d.textlength(s, font=f)
    d.text((CX - tw / 2, y), s, font=f, fill=col + (int(255 * a),), stroke_width=3, stroke_fill=(0, 0, 0, int(140 * a)))
    img = img.convert("RGBA"); img.alpha_composite(ov); return img.convert("RGB")

def follow_button(img, t0, t, y0=1270):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov); p = t - t0
    bw, bh = 520, 130; x0 = CX - bw / 2
    clicked = p > 1.4; col = (60, 60, 60, 255) if clicked else (0, 149, 246, 255)
    sc = 0.92 if 1.25 < p < 1.45 else 1.0
    bx0 = x0 + bw * (1 - sc) / 2; by0 = y0 + bh * (1 - sc) / 2
    d.rounded_rectangle((bx0, by0, bx0 + bw * sc, by0 + bh * sc), 28, fill=col)
    s = "Siguiendo ✓" if clicked else "Seguir"; f = HEAVY(56); tw = d.textlength(s, font=f)
    d.text((CX - tw / 2, by0 + bh * sc / 2 - 36), s, font=f, fill=(255, 255, 255))
    hx = CX + 300 - 120 * ease(p / 1.2); hy = y0 + 300 - 190 * ease(p / 1.2); r = 34 if not (1.25 < p < 1.5) else 26
    d.ellipse((hx - r, hy - r, hx + r, hy + r), fill=(255, 255, 255, 230), outline=(0, 0, 0, 200), width=4)
    if 1.3 < p < 1.9:
        rr = 40 + (p - 1.3) * 200; al = int(255 * (1 - (p - 1.3) / 0.6))
        d.ellipse((hx - rr, hy - rr, hx + rr, hy + rr), outline=(255, 255, 255, al), width=6)
    img = img.convert("RGBA"); img.alpha_composite(ov); return img.convert("RGB")

def closing(img, t0, t):
    img = card(img, [("Síguenos", TITLE(70), OSCURO), ("para más historias que", BODY(40), ROJO), ("siempre estuvieron ahí", BODY(40), ROJO)], ease((t - t0) / 0.4))
    return follow_button(img, t0, t)
