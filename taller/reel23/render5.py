import subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
F = "/home/claude/w/fonts/"
def font(n, s): return ImageFont.truetype(F + n, s)
TITLE = lambda s: font("Fraunces-Bold.ttf", s)
BODY = lambda s: font("Inter-SemiBold.ttf", s)
HEAVY = lambda s: font("Inter-ExtraBold.ttf", s)
CREMA = (243, 235, 221); LADRILLO = (181, 69, 47); OSCURO = (42, 30, 23); WHITE = (255, 255, 255)
CX = 495          # centro horizontal dentro de la zona segura (deja ~150 px a la derecha)
MAXW = 840

def load(p, m=2600):
    im = Image.open(p).convert("RGB"); im.thumbnail((m, m), Image.LANCZOS); return im
IMG = {k: load(f"k{k}.jpg") for k in range(1, 7)}
IMG["p"] = load("plano_1894.jpg")
for _n in (17, 18, 63, 64, 84): IMG[f"n{_n}"] = load(f"n{_n}.jpg")
_pp = IMG["p"]; _pad = Image.new("RGB", (_pp.width, _pp.height + 330)); _pad.paste(_pp, (0, 0))
_pad.paste(_pp.crop((0, _pp.height - 330, _pp.width, _pp.height)).transpose(Image.FLIP_TOP_BOTTOM), (0, _pp.height))
IMG["s"] = _pad
CRED = {1: "Casa natal (El Carreró, 39) · Foto: Martinge636 · CC BY-SA 4.0",
        2: "Casa Coll i Regàs · Foto: Enric · CC BY-SA 4.0",
        3: "Casa Coll i Regàs · Foto: Enric · CC BY-SA 4.0",
        4: "Casa de les Punxes · Foto: CasaPunxes · CC BY-SA 4.0",
        5: "Casa de les Punxes · Foto: Mutari · dominio público",
        6: "Monumento a Puig i Cadafalch · Foto: Joandrés · CC BY-SA 4.0",
        "s": "Plano de cloacas de Mataró, 1894 · Wikimedia Commons · dominio público",
        "n17": "Casa Coll i Regàs · Foto: Siempre estuvo ahí", "n18": "Casa Coll i Regàs · Foto: Siempre estuvo ahí", "n63": "Casa Coll i Regàs · Foto: Siempre estuvo ahí", "n64": "Casa Coll i Regàs · Foto: Siempre estuvo ahí", "n84": "Casa Coll i Regàs · Foto: Siempre estuvo ahí",
        "p": "Plano de cloacas de Mataró, 1894 · Wikimedia Commons · dominio público"}

def ease(x): x = max(0, min(1, x)); return x * x * (3 - 2 * x)

def kenburns(img, p, z0=1.0, z1=1.12, fx=0.5, fy=0.5):
    iw, ih = img.size
    base = max(W / iw, H / ih)
    z = base * (z0 + (z1 - z0) * ease(p) * 0.5 + (z1 - z0) * p * 0.5)
    cw, ch = W / z, H / z
    if isinstance(fx, tuple): fx = fx[0] + (fx[1] - fx[0]) * ease(p)
    x0 = min(max(fx * iw - cw / 2, 0), iw - cw); y0 = min(max(fy * ih - ch / 2, 0), ih - ch)
    return img.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch))

def shade(fr, top=0.35, bottom=0.35):
    y = np.linspace(0, 1, H, dtype=np.float32)[:, None]
    a = np.clip((0.38 - y) / 0.38, 0, 1) * top + np.clip((y - 0.55) / 0.45, 0, 1) * bottom
    return Image.fromarray((np.asarray(fr) * (1 - a)[..., None]).astype(np.uint8))

def box(fr, y, lines, a=1.0):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    L = []
    for s, f, c in lines:
        while d.textlength(s, font=f) > MAXW - 90: f = font(f.path.split("/")[-1], f.size - 2)
        L.append((s, f, c))
    hs = [int(f.size * 1.18) for (_, f, _) in L]; ws = [d.textlength(s, font=f) for (s, f, _) in L]
    bw = max(ws) + 90; bh = sum(hs) + 60; x0 = CX - bw / 2
    d.rounded_rectangle((x0, y, x0 + bw, y + bh), 26, fill=CREMA + (int(235 * a),))
    yy = y + 26
    for (s, f, c), h, w in zip(L, hs, ws):
        d.text((CX - w / 2, yy), s, font=f, fill=c + (int(255 * a),)); yy += h
    fr = fr.convert("RGBA"); fr.alpha_composite(ov); return fr.convert("RGB")

def credit(fr, k):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    d.text((44, 1478), CRED[k], font=BODY(24), fill=(255, 255, 255, 200), stroke_width=1, stroke_fill=(0, 0, 0, 120))
    fr = fr.convert("RGBA"); fr.alpha_composite(ov); return fr.convert("RGB")

def follow_button(fr, t0, t):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    p = t - t0
    bw, bh = 520, 130; x0, y0 = CX - bw / 2, 1270
    clicked = p > 1.4
    col = (60, 60, 60, 255) if clicked else (0, 149, 246, 255)
    sc = 0.92 if 1.25 < p < 1.45 else 1.0
    bx0 = x0 + bw * (1 - sc) / 2; by0 = y0 + bh * (1 - sc) / 2
    d.rounded_rectangle((bx0, by0, bx0 + bw * sc, by0 + bh * sc), 28, fill=col)
    s = "Siguiendo ✓" if clicked else "Seguir"
    f = HEAVY(56); tw = d.textlength(s, font=f)
    d.text((CX - tw / 2, by0 + bh * sc / 2 - 36), s, font=f, fill=WHITE)
    hx = CX + 300 - 120 * ease(p / 1.2); hy = y0 + 300 - 190 * ease(p / 1.2)
    r = 34 if not (1.25 < p < 1.5) else 26
    d.ellipse((hx - r, hy - r, hx + r, hy + r), fill=(255, 255, 255, 230), outline=(0, 0, 0, 200), width=4)
    if 1.3 < p < 1.9:
        rr = 40 + (p - 1.3) * 200; al = int(255 * (1 - (p - 1.3) / 0.6))
        d.ellipse((hx - rr, hy - rr, hx + rr, hy + rr), outline=(255, 255, 255, al), width=6)
    fr = fr.convert("RGBA"); fr.alpha_composite(ov); return fr.convert("RGB")

# cortes (inicio, imagen, zoom) — ninguno dura más de 3 s
CUTS = [
    (0.00, "n84", dict(z0=1.0, z1=1.08, fx=0.5, fy=0.5)),
    (2.80, 1, dict(z0=1.0, z1=1.10, fx=0.5, fy=0.35)),
    (5.60, 1, dict(z0=1.15, z1=1.30, fx=0.5, fy=0.25)),
    (8.00, 1, dict(z0=1.6, z1=1.8, fx=0.38, fy=0.47)),
    (10.40, 1, dict(z0=1.25, z1=1.4, fx=0.62, fy=0.78)),
    (12.87, "p", dict(z0=1.0, z1=1.12, fx=0.30, fy=0.45)),
    (15.37, "p", dict(z0=1.3, z1=1.5, fx=0.22, fy=0.40)),
    (17.30, "s", dict(z0=1.40, z1=1.48, fx=(0.66, 0.85), fy=0.652)),
    (19.13, "n64", dict(z0=1.0, z1=1.08, fx=0.55, fy=0.5)),
    (21.50, "n18", dict(z0=1.9, z1=2.05, fx=0.17, fy=0.72)),
    (23.90, "n84", dict(z0=1.35, z1=1.5, fx=0.5, fy=0.55)),
    (26.20, 4, dict(z0=1.0, z1=1.10, fx=0.55, fy=0.5)),
    (28.80, 5, dict(z0=1.0, z1=1.10, fx=0.5, fy=0.35)),
    (31.46, "n17", dict(z0=1.0, z1=1.08, fx=0.45, fy=0.5)),
    (34.16, 6, dict(z0=1.0, z1=1.08, fx=0.5, fy=0.5)),
    (35.70, 6, dict(z0=1.45, z1=1.6, fx=0.47, fy=0.22)),
    (37.28, "n63", dict(z0=1.6, z1=1.7, fx=0.5, fy=0.33)),
    (39.74, "n84", dict(z0=1.12, z1=1.2, fx=0.5, fy=0.42)),
    (42.20, "n63", dict(z0=1.0, z1=1.06, fx=0.45, fy=0.5)),
]
TOTAL = 44.65
ENDS = [c[0] for c in CUTS[1:]] + [TOTAL]
# escenas de voz (para textos)
SCN = [0.0, 5.60, 12.87, 19.13, 26.20, 31.46, 37.28, 39.74]
_cache = {}
from PIL import ImageFilter
_bgS = None
def sig_shot(p):
    global _bgS
    if _bgS is None:
        _bgS = kenburns(IMG["p"], 0, 1.0, 1.0, 0.75, 0.6).filter(ImageFilter.GaussianBlur(28))
        _bgS = Image.fromarray((np.asarray(_bgS) * 0.55).astype(np.uint8))
    src = IMG["p"]; sx = src.width / 1920
    cw = (900 - 140 * ease(p)) * sx; ch = cw * 0.62
    cx = (1440 + 40 * p) * sx; cy = min(1040 * sx, src.height - ch / 2)
    fg = src.resize((1000, int(1000 * 0.62)), Image.BILINEAR, box=(cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2))
    fr = _bgS.copy(); x0 = CX - 500; y0 = 900 - fg.height // 2
    sh = Image.new("RGBA", (fg.width + 40, fg.height + 40), (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle((20, 20, fg.width + 20, fg.height + 20), fill=(0, 0, 0, 140))
    sh = sh.filter(ImageFilter.GaussianBlur(12)); fr = fr.convert("RGBA"); fr.alpha_composite(sh, (x0 - 14, y0 - 6)); fr = fr.convert("RGB")
    fr.paste(fg, (x0, y0)); return fr

def bg(i, t):
    s, k, z = CUTS[i]; e = ENDS[i]
    if k == "s": return sig_shot((t - s) / (e - s))
    return shade(kenburns(IMG[k], (t - s) / (e - s), **z))

def card(fr, lines, a=1.0, bottom=1730):
    """tarjeta compacta abajo a la izquierda; lines = [(texto, fuente, color, alfa_linea)]"""
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    L = []
    for s_, f, c, la in lines:
        while d.textlength(s_, font=f) > 780: f = font(f.path.split("/")[-1], f.size - 2)
        L.append((s_, f, c, la))
    hs = [int(f.size * 1.2) for (_, f, _, _) in L]; ws = [d.textlength(s_, font=f) for (s_, f, _, _) in L]
    bw = max(ws) + 64; bh = sum(hs) + 40; x0 = 56; y0 = bottom - bh
    d.rounded_rectangle((x0, y0, x0 + bw, bottom), 22, fill=CREMA + (int(228 * a),))
    d.rectangle((x0, y0 + 18, x0 + 7, bottom - 18), fill=LADRILLO + (int(255 * a),))
    yy = y0 + 18
    for (s_, f, c, la), h in zip(L, hs):
        d.text((x0 + 34, yy), s_, font=f, fill=c + (int(255 * a * la),)); yy += h
    fr = fr.convert("RGBA"); fr.alpha_composite(ov); return fr.convert("RGB")

def credit(fr, k):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    f = BODY(24); d.text((W - d.textlength(CRED[k], font=f) - 36, H - 62), CRED[k], font=f, fill=(255, 255, 255, 190), stroke_width=1, stroke_fill=(0, 0, 0, 140))
    fr = fr.convert("RGBA"); fr.alpha_composite(ov); return fr.convert("RGB")

def frame(t):
    i = max(j for j, c in enumerate(CUTS) if t >= c[0])
    s, k, _ = CUTS[i]
    fr = bg(i, t)
    if i > 0 and t - s < 0.3: fr = Image.blend(bg(i - 1, s - 0.001), fr, ease((t - s) / 0.3))
    sc = max(j for j, v in enumerate(SCN) if t >= v); ss = SCN[sc]
    a = ease((t - ss) / 0.4); T = TITLE; B = BODY
    def ap(t0): return ease((t - t0) / 0.3) if t > t0 else 0.0
    if sc == 0:
        fr = card(fr, [("23 de diciembre", B(40), OSCURO, 1), ("hace 70 años", T(64), LADRILLO, 1)] +
                  ([("moría uno de los vecinos", B(36), OSCURO, ap(2.5)), ("más famosos de Mataró", B(36), OSCURO, ap(2.5))] if t > 2.5 else []), 1.0)
    elif sc == 1:
        fr = card(fr, [("Josep", B(40), OSCURO, 1), ("Puig i Cadafalch", T(64), LADRILLO, 1), ("Mataró, 1867", B(36), OSCURO, 1)] +
                  ([("Nació en El Carreró, 39", B(36), OSCURO, ap(7.5))] if t > 7.5 else []), a)
    elif sc == 2:
        if t < 15.37:
            fr = card(fr, [("Arquitecto municipal", T(58), LADRILLO, 1), ("de Mataró, 1892-1896", B(36), OSCURO, 1)], a)
        else:
            lines = [("Tapas de alcantarilla", T(58), LADRILLO, 1), ("proyecto de 1894", B(40), OSCURO, 1)]
            if t < 17.30: lines.append(("Diseñó el mercado cubierto y la red de cloacas", B(32), OSCURO, 1))
            fr = card(fr, lines, ap(15.37))
    elif sc == 3:
        fr = card(fr, [("En Mataró", B(36), OSCURO, 1), ("Casa Coll i Regàs", T(62), LADRILLO, 1), ("Carrer d'Argentona, 55", B(36), OSCURO, 1)], a)
    elif sc == 4:
        fr = card(fr, [("En Barcelona", B(36), OSCURO, 1), ("Casa de les Punxes", T(62), LADRILLO, 1), ("Avinguda Diagonal", B(36), OSCURO, 1)], a)
    elif sc == 5:
        if t < 34.16:
            fr = card(fr, [("70 años después", T(62), LADRILLO, 1), ("sus edificios siguen ahí…", B(38), OSCURO, 1)], a)
        else:
            fr = card(fr, [("Hecha por el escultor", B(38), OSCURO, 1), ("Manuel Cusachs", T(62), LADRILLO, 1)], ap(34.16))
    elif sc == 6:
        fr = card(fr, [("Y tú…", B(44), OSCURO, 1), ("¿te habías fijado?", T(66), LADRILLO, 1), ("Sí o no", B(40), OSCURO, 1)], a)
    elif sc == 7:
        fr = card(fr, [("Síguenos", T(70), OSCURO, 1), ("para más historias que", B(40), LADRILLO, 1), ("siempre estuvieron ahí", B(40), LADRILLO, 1)], a)
        fr = follow_button(fr, ss, t)
    return credit(fr, k)

if __name__ == "__main__":
    if sys.argv[1:2] == ["stills"]:
        for tt in map(float, sys.argv[2:]): frame(tt).save(f"st_{tt:05.2f}.jpg", quality=85)
        sys.exit()
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", "old_audio.m4a", "-map", "0:v", "-map", "1:a", "-c:a", "copy",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-shortest", "-movflags", "+faststart",
                          "puig_i_cadafalch_v5.mp4"], stdin=subprocess.PIPE)
    for n in range(int(TOTAL * FPS)):
        p.stdin.write(frame(n / FPS).tobytes())
    p.stdin.close(); p.wait()
