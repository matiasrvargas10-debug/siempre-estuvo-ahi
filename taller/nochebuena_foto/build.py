import cv2, numpy as np, subprocess, os
from PIL import Image, ImageDraw, ImageFont

os.chdir('/home/claude/est')
W, H, FPS = 1080, 1920, 30
FR = '/home/claude/sol/Fraunces-Bold.ttf'
rng = np.random.default_rng(3)

wall = cv2.imread('wall.png')
X0, Y0, X1, Y1 = 176, 444, 924, 1484  # foto dentro del marco
cx, cy = (X0 + X1) / 2, (Y0 + Y1) / 2


def age(img, k):
    """k: 0 = color, 1 = foto vieja"""
    f = img.astype(np.float32) / 255
    sep = np.empty_like(f)
    b, g, r = f[..., 0], f[..., 1], f[..., 2]
    sep[..., 2] = np.clip(0.393 * r + 0.769 * g + 0.189 * b, 0, 1)
    sep[..., 1] = np.clip(0.349 * r + 0.686 * g + 0.168 * b, 0, 1)
    sep[..., 0] = np.clip(0.272 * r + 0.534 * g + 0.131 * b, 0, 1)
    old = sep * 0.78 + 0.16  # lavado, negros levantados
    old[..., 0] *= 0.88  # amarillento
    return (f * (1 - k) + old * k)


# capa de envejecido (vigneta, grano, motas) dentro de la foto
ph, pw = Y1 - Y0, X1 - X0
yy, xx = np.mgrid[0:ph, 0:pw]
vig = 1 - 0.45 * (((xx - pw / 2) / (pw / 2)) ** 2 + ((yy - ph / 2) / (ph / 2)) ** 2) ** 1.4
vig = np.clip(vig, 0.35, 1)[..., None].astype(np.float32)
specks = np.zeros((ph, pw), np.float32)
for _ in range(90):
    x, y = rng.integers(0, pw), rng.integers(0, ph)
    cv2.circle(specks, (int(x), int(y)), int(rng.integers(1, 3)), 1, -1)
for _ in range(5):
    x = int(rng.integers(0, pw))
    cv2.line(specks, (x, 0), (x + int(rng.integers(-30, 30)), ph), 0.6, 1)
specks = cv2.GaussianBlur(specks, (3, 3), 0)[..., None]


def aged_wall(k, t):
    img = wall.copy()
    ph_img = img[Y0:Y1, X0:X1]
    soft = cv2.GaussianBlur(ph_img, (0, 0), 0.6 + 0.8 * k)
    f = age(soft, k)
    f = f * (1 - k + k * vig)
    grain = rng.normal(0, 0.035 * k, f.shape[:2]).astype(np.float32)[..., None]
    f = f + grain + specks * 0.35 * k
    img[Y0:Y1, X0:X1] = (np.clip(f, 0, 1) * 255).astype(np.uint8)
    return img


def zoom(img, s, ty=0):
    M = np.float32([[s, 0, W / 2 - s * cx], [0, s, H / 2 - s * cy + ty]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)


def ease(x):
    x = min(max(x, 0), 1)
    return x * x * (3 - 2 * x)


font = ImageFont.truetype(FR, 62)


def caption(img, txt, a, y):
    if a <= 0:
        return img
    pil = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB)).convert('RGBA')
    ov = Image.new('RGBA', pil.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for i, line in enumerate(txt.split('\n')):
        w = d.textlength(line, font=font)
        x = (930 - w) / 2 + 20
        yy_ = y + i * 76
        d.text((x + 3, yy_ + 3), line, font=font, fill=(0, 0, 0, int(140 * a)))
        d.text((x, yy_), line, font=font, fill=(255, 255, 255, int(255 * a)))
    out = Image.alpha_composite(pil, ov).convert('RGB')
    return cv2.cvtColor(np.array(out), cv2.COLOR_RGB2BGR)


os.makedirs('mid', exist_ok=True)
S0 = 1.85
frames = []
# 0.25 s color, 1.0 s envejece, 2.5 s zoom out, 2.2 s quieto con texto
segs = [(0.25, 'c'), (1.0, 'a'), (2.5, 'z'), (2.2, 'h')]
n = 0
for dur, kind in segs:
    m = int(dur * FPS)
    for i in range(m):
        u = i / max(m - 1, 1)
        if kind == 'c':
            k, s = 0, S0
        elif kind == 'a':
            k, s = ease(u), S0 - 0.03 * u
        elif kind == 'z':
            k, s = 1, (S0 - 0.03) + (1.0 - (S0 - 0.03)) * ease(u)
        else:
            k, s = 1, 1.0 - 0.02 * u
        ty = 0 if kind in 'ca' else (130 * ease(u) if kind == 'z' else 130)
        img = zoom(aged_wall(k, n), s, ty)
        if kind == 'z':
            img = caption(img, 'Un día, esta noche\nserá una foto.', ease((u - 0.75) / 0.25), 262)
        if kind == 'h':
            img = caption(img, 'Un día, esta noche\nserá una foto.', 1, 262)
        cv2.imwrite(f'mid/{n:04d}.jpg', img, [cv2.IMWRITE_JPEG_QUALITY, 93])
        n += 1
print('mid frames', n)
