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
IMG = {k: load(f"img/k{k}.jpg") for k in range(1,6)}
CRED = {
    1: "Casa natal (El Carreró, 39) · Foto: Martinge636 · CC BY-SA 4.0", 2: "Casa Coll i Regàs · Foto: Enric · CC BY-SA 4.0",
    3: "Casa Coll i Regàs · Foto: Enric · CC BY-SA 4.0", 4: "Casa de les Punxes · Foto: CasaPunxes · CC BY-SA 4.0", 5: "Casa de les Punxes · Foto: Mutari · dominio público",
}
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

def credit(fr, k):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    s = CRED[k]; f = BODY(26); w = d.textlength(s, font=f)
    d.text((W - w - 36, H - 70), s, font=f, fill=(255, 255, 255, 190))
    fr = fr.convert("RGBA"); fr.alpha_composite(ov); return fr.convert("RGB")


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


SC = [
    (0.00, 5.60, 1, dict(z0=1.0, z1=1.12, fx=0.5, fy=0.4)),
    (5.60, 12.87, 1, dict(z0=1.2, z1=1.35, fx=0.5, fy=0.6)),
    (12.87, 19.13, 3, dict(z0=1.0, z1=1.1, fx=0.5, fy=0.55)),
    (19.13, 26.20, 2, dict(z0=1.0, z1=1.12, fx=0.5, fy=0.45)),
    (26.20, 31.46, 4, dict(z0=1.0, z1=1.1, fx=0.55, fy=0.5)),
    (31.46, 37.28, 5, dict(z0=1.0, z1=1.1, fx=0.5, fy=0.35)),
    (37.28, 39.74, 2, dict(z0=1.15, z1=1.22, fx=0.5, fy=0.35)),
    (39.74, 44.65, 2, dict(z0=1.22, z1=1.28, fx=0.5, fy=0.35)),
]
TOTAL = 44.65
def bg(i,t):
    s,e,k,z=SC[i]; p=(t-s)/(e-s)
    return shade(kenburns(IMG[k],p,**z),0.35,0.35)

def frame(t):
    i=max(j for j,(s,_,_,_) in enumerate(SC) if t>=s)
    s,e,k,z=SC[i]
    fr=bg(i,t)
    if i>0 and t-s<0.4: fr=Image.blend(bg(i-1,s-0.001),fr,(t-s)/0.4)
    a=ease((t-s)/0.4); T=TITLE; B=BODY
    if i==0:
        fr=box(fr,180,[("23 de diciembre",T(80),OSCURO),("hace 70 años",T(100),LADRILLO)])
        if t>2.5: fr=box(fr,1400,[("moría uno de los vecinos",B(50),OSCURO),("más famosos de Mataró",B(50),OSCURO)],ease((t-2.5)/0.3))
    elif i==1:
        fr=box(fr,180,[("Josep",T(80),OSCURO),("Puig i Cadafalch",T(92),LADRILLO),("Mataró, 1867",B(54),OSCURO)],a)
        if t>7.50: fr=box(fr,1400,[("Nació en El Carreró, 39",T(64),OSCURO)],ease((t-7.50)/0.3))
    elif i==2:
        fr=box(fr,180,[("Arquitecto municipal",T(76),LADRILLO),("de Mataró",T(76),OSCURO)],a)
        if t>15.37: fr=box(fr,1380,[("Diseñó el mercado cubierto",B(50),OSCURO),("y la red de cloacas",B(50),OSCURO)],ease((t-15.37)/0.3))
    elif i==3:
        fr=box(fr,180,[("En Mataró:",B(54),OSCURO),("Casa Coll i Regàs",T(86),LADRILLO)],a)
        fr=box(fr,1400,[("Carrer d'Argentona, 55",T(64),OSCURO)],a)
    elif i==4:
        fr=box(fr,180,[("En Barcelona:",B(54),OSCURO),("Casa de les Punxes",T(86),LADRILLO)],a)
        fr=box(fr,1400,[("Avinguda Diagonal",T(64),OSCURO)],a)
    elif i==5:
        fr=box(fr,180,[("70 años después",T(86),LADRILLO),("sus edificios siguen ahí…",B(52),OSCURO)],a)
        if t>34.16: fr=box(fr,1380,[("aunque pasemos sin mirarlos",B(50),OSCURO)],ease((t-34.16)/0.3))
    elif i==6:
        fr=box(fr,200,[("Y tú…",T(90),OSCURO),("¿te habías fijado?",T(80),LADRILLO)],a)
        fr=box(fr,1420,[("Sí o no",HEAVY(72),OSCURO)],a)
    elif i==7:
        fr=box(fr,300,[("Síguenos",T(110),OSCURO),("para más historias",T(70),LADRILLO),("de Mataró",T(70),LADRILLO)],a)
        fr=follow_button(fr,s,t)
    return credit(fr,k)

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "stills":
        for tt in map(float, sys.argv[2:]):
            frame(tt).save(f"still_{tt:05.1f}.jpg", quality=85)
        sys.exit()
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "video.mp4"], stdin=subprocess.PIPE)
    for n in range(int(TOTAL * FPS)):
        p.stdin.write(frame(n / FPS).tobytes())
    p.stdin.close(); p.wait()
