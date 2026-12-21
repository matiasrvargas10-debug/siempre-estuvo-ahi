import math, random
import cairocffi as cairo
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS, DUR = 1080, 1920, 30, 3.5
BG = (0x15/255, 0x11/255, 0x2B/255)
ACC = (0xC9, 0xB8, 0xFF)
FR = '/home/claude/sol/Fraunces-Bold.ttf'
IN = '/home/claude/sol/Inter-SemiBold.ttf'
random.seed(7)
stars = [(random.uniform(0, W), random.uniform(0, H), random.uniform(0.6, 2.2), random.uniform(0, 6.28)) for _ in range(160)]
maria = [(random.uniform(-0.55, 0.55), random.uniform(-0.55, 0.55), random.uniform(0.08, 0.22), random.uniform(0.06, 0.16)) for _ in range(14)]
craters = [(random.uniform(-0.8, 0.8), random.uniform(-0.8, 0.8), random.uniform(0.015, 0.05)) for _ in range(40)]


def ease(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def moon_layer(t):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    c.set_source_rgb(*BG); c.paint()
    for x, y, r, ph in stars:
        a = 0.35 + 0.35 * math.sin(ph + t * 3)
        c.set_source_rgba(1, 1, 1, a); c.arc(x, y, r, 0, 2 * math.pi); c.fill()
    cx, cy = W / 2 - 40, 860
    R = 300 * (0.92 + 0.13 * ease(t / DUR))
    # glow
    g = cairo.RadialGradient(cx, cy, R * 0.9, cx, cy, R * 2.1)
    g.add_color_stop_rgba(0, ACC[0]/255, ACC[1]/255, ACC[2]/255, 0.45 + 0.08 * math.sin(t * 4))
    g.add_color_stop_rgba(1, ACC[0]/255, ACC[1]/255, ACC[2]/255, 0)
    c.set_source(g); c.arc(cx, cy, R * 2.1, 0, 2 * math.pi); c.fill()
    # disc
    d = cairo.RadialGradient(cx - R * 0.3, cy - R * 0.3, R * 0.1, cx, cy, R)
    d.add_color_stop_rgb(0, 0.98, 0.96, 0.92)
    d.add_color_stop_rgb(1, 0.80, 0.78, 0.76)
    c.set_source(d); c.arc(cx, cy, R, 0, 2 * math.pi); c.fill()
    c.save(); c.arc(cx, cy, R, 0, 2 * math.pi); c.clip()
    for mx, my, rx, a in maria:
        mg = cairo.RadialGradient(cx + mx * R, cy + my * R, 0, cx + mx * R, cy + my * R, rx * R * 1.8)
        mg.add_color_stop_rgba(0, 0.45, 0.44, 0.47, a * 2.2)
        mg.add_color_stop_rgba(1, 0.45, 0.44, 0.47, 0)
        c.set_source(mg); c.arc(cx + mx * R, cy + my * R, rx * R * 1.8, 0, 2 * math.pi); c.fill()
    for kx, ky, kr in craters:
        c.set_source_rgba(0.55, 0.54, 0.56, 0.35); c.arc(cx + kx * R, cy + ky * R, kr * R, 0, 2 * math.pi); c.fill()
    c.restore()
    buf = np.frombuffer(s.get_data(), np.uint8).reshape(H, W, 4)
    return Image.fromarray(buf[:, :, [2, 1, 0]].copy())


f1 = ImageFont.truetype(FR, 68)
f2 = ImageFont.truetype(FR, 118)
f3 = ImageFont.truetype(IN, 50)
f4 = ImageFont.truetype(IN, 40)


def text(d, y, s, f, col, a):
    if a <= 0:
        return
    w = d.textlength(s, font=f)
    x = (W - 150) / 2 - w / 2 + 75 - 75  # centrado dejando margen derecho
    x = (930 - w) / 2 + 20
    d.text((x, y + (1 - a) * 30), s, font=f, fill=col + (int(255 * a),))


n = int(FPS * DUR)
for i in range(n):
    t = i / FPS
    im = moon_layer(t).convert('RGBA')
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    text(d, 310, 'Y en Nochebuena…', f1, (255, 255, 255), ease((t - 0.15) / 0.5))
    text(d, 1230, 'SUPERLUNA', f2, ACC, ease((t - 0.55) / 0.5))
    text(d, 1390, 'La luna llena más cercana de 2026', f3, (255, 255, 255), ease((t - 1.0) / 0.5))
    text(d, 1458, '24 de diciembre', f4, ACC, ease((t - 1.3) / 0.5))
    Image.alpha_composite(im, ov).convert('RGB').save(f'/home/claude/sol/card/{i:04d}.jpg', quality=92)
print(n)
