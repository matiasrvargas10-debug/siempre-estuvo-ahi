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
INS = [(20.0, 23.6, 'p4'), (27.0, 29.6, 'p3')]
def ins_frame(kind, t, s, e):
    p = (t - s) / (e - s); a = ease((t - s) / 0.4)
    if kind == 'p4':
        fr = framed(P4, p, 1.0, 1.1)
        fr = box(fr, 230, [("PANÓPTICO", TITLE(84), LAD), ("el primero de España", TITLE(52), OSC)], a)
        fr = box(fr, 1450, [("Parte semicircular", BODY(48), OSC)], a)
    else:
        fr = framed(P3, p, 1.0, 1.12)
        fr = box(fr, 230, [("Cárcel hasta", BODY(52), OSC), ("1967", TITLE(110), LAD)], a)
        fr = box(fr, 1400, [("Grafiti de un preso", TITLE(60), OSC)], a)
    return credit_txt(fr, CR)

def orig(t): return load(FR[min(N - 1, int(round(t * 30)))])

def frame(t):
    for s, e, k in INS:
        if s <= t < e:
            fr = ins_frame(k, t, s, e)
            if t - s < 0.3: fr = Image.blend(orig(s), fr, (t - s) / 0.3)
            return fr
        if e <= t < e + 0.3:
            return Image.blend(ins_frame(k, e - 0.001, s, e), orig(t), (t - e) / 0.3)
    return orig(t)

if __name__ == "__main__":
    TOTAL = N / 30
    if sys.argv[1:2] == ['stills']:
        for tt in map(float, sys.argv[2:]): frame(tt).save(f"{F}/still_{tt:05.1f}.jpg", quality=80)
        sys.exit()
    encode(frame, TOTAL, f"{F}/video.mp4")
    subprocess.run(f'cd {F} && ffmpeg -y -v error -i video.mp4 -i preso_mataro.mp4 -map 0:v -map 1:a -c:v copy -c:a copy -shortest preso_mataro_v2.mp4', shell=True, check=True)
