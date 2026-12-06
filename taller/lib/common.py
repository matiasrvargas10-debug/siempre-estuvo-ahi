import math, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
F = "/home/claude/fonts/"
def font(name, size): return ImageFont.truetype(F + name, size)
TITLE = lambda s: font("Fraunces-Bold.ttf", s)
BODY = lambda s: font("Inter-SemiBold.ttf", s)
HEAVY = lambda s: font("Inter-ExtraBold.ttf", s)
ORANGE = (240, 150, 120)
CREMA=(243,235,221); LADRILLO=(181,69,47); OSCURO=(42,30,23)
WHITE = (255, 255, 255)

def load(p):
    return Image.open(p).convert("RGB")
def ease(x): x = max(0, min(1, x)); return x * x * (3 - 2 * x)

def kenburns(img, p, z0=1.0, z1=1.12, fx=0.5, fy=0.5):
    """cover-crop img to 9:16 and zoom from z0 to z1 by progress p"""
    iw, ih = img.size
    base = max(W / iw, H / ih)
    z = base * (z0 + (z1 - z0) * p)
    cw, ch = W / z, H / z
    cx = fx * iw; cy = fy * ih
    x0 = min(max(cx - cw / 2, 0), iw - cw); y0 = min(max(cy - ch / 2, 0), ih - ch)
    return img.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.LANCZOS)

def shade(frame, top=0.55, bottom=0.6):
    g = np.zeros((H, 1), np.float32)
    y = np.linspace(0, 1, H)[:, None]
    a = np.clip((0.38 - y) / 0.38, 0, 1) * top + np.clip((y - 0.55) / 0.45, 0, 1) * bottom
    arr = np.asarray(frame).astype(np.float32) * (1 - a[..., None] * np.ones((1, W, 1)))
    return Image.fromarray(arr.astype(np.uint8))

def text_c(d, y, s, f, fill=WHITE, stroke=0, alpha=255):
    w = d.textlength(s, font=f)
    d.text(((W - w) / 2, y), s, font=f, fill=fill + (alpha,), stroke_width=stroke, stroke_fill=(0, 0, 0, alpha))

def wrap(d, s, f, maxw):
    words, lines, cur = s.split(), [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if d.textlength(t, font=f) <= maxw: cur = t
        else: lines.append(cur); cur = w_
    lines.append(cur); return lines

def caption(base, lines_spec, a=1.0):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    for (y, s, f, col) in lines_spec:
        for i, ln in enumerate(wrap(d, s, f, W - 140)):
            text_c(d, y + i * int(f.size * 1.15), ln, f, col, stroke=max(2, f.size // 22), alpha=int(255 * a))
    base = base.convert("RGBA"); base.alpha_composite(ov); return base.convert("RGB")

def credit(fr, s):
    return credit_txt(fr, s)

def box(fr, y, lines, a=1.0):
    """crema label box with mixed lines [(text,font,color)]"""
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    hs=[int(f.size*1.18) for (_,f,_) in lines]; ws=[d.textlength(s,font=f) for (s,f,_) in lines]
    bw=max(ws)+90; bh=sum(hs)+60; x0=(W-bw)/2
    d.rounded_rectangle((x0,y,x0+bw,y+bh),26,fill=CREMA+(int(235*a),))
    yy=y+26
    for (s,f,c),h,w in zip(lines,hs,ws):
        d.text(((W-w)/2,yy),s,font=f,fill=c+(int(255*a),)); yy+=h
    fr=fr.convert("RGBA"); fr.alpha_composite(ov); return fr.convert("RGB")

def pan(img,p):
    iw,ih=img.size; z=H/ih; cw=W/z
    x0=(iw-cw)*(0.15+0.7*p)
    return img.crop((int(x0),0,int(x0+cw),ih)).resize((W,H),Image.LANCZOS)

def follow_button(fr, t0, t):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    p = t - t0
    bw, bh = 520, 130; x0, y0 = (W - bw) / 2, 1180
    clicked = p > 1.4
    col = (60, 60, 60, 255) if clicked else (0, 149, 246, 255)
    sc = 0.92 if 1.25 < p < 1.45 else 1.0
    bx0 = x0 + bw * (1 - sc) / 2; by0 = y0 + bh * (1 - sc) / 2
    d.rounded_rectangle((bx0, by0, bx0 + bw * sc, by0 + bh * sc), 28, fill=col)
    s = "Siguiendo ✓" if clicked else "Seguir"
    f = HEAVY(56); tw = d.textlength(s, font=f)
    d.text(((W - tw) / 2, by0 + bh * sc / 2 - 36), s, font=f, fill=WHITE)
    # hand cursor (circle tap)
    hx = W / 2 + 330 - 120 * ease(p / 1.2); hy = y0 + 300 - 190 * ease(p / 1.2)
    r = 34 if not (1.25 < p < 1.5) else 26
    d.ellipse((hx - r, hy - r, hx + r, hy + r), fill=(255, 255, 255, 230), outline=(0, 0, 0, 200), width=4)
    if 1.3 < p < 1.9:
        rr = 40 + (p - 1.3) * 200; a = int(255 * (1 - (p - 1.3) / 0.6))
        d.ellipse((hx - rr, hy - rr, hx + rr, hy + rr), outline=(255, 255, 255, a), width=6)
    fr = fr.convert("RGBA"); fr.alpha_composite(ov); return fr.convert("RGB")



import json, os
BG_CREMA = CREMA
def load_fit(p, maxw=2400):
    im = Image.open(p).convert("RGB")
    if im.width > maxw: im = im.resize((maxw, int(im.height * maxw / im.width)), Image.LANCZOS)
    return im

def timeline(folder, gap=0.45, lead=0.35, tail=3.4):
    d = json.load(open(f"{folder}/aud/durs.json"))
    starts = []; t = lead
    for x in d: starts.append(t); t += x + gap
    end_voice = starts[-1] + d[-1]
    total = end_voice + tail
    return d, starts, total

def credit_txt(fr, s):
    if not s: return fr
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    f = BODY(26); w = d.textlength(s, font=f)
    d.text((W - w - 36, H - 70), s, font=f, fill=(255, 255, 255, 200), stroke_width=2, stroke_fill=(0, 0, 0, 160))
    fr = fr.convert("RGBA"); fr.alpha_composite(ov); return fr.convert("RGB")

def warm(fr, k=0.25, col=(255, 170, 80)):
    a = np.asarray(fr).astype(np.float32); c = np.array(col, np.float32)
    return Image.fromarray(np.clip(a * (1 - k) + (a / 255.0) * c * k * 1.2, 0, 255).astype(np.uint8))

def bokeh(fr, t, n=40, seed=1, cols=((255, 200, 120), (255, 120, 90), (255, 230, 170)), alpha=110):
    rng = np.random.default_rng(seed)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    for i in range(n):
        x = rng.uniform(0, W); y = rng.uniform(0, H); r = rng.uniform(18, 60); sp = rng.uniform(8, 30); ph = rng.uniform(0, 6.28)
        yy = (y - t * sp) % H; tw = 0.6 + 0.4 * math.sin(t * 2 + ph)
        c = cols[i % len(cols)]
        d.ellipse((x - r, yy - r, x + r, yy + r), fill=c + (int(alpha * tw),))
    ov = ov.filter(ImageFilter.GaussianBlur(10))
    fr = fr.convert("RGBA"); fr.alpha_composite(ov); return fr.convert("RGB")

def water(fr, t, level=0.75, a=0.45):
    """animated translucent water band from bottom; level=fraction of height where surface is"""
    arr = np.asarray(fr).astype(np.float32)
    y = np.arange(H)[:, None]; x = np.arange(W)[None, :]
    surf = H * level + 18 * np.sin(x / 90.0 + t * 2.2) + 8 * np.sin(x / 37.0 - t * 3.1)
    m = np.clip((y - surf) / 25.0, 0, 1)[..., None] * a
    blue = np.array([40, 110, 170], np.float32)
    shim = (0.85 + 0.15 * np.sin(y / 14.0 + t * 4 + x / 60.0))[..., None]
    out = arr * (1 - m) + blue * shim * m
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))

def crema_bg():
    return Image.new("RGB", (W, H), CREMA)

def encode(frame_fn, total, out="video.mp4"):
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for n in range(int(total * FPS)):
        p.stdin.write(frame_fn(n / FPS).tobytes())
    p.stdin.close(); p.wait()

def mix(folder, starts, total, out, click_t=None, music_vol=0.18):
    n = len(starts)
    ins = ' '.join(f'-i aud/s{i}.wav' for i in range(n))
    fc = ';'.join(f'[{i+1}]adelay={int(starts[i]*1000)}|{int(starts[i]*1000)}[a{i}]' for i in range(n))
    fc += ';' + ''.join(f'[a{i}]' for i in range(n)) + f'amix=inputs={n}:normalize=0,aformat=channel_layouts=stereo[v];[{n+1}]atrim=0:{total:.2f},volume={music_vol}[m]'
    extra = ''
    if click_t is not None:
        fc += f';[{n+2}]adelay={int(click_t*1000)}|{int(click_t*1000)},volume=0.5[c];[v][m][c]amix=inputs=3:normalize=0'
        extra = '-i /home/claude/lib/click.wav'
    else:
        fc += ';[v][m]amix=inputs=2:normalize=0'
    fc += ',loudnorm=I=-14:TP=-1.5:LRA=11[a]'
    cmd = f'cd {folder} && ffmpeg -y -v error -i video.mp4 {ins} -i aud/music.wav {extra} -filter_complex "{fc}" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -t {total:.2f} {out}'
    subprocess.run(cmd, shell=True, check=True)

def music(folder, T, chords, seed=3, pulse=True, out="aud/music.wav", bright=False):
    import wave
    sr = 44100; t = np.arange(int(sr * T)) / sr
    note = lambda f: 440 * 2 ** ((f - 69) / 12)
    o = np.zeros_like(t); seg = T / 8
    for k in range(8):
        ch = chords[k % len(chords)]; s = int(k * seg * sr); e = int(min((k + 1) * seg + 1.5, T) * sr)
        tt = t[s:e] - t[s]; env = np.minimum(1, tt / 1.2) * np.minimum(1, (tt[-1] - tt) / 1.5 + 1e-9)
        sig = sum(np.sin(2 * np.pi * note(n) * tt + 0.3 * np.sin(2 * np.pi * 0.2 * tt)) * (0.5 if n < 50 else 0.25) for n in ch)
        if bright:  # little bell arpeggio
            for j, n in enumerate(ch[2:]):
                for rep in range(int(seg / 1.0)):
                    st = rep * 1.0 + j * 0.25
                    m = (tt >= st) & (tt < st + 0.9); x = tt[m] - st
                    sig[m] += 0.18 * np.sin(2 * np.pi * note(n + 12) * x) * np.exp(-x * 5)
        o[s:e] += sig * env
    if pulse: o += np.sin(2 * np.pi * note(33) * t) * np.exp(-((t % 1.25)) * 4) * 0.5
    o = np.convolve(o, np.ones(8) / 8, 'same'); o /= np.abs(o).max(); o *= 0.9
    o *= np.minimum(1, (T - t) / 2) * np.minimum(1, t / 1.0)
    st = np.stack([o, np.roll(o, 300)], 1)
    w = wave.open(f"{folder}/{out}", 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((st * 32767).astype(np.int16).tobytes()); w.close()
