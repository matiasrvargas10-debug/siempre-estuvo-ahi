import math, json, subprocess, sys, random
import numpy as np
import cairocffi as cairo
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
CREMA = (0xF3, 0xEB, 0xDD); ROJO = (0xB5, 0x45, 0x2F); OSCURO = (0x2A, 0x1E, 0x17)
def c(hexs, a=1.0):
    h = hexs.lstrip('#'); return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, a)
GOLD = '#F6C66B'; GOLD2 = '#FFE3A3'; NAVY = '#16203A'; WOOD = '#7A4A2B'; SIL = '#2A1E17'

F = "/home/claude/w/fonts/"
def font(n, s): return ImageFont.truetype(F + n, s)
TITLE = lambda s: font("Fraunces-Bold.ttf", s)
BODY = lambda s: font("Inter-SemiBold.ttf", s)
HEAVY = lambda s: font("Inter-ExtraBold.ttf", s)

def ease(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)

# ---------- helpers cairo ----------
def fill(ctx, col): ctx.set_source_rgba(*c(col) if isinstance(col, str) else col); ctx.fill()
def rect(ctx, x, y, w, h, col): ctx.rectangle(x, y, w, h); fill(ctx, col)
def rrect(ctx, x, y, w, h, r, col):
    ctx.new_sub_path(); ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0); ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi); ctx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); ctx.close_path(); fill(ctx, col)
def circ(ctx, x, y, r, col): ctx.arc(x, y, r, 0, 2 * math.pi); fill(ctx, col)
def ell(ctx, x, y, rx, ry, col):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore(); fill(ctx, col)
def poly(ctx, pts, col):
    ctx.move_to(*pts[0]); [ctx.line_to(*p) for p in pts[1:]]; ctx.close_path(); fill(ctx, col)
def glow(ctx, x, y, r, col, a=0.6):
    g = cairo.RadialGradient(x, y, 0, x, y, r); cc = c(col)
    g.add_color_stop_rgba(0, cc[0], cc[1], cc[2], a); g.add_color_stop_rgba(1, cc[0], cc[1], cc[2], 0)
    ctx.set_source(g); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.fill()
def vgrad(ctx, x, y, w, h, c1, c2):
    g = cairo.LinearGradient(0, y, 0, y + h); a, b = c(c1), c(c2)
    g.add_color_stop_rgba(0, *a); g.add_color_stop_rgba(1, *b); ctx.set_source(g); ctx.rectangle(x, y, w, h); ctx.fill()
def line(ctx, x1, y1, x2, y2, col, w):
    ctx.set_source_rgba(*c(col)); ctx.set_line_width(w); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.move_to(x1, y1); ctx.line_to(x2, y2); ctx.stroke()

def person(ctx, x, y, s, col=SIL, coat=False, scarf=None, hat=False):
    """silueta de pie: x centro, y pies"""
    hh = 300 * s
    if coat: poly(ctx, [(x - 70 * s, y), (x - 48 * s, y - hh * 0.78), (x + 48 * s, y - hh * 0.78), (x + 70 * s, y)], col)
    else:
        poly(ctx, [(x - 52 * s, y - hh * 0.42), (x - 46 * s, y - hh * 0.78), (x + 46 * s, y - hh * 0.78), (x + 52 * s, y - hh * 0.42)], col)
        rect(ctx, x - 40 * s, y - hh * 0.45, 32 * s, hh * 0.45, col); rect(ctx, x + 8 * s, y - hh * 0.45, 32 * s, hh * 0.45, col)
    rrect(ctx, x - 48 * s, y - hh * 0.82, 96 * s, 60 * s, 26 * s, col)
    circ(ctx, x, y - hh * 0.9, 34 * s, col)
    if scarf: rrect(ctx, x - 40 * s, y - hh * 0.8, 80 * s, 20 * s, 9 * s, scarf); rect(ctx, x + 10 * s, y - hh * 0.8, 18 * s, 70 * s, scarf)
    if hat: rrect(ctx, x - 44 * s, y - hh * 0.99, 88 * s, 14 * s, 6 * s, col); rrect(ctx, x - 26 * s, y - hh * 1.06, 52 * s, 34 * s, 10 * s, col)

def bust(ctx, x, y, s, col=SIL):
    """silueta de hombros y cabeza (detrás de la mesa); y = línea de hombros"""
    rrect(ctx, x - 80 * s, y, 160 * s, 220 * s, 60 * s, col); circ(ctx, x, y - 30 * s, 52 * s, col)

STARS = [(random.Random(i).uniform(0, W), random.Random(i + 99).uniform(0, 700), random.Random(i + 7).uniform(1.2, 3)) for i in range(90)]

# ---------- escenas ----------
def building(ctx, p, lit=1.0, t=0):
    vgrad(ctx, 0, 0, W, H, '#0E1426', '#25304F')
    for i, (x, y, r) in enumerate(STARS):
        circ(ctx, x, y, r, (1, 0.95, 0.85, 0.35 + 0.35 * math.sin(t * 2 + i)))
    circ(ctx, 860, 230, 46, '#F3EBDD'); glow(ctx, 860, 230, 170, '#F3EBDD', 0.18)
    rect(ctx, 0, 1640, W, 280, '#141A2C')
    # edificio vecino
    rect(ctx, -40, 620, 200, 1100, '#2B2638'); rect(ctx, 930, 520, 220, 1200, '#2E283B')
    for yy in range(700, 1600, 170):
        rect(ctx, 30, yy, 70, 100, '#1E1A29'); rect(ctx, 975, yy - 60, 70, 100, '#1E1A29')
    # edificio principal
    rect(ctx, 170, 420, 740, 1260, '#4A3E4C'); rect(ctx, 150, 400, 780, 40, '#3A3040')
    cols = [250, 470, 690]; rows = [520, 780, 1040, 1300]
    for r_, yy in enumerate(rows):
        for k, xx in enumerate(cols):
            if (r_, k) == (1, 1): continue
            rect(ctx, xx, yy, 140, 190, '#221D2B'); rect(ctx, xx - 14, yy + 190, 168, 16, '#3A3040')
            for bx in range(int(xx - 6), int(xx + 150), 22): rect(ctx, bx, yy + 150, 5, 40, '#3A3040')
    # ventana encendida
    xx, yy = 470, 780
    if lit > 0:
        glow(ctx, xx + 70, yy + 95, 380, GOLD, 0.55 * lit)
        vgrad(ctx, xx, yy, 140, 190, '#FFE7AE', '#F0A84E')
        ctx.save(); ctx.rectangle(xx, yy, 140, 190); ctx.clip(); ctx.paint_with_alpha(0)
        poly(ctx, [(xx, yy), (xx + 40, yy), (xx + 22, yy + 190), (xx, yy + 190)], c('#B5452F', 0.85))
        poly(ctx, [(xx + 140, yy), (xx + 100, yy), (xx + 118, yy + 190), (xx + 140, yy + 190)], c('#B5452F', 0.85))
        poly(ctx, [(xx + 70, yy + 70), (xx + 46, yy + 150), (xx + 94, yy + 150)], c('#2F5D3A', 0.9))
        circ(ctx, xx + 70, yy + 66, 7, GOLD2)
        for j, (dx, dy) in enumerate([(58, 110), (82, 125), (64, 138), (76, 96)]):
            circ(ctx, xx + dx, yy + dy, 4, ('#FFE3A3' if (int(t * 3) + j) % 2 else '#FF8A5C'))
        ctx.restore()
        if lit < 1: rect(ctx, xx, yy, 140, 190, c('#221D2B', 1 - lit))
    else:
        rect(ctx, xx, yy, 140, 190, '#221D2B')
    rect(ctx, xx - 14, yy + 190, 168, 16, '#3A3040')
    for bx in range(int(xx - 6), int(xx + 150), 22): rect(ctx, bx, yy + 150, 5, 40, '#3A3040')
    # portal
    rrect(ctx, 470, 1520, 140, 160, 10, '#2A2232'); glow(ctx, 540, 1500, 60, GOLD, 0.5); circ(ctx, 540, 1500, 9, GOLD2)

def stairs(ctx, p, t=0):
    vgrad(ctx, 0, 0, W, H, '#5A3B2A', '#2F2018')
    glow(ctx, 820, 260, 700, GOLD, 0.55)
    poly(ctx, [(0, 1920), (0, 1500), (1080, 520), (1080, 1920)], '#6B4632')
    for i in range(14):
        x0 = -60 + i * 85; y0 = 1620 - i * 78
        poly(ctx, [(x0, y0), (x0 + 85, y0), (x0 + 85, y0 + 22), (x0, y0 + 22)], '#8C5E40')
        poly(ctx, [(x0, y0 + 22), (x0 + 85, y0 + 22), (x0 + 85, y0 + 100), (x0, y0 + 100)], '#5B3B2A')
    for i in range(15):
        x = -40 + i * 85; y = 1560 - i * 78; line(ctx, x, y, x, y - 260, '#3B2519', 10)
    line(ctx, -60, 1320, 1140, 220, '#3B2519', 26); line(ctx, -60, 1308, 1140, 208, '#9A6A45', 8)
    # vapor de cocina
    for k in range(4):
        ctx.set_source_rgba(1, 0.95, 0.85, 0.22); ctx.set_line_width(14); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        bx = 700 + k * 90; ctx.move_to(bx, 420)
        for j in range(1, 9): ctx.line_to(bx + 26 * math.sin(j * 0.9 + t * 2 + k), 420 - j * 45)
        ctx.stroke()
    # bolsa de pan subiendo
    u = ease(p); bx = 300 + 240 * u; by = 1180 - 220 * u
    ctx.save(); ctx.translate(bx, by); ctx.rotate(-0.08)
    ctx.save(); ctx.rotate(-0.35); rrect(ctx, 20, -330, 46, 300, 22, '#D9A55B')
    for j in range(4): line(ctx, 30, -300 + j * 60, 56, -280 + j * 60, '#B8823F', 6)
    ctx.restore()
    poly(ctx, [(-80, -110), (90, -110), (110, 160), (-100, 160)], '#C8A06A'); poly(ctx, [(-80, -110), (90, -110), (80, -80), (-70, -80)], '#B48A55')
    line(ctx, 5, -120, -330, -560, '#B5452F', 70); line(ctx, 5, -120, -60, -200, '#B5452F', 70)
    circ(ctx, 5, -118, 34, '#E7C7A3'); rrect(ctx, -20, -112, 50, 30, 12, '#C8A06A')
    ctx.restore()

def table(ctx, p, mode='then', t=0, full=False):
    then = mode == 'then'
    vgrad(ctx, 0, 0, W, H, '#7E3426' if then else '#3B3A4E', '#3A1A13' if then else '#1E1E2B')
    for yy in range(0, 1100, 110):
        for xx in range(0 if (yy // 110) % 2 else 55, W, 110):
            circ(ctx, xx, yy, 10, ('#9A4532' if then else '#4A4960'))
    # lámpara
    line(ctx, 540, 0, 540, 260, '#1A120E', 6); poly(ctx, [(430, 330), (650, 330), (600, 250), (480, 250)], '#E9B45C' if then else '#C9C3DA')
    glow(ctx, 540, 360, 760, GOLD if then else '#BFC6FF', 0.55 if then else 0.35)
    if full:
        for i, x in enumerate([150, 330, 520, 720, 910]):
            bust(ctx, x + 6 * math.sin(t * 2.2 + i), 860 + (i % 2) * 30, 1.05 + (i % 3) * 0.08, SIL)
        for i, x in enumerate([240, 430, 620, 820]):
            bust(ctx, x + 5 * math.sin(t * 1.8 + i), 760, 0.85, '#3B2A20')
    # mesa (vista frontal-alta)
    poly(ctx, [(60, 1020), (1020, 1020), (1100, 1460), (-20, 1460)], '#FBF6EC' if then else '#E6E3EC')
    # encaje
    col_l = '#F3EBDD' if then else '#D9D6E2'
    for i in range(-1, 24):
        x = i * 50; circ(ctx, x + 25, 1460, 25, col_l); circ(ctx, x + 25, 1462, 9, ('#3A1A13' if then else '#1E1E2B'))
    rect(ctx, -20, 1460, 1120, 40, col_l)
    for i in range(-1, 24):
        x = i * 50; circ(ctx, x + 25, 1500, 22, col_l); circ(ctx, x + 25, 1504, 6, ('#3A1A13' if then else '#1E1E2B'))
    rect(ctx, -20, 1520, 1120, 400, '#2A160F' if then else '#191925')
    for lx in (120, 960): rect(ctx, lx - 25, 1520, 50, 400, '#5A3420' if then else '#2E2C3D')
    # platos
    plates = [(200, 1120), (420, 1110), (660, 1110), (880, 1120), (300, 1300), (540, 1310), (780, 1300)]
    if not then: plates = [(300, 1300), (780, 1300), (540, 1130)]
    for x, y in plates:
        ell(ctx, x, y, 92, 38, '#E8DCC6' if then else '#CFCAD8'); ell(ctx, x, y, 72, 28, ROJO + (1,) if then and False else ('#B5452F' if then else '#8E8AA6')); ell(ctx, x, y, 62, 23, '#FFFDF7' if then else '#F2F0F6')
        rrect(ctx, x + 70, y - 110, 26, 80, 10, (1, 1, 1, 0.55))
    # velas
    for x in ([360, 720] if then else [540]):
        rect(ctx, x - 12, 1010, 24, 110, '#F3EBDD'); fl = 1 + 0.12 * math.sin(t * 13 + x)
        ell(ctx, x, 990, 12 * fl, 24 * fl, GOLD2); glow(ctx, x, 990, 120, GOLD, 0.5)
    if then and not full:
        # cinta / ramita
        for k in range(5): circ(ctx, 520 + k * 20, 1200 + (k % 2) * 12, 10, '#B5452F')

def coats(ctx, p, t=0, close=False):
    vgrad(ctx, 0, 0, W, H, '#6E4A33', '#2E1F16')
    # puerta abierta con luz de escalera
    rect(ctx, 600, 420, 380, 1220, '#3A2619'); vgrad(ctx, 630, 450, 320, 1190, '#FFE0A0', '#E39A48')
    glow(ctx, 790, 1000, 700, GOLD, 0.45)
    poly(ctx, [(630, 450), (720, 520), (720, 1600), (630, 1640)], '#4E3322')
    poly(ctx, [(630, 1640), (950, 1640), (1180, 1920), (420, 1920)], c('#FFD48A', 0.25))
    rect(ctx, 0, 1640, W, 280, '#3B281C')
    # perchero
    line(ctx, 160, 600, 160, 1640, '#2A1A10', 18); line(ctx, 80, 620, 240, 620, '#2A1A10', 14)
    if close:
        for i, (x, col) in enumerate([(110, '#B5452F'), (200, '#3E5A44'), (150, '#5B4636')]):
            poly(ctx, [(x - 40, 640), (x + 40, 640), (x + 70 + 10 * math.sin(t + i), 1250 + 60 * i), (x - 70, 1250 + 60 * i)], col)
    # siluetas entrando (de la puerta hacia la izquierda)
    u = ease(p)
    ppl = [(0.0, 2.1, True, '#B5452F', True), (0.10, 1.45, False, None, False), (0.18, 1.95, False, '#F3EBDD', False), (0.26, 1.2, False, '#B5452F', False)]
    for i, (d, s, coat, scarf, hat) in enumerate(ppl):
        x = 900 - 560 * max(0, min(1, (u * 1.3 + 0.35 - d))) + i * 120
        person(ctx, x, 1660, s * (1.15 if close else 1.0), SIL, coat, scarf, hat)

def turron(ctx, p, t=0):
    vgrad(ctx, 0, 0, W, H, '#FBF6EC', '#E9DDC6')
    for i in range(0, W, 60):
        for j in range(0, H, 60):
            if (i // 60 + j // 60) % 2 == 0: circ(ctx, i + 30, j + 30, 3, '#E3D3B5')
    glow(ctx, 540, 1000, 700, GOLD, 0.25)
    ell(ctx, 540, 1060, 400, 330, '#D8C7A8'); ell(ctx, 540, 1050, 380, 310, '#FFFDF7'); ell(ctx, 540, 1050, 300, 240, '#F3EBDD')
    for k, (x, y, col) in enumerate([(420, 980, '#EADBB8'), (620, 960, '#8A5A33'), (470, 1120, '#EADBB8'), (660, 1110, '#C99A5A')]):
        ctx.save(); ctx.translate(x, y); ctx.rotate(-0.25 + 0.18 * k)
        rrect(ctx, -110, -45, 220, 90, 10, col); rrect(ctx, -110, -45, 220, 18, 8, c('#FFFFFF', 0.25))
        if col == '#EADBB8':
            for a in range(6): ell(ctx, -80 + a * 32, (a % 2) * 20 - 6, 12, 7, '#C9965C')
        ctx.restore()
    # mano de niño que se acerca
    u = ease(p); hx = 1180 - 330 * u
    rrect(ctx, hx, 1480, 420, 110, 50, '#B5452F'); rrect(ctx, hx - 70, 1490, 120, 90, 40, '#E7C7A3')
    # bocadillos de los mayores (sin texto)
    for k, (x, y, w_) in enumerate([(120, 360, 300), (560, 300, 380), (300, 560, 280), (700, 560, 260)]):
        a = ease((p * 3 - k * 0.25))
        if a <= 0: continue
        rrect(ctx, x, y, w_ * a, 120 * a, 50 * a, c('#2A1E17', 0.88 * a))
        for d in range(3): circ(ctx, x + w_ * a * (0.3 + 0.2 * d), y + 60 * a, 10 * a, c('#F3EBDD', a * (0.5 + 0.5 * math.sin(t * 8 + d + k))))

def sofa(ctx, p, t=0):
    vgrad(ctx, 0, 0, W, H, '#2B2A3F', '#15141F')
    # puerta de la cocina con luz
    rect(ctx, 620, 380, 330, 900, '#1A1826'); vgrad(ctx, 640, 400, 290, 880, '#FFE3A3', '#F0A84E')
    glow(ctx, 785, 800, 650, GOLD, 0.5)
    for i, x in enumerate([700, 840]):
        person(ctx, x + 8 * math.sin(t * 2 + i), 1280, 0.85, c('#7A4A2B', 0.85))
    poly(ctx, [(640, 1280), (930, 1280), (1150, 1920), (380, 1920)], c('#FFD48A', 0.18))
    rect(ctx, 0, 1280, W, 640, '#1E1C2A'); poly(ctx, [(640, 1280), (930, 1280), (1150, 1920), (380, 1920)], c('#FFD48A', 0.16))
    # sofá
    rrect(ctx, 40, 1060, 560, 300, 60, '#7E2E22'); rrect(ctx, 0, 1220, 650, 260, 70, '#93372A')
    rrect(ctx, 0, 1180, 110, 300, 50, '#7E2E22'); rrect(ctx, 540, 1180, 110, 300, 50, '#7E2E22')
    # niño dormido bajo la manta
    br = 1 + 0.03 * math.sin(t * 2.4)
    circ(ctx, 170, 1210, 52, SIL)
    ctx.save(); ctx.translate(330, 1250); ctx.scale(1, br)
    poly(ctx, [(-230, -40), (-120, -70), (60, -60), (230, -40), (300, 60), (290, 230), (-250, 230), (-260, 60)], '#F3EBDD')
    for k in range(6): line(ctx, -230 + k * 105, 120, -215 + k * 105, 225, '#B5452F', 16)
    line(ctx, -255, 110, 295, 110, '#B5452F', 10)
    ctx.restore()
    rect(ctx, 60, 1470, 30, 120, '#3A1A13'); rect(ctx, 560, 1470, 30, 120, '#3A1A13')

def chair(ctx, p, t=0):
    vgrad(ctx, 0, 0, W, H, '#2A2838', '#121119')
    g = cairo.LinearGradient(540, 0, 540, 1700)
    g.add_color_stop_rgba(0, 1, 0.9, 0.7, 0.35); g.add_color_stop_rgba(1, 1, 0.9, 0.7, 0.0)
    ctx.set_source(g); poly(ctx, [(460, 0), (620, 0), (900, 1700), (180, 1700)], (1, 0.9, 0.7, 0.0)); ctx.move_to(460, 0); ctx.line_to(620, 0); ctx.line_to(900, 1700); ctx.line_to(180, 1700); ctx.close_path(); ctx.set_source(g); ctx.fill()
    ell(ctx, 540, 1650, 380, 70, c('#FFE3A3', 0.16))
    # borde de mesa
    rect(ctx, -20, 1000, 260, 60, '#E6E3EC'); rect(ctx, 840, 1000, 260, 60, '#E6E3EC')
    # silla
    rect(ctx, 390, 620, 34, 1020, '#8C5A38'); rect(ctx, 656, 620, 34, 1020, '#8C5A38')
    rrect(ctx, 380, 600, 320, 60, 20, '#9C6842'); rect(ctx, 430, 700, 220, 22, '#7A4A2B'); rect(ctx, 430, 800, 220, 22, '#7A4A2B')
    rrect(ctx, 360, 1140, 360, 70, 16, '#A87048'); rrect(ctx, 380, 1105, 320, 50, 20, '#B5452F')
    rect(ctx, 380, 1210, 30, 430, '#7A4A2B'); rect(ctx, 670, 1210, 30, 430, '#7A4A2B')
    # plato vacío y servilleta doblada
    ell(ctx, 130, 990, 90, 26, '#F2F0F6'); ell(ctx, 950, 990, 90, 26, '#F2F0F6')

def question_bg(ctx, p, t=0):
    building(ctx, p, 1.0, t); rect(ctx, 0, 0, W, H, c('#0E1426', 0.35))

# ---------- guion / tiempos ----------
D = json.load(open('aud/guion_voz.json'))
LINES = D['lineas']; DUR = D['duraciones']
ST = []; tt = 0.4
for d in DUR: ST.append(tt); tt += d + 0.5
VOICE_END = ST[-1] + DUR[-1]
FOLLOW0 = VOICE_END + 0.5
TOTAL = FOLLOW0 + 2.95
B = [0.0] + [s - 0.25 for s in ST[1:]] + [FOLLOW0]

# encuadres por escena: (función, kwargs, zoom0, zoom1, cx, cy)
SCN = [
    [(building, {}, 1.0, 1.08, 540, 960), (building, {}, 2.0, 2.3, 540, 875)],
    [(stairs, {}, 1.0, 1.06, 540, 960), (stairs, {}, 1.55, 1.7, 480, 1000)],
    [(table, {}, 1.0, 1.06, 540, 1100), (table, {}, 1.9, 2.1, 400, 1440)],
    [(coats, {}, 1.0, 1.05, 540, 1100), (coats, {'close': True}, 1.35, 1.45, 420, 1200)],
    [(table, {'full': True}, 1.0, 1.06, 540, 1050), (table, {'full': True}, 1.4, 1.5, 560, 1000)],
    [(turron, {}, 1.0, 1.05, 540, 900), (turron, {}, 1.4, 1.5, 560, 1050)],
    [(sofa, {}, 1.0, 1.05, 540, 1100), (sofa, {}, 1.45, 1.55, 380, 1250)],
    [(table, {'mode': 'now'}, 1.0, 1.07, 540, 1100)],
    [(chair, {}, 1.0, 1.25, 540, 1000)],
    [(building, {'lit': 'on'}, 1.6, 1.75, 540, 900)],
    [(question_bg, {}, 1.0, 1.06, 540, 960), (question_bg, {}, 1.25, 1.32, 540, 900)],
]
SHOTS = []
for i, fr in enumerate(SCN):
    s, e = B[i], B[i + 1]; n = len(fr)
    if (e - s) / n > 3.0: n_ok = math.ceil((e - s) / 3.0); fr = (fr * 3)[:n_ok]; n = n_ok
    for k, f in enumerate(fr): SHOTS.append((s + (e - s) * k / n, s + (e - s) * (k + 1) / n, f, i))
SHOTS.append((FOLLOW0, TOTAL + 0.01, (question_bg, {}, 1.32, 1.36, 540, 900), 11))

def draw_shot(sh, t):
    s, e, (fn, kw, z0, z1, cx, cy), _ = sh; p = (t - s) / (e - s)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); ctx = cairo.Context(surf)
    z = z0 + (z1 - z0) * p
    # mantener el encuadre dentro del dibujo
    cx = min(max(cx, W / 2 / z), W - W / 2 / z); cy = min(max(cy, H / 2 / z), H - H / 2 / z)
    ctx.translate(W / 2, H / 2); ctx.scale(z, z); ctx.translate(-cx, -cy)
    kw = dict(kw)
    if fn is building and kw.get('lit') == 'on':
        kw['lit'] = ease((t - B[9] - 0.4) / 0.7)
    if fn in (building, question_bg): fn(ctx, p, t=t, **kw)
    else: fn(ctx, p, t=t, **kw)
    a = np.ndarray((H, W, 4), np.uint8, surf.get_data())
    return a[:, :, [2, 1, 0]].copy()

rng = np.random.default_rng(3)
GRAIN = (rng.normal(0, 7, (H // 2, W // 2))).astype(np.int16)
GRAIN = np.repeat(np.repeat(GRAIN, 2, 0), 2, 1)[:, :, None]
yy, xx = np.mgrid[0:H, 0:W]
VIG = (1 - 0.35 * np.clip(((xx - W / 2) ** 2 / (W * 0.75) ** 2 + (yy - H / 2) ** 2 / (H * 0.7) ** 2), 0, 1)).astype(np.float32)[:, :, None]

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

def wrap(s, f, maxw=760):
    d = ImageDraw.Draw(Image.new("RGB", (10, 10))); out, cur = [], ""
    for w_ in s.split():
        tt_ = (cur + " " + w_).strip()
        if d.textlength(tt_, font=f) <= maxw: cur = tt_
        else: out.append(cur); cur = w_
    out.append(cur); return out

def follow_button(img, t0, t):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov); p = t - t0
    CX = 495; bw, bh = 520, 130; x0, y0 = CX - bw / 2, 1270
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

def frame(t):
    i = max(j for j, sh in enumerate(SHOTS) if t >= sh[0])
    a = draw_shot(SHOTS[i], t)
    if i > 0 and t - SHOTS[i][0] < 0.35:
        b = draw_shot(SHOTS[i - 1], t); k = ease((t - SHOTS[i][0]) / 0.35)
        a = (a.astype(np.float32) * k + b.astype(np.float32) * (1 - k)).astype(np.uint8)
    a = np.clip((a.astype(np.float32) * VIG) + GRAIN, 0, 255).astype(np.uint8)
    img = Image.fromarray(a)
    if t < FOLLOW0:
        li = max([0] + [j for j in range(len(ST)) if t >= ST[j] - 0.25])
        al = 1.0 if li == 0 else ease((t - (ST[li] - 0.25)) / 0.3)
        if li == 10:
            img = card(img, [(x, TITLE(60), ROJO) for x in wrap(LINES[10], TITLE(60))], al)
        else:
            img = card(img, [(x, BODY(42), OSCURO) for x in wrap(LINES[li], BODY(42))], al)
    else:
        img = card(img, [("Síguenos", TITLE(70), OSCURO), ("para más historias que", BODY(40), ROJO), ("siempre estuvieron ahí", BODY(40), ROJO)], ease((t - FOLLOW0) / 0.4))
        img = follow_button(img, FOLLOW0, t)
    return img

if __name__ == "__main__":
    if sys.argv[1:2] == ["stills"]:
        for x in map(float, sys.argv[2:]): frame(x).save(f"st/{x:05.2f}.jpg", quality=85)
        sys.exit()
    if sys.argv[1:2] == ["info"]:
        print("TOTAL", round(TOTAL, 2)); [print(round(s, 2), round(e - s, 2), sh[0].__name__, sc) for s, e, sh, sc in SHOTS]; sys.exit()
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "video.mp4"], stdin=subprocess.PIPE)
    for n in range(int(TOTAL * FPS)):
        p.stdin.write(frame(n / FPS).tobytes())
    p.stdin.close(); p.wait()
