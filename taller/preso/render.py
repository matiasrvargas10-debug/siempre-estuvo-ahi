import sys, glob, subprocess; sys.path.insert(0, '/home/claude/lib')
from common import *
from PIL import ImageFilter
F = '/home/claude/preso'
FR = sorted(glob.glob(f'{F}/orig/*.jpg'))  # 30 fps frames of the original video
N = len(FR)
OSC = (42, 30, 23); LAD = (181, 69, 46)
CR = "Foto: Clemens Schmillen · CC BY-SA 4.0"

def framed(img, p, z0=1.0, z1=1.08):
    bg = img.copy(); r = max(W / bg.width, H / bg.height)
    bg = bg.resize((int(bg.width * r) + 1, int(bg.height * r) + 1)).crop((0, 0, W, H)).filter(ImageFilter.GaussianBlur(30))
    bg = Image.blend(bg, Image.new("RGB", (W, H), (0, 0, 0)), 0.45)
    z = z0 + (z1 - z0) * p; w = int(W * z); h = int(img.height * w / img.width)
    fg = img.resize((w, h), Image.LANCZOS)
    bg.paste(fg, ((W - w) // 2, (H - h) // 2 + 40))
    return bg

P4 = Image.open(f'{F}/p4.png').convert('RGB')
P3 = Image.open(f'{F}/p3.png').convert('RGB')
# inserted shots: (start, end, kind)
INS = [(20.0, 23.6, 'p4'), (27.0, 30.5, 'p3'), (32.3, 35.45, 'q')]
from PIL import ImageDraw
GW = 1080; GH = int(P3.height * GW / P3.width)
NAME = (40, 100, 475, 148); YEAR = (115, 150, 225, 203)
def graffiti(u):
    k = ease((u - 1.9) / 1.3)
    sc = (2.0 + 0.3 * ease(u / 1.9)) * (1 - k) + 4.2 * k
    cx = 258 * (1 - k) + 170 * k; cy = 124 * (1 - k) + 176 * k
    w = int(P3.width * sc); h = int(P3.height * sc)
    bg = Image.blend(P3.resize((W, H)).filter(ImageFilter.GaussianBlur(30)), Image.new("RGB", (W, H)), 0.5)
    img = P3.resize((w, h), Image.LANCZOS)
    ox = W // 2 - int(cx * sc); oy = 960 - int(cy * sc)
    bg.paste(img, (ox, oy))
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    def mark(r, a):
        if a <= 0: return
        x0, y0, x1, y1 = ox + int(r[0] * sc), oy + int(r[1] * sc), ox + int(r[2] * sc), oy + int(r[3] * sc)
        d.rounded_rectangle((x0 - 10, y0 - 8, x1 + 10, y1 + 8), radius=22, fill=(255, 230, 180, int(40 * a)), outline=(255, 214, 150, int(255 * a)), width=7)
    mark(NAME, ease((u - 0.5) / 0.4) * (1 - ease((u - 1.8) / 0.3)))
    mark(YEAR, ease((u - 2.0) / 0.4))
    glow = ov.filter(ImageFilter.GaussianBlur(10))
    fr = Image.alpha_composite(Image.alpha_composite(bg.convert("RGBA"), glow), ov).convert("RGB")
    fr = box(fr, 380, [("Un preso talló su nombre…", TITLE(62), OSC)], ease(u / 0.4))
    if u > 1.9: fr = box(fr, 1400, [("…y el año: 1935", TITLE(76), LAD)], ease((u - 1.9) / 0.4))
    return fr
def ins_frame(kind, t, s, e):
    p = (t - s) / (e - s); a = ease((t - s) / 0.4)
    if kind == 'p4':
        fr = framed(P4, p, 1.0, 1.1)
        fr = box(fr, 230, [("PANÓPTICO", TITLE(84), LAD), ("el primero de España", TITLE(52), OSC)], a)
        fr = box(fr, 1450, [("Parte semicircular", BODY(48), OSC)], a)
    elif kind == 'q':
        fr = framed(P4, p, 1.08, 1.16)
        fr = box(fr, 300, [("¿Entraste alguna vez", TITLE(70), OSC), ("a la Presó?", TITLE(96), LAD)], ease((t - s - 0.15) / 0.4))
    else:
        fr = graffiti(t - s)
    return credit_txt(fr, CR)

def orig(t): return load(FR[min(N - 1, int(round(t * 30)))])

def frame(t):
    for s, e, k in INS:
        if s <= t < e:
            fr = ins_frame(k, t, s, e)
            if t - s < 0.3: fr = Image.blend(orig(s), fr, (t - s) / 0.3)
            return fr
        if e <= t < e + 0.4:
            q = (t - e) / 0.4; dark = Image.new("RGB", (W, H))
            if q < 0.5: return Image.blend(ins_frame(k, e - 0.001, s, e), dark, q * 2 * 0.85)
            return Image.blend(orig(t), dark, (1 - (q - 0.5) * 2) * 0.85)
    return orig(t)

if __name__ == "__main__":
    TOTAL = N / 30
    if sys.argv[1:2] == ['stills']:
        for tt in map(float, sys.argv[2:]): frame(tt).save(f"{F}/still_{tt:05.1f}.jpg", quality=80)
        sys.exit()
    encode(frame, TOTAL, f"{F}/video.mp4")
    subprocess.run(f'cd {F} && ffmpeg -y -v error -i video.mp4 -i new_audio.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest preso_mataro_v3.mp4', shell=True, check=True)
