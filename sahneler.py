"""Elle çizilmiş (kodla) katmanlı arka planlar. Her sahne: gökyüzü + hareketli katmanlar."""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, P = 1080, 1920, 80          # P: kaydırma payı
S = 2                             # kenar yumuşatma
AW = W + 2 * P
PALET = {  # üst, orta, ufuk, uzak, orta plan, ön plan, vurgu
 "gece":   ("#070b1f", "#1a2148", "#7a3b52", "#2b2d57", "#171a3a", "#090b1c", "#ffc247"),
 "safak":  ("#1c0f24", "#6b2338", "#f08a3c", "#7d3040", "#421a30", "#1a0b19", "#ffd166"),
 "deniz":  ("#04202b", "#0c4654", "#d9a566", "#1c5a64", "#0c3a46", "#041b24", "#ffb84d"),
 "bozkir": ("#241509", "#7a4420", "#eab464", "#8a5227", "#53300f", "#211205", "#ffd98a"),
 "kar":    ("#0a1424", "#24405f", "#8fa6bf", "#4d6786", "#8ea5c0", "#dbe5ef", "#ffc861"),
 "col":    ("#2a1420", "#8a3f2e", "#f2b45c", "#c98647", "#9a5a30", "#3a1c16", "#ffe08a"),
 "yesil":  ("#0a1c1c", "#1f4a42", "#e8bb6c", "#3f6f55", "#26503f", "#0b1f1a", "#ffd166"),
 "kizil":  ("#1d0508", "#6d0f18", "#e5533a", "#6a141c", "#3b0a11", "#170406", "#ffd166"),
}
def rgb(h): return tuple(h) if not isinstance(h, str) else tuple(int(h[i:i+2], 16) for i in (1, 3, 5))
class Katman:
    def __init__(s, img, hiz=0, sal=0, x0=0):
        a = np.asarray(img); ys = np.where(a[..., 3].any(1))[0]
        s.y0, s.y1 = (int(ys[0]), int(ys[-1]) + 1) if len(ys) else (0, 1)
        a = a[s.y0:s.y1].astype(np.uint16)
        s.renk = (a[..., :3] * a[..., 3:] // 255).astype(np.uint8)   # önceden çarpılmış
        s.ters = np.repeat(255 - a[..., 3:].astype(np.uint8), 3, 2)
        s.hiz, s.sal, s.x0 = hiz, sal, x0
def tuval():
    im = Image.new("RGBA", (AW * S, H * S), (0, 0, 0, 0)); return im, ImageDraw.Draw(im)
def bitir(im): return im.resize((AW, H), Image.LANCZOS)
def pg(d, pts, c): d.polygon([(x * S, y * S) for x, y in pts], fill=c)
def rc(d, x0, y0, x1, y1, c): d.rectangle([x0 * S, y0 * S, x1 * S, y1 * S], fill=c)
def el(d, x, y, rx, ry, c): d.ellipse([(x-rx)*S, (y-ry)*S, (x+rx)*S, (y+ry)*S], fill=c)
def ln(d, pts, c, w): d.line([(x * S, y * S) for x, y in pts], fill=c, width=int(w * S), joint="curve")
def karis(a, b, t): return tuple(int(x + (y - x) * t) for x, y in zip(a, b))

def gok(p, tohum, gunes=True):
    ust, orta, ufuk = (np.array(rgb(c), float) for c in p[:3])
    y = np.linspace(0, 1, H)[:, None]
    g = np.where(y < .45, ust + (orta - ust) * (y / .45), orta + (ufuk - orta) * np.clip((y - .45) / .27, 0, 1) ** 1.5)
    rnd = np.random.default_rng(tohum)
    a = np.repeat(g[:, None], AW, 1)
    if gunes:
        yy, xx = np.mgrid[0:H, 0:AW]; cx, cy = AW * rnd.uniform(.3, .7), 1240
        r = np.hypot(xx - cx, yy - cy)
        a += (np.exp(-(r / 330) ** 2) * .55)[..., None] * np.array([255, 190, 110])
        disk = np.clip(150 - r, 0, 1)[..., None] * .9
        a = a * (1 - disk) + np.array([255, 226, 170]) * disk
    a += rnd.normal(0, 3.2, (H, AW, 1))
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    for _ in range(120):
        x, yy = rnd.integers(0, AW), int(rnd.integers(0, 900)); r = rnd.choice([1, 1, 2])
        d.ellipse([x-r, yy-r, x+r, yy+r], fill=karis(im.getpixel((int(x), yy)), (255, 240, 215), .55 * (1 - yy / 950)))
    return np.asarray(im)
def tepe(d, taban, gen, c, t):
    r = random.Random(t); f = [(r.uniform(.002, .008), r.uniform(0, 6), r.uniform(.4, 1)) for _ in range(4)]
    pts = [(x, taban - gen * sum(a * math.sin(x * w + q) for w, q, a in f) / 2) for x in range(0, AW + 9, 8)]
    pg(d, pts + [(AW, H), (0, H)], c); return pts
def su(d, y, c, acik, t):
    rc(d, 0, y, AW, H, c); r = random.Random(t)
    for _ in range(130):
        yy = y + 8 + (H - y) * r.random() ** 1.6; u = 20 + (yy - y) * .28; x = r.uniform(0, AW)
        ln(d, [(x, yy), (x + u, yy)], karis(c, acik, r.uniform(.12, .5)), 2 + (yy - y) / 180)

def kadirga(d, x, y, k, c, yelken):
    q = lambda *a: [(x + k * u, y + k * v) for u, v in a]
    for i in range(12): ln(d, q((-105 + i * 17, 8), (-128 + i * 17, 46)), c, 3.2 * k)
    pg(d, q((-175, -42), (-150, 2), (-120, 28), (110, 28), (150, 4), (235, -14), (150, -14), (-125, -14), (-150, -52)), c)
    ln(d, q((-15, -10), (-15, -225)), c, 7 * k); ln(d, q((-125, -95), (95, -262)), c, 6 * k)
    pg(d, q((-122, -92), (92, -258), (62, -120), (50, -42), (-30, -62)), yelken)
    pg(d, q((-15, -225), (-15, -252), (-62, -240)), "#c8202f")
def zirhli(d, x, y, k, c):
    q = lambda *a: [(x + k * u, y + k * v) for u, v in a]
    pg(d, q((-290, -36), (-265, 30), (262, 30), (300, -40), (190, -34), (-200, -34)), c)
    pg(d, q((-110, -34), (-100, -86), (95, -86), (110, -34)), c)
    for u in (-45, 25): pg(d, q((u - 18, -86), (u - 16, -170), (u + 16, -170), (u + 18, -86)), c)
    for u in (-78, 72): ln(d, q((u, -80), (u, -250)), c, 7 * k); pg(d, q((u-17, -190), (u-13, -168), (u+13, -168), (u+17, -190)), c)
    for u, s in ((-165, -1), (165, 1)):
        pg(d, q((u - 34, -34), (u - 26, -66), (u + 26, -66), (u + 34, -34)), c); ln(d, q((u, -54), (u + s * 98, -72)), c, 9 * k)
def duman(x, y, n, c, t):
    im = Image.new("RGBA", (AW, H), (0,)*4); d = ImageDraw.Draw(im); r = random.Random(t)
    for i in range(n):
        u = i / n; R = 22 + 100 * u; cx = x - 330 * u + r.uniform(-25, 25); cy = y - 210 * u ** .8 + r.uniform(-18, 18)
        d.ellipse([cx-R, cy-R*.7, cx+R, cy+R*.7], fill=c + (int(150 * (1 - u)),))
    return im.filter(ImageFilter.GaussianBlur(13))
def sur(d, y, c, acik, isik, t):
    r = random.Random(t)
    def mazgal(x0, x1, yy, w):
        x = x0
        while x < x1 - 2: rc(d, x, yy - w * .9, min(x + w * .6, x1), yy + 1, c); x += w
    rc(d, 0, y, AW, H, c); mazgal(0, AW, y, 38)
    for i, x in enumerate(range(-40, AW, 262)):
        h = 215 if i % 2 else 175; rc(d, x, y - h, x + 128, H, c); rc(d, x - 9, y - h, x + 137, y - h + 24, c); mazgal(x - 9, x + 137, y - h, 34)
        rc(d, x + 118, y - h + 24, x + 128, H, karis(rgb(c), rgb(acik), .55))
        for yy in (y - h + 80, y - h + 190):
            pg(d, [(x+54, yy+44), (x+54, yy+12), (x+64, yy), (x+74, yy+12), (x+74, yy+44)], isik)
    for _ in range(170):
        x, yy, u = r.uniform(0, AW), y + 25 + r.randrange(0, 16) * 34, r.uniform(20, 60)
        ln(d, [(x, yy), (x + u, yy)], karis(rgb(c), rgb(acik), .32), 2.5)
def minare(d, x, y, h, c, w=22):
    rc(d, x-w/2, y-h, x+w/2, y, c); pg(d, [(x-w*.62, y-h), (x, y-h-w*4.2), (x+w*.62, y-h)], c)
    for f in (.62, .8, .94): rc(d, x-w*.95, y-h*f-7, x+w*.95, y-h*f+7, c)
def kubbe(d, x, y, r, c, basik=.86):
    d.pieslice([(x-r)*S, (y-r*basik)*S, (x+r)*S, (y+r*basik)*S], 180, 360, fill=c)
    ln(d, [(x, y - r * basik), (x, y - r * basik - r * .22)], c, max(3, r * .03)); el(d, x, y-r*basik-r*.25, r*.035, r*.05, c)
def cami(d, x, y, k, c, acik, isik):
    for u, h in ((-330, 610), (330, 610), (-235, 520), (235, 520)): minare(d, x + u*k, y, h * k, c, 24 * k)
    rc(d, x-270*k, y-150*k, x+270*k, y, c); rc(d, x-205*k, y-225*k, x+205*k, y-140*k, c)
    for u in (-150, 150): kubbe(d, x + u*k, y - 222*k, 78*k, c)
    for u in (-228, 228): kubbe(d, x + u*k, y - 148*k, 46*k, c)
    rc(d, x-172*k, y-290*k, x+172*k, y-215*k, c); kubbe(d, x, y - 286*k, 176*k, c)
    for i in range(9): u = -144 + i * 36; rc(d, x+(u-7)*k, y-276*k, x+(u+7)*k, y-244*k, isik)
    for j, n in ((-128, 11), (-62, 11)):
        for i in range(n):
            u = -230 + i * 46; pg(d, [(x+(u-9)*k, y+(j+36)*k), (x+(u-9)*k, y+(j+10)*k), (x+u*k, y+j*k), (x+(u+9)*k, y+(j+10)*k), (x+(u+9)*k, y+(j+36)*k)], isik)
def cadir(d, x, y, k, c, acik):
    pg(d, [(x-120*k, y), (x-112*k, y-85*k), (x-28*k, y-158*k), (x+28*k, y-158*k), (x+112*k, y-85*k), (x+120*k, y)], c)
    pg(d, [(x-24*k, y), (x-24*k, y-72*k), (x+24*k, y-72*k), (x+24*k, y)], acik)
    ln(d, [(x-113*k, y-84*k), (x+113*k, y-84*k)], acik, 5*k)
def ordu(d, y, c, bayrak, t):
    r = random.Random(t)
    for x in range(-10, AW + 20, 27):
        yy = y + r.uniform(-14, 14); h = r.uniform(170, 260)
        ln(d, [(x + 9, yy + 40), (x + 9 + r.uniform(-7, 7), yy - h)], c, 4); pg(d, [(x+2, yy-h+4), (x+9, yy-h-34), (x+16, yy-h+4)], c)
        el(d, x, yy, 15, 18, c); pg(d, [(x-15, yy-4), (x, yy-34), (x+15, yy-4)], c); el(d, x, yy + 52, 26, 40, c)
        if r.random() < .16: pg(d, [(x+9, yy-h+16), (x+92, yy-h+36), (x+9, yy-h+70)], bayrak)
    rc(d, 0, y + 45, AW, H, c)
def bayrak(d, x, y, w, direk):
    h = w * 2 / 3; ln(d, [(x, y - 12), (x, y + direk)], "#e9dcc0", 7); rc(d, x, y, x + w, y + h, "#e30a17")
    cx, cy = x + w * .33, y + h / 2; el(d, cx, cy, h*.25, h*.25, "white"); el(d, cx+h*.0625, cy, h*.2, h*.2, "#e30a17")
    sx, r = x + w * .33 + h * .335, h * .125
    pg(d, [(sx + (r if i % 2 == 0 else r*.382) * math.cos(math.pi + i*math.pi/5), cy + (r if i % 2 == 0 else r*.382) * math.sin(math.pi + i*math.pi/5)) for i in range(10)], "white")

def _k(p, i): return p[3 + i]
def s_surlar(p, t):
    a, d = tuval(); tepe(d, 1330, 60, _k(p, 0), t); cami_y = 0
    b, e = tuval(); sur(e, 1480, _k(p, 1), p[2], p[6], t)
    c, f = tuval(); ordu(f, 1690, _k(p, 2), "#c8202f", t)
    return [Katman(bitir(a), 5), Katman(bitir(b), 11), Katman(bitir(c), 24)]
def s_gemiler(p, t):
    a, d = tuval(); tepe(d, 1290, 90, _k(p, 0), t)
    b, e = tuval(); su(e, 1400, rgb(_k(p, 1)), rgb(p[2]), t)
    c, f = tuval(); [kadirga(f, x, y, k, _k(p, 2), "#ead9b5") for x, y, k in ((300, 1450, .62), (960, 1470, .7), (640, 1590, 1.35))]
    g, h = tuval(); su(h, 1690, rgb(_k(p, 2)), rgb(p[2]), t + 1)
    return [Katman(bitir(a), 5), Katman(bitir(b), 8), Katman(bitir(c), 20, 9), Katman(bitir(g), 28, 6)]
def s_karadan(p, t):
    a, d = tuval(); tepe(d, 1300, 80, _k(p, 0), t)
    b, e = tuval(); yol = lambda x: 1660 - x * .22
    pg(e, [(0, yol(0)), (AW, yol(AW)), (AW, H), (0, H)], _k(p, 1))
    for x in range(-20, AW, 62): ln(e, [(x, yol(x) + 6), (x + 40, yol(x) + 62)], karis(rgb(_k(p, 1)), rgb(p[2]), .5), 11)
    c, f = tuval()
    for x, k in ((230, .8), (650, 1.02), (1090, .8)): kadirga(f, x, yol(x) - 26*k, k, _k(p, 2), "#ead9b5")
    c = c.rotate(0)
    g, h = tuval(); ordu(h, 1840, _k(p, 2), "#c8202f", t)
    return [Katman(bitir(a), 4), Katman(bitir(b), 9), Katman(bitir(c), 26, 3), Katman(bitir(g), 14)]
def s_zirhli(p, t):
    a, d = tuval(); tepe(d, 1310, 70, _k(p, 0), t)
    b, e = tuval(); su(e, 1420, rgb(_k(p, 1)), rgb(p[2]), t)
    c, f = tuval(); zirhli(f, 330, 1440, .72, _k(p, 2)); zirhli(f, 790, 1560, 1.15, _k(p, 2))
    sm = duman(760, 1350, 26, karis(rgb(_k(p, 2)), rgb(p[1]), .4), t)
    g, h = tuval(); su(h, 1640, rgb(_k(p, 2)), rgb(p[2]), t + 1)
    for x in (180, 520, 900, 1130):
        el(h, x, 1725, 34, 34, "#05090c"); [ln(h, [(x + 32*math.cos(q), 1725 + 32*math.sin(q)), (x + 46*math.cos(q), 1725 + 46*math.sin(q))], "#05090c", 9) for q in np.arange(0, 6.3, .785)]
        el(h, x - 11, 1713, 7, 7, p[6])
    return [Katman(bitir(a), 4), Katman(bitir(b), 7), Katman(sm, 15), Katman(bitir(c), 15, 5), Katman(bitir(g), 27, 8)]
def s_cami(p, t):
    a, d = tuval(); tepe(d, 1420, 50, _k(p, 0), t)
    b, e = tuval(); cami(e, AW / 2, 1640, 1.12, _k(p, 1), p[2], p[6]); rc(e, 0, 1638, AW, H, _k(p, 1))
    c, f = tuval(); r = random.Random(t)
    for x in range(-20, AW, 74): h = r.uniform(70, 190); rc(f, x, 1800-h, x+80, H, _k(p, 2)); pg(f, [(x-6, 1800-h), (x+40, 1770-h), (x+86, 1800-h)], _k(p, 2)); rc(f, x+30, 1826-h, x+44, 1850-h, p[6])
    return [Katman(bitir(a), 4), Katman(bitir(b), 9), Katman(bitir(c), 24)]
def s_bozkir(p, t):
    a, d = tuval(); tepe(d, 1330, 110, _k(p, 0), t)
    b, e = tuval(); tepe(e, 1520, 40, _k(p, 1), t + 1); [cadir(e, x, y, k, _k(p, 2), p[6]) for x, y, k in ((250, 1540, .8), (560, 1570, 1.1), (960, 1540, .85))]
    c, f = tuval(); tepe(f, 1720, 40, _k(p, 2), t + 2)
    return [Katman(bitir(a), 5), Katman(bitir(b), 12), Katman(bitir(c), 26)]
def s_ordu(p, t):
    a, d = tuval(); tepe(d, 1320, 130, _k(p, 0), t)
    b, e = tuval(); ordu(e, 1500, _k(p, 1), "#c8202f", t)
    c, f = tuval(); ordu(f, 1690, _k(p, 2), "#c8202f", t + 1)
    return [Katman(bitir(a), 5), Katman(bitir(b), 14), Katman(bitir(c), 30)]
def s_yazit(p, t):
    a, d = tuval(); tepe(d, 1400, 100, _k(p, 0), t)
    b, e = tuval(); x = AW / 2; tas = karis(rgb(_k(p, 1)), rgb(p[2]), .3); r = random.Random(t)
    pg(e, [(x-165, 1720), (x-148, 1140), (x-95, 1062), (x+95, 1062), (x+148, 1140), (x+165, 1720)], tas)
    pg(e, [(x+165, 1720), (x+148, 1140), (x+95, 1062), (x+128, 1070), (x+184, 1150), (x+205, 1720)], _k(p, 2))
    for sx in range(-112, 113, 45):
        for yy in range(1180, 1670, 48):
            m = r.choice([[(0,0),(0,30)], [(0,0),(14,12),(0,30)], [(-9,30),(0,0),(9,30)], [(0,30),(0,0),(12,8)], [(-8,0),(8,30)], [(-9,4),(0,16),(9,4)]])
            ln(e, [(x+sx+u, yy+v) for u, v in m], _k(p, 2), 5)
    c, f = tuval(); tepe(f, 1715, 30, _k(p, 2), t + 2)
    return [Katman(bitir(a), 5), Katman(bitir(b), 10), Katman(bitir(c), 24)]
def s_harita(p, t):
    b, e = tuval(); r = random.Random(t); x0, y0, x1, y1 = 130, 1070, AW - 130, 1800
    kagit, mur = (226, 196, 142), (92, 52, 28)
    kenar = [(x, y0 + r.uniform(-9, 9)) for x in range(x0, x1, 26)] + [(x1 + r.uniform(-9, 9), y) for y in range(y0, y1, 26)] + [(x, y1 + r.uniform(-9, 9)) for x in range(x1, x0, -26)] + [(x0 + r.uniform(-9, 9), y) for y in range(y1, y0, -26)]
    pg(e, [(x+16, y+20) for x, y in kenar], _k(p, 2)); pg(e, kenar, kagit)
    cx, cy = AW / 2 + 10, 1450
    m = Image.new("RGBA", b.size, (0,)*4); md = ImageDraw.Draw(m)
    for i in range(32): q = i * math.pi / 16; ln(md, [(cx, cy), (cx + 900*math.cos(q), cy + 900*math.sin(q))], mur + (120,), 1.6)
    def kiyi(bx, yon, t2):
        rr = random.Random(t2); pts = [(bx + 70*math.sin(y*.008+t2) + 34*math.sin(y*.021) + rr.uniform(-8, 8), y) for y in range(y0, y1 + 1, 14)]
        u = x0 if yon < 0 else x1; pg(md, pts + [(u, y1), (u, y0)], (178, 128, 72, 255)); ln(md, pts, mur + (255,), 5)
    kiyi(340, -1, 1); kiyi(900, 1, 4)
    mask = Image.new("L", b.size, 0); ImageDraw.Draw(mask).polygon([(x*S, y*S) for x, y in kenar], fill=255)
    b.paste(Image.alpha_composite(b, m), (0, 0), mask); e = ImageDraw.Draw(b)
    for i in range(16):
        q = i * math.pi / 8; R = 88 if i % 4 == 0 else 58 if i % 2 == 0 else 36
        pg(e, [(cx + R*math.sin(q), cy - R*math.cos(q)), (cx + 13*math.sin(q+.7), cy - 13*math.cos(q+.7)), (cx, cy), (cx + 13*math.sin(q-.7), cy - 13*math.cos(q-.7))], "#a3261f" if i % 4 == 0 else mur)
    kadirga(e, 610, 1240, .38, mur, "#a3261f"); kadirga(e, 690, 1700, .42, mur, "#a3261f")
    return [Katman(bitir(b), 9, 5)]
def s_tablet(p, t):
    b, e = tuval(); r = random.Random(t); x = AW / 2; kil, koyu = (176, 112, 66), (84, 44, 22)
    e.rounded_rectangle([(x-268)*S, 1092*S, (x+292)*S, 1822*S], 95*S, fill=_k(p, 2)); e.rounded_rectangle([(x-285)*S, 1070*S, (x+275)*S, 1800*S], 95*S, fill=kil)
    for yy in range(1140, 1750, 58):
        ln(e, [(x-240, yy+44), (x+230, yy+44)], karis(kil, koyu, .35), 2.5); u = x - 232
        while u < x + 205:
            if r.random() < .6: pg(e, [(u, yy), (u+17, yy), (u+8, yy+13)], koyu); ln(e, [(u+8, yy+8), (u+8, yy+36)], koyu, 4)
            else: pg(e, [(u, yy+8), (u, yy+26), (u+13, yy+17)], koyu); ln(e, [(u+8, yy+17), (u+30, yy+17)], koyu, 4)
            u += r.choice([23, 34, 40])
    return [Katman(bitir(b), 9, 5)]
def s_sutunlar(p, t):
    a, d = tuval(); tepe(d, 1390, 70, _k(p, 0), t)
    b, e = tuval()
    def T(x, y, k, c, ac):
        pg(e, [(x-48*k, y), (x-44*k, y-330*k), (x+44*k, y-330*k), (x+48*k, y)], c); pg(e, [(x-112*k, y-318*k), (x-120*k, y-425*k), (x+116*k, y-432*k), (x+112*k, y-318*k)], c)
        pg(e, [(x+30*k, y), (x+28*k, y-318*k), (x+44*k, y-318*k), (x+48*k, y)], ac)
        ln(e, [(x-34*k, y-215*k), (x-4*k, y-165*k), (x+14*k, y-165*k)], ac, 7*k)
    tepe(e, 1560, 20, _k(p, 1), t + 1)
    for x, y, k in ((190, 1590, .62), (1050, 1590, .62), (370, 1570, .55), (870, 1570, .55)): T(x, y, k, _k(p, 1), karis(rgb(_k(p, 1)), rgb(p[2]), .35))
    for x in (425, 815): T(x, 1740, 1.25, karis(rgb(_k(p, 2)), rgb(p[2]), .12), karis(rgb(_k(p, 2)), rgb(p[2]), .5))
    c, f = tuval(); tepe(f, 1735, 25, _k(p, 2), t + 2)
    return [Katman(bitir(a), 5), Katman(bitir(b), 11), Katman(bitir(c), 24)]
def s_meclis(p, t):
    a, d = tuval(); tepe(d, 1360, 80, _k(p, 0), t)
    b, e = tuval(); c1 = _k(p, 1); ac = karis(rgb(c1), rgb(p[2]), .4); x = AW / 2
    rc(e, x-430, 1400, x+430, 1720, c1); pg(e, [(x-465, 1404), (x-390, 1320), (x+390, 1320), (x+465, 1404)], _k(p, 2))
    rc(e, x-135, 1350, x+135, 1720, c1); pg(e, [(x-165, 1354), (x, 1262), (x+165, 1354)], _k(p, 2))
    for j in (1440, 1580):
        for u in (-375, -295, -215, 215, 295, 375): pg(e, [(x+u-22, j+88), (x+u-22, j+20), (x+u, j), (x+u+22, j+20), (x+u+22, j+88)], p[6])
    for u in (-80, 0, 80): pg(e, [(x+u-24, 1500), (x+u-24, 1416), (x+u, 1392), (x+u+24, 1416), (x+u+24, 1500)], p[6])
    pg(e, [(x-50, 1720), (x-50, 1590), (x, 1545), (x+50, 1590), (x+50, 1720)], p[6]); rc(e, x-430, 1532, x+430, 1540, ac)
    bayrak(e, x, 1085, 210, 180)
    c, f = tuval(); r = random.Random(t); rc(f, 0, 1800, AW, H, _k(p, 2)); rc(f, 0, 1715, AW, 1802, _k(p, 2))
    for q in range(-10, AW, 40): yy = 1740 + r.uniform(-26, 26); el(f, q, yy, 18, 21, _k(p, 2)); el(f, q, yy+60, 32, 46, _k(p, 2))
    return [Katman(bitir(a), 4), Katman(bitir(b), 9), Katman(bitir(c), 24)]
def s_galata(p, t):
    a, d = tuval(); tepe(d, 1420, 60, _k(p, 0), t); [minare(d, x, 1430, 210, _k(p, 0), 13) for x in (820, 980)]; kubbe(d, 900, 1430, 95, _k(p, 0))
    b, e = tuval(); su(e, 1560, rgb(_k(p, 1)), rgb(p[2]), t)
    c, f = tuval(); k = _k(p, 2); x = 330
    rc(f, x-92, 1240, x+92, H, k); rc(f, x-108, 1232, x+108, 1258, k); rc(f, x-76, 1165, x+76, 1236, k); pg(f, [(x-98, 1168), (x, 985), (x+98, 1168)], k)
    for yy in (1186, 1330, 1450, 1570): [pg(f, [(x+u-11, yy+42), (x+u-11, yy+10), (x+u, yy), (x+u+11, yy+10), (x+u+11, yy+42)], p[6]) for u in (-48, 0, 48)]
    r = random.Random(t)
    for q in range(-20, AW, 88): h = r.uniform(30, 150); rc(f, q, 1800-h, q+92, H, k); pg(f, [(q-6, 1800-h), (q+46, 1768-h), (q+98, 1800-h)], k)
    g, h = tuval(); x, y = 760, 1190; kc = "#ead9b5"
    pg(h, [(x, y), (x-70, y-62), (x-215, y-66), (x-165, y-22), (x-120, y-26), (x-88, y+8), (x-50, y+2), (x-10, y+30)], kc)
    pg(h, [(x, y), (x+70, y-62), (x+215, y-66), (x+165, y-22), (x+120, y-26), (x+88, y+8), (x+50, y+2), (x+10, y+30)], kc)
    el(h, x, y-20, 15, 17, k); pg(h, [(x-15, y-4), (x+15, y-4), (x+9, y+62), (x+15, y+112), (x+3, y+112), (x, y+70), (x-3, y+112), (x-15, y+112), (x-9, y+62)], k)
    return [Katman(bitir(a), 4), Katman(bitir(b), 7), Katman(bitir(c), 20), Katman(bitir(g), -34, 22)]
def s_harfler(p, t):
    r = random.Random(t); harf = list("ĞÜŞİÖÇIAZKE"); r.shuffle(harf); cik = []; f = ImageFont.truetype("fontlar/Anton-Regular.ttf", 270)
    for kat in (0, 1):
        im = Image.new("RGBA", (AW, H), (0,)*4); d = ImageDraw.Draw(im); renk = "#fff0d2" if kat else _k(p, 1)
        for i in range(9):
            if i % 2 == kat: continue
            d.text((250 + i % 3 * 370 + r.uniform(-30, 30), 1200 + i // 3 * 285), harf[i], font=f, fill=renk, anchor="mm")
        cik.append(Katman(im, 14 if kat else -8, 14 if kat else 8))
    return cik
def s_kasaba(p, t):
    a, d = tuval(); c = _k(p, 0); r = random.Random(t)
    pg(d, [(0, 1480), (200, 1430), (420, 1290), (560, 1235), (800, 1235), (930, 1300), (1100, 1420), (AW, 1450), (AW, H), (0, H)], c)
    for x, w, h in ((520, 70, 95), (640, 60, 75), (760, 76, 105)):          # kale
        rc(d, x, 1240 - h, x + w, 1300, c); [rc(d, x + i, 1228 - h, x + i + 11, 1242 - h, c) for i in range(0, w - 8, 20)]
    rc(d, 540, 1200, 800, 1300, c); [rc(d, i, 1188, i + 13, 1202, c) for i in range(545, 795, 24)]
    b, e = tuval(); g, h = tuval()
    def evler(q, y0, boy, k, n):
        for x in range(-30, AW, n):
            z = r.uniform(.6, 1.1) * boy; y = y0 - 70 * math.exp(-((x - 640) / 360) ** 2); rc(q, x, y - z, x + n * .9, H, k); pg(q, [(x - 10, y - z), (x + n * .2, y - z - 34), (x + n * .7, y - z - 34), (x + n * .9 + 10, y - z)], k)
            for u in (.2, .52): rc(q, x + n * u, y - z + 26, x + n * u + 17, y - z + 54, p[6]) if r.random() < .7 else None
    evler(e, 1590, 110, _k(p, 1), 104); minare(e, 300, 1540, 210, _k(p, 1), 14); evler(h, 1800, 150, _k(p, 2), 150)
    return [Katman(bitir(a), 5), Katman(bitir(b), 12), Katman(bitir(g), 25)]
def s_cephe(p, t):
    a, d = tuval(); tepe(d, 1310, 150, _k(p, 0), t)
    b, e = tuval(); k = _k(p, 1); tepe(e, 1520, 40, k, t + 1)
    for x in (260, 880):                                                      # sahra topu
        ln(e, [(x - 10, 1478), (x + 150, 1412)], _k(p, 2), 17); pg(e, [(x + 6, 1420), (x + 26, 1412), (x + 46, 1500), (x + 24, 1506)], _k(p, 2)); ln(e, [(x, 1482), (x - 125, 1535)], _k(p, 2), 11)
        el(e, x + 14, 1492, 46, 46, _k(p, 2)); el(e, x + 14, 1492, 33, 33, k); [ln(e, [(x+14-40*math.cos(q), 1492-40*math.sin(q)), (x+14+40*math.cos(q), 1492+40*math.sin(q))], _k(p, 2), 5) for q in (0, .785, 1.57, 2.356)]
    c, f = tuval(); k = _k(p, 2); r = random.Random(t)
    for x in range(10, AW + 40, 74):                                          # kalpaklı, süngülü piyade
        y = 1668 + r.uniform(-16, 16); el(f, x, y, 18, 22, k); pg(f, [(x-21, y-8), (x-17, y-40), (x+17, y-40), (x+21, y-8)], k); el(f, x, y + 78, 36, 60, k)
        ln(f, [(x + 28, y + 80), (x + 42, y - 62)], k, 9); ln(f, [(x + 42, y - 62), (x + 48, y - 122)], p[6], 3.5)
    rc(f, 0, 1750, AW, H, k); bayrak(f, 620, 1262, 165, 480)
    return [Katman(bitir(a), 5), Katman(bitir(b), 12), Katman(bitir(c), 26)]
def s_sandik(p, t):
    b, e = tuval(); x = AW / 2; c = karis(rgb(_k(p, 0)), rgb(p[2]), .25)
    rc(e, 0, 1770, AW, H, _k(p, 2)); pg(e, [(x-240, 1330), (x+240, 1330), (x+240, 1775), (x-240, 1775)], c); pg(e, [(x+240, 1330), (x+310, 1290), (x+310, 1735), (x+240, 1775)], _k(p, 1))
    pg(e, [(x-240, 1330), (x-170, 1290), (x+310, 1290), (x+240, 1330)], karis(c, (255, 255, 255), .2)); rc(e, x-85, 1303, x+155, 1317, _k(p, 2))
    f = ImageFont.truetype("fontlar/Anton-Regular.ttf", 130 * S); e.text((x*S, 1550*S), "OY", font=f, fill=p[6], anchor="mm")
    g, h = tuval(); pg(h, [(x-60, 1090), (x+130, 1090), (x+130, 1308), (x-60, 1308)], "#f4e8cf"); [rc(h, x-32, yy, x+102, yy+9, "#b59b74") for yy in (1130, 1165, 1200)]
    return [Katman(bitir(b), 8), Katman(bitir(g), 8, 13)]
def _govde(d, q, c, k):
    pg(d, q((-78,-30),(-60,-46),(-20,-44),(20,-46),(48,-60),(70,-92),(80,-112),(88,-126),(93,-112),(112,-100),(132,-80),(128,-70),(112,-72),(98,-76),(88,-60),(78,-34),(66,-12),(40,-2),(0,2),(-40,2),(-66,-4),(-80,-14)), c)
    for a in (((56,-14),(92,2),(122,-6),(134,4)), ((44,-6),(76,20),(104,26),(112,36)), ((-62,-10),(-92,14),(-122,12),(-134,24)), ((-50,-4),(-72,28),(-104,38),(-112,48))):
        ln(d, q(*a[:2]), c, 17 * k); ln(d, q(*a[1:]), c, 10 * k); [el(d, *q(p)[0], 5 * k, 5 * k, c) for p in a[1:]]
    pg(d, q((-74,-36),(-104,-44),(-138,-30),(-152,-10),(-128,-20),(-100,-24),(-76,-20)), c)
    pg(d, q((66,-94),(84,-116),(60,-104),(40,-76),(24,-52),(46,-56)), c)
def atli(d, x, y, k, c, mizrak=True, yay=False, fl="#c8202f"):
    """Dörtnala bozkır süvarisi (sağa doğru)."""
    q = lambda *a: [(x + k * u, y + k * v) for u, v in a]
    _govde(d, q, c, k)
    pg(d, q((-22,-42),(-18,-92),(-8,-108),(14,-108),(22,-90),(18,-42)), c); el(d, *q((5,-122))[0], 14 * k, 15 * k, c); pg(d, q((-12,-124),(5,-156),(21,-124)), c); pg(d, q((-13,-122),(-22,-104),(-8,-112)), c)
    ln(d, q((4,-50),(26,-26),(14,4)), c, 13 * k)
    if yay:
        ln(d, q((10,-98),(52,-104)), c, 9 * k); ln(d, q((46,-146),(60,-128),(56,-104),(60,-80),(46,-62)), c, 5 * k); ln(d, q((46,-146),(14,-104),(46,-62)), c, 2 * k); ln(d, q((14,-104),(78,-106)), c, 3 * k)
    elif mizrak:
        ln(d, q((12,-96),(34,-78)), c, 9 * k); ln(d, q((-44,-44),(118,-190)), c, 5 * k); pg(d, q((110,-190),(134,-206),(122,-180)), c); pg(d, q((104,-178),(60,-176),(74,-162),(48,-150),(90,-164)), fl)
def otag(d, x, y, k, c, acik, isik):
    q = lambda *a: [(x + k * u, y + k * v) for u, v in a]
    pg(d, q((-250,0),(-238,-150),(-60,-268),(60,-268),(238,-150),(250,0)), c); pg(d, q((-60,-266),(-40,-292),(40,-292),(60,-266)), c)
    for v in (-150, -118): ln(d, q((-238,v),(238,v)), acik, 6 * k)
    for u in range(-222, 223, 37): pg(d, q((u-13,-134),(u,-146),(u+13,-134),(u,-122)), acik)
    pg(d, q((-52,0),(-52,-104),(52,-104),(52,0)), acik); pg(d, q((-40,0),(-40,-94),(40,-94),(40,0)), isik)
    for u in (-330, 330):                                                    # tuğ
        ln(d, q((u,10),(u,-330)), c, 8 * k); el(d, *q((u,-338))[0], 11 * k, 11 * k, acik)
        for j in range(3): pg(d, q((u-24,-318+j*52),(u+24,-318+j*52),(u+15,-274+j*52),(u,-262+j*52),(u-15,-274+j*52)), c); ln(d, q((u-24,-318+j*52),(u+24,-318+j*52)), acik, 5 * k)
def s_atlilar(p, t):
    a, d = tuval(); tepe(d, 1330, 120, _k(p, 0), t)
    b, e = tuval(); tepe(e, 1535, 34, _k(p, 1), t + 1); [atli(e, x, 1500 + 10 * (i % 2), .62, _k(p, 1), i % 2 == 0) for i, x in enumerate((110, 330, 560, 790, 1010, 1200))]
    c, f = tuval(); [atli(f, x, y, 1.35, _k(p, 2), i != 1, i == 1) for i, (x, y) in enumerate(((190, 1660), (620, 1690), (1060, 1655)))]; tepe(f, 1755, 26, _k(p, 2), t + 2)
    return [Katman(bitir(a), 5), Katman(bitir(b), 22, 4), Katman(bitir(c), 44, 7)]
def s_otag(p, t):
    a, d = tuval(); tepe(d, 1340, 110, _k(p, 0), t)
    b, e = tuval(); tepe(e, 1600, 24, _k(p, 1), t + 1); [cadir(e, x, y, .72, _k(p, 1), p[6]) for x, y in ((120, 1590), (1120, 1590))]; otag(e, AW / 2, 1680, 1.12, _k(p, 2), karis(rgb(_k(p, 2)), rgb(p[2]), .45), p[6])
    c, f = tuval(); tepe(f, 1712, 22, _k(p, 2), t + 2)
    return [Katman(bitir(a), 5), Katman(bitir(b), 11), Katman(bitir(c), 24)]
def s_oklar(p, t):
    a, d = tuval(); tepe(d, 1340, 110, _k(p, 0), t); r = random.Random(t)
    b, e = tuval()
    for i in range(34):
        x, y, L = r.uniform(-60, AW), r.uniform(1060, 1330), r.uniform(70, 120); y -= x * .06; w = r.uniform(3, 5)
        ln(e, [(x, y), (x + L, y - L * .3)], p[2], w); pg(e, [(x + L - 4, y - L*.3 - 9), (x + L + 22, y - L*.3 - 7), (x + L + 2, y - L*.3 + 9)], p[2]); [ln(e, [(x + j, y - j * .3), (x + j - 13, y - j * .3 + o)], p[6], 3) for j in (2, 9, 16) for o in (-6, 12)]
    c, f = tuval(); [atli(f, x, y, k, _k(p, 2), False, True) for x, y, k in ((170, 1640, 1.1), (560, 1680, 1.35), (980, 1645, 1.1))]; tepe(f, 1750, 26, _k(p, 2), t + 2)
    return [Katman(bitir(a), 5), Katman(bitir(b), 46), Katman(bitir(c), 26, 5)]
def s_cember(p, t):
    """Dağdaki kuşatma: ortada sıkışan ordu, iki yanda süvariler."""
    a, d = tuval(); pg(d, [(0, 1520), (230, 1400), (430, 1210), (AW/2, 1120), (820, 1220), (1020, 1400), (AW, 1500), (AW, H), (0, H)], _k(p, 0))
    r = random.Random(t)
    for x in range(470, 790, 26):
        y = 1222 + abs(x - AW/2) * .32 + r.uniform(-5, 5); ln(d, [(x + 6, y + 14), (x + 6, y - 78)], _k(p, 1), 3); el(d, x, y - 6, 9, 11, _k(p, 1)); el(d, x, y + 20, 14, 24, _k(p, 1))
    for x in (520, 625, 730): pg(d, [(x + 6, 1130), (x + 62, 1146), (x + 6, 1168)], "#d8a531"); ln(d, [(x + 6, 1240), (x + 6, 1126)], _k(p, 1), 4)
    b, e = tuval(); tepe(e, 1560, 30, _k(p, 1), t + 1); [atli(e, x, 1525, .66, _k(p, 1), True) for x in (90, 300, 510, 730, 950, 1160)]
    c, f = tuval(); [atli(f, x, y, 1.25, _k(p, 2), i % 2 == 0, i % 2 == 1) for i, (x, y) in enumerate(((160, 1685), (600, 1705), (1050, 1680)))]; tepe(f, 1765, 22, _k(p, 2), t + 2)
    return [Katman(bitir(a), 4), Katman(bitir(b), 20, 4), Katman(bitir(c), 40, 6)]
def s_kale(p, t, asker=True):
    """Bozkırdaki toprak surlu kale, önünde kuşatan ordu."""
    a, d = tuval(); tepe(d, 1320, 120, _k(p, 0), t)
    b, e = tuval(); c1 = _k(p, 1); ac = karis(rgb(c1), rgb(p[2]), .3)
    tepe(e, 1530, 20, c1, t + 1); pg(e, [(200, 1560), (222, 1300), (AW-222, 1300), (AW-200, 1560)], c1)
    for x in range(222, AW - 240, 44): rc(e, x, 1276, x + 26, 1302, c1)
    for x in (215, AW - 215, AW/2 - 120, AW/2 + 120):
        pg(e, [(x-62, 1560), (x-50, 1205), (x+50, 1205), (x+62, 1560)], c1)
        for j in (-50, -14, 22): rc(e, x + j, 1180, x + j + 28, 1207, c1)
        rc(e, x - 8, 1255, x + 8, 1290, p[6])
    for y in range(1340, 1540, 40): ln(e, [(290, y), (AW/2 - 190, y)], ac, 2); ln(e, [(AW/2 + 190, y), (AW - 290, y)], ac, 2)
    rc(e, AW/2 - 42, 1420, AW/2 + 42, 1560, _k(p, 2)); el(e, AW/2, 1420, 42, 42, _k(p, 2))
    c, f = tuval()
    if asker: ordu(f, 1690, _k(p, 2), "#d8a531", t)
    else:                                                        # yapım iskelesi
        for x in (330, 420, 510, 730, 820, 910): ln(f, [(x, 1700), (x, 1250)], _k(p, 2), 7)
        for y in (1300, 1420, 1540): ln(f, [(300, y), (540, y)], _k(p, 2), 7); ln(f, [(700, y), (940, y)], _k(p, 2), 7)
        for x, y in ((370, 1300), (470, 1420), (770, 1420), (870, 1300), (350, 1540), (880, 1540)): el(f, x, y - 66, 13, 14, _k(p, 2)); pg(f, [(x-17, y), (x-13, y-52), (x+13, y-52), (x+17, y)], _k(p, 2)); ln(f, [(x, y-42), (x+28, y-62)], _k(p, 2), 7)
    tepe(f, 1740, 20, _k(p, 2), t + 2)
    return [Katman(bitir(a), 5), Katman(bitir(b), 12), Katman(bitir(c), 26, 3)]
def s_kaleyapi(p, t): return s_kale(p, t, False)
def deve(d, x, y, k, c, yuk):
    """Çift hörgüçlü yüklü deve (sağa doğru)."""
    q = lambda *a: [(x + k * u, y + k * v) for u, v in a]
    pg(d, q((-92,-92),(-84,-122),(-62,-134),(-50,-172),(-32,-178),(-16,-140),(10,-138),(22,-174),(40,-178),(56,-138),(76,-122),(92,-104),(112,-118),(120,-160),(122,-196),(136,-212),(160,-206),(176,-190),(172,-180),(148,-180),(142,-150),(132,-104),(108,-78),(70,-66),(-70,-66)), c)
    for u, w in ((-80, -92), (-56, -48), (54, 44), (76, 92)): ln(d, q((u,-80),((u+w)/2+6,-36),(w,0)), c, 13 * k)
    ln(d, q((-90,-112),(-106,-80),(-102,-62)), c, 6 * k)
    pg(d, q((-34,-150),(26,-150),(34,-84),(-42,-84)), yuk); ln(d, q((-38,-116),(30,-116)), c, 4 * k); ln(d, q((-4,-150),(-4,-84)), c, 4 * k)
def s_kervan(p, t):
    a, d = tuval(); tepe(d, 1330, 130, _k(p, 0), t)
    b, e = tuval(); tepe(e, 1545, 40, _k(p, 1), t + 1); [deve(e, x, 1532, .5, _k(p, 1), karis(rgb(_k(p, 1)), rgb(p[6]), .35)) for x in (120, 330, 540, 750, 960, 1170)]
    c, f = tuval(); tepe(f, 1735, 16, _k(p, 2), t + 2); yk = ("#b3262e", "#c98a2b", "#7d3a78")
    for i, x in enumerate((190, 610, 1030)): deve(f, x, 1735, 1.12, _k(p, 2), yk[i])
    ln(f, [(330, 1545), (420, 1590), (500, 1610)], _k(p, 2), 3); ln(f, [(750, 1545), (840, 1590), (920, 1610)], _k(p, 2), 3)
    return [Katman(bitir(a), 5), Katman(bitir(b), 20, 2), Katman(bitir(c), 40, 3)]
def s_elcilik(p, t):
    """İstanbul surlarına varan elçilik kervanı."""
    a, d = tuval(); tepe(d, 1330, 60, _k(p, 0), t)
    b, e = tuval(); sur(e, 1480, _k(p, 1), p[2], p[6], t)
    c, f = tuval(); tepe(f, 1735, 16, _k(p, 2), t + 2)
    for x, y in ((190, "#b3262e"), (610, "#c98a2b"), (1030, "#7d3a78")): deve(f, x, 1735, 1.05, _k(p, 2), y)
    return [Katman(bitir(a), 4), Katman(bitir(b), 12), Katman(bitir(c), 38, 3)]
def s_demirci(p, t):
    """Demirci ocağı: örs, kızgın kılıç, kıvılcımlar."""
    r = random.Random(t); a, d = tuval(); pg(d, [(0, 1400), (260, 1180), (560, 1290), (860, 1120), (AW, 1330), (AW, H), (0, H)], _k(p, 0))
    b, e = tuval(); c1 = _k(p, 1); tepe(e, 1590, 18, c1, t + 1)
    pg(e, [(130, 1610), (150, 1330), (230, 1260), (230, 1090), (330, 1090), (330, 1260), (420, 1330), (440, 1610)], c1)
    el(e, 285, 1480, 74, 78, "#e2571f"); rc(e, 211, 1480, 359, 1580, "#e2571f"); el(e, 285, 1520, 48, 52, "#ffc247"); rc(e, 237, 1520, 333, 1580, "#ffc247")
    c, f = tuval(); k = _k(p, 2); tepe(f, 1725, 16, k, t + 2); X = 760
    rc(f, X - 90, 1610, X + 90, 1740, k); pg(f, [(X-62, 1612), (X-40, 1560), (X-120, 1535), (X-130, 1490), (X+120, 1490), (X+215, 1505), (X+110, 1540), (X+42, 1560), (X+64, 1612)], k)
    pg(f, [(X-180, 1478), (X+130, 1474), (X+165, 1482), (X+130, 1490), (X-180, 1488)], "#ff8a2a"); pg(f, [(X-60, 1480), (X+130, 1477), (X+155, 1482), (X+130, 1486), (X-60, 1486)], "#ffe08a"); rc(f, X - 250, 1475, X - 180, 1492, k); rc(f, X - 188, 1455, X - 178, 1512, k)
    ln(f, [(X + 30, 1440), (X + 210, 1330)], k, 15); pg(f, [(X-14, 1400), (X+40, 1370), (X+80, 1440), (X+26, 1470)], k)
    for _ in range(46):
        w, u = r.uniform(3.3, 6.1), r.uniform(30, 230); x, y = X + 20 + math.cos(w) * u, 1474 + math.sin(w) * u * .9; ln(f, [(x, y), (x + math.cos(w) * 15, y + math.sin(w) * 15)], r.choice(("#ffd166", "#ff9a3c", "#fff0c0")), r.uniform(2, 4))
    return [Katman(bitir(a), 5), Katman(bitir(b), 12), Katman(bitir(c), 26)]
MUREKKEP = "#0c1524"                                                          # kar üstündeki siluetler
def yukari(kat, *ns):
    """Katmanları yukarı alır; alt boşluk son satırla dolar (altyazı boş karın üstünde kalsın diye)."""
    for q, n in zip(kat, ns):
        q.y0 -= n; q.renk = np.concatenate([q.renk, np.repeat(q.renk[-1:], n, 0)]); q.ters = np.concatenate([q.ters, np.repeat(q.ters[-1:], n, 0)])
    q = kat[-1]; g = np.clip((np.arange(q.y0, q.y0 + len(q.renk)) - 1430) / 330, 0, 1)[:, None, None] * .86   # Instagram'ın beyaz yazıları okunsun
    q.renk = (q.renk * (1 - g) + np.array(rgb("#14263d")) * g * (1 - q.ters / 255)).astype(np.uint8)
    return kat
def okuz(d, x, y, k, c):
    """Kağnı öküzü (sağa doğru); y = zemin."""
    q = lambda *a: [(x + k * u, y + k * v) for u, v in a]
    pg(d, q((-100,-128),(-60,-138),(0,-132),(38,-150),(62,-146),(84,-132),(108,-130),(134,-112),(140,-94),(128,-84),(106,-90),(88,-86),(76,-58),(52,-48),(-20,-44),(-70,-50),(-98,-62),(-106,-96)), c)
    for u, w in ((-88,-96),(-64,-52),(42,36),(62,76)): ln(d, q((u,-70),(u+(6 if w>u else -6),-34),(w,0)), c, 15 * k); el(d, *q((w+3,-3))[0], 10 * k, 6 * k, c)
    ln(d, q((96,-128),(100,-152),(118,-166)), c, 7 * k); ln(d, q((-102,-120),(-116,-88),(-112,-52)), c, 5 * k); el(d, *q((-112,-48))[0], 6 * k, 11 * k, c); ln(d, q((90,-122),(74,-116)), c, 9 * k)
def teker(d, x, y, r, c, acik):
    el(d, x, y, r, r, c); el(d, x, y, r * .86, r * .86, acik); el(d, x, y, r * .78, r * .78, c); rc(d, x - r * .8, y - r * .1, x + r * .8, y + r * .1, acik); el(d, x, y, r * .2, r * .2, acik)
def kagni(d, x, y, k, c, acik, yuk, bebek=False, ortu=None):
    """Cephane yüklü kağnı ve öküzü; x = tekerlek."""
    q = lambda *a: [(x + k * u, y + k * v) for u, v in a]
    okuz(d, x + 262 * k, y - 8 * k, .98 * k, karis(rgb(c), rgb(acik), .18)); ln(d, q((-150,-92),(130,-92),(312,-128)), c, 13 * k)
    pg(d, q((-160,-100),(140,-100),(140,-84),(-160,-84)), c)
    if ortu: pg(d, q((-150,-100),(-146,-158),(-104,-196),(-40,-186),(20,-200),(84,-184),(122,-150),(130,-100)), ortu); [ln(d, q((u,-104),(u+10,-150),(u+2,-184)), karis(rgb(ortu), rgb(c), .35), 4 * k) for u in (-96,-30,36,84)]
    else:
        for i, u in enumerate((-146,-54,38)): pg(d, q((u,-100),(u,-154),(u+84,-154),(u+84,-100)), yuk); ln(d, q((u,-127),(u+84,-127)), c, 4 * k); ln(d, q((u+42,-154),(u+42,-100)), c, 4 * k)
        for u in (-104,-10): pg(d, q((u,-158),(u,-206),(u+84,-206),(u+84,-158)), yuk); ln(d, q((u,-182),(u+84,-182)), c, 4 * k)
    if bebek: el(d, *q((-8,-212))[0], 44 * k, 22 * k, "#b3262e"); el(d, *q((26,-218))[0], 15 * k, 15 * k, "#f3dcc2"); ln(d, q((-34,-226),(-26,-200)), "#ffd98a", 4 * k); ln(d, q((-10,-232),(-4,-194)), "#ffd98a", 4 * k)
    for u in (-154,-80,-6,68,136): ln(d, q((u,-88),(u,-132)), c, 7 * k)
    teker(d, x - 6 * k, y - 50 * k, 56 * k, c, acik); okuz(d, x + 312 * k, y, 1.06 * k, c); ln(d, q((336,-152),(358,-110)), acik, 7 * k)
def kadin(d, x, y, k, c, ortu, bebek=False):
    """Yürüyen köylü kadın: yazma, uzun etek, elinde değnek."""
    q = lambda *a: [(x + k * u, y + k * v) for u, v in a]
    ln(d, q((-14,-20),(-26,0)), c, 13 * k); ln(d, q((18,-20),(30,0)), c, 13 * k)
    pg(d, q((-22,-120),(20,-120),(36,-66),(44,-14),(-40,-14),(-32,-70)), c); pg(d, q((-26,-176),(18,-178),(28,-150),(24,-112),(-26,-112),(-32,-148)), c)
    pg(d, q((-30,-172),(-26,-206),(-8,-226),(14,-224),(24,-206),(22,-190),(30,-168),(6,-150),(-30,-136),(-46,-146)), ortu); el(d, *q((13,-203))[0], 11 * k, 14 * k, "#e9cdb0")
    ln(d, q((6,-162),(38,-138),(58,-146)), c, 13 * k); ln(d, q((60,-206),(56,0)), "#3a2616", 6 * k)
    if bebek: el(d, *q((-34,-146))[0], 20 * k, 34 * k, "#b3262e"); el(d, *q((-34,-176))[0], 13 * k, 13 * k, "#f3dcc2")
def _dag(p, t, n=5):
    a, d = tuval(); r = random.Random(t); x = -80
    while x < AW + 80:                                                       # karlı dağlar, çamlar
        w, h = r.uniform(300, 460), r.uniform(170, 300); pg(d, [(x, 1400), (x + w / 2, 1330 - h), (x + w, 1400)], _k(p, 0)); u = x + w / 2; v = 1330 - h
        pg(d, [(u, v), (u + w * .13, v + h * .33), (u + w * .05, v + h * .28), (u, v + h * .4), (u - w * .06, v + h * .27), (u - w * .13, v + h * .35)], p[5]); x += w * .62
    rc(d, 0, 1380, AW, H, _k(p, 0)); return a
def _cam(d, x, y, k, c, kar):
    rc(d, x - 5 * k, y - 20 * k, x + 5 * k, y, c)
    for i, (w, h) in enumerate(((52, 0), (42, 36), (30, 70))): pg(d, [(x - w*k, y - (14+h)*k), (x, y - (84+h)*k), (x + w*k, y - (14+h)*k)], c); pg(d, [(x - w*.42*k, y - (54+h)*k), (x, y - (84+h)*k), (x + w*.42*k, y - (54+h)*k), (x, y - (62+h)*k)], kar)
def s_kagni(p, t, tek=False):
    b, e = tuval(); r = random.Random(t); tepe(e, 1500, 40, _k(p, 1), t + 1); c1 = karis(rgb(MUREKKEP), rgb(_k(p, 1)), .35)
    for x in (60, 170, 880, 1010, 1130, 1200): _cam(e, x, 1520 + r.uniform(-14, 14), r.uniform(.8, 1.25), c1, p[5])
    if not tek: [(kagni(e, x, 1530, .42, c1, _k(p, 1), karis(rgb("#8a6a3e"), rgb(_k(p, 1)), .3)), kadin(e, x + 225, 1530, .5, c1, "#8d3a45")) for x in (120, 480, 840)]
    c, f = tuval(); tepe(f, 1738, 14, p[5], t + 2)
    kagni(f, 390, 1738, 1.06, MUREKKEP, "#5a7391", "#8a6a3e", tek, "#6d3f52" if tek else None); kadin(f, 985, 1742, 1.18, MUREKKEP, "#b3262e")
    ln(f, [(0, 1766), (390, 1762)], _k(p, 1), 6); ln(f, [(0, 1786), (320, 1782)], _k(p, 1), 6)
    return yukari([Katman(bitir(_dag(p, t)), 5), Katman(bitir(b), 14), Katman(bitir(c), 24)], 110, 230, 345)
def s_yalniz(p, t): return s_kagni(p, t, True)
def s_inebolu(p, t):
    """İnebolu kıyısı: açıkta vapur, kıyıya cephane taşıyan kayıklar."""
    a, d = tuval(); su(d, 1360, rgb(_k(p, 0)), rgb(p[5]), t); k = karis(rgb(MUREKKEP), rgb(_k(p, 0)), .25)
    pg(d, [(330, 1330), (850, 1330), (810, 1392), (370, 1392)], k); rc(d, 470, 1282, 700, 1332, k); rc(d, 560, 1200, 604, 1284, k); rc(d, 560, 1216, 604, 1230, "#b3262e"); ln(d, [(400, 1332), (400, 1190)], k, 6); ln(d, [(780, 1332), (780, 1200)], k, 6); [el(d, x, 1352, 6, 6, p[6]) for x in range(420, 800, 52)]
    for i in range(7): el(d, 570 - i * 34, 1180 - i * 17, 22 + i * 6, 17 + i * 5, karis(rgb(p[1]), rgb(k), .35))
    b, e = tuval()
    for x, y in ((250, 1520), (640, 1560), (1010, 1515)):                    # kayıklar
        pg(e, [(x-125, y-34), (x+130, y-40), (x+88, y+14), (x-84, y+14)], MUREKKEP); [pg(e, [(x+u, y-40), (x+u, y-72), (x+u+46, y-72), (x+u+46, y-40)], "#8a6a3e") for u in (-50, 2)]
        for u in (-86, 78): el(e, x+u, y-104, 13, 14, MUREKKEP); pg(e, [(x+u-19, y-36), (x+u-14, y-88), (x+u+14, y-88), (x+u+19, y-36)], MUREKKEP); ln(e, [(x+u, y-74), (x+u+(-46 if u<0 else 46), y-52), (x+u+(-92 if u<0 else 92), y+24)], MUREKKEP, 7)
    c, f = tuval(); tepe(f, 1740, 16, p[5], t + 2)
    for x, y in ((170, 1744), (262, 1744), (216, 1696), (930, 1744), (1022, 1744)): rc(f, x, y - 46, x + 86, y, "#8a6a3e"); ln(f, [(x, y - 23), (x + 86, y - 23)], MUREKKEP, 4)
    kadin(f, 470, 1748, 1.02, MUREKKEP, "#b3262e"); kadin(f, 760, 1748, 1.0, MUREKKEP, "#e6dcc8")
    return yukari([Katman(bitir(a), 5), Katman(bitir(b), 16), Katman(bitir(c), 26)], 170, 250, 345)
def s_kisla(p, t):
    """Kar altında Kastamonu kışlası, kapıda duran kağnı."""
    b, e = tuval(); k = karis(rgb(MUREKKEP), rgb(_k(p, 0)), .35); tepe(e, 1590, 14, _k(p, 1), t + 1)
    rc(e, 150, 1370, AW - 150, 1600, k); pg(e, [(120, 1374), (190, 1312), (AW - 190, 1312), (AW - 120, 1374)], p[5]); rc(e, 500, 1270, 740, 1600, k); pg(e, [(476, 1276), (620, 1196), (764, 1276)], p[5])
    for y in (1400, 1492):
        for x in list(range(190, 470, 70)) + list(range(790, 1070, 70)): rc(e, x, y, x + 32, y + 52, p[6])
    el(e, 620, 1500, 46, 46, p[6]); rc(e, 574, 1500, 666, 1600, p[6]); [rc(e, x, 1330, x + 30, 1386, p[6]) for x in (540, 605, 670)]
    c, f = tuval(); tepe(f, 1742, 12, p[5], t + 2); kagni(f, 420, 1742, .92, MUREKKEP, "#5a7391", "#8a6a3e", True, "#6d3f52")
    for x in (930, 1030):                                                    # nöbetçiler, ellerinde fener
        el(f, x, 1562, 17, 20, MUREKKEP); pg(f, [(x-20, 1555), (x-16, 1526), (x+16, 1526), (x+20, 1555)], MUREKKEP); pg(f, [(x-24, 1588), (x+24, 1588), (x+36, 1712), (x-36, 1712)], MUREKKEP); rc(f, x-20, 1708, x-6, 1744, MUREKKEP); rc(f, x+6, 1708, x+20, 1744, MUREKKEP); ln(f, [(x-14, 1606), (x-58, 1636)], MUREKKEP, 12)
    el(f, 870, 1664, 34, 34, karis(rgb(p[6]), rgb(p[5]), .55)); rc(f, 860, 1644, 880, 1680, p[6]); ln(f, [(870, 1636), (870, 1646)], MUREKKEP, 4)
    return yukari([Katman(bitir(_dag(p, t)), 5), Katman(bitir(b), 11), Katman(bitir(c), 20)], 110, 245, 345)
YER = 1395                                                                  # Millî Mücadele sahnelerinde zemin: altyazı bunun altında kalır
def kisi(d, x, y, k, c, tip="efe", tufek="omuz", renk="#b3262e", yon=1):
    """Ayakta siluet: efe, kalpak, kadin, sarik, kepi, cocuk. yon: 1 sağa, -1 sola bakar."""
    q = lambda *a: [(x + yon * k * u, y + k * v) for u, v in a]; ten = "#e2bf9c"
    if tip == "efe":                                                          # kısa dizlik, çizme, kuşak, sarılı fes
        for u in (-15, 15): pg(d, q((u-9,0),(u-8,-56),(u+8,-56),(u+14,0)), c); pg(d, q((u-15,-52),(u-13,-104),(u+14,-104),(u+14,-52)), c)
        pg(d, q((-28,-96),(-32,-168),(-16,-178),(16,-178),(32,-168),(28,-96)), c); pg(d, q((-29,-122),(29,-122),(28,-98),(-28,-98)), renk)
        el(d, *q((3,-194))[0], 14 * k, 17 * k, ten); pg(d, q((-17,-200),(-14,-226),(18,-226),(20,-200)), renk); pg(d, q((-20,-198),(22,-198),(20,-212),(-19,-212)), "#e9d9b0"); pg(d, q((-18,-206),(-30,-180),(-20,-184),(-10,-200)), "#e9d9b0")
    elif tip in ("kadin", "cocuk"):
        ln(d, q((-12,-20),(-16,0)), c, 13 * k); ln(d, q((14,-20),(20,0)), c, 13 * k)
        pg(d, q((-24,-110),(24,-110),(38,-16),(-36,-16)), c); pg(d, q((-26,-168),(-14,-178),(16,-178),(28,-168),(25,-106),(-25,-106)), c); el(d, *q((5,-197))[0], 13 * k, 16 * k, ten)
        pg(d, q((-21,-172),(-18,-206),(-4,-222),(14,-220),(20,-206),(4,-204),(-2,-190),(2,-172),(-28,-142)), renk)
    else:
        for u in (-13, 13): pg(d, q((u-10,0),(u-9,-70),(u+9,-70),(u+13,0)), c)
        pg(d, q((-30,-52),(-32,-166),(-16,-178),(16,-178),(32,-166),(30,-52)), c); el(d, *q((3,-194))[0], 14 * k, 17 * k, ten)
        if tip == "kalpak": pg(d, q((-19,-200),(-16,-232),(20,-232),(23,-200)), c); el(d, *q((14,-214))[0], 5 * k, 5 * k, renk)
        elif tip == "sac": pg(d, q((-13,-190),(-17,-206),(-8,-218),(12,-219),(19,-207),(16,-202),(0,-204),(-6,-190)), "#3a2616" if sum(rgb(c)) > 90 else "#5b3d26")
        elif tip == "kepi": pg(d, q((-16,-202),(-14,-222),(16,-222),(18,-206),(30,-202)), renk)
        else: el(d, *q((2,-212))[0], 23 * k, 13 * k, "#f0e6d0"); pg(d, q((-11,-218),(-8,-234),(12,-234),(14,-218)), renk); pg(d, q((-8,-184),(14,-184),(6,-164)), c)
    if tufek == "omuz": ln(d, q((-24,-96),(34,-226)), c, 6 * k); ln(d, q((22,-160),(30,-126),(4,-150)), c, 12 * k)
    elif tufek == "nisan": ln(d, q((-4,-166),(98,-172)), c, 7 * k); ln(d, q((14,-160),(44,-150),(62,-168)), c, 12 * k)
    elif tufek == "tabanca": ln(d, q((16,-164),(66,-170)), c, 12 * k); pg(d, q((62,-180),(90,-180),(90,-173),(72,-172),(70,-158),(62,-158)), c)
    elif tufek == "yer": ln(d, q((40,0),(40,-140)), c, 7 * k); ln(d, q((22,-160),(40,-122)), c, 12 * k)
    else: ln(d, q((-22,-164),(-32,-104)), c, 12 * k); ln(d, q((22,-164),(32,-104)), c, 12 * k)
def binici(d, x, y, k, c, tip="kalpak", renk="#b3262e", boy=1.):
    """Atlı milis: at atli() ile aynı, binici tüfekli."""
    q = lambda *a: [(x + k * u, y + k * v) for u, v in a]; z = lambda *a: [(x + k * (4 + boy * (u - 4)), y + k * (-44 + boy * (v + 44))) for u, v in a]
    _govde(d, q, c, k); pg(d, z((-22,-42),(-19,-94),(-8,-108),(14,-108),(23,-92),(18,-42)), c); el(d, *z((7,-122))[0], 12 * k * boy, 14 * k * boy, "#e2bf9c")
    ln(d, q((4,-50),(26,-26),(14,4)), c, 13 * k * boy); ln(d, z((-34,-64),(34,-150)), c, 5 * k); ln(d, z((14,-94),(34,-72)), c, 9 * k * boy)
    if tip == "kalpak": pg(d, z((-9,-126),(-7,-152),(20,-152),(23,-126)), c)
    elif tip == "efe": pg(d, z((-9,-128),(-7,-148),(18,-148),(20,-128)), renk); pg(d, z((-11,-125),(21,-125),(19,-136),(-10,-136)), "#e9d9b0")
    else: pg(d, z((-10,-102),(-10,-132),(4,-144),(18,-140),(20,-130),(4,-128),(0,-112),(-30,-88),(-26,-112)), renk)
def _zemin(f, p, t): tepe(f, YER + 6, 12, _k(p, 2), t + 2); rc(f, 0, YER + 30, AW, H, _k(p, 2))
def s_malgac(p, t, ates=False):
    """Demiryolu köprüsü ve karakol; önde efeler."""
    a, d = tuval(); tepe(d, 1130, 130, _k(p, 0), t); rc(d, 0, 1200, AW, H, _k(p, 0))
    b, e = tuval(); k = _k(p, 1); tepe(e, 1290, 20, k, t + 1); rc(e, 0, 1320, AW, H, k); kp = karis(rgb(k), rgb(_k(p, 2)), .75)
    rc(e, 120, 1112, 1010, 1134, kp)
    for x in range(140, 1000, 172): rc(e, x, 1134, x + 24, 1330, kp); ln(e, [(x + 12, 1134), (x + 98, 1050), (x + 184, 1134)], kp, 9) if x < 830 else None
    ln(e, [(238, 1050), (926, 1050)], kp, 9); [ln(e, [(x, 1050), (x, 1134)], kp, 7) for x in range(238, 940, 172)]
    rc(e, 1020, 1060, 1190, 1310, kp); pg(e, [(1004, 1064), (1105, 1002), (1206, 1064)], kp); [rc(e, x, 1110, x + 30, 1156, p[6]) for x in (1048, 1120)]
    if ates:
        r = random.Random(t)
        for rr, cc in ((150, "#7c2414"), (108, "#e2571f"), (66, "#ffc247"), (30, "#fff3c4")): pg(e, [(580 + rr * (1 if i % 2 else .62) * math.cos(i * .349), 1110 + rr * (1 if i % 2 else .62) * math.sin(i * .349)) for i in range(18)], cc)
        for _ in range(46): w, u = r.uniform(3.3, 6.1), r.uniform(120, 330); X, Y = 580 + math.cos(w) * u, 1110 + math.sin(w) * u * .8; pg(e, [(X-6, Y-5), (X+7, Y-3), (X+3, Y+8)], r.choice((kp, "#ff9a3c", "#ffc247")))
    c, f = tuval(); _zemin(f, p, t)
    for i, x in enumerate((150, 300, 460, 800, 960)): kisi(f, x, YER + 8, .92 + .06 * (i % 3), _k(p, 2), "efe", "nisan" if i in (1, 2) else "omuz", "#b3262e" if i % 2 else "#c98a2b")
    return [Katman(bitir(a), 5), Katman(bitir(b), 11), Katman(bitir(c), 22)]
def s_malgacates(p, t): return s_malgac(p, t, True)
def s_efeler(p, t):
    a, d = tuval(); tepe(d, 1150, 150, _k(p, 0), t); rc(d, 0, 1240, AW, H, _k(p, 0))
    b, e = tuval(); tepe(e, 1290, 40, _k(p, 1), t + 1); rc(e, 0, 1330, AW, H, _k(p, 1)); [kisi(e, x, 1300, .56, karis(rgb(_k(p, 1)), rgb(_k(p, 2)), .6), "efe", "omuz", karis(rgb("#b3262e"), rgb(_k(p, 1)), .4)) for x in (90, 210, 330, 860, 980, 1100)]
    c, f = tuval(); _zemin(f, p, t); kisi(f, 380, YER + 10, 1.18, _k(p, 2), "efe", "yer", "#c98a2b"); kisi(f, 620, YER + 6, 1.5, _k(p, 2), "efe", "yer"); kisi(f, 870, YER + 10, 1.18, _k(p, 2), "efe", "omuz", "#7d3a78")
    return [Katman(bitir(a), 5), Katman(bitir(b), 11), Katman(bitir(c), 20)]
def s_sokak(p, t, olay=0):
    """Maraş sokağı: hamam kubbesi, cumbalı evler, sütçü dükkânı. olay: 0 boş, 1 devriye ve kadınlar, 2 Sütçü İmam."""
    a, d = tuval(); tepe(d, 1110, 110, _k(p, 0), t); rc(d, 0, 1180, AW, H, _k(p, 0)); minare(d, 660, 1240, 300, _k(p, 0), 20)
    b, e = tuval(); k = _k(p, 1); kk = karis(rgb(k), rgb(_k(p, 2)), .5); rc(e, 0, 1340, AW, H, k)
    rc(e, 420, 1180, 760, 1400, k); [(el(e, x, 1184, z, z * .8, k), ln(e, [(x, 1184 - z), (x, 1160 - z)], k, 5)) for x, z in ((500, 62), (620, 84), (715, 48))]; el(e, 590, 1300, 36, 36, p[6]); rc(e, 554, 1300, 626, 1400, p[6])
    for x, w, h in ((60, 190, 330), (250, 170, 270), (980, 220, 300)):
        rc(e, x, 1400 - h, x + w, 1400, kk); pg(e, [(x - 16, 1400 - h), (x + w * .2, 1356 - h), (x + w * .8, 1356 - h), (x + w + 16, 1400 - h)], kk); rc(e, x + 24, 1440 - h, x + w - 24, 1520 - h, _k(p, 2)); [rc(e, x + u, 1450 - h, x + u + 26, 1506 - h, p[6]) for u in range(38, int(w) - 50, 44)]
    rc(e, 770, 1190, 990, 1400, _k(p, 2)); rc(e, 792, 1240, 968, 1400, karis(rgb(p[6]), rgb(k), .25)); [pg(e, [(772 + i * 44, 1204), (816 + i * 44, 1204), (820 + i * 44, 1246), (768 + i * 44, 1246)], "#f0e6d0" if i % 2 else "#b3262e") for i in range(5)]
    for x in (806, 850): pg(e, [(x, 1400), (x - 3, 1348), (x + 6, 1334), (x + 6, 1322), (x + 26, 1322), (x + 26, 1334), (x + 35, 1348), (x + 32, 1400)], "#c9d2d8")
    c, f = tuval(); _zemin(f, p, t); kc = _k(p, 2)
    if olay == 1: [kisi(f, x, YER + 8, .98, kc, "kepi", "omuz", "#3f6ea8") for x in (190, 310)]; [kisi(f, x, YER + 8, .94, kc, "kadin", None, r) for x, r in ((560, "#e6dcc8"), (660, "#7d3a78"), (750, "#e6dcc8"))]
    elif olay == 2: kisi(f, 800, YER + 8, 1.3, kc, "sarik", "tabanca", "#b3262e", -1); [kisi(f, x, YER + 8, .98, kc, "kepi", None, "#3f6ea8") for x in (170, 290)]
    else: kisi(f, 900, YER + 8, 1.12, kc, "sarik", None); kisi(f, 340, YER + 8, .96, kc, "sarik", None, "#c98a2b"); kisi(f, 430, YER + 8, .92, kc, "kadin", None, "#e6dcc8")
    return [Katman(bitir(a), 5), Katman(bitir(b), 11), Katman(bitir(c), 18)]
def s_sokakolay(p, t): return s_sokak(p, t, 1)
def s_sutcu(p, t): return s_sokak(p, t, 2)
def s_elmali(p, t, tek=True):
    """Taş kemerli Elmalı Köprüsü; üstünde Şahin Bey."""
    a, d = tuval(); tepe(d, 1120, 150, _k(p, 0), t); rc(d, 0, 1210, AW, H, _k(p, 0))
    b, e = tuval(); su(e, 1330, rgb(_k(p, 1)), rgb(p[2]), t); K = karis(rgb(_k(p, 1)), rgb(_k(p, 2)), .8)
    c, f = tuval(); kc = _k(p, 2); pg(f, [(0, 1230), (300, 1206), (620, 1176), (940, 1206), (AW, 1230), (AW, 1420), (0, 1420)], kc)
    for x, z in ((300, 92), (620, 122), (940, 92)):
        el(f, x, 1400, z, z * 1.12, karis(rgb(_k(p, 1)), rgb(p[2]), .28)); [ln(f, [(x + (z+4) * math.cos(q), 1400 - (z+4) * 1.12 * math.sin(q)), (x + (z+24) * math.cos(q), 1400 - (z+24) * 1.12 * math.sin(q))], K, 3) for q in (.4, .8, 1.2, 1.57, 1.94, 2.34, 2.74)]
    rc(f, 0, 1400, AW, H, kc); [ln(f, [(x, 1418), (x + 90, 1418)], karis(rgb(kc), rgb(p[2]), .3), 3) for x in range(60, 1200, 170)]
    if tek: kisi(f, 620, 1182, 1.12, kc, "kalpak", "nisan", "#ffc247")
    else: [kisi(f, x, y, .84, kc, "kalpak", "nisan" if i % 2 else "yer", "#ffc247") for i, (x, y) in enumerate(((330, 1208), (450, 1196), (620, 1182), (760, 1194), (890, 1206)))]
    return [Katman(bitir(a), 5), Katman(bitir(b), 9), Katman(bitir(c), 14)]
def s_elmalicok(p, t): return s_elmali(p, t, False)
def s_konvoy(p, t):
    """Kilis yolunda askerî konvoy."""
    a, d = tuval(); tepe(d, 1130, 150, _k(p, 0), t); rc(d, 0, 1220, AW, H, _k(p, 0))
    b, e = tuval(); tepe(e, 1270, 24, _k(p, 1), t + 1); rc(e, 0, 1300, AW, H, _k(p, 1)); k = karis(rgb(_k(p, 1)), rgb(_k(p, 2)), .55); r = random.Random(t)
    for x in range(20, AW, 46): y = 1262 + r.uniform(-6, 6); el(e, x, y, 9, 11, k); el(e, x, y + 34, 15, 28, k); ln(e, [(x + 10, y + 30), (x + 16, y - 34)], k, 4)
    c, f = tuval(); _zemin(f, p, t); kc = _k(p, 2); br = karis(rgb("#9a8a60"), rgb(kc), .35)
    for x in (120, 520, 920):                                                 # brandalı kamyon
        pg(f, [(x, 1350), (x, 1262), (x + 14, 1236), (x + 186, 1236), (x + 200, 1262), (x + 200, 1350)], br); [ln(f, [(x + u, 1238), (x + u, 1348)], kc, 4) for u in (50, 100, 150)]; rc(f, x - 6, 1346, x + 318, 1366, kc)
        pg(f, [(x + 206, 1350), (x + 206, 1272), (x + 252, 1272), (x + 262, 1306), (x + 316, 1312), (x + 320, 1350)], kc); pg(f, [(x + 216, 1282), (x + 244, 1282), (x + 252, 1306), (x + 216, 1306)], p[6]); el(f, x + 320, 1328, 9, 9, "#fff0b8")
        for u in (52, 262): el(f, x + u, 1368, 33, 33, kc); el(f, x + u, 1368, 14, 14, br)
    return [Katman(bitir(a), 5), Katman(bitir(b), 12), Katman(bitir(c), 30, 2)]
def _suvari(p, t, on, arka):
    a, d = tuval(); tepe(d, 1130, 150, _k(p, 0), t); rc(d, 0, 1220, AW, H, _k(p, 0))
    b, e = tuval(); tepe(e, 1280, 30, _k(p, 1), t + 1); rc(e, 0, 1310, AW, H, _k(p, 1)); k = karis(rgb(_k(p, 1)), rgb(_k(p, 2)), .55); [binici(e, x, 1256, .6, k, arka[i % len(arka)], karis(rgb("#b3262e"), rgb(k), .4)) for i, x in enumerate((90, 290, 500, 720, 930, 1140))]
    c, f = tuval(); _zemin(f, p, t); [binici(f, x, 1362, z, _k(p, 2), tip, r, boy) for x, z, tip, r, boy in on]
    return [Katman(bitir(a), 5), Katman(bitir(b), 20, 3), Katman(bitir(c), 38, 5)]
def s_akinci(p, t): return _suvari(p, t, ((820, 1.42, "kadin", "#b3262e", 1), (330, 1.22, "efe", "#c98a2b", 1)), ("efe", "kalpak"))
def s_karafatma(p, t): return _suvari(p, t, ((620, 1.5, "kadin", "#26324a", 1), (180, 1.1, "kalpak", "#b3262e", 1), (1050, 1.1, "kadin", "#c98a2b", 1)), ("kalpak", "kadin"))
def s_nezahat(p, t): return _suvari(p, t, ((800, 1.42, "kalpak", "#b3262e", 1), (330, 1.2, "kadin", "#c98a2b", .72)), ("kalpak",))
def s_ordugah(p, t, kim=0):
    """Cephe gerisi: çadırlar, sancak. kim: 0 baba ile kızı, 1 kadın komutan ve müfreze, 2 kadın ve efe."""
    a, d = tuval(); tepe(d, 1120, 140, _k(p, 0), t); rc(d, 0, 1210, AW, H, _k(p, 0))
    b, e = tuval(); k = _k(p, 1); tepe(e, 1290, 20, k, t + 1); rc(e, 0, 1310, AW, H, k); kk = karis(rgb(k), rgb(_k(p, 2)), .55)
    for x in (130, 360, 850, 1080): pg(e, [(x - 105, 1310), (x, 1160), (x + 105, 1310)], kk); pg(e, [(x - 26, 1310), (x, 1214), (x + 26, 1310)], p[6]); ln(e, [(x, 1160), (x, 1140)], kk, 5)
    c, f = tuval(); _zemin(f, p, t); kc = _k(p, 2); bayrak(f, 940, 1010, 150, 390)
    if kim == 0: kisi(f, 500, YER + 8, 1.42, kc, "kalpak", None, "#ffc247"); kisi(f, 680, YER + 8, .9, kc, "cocuk", None, "#c98a2b")
    elif kim == 1: kisi(f, 600, YER + 8, 1.42, kc, "kadin", "omuz", "#26324a"); [kisi(f, x, YER + 8, 1.02, kc, tp, "omuz", r) for x, tp, r in ((190, "kalpak", "#ffc247"), (310, "kadin", "#b3262e"), (425, "kalpak", "#ffc247"), (780, "kadin", "#c98a2b"))]
    else: kisi(f, 480, YER + 8, 1.36, kc, "efe", "yer", "#c98a2b"); kisi(f, 690, YER + 8, 1.3, kc, "kadin", "yer", "#b3262e")
    return [Katman(bitir(a), 5), Katman(bitir(b), 11), Katman(bitir(c), 18)]
def s_mufreze(p, t): return s_ordugah(p, t, 1)
def s_makbule(p, t): return s_ordugah(p, t, 2)
SELCUK = 1                                                                   # Selçuklu sahneleri; zemin yine YER
def _kum(p, t, n=2):
    a, d = tuval(); r = random.Random(t)
    for i, y in enumerate((1090, 1170)[:n]):
        c = karis(rgb(_k(p, 0)), rgb(p[2]), .28 - .28 * i); pts = [(x, y + 60 * math.sin(x / 210 + t + i * 2) + 22 * math.sin(x / 90 + i)) for x in range(0, AW + 9, 8)]; pg(d, pts + [(AW, H), (0, H)], c)
        m = karis(c, rgb(_k(p, 1)), .35); k = max(range(20, len(pts) - 45), key=lambda j: -pts[j][1]); pg(d, [pts[k], *pts[k:k + 40], (pts[k + 39][0] - 90, pts[k + 39][1] + 70), (pts[k][0] + 40, pts[k][1] + 80)], m)
    return a
def fil(d, x, y, k, c, ortu, kule=True):
    """Gazneli savaş fili (sağa doğru); y = zemin."""
    q = lambda *a: [(x + k * u, y + k * v) for u, v in a]
    pg(d, q((-122,-150),(-104,-196),(-50,-214),(20,-210),(64,-206),(92,-222),(128,-222),(152,-200),(158,-166),(150,-140),(120,-128),(96,-126),(84,-96),(-96,-92),(-118,-110)), c)
    for u in (-98, -58, 34, 72): pg(d, q((u-18,-110),(u+18,-110),(u+15,0),(u-15,0)), c)
    ln(d, q((148,-160),(162,-110),(160,-62),(172,-34),(188,-36)), c, 17 * k); pg(d, q((140,-134),(176,-116),(196,-124),(174,-106),(138,-120)), "#f3e6c8"); pg(d, q((78,-208),(104,-214),(112,-170),(94,-146),(76,-164)), karis(rgb(c), rgb(ortu), .22)); el(d, *q((134,-184))[0], 4 * k, 4 * k, "#f3e6c8"); ln(d, q((-120,-150),(-134,-100)), c, 6 * k)
    pg(d, q((-70,-214),(44,-212),(52,-132),(-78,-130)), ortu); ln(d, q((-76,-142),(51,-144)), "#ffd98a", 6 * k)
    if kule:
        pg(d, q((-56,-212),(-60,-272),(34,-272),(30,-212)), c); [rc(d, *q((u,-286))[0], *q((u+16,-270))[0], c) for u in (-60,-34,-8,18)]
        for u in (-34, 8): el(d, *q((u,-306))[0], 11 * k, 13 * k, c); pg(d, q((u-15,-272),(u-12,-296),(u+12,-296),(u+15,-272)), c); ln(d, q((u+12,-270),(u+22,-352)), c, 4 * k)
def s_kuyu(p, t, kapali=True):
    """Çölde ağzı taşla kapatılmış kuyu, uzaklaşan atlılar."""
    b, e = tuval(); k = karis(rgb(_k(p, 1)), rgb(_k(p, 2)), .35); tepe(e, 1290, 26, _k(p, 1), t + 1); rc(e, 0, 1320, AW, H, _k(p, 1)); [atli(e, x, 1262, .6, k, i % 2 == 0, i % 2 == 1) for i, x in enumerate((640, 830, 1010, 1190))]
    c, f = tuval(); _zemin(f, p, t); kc = _k(p, 2); tas = karis(rgb(kc), rgb(p[2]), .42); tk = karis(rgb(kc), rgb(p[2]), .2)
    pg(f, [(330, 1400), (346, 1262), (594, 1262), (610, 1400)], tas); [(ln(f, [(334, y), (606, y)], tk, 4), [ln(f, [(x, y), (x, y + 34)], tk, 4) for x in range(362 + (y // 34 % 2) * 26, 600, 52)]) for y in (1264, 1298, 1332, 1366)]
    ln(f, [(362, 1262), (362, 1090)], kc, 15); ln(f, [(578, 1262), (578, 1090)], kc, 15); ln(f, [(338, 1096), (602, 1096)], kc, 17); el(f, 470, 1096, 20, 20, kc)
    if kapali: [el(f, x, y, z, z * .72, karis(rgb(kc), rgb(p[2]), g)) for x, y, z, g in ((392, 1244, 44, .3), (548, 1242, 46, .24), (470, 1232, 60, .36), (430, 1200, 34, .26), (516, 1198, 36, .32))]; ln(f, [(470, 1112), (470, 1138), (456, 1152)], kc, 5)
    pg(f, [(690, 1398), (700, 1340), (752, 1340), (762, 1398)], tk); el(f, 726, 1340, 26, 9, kc); pg(f, [(800, 1402), (872, 1384), (890, 1402)], tk)
    return [Katman(bitir(_kum(p, t)), 5), Katman(bitir(b), 24, 2), Katman(bitir(c), 14)]
def s_gazneli(p, t):
    b, e = tuval(); tepe(e, 1285, 24, _k(p, 1), t + 1); rc(e, 0, 1310, AW, H, _k(p, 1)); k = karis(rgb(_k(p, 1)), rgb(_k(p, 2)), .5); r = random.Random(t)
    for x in range(10, AW, 40): y = 1266 + r.uniform(-7, 7); el(e, x, y, 10, 12, k); el(e, x, y + 34, 16, 28, k); ln(e, [(x + 12, y + 30), (x + 14, y - 74)], k, 4)
    for x in (250, 700, 1120): pg(e, [(x, 1130), (x + 70, 1146), (x, 1166)], karis(rgb("#2f7d5b"), rgb(k), .2)); ln(e, [(x, 1290), (x, 1124)], k, 5)
    c, f = tuval(); _zemin(f, p, t); fil(f, 300, YER + 8, 1.2, _k(p, 2), "#2f7d5b"); fil(f, 850, YER + 8, 1.2, _k(p, 2), "#b3262e")
    return [Katman(bitir(_kum(p, t)), 5), Katman(bitir(b), 12, 2), Katman(bitir(c), 26, 3)]
def s_selcuklu(p, t):
    b, e = tuval(); tepe(e, 1285, 30, _k(p, 1), t + 1); rc(e, 0, 1312, AW, H, _k(p, 1)); k = karis(rgb(_k(p, 1)), rgb(_k(p, 2)), .5); [atli(e, x, 1258, .62, k, i % 2 == 0, i % 2 == 1, "#2b7f8c") for i, x in enumerate((90, 290, 500, 720, 930, 1140))]
    c, f = tuval(); _zemin(f, p, t); [atli(f, x, 1364, 1.36, _k(p, 2), i != 1, i == 1, "#35a3b0") for i, x in enumerate((180, 620, 1060))]
    return [Katman(bitir(_kum(p, t)), 5), Katman(bitir(b), 22, 3), Katman(bitir(c), 42, 6)]
def s_goc(p, t):
    """Yurt arayan Selçuklu obası: çadırlar, develer, atlılar."""
    b, e = tuval(); tepe(e, 1285, 24, _k(p, 1), t + 1); rc(e, 0, 1310, AW, H, _k(p, 1)); k = karis(rgb(_k(p, 1)), rgb(_k(p, 2)), .5); [cadir(e, x, 1300, .78, k, p[6]) for x in (180, 470, 1090)]
    c, f = tuval(); _zemin(f, p, t); atli(f, 1020, 1364, 1.3, _k(p, 2), True, False, "#35a3b0"); deve(f, 560, YER + 6, 1.05, _k(p, 2), "#2b7f8c"); deve(f, 180, YER + 6, 1.05, _k(p, 2), "#b3262e"); ln(f, [(330, 1218), (400, 1262), (450, 1280)], _k(p, 2), 3)
    return [Katman(bitir(_kum(p, t)), 5), Katman(bitir(b), 11), Katman(bitir(c), 28, 2)]
def s_kurultay(p, t):
    """Büyük otağ, iki yanda beyler ve sancaklar."""
    a, d = tuval(); tepe(d, 1110, 120, _k(p, 0), t); rc(d, 0, 1200, AW, H, _k(p, 0))
    c, f = tuval(); _zemin(f, p, t); kc = _k(p, 2); otag(f, AW / 2, YER + 8, 1.0, kc, "#35a3b0", p[6])
    for x in (70, 160, 1080, 1170): kisi(f, x, YER + 10, 1.02, kc, "sarik", "yer", "#35a3b0")
    return [Katman(bitir(a), 5), Katman(bitir(c), 16)]
def _kule(d, x, y, h, c, w=22):
    """Erken dönem minaresi: yukarı incelen gövde, küçük kubbe."""
    h *= .82; pg(d, [(x-w, y), (x-w*.62, y-h), (x+w*.62, y-h), (x+w, y)], c); rc(d, x-w, y-h-8, x+w, y-h+6, c); rc(d, x-w*.45, y-h-34, x+w*.45, y-h, c); kubbe(d, x, y-h-32, w*.62, c, 1.2)
def s_bagdat(p, t):
    """Dicle kıyısında Bağdat: kubbeler, minareler, surlar, hurmalar."""
    a, d = tuval(); k0 = karis(rgb(_k(p, 0)), rgb(_k(p, 1)), .3); rc(d, 0, 1235, AW, H, k0)
    for x, z in ((130, 74), (330, 54), (930, 62), (1120, 84)): rc(d, x - z, 1150, x + z, 1240, k0); kubbe(d, x, 1152, z, k0, 1.05)
    for x, h in ((230, 270), (1020, 250)): _kule(d, x, 1240, h, k0, 20)
    b, e = tuval(); k = _k(p, 1); rc(e, 0, 1215, AW, 1300, k); [rc(e, x, 1198, x + 24, 1218, k) for x in range(0, AW, 42)]
    rc(e, 470, 1090, 770, 1300, k); kubbe(e, 620, 1094, 136, k, 1.0); rc(e, 575, 1180, 665, 1300, p[6]); el(e, 620, 1180, 45, 50, p[6]); [el(e, x, 1150, 11, 18, p[6]) for x in (510, 548, 692, 730)]; _kule(e, 440, 1300, 330, k, 22); _kule(e, 800, 1300, 330, k, 22); [rc(e, x, 1240, x + 12, 1266, p[6]) for x in list(range(40, 430, 78)) + list(range(850, 1200, 78))]
    su(e, 1300, rgb(karis(rgb(k), rgb(p[1]), .35)), rgb(p[2]), t)
    c, f = tuval(); _zemin(f, p, t); kc = _k(p, 2)
    for x, h in ((120, 270), (1130, 300)):
        ln(f, [(x, 1400), (x + 10, 1400 - h * .5), (x + 4, 1400 - h)], kc, 15); [pg(f, [(x + 4, 1396 - h), (x + 4 + 62 * math.cos(q), 1384 - h - 48 * math.sin(q)), (x + 4 + 118 * math.cos(q), 1420 - h - 40 * math.sin(q)), (x + 4 + 58 * math.cos(q), 1404 - h - 34 * math.sin(q))], kc) for q in (-.2, .35, .95, 1.57, 2.2, 2.8, 3.35)]
    [atli(f, x, 1366, 1.06, kc, i == 0, False, "#35a3b0") for i, x in enumerate((760, 430))]
    return [Katman(bitir(a), 4), Katman(bitir(b), 9), Katman(bitir(c), 24, 3)]
SELCUK2 = 1
def _uzak(p, t, y=1120, g=150):
    a, d = tuval(); tepe(d, y, g, _k(p, 0), t); rc(d, 0, y + g * .6, AW, H, _k(p, 0)); return a
def _orta(p, t, y=1285):
    b, e = tuval(); tepe(e, y, 28, _k(p, 1), t + 1); rc(e, 0, y + 28, AW, H, _k(p, 1)); return b, e, karis(rgb(_k(p, 1)), rgb(_k(p, 2)), .55)
def konik(d, x, y, r, h, c):
    """Kasnaklı, külah çatılı kubbe (Ani ve Konya)."""
    rc(d, x - r, y - h * .45, x + r, y, c); pg(d, [(x - r * 1.12, y - h * .45), (x, y - h), (x + r * 1.12, y - h * .45)], c); ln(d, [(x, y - h), (x, y - h - 26)], c, 4)
def _surlar(e, y, c, isik, x0=0, x1=AW, adim=190, kule=96, boy=150):
    rc(e, x0, y - boy, x1, y, c); [rc(e, x, y - boy - 18, x + 22, y - boy + 2, c) for x in range(int(x0), int(x1), 40)]
    for x in range(int(x0) + 10, int(x1), adim): rc(e, x, y - boy - 84, x + kule, y, c); [rc(e, x + u, y - boy - 104, x + u + 20, y - boy - 82, c) for u in range(0, kule - 10, 38)]; pg(e, [(x + kule/2 - 9, y - boy + 4), (x + kule/2 - 9, y - boy - 36), (x + kule/2, y - boy - 50), (x + kule/2 + 9, y - boy - 36), (x + kule/2 + 9, y - boy + 4)], isik)
def s_ani(p, t):
    """Kuşatılan Ani: çift sur, külahlı kubbeler, önde atlılar."""
    b, e = tuval(); k = _k(p, 1); kk = karis(rgb(k), rgb(_k(p, 0)), .5); [konik(e, x, 1120, r, h, kk) for x, r, h in ((300, 44, 190), (640, 66, 270), (980, 40, 170))]; rc(e, 520, 1080, 760, 1200, kk); _surlar(e, 1330, k, p[6]); rc(e, 0, 1328, AW, H, k)
    c, f = tuval(); _zemin(f, p, t); [atli(f, x, 1364, 1.12, _k(p, 2), i != 1, i == 1, "#35a3b0") for i, x in enumerate((150, 480, 830, 1160))]
    return [Katman(bitir(_uzak(p, t)), 4), Katman(bitir(b), 9), Katman(bitir(c), 30, 4)]
def s_konya(p, t):
    b, e = tuval(); k = _k(p, 1); kk = karis(rgb(k), rgb(_k(p, 0)), .5); tepe(e, 1160, 60, kk, t + 3); rc(e, 430, 1050, 810, 1220, kk); konik(e, 620, 1060, 74, 250, kk); _kule(e, 850, 1200, 300, kk, 24); konik(e, 250, 1160, 40, 150, kk); _surlar(e, 1330, k, p[6], adim=210); rc(e, 0, 1328, AW, H, k); el(e, 623, 1262, 40, 46, _k(p, 2)); rc(e, 583, 1262, 663, 1330, _k(p, 2))
    c, f = tuval(); _zemin(f, p, t); [kisi(f, x, YER + 8, .94, _k(p, 2), "sarik", None, r) for x, r in ((250, "#35a3b0"), (340, "#c98a2b"), (930, "#35a3b0"))]; deve(f, 700, YER + 6, .8, _k(p, 2), "#b3262e")
    return [Katman(bitir(_uzak(p, t, 1080)), 4), Katman(bitir(b), 9), Katman(bitir(c), 20)]
def s_akin(p, t, ren="#35a3b0"):
    b, e, k = _orta(p, t); [atli(e, x, 1256, .62, k, i % 2 == 0, i % 2 == 1, ren) for i, x in enumerate((90, 290, 500, 720, 930, 1140))]
    c, f = tuval(); _zemin(f, p, t); [atli(f, x, 1364, 1.36, _k(p, 2), i != 1, i == 1, ren) for i, x in enumerate((180, 620, 1060))]
    return [Katman(bitir(_uzak(p, t)), 5), Katman(bitir(b), 22, 3), Katman(bitir(c), 42, 6)]
def s_gazi(p, t): return s_akin(p, t, "#c8202f")
def s_nehir(p, t, bos=False):
    """Geniş nehir, sazlar, kıyıda atlılar."""
    b, e = tuval(); rc(e, 0, 1200, AW, 1212, _k(p, 1)); su(e, 1210, rgb(karis(rgb(_k(p, 1)), rgb(p[1]), .4)), rgb(p[2]), t)
    c, f = tuval(); _zemin(f, p, t); kc = _k(p, 2); r = random.Random(t)
    for x0 in (30, 1130): [ln(f, [(x0 + u, 1402), (x0 + u + r.uniform(-14, 14), 1402 - r.uniform(110, 230))], kc, 5) for u in range(0, 110, 13)]
    if bos: atli(f, 640, 1366, 1.2, kc, False, False)
    else: [atli(f, x, 1364, 1.16, kc, i != 1, i == 1, "#35a3b0") for i, x in enumerate((330, 660, 980))]
    return [Katman(bitir(_uzak(p, t, 1090)), 4), Katman(bitir(b), 9, 3), Katman(bitir(c), 26, 3)]
def s_habur(p, t): return s_nehir(p, t, True)
def s_rasat(p, t):
    """İsfahan rasathanesi: yıldızlar, ölçüm yayı, gözlemciler."""
    r = random.Random(t); a, d = tuval(); y0 = 960
    for grup in (((150, 985), (240, 940), (330, 990), (420, 950), (450, 1040)), ((800, 960), (890, 1010), (985, 950), (1080, 1000), (1050, 1080))): ln(d, grup, karis(rgb(p[1]), rgb(p[6]), .55), 2.5); [el(d, x, y, 7, 7, p[6]) for x, y in grup]
    b, e = tuval(); k = _k(p, 1); tepe(e, 1290, 22, k, t + 1); rc(e, 0, 1310, AW, H, k)
    rc(e, 410, 1130, 830, 1330, k); [rc(e, x, 1110, x + 26, 1134, k) for x in range(410, 825, 44)]; [(rc(e, x, 1210, x + 44, 1290, p[6]), el(e, x + 22, 1210, 22, 24, p[6])) for x in (450, 598, 746)]; rc(e, 880, 1190, 1010, 1330, k); kubbe(e, 945, 1194, 66, k, 1.0); rc(e, 934, 1130, 956, 1200, p[6])
    kk = _k(p, 2); im = e; im.arc([(490 * S), (900 * S), (750 * S), (1160 * S)], 200, 340, fill=kk, width=16 * S); ln(e, [(620, 1030), (724, 936)], kk, 9); ln(e, [(620, 1030), (620, 1132)], kk, 12); el(e, 620, 1030, 13, 13, p[6])
    c, f = tuval(); _zemin(f, p, t); [kisi(f, x, YER + 8, z, kk, "sarik", None, q, y) for x, z, q, y in ((230, 1.16, "#35a3b0", 1), (340, 1.02, "#c98a2b", 1), (1080, 1.1, "#b3262e", -1))]
    return [Katman(bitir(a), 3), Katman(bitir(b), 9), Katman(bitir(c), 18)]
def s_medrese(p, t):
    b, e = tuval(); k = _k(p, 1); kk = karis(rgb(k), rgb(_k(p, 2)), .45); ac = karis(rgb(k), rgb(p[2]), .45); rc(e, 0, 1310, AW, H, k)
    rc(e, 90, 1160, AW - 90, 1400, k); rc(e, 430, 1010, 810, 1400, kk); [rc(e, 446 + i * 14, 1026 + i * 14, 794 - i * 14, 1032 + i * 14, "#35a3b0") for i in (0, 1)]
    pg(e, [(490, 1400), (490, 1180), (520, 1118), (620, 1062), (720, 1118), (750, 1180), (750, 1400)], ac); pg(e, [(560, 1400), (560, 1250), (620, 1200), (680, 1250), (680, 1400)], p[6]); _kule(e, 400, 1400, 480, kk, 20); _kule(e, 840, 1400, 480, kk, 20)
    for x in (130, 230, 330, 880, 980, 1080): pg(e, [(x, 1400), (x, 1260), (x + 34, 1216), (x + 68, 1260), (x + 68, 1400)], _k(p, 2)); pg(e, [(x + 12, 1400), (x + 12, 1276), (x + 34, 1246), (x + 56, 1276), (x + 56, 1400)], karis(rgb(p[6]), rgb(k), .3))
    c, f = tuval(); _zemin(f, p, t); [kisi(f, x, YER + 8, z, _k(p, 2), "sarik", None, q, y) for x, z, q, y in ((210, 1.0, "#c98a2b", 1), (300, .94, "#35a3b0", -1), (900, 1.0, "#35a3b0", 1), (1000, .92, "#c98a2b", -1), (490, .86, "#b3262e", 1))]
    return [Katman(bitir(_uzak(p, t, 1130)), 4), Katman(bitir(b), 9), Katman(bitir(c), 18)]
def s_kitap(p, t):
    """Rahle üzerinde açık el yazması, kalem ve kandil."""
    b, e = tuval(); k = _k(p, 1); rc(e, 0, 1300, AW, H, k); [(rc(e, x, 1040, x + 14, 1300, k)) for x in (70, 1150)]
    c, f = tuval(); kc = _k(p, 2); _zemin(f, p, t); pg(f, [(420, 1400), (560, 1250), (600, 1250), (470, 1400)], kc); pg(f, [(820, 1400), (680, 1250), (640, 1250), (770, 1400)], kc); ln(f, [(400, 1214), (620, 1276), (840, 1214)], kc, 16)
    krem = "#f3e6c8"; pg(f, [(330, 1060), (440, 1030), (560, 1046), (620, 1084), (620, 1262), (560, 1228), (440, 1212), (330, 1238)], krem); pg(f, [(910, 1060), (800, 1030), (680, 1046), (620, 1084), (620, 1262), (680, 1228), (800, 1212), (910, 1238)], "#e8d8b2"); ln(f, [(620, 1084), (620, 1262)], "#b89a66", 4)
    r = random.Random(t)
    for i in range(6): y = 1082 + i * 22; ln(f, [(364, y + 6), (440, y - 10), (520 + r.uniform(-20, 30), y + 2)], "#7a5a34", 5); ln(f, [(876, y + 6), (800, y - 10), (720 - r.uniform(-20, 30), y + 2)], "#7a5a34", 5)
    rc(f, 372, 1052, 420, 1068, "#b3262e"); rc(f, 820, 1052, 868, 1068, "#35a3b0"); ln(f, [(884, 1190), (1010, 1010)], "#c98a2b", 9); pg(f, [(876, 1204), (880, 1184), (892, 1192)], kc)
    for rr, g in ((92, .22), (56, .5)): el(f, 200, 1190, rr, rr, karis(rgb(p[1]), rgb(p[6]), g))
    pg(f, [(200, 1130), (222, 1186), (200, 1212), (178, 1186)], "#fff0b8"); pg(f, [(146, 1216), (254, 1216), (232, 1258), (168, 1258)], kc); rc(f, 192, 1256, 208, 1400, kc); rc(f, 150, 1388, 250, 1402, kc)
    return [Katman(bitir(b), 4), Katman(bitir(c), 10)]
def s_alamut(p, t):
    """Sarp kayalığın tepesinde Alamut."""
    a, d = tuval(); r = random.Random(t); [pg(d, [(x - 240, 1420), (x - 60, h + 60), (x, h), (x + 70, h + 80), (x + 260, 1420)], _k(p, 0)) for x, h in ((130, 1090), (1130, 1050), (900, 1160))]; rc(d, 0, 1330, AW, H, _k(p, 0))
    b, e = tuval(); k = _k(p, 1); kk = karis(rgb(k), rgb(_k(p, 2)), .5); pg(e, [(250, 1420), (330, 1290), (356, 1200), (420, 1150), (440, 1104), (810, 1100), (836, 1160), (900, 1220), (920, 1310), (1010, 1420)], k); pg(e, [(620, 1420), (590, 1300), (640, 1220), (610, 1104), (810, 1100), (836, 1160), (900, 1220), (920, 1310), (1010, 1420)], karis(rgb(k), rgb(_k(p, 2)), .28))
    _surlar(e, 1112, kk, p[6], 440, 812, 124, 74, 62); rc(e, 590, 960, 670, 1100, kk); [rc(e, x, 942, x + 20, 964, kk) for x in (590, 620, 650)]; rc(e, 622, 990, 638, 1020, p[6])
    for x, y, w in ((210, 1300, 190), (1010, 1260, 210), (560, 1350, 230)): c2 = karis(rgb(_k(p, 0)), rgb(p[2]), .32); [el(e, x + u * w * .35, y + abs(u) * 6, w * .3, 20, c2) for u in (-1, 0, 1)]
    c, f = tuval(); kc = _k(p, 2); _zemin(f, p, t); pg(f, [(0, 1400), (0, 1330), (90, 1310), (170, 1370), (250, 1400)], kc); pg(f, [(AW, 1400), (AW, 1320), (1130, 1300), (1040, 1372), (960, 1400)], kc)
    [pg(f, [(x, y), (x - 34 * z, y - 16 * z), (x - 72 * z, y - 4 * z), (x - 30 * z, y + 4 * z), (x, y + 12 * z), (x + 30 * z, y + 4 * z), (x + 72 * z, y - 4 * z), (x + 34 * z, y - 16 * z)], kc) for x, y, z in ((300, 1010, .8), (940, 985, .6))]
    return [Katman(bitir(a), 4), Katman(bitir(b), 9), Katman(bitir(c), 20)]
def s_bahce(p, t):
    """Efsanedeki cennet bahçesi: havuz, ağaçlar, kandiller."""
    b, e = tuval(); k = _k(p, 1); rc(e, 0, 1290, AW, H, k); kk = karis(rgb(k), rgb(_k(p, 2)), .4); rc(e, 380, 1100, 860, 1300, kk); [pg(e, [(x, 1300), (x, 1180), (x + 45, 1124), (x + 90, 1180), (x + 90, 1300)], karis(rgb(p[6]), rgb(k), .25)) for x in (410, 520, 630, 740)]; kubbe(e, 620, 1104, 110, kk, .9)
    c, f = tuval(); _zemin(f, p, t); kc = _k(p, 2); r = random.Random(t); yap = karis(rgb("#3f8f6a"), rgb(kc), .25)
    for x, h in ((130, 330), (320, 250), (930, 260), (1110, 340)):
        rc(f, x - 9, 1400 - h * .55, x + 9, 1402, kc)
        for _ in range(16): q, z = r.uniform(0, 6.28), r.uniform(0, h * .27); el(f, x + math.cos(q) * z, 1400 - h * .72 + math.sin(q) * z * .9, h * .15, h * .14, yap)
        for _ in range(9): q, z = r.uniform(0, 6.28), r.uniform(0, h * .3); el(f, x + math.cos(q) * z, 1400 - h * .72 + math.sin(q) * z * .9, 8, 8, r.choice(("#ffd166", "#e2571f")))
    pg(f, [(450, 1400), (470, 1350), (770, 1350), (790, 1400)], karis(rgb(kc), rgb(p[2]), .3)); pg(f, [(476, 1392), (490, 1360), (750, 1360), (764, 1392)], "#3a7f9a"); rc(f, 612, 1290, 628, 1376, karis(rgb(kc), rgb(p[2]), .3)); el(f, 620, 1290, 38, 10, karis(rgb(kc), rgb(p[2]), .3)); [ln(f, [(620, 1282), (620 + u * .6, 1236), (620 + u, 1300)], "#bfe6ee", 4) for u in (-62, -34, 34, 62)]
    return [Katman(bitir(_uzak(p, t, 1130)), 4), Katman(bitir(b), 9), Katman(bitir(c), 18)]
def s_hacli(p, t):
    """Haçlı ordusu: miğferler, kalkanlar, sancaklar."""
    b, e, k = _orta(p, t); r = random.Random(t)
    for x in range(10, AW, 42): y = 1262 + r.uniform(-7, 7); el(e, x, y, 10, 12, k); el(e, x, y + 34, 16, 28, k); ln(e, [(x + 12, y + 30), (x + 14, y - 78)], k, 4)
    c, f = tuval(); _zemin(f, p, t); kc = _k(p, 2)
    for x in range(40, AW + 40, 118):
        y = YER + 8 + r.uniform(-5, 5); z = 1.08; [rc(f, x + u - 9, y - 70, x + u + 9, y, kc) for u in (-13, 13)]; pg(f, [(x-32, y-44), (x-34, y-178), (x-16, y-192), (x+16, y-192), (x+34, y-178), (x+32, y-44)], kc); el(f, x + 3, y - 208, 15, 18, "#e2bf9c"); pg(f, [(x-18, y-206), (x-14, y-236), (x+4, y-250), (x+22, y-236), (x+24, y-206)], karis(rgb("#aab4bd"), rgb(kc), .35)); rc(f, x + 8, y - 212, x + 14, y - 190, karis(rgb("#aab4bd"), rgb(kc), .35))
        ln(f, [(x + 44, y), (x + 44, y - 300)], kc, 6); pg(f, [(x-34, y-150), (x+6, y-156), (x+20, y-150), (x+16, y-92), (x-8, y-50), (x-30, y-92)], "#e9e1cc"); rc(f, x - 12, y - 146, x - 4, y - 72, "#b3262e"); rc(f, x - 27, y - 124, x + 12, y - 115, "#b3262e")
    for x in (326, 798): ln(f, [(x, 1400), (x, 1030)], kc, 7); pg(f, [(x, 1034), (x + 124, 1044), (x + 100, 1078), (x + 124, 1112), (x, 1118)], "#e9e1cc"); rc(f, x + 40, 1042, x + 50, 1112, "#b3262e"); rc(f, x + 14, 1070, x + 78, 1080, "#b3262e")
    return [Katman(bitir(_uzak(p, t)), 4), Katman(bitir(b), 12, 2), Katman(bitir(c), 24, 3)]
def s_alanya(p, t):
    """Alanya: Kızılkule, tepe surları, tersane gözleri ve gemiler."""
    a, d = tuval(); su(d, 1200, rgb(_k(p, 0)), rgb(p[2]), t); [kadirga(d, x, y, z, karis(rgb(_k(p, 0)), rgb(_k(p, 2)), .6), "#e9dcc0") for x, y, z in ((860, 1262, .42), (1090, 1290, .5))]
    b, e = tuval(); k = _k(p, 1); kk = karis(rgb(k), rgb(_k(p, 2)), .4); pg(e, [(0, 1420), (0, 1040), (110, 1000), (260, 1010), (400, 1090), (520, 1190), (640, 1300), (720, 1420)], k)
    for i in range(9): x = 10 + i * 66; y = 1034 - 26 * math.sin(i / 2.2) + max(0, i - 3) * 27; rc(e, x, y - 44, x + 58, y + 60, kk); [rc(e, x + u, y - 60, x + u + 15, y - 42, kk) for u in (0, 22, 43)]
    c, f = tuval(); _zemin(f, p, t); kc = _k(p, 2); kz = karis(rgb("#b5472f"), rgb(kc), .12); kz2 = karis(rgb("#b5472f"), rgb(kc), .42)
    pg(f, [(380, 1402), (388, 1120), (440, 1106), (560, 1106), (612, 1120), (620, 1402)], kz); pg(f, [(560, 1106), (612, 1120), (620, 1402), (556, 1402)], kz2); pg(f, [(380, 1402), (388, 1120), (440, 1106), (444, 1402)], kz2); [rc(f, x, 1084, x + 26, 1112, kz) for x in range(388, 604, 38)]; [rc(f, x, y, x + 14, y + 34, kc) for x in (478, 520) for y in (1160, 1240)]; rc(f, 472, 1330, 528, 1402, kc)
    rc(f, 690, 1290, 1130, 1402, karis(rgb(kc), rgb(p[2]), .3)); [(pg(f, [(x, 1402), (x, 1350), (x + 34, 1312), (x + 68, 1350), (x + 68, 1402)], kc)) for x in range(704, 1110, 84)]; [rc(f, x, 1276, x + 20, 1294, karis(rgb(kc), rgb(p[2]), .3)) for x in range(690, 1120, 40)]
    return [Katman(bitir(a), 5), Katman(bitir(b), 9), Katman(bitir(c), 16)]
def s_sikke(p, t):
    """Osman Gazi dönemine ait gümüş sikke (temsilî, yazısız)."""
    b, e, k = _orta(p, t); c, f = tuval(); _zemin(f, p, t); g1, g2, g3 = "#cfd3d6", "#9aa1a8", "#5d656e"
    pg(f, [(330, 1402), (380, 1330), (860, 1330), (910, 1402)], _k(p, 2)); el(f, 626, 1156, 190, 190, g3); el(f, 620, 1150, 190, 190, g1); el(f, 620, 1150, 170, 170, g2); el(f, 620, 1150, 162, 162, g1); [el(f, 620 + 176 * math.cos(i * .1963), 1150 + 176 * math.sin(i * .1963), 6, 6, g3) for i in range(32)]
    for i in range(8): q = i * math.pi / 4; pg(f, [(620 + 46 * math.cos(q - .3), 1150 + 46 * math.sin(q - .3)), (620 + 128 * math.cos(q), 1150 + 128 * math.sin(q)), (620 + 46 * math.cos(q + .3), 1150 + 46 * math.sin(q + .3))], g2)
    el(f, 620, 1150, 52, 52, g3); el(f, 620, 1150, 42, 42, g1); el(f, 620, 1150, 15, 15, g3); [ln(f, [(520 - i * 8, 1044 + i * 26), (552 - i * 8, 1020 + i * 22)], "#eef1f3", 6) for i in range(2)]
    return [Katman(bitir(_uzak(p, t)), 4), Katman(bitir(b), 9), Katman(bitir(c), 10, 3)]
def koyun(d, x, y, k, c):
    [rc(d, x + u * k, y - 22 * k, x + (u + 6) * k, y, "#2a1c14") for u in (-22, -10, 8, 20)]; [el(d, x + u * k, y - 36 * k, 18 * k, 17 * k, c) for u in (-18, 0, 18)]; el(d, x + 38 * k, y - 44 * k, 11 * k, 10 * k, "#2a1c14")
def s_sogut(p, t):
    """Söğüt yurdu: çadırlar, söğüt ağaçları, koyunlar."""
    b, e, k = _orta(p, t); [cadir(e, x, 1306, z, k, p[6]) for x, z in ((330, .8), (620, .95), (930, .8))]
    c, f = tuval(); _zemin(f, p, t); kc = _k(p, 2); r = random.Random(t); yp = karis(rgb("#5f8f4a"), rgb(kc), .4)
    for x, h in ((110, 380), (1140, 350)):
        pg(f, [(x - 16, 1402), (x - 9, 1400 - h * .7), (x + 9, 1400 - h * .7), (x + 18, 1402)], kc)
        for i in range(26): q = i / 25 * 3.14; u = math.cos(q) * h * .36; y0 = 1400 - h * .8 - math.sin(q) * h * .16; ln(f, [(x, 1400 - h * .78), (x + u, y0), (x + u * 1.25, y0 + r.uniform(.3, .56) * h)], yp, 6)
    [koyun(f, x, YER + 8, z, "#efe6d2") for x, z in ((420, 1.3), (540, 1.15), (690, 1.35))]; kisi(f, 850, YER + 8, 1.1, kc, "sarik", "yer", "#c98a2b", -1)
    return [Katman(bitir(_uzak(p, t)), 4), Katman(bitir(b), 9), Katman(bitir(c), 18)]
def s_agac(p, t):
    """Rüyadaki dev ağaç, hilal ve altında uyuyan çadır."""
    a, d = tuval(); r = random.Random(t); hx, hy = 900, 1010; el(d, hx, hy, 58, 58, "#fff0b8"); el(d, hx + 24, hy - 10, 50, 50, karis(rgb(p[1]), rgb(p[2]), .22)); tepe(d, 1230, 90, _k(p, 0), t); rc(d, 0, 1290, AW, H, _k(p, 0))
    c, f = tuval(); _zemin(f, p, t); kc = _k(p, 2); X = 500; pg(f, [(X - 58, 1402), (X - 24, 1290), (X - 20, 1190), (X + 20, 1190), (X + 26, 1290), (X + 62, 1402)], kc); [ln(f, [(X, 1220), (X + u * .5, 1150), (X + u, 1100 + abs(u) * .12)], kc, 13) for u in (-210, -110, 0, 110, 210)]
    for _ in range(70): q, z = r.uniform(0, 6.28), r.random() ** .5; x, y = X + math.cos(q) * z * 290, 1080 + math.sin(q) * z * 108; el(f, x, y, r.uniform(26, 44), r.uniform(20, 32), karis(rgb("#e0a63a"), rgb("#4f8a5b"), r.random()))
    for _ in range(26): q, z = r.uniform(0, 6.28), r.random() ** .5; el(f, X + math.cos(q) * z * 280, 1080 + math.sin(q) * z * 104, 6, 6, "#fff0b8")
    cadir(f, 940, YER + 8, 1.05, kc, p[6])
    return [Katman(bitir(a), 4), Katman(bitir(c), 14)]
def gemi(d, x, y, k, c, yelken, flama="#c8202f", yon=1):
    """Yönlü kadırga: 11. yüzyıl için sade, tek direkli, üçgen yelkenli."""
    q = lambda *a: [(x + yon * k * u, y + k * v) for u, v in a]
    for i in range(12): ln(d, q((-105 + i * 17, 8), (-128 + i * 17, 46)), c, 3.2 * k)
    pg(d, q((-175, -42), (-150, 2), (-120, 28), (110, 28), (150, 4), (235, -14), (150, -14), (-125, -14), (-150, -52)), c)
    ln(d, q((-15, -10), (-15, -225)), c, 7 * k); ln(d, q((-125, -95), (95, -262)), c, 6 * k)
    pg(d, q((-122, -92), (92, -258), (62, -120), (50, -42), (-30, -62)), yelken); [ln(d, q((-90 + i * 44, -78 + i * 6), (-52 + i * 44, -148 - i * 28)), karis(rgb(yelken), rgb(c), .22), 2.4 * k) for i in range(3)]
    pg(d, q((-15, -225), (-15, -252), (-62, -240)), flama)
def _deniz(p, t, y=1378): f, h = tuval(); su(h, y, rgb(_k(p, 2)), rgb(p[2]), t + 1); return f
def s_donanma(p, t):
    """Çaka Bey'in filosu, arkada Ege adaları."""
    a, d = tuval(); tepe(d, 1215, 120, _k(p, 0), t); rc(d, 0, 1262, AW, H, _k(p, 0))
    b, e = tuval(); su(e, 1262, rgb(_k(p, 1)), rgb(p[2]), t); kk = karis(rgb(_k(p, 1)), rgb(_k(p, 2)), .6); [gemi(e, x, y, z, kk, "#cdb98f") for x, y, z in ((180, 1284, .4), (420, 1278, .36), (820, 1280, .38), (1060, 1288, .44))]
    c, f = tuval(); [gemi(f, x, y, z, _k(p, 2), "#ead9b5") for x, y, z in ((210, 1358, .74), (1040, 1360, .8), (600, 1366, 1.2))]
    return [Katman(bitir(a), 4), Katman(bitir(b), 9, 3), Katman(bitir(c), 20, 7), Katman(bitir(_deniz(p, t)), 28, 5)]
def s_denizsavasi(p, t):
    """İki donanma burun buruna: solda Çaka Bey, sağda Bizans."""
    a, d = tuval(); tepe(d, 1200, 140, _k(p, 0), t); rc(d, 0, 1262, AW, H, _k(p, 0))
    b, e = tuval(); su(e, 1262, rgb(_k(p, 1)), rgb(p[2]), t); kk = karis(rgb(_k(p, 1)), rgb(_k(p, 2)), .6)
    [gemi(e, x, 1284, .4, kk, "#cdb98f") for x in (150, 360)]; [gemi(e, x, 1284, .4, kk, "#8d6a9c", "#e0b040", -1) for x in (880, 1090)]
    sm = duman(1010, 1190, 16, karis(rgb(_k(p, 2)), rgb(p[1]), .4), t)
    c, f = tuval(); gemi(f, 310, 1362, 1.02, _k(p, 2), "#ead9b5"); g, h = tuval(); gemi(h, 935, 1362, 1.02, _k(p, 2), "#7b4d92", "#e0b040", -1)
    r = random.Random(t)
    for i in range(9): x, y = 500 + i * 26 + r.uniform(-12, 12), 1130 + r.uniform(-46, 40); ln(f, [(x, y), (x + 58, y + 7)], _k(p, 2), 4)
    return [Katman(bitir(a), 4), Katman(bitir(b), 8, 3), Katman(sm, 12), Katman(bitir(g), -16, 7), Katman(bitir(c), 18, 8), Katman(bitir(_deniz(p, t)), 24, 5)]
def s_saray(p, t, serbest=False):
    """Konstantinopolis: kubbeli saray, surlar; önde Çaka Bey."""
    a, d = tuval(); k0 = karis(rgb(_k(p, 0)), rgb(_k(p, 1)), .3); rc(d, 0, 1210, AW, H, k0)
    for x, z in ((160, 70), (1080, 78), (900, 48)): rc(d, x - z, 1130, x + z, 1220, k0); kubbe(d, x, 1132, z, k0, .8); ln(d, [(x, 1132 - z), (x, 1100 - z)], k0, 4)
    b, e = tuval(); k = _k(p, 1); rc(e, 0, 1240, AW, H, k); [rc(e, x, 1222, x + 24, 1244, k) for x in range(0, AW, 42)]
    rc(e, 380, 1120, 860, 1330, k); kubbe(e, 620, 1124, 138, k, .72); [kubbe(e, x, 1124, 66, k, .75) for x in (440, 800)]; ln(e, [(620, 1026), (620, 990)], k, 5); ln(e, [(607, 1002), (633, 1002)], k, 5)
    for x in (430, 525, 620, 715, 810): pg(e, [(x - 24, 1300), (x - 24, 1192), (x - 14, 1172), (x, 1164), (x + 14, 1172), (x + 24, 1192), (x + 24, 1300)], p[6])
    [rc(e, x, 1150, x + 70, 1330, k) or rc(e, x + 28, 1186, x + 40, 1216, p[6]) for x in (60, 250, 930, 1120)]
    c, f = tuval(); _zemin(f, p, t); kc = _k(p, 2)
    if serbest: kisi(f, 860, YER + 8, 1.35, kc, "sarik", "", "#35a3b0"); [kisi(f, x, YER + 8, 1.08, kc, "kepi", "yer", "#e0b040") for x in (470, 330)]
    else: kisi(f, 620, YER + 8, 1.3, kc, "sarik", "", "#35a3b0"); [(kisi(f, x, YER + 8, 1.15, kc, "kepi", "", "#e0b040", y), ln(f, [(x + y * 48, YER + 8), (x + y * 48, 1090)], kc, 7), pg(f, [(x + y * 48 - 11, 1094), (x + y * 48, 1050), (x + y * 48 + 11, 1094)], "#c9ced3")) for x, y in ((430, 1), (810, -1), (240, 1), (1000, -1))]; ln(f, [(578, 1256), (662, 1256)], "#c9ced3", 9)
    return [Katman(bitir(a), 4), Katman(bitir(b), 9), Katman(bitir(c), 20 if serbest else 14)]
def s_cikis(p, t): return s_saray(p, t, True)
def s_liman(p, t):
    """İzmir: körfez, tepede kale (Kadifekale), kıyıda evler ve gemiler."""
    a, d = tuval(); tepe(d, 1190, 90, _k(p, 0), t); rc(d, 0, 1262, AW, H, _k(p, 0))
    b, e = tuval(); k = _k(p, 1); kk = karis(rgb(k), rgb(_k(p, 2)), .45); pg(e, [(0, 1390), (0, 1230), (180, 1180), (330, 1096), (560, 1090), (720, 1170), (900, 1270), (1010, 1390)], k)
    rc(e, 320, 1056, 570, 1110, kk); [rc(e, x, 1042, x + 18, 1060, kk) for x in range(320, 562, 34)]; [(rc(e, x, 1022, x + 54, 1116, kk), [rc(e, x + u, 1006, x + u + 14, 1026, kk) for u in (0, 20, 40)], rc(e, x + 22, 1052, x + 32, 1076, p[6])) for x in (300, 418, 536)]
    r = random.Random(t)
    for i in range(17): x, y = 40 + i * 50, 1250 + (i % 3) * 38 + r.uniform(-6, 6); w = r.uniform(26, 36); rc(e, x, y, x + 2 * w, 1390, karis(rgb(k), rgb(p[2]), .10 + .07 * (i % 3))); rc(e, x - 4, y - 7, x + 2 * w + 4, y + 2, kk); [rc(e, x + u, y + 14, x + u + 9, y + 28, p[6]) for u in (12, 36)]
    c, f = tuval(); [gemi(f, x, y, z, _k(p, 2), "#ead9b5") for x, y, z in ((930, 1364, .92), (330, 1368, .62))]
    return [Katman(bitir(a), 4), Katman(bitir(b), 9), Katman(bitir(c), 16, 6), Katman(bitir(_deniz(p, t)), 22, 5)]
def s_tersane(p, t):
    """Kızakta yarım tekne: kaburgalar, iskele, ustalar; arkada biten gemiler."""
    a, d = tuval(); su(d, 1250, rgb(_k(p, 0)), rgb(p[2]), t); kk = karis(rgb(_k(p, 0)), rgb(_k(p, 2)), .65); [gemi(d, x, 1282, z, kk, "#cdb98f") for x, z in ((170, .46), (420, .42), (860, .44), (1100, .48))]
    c, f = tuval(); _zemin(f, p, t); kc = _k(p, 2); th = karis(rgb("#b9793f"), rgb(kc), .15); tk = karis(rgb("#b9793f"), rgb(kc), .5)
    for x in (330, 900): ln(f, [(x, 1402), (x, 1040)], kc, 10); ln(f, [(x + 60, 1402), (x + 60, 1040)], kc, 10); [ln(f, [(x - 14, y), (x + 74, y)], kc, 8) for y in (1070, 1180, 1290)]
    for i in range(13): u = i / 12; x = 300 + u * 640; h = 118 + 70 * abs(2 * u - 1) ** 2; ln(f, [(x, 1352), (x - 10 + 20 * u, 1352 - h * .55), (x - 24 + 48 * u, 1352 - h)], tk, 11)
    pg(f, [(212, 1196), (262, 1300), (330, 1366), (930, 1366), (1010, 1300), (1082, 1210), (1040, 1322), (950, 1384), (310, 1384), (236, 1318)], th); [ln(f, [(270 + i * 14, 1318 + i * 24), (985 - i * 16, 1318 + i * 24)], th, 15) for i in range(2)]
    ln(f, [(262, 1262), (1016, 1262)], th, 9); [pg(f, [(x - 26, 1404), (x - 10, 1378), (x + 10, 1378), (x + 26, 1404)], kc) for x in (400, 620, 840)]
    for x, y, z in ((160, YER + 8, 1), (1088, YER + 8, -1)): kisi(f, x, y, 1.12, kc, "sarik", "", "#35a3b0", z); ln(f, [(x + z * 34, 1270), (x + z * 74, 1206)], kc, 9); rc(f, x + z * 74 - 20, 1190, x + z * 74 + 20, 1212, "#8d959c")
    return [Katman(bitir(a), 5, 2), Katman(bitir(c), 14)]
def s_ziyafet(p, t):
    """Otağ içinde sofra: kandiller, kadehler, karşılıklı iki bey."""
    a, d = tuval(); k0 = _k(p, 1); pg(d, [(0, 1040), (310, 1062), (620, 1020), (930, 1062), (AW, 1040), (AW, H), (0, H)], k0)
    for i in range(9): x = 60 + i * 145; ln(d, [(x, 1052), (x + (x - 620) * .06, 1402)], karis(rgb(k0), rgb(_k(p, 2)), .4), 9)
    for x in (300, 620, 940): ln(d, [(x, 1035), (x, 1096)], _k(p, 2), 4); el(d, x, 1112, 54, 54, karis(rgb(k0), rgb(p[6]), .22)); el(d, x, 1112, 31, 31, karis(rgb(k0), rgb(p[6]), .5)); pg(d, [(x-20, 1098), (x+20, 1098), (x+14, 1130), (x-14, 1130)], p[6])
    c, f = tuval(); _zemin(f, p, t); kc = _k(p, 2); kisi(f, 250, YER + 4, 1.3, kc, "sarik", "", "#35a3b0"); kisi(f, 990, YER + 4, 1.3, kc, "sarik", "", "#c8202f", -1)
    rc(f, 340, 1300, 900, 1322, karis(rgb("#8a4b26"), rgb(kc), .2)); pg(f, [(352, 1322), (888, 1322), (866, 1402), (374, 1402)], karis(rgb("#7c1f27"), rgb(kc), .25)); [pg(f, [(x, 1322), (x + 38, 1322), (x + 19, 1346)], p[6]) for x in range(360, 860, 44)]
    for x in (420, 820): pg(f, [(x-16, 1246), (x+16, 1246), (x+7, 1274), (x-7, 1274)], "#d9a43a"); rc(f, x-3, 1272, x+3, 1296, "#d9a43a"); rc(f, x-13, 1294, x+13, 1301, "#d9a43a")
    pg(f, [(520, 1268), (720, 1268), (690, 1300), (550, 1300)], "#c9ced3"); [el(f, x, y, 22, 20, col) for x, y, col in ((560, 1258, "#a3392d"), (602, 1250, "#d08a2e"), (646, 1252, "#a3392d"), (684, 1258, "#6f8f3a"), (622, 1230, "#d08a2e"))]
    return [Katman(bitir(a), 6), Katman(bitir(c), 14)]
BEYLIK = 1                                                                   # Anadolu Beylikleri sahneleri; zemin yine YER
def _yer(p, t): c, f = tuval(); _zemin(f, p, t); return c, f, _k(p, 2)
def _oda(p, t, y=1020):
    """İç mekân: duvar ve kemerli nişler."""
    b, e = tuval(); k = _k(p, 1); rc(e, 0, y, AW, H, k); rc(e, 0, y, AW, y + 14, karis(rgb(k), rgb(p[2]), .3)); return b, e, karis(rgb(k), rgb(_k(p, 2)), .45)
def kemer(d, x, y0, y1, w, c): pg(d, [(x - w, y1), (x - w, y0 + w * .9), (x - w * .72, y0 + w * .34), (x, y0), (x + w * .72, y0 + w * .34), (x + w, y0 + w * .9), (x + w, y1)], c)
def cark(d, x, y, r, c, ic, n=12, q0=0.):
    [pg(d, [(x + (r - 3) * math.cos(q - .11), y + (r - 3) * math.sin(q - .11)), (x + r * 1.17 * math.cos(q - .07), y + r * 1.17 * math.sin(q - .07)), (x + r * 1.17 * math.cos(q + .07), y + r * 1.17 * math.sin(q + .07)), (x + (r - 3) * math.cos(q + .11), y + (r - 3) * math.sin(q + .11))], c) for q in [q0 + i * 2 * math.pi / n for i in range(n)]]
    el(d, x, y, r, r, c); el(d, x, y, r * .7, r * .7, ic); [ln(d, [(x, y), (x + r * .8 * math.cos(q0 + i * math.pi / 2), y + r * .8 * math.sin(q0 + i * math.pi / 2))], c, r * .16) for i in range(4)]; el(d, x, y, r * .22, r * .22, c)
def sovalye(f, x, y, z, kc, yon=1, kilic=True):
    """Haçlı askeri: miğfer, badem kalkan."""
    q = lambda *a: [(x + yon * z * u, y + z * v) for u, v in a]; dm = karis(rgb("#aab4bd"), rgb(kc), .35)
    [pg(f, q((u-9,-70),(u+9,-70),(u+12,0),(u-10,0)), kc) for u in (-13, 13)]; pg(f, q((-32,-44),(-34,-168),(-16,-180),(16,-180),(34,-168),(32,-44)), kc); el(f, *q((3,-196))[0], 14*z, 17*z, "#e2bf9c"); pg(f, q((-18,-196),(-14,-224),(4,-238),(22,-224),(24,-196)), dm); pg(f, q((9,-204),(15,-204),(15,-182),(9,-182)), dm)
    if kilic: pg(f, q((-34,-142),(6,-148),(20,-142),(16,-86),(-8,-46),(-30,-86)), "#e9e1cc"); pg(f, q((-12,-138),(-4,-138),(-4,-68),(-12,-68)), "#b3262e"); pg(f, q((-27,-116),(12,-116),(12,-107),(-27,-107)), "#b3262e")
def s_zindan(p, t):
    """Kale zindanı: parmaklık arkasında tutsak, nöbetçiler."""
    b, e, kk = _oda(p, t); [ln(e, [(0, y), (AW, y)], kk, 3) for y in range(1080, 1400, 54)]; [ln(e, [(x + (y // 54 % 2) * 60, y), (x + (y // 54 % 2) * 60, y + 54)], kk, 3) for y in range(1080, 1400, 54) for x in range(0, AW, 120)]
    kemer(e, 620, 1046, 1402, 190, _k(p, 2)); kemer(e, 620, 1064, 1402, 172, karis(rgb(p[1]), rgb(p[6]), .28))
    c, f, kc = _yer(p, t); sovalye(f, 620, YER + 8, 1.28, kc, 1, False); [ln(f, [(590 + u, 1262), (650 + u, 1262)], "#aab4bd", 6) for u in (0,)]; ln(f, [(650, 1264), (700, 1330), (770, 1396)], "#8d959c", 6)
    [ln(f, [(x, 1064 + abs(x - 620) * .42), (x, 1402)], "#10131c", 10) for x in range(476, 780, 48)]; [ln(f, [(456, y), (784, y)], "#10131c", 10) for y in (1170, 1300)]
    for x, y in ((290, 1), (950, -1)): kisi(f, x, YER + 8, 1.2, kc, "sarik", "", "#35a3b0", y); ln(f, [(x + y * 50, YER + 8), (x + y * 50, 1080)], kc, 7); pg(f, [(x + y * 50 - 11, 1084), (x + y * 50, 1040), (x + y * 50 + 11, 1084)], "#c9ced3")
    for x in (180, 1060): rc(f, x - 6, 1150, x + 6, 1210, kc); el(f, x, 1132, 40, 40, karis(rgb(_k(p, 1)), rgb(p[6]), .35)); pg(f, [(x, 1090), (x + 18, 1136), (x, 1156), (x - 18, 1136)], p[6])
    return [Katman(bitir(b), 4), Katman(bitir(c), 8)]
def s_pusu(p, t):
    """Geçitte Haçlı kolu, yamaçlarda okçular."""
    b, e = tuval(); k = _k(p, 1); rc(e, 0, 1330, AW, H, k); r = random.Random(t)
    for x in range(330, 940, 44): y = 1296 + r.uniform(-6, 6); kk = karis(rgb(k), rgb(_k(p, 2)), .7); el(e, x, y, 11, 13, kk); el(e, x, y + 38, 17, 30, kk); ln(e, [(x + 13, y + 30), (x + 15, y - 70)], kk, 4)
    ln(e, [(560, 1300), (560, 1120)], _k(p, 2), 6); pg(e, [(560, 1122), (650, 1128), (634, 1152), (650, 1178), (560, 1182)], "#e9e1cc"); rc(e, 592, 1126, 600, 1180, "#b3262e"); rc(e, 570, 1148, 624, 1156, "#b3262e")
    c, f, kc = _yer(p, t); pg(f, [(0, 1402), (0, 1130), (120, 1120), (230, 1180), (330, 1290), (400, 1402)], kc); pg(f, [(AW, 1402), (AW, 1120), (1130, 1112), (1010, 1190), (910, 1290), (840, 1402)], kc)
    def okcu(x, y, z, yon): kisi(f, x, y, z, kc, "sarik", "", "#35a3b0", yon); q = lambda *a: [(x + yon * z * u, y + z * v) for u, v in a]; ln(f, q((14,-160),(62,-168)), kc, 11 * z); ln(f, q((50,-226),(70,-200),(74,-166),(70,-132),(50,-106)), kc, 6 * z); ln(f, q((50,-226),(26,-166),(50,-106)), kc, 2.5 * z); ln(f, q((26,-166),(96,-168)), kc, 4 * z)
    okcu(150, 1134, .72, 1); okcu(262, 1224, .78, 1); okcu(1100, 1130, .72, -1); okcu(982, 1222, .78, -1)
    for i in range(10): s2 = 1 if i % 2 else -1; x, y = 620 - s2 * r.uniform(60, 260), r.uniform(1090, 1230); ln(f, [(x, y), (x + s2 * 50, y + 20)], kc, 4)
    return [Katman(bitir(_uzak(p, t, 1100)), 4), Katman(bitir(b), 14, 2), Katman(bitir(c), 8)]
def s_fidye(p, t):
    """Fidye: altın dolu sandık, iki yanda taraflar."""
    b, e, k = _orta(p, t); [cadir(e, x, 1306, z, k, p[6]) for x, z in ((180, .8), (1060, .85))]
    c, f, kc = _yer(p, t); th = karis(rgb("#9a5f2e"), rgb(kc), .15); [sovalye(f, x, YER + 8, z, kc, -1) for x, z in ((900, 1.3), (1040, 1.15))]; [kisi(f, x, YER + 8, z, kc, "sarik", "", r2) for x, z, r2 in ((330, 1.34, "#35a3b0"), (195, 1.14, "#c98a2b"))]
    pg(f, [(500, 1290), (740, 1290), (740, 1402), (500, 1402)], th); pg(f, [(500, 1290), (520, 1190), (760, 1190), (740, 1290)], karis(rgb(th), rgb(kc), .4)); r = random.Random(t)
    for _ in range(46): x = r.uniform(516, 724); el(f, x, 1288 - r.random() * 34 * (1 - abs(x - 620) / 130), 15, 9, r.choice(("#ffd166", "#e0a63a", "#ffe49a")))
    [rc(f, x, 1290, x + 14, 1402, kc) for x in (520, 706)]; rc(f, 604, 1300, 636, 1336, kc); [el(f, x, 1396, 14, 8, "#ffd166") for x in (470, 768, 790)]
    return [Katman(bitir(_uzak(p, t)), 4), Katman(bitir(b), 9), Katman(bitir(c), 14)]
def _tas(e, x0, x1, y0, y1, c, c2, t, n=70):
    """Taş kabartma: yıldız, çiçek ve daireler."""
    r = random.Random(t); a = max(24, math.sqrt((x1 - x0) * (y1 - y0) / n)); nx, ny = max(1, round((x1 - x0) / a)), max(1, round((y1 - y0) / a))
    for i in range(nx):
        for j in range(ny):
            x, y = x0 + (i + .5) * (x1 - x0) / nx, y0 + (j + .5) * (y1 - y0) / ny; z = min((x1 - x0) / nx, (y1 - y0) / ny) * r.uniform(.36, .47); n2 = r.choice((5, 6, 8)); q0 = r.uniform(0, 1)
            if r.random() < .3: pg(e, [(x + z * (1 if k % 2 else .5) * math.cos(q0 + k * math.pi / n2), y + z * (1 if k % 2 else .5) * math.sin(q0 + k * math.pi / n2)) for k in range(2 * n2)], c2); el(e, x, y, z * .22, z * .22, c); continue
            el(e, x, y, z, z, c2); [el(e, x + z * .6 * math.cos(q0 + k * 6.283 / n2), y + z * .6 * math.sin(q0 + k * 6.283 / n2), z * .28, z * .28, c) for k in range(n2)]; el(e, x, y, z * .2, z * .2, c)
def s_divrigi(p, t):
    """Tepede külahlı kubbeli cami ve şifahane, abartılı taş kapı."""
    b, e, k = _orta(p, t, 1300); ta = karis(rgb("#c9a26a"), rgb(_k(p, 1)), .32); tk = karis(rgb(ta), rgb(_k(p, 2)), .4); rc(e, 170, 1170, 1070, 1402, ta); rc(e, 160, 1158, 1080, 1176, tk)
    pg(e, [(700, 1160), (700, 1110), (770, 1000), (840, 1110), (840, 1160)], tk); ln(e, [(770, 1000), (770, 972)], tk, 5); kubbe(e, 480, 1160, 62, tk, .8); _kule(e, 210, 1170, 175, tk, 24)
    [rc(e, x, 1230, x + 16, 1280, p[6]) for x in (300, 370, 900, 980)]
    rc(e, 500, 1080, 740, 1402, karis(rgb(ta), rgb(p[2]), .3)); _tas(e, 520, 720, 1098, 1200, ta, tk, t, 46); _tas(e, 516, 548, 1200, 1390, ta, tk, t + 1, 18); _tas(e, 692, 724, 1200, 1390, ta, tk, t + 2, 18); kemer(e, 620, 1176, 1402, 66, tk); kemer(e, 620, 1214, 1402, 46, _k(p, 2))
    c, f, kc = _yer(p, t); [kisi(f, x, YER + 8, z, kc, tp, None, r2, y) for x, z, tp, r2, y in ((250, .92, "sarik", "#35a3b0", 1), (340, .88, "kadin", "#b3262e", 1), (960, .92, "sarik", "#c98a2b", -1))]
    return [Katman(bitir(_uzak(p, t, 1130)), 4), Katman(bitir(b), 9), Katman(bitir(c), 16)]
def s_tackapi(p, t):
    """Taç kapı yakından: kabartmalar ve ikindi gölgesi (temsilî)."""
    b, e = tuval(); ta = karis(rgb("#d2ab72"), rgb(_k(p, 1)), .2); tk = karis(rgb(ta), rgb(_k(p, 2)), .42); rc(e, 190, 1030, 1050, 1420, ta); rc(e, 176, 1016, 1064, 1036, tk); [rc(e, x, 1060, x + 8, 1402, tk) for x in (330, 902)]
    _tas(e, 212, 312, 1056, 1390, ta, tk, t, 60); _tas(e, 930, 1030, 1056, 1390, ta, tk, t + 1, 60); _tas(e, 352, 890, 1052, 1116, ta, tk, t + 2, 60); _tas(e, 352, 450, 1116, 1390, ta, tk, t + 3, 40); _tas(e, 790, 890, 1116, 1390, ta, tk, t + 4, 40)
    kemer(e, 620, 1108, 1402, 150, tk); kemer(e, 620, 1136, 1402, 126, karis(rgb(ta), rgb(p[2]), .35))
    g = karis(rgb(ta), rgb(_k(p, 2)), .62); el(e, 628, 1194, 21, 25, g); pg(e, [(604, 1186), (612, 1164), (640, 1160), (652, 1180)], g); pg(e, [(588, 1244), (604, 1222), (650, 1222), (668, 1244), (676, 1402), (578, 1402)], g); ln(e, [(662, 1262), (616, 1284)], karis(rgb(g), rgb(ta), .3), 9)
    c, f, kc = _yer(p, t); kisi(f, 250, YER + 8, .9, kc, "sarik", None, "#35a3b0"); kisi(f, 985, YER + 8, .9, kc, "kadin", None, "#b3262e", -1)
    return [Katman(bitir(b), 6), Katman(bitir(c), 14)]
def s_tasci(p, t):
    """Taş ustası kapıya motif işliyor."""
    b, e = tuval(); ta = karis(rgb("#c9a26a"), rgb(_k(p, 1)), .25); tk = karis(rgb(ta), rgb(_k(p, 2)), .42); rc(e, 0, 1290, AW, H, _k(p, 1)); rc(e, 430, 1030, 1040, 1402, ta); [ln(e, [(430, y), (1040, y)], tk, 3) for y in (1120, 1212, 1304)]; _tas(e, 640, 1020, 1050, 1390, ta, tk, t, 84)
    cx, cy = 560, 1200; [pg(e, [(cx + 22 * math.cos(q - .4), cy + 22 * math.sin(q - .4)), (cx + 72 * math.cos(q), cy + 72 * math.sin(q)), (cx + 22 * math.cos(q + .4), cy + 22 * math.sin(q + .4))], tk) for q in np.arange(0, 6.2, .785)]; el(e, cx, cy, 24, 24, tk); el(e, cx, cy, 10, 10, p[6])
    c, f, kc = _yer(p, t); kisi(f, 360, YER + 8, 1.4, kc, "sarik", "", "#35a3b0"); ln(f, [(392, 1180), (452, 1204), (500, 1200)], kc, 14); ln(f, [(490, 1200), (536, 1200)], "#c9ced3", 8); ln(f, [(386, 1176), (430, 1130)], kc, 14); ln(f, [(430, 1140), (470, 1172)], kc, 7); rc(f, 456, 1158, 488, 1184, "#8d959c")
    [ln(f, [(x, 1402), (x + 30, 1040)], kc, 8) for x in (820, 900)]; [ln(f, [(826 + i * 6, 1340 - i * 60), (906 + i * 6, 1340 - i * 60)], kc, 7) for i in range(5)]; kisi(f, 190, YER + 8, 1.0, kc, "sarik", "", "#c98a2b"); r = random.Random(t); [pg(f, [(x, 1402), (x + 10, 1386), (x + 24, 1390), (x + 30, 1402)], ta) for x in (470, 520, 580, 640)]
    return [Katman(bitir(_uzak(p, t)), 4), Katman(bitir(b), 9), Katman(bitir(c), 12)]
def s_sifahane(p, t):
    """Şifahane içi: havuz, yataklar, hekim."""
    b, e, kk = _oda(p, t); ac = karis(rgb(_k(p, 1)), rgb(p[6]), .3); [kemer(e, x, 1076, 1402, 118, kk) for x in (230, 620, 1010)]; [kemer(e, x, 1100, 1402, 98, ac if x == 620 else karis(rgb(kk), rgb(p[2]), .16)) for x in (230, 620, 1010)]; [rc(e, x - 20, 1140, x + 20, 1402, karis(rgb(kk), rgb(p[2]), .3)) for x in (425, 815)]
    c, f, kc = _yer(p, t); mavi = "#4fb3c4"; pg(f, [(500, 1402), (520, 1356), (720, 1356), (740, 1402)], kk); el(f, 620, 1358, 98, 15, mavi); rc(f, 612, 1290, 628, 1356, kk); el(f, 620, 1290, 42, 11, kk); [ln(f, [(620, 1282), (620 + u * .6, 1262), (620 + u, 1350)], mavi, 5) for u in (-46, -24, 24, 46)]
    for x, y in ((250, 1), (990, -1)): rc(f, x - 110, 1340, x + 110, 1364, "#c8b48a"); [rc(f, x + u, 1360, x + u + 12, 1402, kc) for u in (-104, 92)]; pg(f, [(x - y * 40, 1340), (x - y * 40, 1312), (x + y * 100, 1322), (x + y * 100, 1340)], "#35a3b0"); el(f, x - y * 70, 1318, 21, 19, "#e2bf9c")
    kisi(f, 405, YER + 8, 1.22, kc, "sarik", "", "#c98a2b", -1); kisi(f, 850, YER + 8, 1.16, kc, "kadin", "", "#b3262e")
    return [Katman(bitir(b), 6), Katman(bitir(c), 10)]
def s_filsaat(p, t):
    """Cezerî'nin fil saatinden esinlenen özgün çizim: fil, köşk, kuş, toplar."""
    b, e, kk = _oda(p, t); [kemer(e, x, 1070, 1402, 112, kk) for x in (190, 1050)]; [kemer(e, x, 1092, 1402, 92, karis(rgb(kk), rgb(p[6]), .18)) for x in (190, 1050)]
    c, f, kc = _yer(p, t); al = "#e0a63a"; ky = "#b3262e"; rc(f, 380, 1372, 860, 1402, karis(rgb("#7c1f27"), rgb(kc), .2)); rc(f, 380, 1366, 860, 1376, al); fil(f, 610, 1370, 1.0, karis(rgb("#7f8790"), rgb(kc), .35), "#b3262e", False)
    [rc(f, x, 1062, x + 11, 1160, al) for x in (532, 644)]; rc(f, 520, 1150, 668, 1164, al); pg(f, [(516, 1064), (594, 1006), (672, 1064)], ky); rc(f, 512, 1058, 676, 1070, al); pg(f, [(580, 1008), (594, 984), (622, 990), (608, 1004)], al); el(f, 594, 1110, 32, 32, "#f3e6c8"); el(f, 594, 1110, 26, 26, "#35a3b0"); [el(f, 594 + 18 * math.cos(q), 1110 + 18 * math.sin(q), 4, 4, "#ffd166") for q in np.arange(0, 6.2, .785)]; el(f, 594, 1110, 8, 8, "#ffd166")
    kisi(f, 716, 1172, .5, kc, "sarik", "", "#35a3b0"); ln(f, [(726, 1096), (764, 1080)], kc, 7)
    for i in range(3): el(f, 500 - i * 6, 1190 + i * 44, 10, 10, "#ffd166")
    kisi(f, 250, YER + 8, 1.16, kc, "sarik", "", "#c98a2b"); kisi(f, 1000, YER + 8, 1.16, kc, "sarik", "", "#35a3b0", -1)
    return [Katman(bitir(b), 5), Katman(bitir(c), 9)]
def s_atolye(p, t):
    """Cezerî'nin atölyesi: çarklar, çizimler, tezgâh."""
    b, e, kk = _oda(p, t); ca = karis(rgb("#c98a2b"), rgb(_k(p, 1)), .3); [cark(e, x, y, r, ca, _k(p, 1), n, q) for x, y, r, n, q in ((880, 1140, 84, 14, 0), (1010, 1214, 52, 10, .2), (770, 1230, 44, 9, .1))]
    for x, y in ((190, 1070), (330, 1080)): rc(e, x, y, x + 110, y + 130, "#ead9b5"); el(e, x + 55, y + 56, 30, 30, "#8a5a34"); el(e, x + 55, y + 56, 23, 23, "#ead9b5"); [ln(e, [(x + 20, y + 100 + i * 10), (x + 90, y + 100 + i * 10)], "#8a5a34", 3) for i in range(2)]
    c, f, kc = _yer(p, t); th = karis(rgb("#8a5a34"), rgb(kc), .2); rc(f, 560, 1290, 1090, 1312, th); [rc(f, x, 1310, x + 20, 1402, th) for x in (580, 1050)]; cark(f, 690, 1246, 38, "#d9a43a", kc, 10); pg(f, [(780, 1290), (790, 1226), (830, 1206), (870, 1226), (880, 1290)], "#b5472f"); ln(f, [(876, 1240), (920, 1216)], "#b5472f", 9); el(f, 980, 1268, 22, 22, "#d9a43a"); rc(f, 966, 1284, 994, 1292, "#d9a43a")
    kisi(f, 480, YER + 8, 1.44, kc, "sarik", "", "#35a3b0"); ln(f, [(514, 1174), (560, 1226), (640, 1240)], kc, 15); kisi(f, 250, YER + 8, 1.06, kc, "sarik", "", "#c98a2b")
    return [Katman(bitir(b), 6), Katman(bitir(c), 11)]
def s_otomat(p, t):
    """Havlu ve ibrik tutan makine hizmetkâr."""
    b, e, kk = _oda(p, t); [kemer(e, x, 1064, 1402, 130, kk) for x in (250, 620, 990)]; kemer(e, 620, 1086, 1402, 110, karis(rgb(kk), rgb(p[6]), .25))
    c, f, kc = _yer(p, t); al, ba = "#d9a43a", "#b5472f"; rc(f, 500, 1376, 740, 1402, ba); rc(f, 490, 1368, 750, 1380, al); pg(f, [(560, 1368), (580, 1200), (596, 1174), (644, 1174), (660, 1200), (680, 1368)], al); pg(f, [(590, 1368), (600, 1210), (640, 1210), (650, 1368)], ba); el(f, 620, 1146, 27, 29, "#f0d59a"); pg(f, [(588, 1132), (594, 1100), (620, 1078), (646, 1100), (652, 1132)], ba); rc(f, 584, 1126, 656, 1138, al); [el(f, x, 1146, 4, 4, kc) for x in (612, 630)]
    [el(f, x, 1202, 13, 13, kc) for x in (582, 658)]; ln(f, [(582, 1202), (520, 1236)], al, 14); ln(f, [(658, 1202), (720, 1230)], al, 14); pg(f, [(478, 1230), (528, 1230), (524, 1310), (482, 1310)], "#f3e6c8"); ln(f, [(480, 1294), (526, 1294)], "#b3262e", 5); pg(f, [(716, 1236), (726, 1206), (756, 1206), (766, 1236), (756, 1276), (726, 1276)], "#c9ced3"); ln(f, [(764, 1228), (792, 1206)], "#c9ced3", 7); cark(f, 620, 1290, 26, kc, al, 9)
    kisi(f, 330, YER + 8, 1.3, kc, "sarik", "", "#35a3b0"); kisi(f, 930, YER + 8, 1.3, kc, "sarik", "", "#c98a2b", -1); kisi(f, 1050, YER + 8, 1.12, kc, "sarik", "", "#35a3b0", -1)
    return [Katman(bitir(b), 5), Katman(bitir(c), 9)]
def s_sudolabi(p, t):
    """Dişlili su makinesi suyu nehirden yukarı taşıyor."""
    b, e, k = _orta(p, t); su(e, 1330, rgb(karis(rgb(_k(p, 1)), rgb(p[1]), .4)), rgb(p[2]), t); [rc(e, x, 1080, x + 60, 1330, k) for x in (850, 960, 1070)]; rc(e, 830, 1056, AW, 1092, k); [kemer(e, x, 1120, 1330, 40, karis(rgb(_k(p, 1)), rgb(p[2]), .25)) for x in (935, 1045)]
    c, f, kc = _yer(p, t); th = karis(rgb("#a5672f"), rgb(kc), .15); X, Y, R = 560, 1206, 172
    [ln(f, [(X, Y), (X + R * math.cos(q), Y + R * math.sin(q))], th, 9) for q in np.arange(0, 6.2, .524)]; [ln(f, [(X + r2 * math.cos(q), Y + r2 * math.sin(q)) for q in np.arange(0, 6.4, .1)], th, 13) for r2 in (R, R * .66)]
    for i in range(12): q = i * .524; x, y = X + (R + 14) * math.cos(q), Y + (R + 14) * math.sin(q); pg(f, [(x - 17, y - 17), (x + 17, y - 17), (x + 12, y + 17), (x - 12, y + 17)], "#b5472f"); rc(f, x - 14, y - 16, x + 14, y - 9, "#4fb3c4")
    ln(f, [(X, Y), (X - 60, 1402)], kc, 17); ln(f, [(X, Y), (X + 60, 1402)], kc, 17); cark(f, X, Y, 38, "#d9a43a", kc, 10); ln(f, [(700, 1062), (840, 1062)], "#4fb3c4", 14); [ln(f, [(708 + i * 8, 1068), (700 + i * 6, 1110 + i * 8)], "#4fb3c4", 4) for i in range(3)]
    kisi(f, 230, YER + 8, 1.26, kc, "sarik", "", "#35a3b0"); okuz(f, 950, YER + 6, .9, kc)
    return [Katman(bitir(_uzak(p, t)), 4), Katman(bitir(b), 9), Katman(bitir(c), 14)]
def s_konyakapi(p, t):
    """Yanan şehir kapısı ve önünde atlılar."""
    b, e = tuval(); k = _k(p, 1); kk = karis(rgb(k), rgb(_k(p, 0)), .5); konik(e, 300, 1150, 60, 210, kk); konik(e, 960, 1150, 46, 180, kk); _surlar(e, 1360, k, p[6], adim=230, boy=190); rc(e, 470, 1060, 770, 1402, k); [rc(e, x, 1040, x + 28, 1064, k) for x in range(470, 760, 54)]; rc(e, 0, 1356, AW, H, k); kemer(e, 620, 1120, 1402, 96, "#ff9a3c"); kemer(e, 620, 1160, 1402, 78, "#ffd166")
    r = random.Random(t)
    for cc, z in (("#b8321a", 1.), ("#e2571f", .76), ("#ffc247", .5), ("#fff3c4", .24)): [pg(e, [(x - 32 * z, 1402), (x - 40 * z, 1402 - h * z * .4), (x - 12 * z, 1402 - h * z * .72), (x + r.uniform(-14, 14), 1402 - h * z), (x + 16 * z, 1402 - h * z * .62), (x + 40 * z, 1402 - h * z * .36), (x + 30 * z, 1402)], cc) for x, h in ((548, 230), (598, 300), (650, 280), (700, 220))]
    sm = duman(630, 1060, 26, karis(rgb(_k(p, 2)), rgb(p[1]), .4), t); c, f, kc = _yer(p, t); [atli(f, x, 1364, 1.14, kc, i != 1, i == 1, "#35a3b0") for i, x in enumerate((130, 380, 960))]
    return [Katman(bitir(_uzak(p, t, 1080)), 4), Katman(sm, 13), Katman(bitir(b), 9), Katman(bitir(c), 26, 4)]
def s_divan(p, t):
    """Divan: tahtta sultan, iki yanda beyler."""
    b, e, kk = _oda(p, t); [kemer(e, x, 1064, 1402, 104, kk) for x in (180, 400, 840, 1060)]; kemer(e, 620, 1030, 1402, 128, karis(rgb(kk), rgb(p[6]), .3))
    c, f, kc = _yer(p, t); al = "#d9a43a"; rc(f, 480, 1372, 760, 1402, "#7c1f27"); rc(f, 520, 1346, 720, 1374, "#9a2a33"); pg(f, [(546, 1346), (546, 1170), (620, 1126), (694, 1170), (694, 1346)], al); pg(f, [(562, 1346), (562, 1184), (620, 1148), (678, 1184), (678, 1346)], "#7c1f27")
    pg(f, [(570, 1348), (578, 1290), (592, 1240), (606, 1228), (634, 1228), (648, 1240), (662, 1290), (670, 1348)], kc); el(f, 622, 1208, 17, 20, "#e2bf9c"); el(f, 620, 1190, 28, 15, "#f0e6d0"); pg(f, [(604, 1182), (608, 1162), (634, 1162), (638, 1182)], "#35a3b0"); ln(f, [(592, 1284), (650, 1284)], al, 6)
    [kisi(f, x, YER + 8, z, kc, "sarik", "", r2, y) for x, z, r2, y in ((420, 1.3, "#c8202f", 1), (300, 1.16, "#35a3b0", 1), (190, 1.1, "#c98a2b", 1), (830, 1.2, "#35a3b0", -1), (950, 1.16, "#c98a2b", -1), (1060, 1.1, "#35a3b0", -1))]
    return [Katman(bitir(b), 5), Katman(bitir(c), 9)]
def s_ferman(p, t):
    """Açılmış ferman tomarı (temsilî, yazısız) ve kâtip."""
    b, e, kk = _oda(p, t); [kemer(e, x, 1070, 1402, 120, kk) for x in (180, 1060)]
    c, f, kc = _yer(p, t); kg = "#f0dfb8"; pg(f, [(438, 1050), (802, 1050), (796, 1360), (444, 1360)], kg); [(rc(f, 420, y - 15, 820, y + 15, "#dcc38c"), el(f, 420, y, 13, 19, "#8a5a34"), el(f, 820, y, 13, 19, "#8a5a34")) for y in (1046, 1364)]
    r = random.Random(t); [ln(f, [(484, 1124 + i * 32), (560 + r.uniform(-10, 10), 1116 + i * 32), (650, 1126 + i * 32), (752 - r.uniform(0, 60), 1118 + i * 32)], "#6b4524", 6) for i in range(6)]; el(f, 620, 1088, 24, 14, "#c8202f"); el(f, 742, 1320, 24, 24, "#a3261f"); el(f, 742, 1320, 14, 14, "#c8433a")
    kisi(f, 300, YER + 8, 1.34, kc, "sarik", "", "#35a3b0"); ln(f, [(332, 1184), (400, 1140)], kc, 14); kisi(f, 950, YER + 8, 1.26, kc, "sarik", "", "#c98a2b", -1); kisi(f, 1070, YER + 8, 1.1, kc, "sarik", "", "#c8202f", -1)
    return [Katman(bitir(b), 5), Katman(bitir(c), 9)]
def s_beysehir(p, t):
    """Beyşehir Gölü kıyısında Eşrefoğlu Camii."""
    a = _uzak(p, t, 1130); b, e = tuval(); su(e, 1240, rgb(karis(rgb(_k(p, 1)), rgb(p[1]), .45)), rgb(p[2]), t); [gemi(e, x, 1284, .3, karis(rgb(_k(p, 1)), rgb(_k(p, 2)), .6), "#cdb98f") for x in (980, 1110)]
    c, f, kc = _yer(p, t); ta = karis(rgb("#c9a26a"), rgb(kc), .45); tk = karis(rgb(ta), rgb(kc), .5); rc(f, 150, 1230, 800, 1402, ta); pg(f, [(130, 1234), (200, 1192), (750, 1192), (820, 1234)], tk); pg(f, [(520, 1196), (520, 1150), (590, 1070), (660, 1150), (660, 1196)], tk); ln(f, [(590, 1070), (590, 1046)], tk, 4)
    rc(f, 250, 1120, 400, 1402, karis(rgb(ta), rgb(p[2]), .22)); kemer(f, 325, 1170, 1402, 50, tk); kemer(f, 325, 1220, 1402, 34, kc); _tas(f, 262, 388, 1130, 1160, ta, tk, t, 16); _kule(f, 440, 1230, 260, ta, 24); [rc(f, x, 1280, x + 18, 1330, p[6]) for x in (500, 580, 660, 740)]
    konik(f, 880, 1402, 52, 210, tk); [kisi(f, x, YER + 8, .82, kc, "sarik", None, r2, y) for x, r2, y in ((190, "#35a3b0", 1), (985, "#c98a2b", -1), (1060, "#35a3b0", -1))]
    return [Katman(bitir(a), 4), Katman(bitir(b), 8), Katman(bitir(c), 14)]
def s_ahsapcami(p, t, kar=False):
    """Ahşap direkli cami içi; kar=True: ortada karlık."""
    b, e, kk = _oda(p, t, 1010); th = karis(rgb("#b9793f"), rgb(_k(p, 1)), .35); koyu = karis(rgb(th), rgb(_k(p, 2)), .5); kemer(e, 620, 1130, 1402, 84, "#2a8f9c"); kemer(e, 620, 1150, 1402, 66, "#1d5f78"); _tas(e, 566, 674, 1190, 1340, "#1d5f78", "#4fb3c4", t, 22) if not kar else None
    for x in (330, 440, 540, 700, 800, 910): rc(e, x - 10, 1080, x + 10, 1402, koyu); pg(e, [(x - 26, 1080), (x + 26, 1080), (x + 12, 1112), (x - 12, 1112)], koyu)
    c, f, kc = _yer(p, t); rc(f, 0, 1010, AW, 1034, th); [rc(f, x, 1034, x + 20, 1052, koyu) for x in range(0, AW, 46)]
    for x in (140, 270, 970, 1100): rc(f, x - 19, 1060, x + 19, 1402, th); rc(f, x + 5, 1060, x + 19, 1402, koyu); pg(f, [(x - 50, 1050), (x + 50, 1050), (x + 24, 1110), (x - 24, 1110)], th); [pg(f, [(x + u - 9, 1078), (x + u, 1056), (x + u + 9, 1078)], "#b3262e") for u in (-22, 0, 22)]; rc(f, x - 27, 1384, x + 27, 1402, koyu)
    if kar:
        pg(f, [(470, 1034), (770, 1034), (800, 1402), (440, 1402)], karis(rgb(_k(p, 1)), rgb("#cfe3f2"), .3)); r = random.Random(t); [el(f, r.uniform(480, 760), r.uniform(1050, 1320), 5, 5, "#f4f8fc") for _ in range(60)]
        pg(f, [(450, 1368), (500, 1322), (560, 1306), (620, 1286), (690, 1304), (750, 1326), (792, 1368)], "#eaf2f8"); rc(f, 430, 1362, 812, 1402, koyu); rc(f, 424, 1354, 818, 1368, th); kisi(f, 360, YER + 8, 1.12, kc, "sarik", "", "#35a3b0"); kisi(f, 875, YER + 8, 1.12, kc, "sarik", "", "#c98a2b", -1)
    else: [(ln(f, [(x, 1034), (x, 1110)], kc, 3), el(f, x, 1124, 34, 34, karis(rgb(_k(p, 1)), rgb(p[6]), .3)), el(f, x, 1124, 13, 15, p[6])) for x in (385, 855)]; kisi(f, 390, YER + 8, 1.0, kc, "sarik", None, "#35a3b0"); kisi(f, 850, YER + 8, 1.0, kc, "sarik", None, "#c98a2b", -1)
    return [Katman(bitir(b), 5), Katman(bitir(c), 14)]
def s_karlik(p, t): return s_ahsapcami(p, t, True)
def s_bulusma(p, t):
    """Kıyıda Umur Bey ile Bizanslı müttefiki."""
    a, d = tuval(); tepe(d, 1200, 90, _k(p, 0), t); rc(d, 0, 1262, AW, H, _k(p, 0)); b, e = tuval(); su(e, 1262, rgb(_k(p, 1)), rgb(p[2]), t); kk = karis(rgb(_k(p, 1)), rgb(_k(p, 2)), .6); [gemi(e, x, 1300, z, kk, "#ead9b5") for x, z in ((170, .56), (400, .5))]; [gemi(e, x, 1300, z, kk, "#8d6a9c", "#e0b040", -1) for x, z in ((860, .5), (1080, .56))]
    c, f, kc = _yer(p, t); kisi(f, 520, YER + 8, 1.42, kc, "sarik", "", "#c8202f"); q = 735; kisi(f, q, YER + 8, 1.42, kc, "kepi", "", "#7b4d92", -1); rc(f, q - 32, 1108, q + 28, 1120, "#e0b040"); [pg(f, [(q + u - 9, 1110), (q + u, 1086), (q + u + 9, 1110)], "#e0b040") for u in (-22, -2, 18)]; ln(f, [(556, 1184), (628, 1222), (702, 1184)], kc, 15); el(f, 628, 1222, 13, 13, "#e2bf9c")
    [kisi(f, x, YER + 8, 1.08, kc, "sarik", "yer", "#35a3b0") for x in (360, 250)]; [kisi(f, x, YER + 8, 1.08, kc, "kepi", "yer", "#e0b040", -1) for x in (900, 1010)]
    return [Katman(bitir(a), 4), Katman(bitir(b), 9, 4), Katman(bitir(c), 14)]
def s_haclideniz(p, t):
    """Türk donanması ile haç yelkenli Haçlı donanması karşı karşıya."""
    a, d = tuval(); tepe(d, 1200, 120, _k(p, 0), t); rc(d, 0, 1262, AW, H, _k(p, 0)); b, e = tuval(); su(e, 1262, rgb(_k(p, 1)), rgb(p[2]), t); kk = karis(rgb(_k(p, 1)), rgb(_k(p, 2)), .6); [gemi(e, x, 1284, .4, kk, "#e9e1cc", "#b3262e", -1) for x in (640, 860, 1090)]; gemi(e, 150, 1284, .4, kk, "#c98a2b")
    c, f = tuval(); gemi(f, 290, 1362, .98, _k(p, 2), "#c98a2b"); g, h = tuval()
    for x, z in ((900, 1.06),): gemi(h, x, 1362, z, _k(p, 2), "#efe8d6", "#b3262e", -1); ln(h, [(x - 14, 1362 - 190), (x + 4, 1362 - 88)], "#b3262e", 13); ln(h, [(x - 50, 1362 - 132), (x + 46, 1362 - 150)], "#b3262e", 13)
    return [Katman(bitir(a), 4), Katman(bitir(b), 8, 3), Katman(bitir(g), -16, 7), Katman(bitir(c), 14, 8), Katman(bitir(_deniz(p, t)), 24, 5)]
def s_merdiven(p, t):
    """Liman kalesi surlarına dayanan merdivenler, oklar."""
    a, d = tuval(); su(d, 1230, rgb(_k(p, 0)), rgb(p[2]), t); [gemi(d, x, 1270, .4, karis(rgb(_k(p, 0)), rgb(_k(p, 2)), .6), "#c98a2b") for x in (130, 300)]
    b, e = tuval(); k = karis(rgb(_k(p, 1)), rgb(_k(p, 2)), .25); ac = karis(rgb(k), rgb(p[2]), .2); rc(e, 560, 1100, AW, 1402, k); [rc(e, x, 1076, x + 34, 1104, k) for x in range(560, AW, 60)]; rc(e, 930, 1020, 1120, 1402, k); [rc(e, x, 1000, x + 30, 1024, k) for x in (930, 985, 1040, 1092)]; [ln(e, [(560, y), (AW, y)], ac, 2) for y in range(1140, 1400, 44)]; rc(e, 1014, 1070, 1034, 1116, p[6]); [sovalye(e, x, 1108, .62, _k(p, 2), -1) for x in (690, 800, 890)]
    ln(e, [(1025, 1000), (1025, 1000)], k, 5)
    c, f, kc = _yer(p, t); [ln(f, [(430 + u, 1402), (590 + u, 1090)], kc, 9) for u in (0, 54)]; [ln(f, [(430 + 160 * i / 9, 1402 - 312 * i / 9), (484 + 160 * i / 9, 1402 - 312 * i / 9)], kc, 7) for i in range(1, 9)]
    kisi(f, 545, 1246, .98, kc, "sarik", "", "#c8202f"); ln(f, [(566, 1086), (612, 1034)], kc, 10); pg(f, [(608, 1040), (650, 964), (660, 968), (620, 1046)], "#c9ced3"); kisi(f, 450, 1390, .92, kc, "sarik", "", "#35a3b0"); [kisi(f, x, YER + 8, 1.12, kc, "sarik", "yer", r2) for x, r2 in ((330, "#c98a2b"), (220, "#35a3b0"), (120, "#c98a2b"))]; r = random.Random(t)
    [ln(f, [(x, y), (x - 50, y + 26)], kc, 4) for x, y in [(r.uniform(260, 520), r.uniform(1030, 1130)) for _ in range(8)]]
    return [Katman(bitir(a), 4), Katman(bitir(b), 9), Katman(bitir(c), 9)]
def s_turbe(p, t):
    """Birgi'de külahlı türbe, serviler."""
    b, e, k = _orta(p, t); [pg(e, [(x - 30, 1306), (x, 1306 - h), (x + 30, 1306)], k) for x, h in ((90, 190), (170, 230), (1040, 220), (1130, 180))]
    c, f, kc = _yer(p, t); ta = karis(rgb("#b99a6c"), rgb(kc), .45); tk = karis(rgb(ta), rgb(kc), .45); rc(f, 490, 1210, 750, 1402, ta); rc(f, 474, 1198, 766, 1216, tk); pg(f, [(500, 1200), (620, 1030), (740, 1200)], tk); ln(f, [(620, 1030), (620, 1002)], tk, 5); kemer(f, 620, 1246, 1402, 48, tk); kemer(f, 620, 1268, 1402, 34, p[6]); [rc(f, x, 1270, x + 16, 1320, p[6]) for x in (522, 702)]
    for x, h in ((350, 330), (880, 340), (980, 270)): pg(f, [(x - 42, 1380), (x - 34, 1390 - h * .5), (x, 1400 - h), (x + 34, 1390 - h * .5), (x + 42, 1380)], karis(rgb("#2f5a45"), rgb(kc), .45)); rc(f, x - 7, 1370, x + 7, 1402, kc)
    [pg(f, [(x, 1402), (x, 1340), (x + 13, 1326), (x + 26, 1340), (x + 26, 1402)], ta) for x in (210, 260, 1060, 1110)]; kisi(f, 440, YER + 8, 1.05, kc, "sarik", None, "#35a3b0")
    return [Katman(bitir(_uzak(p, t)), 4), Katman(bitir(b), 9), Katman(bitir(c), 14)]
def s_arada(p, t):
    """İki büyük ordunun arasında tek bir bey."""
    b, e, k = _orta(p, t); [atli(e, x, 1258, .56, k, True, False, "#c8202f") for x in (60, 210, 360)]; c, f, kc = _yer(p, t); m, n = "#c8202f", "#e0b040"
    for x, z in ((130, 1.22), (250, 1.12), (360, 1.02)): kisi(f, x, YER + 8, z, kc, "sarik", "", m); ln(f, [(x - 36 * z, YER + 8), (x - 36 * z, 1110)], kc, 7); pg(f, [(x - 36 * z - 10, 1114), (x - 36 * z, 1072), (x - 36 * z + 10, 1114)], "#c9ced3")
    for x, z in ((1110, 1.22), (990, 1.12), (880, 1.02)): kisi(f, x, YER + 8, z, kc, "sarik", "", n, -1); ln(f, [(x + 36 * z, YER + 8), (x + 36 * z, 1110)], kc, 7); pg(f, [(x + 36 * z - 10, 1114), (x + 36 * z, 1072), (x + 36 * z + 10, 1114)], "#c9ced3")
    for x, s2, r2 in ((420, 1, m), (822, -1, n)): ln(f, [(x, 1402), (x, 1030)], kc, 8); pg(f, [(x, 1034), (x - s2 * 170, 1046), (x - s2 * 140, 1086), (x - s2 * 170, 1126), (x, 1134)], r2)
    kisi(f, 621, YER + 8, 1.3, kc, "sarik", "", "#35a3b0"); [el(e, x, 1262, 11, 13, k) or el(e, x, 1296, 17, 28, k) or ln(e, [(x + 12, 1290), (x + 14, 1186)], k, 4) for x in range(820, AW, 44)]
    return [Katman(bitir(_uzak(p, t)), 4), Katman(bitir(b), 9), Katman(bitir(c), 7)]
def s_gelin(p, t):
    """Gelin alayı: develer üstünde tahtırevan, atlılar."""
    b, e, k = _orta(p, t); [atli(e, x, 1258, .56, k, True, False, "#c98a2b") for x in (80, 260, 440, 620, 800, 980, 1160)]
    c, f, kc = _yer(p, t); X = 560; deve(f, X, YER + 8, 1.25, kc, "#b3262e"); rc(f, X - 78, 1096, X + 66, 1212, "#b3262e"); pg(f, [(X - 98, 1100), (X - 6, 1034), (X + 86, 1100)], "#d9a43a"); [rc(f, x, 1100, x + 7, 1212, "#d9a43a") for x in (X - 78, X - 10, X + 59)]; pg(f, [(X + 4, 1112), (X + 56, 1112), (X + 50, 1190), (X + 10, 1190)], "#7c1f27"); el(f, X + 30, 1146, 14, 17, "#e2bf9c"); pg(f, [(X + 8, 1184), (X + 12, 1136), (X + 28, 1122), (X + 48, 1134), (X + 50, 1144), (X + 30, 1134), (X + 24, 1160), (X + 52, 1184)], "#fff0e0"); el(f, X - 6, 1030, 9, 9, "#ffe49a")
    deve(f, 1010, YER + 8, 1.0, kc, "#35a3b0"); atli(f, 180, 1364, 1.14, kc, True, False, "#35a3b0"); [(ln(f, [(x, 1402), (x, 1180)], kc, 5), el(f, x, 1170, 12, 15, p[6])) for x in (380, 835)]
    return [Katman(bitir(_uzak(p, t)), 4), Katman(bitir(b), 16, 2), Katman(bitir(c), 26, 3)]
def s_kardesler(p, t):
    """Birbirine bakan iki bey ve adamları."""
    b, e, k = _orta(p, t); [cadir(e, x, 1306, .8, k, p[6]) for x in (170, 400, 850, 1080)]
    c, f, kc = _yer(p, t); g = Image.new("RGBA", c.size, (0,)*4); h = ImageDraw.Draw(g); atli(h, AW - 900, 1364, 1.5, kc, True, False, "#c98a2b"); atli(f, 340, 1364, 1.5, kc, True, False, "#35a3b0"); c.alpha_composite(g.transpose(Image.FLIP_LEFT_RIGHT)); f = ImageDraw.Draw(c)
    kisi(f, 130, YER + 8, 1.0, kc, "sarik", "yer", "#35a3b0"); kisi(f, 1110, YER + 8, 1.0, kc, "sarik", "yer", "#c98a2b", -1)
    return [Katman(bitir(_uzak(p, t)), 4), Katman(bitir(b), 9), Katman(bitir(c), 10)]
def s_bergama(p, t):
    """Sarp tepede Bergama kalesi, eteğinde süvariler."""
    b, e = tuval(); k = _k(p, 1); kk = karis(rgb(k), rgb(_k(p, 2)), .4); rc(e, 0, 1330, AW, H, k); pg(e, [(240, 1402), (360, 1270), (420, 1160), (500, 1130), (980, 1126), (1060, 1190), (1130, 1290), (1230, 1402)], k); _surlar(e, 1140, kk, p[6], 500, 980, 150, 60, 66); [rc(e, x, 1290 - abs(i - 3) * 6, x + 60, 1340, karis(rgb(k), rgb(p[2]), .12)) for i, x in enumerate(range(430, 960, 78))]
    [rc(e, x, 1006, x + 12, 1070, kk) for x in (690, 724, 758, 792)]; rc(e, 680, 994, 814, 1008, kk)
    c, f, kc = _yer(p, t); [atli(f, x, 1364, z, kc, i != 1, False, "#c8202f") for i, (x, z) in enumerate(((130, 1.1), (370, 1.24), (640, 1.1)))]; ln(f, [(560, 1100), (440, 1190)], kc, 5); pg(f, [(446, 1176), (424, 1202), (456, 1194)], "#c9ced3"); [ln(f, [(x, y), (x - 44, y + 32)], kc, 4) for x, y in ((420, 1050), (300, 1090), (500, 1210))]
    return [Katman(bitir(_uzak(p, t, 1100)), 4), Katman(bitir(b), 9), Katman(bitir(c), 20, 4)]
def s_gecis(p, t):
    """Gece Çanakkale Boğazı'nı geçen sallar ve kayıklar."""
    a, d = tuval(); tepe(d, 1210, 90, _k(p, 0), t); rc(d, 0, 1262, AW, H, _k(p, 0)); el(d, 900, 1070, 46, 46, "#fff0b8"); el(d, 920, 1060, 40, 40, karis(rgb(p[1]), rgb(p[2]), .2)); _surlar(d, 1230, karis(rgb(_k(p, 0)), rgb(_k(p, 2)), .4), p[6], 960, AW, 120, 52, 48)
    b, e = tuval(); su(e, 1262, rgb(_k(p, 1)), rgb(p[2]), t); kk = karis(rgb(_k(p, 1)), rgb(_k(p, 2)), .6); [gemi(e, x, 1290, .4, kk, "#cdb98f") for x in (180, 480, 760)]
    c, f = tuval(); kc = _k(p, 2); th = karis(rgb("#8a5a34"), rgb(kc), .3)
    for x, z in ((330, 1.0), (840, 1.12)):
        rc(f, x - 200 * z, 1370, x + 200 * z, 1396, th); [el(f, x + u * z, 1388, 20 * z, 17, karis(rgb(th), rgb(kc), .4)) for u in range(-180, 200, 40)]; [kisi(f, x + u * z, 1372, .82 * z, kc, "sarik", "yer" if i % 2 else "", r2) for i, (u, r2) in enumerate(((-140, "#c8202f"), (-70, "#35a3b0"), (0, "#c8202f"), (75, "#c98a2b")))]; ln(f, [(x + 130 * z, 1396), (x + 170 * z, 1190)], kc, 8); ln(f, [(x - 180 * z, 1370), (x - 180 * z, 1090)], kc, 6); pg(f, [(x - 180 * z, 1092), (x - 80 * z, 1106), (x - 180 * z, 1140)], "#c8202f")
    return [Katman(bitir(a), 3), Katman(bitir(b), 9, 3), Katman(bitir(c), 18, 5), Katman(bitir(_deniz(p, t, 1392)), 26, 4)]
OSMANLI = 1                                                                  # Osmanlı'nın dönüm noktaları; zemin yine YER
def _uludag(p, t, y=1050):
    """Karlı Uludağ sırtı."""
    a, d = tuval(); k = _k(p, 0); kr = karis(rgb("#eef3f7"), rgb(k), .28); r = random.Random(t)
    for x, h, w in ((180, 150, 420), (1080, 120, 400), (640, 0, 560)):
        pg(d, [(x - w, y + 330), (x - w * .45, y + h + 130), (x - w * .16, y + h + 36), (x, y + h), (x + w * .2, y + h + 44), (x + w * .5, y + h + 140), (x + w, y + 330)], karis(rgb(k), rgb(p[1]), .12 if h else 0))
        pg(d, [(x - w * .24, y + h + 62), (x - w * .16, y + h + 36), (x, y + h), (x + w * .2, y + h + 44), (x + w * .28, y + h + 68), (x + w * .17, y + h + 62), (x + w * .1, y + h + 92), (x + w * .02, y + h + 58), (x - w * .06, y + h + 88), (x - w * .14, y + h + 60)], kr)
    rc(d, 0, y + 325, AW, H, k); return a
def _hisar(e, p, t, k, kk, x0=330, x1=930, y=1210):
    """Kayalık üstünde Bursa Hisarı, içinde evler ve kilise kubbesi."""
    r = random.Random(t); pg(e, [(x0 - 130, 1402), (x0 - 80, 1300), (x0 - 24, y + 16), (x0, y - 4), (x1, y - 4), (x1 + 30, y + 24), (x1 + 86, 1310), (x1 + 140, 1402)], k); [ln(e, [(x, y + 30), (x + r.uniform(-24, 24), 1310), (x + r.uniform(-40, 40), 1400)], kk, 4) for x in range(x0 + 20, x1, 86)]
    ic = karis(rgb(k), rgb(p[2]), .2); [(rc(e, x, y - 112 - j, x + 54, y - 40, ic), pg(e, [(x - 7, y - 112 - j), (x + 27, y - 138 - j), (x + 61, y - 112 - j)], kk), rc(e, x + 20, y - 96 - j, x + 32, y - 80 - j, p[6])) for x, j in ((x0 + 56, 0), (x0 + 128, 14), (x0 + 200, 2), (x1 - 250, 6), (x1 - 178, 16), (x1 - 106, 0))]
    m = (x0 + x1) / 2; rc(e, m - 46, y - 138, m + 46, y - 40, ic); kubbe(e, m, y - 136, 46, "#b9c2ca", .9); _surlar(e, y, kk, p[6], x0, x1, 118, 58, 58)
def s_hisar(p, t):
    b, e = tuval(); k = _k(p, 1); rc(e, 0, 1345, AW, H, k); _hisar(e, p, t, k, karis(rgb(k), rgb(_k(p, 2)), .5))
    c, f, kc = _yer(p, t); [atli(f, x, 1364, z, kc, i != 1, i == 1) for i, (x, z) in enumerate(((150, 1.1), (430, .95), (1010, 1.05)))]; ln(f, [(740, 1402), (740, 1180)], kc, 7); pg(f, [(740, 1184), (850, 1196), (826, 1222), (850, 1248), (740, 1254)], "#c8202f")
    return [Katman(bitir(_uludag(p, t)), 4), Katman(bitir(b), 9), Katman(bitir(c), 20, 3)]
def s_havale(p, t):
    """Şehri gözleyen iki havale kulesi, kesilen yol."""
    b, e = tuval(); k = _k(p, 1); rc(e, 0, 1345, AW, H, k); _hisar(e, p, t, k, karis(rgb(k), rgb(_k(p, 2)), .5), 450, 830, 1190)
    c, f, kc = _yer(p, t); th = karis(rgb("#8a5a34"), rgb(kc), .35); tk = karis(rgb(th), rgb(kc), .5)
    for x in (210, 1030):
        pg(f, [(x - 84, 1402), (x - 68, 1150), (x + 68, 1150), (x + 84, 1402)], th); [ln(f, [(x - 82 + (1402 - y) * .06, y), (x + 82 - (1402 - y) * .06, y)], tk, 5) for y in range(1180, 1400, 32)]; rc(f, x - 92, 1112, x + 92, 1152, tk); [rc(f, x + u, 1092, x + u + 26, 1116, tk) for u in (-92, -46, 0, 46, 66)]; rc(f, x - 15, 1200, x + 15, 1246, p[6]); rc(f, x - 24, 1330, x + 24, 1402, kc); kisi(f, x - 34, 1112, .52, kc, "sarik", "yer", "#c8202f"); kisi(f, x + 30, 1112, .52, kc, "sarik", "", "#35a3b0"); ln(f, [(x, 1112), (x, 1010)], kc, 5); pg(f, [(x, 1012), (x + 62, 1024), (x, 1044)], "#c8202f")
    [kisi(f, x, YER + 8, .95, kc, "sarik", "yer", r2, y) for x, r2, y in ((400, "#c8202f", 1), (490, "#35a3b0", 1), (760, "#c8202f", -1), (850, "#c98a2b", -1))]; rc(f, 540, 1340, 706, 1352, th); [ln(f, [(x, 1402), (x + 34, 1326)], th, 9) for x in (552, 660)]; [ln(f, [(x + 34, 1402), (x, 1326)], th, 9) for x in (552, 660)]
    return [Katman(bitir(_uludag(p, t)), 4), Katman(bitir(b), 8), Katman(bitir(c), 12)]
def _kapi(p, t):
    """Açık şehir kapısı: iki kule, kemer."""
    b, e = tuval(); k = _k(p, 1); kk = karis(rgb(k), rgb(_k(p, 2)), .45); ac = karis(rgb(k), rgb(p[2]), .22); rc(e, 0, 1345, AW, H, k); _surlar(e, 1360, k, p[6], adim=1000, kule=0, boy=170) if False else rc(e, 0, 1190, AW, 1402, k); [rc(e, x, 1168, x + 26, 1194, k) for x in range(0, AW, 46)]
    for x in (430, 810): rc(e, x - 72, 1080, x + 72, 1402, kk); [rc(e, x + u, 1056, x + u + 28, 1084, kk) for u in (-72, -22, 44)]; rc(e, x - 9, 1140, x + 9, 1184, p[6])
    rc(e, 500, 1120, 740, 1402, kk); [rc(e, x, 1098, x + 26, 1124, kk) for x in range(504, 730, 44)]; kemer(e, 620, 1170, 1402, 92, karis(rgb(p[6]), rgb(k), .25)); [ln(e, [(0, y), (358, y)], ac, 2) or ln(e, [(882, y), (AW, y)], ac, 2) for y in range(1230, 1390, 44)]
    kp = karis(rgb("#6b4524"), rgb(_k(p, 2)), .3); pg(e, [(528, 1402), (528, 1250), (492, 1236), (492, 1420)], kp); pg(e, [(712, 1402), (712, 1250), (748, 1236), (748, 1420)], kp); return b
def s_teslim(p, t):
    """Tekfur anahtarı Orhan Bey'e veriyor."""
    c, f, kc = _yer(p, t); kisi(f, 520, YER + 8, 1.4, kc, "sarik", "", "#c8202f"); kisi(f, 740, YER + 8, 1.34, kc, "kepi", "", "#7b4d92", -1); ln(f, [(552, 1186), (606, 1212)], kc, 14); ln(f, [(708, 1190), (650, 1214)], kc, 14); g = "#ffd166"; el(f, 622, 1206, 15, 15, g); el(f, 622, 1206, 7, 7, kc); rc(f, 634, 1202, 676, 1210, g); rc(f, 660, 1208, 666, 1222, g); rc(f, 670, 1208, 676, 1220, g)
    [kisi(f, x, YER + 8, z, kc, "sarik", "yer", r2) for x, z, r2 in ((390, 1.1, "#35a3b0"), (290, 1.06, "#c8202f"), (185, 1.1, "#c98a2b"))]; [kisi(f, x, YER + 8, 1.08, kc, "kepi", "", "#e0b040", -1) for x in (880, 985)]; ln(f, [(1080, 1402), (1080, 1030)], kc, 7); pg(f, [(1080, 1034), (1160, 1046), (1080, 1080)], "#7b4d92"); ln(f, [(235, 1402), (235, 1020)], kc, 7); pg(f, [(235, 1024), (345, 1036), (322, 1062), (345, 1088), (235, 1094)], "#c8202f")
    return [Katman(bitir(_uludag(p, t, 1010)), 4), Katman(bitir(_kapi(p, t)), 8), Katman(bitir(c), 12)]
def s_ahali(p, t):
    """Kapıdan eşyasıyla çıkanlar ve işine dönen halk; asker kenarda bekliyor."""
    c, f, kc = _yer(p, t); kagni(f, 860, YER + 4, .95, kc, "#a5672f", "#c8b48a"); kisi(f, 640, YER + 8, 1.12, kc, "kadin", "", "#b3262e"); kisi(f, 560, YER + 8, .72, kc, "cocuk", "", "#c98a2b"); kisi(f, 460, YER + 8, 1.12, kc, "kepi", "", "#7b4d92"); pg(f, [(424, 1240), (446, 1206), (420, 1186), (396, 1208), (398, 1240)], "#c8b48a")
    [kisi(f, x, YER + 8, 1.12, kc, "sarik", "yer", r2) for x, r2 in ((150, "#c8202f"), (255, "#35a3b0"))]
    return [Katman(bitir(_uludag(p, t, 1010)), 4), Katman(bitir(_kapi(p, t)), 8), Katman(bitir(c), 18, 2)]
def s_bursa(p, t):
    """Surların dışına büyüyen Bursa: Orhan Camii, han ve çarşı."""
    b, e = tuval(); k = _k(p, 1); kk = karis(rgb(k), rgb(_k(p, 2)), .45); rc(e, 0, 1345, AW, H, k); _hisar(e, p, t, k, kk, 60, 420, 1200)
    c, f, kc = _yer(p, t); ta = karis(rgb("#c9a26a"), rgb(kc), .38); tk = karis(rgb(ta), rgb(kc), .45); ks = karis(rgb("#9fb0ba"), rgb(kc), .3)
    rc(f, 470, 1250, 800, 1402, ta); [kubbe(f, x, 1252, z, ks, .8) for x, z in ((530, 50), (742, 50))]; rc(f, 566, 1206, 706, 1260, ta); kubbe(f, 636, 1208, 70, ks, .86); ln(f, [(636, 1148), (636, 1122)], tk, 5); [kemer(f, x, 1292, 1402, 27, kc) for x in (508, 572, 636, 700, 764)]; _kule(f, 828, 1402, 330, ta, 17)
    rc(f, 880, 1290, 1190, 1402, karis(rgb("#b5472f"), rgb(kc), .45)); [rc(f, x, 1290 - i % 2 * 0, x + 310, 1298, tk) for i, x in enumerate((880,))]; [kemer(f, x, 1318, 1402, 25, p[6] if i % 2 else kc) for i, x in enumerate((915, 975, 1035, 1095, 1155))]
    for x, r2 in ((250, "#b3262e"), (370, "#35a3b0")): [ln(f, [(x + u, 1402), (x + u, 1300)], kc, 6) for u in (-44, 44)]; pg(f, [(x - 58, 1306), (x - 40, 1270), (x + 40, 1270), (x + 58, 1306)], r2); rc(f, x - 44, 1358, x + 44, 1370, tk); [el(f, x + u, 1350, 10, 9, "#e0a63a") for u in (-28, -8, 12, 30)]
    [kisi(f, x, YER + 8, .86, kc, tp, "", r2, y) for x, tp, r2, y in ((310, "sarik", "#35a3b0", 1), (150, "kadin", "#c98a2b", 1), (440, "sarik", "#c8202f", 1), (860, "kadin", "#b3262e", -1))]
    return [Katman(bitir(_uludag(p, t)), 4), Katman(bitir(b), 8), Katman(bitir(c), 14)]
def s_gumuslu(p, t):
    """Gümüşlü Kümbet: gümüş gibi parlayan kubbeli yapı, başında oğlu."""
    b, e = tuval(); k = _k(p, 1); rc(e, 0, 1330, AW, H, k); [pg(e, [(x - 32, 1336), (x, 1336 - h), (x + 32, 1336)], karis(rgb(k), rgb(_k(p, 2)), .3)) for x, h in ((120, 200), (210, 240), (1030, 230), (1120, 190))]
    c, f, kc = _yer(p, t); ta = karis(rgb("#b99a6c"), rgb(kc), .4); tk = karis(rgb(ta), rgb(kc), .45); X = 660; rc(f, X - 170, 1230, X + 170, 1402, ta); rc(f, X - 182, 1218, X + 182, 1236, tk); rc(f, X - 118, 1176, X + 118, 1222, tk); kubbe(f, X, 1180, 116, "#c3ccd4", .92); el(f, X - 34, 1120, 20, 30, "#eef3f7"); ln(f, [(X, 1074), (X, 1042)], "#c3ccd4", 5); kemer(f, X, 1270, 1402, 46, tk); kemer(f, X, 1290, 1402, 32, p[6]); [(kemer(f, x, 1276, 1350, 20, p[6])) for x in (X - 112, X + 112)]
    [ln(f, [(X + 142 * math.cos(q), 1130 + 128 * math.sin(q)), (X + 180 * math.cos(q), 1130 + 160 * math.sin(q))], "#eef3f7", 4) for q in (-2.7, -2.3, -1.9, -1.24, -.84, -.44)]
    kisi(f, 350, YER + 8, 1.3, kc, "sarik", None, "#c8202f"); [kisi(f, x, YER + 8, 1.06, kc, "sarik", None, r2) for x, r2 in ((235, "#35a3b0"), (150, "#c98a2b"))]
    return [Katman(bitir(_uludag(p, t)), 4), Katman(bitir(b), 8), Katman(bitir(c), 14)]
OSMANLI2 = 1                                                                 # Osmanlı'nın dönüm noktaları, 2-9. bölümler
def _sudenis(p, t, y=1250):
    a, d = tuval(); tepe(d, y - 60, 80, _k(p, 0), t); rc(d, 0, y, AW, H, _k(p, 0)); return a
def _bulut(d, x, y, z, c): [el(d, x + u * z, y + v * z, r * z, r * z * .62, c) for u, v, r in ((-60, 6, 52), (0, -12, 70), (64, 4, 54))]
def top(d, x, y, z, c, ates=None):
    """Tekerlekli top, sağa bakar; y = zemin."""
    q = lambda *a: [(x + z * u, y + z * v) for u, v in a]; tn = karis(rgb("#b9793f"), rgb(c), .35)
    ln(d, q((-104, -8), (6, -58)), tn, 16 * z); pg(d, q((-52, -84), (-46, -52), (104, -82), (100, -110)), "#5d656e"); pg(d, q((92, -116), (96, -78), (110, -82), (106, -118)), "#8d959c"); teker(d, x, y - 40 * z, 40 * z, tn, c)
    if ates: [pg(d, [(x + z * (108 + r * .7) + r * z * (1 if i % 2 else .55) * math.cos(i * .449), y - z * 100 + r * z * (1 if i % 2 else .55) * math.sin(i * .449)) for i in range(14)], cc) for r, cc in ((62, "#e2571f"), (40, "#ffc247"), (20, "#fff3c4"))]; [el(d, x + z * (170 + i * 34), y - z * (128 + i * 16), z * (30 + i * 8), z * (22 + i * 6), karis(rgb(c), rgb(p_duman), .5)) for i in range(3)]
p_duman = "#b8a99a"
def ucgen_kule(d, x, y, w, h, c, k): rc(d, x - w, y - h, x + w, y, c); pg(d, [(x - w * 1.25, y - h), (x, y - h - w * 2.6), (x + w * 1.25, y - h)], k)
def camii(d, x, y, z, c, isik, mn=2, h=330):
    """YER ölçeğinde kubbeli Osmanlı camii."""
    [minare(d, x + s2 * u * z, y, h * z * (1 if u > 200 else .86), c, 17 * z) for u in ((232, 178) if mn == 4 else (212,)) for s2 in (-1, 1)]
    rc(d, x - 176*z, y - 96*z, x + 176*z, y, c); rc(d, x - 116*z, y - 148*z, x + 116*z, y - 90*z, c); [kubbe(d, x + u*z, y - 146*z, 44*z, c) for u in (-92, 92)]; [kubbe(d, x + u*z, y - 95*z, 29*z, c) for u in (-146, 146)]; rc(d, x - 92*z, y - 176*z, x + 92*z, y - 140*z, c); kubbe(d, x, y - 172*z, 94*z, c)
    [rc(d, x + (u - 4)*z, y - 168*z, x + (u + 4)*z, y - 148*z, isik) for u in range(-72, 73, 24)]; [kemer(d, x + u*z, y - 74*z, y - 34*z, 9*z, isik) for u in range(-140, 141, 40)]
def taht(d, x, y, z, c, bos=True):
    q = lambda *a: [(x + z * u, y + z * v) for u, v in a]; al = "#d9a43a"
    pg(d, q((-150,0),(-150,-30),(150,-30),(150,0)), "#7c1f27"); pg(d, q((-108,-30),(-108,-56),(108,-56),(108,-30)), "#9a2a33"); pg(d, q((-78,-56),(-78,-236),(0,-286),(78,-236),(78,-56)), al); pg(d, q((-62,-56),(-62,-226),(0,-264),(62,-226),(62,-56)), "#7c1f27"); [pg(d, q((s2*62-9,-56),(s2*62-9,-136),(s2*62+9,-136),(s2*62+9,-56)), al) for s2 in (-1, 1)]; pg(d, q((-54,-56),(-54,-92),(54,-92),(54,-56)), "#b5472f"); el(d, *q((0, -292))[0], 9*z, 9*z, al)
def s_cimpe(p, t):
    """Boğaz kıyısında küçük kale, üstünde kırmızı sancak."""
    b, e = tuval(); su(e, 1250, rgb(_k(p, 1)), rgb(p[2]), t); kk = karis(rgb(_k(p, 1)), rgb(_k(p, 2)), .6); [gemi(e, x, 1296, z, kk, "#ead9b5") for x, z in ((180, .46), (370, .42))]
    c, f, kc = _yer(p, t); k = karis(rgb(_k(p, 1)), rgb(kc), .45); ac = karis(rgb(k), rgb(p[2]), .2); pg(f, [(520, 1402), (590, 1330), (1120, 1320), (AW, 1360), (AW, 1402)], k); _surlar(f, 1336, k, p[6], 620, 1100, 190, 92, 86); rc(f, 800, 1120, 910, 1336, k); [rc(f, x, 1100, x + 26, 1124, k) for x in (800, 842, 884)]; rc(f, 846, 1170, 864, 1206, p[6]); ln(f, [(855, 1100), (855, 1000)], kc, 6); pg(f, [(855, 1004), (965, 1016), (940, 1040), (965, 1064), (855, 1070)], "#c8202f"); [ln(f, [(624, y), (1096, y)], ac, 2) for y in (1280, 1310)]
    [kisi(f, x, YER + 8, z, kc, "sarik", "yer", r2) for x, z, r2 in ((330, 1.22, "#c8202f"), (220, 1.08, "#35a3b0"), (440, 1.08, "#c98a2b"))]
    return [Katman(bitir(_sudenis(p, t)), 4), Katman(bitir(b), 8, 3), Katman(bitir(c), 14)]
def s_deprem(p, t):
    """Yıkılan surlar: çatlaklar, düşen taşlar, toz."""
    b, e = tuval(); k = _k(p, 1); rc(e, 0, 1340, AW, H, k); kk = karis(rgb(k), rgb(_k(p, 2)), .5); [(rc(e, x, 1240 - j, x + 74, 1345, kk), pg(e, [(x - 8, 1240 - j), (x + 40, 1202 - j), (x + 82, 1244 - j)], kk)) for x, j in ((60, 0), (170, 26), (900, 10), (1040, 30))]
    c, f, kc = _yer(p, t); m = karis(rgb(k), rgb(kc), .55); r = random.Random(t); pg(f, [(180, 1402), (180, 1160), (330, 1160), (352, 1210), (396, 1200), (420, 1290), (470, 1300), (500, 1402)], m); [rc(f, x, 1138, x + 30, 1164, m) for x in (180, 230, 282)]
    pg(f, [(720, 1402), (742, 1320), (790, 1310), (806, 1220), (850, 1214), (872, 1130), (1060, 1130), (1060, 1402)], m); [rc(f, x, 1108, x + 30, 1134, m) for x in (880, 940, 1004)]; pg(f, [(560, 1300), (610, 1108), (706, 1132), (668, 1322)], m); [ln(f, [(x, y), (x + 20, y + 50), (x - 6, y + 96), (x + 24, y + 160)], _k(p, 2), 7) for x, y in ((250, 1166), (960, 1140), (1010, 1200))]
    [pg(f, [(x, y), (x + z, y - z * .5), (x + z * 1.5, y + z * .4), (x + z * .6, y + z)], m) for x, y, z in [(r.uniform(420, 820), r.uniform(1070, 1380), r.uniform(14, 34)) for _ in range(26)]]; ln(f, [(430, 1402), (520, 1440), (600, 1404), (700, 1446), (800, 1402)], "#000000", 9)
    sm = duman(520, 1180, 24, karis(rgb(_k(p, 2)), rgb(p[2]), .45), t); s3 = duman(760, 1200, 22, karis(rgb(_k(p, 2)), rgb(p[2]), .35), t + 1)
    return [Katman(bitir(_uzak(p, t)), 5), Katman(bitir(b), 9), Katman(sm, 14), Katman(s3, -12), Katman(bitir(c), 14, 4)]
def s_gelibolu(p, t):
    """Surları onaranlar ve şehre yerleşen Türkmenler."""
    b, e = tuval(); su(e, 1240, rgb(karis(rgb(_k(p, 1)), rgb(p[1]), .3)), rgb(p[2]), t); c, f, kc = _yer(p, t); m = karis(rgb(_k(p, 1)), rgb(kc), .35); rc(f, 620, 1170, AW, 1402, m); [rc(f, x, 1148, x + 30, 1174, m) for x in range(790, AW, 54)]; pg(f, [(560, 1402), (584, 1300), (620, 1290), (620, 1402)], m); ac = karis(rgb(m), rgb(p[2]), .22); [ln(f, [(624, y), (AW, y)], ac, 2) for y in range(1210, 1400, 38)]
    [ln(f, [(x, 1402), (x, 1090)], kc, 8) for x in (640, 780)]; [ln(f, [(620, y), (800, y)], kc, 8) for y in (1110, 1230)]; [kisi(f, x, y, .72, kc, "sarik", "", r2) for x, y, r2 in ((676, 1228, "#35a3b0"), (748, 1228, "#c98a2b"))]; rc(f, 700, 1084, 750, 1108, ac)
    kagni(f, 380, YER + 4, .9, kc, "#a5672f", "#c8b48a"); kisi(f, 180, YER + 8, 1.12, kc, "kadin", "", "#b3262e"); kisi(f, 110, YER + 8, .74, kc, "cocuk", "", "#c98a2b"); kisi(f, 940, YER + 8, 1.2, kc, "sarik", "yer", "#c8202f", -1)
    return [Katman(bitir(_sudenis(p, t, 1240)), 4), Katman(bitir(b), 7), Katman(bitir(c), 15)]
def s_yildirim(p, t):
    """Şimşekler altında dörtnala atlı."""
    a, d = tuval(); r = random.Random(t); bl = karis(rgb(p[1]), rgb(p[2]), .16); [_bulut(d, x, y, z, bl) for x, y, z in ((180, 1050, 1.5), (520, 1030, 1.7), (860, 1046, 1.6), (1120, 1034, 1.4))]
    for x in (300, 930): pts = [(x, 1070), (x - 34, 1140), (x + 8, 1142), (x - 40, 1250)]; ln(d, pts, "#ffe49a", 15); ln(d, pts, "#fffdf0", 6)
    tepe(d, 1250, 60, _k(p, 0), t); rc(d, 0, 1290, AW, H, _k(p, 0)); b, e = tuval(); k = _k(p, 1); rc(e, 0, 1330, AW, H, k); [atli(e, x, 1296, .56, k, True, False, "#c8202f") for x in (90, 260, 430, 950, 1120)]
    c, f, kc = _yer(p, t); atli(f, 640, 1360, 1.75, kc, True, False, "#c8202f")
    return [Katman(bitir(a), 4), Katman(bitir(b), 20, 2), Katman(bitir(c), 40, 6)]
def s_istanbulsur(p, t):
    """Kara surları ve ablukadaki ordu; arkada büyük kubbe."""
    a, d = tuval(); k0 = karis(rgb(_k(p, 0)), rgb(_k(p, 1)), .3); rc(d, 0, 1200, AW, H, k0); rc(d, 470, 1110, 770, 1210, k0); kubbe(d, 620, 1114, 122, k0, .7); [kubbe(d, x, 1150, 54, k0, .7) for x in (470, 770, 180, 1040)]; ln(d, [(620, 1026), (620, 996)], k0, 5); ln(d, [(608, 1006), (632, 1006)], k0, 5)
    b, e = tuval(); k = _k(p, 1); _surlar(e, 1345, k, p[6], adim=206, kule=104, boy=120); rc(e, 0, 1343, AW, H, k); c, f, kc = _yer(p, t); [cadir(f, x, YER + 6, z, kc, p[6]) for x, z in ((190, .72), (1060, .76))]; [kisi(f, x, YER + 8, z, kc, "sarik", "yer", r2, y) for x, z, r2, y in ((420, 1.12, "#c8202f", 1), (520, 1.05, "#35a3b0", 1), (790, 1.12, "#c8202f", -1), (890, 1.05, "#c98a2b", -1))]; ln(f, [(610, 1402), (610, 1130)], kc, 7); pg(f, [(610, 1134), (720, 1146), (696, 1170), (720, 1194), (610, 1200)], "#c8202f")
    return [Katman(bitir(a), 4), Katman(bitir(b), 9), Katman(bitir(c), 14)]
def s_esaret(p, t):
    """Nöbetçiler arasında esir sultan, arkada otağ."""
    b, e, k = _orta(p, t); [cadir(e, x, 1306, z, k, p[6]) for x, z in ((170, .8), (400, .9), (850, .9), (1080, .8))]; c, f, kc = _yer(p, t); kisi(f, 620, YER + 8, 1.36, kc, "sarik", "", "#c8202f"); ln(f, [(576, 1250), (664, 1250)], "#aab4bd", 9)
    for x, y in ((400, 1), (840, -1), (270, 1), (970, -1)): kisi(f, x, YER + 8, 1.16, kc, "kalpak", "", "#e0b040", y); ln(f, [(x + y * 48, YER + 8), (x + y * 48, 1080)], kc, 7); pg(f, [(x + y * 48 - 11, 1084), (x + y * 48, 1040), (x + y * 48 + 11, 1084)], "#c9ced3")
    return [Katman(bitir(_uzak(p, t)), 4), Katman(bitir(b), 9), Katman(bitir(c), 12)]
def s_bostaht(p, t):
    """Boş taht, solmuş ışık."""
    b, e, kk = _oda(p, t); [kemer(e, x, 1070, 1402, 110, kk) for x in (180, 1060)]; kemer(e, 620, 1034, 1402, 170, karis(rgb(kk), rgb(p[6]), .2)); [rc(e, x - 16, 1060, x + 16, 1402, karis(rgb(kk), rgb(p[2]), .16)) for x in (360, 880)]
    c, f, kc = _yer(p, t); taht(f, 620, YER + 6, 1.12, kc); [(rc(f, x - 6, 1270, x + 6, 1402, kc), el(f, x, 1238, 36, 36, karis(rgb(_k(p, 1)), rgb(p[6]), .3)), pg(f, [(x, 1200), (x + 14, 1240), (x, 1262), (x - 14, 1240)], p[6])) for x in (260, 980)]
    return [Katman(bitir(b), 5), Katman(bitir(c), 9)]
def s_sehzadeler(p, t):
    """Ayrı sancaklar altında dört şehzade."""
    b, e, k = _orta(p, t); [cadir(e, x, 1306, .8, k, p[6]) for x in (190, 480, 760, 1050)]; c, f, kc = _yer(p, t)
    for x, r2, y in ((200, "#35a3b0", 1), (480, "#c98a2b", 1), (760, "#c8202f", -1), (1040, "#6f8f3a", -1)): kisi(f, x, YER + 8, 1.28, kc, "sarik", "", r2, y); ln(f, [(x - y * 62, 1402), (x - y * 62, 1040)], kc, 7); pg(f, [(x - y * 62, 1044), (x - y * 62 + 104, 1056), (x - y * 62 + 82, 1080), (x - y * 62 + 104, 1104), (x - y * 62, 1110)], r2)
    return [Katman(bitir(_uzak(p, t)), 4), Katman(bitir(b), 9), Katman(bitir(c), 11)]
def s_amasya(p, t):
    """Yeşilırmak kıyısında Amasya: sarp kaya, kale, yalı evleri."""
    b, e = tuval(); k = _k(p, 1); kk = karis(rgb(k), rgb(_k(p, 2)), .45); pg(e, [(120, 1340), (240, 1200), (330, 1110), (420, 1070), (820, 1066), (900, 1120), (1000, 1230), (1130, 1340)], k); _surlar(e, 1084, kk, p[6], 430, 810, 120, 58, 48); [kemer(e, x, 1200, 1262, 20, kk) for x in (520, 590, 660)]
    ev = karis(rgb("#e9dcc0"), rgb(k), .3)
    for i, x in enumerate(range(150, 1090, 118)): rc(e, x, 1250 + i % 2 * 10, x + 98, 1345, ev); pg(e, [(x - 10, 1252 + i % 2 * 10), (x + 49, 1218 + i % 2 * 10), (x + 108, 1252 + i % 2 * 10)], "#8a3f2a"); [rc(e, x + u, 1272 + i % 2 * 10, x + u + 16, 1300 + i % 2 * 10, kk) for u in (16, 42, 68)]
    su(e, 1342, rgb(karis(rgb(k), rgb(p[1]), .4)), rgb(p[2]), t); c, f, kc = _yer(p, t); [atli(f, x, 1364, z, kc, i != 1, False, "#c8202f") for i, (x, z) in enumerate(((180, 1.0), (560, 1.16), (930, 1.0)))]
    return [Katman(bitir(_uzak(p, t, 1100)), 4), Katman(bitir(b), 8), Katman(bitir(c), 24, 3)]
def s_yesilturbe(p, t):
    """Bursa'da turkuaz çinili sekizgen türbe."""
    b, e = tuval(); k = _k(p, 1); rc(e, 0, 1330, AW, H, k); [pg(e, [(x - 32, 1336), (x, 1336 - h), (x + 32, 1336)], karis(rgb(k), rgb(_k(p, 2)), .3)) for x, h in ((110, 220), (210, 260), (1030, 250), (1130, 210))]
    c, f, kc = _yer(p, t); tq, tk = karis(rgb("#2f9fa8"), rgb(kc), .12), karis(rgb("#2f9fa8"), rgb(kc), .42); X = 620; pg(f, [(X - 160, 1402), (X - 160, 1190), (X - 90, 1176), (X - 90, 1402)], tk); pg(f, [(X + 160, 1402), (X + 160, 1190), (X + 90, 1176), (X + 90, 1402)], tk); rc(f, X - 90, 1176, X + 90, 1402, tq); pg(f, [(X - 170, 1192), (X - 92, 1168), (X + 92, 1168), (X + 170, 1192), (X + 170, 1180), (X + 92, 1156), (X - 92, 1156), (X - 170, 1180)], "#e9dcc0"); rc(f, X - 104, 1112, X + 104, 1160, tk); kubbe(f, X, 1116, 100, "#8f9ba4", .92)
    kemer(f, X, 1226, 1402, 58, "#e9dcc0"); kemer(f, X, 1246, 1402, 42, kc); [kemer(f, X + s2 * 126, 1232, 1310, 18, p[6]) for s2 in (-1, 1)]; [rc(f, X - 86 + i * 24, 1186, X - 74 + i * 24, 1198, "#e0a63a") for i in range(8)]; [kisi(f, x, YER + 8, 1.0, kc, "sarik", None, r2, y) for x, r2, y in ((330, "#c8202f", 1), (930, "#35a3b0", -1))]
    return [Katman(bitir(_uludag(p, t)), 4), Katman(bitir(b), 8), Katman(bitir(c), 13)]
def s_istanbul(p, t):
    """Boğaz'dan İstanbul silueti, kadırgalar."""
    b, e = tuval(); k = _k(p, 1); pg(e, [(0, 1300), (0, 1230), (200, 1200), (430, 1180), (760, 1176), (1010, 1204), (AW, 1240), (AW, 1300)], k); r = random.Random(t); kk = karis(rgb(k), rgb(_k(p, 2)), .4); [(rc(e, x, 1236 + r.uniform(-8, 12), x + 44, 1300, kk), rc(e, x + 14, 1254, x + 24, 1268, p[6])) for x in range(20, AW, 66)]; camii(e, 380, 1206, .66, kk, p[6], 4); camii(e, 850, 1206, .56, kk, p[6]); su(e, 1298, rgb(k), rgb(p[2]), t)
    c, f = tuval(); [gemi(f, x, 1366, z, _k(p, 2), "#ead9b5") for x, z in ((250, .8), (900, .92))]; return [Katman(bitir(_sudenis(p, t)), 3), Katman(bitir(b), 7), Katman(bitir(c), 16, 6), Katman(bitir(_deniz(p, t)), 22, 5)]
def s_bossehir(p, t):
    """Yarı yıkık, boş sokaklar."""
    b, e, k = _orta(p, t); kk = karis(rgb(k), rgb(_k(p, 0)), .4); [rc(e, x, 1150, x + 26, 1310, kk) for x in (300, 380, 460)]; rc(e, 288, 1134, 400, 1152, kk); rc(e, 700, 1130, 960, 1310, kk); kubbe(e, 830, 1134, 92, kk, .7); pg(e, [(870, 1064), (906, 1130), (850, 1104)], _k(p, 0))
    c, f, kc = _yer(p, t); m = karis(rgb(k), rgb(kc), .55)
    for x, w, h, j in ((90, 170, 190, 1), (330, 150, 130, 0), (760, 160, 150, 1), (970, 190, 200, 0)): pg(f, [(x, 1402), (x, 1402 - h), (x + w * .3, 1402 - h - 30), (x + w * .42, 1402 - h + 34), (x + w * .7, 1402 - h + 6), (x + w, 1402 - h * .62), (x + w, 1402)], m); [rc(f, x + u * w, 1402 - h * .6, x + u * w + 28, 1402 - h * .3, _k(p, 2)) for u in (.16, .56)]
    kisi(f, 610, YER + 8, 1.08, kc, "kadin", None, "#8a8f96"); r = random.Random(t); [pg(f, [(x, 1402), (x + 12, 1384), (x + 30, 1388), (x + 36, 1402)], m) for x in (270, 300, 500, 540, 700, 930)]
    return [Katman(bitir(_uzak(p, t)), 4), Katman(bitir(b), 8), Katman(bitir(c), 14)]
def s_iskan(p, t):
    """Yeni evler, gelen aileler ve yük arabası."""
    b, e, k = _orta(p, t); camii(e, 640, 1306, .62, k, p[6]); c, f, kc = _yer(p, t); du = karis(rgb("#d9c08f"), rgb(kc), .35); ct = karis(rgb("#a3452d"), rgb(kc), .2)
    for x, w, h in ((90, 180, 200), (290, 150, 160), (900, 170, 190), (1080, 160, 160)): rc(f, x, 1402 - h, x + w, 1402, du); rc(f, x - 14, 1402 - h, x + w + 14, 1402 - h * .5, karis(rgb(du), rgb(p[2]), .16)); pg(f, [(x - 28, 1404 - h), (x + w / 2, 1344 - h), (x + w + 28, 1404 - h)], ct); [rc(f, x + u * w - 11, 1402 - h * .86, x + u * w + 11, 1402 - h * .62, p[6]) for u in (.2, .5, .8)]; rc(f, x + w * .38, 1402 - h * .34, x + w * .62, 1402, kc)
    kagni(f, 700, YER + 4, .82, kc, "#a5672f", "#c8b48a"); kisi(f, 530, YER + 8, 1.02, kc, "kadin", "", "#b3262e"); kisi(f, 470, YER + 8, .68, kc, "cocuk", "", "#c98a2b"); kisi(f, 585, YER + 8, 1.06, kc, "sarik", "", "#35a3b0")
    return [Katman(bitir(_uzak(p, t)), 4), Katman(bitir(b), 8), Katman(bitir(c), 14)]
def s_patrik(p, t):
    """Sultan, patriğe asasını veriyor."""
    b, e, kk = _oda(p, t); [kemer(e, x, 1064, 1402, 120, kk) for x in (190, 620, 1050)]; kemer(e, 620, 1086, 1402, 100, karis(rgb(kk), rgb(p[6]), .28)); c, f, kc = _yer(p, t); kisi(f, 480, YER + 8, 1.42, kc, "sarik", "", "#c8202f"); q = 760
    pg(f, [(q - 46, 1402), (q - 40, 1180), (q - 20, 1152), (q + 20, 1152), (q + 40, 1180), (q + 46, 1402)], kc); el(f, q - 4, 1130, 19, 23, "#e2bf9c"); pg(f, [(q - 22, 1136), (q + 12, 1136), (q + 2, 1196), (q - 10, 1206), (q - 18, 1190)], "#c9ced3"); pg(f, [(q - 24, 1120), (q - 22, 1072), (q + 22, 1072), (q + 24, 1120)], "#1b1b26"); rc(f, q - 28, 1064, q + 28, 1076, "#1b1b26"); rc(f, q - 4, 1218, q + 4, 1262, "#e0b040"); rc(f, q - 16, 1230, q + 16, 1238, "#e0b040")
    ln(f, [(514, 1186), (612, 1212)], kc, 15); ln(f, [(728, 1190), (640, 1214)], kc, 14); ln(f, [(626, 1400), (626, 1096)], "#d9a43a", 9); el(f, 626, 1090, 15, 15, "#d9a43a"); [kisi(f, x, YER + 8, 1.12, kc, "sarik", "", r2) for x, r2 in ((350, "#35a3b0"), (240, "#c98a2b"))]; [kisi(f, x, YER + 8, 1.1, kc, "kepi", "", "#1b1b26", -1) for x in (900, 1010)]
    return [Katman(bitir(b), 5), Katman(bitir(c), 10)]
def s_topkapi(p, t):
    """Yeni saray kapısı: iki sivri külahlı kule, kubbeler, bahçe."""
    b, e, k = _orta(p, t); kk = karis(rgb(k), rgb(_k(p, 2)), .3); [kubbe(e, x, 1222, 44, kk, .8) for x in range(160, 1120, 92)]; rc(e, 110, 1220, 1130, 1320, kk); ucgen_kule(e, 860, 1222, 34, 120, kk, kk); c, f, kc = _yer(p, t); ta = karis(rgb("#cdb389"), rgb(kc), .35); tk = karis(rgb(ta), rgb(kc), .45); rc(f, 160, 1300, 1080, 1402, ta); [rc(f, x, 1282, x + 24, 1304, ta) for x in range(160, 1070, 46)]; rc(f, 470, 1190, 770, 1402, ta); [rc(f, x, 1168, x + 26, 1194, ta) for x in range(470, 760, 46)]
    [ucgen_kule(f, x, 1402, 44, 250, ta, "#5d6f7a") for x in (470, 770)]; kemer(f, 620, 1250, 1402, 58, tk); kemer(f, 620, 1270, 1402, 44, kc); [kemer(f, x, 1200, 1244, 12, p[6]) for x in (470, 770)]
    for x, h in ((230, 230), (330, 190), (910, 190), (1010, 230)): pg(f, [(x - 30, 1390), (x, 1400 - h), (x + 30, 1390)], karis(rgb("#2f5a45"), rgb(kc), .35))
    [kisi(f, x, YER + 8, .92, kc, "sarik", "yer", "#c8202f", y) for x, y in ((540, 1), (700, -1))]; return [Katman(bitir(_uzak(p, t)), 4), Katman(bitir(b), 8), Katman(bitir(c), 13)]
def s_ressam(p, t):
    """Ressam sultanın resmini yapıyor (temsilî, yüzsüz tuval)."""
    b, e, kk = _oda(p, t); [kemer(e, x, 1064, 1402, 120, kk) for x in (190, 1050)]; kemer(e, 870, 1060, 1402, 128, karis(rgb(kk), rgb(p[6]), .28)); c, f, kc = _yer(p, t); ah = karis(rgb("#8a5a34"), rgb(kc), .2); [ln(f, [(x, 1402), (x2, 1060)], ah, 10) for x, x2 in ((420, 478), (600, 520))]; ln(f, [(410, 1318), (600, 1318)], ah, 12); rc(f, 414, 1096, 588, 1312, ah); rc(f, 426, 1108, 576, 1300, "#e9dcc0"); pg(f, [(452, 1300), (462, 1232), (540, 1232), (552, 1300)], "#7c1f27"); el(f, 500, 1200, 20, 24, "#d9b48f"); el(f, 500, 1172, 38, 19, "#f7f1e2"); pg(f, [(490, 1156), (494, 1140), (508, 1140), (512, 1156)], "#c8202f")
    kisi(f, 300, YER + 8, 1.34, kc, "kepi", "", "#7c1f27"); ln(f, [(332, 1190), (396, 1216)], kc, 14); ln(f, [(390, 1216), (440, 1196)], "#d9a43a", 5); el(f, 266, 1258, 30, 20, ah); [el(f, 252 + i * 12, 1254 + i % 2 * 7, 4, 4, cc) for i, cc in enumerate(("#c8202f", "#35a3b0", "#ffd166"))]
    taht(f, 870, YER + 6, .92, kc); pg(f, [(814, 1346), (824, 1270), (840, 1226), (900, 1226), (916, 1270), (926, 1346)], kc); el(f, 868, 1204, 18, 21, "#e2bf9c"); el(f, 870, 1184, 31, 16, "#f0e6d0"); pg(f, [(856, 1174), (860, 1154), (882, 1154), (886, 1174)], "#c8202f")
    return [Katman(bitir(b), 5), Katman(bitir(c), 9)]
def s_topcu(p, t):
    """Ateş eden toplar ve tüfekli yeniçeriler."""
    b, e, k = _orta(p, t); r = random.Random(t); [(el(e, x, 1268, 10, 12, k), el(e, x, 1302, 16, 28, k), ln(e, [(x + 12, 1296), (x + 14, 1196)], k, 4)) for x in range(20, 420, 40)]; c, f, kc = _yer(p, t); top(f, 330, YER + 8, 1.12, kc, True); top(f, 730, YER + 8, 1.2, kc, True); [kisi(f, x, YER + 8, 1.08, kc, "sarik", "nisan" if i % 2 else "omuz", "#f0e6d0") for i, x in enumerate((140, 560, 960, 1060))]
    ln(f, [(210, 1402), (210, 1050)], kc, 7); pg(f, [(210, 1054), (320, 1066), (296, 1090), (320, 1114), (210, 1120)], "#c8202f"); return [Katman(bitir(_uzak(p, t)), 4), Katman(duman(900, 1180, 22, karis(rgb(_k(p, 2)), rgb(p[2]), .3), t), 14), Katman(bitir(b), 9), Katman(bitir(c), 12, 2)]
def s_colgecis(p, t):
    """Sina Çölü'nü geçen ordu: develer, top, sancak."""
    b, e = tuval(); k = karis(rgb(_k(p, 1)), rgb(_k(p, 2)), .3); tepe(e, 1290, 26, _k(p, 1), t + 1); rc(e, 0, 1320, AW, H, _k(p, 1)); [deve(e, x, 1312, .46, k, karis(rgb(k), rgb(p[6]), .3)) for x in range(60, AW, 180)]
    c, f, kc = _yer(p, t); deve(f, 230, YER + 8, 1.1, kc, "#c8202f"); top(f, 590, YER + 8, 1.0, kc); ln(f, [(690, 1320), (800, 1270)], kc, 5); deve(f, 900, YER + 8, 1.1, kc, "#c98a2b"); kisi(f, 440, YER + 8, 1.1, kc, "sarik", "", "#c8202f"); ln(f, [(420, 1402), (420, 1040)], kc, 7); pg(f, [(420, 1044), (530, 1056), (506, 1080), (530, 1104), (420, 1110)], "#c8202f"); return [Katman(bitir(_kum(p, t)), 5), Katman(bitir(b), 16, 2), Katman(bitir(c), 28, 3)]
def s_kahire(p, t):
    """Kahire: kale, Memlük minareleri, uzakta piramitler ve Nil."""
    a = _kum(p, t, 1); d = ImageDraw.Draw(a); k0 = karis(rgb(_k(p, 0)), rgb(_k(p, 1)), .35); [pg(d, [(x - w, 1260), (x, 1260 - w * 1.05), (x + w, 1260)], k0) for x, w in ((200, 150), (400, 110), (90, 80))]; rc(d, 0, 1256, AW, H, _k(p, 0))
    b, e = tuval(); k = _k(p, 1); kk = karis(rgb(k), rgb(_k(p, 2)), .4); _surlar(e, 1320, k, p[6], 520, AW, 200, 96, 90)
    for x, h in ((620, 330), (820, 380), (1040, 340)): rc(e, x - 20, 1320 - h * .5, x + 20, 1320, kk); rc(e, x - 28, 1310 - h * .5, x + 28, 1322 - h * .5, kk); rc(e, x - 14, 1320 - h * .76, x + 14, 1320 - h * .5, kk); rc(e, x - 21, 1312 - h * .76, x + 21, 1322 - h * .76, kk); el(e, x, 1300 - h * .78, 14, 21, kk)
    [kubbe(e, x, 1246, 52, kk, 1.15) for x in (720, 930)]; su(e, 1318, rgb(karis(rgb(k), rgb(p[1]), .4)), rgb(p[2]), t); c, f, kc = _yer(p, t); [atli(f, x, 1364, z, kc, i != 1, i == 1, "#c8202f") for i, (x, z) in enumerate(((150, 1.12), (480, 1.24), (830, 1.12)))]
    return [Katman(bitir(a), 4), Katman(bitir(b), 9), Katman(bitir(c), 24, 3)]
def s_suleymaniye(p, t):
    b, e, k = _orta(p, t, 1300); camii(e, 620, 1330, 1.08, k, p[6], 4, 225); c, f, kc = _yer(p, t); [kisi(f, x, YER + 8, z, kc, tp, None, r2, y) for x, z, tp, r2, y in ((180, 1.0, "sarik", "#c8202f", 1), (280, .96, "kadin", "#c98a2b", 1), (960, 1.0, "sarik", "#35a3b0", -1), (1060, .94, "sarik", "#c98a2b", -1))]; return [Katman(bitir(_uzak(p, t)), 4), Katman(bitir(b), 9), Katman(bitir(c), 15)]
def s_kaletop(p, t):
    """Kaleye ateş eden toplar."""
    b, e = tuval(); k = _k(p, 1); kk = karis(rgb(k), rgb(_k(p, 2)), .35); rc(e, 0, 1340, AW, H, k); pg(e, [(560, 1345), (650, 1240), (1130, 1230), (AW, 1300), (AW, 1345)], k); _surlar(e, 1270, kk, p[6], 670, 1160, 160, 82, 90); [ucgen_kule(e, x, 1180, 26, 60, kk, kk) for x in (760, 1010)]
    c, f, kc = _yer(p, t); top(f, 240, YER + 8, 1.2, kc, True); top(f, 610, YER + 8, 1.0, kc, True); [kisi(f, x, YER + 8, 1.08, kc, "sarik", "", r2) for x, r2 in ((110, "#c8202f"), (430, "#35a3b0"))]; [kisi(f, x, YER + 8, 1.0, kc, "sarik", "yer", "#f0e6d0") for x in (850, 940, 1030)]; return [Katman(bitir(_uzak(p, t)), 4), Katman(bitir(b), 9), Katman(duman(900, 1130, 18, karis(rgb(_k(p, 2)), rgb(p[2]), .3), t), 10), Katman(bitir(c), 13)]
def s_viyana(p, t):
    """Viyana: yıldız surlar, katedral kulesi; önde Osmanlı ordugâhı."""
    b, e = tuval(); k = _k(p, 1); kk = karis(rgb(k), rgb(_k(p, 2)), .38); rc(e, 0, 1330, AW, H, k); r = random.Random(t)
    for x in range(330, 940, 62): h = r.uniform(70, 110); rc(e, x, 1290 - h, x + 52, 1300, kk); pg(e, [(x - 5, 1290 - h), (x + 26, 1290 - h - 46), (x + 57, 1290 - h)], kk); rc(e, x + 20, 1306 - h, x + 30, 1322 - h, p[6])
    rc(e, 560, 1130, 690, 1300, kk); pg(e, [(550, 1132), (625, 1076), (700, 1132)], kk); rc(e, 690, 1100, 734, 1300, kk); pg(e, [(684, 1102), (712, 1000), (740, 1102)], kk); [ucgen_kule(e, x, 1300, 18, 130, kk, kk) for x in (400, 880)]; pg(e, [(230, 1345), (300, 1270), (420, 1290), (500, 1262), (620, 1290), (740, 1262), (830, 1290), (960, 1266), (1030, 1345)], karis(rgb(k), rgb(p[2]), .14))
    c, f, kc = _yer(p, t); [(cadir(f, x, YER + 6, z, kc, p[6]), ln(f, [(x, 1402 - 158 * z), (x, 1372 - 158 * z)], kc, 4)) for x, z in ((150, .92), (360, .7), (900, .72), (1100, .92))]; [kisi(f, x, YER + 8, 1.05, kc, "sarik", "yer", r2, y) for x, r2, y in ((530, "#c8202f", 1), (770, "#f0e6d0", -1))]; ln(f, [(615, 1402), (615, 1130)], kc, 7); pg(f, [(615, 1134), (725, 1146), (700, 1170), (725, 1194), (615, 1200)], "#c8202f"); return [Katman(bitir(_uzak(p, t)), 4), Katman(bitir(b), 8), Katman(bitir(c), 13)]
def s_husar(p, t):
    """Tepeden inen kanatlı Leh süvarileri."""
    a = _uzak(p, t, 1080, 120); b, e = tuval(); k = _k(p, 1); pg(e, [(0, 1402), (0, 1330), (400, 1260), (820, 1130), (AW, 1080), (AW, 1402)], k); kk = karis(rgb(k), rgb(_k(p, 2)), .6); g = Image.new("RGBA", b.size, (0,)*4); h = ImageDraw.Draw(g); [atli(h, AW - x, y, .56, kk, True, False, "#e9e1cc") for x, y in ((1130, 1060), (980, 1090), (820, 1128), (650, 1180), (480, 1230))]; b.alpha_composite(g.transpose(Image.FLIP_LEFT_RIGHT))
    c, f, kc = _yer(p, t); g = Image.new("RGBA", c.size, (0,)*4); h = ImageDraw.Draw(g)
    for x, z in ((330, 1.24), (700, 1.4), (1060, 1.2)): X = AW - x; [pg(h, [(X - (30 + i * 9) * z, 1364 - 70 * z), (X - (44 + i * 6) * z, 1364 - (190 - i * 12) * z), (X - (28 + i * 5) * z, 1364 - (200 - i * 12) * z), (X - (16 + i * 7) * z, 1364 - 74 * z)], "#e9e1cc") for i in range(2)]; atli(h, X, 1364, z, kc, True, False, "#b3262e")
    c.alpha_composite(g.transpose(Image.FLIP_LEFT_RIGHT)); return [Katman(bitir(a), 4), Katman(bitir(b), -16, 2), Katman(bitir(c), -34, 5)]
def _saraycephe(f, x0, x1, y, c, isik, ac):
    rc(f, x0, y - 120, x1, y, c); rc(f, x0 - 8, y - 132, x1 + 8, y - 118, ac); [kemer(f, x, y - 100, y - 62, 11, isik) for x in range(int(x0) + 26, int(x1) - 10, 40)]; [kemer(f, x, y - 50, y - 8, 11, isik) for x in range(int(x0) + 26, int(x1) - 10, 40)]; m = (x0 + x1) / 2; rc(f, m - 110, y - 176, m + 110, y, c); rc(f, m - 120, y - 190, m + 120, y - 174, ac); [rc(f, m + u - 5, y - 170, m + u + 5, y, ac) for u in (-96, -58, -20, 20, 58, 96)]; [kemer(f, m + u, y - 150, y - 80, 11, isik) for u in (-77, -39, 0, 39, 77)]
def s_dolmabahce(p, t):
    """Kıyıda geç dönem sarayı."""
    b, e = tuval(); k = _k(p, 1); pg(e, [(0, 1345), (0, 1230), (300, 1190), (700, 1200), (AW, 1170), (AW, 1345)], k); camii(e, 1090, 1262, .42, karis(rgb(k), rgb(_k(p, 2)), .4), p[6]); me = karis(rgb("#e9dcc0"), rgb(k), .38); _saraycephe(e, 130, 960, 1340, me, p[6], karis(rgb(me), rgb(p[2]), .3)); c, f = tuval(); gemi(f, 1010, 1372, .5, _k(p, 2), "#ead9b5", "#c8202f", -1); return [Katman(bitir(_sudenis(p, t)), 3), Katman(bitir(b), 7), Katman(bitir(c), -12, 5), Katman(bitir(_deniz(p, t, 1340)), 18, 4)]
def s_ankarameclis(p, t):
    """Ankara'daki ilk Meclis binası, bayrak ve halk."""
    b, e, k = _orta(p, t, 1300); ta = karis(rgb("#b98a5e"), rgb(_k(p, 1)), .35); ct = karis(rgb("#8a3f2a"), rgb(_k(p, 2)), .3); rc(e, 200, 1190, 1040, 1402, ta); pg(e, [(170, 1194), (250, 1130), (990, 1130), (1070, 1194)], ct); rc(e, 520, 1160, 720, 1402, karis(rgb(ta), rgb(p[2]), .16)); pg(e, [(500, 1164), (620, 1096), (740, 1164)], ct); [kemer(e, x, 1232, 1310, 22, p[6]) for x in (260, 340, 420, 480, 760, 820, 900, 980)]; [kemer(e, x, 1200, 1260, 18, p[6]) for x in (570, 620, 670)]; kemer(e, 620, 1290, 1402, 34, _k(p, 2)); bayrak(e, 620, 1024, 90, 76)
    c, f, kc = _yer(p, t); [kisi(f, x, YER + 8, z, kc, tp, None if tp == "kadin" else "omuz" if i % 3 == 0 else None, r2, y) for i, (x, z, tp, r2, y) in enumerate(((140, 1.0, "kalpak", "#ffc247", 1), (240, .96, "kadin", "#b3262e", 1), (340, 1.0, "efe", "#b3262e", 1), (450, .94, "kalpak", "#ffc247", 1), (790, .96, "kalpak", "#ffc247", -1), (890, .94, "kadin", "#c98a2b", -1), (990, 1.0, "kalpak", "#ffc247", -1), (1090, .96, "efe", "#c98a2b", -1)))]
    return [Katman(bitir(_uzak(p, t)), 4), Katman(bitir(b), 8), Katman(bitir(c), 14)]
def s_mektup(p, t):
    """Masada mühürlü iki davet mektubu ve lamba."""
    b, e, kk = _oda(p, t); [(rc(e, x, 1070, x + 150, 1300, kk), rc(e, x + 12, 1082, x + 138, 1288, karis(rgb(kk), rgb(p[6]), .2)), rc(e, x + 70, 1082, x + 80, 1288, kk)) for x in (150, 940)]; c, f, kc = _yer(p, t); ms = karis(rgb("#8a5a34"), rgb(kc), .25); rc(f, 230, 1318, 1010, 1342, ms); [rc(f, x, 1340, x + 26, 1402, ms) for x in (260, 954)]
    for x, r2 in ((470, "#b3262e"), (770, "#35a3b0")): pg(f, [(x - 120, 1150), (x + 120, 1150), (x + 120, 1306), (x - 120, 1306)], "#efe3c6"); ln(f, [(x - 120, 1152), (x, 1238), (x + 120, 1152)], "#b89a66", 6); el(f, x, 1240, 25, 25, r2); el(f, x, 1240, 14, 14, karis(rgb(r2), rgb("#ffffff"), .2)); rc(f, x - 120, 1306, x + 120, 1318, kc)
    rc(f, 614, 1240, 626, 1318, kc); el(f, 620, 1200, 60, 60, karis(rgb(_k(p, 1)), rgb(p[6]), .3)); pg(f, [(594, 1232), (600, 1176), (640, 1176), (646, 1232)], p[6]); rc(f, 590, 1230, 650, 1244, kc); return [Katman(bitir(b), 5), Katman(bitir(c), 8)]
def s_sonyolcu(p, t):
    """Şafakta İstanbul'dan uzaklaşan savaş gemisi."""
    b, e = tuval(); k = _k(p, 1); kk = karis(rgb(k), rgb(_k(p, 2)), .35); pg(e, [(0, 1300), (0, 1230), (260, 1196), (600, 1204), (820, 1260), (900, 1300)], k); camii(e, 330, 1212, .56, kk, p[6], 4); camii(e, 640, 1226, .4, kk, p[6]); su(e, 1296, rgb(k), rgb(p[2]), t); c, f = tuval(); kc = _k(p, 2); zirhli(f, 700, 1352, 1.18, kc); [ln(f, [(x, 1260), (x, 1070)], kc, 6) for x in (560, 860)]; [rc(f, x, 1306, x + 12, 1318, p[6]) for x in range(560, 860, 40)]
    return [Katman(bitir(_sudenis(p, t)), 3), Katman(bitir(b), 6), Katman(duman(690, 1130, 24, karis(rgb(kc), rgb(p[1]), .4), t), 18), Katman(bitir(c), 20, 4), Katman(bitir(_deniz(p, t)), 24, 5)]
BUYUK = 1                                                                    # Türk Büyükleri sahneleri
def saka(d, x, y, k, c, renk, yon=1, tac=False):
    """Ayakta bozkır savaşçısı: sivri külah, kısa kaftan. tac=True: hükümdar kadın."""
    q = lambda *a: [(x + yon * k * u, y + k * v) for u, v in a]; altin = "#e0b040"
    for u in (-13, 13): pg(d, q((u-9,0),(u-8,-60),(u+8,-60),(u+13,0)), c)
    if tac: pg(d, q((-26,-120),(26,-120),(46,-4),(-46,-4)), c); pg(d, q((-30,-168),(-16,-178),(16,-178),(30,-168),(52,-20),(34,-20),(20,-150),(-20,-150),(-40,-20),(-58,-20)), renk)
    pg(d, q((-26,-168),(-14,-178),(14,-178),(26,-168),(32,-58),(-32,-58)), c); pg(d, q((-29,-112),(29,-112),(30,-100),(-30,-100)), altin if tac else renk)
    if tac: pg(d, q((-20,-206),(18,-206),(16,-150),(-26,-146)), "#3a2118")
    el(d, *q((3,-194))[0], 14 * k, 17 * k, "#e2bf9c")
    pg(d, q((-20,-196),(-18,-216),(-6,-262 if not tac else -276),(8,-262 if not tac else -276),(20,-216),(22,-202)), renk if not tac else c); pg(d, q((-20,-200),(22,-204),(21,-214),(-19,-212)), altin if tac else "#e9d9b0")
    if tac: [el(d, *q((u, -226 - v))[0], 4 * k, 4 * k, altin) for u, v in ((-8, 0), (2, 6), (12, 0))]
    else: ln(d, q((38,0),(38,-250)), c, 6 * k); pg(d, q((29,-246),(38,-282),(47,-246)), "#c9ced3"); ln(d, q((22,-160),(38,-124)), c, 11 * k)
def pers(d, x, y, k, c, renk, yon=1, kral=False):
    """Pers muhafızı: uzun kaftan, silindir başlık, hasır kalkan. kral=True: taçlı."""
    q = lambda *a: [(x + yon * k * u, y + k * v) for u, v in a]; altin = "#e0b040"
    pg(d, q((-26,-168),(-14,-178),(14,-178),(26,-168),(36,0),(-36,0)), renk); [pg(d, q((-32 + 0 * v, v),(32, v),(33, v + 9),(-33, v + 9)), altin) for v in (-108, -14)]
    el(d, *q((3,-194))[0], 14 * k, 17 * k, "#d9ac84"); pg(d, q((-8,-190),(18,-190),(14,-160),(-2,-156)), "#241712"); pg(d, q((-18,-202),(-16,-228),(20,-228),(21,-202)), altin if kral else c)
    if kral: [pg(d, q((u-6,-226),(u,-246),(u+6,-226)), altin) for u in (-10, 2, 14)]
    else: ln(d, q((40,0),(40,-262)), c, 6 * k); pg(d, q((31,-258),(40,-292),(49,-258)), "#c9ced3"); pg(d, q((-44,-140),(-20,-156),(4,-140),(4,-40),(-20,-24),(-44,-40)), karis(rgb("#b98a4a"), rgb(c), .25))
def s_tomris(p, t):
    """Tomris atlılarının önünde."""
    b, e, k = _orta(p, t); [atli(e, x, 1256, .6, k, i % 2 == 0, i % 2 == 1, "#35a3b0") for i, x in enumerate((90, 290, 500, 720, 930, 1140))]
    c, f, kc = _yer(p, t); saka(f, 620, YER + 8, 1.62, kc, "#b3262e", 1, True); [saka(f, x, YER + 8, 1.12, kc, r, y) for x, r, y in ((170, "#35a3b0", 1), (350, "#c98a2b", 1), (890, "#c98a2b", -1), (1070, "#35a3b0", -1))]
    return [Katman(bitir(_uzak(p, t)), 5), Katman(bitir(b), 22, 3), Katman(bitir(c), 14)]
def s_persnehir(p, t):
    """Nehre kurulan köprüden geçen Pers ordusu."""
    b, e = tuval(); su(e, 1215, rgb(karis(rgb(_k(p, 1)), rgb(p[1]), .4)), rgb(p[2]), t)
    c, f, kc = _yer(p, t); ah = karis(rgb("#e0b277"), rgb(kc), .25)
    f2, g = tuval(); [pg(g, [(x - 70, 1340), (x + 70, 1340), (x + 46, 1384), (x - 46, 1384)], ah) for x in range(90, AW, 190)]; rc(g, 0, 1322, AW, 1342, ah)
    [pers(g, x, 1324, .86, kc, r) for x, r in ((110, "#7d3a78"), (250, "#b0722a"), (390, "#7d3a78"), (530, "#b0722a"), (980, "#7d3a78"), (1120, "#b0722a"))]; pers(g, 755, 1324, 1.12, kc, "#6b2350", 1, True)
    return [Katman(bitir(_uzak(p, t, 1090)), 4), Katman(bitir(b), 8, 3), Katman(bitir(f2), 14)]
def s_teklif(p, t):
    """Pers elçileri Tomris'in otağı önünde."""
    c, f, kc = _yer(p, t); otag(f, 800, YER + 6, .92, kc, "#c98a2b", p[6]); saka(f, 640, YER + 8, 1.4, kc, "#b3262e", -1, True); pers(f, 330, YER + 8, 1.22, kc, "#7d3a78"); pers(f, 180, YER + 8, 1.22, kc, "#b0722a")
    altin = "#e0b040"; rc(f, 410, 1352, 500, 1402, "#6b4024"); rc(f, 406, 1342, 504, 1356, altin); [el(f, u, 1338, 11, 9, altin) for u in (428, 455, 482)]
    return [Katman(bitir(_uzak(p, t)), 5), Katman(bitir(c), 14)]
def s_tuzak(p, t):
    """Boş bırakılmış kamp: çadırlar, sofra, şarap küpleri."""
    b, e, k = _orta(p, t); [cadir(e, x, 1306, z, k, p[6]) for x, z in ((150, .9), (420, .8), (830, .8), (1090, .9))]
    c, f, kc = _yer(p, t); rc(f, 400, 1322, 840, 1340, karis(rgb("#8a4b26"), rgb(kc), .2)); [rc(f, x, 1338, x + 16, YER + 8, kc) for x in (420, 804)]
    pg(f, [(520, 1290), (720, 1290), (690, 1322), (550, 1322)], "#c9ced3"); [el(f, x, y, 22, 20, r) for x, y, r in ((560, 1280, "#a3392d"), (602, 1272, "#d08a2e"), (646, 1274, "#a3392d"), (684, 1280, "#6f8f3a"))]
    for x in (450, 780): pg(f, [(x-16, 1270), (x+16, 1270), (x+7, 1298), (x-7, 1298)], "#e0b040"); rc(f, x-3, 1296, x+3, 1316, "#e0b040"); rc(f, x-13, 1314, x+13, 1322, "#e0b040")
    for x, z in ((250, 1.25), (330, .95), (930, .95), (1010, 1.25)):
        q = lambda *a: [(x + z * u, YER + 8 + z * v) for u, v in a]; ko = karis(rgb("#b5673a"), rgb(kc), .2); pg(f, q((-18, 0), (-38, -50), (-34, -84), (-14, -104), (14, -104), (34, -84), (38, -50), (18, 0)), ko); rc(f, *q((-20, -116))[0], *q((20, -102))[0], ko); ln(f, q((-35, -70), (35, -70)), "#e9d9b0", 5)
    return [Katman(bitir(_uzak(p, t)), 5), Katman(bitir(b), 10), Katman(bitir(c), 16)]
def s_sakaesir(p, t):
    """Pers muhafızları arasında esir düşen genç komutan."""
    b, e, k = _orta(p, t); [cadir(e, x, 1306, z, k, p[6]) for x, z in ((170, .8), (400, .9), (850, .9), (1080, .8))]; c, f, kc = _yer(p, t)
    kisi(f, 620, YER + 8, 1.3, kc, "kadin", "", kc); pg(f, [(592, 1146), (596, 1118), (614, 1056), (632, 1056), (650, 1118), (652, 1134)], "#35a3b0"); ln(f, [(580, 1262), (662, 1262)], "#d9c49a", 10)
    [pers(f, x, YER + 8, 1.16, kc, r, y) for x, r, y in ((400, "#7d3a78", 1), (240, "#b0722a", 1), (840, "#7d3a78", -1), (1000, "#b0722a", -1))]
    return [Katman(bitir(_uzak(p, t)), 4), Katman(bitir(b), 9), Katman(bitir(c), 12)]
def s_yemin(p, t):
    """Tepede, güneşe karşı yemin eden hükümdar."""
    c, f, kc = _yer(p, t); pg(f, [(250, YER + 20), (430, 1330), (540, 1300), (720, 1300), (820, 1330), (1000, YER + 20)], kc); saka(f, 620, 1306, 1.36, kc, "#b3262e", 1, True); ln(f, [(652, 1080), (706, 990)], kc, 17); el(f, 709, 984, 10, 11, "#e2bf9c")
    [saka(f, x, YER + 8, .98, kc, r, y) for x, r, y in ((110, "#35a3b0", 1), (230, "#c98a2b", 1), (1010, "#c98a2b", -1), (1130, "#35a3b0", -1))]
    return [Katman(bitir(_uzak(p, t, 1150, 90)), 5), Katman(bitir(c), 13)]
def s_sakasavas(p, t):
    """Bozkır atlıları Pers saflarına karşı."""
    b, e, k = _orta(p, t); [atli(e, x, 1256, .6, k, i % 2 == 0, i % 2 == 1, "#35a3b0") for i, x in enumerate((60, 230, 400, 570))]
    c, f, kc = _yer(p, t); [atli(f, x, 1364, 1.22, kc, i != 1, i == 1, "#35a3b0") for i, x in enumerate((130, 430, 690))]
    g, h = tuval(); [pers(h, x, YER + 8, 1.1, kc, r, -1) for x, r in ((900, "#7d3a78"), (1000, "#b0722a"), (1100, "#7d3a78"), (1200, "#b0722a"))]; r = random.Random(t)
    for i in range(16): x, y = r.uniform(330, 980), r.uniform(1040, 1190); ln(h, [(x, y), (x + 74, y + 10 * math.sin(i))], p[6], 3.4)
    return [Katman(bitir(_uzak(p, t)), 5), Katman(bitir(b), 20, 3), Katman(bitir(g), 8), Katman(bitir(c), 34, 5)]
BUYUK2 = 1                                                                   # Türk Büyükleri 2-9
def _u(p, a=1, b=2, w=.5): return karis(rgb(_k(p, a)), rgb(_k(p, b)), w)
def hatun(d, x, y, k, c, renk, yon=1):
    """Taçlı melike: uzun kaftan, başörtüsü."""
    q = lambda *a: [(x + yon * k * u, y + k * v) for u, v in a]; altin = "#e0b040"
    pg(d, q((-26,-168),(-14,-180),(14,-180),(26,-168),(30,-100),(50,0),(-50,0),(-30,-100)), renk); pg(d, q((-6,-178),(6,-178),(12,0),(-12,0)), altin); pg(d, q((-28,-112),(28,-112),(29,-100),(-29,-100)), c)
    pg(d, q((-20,-212),(0,-226),(20,-212),(24,-168),(34,-120),(-38,-110),(-26,-170)), "#efe3c6"); el(d, *q((5,-196))[0], 13 * k, 16 * k, "#e2bf9c"); pg(d, q((-19,-212),(-20,-238),(-10,-224),(0,-244),(10,-224),(21,-238),(20,-212)), altin)
def s_oguz(p, t):
    """Oğuz Kağan ve beyleri."""
    b, e, k = _orta(p, t); [cadir(e, x, 1306, .8, k, p[6]) for x in (120, 330, 920, 1120)]
    c, f, kc = _yer(p, t); saka(f, 620, YER + 8, 1.6, kc, "#c8202f"); [saka(f, x, YER + 8, 1.1, kc, r, y) for x, r, y in ((170, "#35a3b0", 1), (300, "#c98a2b", 1), (430, "#6f8f3a", 1), (830, "#7d3a78", -1), (960, "#c98a2b", -1), (1090, "#35a3b0", -1))]
    return [Katman(bitir(_uzak(p, t)), 5), Katman(bitir(b), 10), Katman(bitir(c), 14)]
def cam(d, x, y, z, c): [pg(d, [(x - (70 - 14 * i) * z, y - 60 * i * z), (x, y - (150 + 60 * i) * z), (x + (70 - 14 * i) * z, y - 60 * i * z)], c) for i in range(3)]
def s_gergedan(p, t):
    """Ormanda gergedanın karşısında avcı."""
    b, e, k = _orta(p, t); [cam(e, x, 1300, z, k) for x, z in ((60, 1.3), (200, 1.0), (330, 1.35), (900, 1.3), (1030, 1.0), (1160, 1.4))]
    c, f, kc = _yer(p, t); g = karis(rgb("#7d7f86"), rgb(kc), .35); q = lambda *a: [(820 - 1.25 * u, YER + 8 + 1.25 * v) for u, v in a]
    pg(f, q((-150,-60),(-140,-130),(-80,-168),(10,-160),(70,-172),(110,-150),(150,-120),(182,-86),(180,-62),(140,-54),(100,-70),(80,-40),(-130,-34)), g); [pg(f, q((u, -60), (u + 34, -60), (u + 30, 0), (u + 2, 0)), g) for u in (-140, -98, 24, 66)]
    pg(f, q((164,-100),(204,-164),(184,-88)), "#efe3c6"); pg(f, q((138,-122),(156,-150),(154,-112)), "#efe3c6"); pg(f, q((84,-160),(88,-188),(106,-156)), g); el(f, *q((132,-104))[0], 6, 6, "#1a1210"); ln(f, q((-150,-110),(-172,-70)), g, 8); saka(f, 330, YER + 8, 1.35, kc, "#c8202f")
    return [Katman(bitir(_uzak(p, t)), 5), Katman(bitir(b), 11), Katman(bitir(c), 18)]
def s_isik(p, t):
    """Gökten inen ışığın içindeki kız."""
    a, d = tuval(); tepe(d, 1130, 90, _k(p, 0), t); rc(d, 0, 1200, AW, H, _k(p, 0)); [pg(d, [(760 - w * .35, 700), (760 + w * .35, 700), (760 + w, 1400), (760 - w, 1400)], karis(rgb(_k(p, 0)), rgb("#cfe8f5"), m)) for w, m in ((190, .3), (135, .5), (84, .72))]
    c, f, kc = _yer(p, t); hatun(f, 760, YER + 8, 1.2, kc, "#35a3b0", -1); saka(f, 350, YER + 8, 1.35, kc, "#c8202f"); return [Katman(bitir(a), 5), Katman(bitir(c), 15)]
def s_altiogul(p, t):
    """Altı oğul ve adlarının simgeleri."""
    c, f, kc = _yer(p, t); al, gu = "#ffc247", "#cfd6dc"; X = [130 + 196 * i for i in range(6)]; [saka(f, x, YER + 8, 1.05, kc, al if i < 3 else gu, 1 if i < 3 else -1) for i, x in enumerate(X)]; y = 1050
    el(f, X[0], y, 26, 26, al); [ln(f, [(X[0] + 34 * math.cos(j * .785), y + 34 * math.sin(j * .785)), (X[0] + 46 * math.cos(j * .785), y + 46 * math.sin(j * .785))], al, 6) for j in range(8)]
    pg(f, [(X[1] + 32 * math.cos(q), y + 32 * math.sin(q)) for q in [.7 + i * .245 for i in range(21)]] + [(X[1] + 11 + 25 * math.cos(q), y + 25 * math.sin(q)) for q in [5.3 - i * .215 for i in range(21)]], al)
    pg(f, [(X[2] + (34 if i % 2 == 0 else 14) * math.sin(i * .628), y - (34 if i % 2 == 0 else 14) * math.cos(i * .628)) for i in range(10)], al)
    _bulut(f, X[3], y, .62, gu); pg(f, [(X[4] - 44, y + 30), (X[4] - 8, y - 34), (X[4] + 12, y - 4), (X[4] + 22, y - 18), (X[4] + 46, y + 30)], gu); [ln(f, [(X[5] - 40 + i * 8, y - 14 + j * 18 + 7 * math.sin(i * 1.25)) for i in range(11)], gu, 6) for j in range(3)]
    return [Katman(bitir(_uzak(p, t)), 5), Katman(bitir(c), 14)]
def kurt(d, x, y, z, c, goz):
    q = lambda *a: [(x + z * u, y + z * v) for u, v in a]
    pg(d, q((-120,-70),(-90,-112),(20,-116),(60,-150),(78,-186),(92,-160),(108,-184),(116,-156),(166,-134),(164,-122),(120,-114),(96,-74),(80,-54),(-60,-54),(-100,-46)), c); pg(d, q((-112,-96),(-160,-70),(-190,-26),(-150,-46),(-104,-60)), c)
    for a in ((-100,-60,-116,-28,-100,0), (-72,-60,-62,-28,-76,0), (54,-66,74,-30,66,0), (82,-70,108,-34,102,0)): ln(d, q(a[:2], a[2:4]), c, 17 * z); ln(d, q(a[2:4], a[4:]), c, 11 * z)
    el(d, *q((112,-146))[0], 4.5 * z, 4.5 * z, goz)
def s_bozkurt(p, t):
    """Orduya yol gösteren kurt."""
    b, e, k = _orta(p, t); [atli(e, x, 1256, .6, k, i % 2 == 0, i % 2 == 1) for i, x in enumerate((60, 240, 420, 600))]
    c, f, kc = _yer(p, t); kurt(f, 840, YER + 8, 1.5, karis(rgb("#8fa3b8"), rgb(kc), .3), "#ffc247"); atli(f, 230, 1364, 1.3, kc); return [Katman(bitir(_uzak(p, t)), 5), Katman(bitir(b), 20, 3), Katman(bitir(c), 32, 4)]
def s_yayok(p, t):
    """Altın yay ve üç gümüş ok."""
    a = _uzak(p, t, 1240, 70); c, f, kc = _yer(p, t); al, gu = "#ffc247", "#dfe5ea"; ln(f, [(620 + 300 * math.cos(q), 1190 - 190 * math.sin(q)) for q in [.12 + i * .145 for i in range(21)]], al, 20); ln(f, [(918, 1168), (322, 1168)], "#efe3c6", 4)
    for i, x in enumerate((500, 620, 740)): ln(f, [(x, 1350), (x, 1060)], gu, 9); pg(f, [(x - 17, 1064), (x, 1010), (x + 17, 1064)], gu); [pg(f, [(x, 1350 - j), (x + o, 1372 - j), (x + o, 1342 - j), (x, 1320 - j)], "#c8202f") for j in (0, 26) for o in (-18, 18)]
    return [Katman(bitir(a), 4), Katman(bitir(c), 9)]
def s_kent(p, t):
    """Kerpiç surlu bozkır şehri ve atlılar."""
    b, e = tuval(); k = _k(p, 1); kk = _u(p, 1, 0); [(rc(e, x - r, 1130, x + r, 1230, kk), kubbe(e, x, 1132, r, kk)) for x, r in ((290, 60), (640, 92), (960, 54))]; _kule(e, 800, 1200, 250, kk, 20); _surlar(e, 1330, k, p[6], adim=230, kule=80); rc(e, 0, 1328, AW, H, k)
    c, f, kc = _yer(p, t); [atli(f, x, 1364, 1.16, kc, i != 1, i == 1, "#35a3b0") for i, x in enumerate((130, 460, 820, 1150))]; return [Katman(bitir(_uzak(p, t)), 4), Katman(bitir(b), 9), Katman(bitir(c), 30, 4)]
def s_artuc(p, t):
    """Kervan yolundaki küçük mescit ve cemaat."""
    b, e, k = _orta(p, t); m = karis(rgb("#c9a878"), rgb(_k(p, 1)), .35); rc(e, 640, 1190, 1000, 1402, m); kubbe(e, 820, 1194, 120, "#3f98a3"); _kule(e, 1070, 1402, 380, m, 24); [kemer(e, x, 1262, 1402, 34, p[6]) for x in (720, 820, 920)]
    c, f, kc = _yer(p, t); deve(f, 190, YER + 6, .9, kc, "#b3262e"); saka(f, 400, YER + 8, 1.25, kc, "#35a3b0"); [kisi(f, x, YER + 8, 1.0, kc, "sarik", "", "#efe3c6", -1) for x in (650, 760, 960, 1090)]; return [Katman(bitir(_uzak(p, t)), 4), Katman(bitir(b), 9), Katman(bitir(c), 16)]
def s_gulam(p, t):
    """Saray muhafızları; biri öne çıkmış."""
    b, e, kk = _oda(p, t); [kemer(e, x, 1070, 1402, 78, kk) for x in (130, 380, 860, 1110)]; c, f, kc = _yer(p, t); [saka(f, x, YER + 8, 1.05, kc, "#4b6e8c", y) for x, y in ((90, 1), (210, 1), (330, 1), (910, -1), (1030, -1), (1150, -1))]; saka(f, 620, YER + 8, 1.5, kc, "#c98a2b"); return [Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_melike(p, t):
    """Kale önünde melike ve maiyeti."""
    b, e, k = _orta(p, t); _hisar(e, p, t, k, _u(p, 1, 0)); c, f, kc = _yer(p, t); hatun(f, 620, YER + 8, 1.6, kc, "#a3283a"); [kisi(f, x, YER + 8, 1.05, kc, tp, "", r, y) for x, tp, r, y in ((170, "sarik", "#35a3b0", 1), (300, "kadin", "#c98a2b", 1), (930, "kadin", "#35a3b0", -1), (1070, "sarik", "#c98a2b", -1))]
    return [Katman(bitir(_uzak(p, t)), 5), Katman(bitir(b), 9), Katman(bitir(c), 14)]
def s_melikeakin(p, t):
    """Askerinin başında at süren melike."""
    b, e, k = _orta(p, t); _surlar(e, 1290, _u(p, 1, 0), p[6], 760, AW); rc(e, 0, 1285, AW, 1330, k); [atli(e, x, 1262, .6, k, True, False, "#35a3b0") for x in (60, 230, 400, 570)]; c, f, kc = _yer(p, t); binici(f, 720, 1364, 1.45, kc, "kadin", "#efe3c6"); pg(f, [(690, 1210), (640, 1240), (590, 1300), (660, 1300), (712, 1290)], "#a3283a"); [atli(f, x, 1364, 1.15, kc, True, False, "#35a3b0") for x in (110, 390)]
    return [Katman(bitir(_uzak(p, t)), 5), Katman(bitir(b), 18), Katman(bitir(c), 38, 5)]
def s_kervansaray(p, t):
    """Taş kervansaray, develer ve yolcular."""
    b, e, k = _orta(p, t, 1300); m = karis(rgb("#b99a6e"), rgb(_k(p, 1)), .35); m2 = karis(rgb(m), rgb(_k(p, 2)), .35); rc(e, 120, 1170, 1120, 1402, m); [pg(e, [(x - 34, 1402), (x - 34, 1150), (x, 1130), (x + 34, 1150), (x + 34, 1402)], m2) for x in (140, 340, 900, 1100)]; rc(e, 500, 1090, 740, 1402, m2); kemer(e, 620, 1150, 1402, 84, _k(p, 2)); kemer(e, 620, 1240, 1402, 48, p[6]); [kemer(e, x, 1240, 1300, 16, p[6]) for x in (240, 440, 800, 1000)]
    c, f, kc = _yer(p, t); deve(f, 230, YER + 6, .92, kc, "#b3262e"); deve(f, 960, YER + 6, .92, kc, "#c98a2b"); [kisi(f, x, YER + 8, .98, kc, "sarik", "", "#35a3b0", y) for x, y in ((420, 1), (790, -1))]; return [Katman(bitir(_uzak(p, t)), 4), Katman(bitir(b), 8), Katman(bitir(c), 18)]
def yapi(e, p, x0, x1, y, isik, ct="#8a3f2a", saat=False, adim=86):
    """Geç dönem kâgir bina: üçgen alınlık, iki sıra pencere."""
    m = karis(rgb("#c9b48c"), rgb(_k(p, 1)), .35); r = karis(rgb(ct), rgb(_k(p, 2)), .3); o = (x0 + x1) / 2; rc(e, x0, y, x1, 1402, m); pg(e, [(x0 - 26, y + 4), (x0 + 50, y - 58), (x1 - 50, y - 58), (x1 + 26, y + 4)], r); rc(e, o - 90, y - 20, o + 90, 1402, karis(rgb(m), rgb("#ffffff"), .12)); pg(e, [(o - 112, y - 16), (o, y - 84), (o + 112, y - 16)], r)
    for yy in (y + 34, y + 122): [rc(e, x, yy, x + 34, yy + 56, isik) for x in range(int(x0) + 30, int(x1) - 40, adim) if abs(x + 17 - o) > 100]
    kemer(e, o, y + 100, 1402, 40, _k(p, 2)); el(e, o, y + 34, 24, 24, "#efe3c6" if saat else isik)
def s_mebusan(p, t):
    """Işıkları sönmüş meclis binası, önünde bekleyenler."""
    b, e, k = _orta(p, t, 1300); yapi(e, p, 220, 1020, 1160, _u(p, 1, 2, .7)); c, f, kc = _yer(p, t); [kisi(f, x, YER + 8, 1.0, kc, "kepi", "", "#b3262e", y) for x, y in ((130, 1), (240, 1), (350, 1), (880, -1), (1000, -1), (1110, -1))]; return [Katman(bitir(_uzak(p, t)), 4), Katman(bitir(b), 8), Katman(bitir(c), 14)]
def s_okul(p, t):
    """Işıkları yanan yeni okul ve öğrenciler."""
    b, e, k = _orta(p, t, 1300); yapi(e, p, 220, 1020, 1160, p[6], "#3f7f8c", True); c, f, kc = _yer(p, t); [kisi(f, x, YER + 8, z, kc, tp, "", r, y) for x, z, tp, r, y in ((120, 1.0, "kepi", "#b3262e", 1), (230, .72, "kepi", "#b3262e", 1), (310, .7, "kepi", "#b3262e", 1), (400, .74, "cocuk", "#c98a2b", 1), (850, .72, "kepi", "#b3262e", -1), (940, .7, "cocuk", "#35a3b0", -1), (1080, 1.0, "kepi", "#b3262e", -1))]; return [Katman(bitir(_uzak(p, t)), 4), Katman(bitir(b), 8), Katman(bitir(c), 14)]
def s_tren(p, t):
    """Çölü geçen buharlı tren."""
    c, f, kc = _yer(p, t); y = YER - 6; rc(f, 0, y, AW, y + 8, "#9aa3ab"); [rc(f, x, y + 8, x + 26, y + 18, _u(p, 1, 2, .3)) for x in range(0, AW, 52)]; g, h = tuval(); kt = karis(rgb("#1c1c22"), rgb(kc), .3)
    rc(h, 780, 1236, 1040, 1340, kt); el(h, 1040, 1288, 26, 52, kt); rc(h, 960, 1160, 996, 1240, kt); rc(h, 950, 1150, 1006, 1168, "#c98a2b"); rc(h, 690, 1180, 800, 1340, kt); rc(h, 676, 1166, 814, 1184, "#b3262e"); rc(h, 714, 1204, 776, 1258, p[6]); [rc(h, x, 1236, x + 8, 1340, "#c98a2b") for x in (840, 920)]; pg(h, [(1040, 1340), (1110, y), (1010, y)], kt); el(h, 1066, 1262, 13, 13, "#ffe9a8")
    for x in (740, 830, 910, 990): el(h, x, y - 34, 34, 34, kt); el(h, x, y - 34, 22, 22, "#b3262e"); el(h, x, y - 34, 7, 7, kt)
    for x0 in (20, 350): rc(h, x0, 1200, x0 + 300, 1346, karis(rgb("#7c2f2a"), rgb(kc), .25)); rc(h, x0 - 8, 1186, x0 + 308, 1204, kt); [rc(h, x0 + u, 1232, x0 + u + 46, 1284, p[6]) for u in (20, 90, 160, 230)]; [(el(h, x0 + u, y - 24, 24, 24, kt), el(h, x0 + u, y - 24, 9, 9, "#9aa3ab")) for u in (60, 240)]
    return [Katman(bitir(_kum(p, t)), 5), Katman(bitir(c), 10), Katman(duman(960, 1130, 26, karis(rgb("#d9d2c4"), rgb(p[1]), .35), t), 16), Katman(bitir(g), 16, 2)]
def s_marangoz(p, t):
    """Marangoz tezgâhı, aletler ve sandık."""
    b, e, kk = _oda(p, t); kemer(e, 940, 1080, 1290, 60, karis(rgb(kk), rgb(p[6]), .45)); [ln(e, [(x, 1090), (x, 1190)], "#9aa3ab", 9) for x in (250, 330)]; rc(e, 226, 1090, 274, 1112, "#6b4024"); pg(e, [(320, 1090), (420, 1110), (420, 1124), (330, 1132)], "#9aa3ab")
    c, f, kc = _yer(p, t); ah = karis(rgb("#a8703c"), rgb(kc), .2); rc(f, 420, 1290, 1000, 1318, ah); [rc(f, x, 1316, x + 26, YER + 8, ah) for x in (450, 944)]; rc(f, 640, 1200, 860, 1290, "#c98a2b"); rc(f, 632, 1188, 868, 1206, "#8a5526"); rc(f, 738, 1232, 762, 1256, "#8a5526"); [pg(f, [(x, 1290), (x + 14, 1272), (x + 26, 1290)], "#e9cf9a") for x in (480, 520, 900, 940)]; kisi(f, 330, YER + 8, 1.35, kc, "kepi", "", "#b3262e"); ln(f, [(350, 1176), (440, 1250), (530, 1262)], kc, 18); rc(f, 520, 1262, 610, 1288, "#6b4024"); return [Katman(bitir(b), 5), Katman(bitir(c), 12)]
def _tabya(e, p, y=1300, bayr=False):
    k = _k(p, 1); m = karis(rgb("#8d8578"), rgb(k), .4); pg(e, [(300, y + 100), (380, y - 90), (1240, y - 90), (AW, y + 100)], m); [rc(e, x, y - 118, x + 60, y - 86, m) for x in range(390, AW, 104)]; [kemer(e, x, y - 40, y + 50, 30, _k(p, 2)) for x in (500, 660, 820, 980, 1140)]
    if bayr: bayrak(e, 800, y - 250, 110, 140)
def _kar(d, t, y1=1390, n=90): r = random.Random(t); [el(d, r.uniform(0, AW), r.uniform(640, y1), *([r.uniform(2, 4.4)] * 2), "#e6edf3") for _ in range(n)]
def nene(d, x, y, k, c, balta=True):
    kisi(d, x, y, k, c, "kadin", "", "#b3262e" if balta else "#efe3c6"); q = lambda *a: [(x + k * u, y + k * v) for u, v in a]
    if balta: ln(d, q((20,-156),(62,-190)), c, 13 * k); ln(d, q((52,-130),(80,-262)), "#7a5230", 7 * k); pg(d, q((74,-262),(112,-276),(118,-226),(72,-238)), "#cfd6dc")
def s_nene(p, t, geri=False):
    """Karlı tabyaya koşan genç kadın ve halk."""
    b, e, k = _orta(p, t); _tabya(e, p, 1290, geri); c, f, kc = _yer(p, t); nene(f, 420 if geri else 520, YER + 8, 1.6, kc); [kisi(f, x, YER + 8, 1.0, kc, tp, tu, r) for x, tp, tu, r in ((90, "efe", "omuz", "#b3262e"), (210, "kadin", "", "#c98a2b"), (320 if not geri else 660, "sarik", "yer", "#35a3b0"), (800, "kepi", "omuz", "#b3262e"), (920, "efe", "", "#c98a2b"))]
    g, h = tuval(); _kar(h, t); return [Katman(bitir(_uzak(p, t)), 4), Katman(bitir(b), 8), Katman(bitir(c), 20), Katman(bitir(g), 28)]
def s_tabyageri(p, t): return s_nene(p, t, True)
def s_tabya(p, t):
    """Gece tabyaya yaklaşan yabancı birlikler."""
    b, e, k = _orta(p, t); _tabya(e, p); c, f, kc = _yer(p, t); [kisi(f, x, YER + 8, 1.05, kc, "kalpak", "nisan" if i % 2 else "omuz", "#cfd6dc") for i, x in enumerate((60, 170, 280, 390, 500, 610))]; g, h = tuval(); _kar(h, t); return [Katman(bitir(_uzak(p, t)), 4), Katman(bitir(b), 8), Katman(bitir(c), 22), Katman(bitir(g), 28)]
def s_erzurum(p, t):
    """Karlı şehir, minareler, toplanan halk."""
    b, e, k = _orta(p, t, 1270); kk = _u(p, 1, 0); camii(e, 640, 1250, .95, kk, p[6])
    for i, x in enumerate(range(20, AW, 170)): rc(e, x, 1250 - 30 * (i % 2), x + 130, 1340, k); pg(e, [(x - 14, 1254 - 30 * (i % 2)), (x + 65, 1204 - 30 * (i % 2)), (x + 144, 1254 - 30 * (i % 2))], "#dfe7ee"); rc(e, x + 48, 1276 - 20 * (i % 2), x + 76, 1310 - 20 * (i % 2), p[6])
    c, f, kc = _yer(p, t); [kisi(f, x, YER + 8, 1.0, kc, tp, "yer" if i % 3 == 0 else "", rr, 1 if x < 620 else -1) for i, (x, tp, rr) in enumerate(((100, "efe", "#b3262e"), (220, "kadin", "#efe3c6"), (340, "sarik", "#35a3b0"), (900, "efe", "#c98a2b"), (1020, "kadin", "#c98a2b"), (1130, "sarik", "#b3262e")))]
    g, h = tuval(); _kar(h, t); return [Katman(bitir(_uzak(p, t, 1080)), 4), Katman(bitir(b), 8), Katman(bitir(c), 15), Katman(bitir(g), 26)]
def s_nine(p, t):
    """Yaşlı nine, torunlar ve askerler."""
    b, e, k = _orta(p, t); _tabya(e, p, 1290, True); c, f, kc = _yer(p, t); nene(f, 560, YER + 8, 1.35, kc, False); ln(f, [(612, 1200), (622, YER + 8)], "#7a5230", 9); [kisi(f, x, YER + 8, z, kc, tp, "", r, y) for x, z, tp, r, y in ((230, 1.1, "kepi", "#5f7050", 1), (370, .72, "cocuk", "#b3262e", 1), (450, .62, "cocuk", "#35a3b0", 1), (740, .7, "cocuk", "#c98a2b", -1), (900, 1.1, "kepi", "#5f7050", -1), (1030, 1.1, "kepi", "#5f7050", -1))]; return [Katman(bitir(_uzak(p, t)), 4), Katman(bitir(b), 8), Katman(bitir(c), 14)]
def s_selanik(p, t):
    """Selanik: cumbalı pembe ev, arkada kule ve deniz."""
    b, e = tuval(); k = _k(p, 1); su(e, 1200, rgb(_u(p, 1, 0)), rgb(p[2]), t); rc(e, 130, 1040, 250, 1240, _u(p, 1, 0, .3)); [rc(e, x, 1016, x + 24, 1044, _u(p, 1, 0, .3)) for x in (126, 162, 198, 232)]; rc(e, 0, 1236, 420, 1330, k); rc(e, 0, 1326, AW, H, k)
    ev = karis(rgb("#d98a86"), rgb(k), .2); rc(e, 640, 1080, 1010, 1402, ev); pg(e, [(604, 1086), (690, 1010), (960, 1010), (1046, 1086)], karis(rgb("#8a3f2a"), rgb(k), .25)); rc(e, 740, 1130, 910, 1270, karis(rgb(ev), rgb("#ffffff"), .16)); [rc(e, x, y, x + 34, y + 60, p[6]) for x, y in ((670, 1130), (756, 1156), (808, 1156), (860, 1156), (946, 1130), (670, 1240), (946, 1240))]; kemer(e, 825, 1296, 1402, 32, _k(p, 2))
    c, f, kc = _yer(p, t); kisi(f, 380, YER + 8, 1.1, kc, "kadin", "", "#efe3c6"); kisi(f, 490, YER + 8, .72, kc, "kepi", "", "#b3262e"); return [Katman(bitir(_uzak(p, t, 1130, 60)), 4), Katman(bitir(b), 8), Katman(bitir(c), 14)]
def s_saat(p, t):
    """Kırılmış cep saati."""
    a, d = tuval(); tepe(d, 1290, 60, _k(p, 0), t); rc(d, 0, 1340, AW, H, _k(p, 0)); c, f, kc = _yer(p, t); al = "#d9a43a"; x, y = 620, 1205; [el(f, x + 150 + i * 30, y - 170 + 24 * math.sin(i * .6), 13, 9, al) for i in range(14)]; ln(f, [(x + 80, y - 130), (x + 150, y - 172)], al, 8)
    el(f, x + 62, y - 142, 24, 24, al); el(f, x, y, 160, 160, al); el(f, x, y, 140, 140, "#f3e8cd"); [ln(f, [(x + 112 * math.sin(i * .5236), y - 112 * math.cos(i * .5236)), (x + 128 * math.sin(i * .5236), y - 128 * math.cos(i * .5236))], "#2a1d14", 6) for i in range(12)]; ln(f, [(x, y), (x - 52, y - 40)], "#2a1d14", 9); ln(f, [(x, y), (x + 14, y - 100)], "#2a1d14", 6)
    q = (x + 40, y + 42); [ln(f, [q, (q[0] + 70 * math.cos(w), q[1] + 70 * math.sin(w)), (q[0] + 98 * math.cos(w + .16), q[1] + 98 * math.sin(w + .16))], "#5b4a3a", 4) for w in (.2, 1.1, 2.0, 2.9, 3.9, 4.8)]; pg(f, [(q[0] - 24, q[1] - 6), (q[0] + 4, q[1] - 26), (q[0] + 26, q[1] + 4), (q[0] - 2, q[1] + 26)], "#2a1d14"); return [Katman(bitir(a), 4), Katman(bitir(c), 8)]
def s_samsun(p, t):
    """Kıyıya yaklaşan küçük vapur."""
    b, e = tuval(); k = _k(p, 1); [(rc(e, x, 1220 - 24 * (i % 2), x + 88, 1310, k), pg(e, [(x - 10, 1224 - 24 * (i % 2)), (x + 44, 1186 - 24 * (i % 2)), (x + 98, 1224 - 24 * (i % 2))], karis(rgb("#8a3f2a"), rgb(k), .4)), rc(e, x + 32, 1246, x + 54, 1272, p[6])) for i, x in enumerate(range(700, 1220, 112))]; su(e, 1304, rgb(k), rgb(p[2]), t)
    c, f = tuval(); kc = _k(p, 2); pg(f, [(150, 1290), (720, 1290), (660, 1372), (210, 1372)], kc); rc(f, 290, 1230, 580, 1292, "#cfc4ac"); [rc(f, x, 1246, x + 22, 1268, kc) for x in range(306, 566, 40)]; rc(f, 410, 1140, 456, 1232, "#2a2228"); rc(f, 410, 1160, 456, 1176, "#b3262e"); [ln(f, [(x, 1290), (x, 1100)], kc, 7) for x in (230, 640)]; bayrak(f, 640, 1090, 56, 60)
    return [Katman(bitir(_uzak(p, t, 1130)), 3), Katman(bitir(b), 6), Katman(duman(433, 1120, 18, karis(rgb(kc), rgb(p[1]), .4), t), 14), Katman(bitir(c), 20, 4), Katman(bitir(_deniz(p, t, 1364)), 22, 5)]
def s_zaferatli(p, t): return _suvari(p, t, ((640, 1.5, "kalpak", "#b3262e", 1), (200, 1.15, "kalpak", "#b3262e", 1), (1060, 1.15, "kalpak", "#b3262e", 1)), ("kalpak",))
def s_geometri(p, t):
    """Açık kitapta geometrik şekiller."""
    b, e, kk = _oda(p, t); c, f, kc = _yer(p, t); kg, kt = "#efe3c6", "#2a3a5c"; k2 = karis(rgb(kg), rgb("#c9b48c"), .35); rc(f, 240, 1370, 1000, YER + 8, karis(rgb("#8a5a34"), rgb(kc), .25)); pg(f, [(620, 1370), (300, 1346), (300, 1090), (620, 1114)], kg); pg(f, [(620, 1370), (940, 1346), (940, 1090), (620, 1114)], k2); ln(f, [(620, 1114), (620, 1370)], "#b89a66", 5)
    ln(f, [(360, 1250), (450, 1136), (550, 1260), (360, 1250)], kt, 7); [ln(f, [(350, y), (560, y + 14)], "#a89472", 4) for y in (1290, 1312)]; ln(f, [(690, 1246), (840, 1236)], kt, 7); ln(f, [(690, 1246), (790, 1150)], kt, 7); el(f, 872, 1170, 36, 36, kt); el(f, 872, 1170, 28, 28, k2); [ln(f, [(680, y + 12), (900, y)], "#a89472", 4) for y in (1282, 1304)]; return [Katman(bitir(b), 5), Katman(bitir(c), 9)]
KAHRAMAN2 = 1                                                                # Bekleyen Millî Mücadele bölümleri
def s_mermi(p, t):
    """Tabyada mermi sırtlayan topçu, arkada zırhlılar."""
    b, e = tuval(); k = _k(p, 1); [zirhli(e, x, 1240, z, k) for x, z in ((300, .62), (900, .5))]; su(e, 1236, rgb(k), rgb(p[2]), t); rc(e, 0, 1340, AW, H, k)
    c, f, kc = _yer(p, t); g = karis(rgb("#59616b"), rgb(kc), .35); pg(f, [(700, 1330), (700, 1270), (1010, 1130), (1030, 1160), (820, 1300)], g); el(f, 730, 1318, 70, 70, g); rc(f, 640, 1360, 900, YER + 8, karis(rgb(g), rgb(kc), .4)); [rc(f, x, 1330, x + 60, YER + 8, "#8f7a58") for x in (1040, 1110, 1180)]
    kisi(f, 380, YER + 8, 1.5, kc, "kepi", "", "#7a6a3c"); mm = karis(rgb("#c49a4a"), rgb(kc), .12); pg(f, [(250, 1190), (430, 1090), (500, 1068), (478, 1122), (300, 1232), (262, 1226)], mm); ln(f, [(292, 1168), (326, 1216)], "#8a3226", 9); ln(f, [(392, 1150), (350, 1190)], kc, 17); ln(f, [(410, 1160), (440, 1118)], kc, 17)
    return [Katman(bitir(_uzak(p, t, 1120, 90)), 4), Katman(bitir(b), 9), Katman(duman(980, 1080, 26, karis(rgb(kc), rgb(p[1]), .4), t), 18), Katman(bitir(c), 16)]
def s_rihtim(p, t, olay=True):
    """İzmir rıhtımı: saat kulesi, evler, kıyıda gemiler ve kalabalık."""
    b, e = tuval(); k = _k(p, 1); su(e, 1230, rgb(_u(p, 1, 0)), rgb(p[2]), t); [zirhli(e, x, 1236, z, k) if olay is not None else gemi(e, x, 1236, z * .9, k, "#efe3c6") for x, z in ((190, .5), (420, .42))]; [(rc(e, x, 1180 - 26 * (i % 2), x + 104, 1340, k), [rc(e, x + u, 1206 - 26 * (i % 2), x + u + 20, 1236 - 26 * (i % 2), p[6]) for u in (18, 62)]) for i, x in enumerate(range(860, AW, 112))]; rc(e, 0, 1330, AW, H, k)
    m = karis(rgb("#d8c49c"), rgb(k), .3); rc(e, 640, 1150, 730, 1402, m); rc(e, 654, 1010, 716, 1156, m); kubbe(e, 685, 1012, 32, m); ln(e, [(685, 985), (685, 950)], m, 5); el(e, 685, 1060, 22, 22, "#efe3c6"); ln(e, [(685, 1060), (685, 1046)], k, 4); ln(e, [(685, 1060), (696, 1064)], k, 4); [kemer(e, x, 1190, 1260, 13, p[6]) for x in (664, 706)]; kemer(e, 685, 1290, 1402, 22, _k(p, 2)); [rc(e, x, 1270, x + 26, 1402, m) for x in (610, 734)]
    c, f, kc = _yer(p, t); [kisi(f, x, YER + 8, 1.0, kc, "kalpak", "omuz", "#cfd6dc") for x in (80, 180, 280)] if olay else None
    if olay: kisi(f, 560, YER + 8, 1.3, kc, "kepi", "tabanca", "#b3262e", -1)
    [kisi(f, x, YER + 8, .98, kc, tp, "", r, -1) for x, tp, r in ((800, "kepi", "#b3262e"), (890, "kadin", "#efe3c6"), (980, "kepi", "#b3262e"), (1080, "kadin", "#c98a2b"))]
    return [Katman(bitir(_uzak(p, t, 1130, 80)), 4), Katman(bitir(b), 8), Katman(bitir(c), 16)]
def s_rihtimsakin(p, t): return s_rihtim(p, t, False)
def s_konakbayrak(p, t):
    """İzmir Hükûmet Konağı'na çekilen bayrak."""
    b, e, k = _orta(p, t, 1300); yapi(e, p, 200, 1040, 1170, p[6]); bayrak(e, 620, 1000, 130, 96); c, f, kc = _yer(p, t); binici(f, 240, 1366, 1.15, kc, "kalpak"); [kisi(f, x, YER + 8, 1.0, kc, tp, "", r, -1) for x, tp, r in ((820, "kepi", "#b3262e"), (910, "kadin", "#efe3c6"), (1000, "efe", "#c98a2b"), (1100, "kadin", "#c98a2b"))]; return [Katman(bitir(_uzak(p, t)), 4), Katman(bitir(b), 8), Katman(bitir(c), 16)]
def s_kilic(p, t):
    """Kadife üstünde Buhara kılıcı."""
    b, e, kk = _oda(p, t); c, f, kc = _yer(p, t); pg(f, [(240, 1300), (1000, 1300), (1050, YER + 8), (190, YER + 8)], karis(rgb("#7c1f27"), rgb(kc), .15)); al = "#e0b040"; P = [(330 + i * 26, 1262 - 150 * math.sin(i / 22 * 1.9) + i * 3) for i in range(23)]
    ln(f, P, "#dfe5ea", 24); ln(f, [(x, y + 7) for x, y in P], "#9aa7b2", 6); x, y = P[0]; ln(f, [(x - 34, y - 44), (x + 40, y + 32)], al, 13); ln(f, [(x, y), (x - 74, y + 62)], "#3a2118", 26); el(f, x - 80, y + 68, 19, 19, al); [ln(f, [(x - 20 - 14 * i, y + 4 + 12 * i), (x - 6 - 14 * i, y + 20 + 12 * i)], al, 4) for i in range(4)]; return [Katman(bitir(b), 5), Katman(bitir(c), 9)]
def s_mac(p, t):
    """1920'ler futbol sahası: iki takım, top, tribün."""
    b, e, k = _orta(p, t, 1290); rc(e, 0, 1180, AW, 1300, _u(p, 1, 0)); r = random.Random(t); [el(e, x, y, 11, 13, karis(rgb(k), rgb("#e2bf9c"), .35)) for y in (1196, 1226, 1256) for x in range(int(10 + y % 20), AW, 34)]; ln(e, [(0, 1286), (AW, 1286)], "#efe3c6", 6)
    c, f, kc = _yer(p, t); ye = karis(rgb("#3f7a45"), rgb(kc), .3); rc(f, 0, YER - 40, AW, YER + 16, ye); ln(f, [(0, YER - 14), (AW, YER - 14)], "#e6efe0", 4); [ln(f, q, "#efe3c6", 9) for q in ([(60, YER - 20), (60, 1200), (190, 1200)], [(190, YER - 34), (190, 1200)])]
    def oyuncu(x, z, ren, y): q = lambda *a: [(x + y * z * u, YER - 8 + z * v) for u, v in a]; ln(f, q((-6,-80),(-26,-40),(-40,-4)), "#e2bf9c", 13 * z); ln(f, q((8,-80),(36,-52),(62,-26)), "#e2bf9c", 13 * z); pg(f, q((-24,-104),(24,-104),(30,-62),(-26,-62)), "#efe9dc"); pg(f, q((-26,-168),(26,-168),(24,-100),(-24,-100)), ren); ln(f, q((-22,-160),(-52,-120)), ren, 13 * z); ln(f, q((22,-160),(50,-128)), ren, 13 * z); el(f, *q((4,-190))[0], 15 * z, 17 * z, "#e2bf9c")
    oyuncu(420, 1.2, "#1c1c22", 1); oyuncu(660, 1.2, "#35608f", -1); oyuncu(900, 1.05, "#1c1c22", -1); oyuncu(1100, 1.05, "#35608f", -1); el(f, 540, YER - 24, 19, 19, "#8a5526"); return [Katman(bitir(_uzak(p, t)), 4), Katman(bitir(b), 8), Katman(bitir(c), 16)]
def s_bogaz(p, t):
    """Dağ geçidinde ilerleyen tabur, tepelerde bir avuç nişancı."""
    a, d = tuval(); k0 = _k(p, 0); pg(d, [(0, 1000), (180, 960), (380, 1130), (520, 1290), (720, 1290), (860, 1120), (1060, 950), (AW, 1000), (AW, H), (0, H)], k0); b, e = tuval(); k = _k(p, 1); [(ln(e, [(x + 8, 1300), (x + 8, 1216)], k, 4), el(e, x, 1236, 10, 11, k), el(e, x, 1274, 15, 28, k)) for x in range(410, 850, 27)]; rc(e, 0, 1296, AW, H, k)
    c, f = tuval(); kc = _k(p, 2); pg(f, [(0, 1130), (150, 1150), (300, 1270), (400, YER + 16), (0, YER + 16)], kc); pg(f, [(AW, 1110), (1080, 1140), (940, 1260), (850, YER + 16), (AW, YER + 16)], kc); _zemin(f, p, t); [kisi(f, x, y, .82, kc, tp, "nisan", r, s2) for x, y, tp, r, s2 in ((70, 1144, "efe", "#b3262e", 1), (200, 1194, "efe", "#c98a2b", 1), (1170, 1128, "efe", "#c98a2b", -1), (1040, 1180, "efe", "#b3262e", -1))]
    return [Katman(bitir(a), 5), Katman(bitir(b), 10), Katman(bitir(c), 20)]
def s_kilavuz(p, t):
    """Dağ yolunda birliğin önünde yürüyen kılavuz kadın."""
    b, e, k = _orta(p, t); [cam(e, x, 1300, z, k) for x, z in ((70, 1.1), (210, .9), (1010, 1.0), (1160, 1.2))]; c, f, kc = _yer(p, t); kadin(f, 800, YER + 8, 1.35, kc, "#b3262e"); [kisi(f, x, YER + 8, 1.02, kc, "kepi", "omuz", "#8fa3b8") for x in (110, 230, 350, 470, 590)]; return [Katman(bitir(_uzak(p, t, 1080, 190)), 4), Katman(bitir(b), 9), Katman(bitir(c), 20)]
def s_ceteayse(p, t):
    """Efelerin ortasında silahlı kadın."""
    b, e, k = _orta(p, t); [kisi(e, x, 1300, .55, k, "efe", "omuz", _u(p, 1, 2, .3)) for x in (60, 170, 290, 950, 1070, 1180)]; c, f, kc = _yer(p, t); kisi(f, 620, YER + 8, 1.55, kc, "kadin", "omuz", "#b3262e"); [kisi(f, x, YER + 8, 1.15, kc, "efe", "yer" if i % 2 else "omuz", r, y) for i, (x, r, y) in enumerate(((210, "#c98a2b", 1), (390, "#35a3b0", 1), (850, "#c98a2b", -1), (1030, "#7d3a78", -1)))]
    return [Katman(bitir(_uzak(p, t)), 4), Katman(bitir(b), 9), Katman(bitir(c), 16)]
def s_baskin(p, t):
    """Karargâh binasına hücum; en önde bir kadın."""
    b, e, k = _orta(p, t, 1300); yapi(e, p, 640, 1180, 1170, p[6]); [rc(e, x, 1366, x + 84, 1402, "#8f7a58") for x in (560, 1160)]; c, f, kc = _yer(p, t); kisi(f, 500, YER + 8, 1.5, kc, "kadin", "nisan", "#b3262e"); [kisi(f, x, YER + 8, 1.02, kc, tp, "nisan" if i % 2 else "omuz", r) for i, (x, tp, r) in enumerate(((80, "efe", "#c98a2b"), (190, "kalpak", "#b3262e"), (310, "efe", "#35a3b0")))]
    return [Katman(bitir(_uzak(p, t)), 4), Katman(bitir(b), 8), Katman(bitir(c), 20)]
def s_karargah(p, t):
    """Çadırlı ordugâh, komutan ve askerler."""
    b, e, k = _orta(p, t); [pg(e, [(x - 76, 1330), (x, 1190), (x + 76, 1330)], k) for x in (110, 300, 900, 1090)]; [pg(e, [(x - 20, 1330), (x, 1250), (x + 20, 1330)], p[6]) for x in (110, 300, 900, 1090)]; c, f, kc = _yer(p, t); bayrak(f, 800, 1090, 110, YER - 1082); kisi(f, 600, YER + 8, 1.5, kc, "kalpak", "", "#ffc247"); [kisi(f, x, YER + 8, 1.0, kc, "kepi", "omuz", "#7a6a3c", y) for x, y in ((180, 1), (300, 1), (420, 1), (960, -1), (1080, -1))]
    return [Katman(bitir(_uzak(p, t)), 4), Katman(bitir(b), 9), Katman(bitir(c), 15)]
def s_resmibina(p, t):
    """Resmî bina önünde subaylar."""
    b, e, k = _orta(p, t, 1300); yapi(e, p, 200, 1040, 1160, p[6]); c, f, kc = _yer(p, t); [kisi(f, x, YER + 8, z, kc, tp, "", "#ffc247", y) for x, z, tp, y in ((150, 1.05, "kalpak", 1), (280, 1.05, "kalpak", 1), (400, 1.3, "kalpak", 1), (850, 1.05, "kalpak", -1), (980, 1.05, "kalpak", -1), (1100, 1.05, "kalpak", -1))]; return [Katman(bitir(_uzak(p, t)), 4), Katman(bitir(b), 8), Katman(bitir(c), 14)]
def s_kordon(p, t): return s_rihtim(p, t, None)
BILIM = 1                                                                    # Osmanlı Tarihi 1-3 ve bilim insanları
def s_bizans(p, t):
    """Bizans saflarına karşı akıncılar."""
    b, e, k = _orta(p, t); [atli(e, x, 1256, .6, k, i % 2 == 0, i % 2 == 1, "#c8202f") for i, x in enumerate((60, 230, 400, 570))]; c, f, kc = _yer(p, t); [atli(f, x, 1364, 1.2, kc, i != 1, i == 1, "#c8202f") for i, x in enumerate((130, 430, 690))]; g, h = tuval()
    for x in (900, 990, 1080, 1170): kisi(h, x, YER + 8, 1.08, kc, "kepi", "", "#8b95a0", -1); ln(h, [(x + 34, YER + 8), (x + 34, 1120)], kc, 6); pg(h, [(x + 25, 1124), (x + 34, 1088), (x + 43, 1124)], "#c9ced3"); el(h, x - 12, 1290, 36, 50, "#7d3a78"); el(h, x - 12, 1290, 27, 40, "#d8a531"); el(h, x - 12, 1290, 11, 16, "#7d3a78")
    return [Katman(bitir(_uzak(p, t)), 5), Katman(bitir(b), 20, 3), Katman(bitir(g), 8), Katman(bitir(c), 34, 5)]
def s_yeniceri(p, t):
    """Ak börklü yeniçeri safı ve sancak."""
    b, e, k = _orta(p, t); [cadir(e, x, 1306, .85, k, p[6]) for x in (110, 330, 900, 1130)]; c, f, kc = _yer(p, t); ln(f, [(620, YER + 8), (620, 1000)], kc, 9); pg(f, [(620, 1004), (800, 1030), (770, 1066), (800, 1106), (620, 1112)], "#c8202f")
    for i, x in enumerate((90, 220, 350, 480, 760, 890, 1020, 1150)): kisi(f, x, YER + 8, 1.12, kc, "kepi", "omuz" if i % 2 else "yer", kc, 1 if x < 620 else -1); y = 1 if x < 620 else -1; pg(f, [(x - 20, 1174), (x - 18, 1126), (x + 18, 1126), (x + 20, 1174)], "#efe9dc"); pg(f, [(x - y * 6, 1126), (x - y * 34, 1130), (x - y * 38, 1212), (x - y * 20, 1206)], "#efe9dc")
    return [Katman(bitir(_uzak(p, t)), 5), Katman(bitir(b), 9), Katman(bitir(c), 15)]
def s_alim(p, t):
    """Kandil ışığında çalışan bilgin: rahle, kitaplar, usturlap."""
    b, e, kk = _oda(p, t); rc(e, 760, 1070, 1170, 1090, kk); rc(e, 760, 1190, 1170, 1206, kk); r = random.Random(t); x = 776
    for y in (1070, 1190):
        x = 776
        while x < 1140: w, h = r.randint(16, 30), r.randint(62, 92); rc(e, x, y - h, x + w, y, karis(rgb(r.choice(("#a3392d", "#c98a2b", "#2f7f88", "#6b4a7d", "#8a7a52"))), rgb(kk), .3)); x += w + 4
    c, f, kc = _yer(p, t); kisi(f, 330, YER + 8, 1.55, kc, "sarik", "", "#35a3b0"); ah = karis(rgb("#8a5a34"), rgb(kc), .2); rc(f, 430, 1290, 860, 1314, ah); [rc(f, u, 1312, u + 24, YER + 8, ah) for u in (456, 810)]; ln(f, [(356, 1160), (430, 1232), (510, 1262)], kc, 20)
    pg(f, [(600, 1286), (490, 1272), (490, 1244), (600, 1262)], "#efe3c6"); pg(f, [(600, 1286), (710, 1272), (710, 1244), (600, 1262)], "#dccca4"); al = "#e0b040"; el(f, 780, 1236, 48, 48, al); el(f, 780, 1236, 36, 36, karis(rgb(al), rgb(kc), .55)); [ln(f, [(780 - 34 * math.cos(q), 1236 - 34 * math.sin(q)), (780 + 34 * math.cos(q), 1236 + 34 * math.sin(q))], al, 5) for q in (.5, 1.7)]; el(f, 780, 1184, 8, 8, al)
    el(f, 966, 1284, 62, 62, karis(rgb(_k(p, 1)), rgb(p[6]), .32)); rc(f, 954, 1310, 978, YER + 8, kc); pg(f, [(934, 1310), (998, 1310), (986, 1330), (946, 1330)], kc); pg(f, [(952, 1306), (966, 1258), (980, 1306)], p[6]); return [Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_dagolcu(p, t):
    """Dağın tepesinden ufkun açısını ölçen bilgin."""
    a, d = tuval(); tepe(d, 1240, 26, _k(p, 0), t); rc(d, 0, 1262, AW, H, _k(p, 0)); b, e = tuval(); k = _k(p, 1); pg(e, [(0, 1402), (120, 1300), (300, 1120), (400, 1060), (520, 1060), (640, 1190), (800, 1330), (930, 1402)], k); rc(e, 0, 1396, AW, H, k); kisi(e, 440, 1066, .82, _k(p, 2), "sarik", "", "#35a3b0"); c, f, kc = _yer(p, t); g, h = tuval(); al = "#ffc247"
    q = (520, 940); [ln(h, [(q[0] + 40 * i, q[1] + m * i), (q[0] + 40 * i + 22, q[1] + m * i + m * .55)], al, 5) for m, n in ((0, 17), (18, 17)) for i in range(n)]; ln(h, [(q[0] + 250 * math.cos(w), q[1] + 250 * math.sin(w)) for w in [i * .053 for i in range(9)]], al, 5); el(h, *q, 24, 24, al); el(h, *q, 15, 15, k); ln(h, [(q[0], q[1] + 20), (q[0], 1062)], _k(p, 2), 7)
    return [Katman(bitir(a), 3), Katman(bitir(b), 9), Katman(bitir(g), 9), Katman(bitir(c), 16)]
def s_gumusfil(p, t):
    """Gümüş yüklü fil ve hediyeyi geri çeviren bilgin."""
    b, e, k = _orta(p, t); _surlar(e, 1300, _u(p, 1, 0), p[6]); rc(e, 0, 1296, AW, 1330, k); c, f, kc = _yer(p, t); fil(f, 760, YER + 6, 1.15, kc, "#b3262e", False); g = "#dfe5ea"
    for x in (690, 790): rc(f, x, 1060, x + 84, 1118, "#6b4024"); [el(f, x + 14 + 19 * i, 1054 - 8 * (i % 2), 13, 10, g) for i in range(4)]
    kisi(f, 260, YER + 8, 1.4, kc, "sarik", "", "#35a3b0"); ln(f, [(284, 1184), (352, 1160)], kc, 18); el(f, 360, 1156, 10, 12, "#e2bf9c"); return [Katman(bitir(_uzak(p, t)), 4), Katman(bitir(b), 8), Katman(bitir(c), 16)]
def s_sekstant(p, t):
    """Semerkant rasathanesi: dev yay ve gözlemciler."""
    a, d = tuval(); r = random.Random(t); [el(d, r.uniform(0, AW), r.uniform(500, 1080), r.uniform(2, 5), r.uniform(2, 5), "#fff3cf") for _ in range(70)]; tepe(d, 1190, 50, _k(p, 0), t); rc(d, 0, 1240, AW, H, _k(p, 0)); b, e = tuval(); m = karis(rgb("#c9a878"), rgb(_k(p, 1)), .35); k = _k(p, 1); rc(e, 0, 1330, AW, H, k)
    pg(e, [(300, 1402), (300, 1080), (420, 1080), (420, 1160)] + [(420 + 480 * math.sin(w), 1400 - 250 * math.cos(w)) for w in [i * .131 for i in range(13)]] + [(900, 1402)], m); ln(e, [(330 + 530 * math.sin(w), 1396 - 320 * math.cos(w)) for w in [i * .118 for i in range(13)]], "#e0b040", 12); [ln(e, [(330 + 520 * math.sin(w), 1396 - 312 * math.cos(w)), (330 + 552 * math.sin(w), 1396 - 338 * math.cos(w))], "#efe3c6", 4) for w in [i * .13 for i in range(1, 11)]]
    [kemer(e, x, 1290, 1402, 24, _k(p, 2)) for x in (480, 580, 680, 780)]; c, f, kc = _yer(p, t); kisi(f, 170, YER + 8, 1.3, kc, "sarik", "", "#35a3b0"); ln(f, [(192, 1190), (262, 1110)], kc, 17); [kisi(f, x, YER + 8, 1.05, kc, "sarik", "", rr, -1) for x, rr in ((990, "#c98a2b"), (1100, "#35a3b0"))]; return [Katman(bitir(a), 3), Katman(bitir(b), 9), Katman(bitir(c), 16)]
def s_kutuphane(p, t):
    """Yüksek kitap rafları arasında bir okur."""
    b, e, kk = _oda(p, t, 960); r = random.Random(t)
    for y in (1060, 1172, 1284, 1396):
        x = 30
        while x < AW - 30:
            w, h = r.randint(16, 34), r.randint(62, 94); r.random() > .06 and rc(e, x, y - h, x + w, y, karis(rgb(r.choice(("#a3392d", "#c98a2b", "#2f7f88", "#6b4a7d", "#8a7a52", "#4b6e8c"))), rgb(kk), .32)); x += w + 4
        rc(e, 0, y, AW, y + 12, kk)
    c, f, kc = _yer(p, t); kisi(f, 520, YER + 8, 1.55, kc, "sarik", "", "#35a3b0"); ln(f, [(544, 1160), (610, 1206), (660, 1180)], kc, 19); pg(f, [(640, 1196), (690, 1206), (740, 1180), (734, 1146), (690, 1168), (640, 1158)], "#efe3c6"); ln(f, [(900, YER + 8), (980, 1010)], "#8a5a34", 12); ln(f, [(980, YER + 8), (1060, 1010)], "#8a5a34", 12); [ln(f, [(912 + 11 * i, 1350 - 52 * i), (992 + 11 * i, 1350 - 52 * i)], "#8a5a34", 9) for i in range(7)]; return [Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_kanunsaz(p, t):
    """Sarayda kanun çalan bilgin ve dinleyenler."""
    b, e, kk = _oda(p, t); [kemer(e, x, 1070, 1402, 80, kk) for x in (130, 1110)]; c, f, kc = _yer(p, t); al = "#c98a2b"; rc(f, 380, 1364, 860, YER + 8, karis(rgb("#7c1f27"), rgb(kc), .2)); q = lambda *a: [(610 + 1.3 * u, 1366 + 1.3 * v) for u, v in a]
    pg(f, q((-80,0),(-60,-34),(-26,-52),(-28,-120),(-14,-132),(14,-132),(28,-120),(26,-52),(60,-34),(80,0)), kc); el(f, *q((2,-150))[0], 18, 22, "#e2bf9c"); el(f, *q((2,-170))[0], 30, 17, "#f0e6d0"); pg(f, q((-9,-176),(-7,-192),(11,-192),(13,-176)), "#35a3b0"); pg(f, [(480, 1300), (760, 1300), (700, 1346), (480, 1346)], al); [ln(f, [(490, 1306 + 6 * i), (752 - 9 * i, 1306 + 6 * i)], "#efe3c6", 2.5) for i in range(7)]; ln(f, [(588, 1230), (560, 1300)], kc, 15); ln(f, [(640, 1230), (664, 1300)], kc, 15)
    [kisi(f, x, YER + 8, 1.12, kc, "sarik", "", rr, y) for x, rr, y in ((130, "#c8202f", 1), (260, "#6f8f3a", 1), (980, "#c98a2b", -1), (1110, "#35a3b0", -1))]; return [Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_ay(p, t):
    """Ay'ın evreleri ve onları izleyen bilgin."""
    a, d = tuval(); r = random.Random(t); [el(d, r.uniform(0, AW), r.uniform(560, 1180), r.uniform(2, 4), r.uniform(2, 4), "#fff3cf") for _ in range(60)]; ar = karis(rgb(p[0]), rgb(p[1]), .55); ko = karis(rgb(ar), rgb("#8fa3b8"), .3)
    for i, x in enumerate((130, 335, 560, 785, 990)): R = 52 + 22 * (2 - abs(i - 2)); y = 1050 - 30 * (2 - abs(i - 2)); el(d, x, y, R, R, ko); f0 = (.28, .5, 1, .5, .28)[i]; sg = 1 if i <= 2 else -1; pg(d, [(x + sg * R * math.cos(q), y + R * math.sin(q)) for q in [-1.571 + j * .1309 for j in range(25)]] + [(x - sg * R * (2 * f0 - 1) * math.cos(q), y + R * math.sin(q)) for q in [1.571 - j * .1309 for j in range(25)]], "#f6e7c1")
    tepe(d, 1250, 40, _k(p, 0), t); rc(d, 0, 1290, AW, H, _k(p, 0)); c, f, kc = _yer(p, t); kisi(f, 620, YER + 8, 1.3, kc, "sarik", "", "#35a3b0"); ln(f, [(644, 1190), (706, 1124)], kc, 17); return [Katman(bitir(a), 4), Katman(bitir(c), 14)]
def s_gokkusagi(p, t):
    """Tepede gökkuşağı ve onu inceleyen bilgin."""
    a, d = tuval(); [el(d, 640, 1330, 520 - 26 * i, 420 - 26 * i, karis(rgb(co), rgb(p[1]), .25)) for i, co in enumerate(("#c8202f", "#e08a2e", "#f0cf4a", "#5fa35a", "#3f8fc0", "#6b4a9d"))]; el(d, 640, 1330, 364, 264, p[1]); b, e = tuval(); tepe(e, 1230, 60, _k(p, 0), t); rc(e, 0, 1290, AW, H, _k(p, 0)); c, f, kc = _yer(p, t); kisi(f, 330, YER + 8, 1.35, kc, "sarik", "", "#35a3b0"); ln(f, [(354, 1186), (420, 1120)], kc, 17); return [Katman(bitir(a), 3), Katman(bitir(b), 6), Katman(bitir(c), 14)]
def s_kuyruklu(p, t):
    """İstanbul üzerinde kuyruklu yıldız."""
    a, d = tuval(); r = random.Random(t); [el(d, r.uniform(0, AW), r.uniform(520, 1100), r.uniform(2, 4), r.uniform(2, 4), "#fff3cf") for _ in range(50)]; [pg(d, [(860, 860 - w), (870, 860 + w), (240 - w, 1040 + 3 * w), (200, 1000 - 2 * w)], karis(rgb(p[0]), rgb("#ffe9b0"), m)) for w, m in ((34, .18), (22, .36), (11, .62))]; el(d, 864, 860, 36, 36, "#ffe9b0"); el(d, 864, 860, 24, 24, "#fffaf0")
    b, e = tuval(); k = _k(p, 1); pg(e, [(0, 1300), (0, 1240), (300, 1190), (640, 1170), (980, 1200), (AW, 1240), (AW, 1300)], k); camii(e, 360, 1204, .66, k, p[6], 4); camii(e, 860, 1200, .56, k, p[6]); su(e, 1296, rgb(k), rgb(p[2]), t); c, f, kc = _yer(p, t); [kisi(f, x, YER + 8, 1.08, kc, "sarik", "", rr, y) for x, rr, y in ((150, "#35a3b0", 1), (270, "#c98a2b", 1), (1040, "#c8202f", -1))]; return [Katman(bitir(a), 3), Katman(bitir(b), 8), Katman(bitir(c), 15)]
def s_mekaniksaat(p, t):
    """Dişlileri görünen büyük mekanik saat."""
    b, e, kk = _oda(p, t); [kemer(e, x, 1080, 1402, 70, kk) for x in (120, 1120)]; c, f, kc = _yer(p, t); ah = karis(rgb("#7a4a28"), rgb(kc), .15); al = "#e0b040"; rc(f, 440, 1010, 800, YER + 8, ah); pg(f, [(410, 1014), (620, 950), (830, 1014)], ah); rc(f, 470, 1240, 770, 1380, karis(rgb(ah), rgb(kc), .6)); el(f, 620, 1126, 104, 104, al); el(f, 620, 1126, 90, 90, "#f3e8cd"); [ln(f, [(620 + 70 * math.sin(i * .5236), 1126 - 70 * math.cos(i * .5236)), (620 + 82 * math.sin(i * .5236), 1126 - 82 * math.cos(i * .5236))], "#2a1d14", 5) for i in range(12)]; ln(f, [(620, 1126), (580, 1086)], "#2a1d14", 9); ln(f, [(620, 1126), (636, 1056)], "#2a1d14", 6); ln(f, [(620, 1126), (690, 1140)], "#b3262e", 3.5)
    cark(f, 550, 1310, 48, al, ah); cark(f, 640, 1326, 36, "#c98a2b", ah, 10, .2); cark(f, 712, 1296, 42, al, ah, 11, .1); kisi(f, 260, YER + 8, 1.35, kc, "sarik", "", "#35a3b0"); ln(f, [(284, 1184), (380, 1200)], kc, 17); return [Katman(bitir(b), 5), Katman(bitir(c), 11)]
def s_roket(p, t, inis=False):
    """Sarayburnu'nda yedi kollu fişek (inis=True: kanatlarla denize iniş)."""
    b, e = tuval(); k = _k(p, 1); pg(e, [(0, 1300), (0, 1220), (240, 1180), (520, 1190), (700, 1250), (760, 1300)], k); [ucgen_kule(e, x, 1210, w, h, k, k) for x, w, h in ((180, 24, 110), (330, 30, 150), (450, 20, 90))]; rc(e, 120, 1150, 520, 1230, k); [rc(e, x, 1176, x + 16, 1200, p[6]) for x in range(140, 500, 48)]; su(e, 1296, rgb(k), rgb(p[2]), t); c, f = tuval(); kc = _k(p, 2); gemi(f, 260, 1366, .62, kc, "#efe3c6"); g, h = tuval(); q = lambda *a: [(860 + u, (1010 if inis else 960) + v) for u, v in a]; te = "#e2bf9c"
    if inis: [pg(h, q((0,-40), (sg * 70,-110), (sg * 210,-96), (sg * 250,-40), (sg * 170,-52), (sg * 120,-14), (sg * 60,-16)), "#8a5a34") for sg in (-1, 1)]
    else: [(rc(h, 860 + u - 11, 960 + 20, 860 + u + 11, 960 + 150, "#b3262e" if i % 2 else "#e0b040"), pg(h, q((u-11,20), (u,-6), (u+11,20)), "#efe3c6"), pg(h, q((u-10,150), (u,150 + 70 + 24 * (i % 3)), (u+10,150)), "#ffc247")) for i, u in enumerate(range(-72, 73, 24))]
    pg(h, q((-22,-80), (22,-80), (26,30), (-26,30)), kc); el(h, *q((0,-100))[0], 17, 20, te); el(h, *q((0,-118))[0], 27, 15, "#f0e6d0"); [ln(h, q((sg * 18,-70), (sg * 60,-40 if not inis else -90)), kc, 13) for sg in (-1, 1)]; ln(h, q((-10,28), (-16,80 if inis else 26)), kc, 14); ln(h, q((10,28), (16,80 if inis else 26)), kc, 14)
    K = [Katman(bitir(_sudenis(p, t)), 3), Katman(bitir(b), 6)]; inis or K.append(Katman(duman(860, 1230, 30, karis(rgb("#d9d2c4"), rgb(p[1]), .4), t), 16)); return K + [Katman(bitir(g), 14, 3), Katman(bitir(c), 20, 4), Katman(bitir(_deniz(p, t)), 24, 5)]
def s_inis(p, t): return s_roket(p, t, True)
MODERN = 1                                                                   # Çağdaş bilim insanları; insanlar "sac" (şapkasız) tipi
def _yaz(f, x, y, s, b, c, font="fontlar/Bitter.ttf"): w = ImageFont.truetype(font, b * S); w.set_variation_by_axes([650]); f.text((x * S, y * S), s, font=w, fill=c, anchor="mm")
def s_tahta(p, t, soz=None):
    """Derslik: kara tahta, hoca ve öğrenciler."""
    b, e, kk = _oda(p, t); th = karis(rgb("#1f4a3c"), rgb(_k(p, 1)), .2); rc(e, 250, 1052, 1010, 1312, karis(rgb("#8a5a34"), rgb(kk), .25)); rc(e, 266, 1068, 994, 1296, th); te = "#e9efe4"
    if soz: _yaz(e, 660, 1180, soz, 96, te)
    else:
        ln(e, [(320, 1240), (420, 1100), (520, 1240), (320, 1240)], te, 5); ln(e, [(420, 1100), (420, 1240)], te, 3); _yaz(e, 660, 1130, "a² + b² = c²", 46, te); _yaz(e, 660, 1210, "x·y + x²", 46, te)
        ln(e, [(830, 1250), (960, 1250)], te, 4); ln(e, [(840, 1262), (840, 1100)], te, 4); ln(e, [(844 + 6 * i, 1246 - .0062 * (6 * i) ** 2 * 1.4) for i in range(20)], "#ffc247", 6)
    c, f, kc = _yer(p, t); kisi(f, 180, YER + 8, 1.4, kc, "sac", ""); ln(f, [(206, 1176), (300, 1160)], kc, 18); g, h = tuval(); [(el(h, x, 1352, 22, 26, karis(rgb(kc), rgb("#3a2616"), .5)), pg(h, [(x - 46, 1420), (x - 34, 1382), (x + 34, 1382), (x + 46, 1420)], kc)) for x in (420, 560, 700, 840, 980, 1110)]
    return [Katman(bitir(b), 6), Katman(bitir(c), 11), Katman(bitir(g), 17)]
def s_tahtaturkce(p, t): return s_tahta(p, t, "TÜRKÇE")
def _cifte(f, x, y, z, k, al, pilot=True):
    """Çift kanatlı pervaneli uçak, sağa bakar."""
    q = lambda *a: [(x + z * u, y + z * v) for u, v in a]
    pg(f, q((-210, -16), (-190, -34), (60, -44), (130, -34), (140, 0), (120, 30), (20, 34), (-190, 4)), al); pg(f, q((-214, -14), (-236, -92), (-190, -86), (-160, -26)), al); pg(f, q((-250, -20), (-150, -20), (-160, -8), (-244, -8)), k)
    pg(f, q((-60, -128), (118, -128), (112, -112), (-56, -112)), k); pg(f, q((-50, 26), (100, 26), (94, 42), (-46, 42)), k); [ln(f, q((a, -114), (b, 28)), k, 6 * z) for a, b in ((-36, -28), (88, 80))]; ln(f, q((-36, -112), (80, 28)), k, 2.5 * z)
    ln(f, q((10, 34), (24, 74)), k, 8 * z); ln(f, q((60, 34), (24, 74)), k, 8 * z); el(f, *q((24, 82))[0], 24 * z, 24 * z, "#1c1c22"); el(f, *q((24, 82))[0], 9 * z, 9 * z, "#9aa3ab"); ln(f, q((-196, 4), (-206, 24)), k, 7 * z)
    if pilot: el(f, *q((-30, -58))[0], 15 * z, 17 * z, "#e2bf9c"); pg(f, q((-47, -56), (-45, -76), (-30, -82), (-14, -72), (-14, -62)), "#6b4024")
    pg(f, q((-54, -40), (-46, -50), (-10, -50), (-4, -42)), "#3a2616"); el(f, *q((146, -16))[0], 10 * z, 14 * z, "#c98a2b"); pg(f, q((148, -96), (156, -96), (154, 64), (146, 64)), "#d9d2c4"); pg(f, q((-140, -32), (-102, -34), (-102, 4), (-140, 6)), "#f3ede0"); pg(f, q((-134, -26), (-108, -28), (-108, -2), (-134, 0)), "#c8202f")
def s_ucak(p, t):
    """Kıyı üzerinde uçan çift kanatlı uçak, aşağıda bakanlar."""
    b, e = tuval(); k = _k(p, 1); _bulut(e, 240, 1010, 1.0, karis(rgb(p[1]), rgb("#efe3c6"), .28)); _bulut(e, 1010, 1130, .8, karis(rgb(p[1]), rgb("#efe3c6"), .22)); g, h = tuval(); _cifte(h, 640, 1090, 1.25, _k(p, 2), karis(rgb("#cfc4ac"), rgb(p[1]), .15)); d, a = tuval(); tepe(a, 1290, 40, k, t + 1); rc(a, 0, 1330, AW, H, k); [(rc(a, x, 1258, x + 60, 1330, _u(p)), pg(a, [(x - 8, 1260), (x + 30, 1232), (x + 68, 1260)], _u(p)), rc(a, x + 22, 1282, x + 40, 1304, p[6])) for x in (930, 1010, 1100)]
    c, f, kc = _yer(p, t); [kisi(f, x, YER + 8, .9, kc, tp, "", r, 1) for x, tp, r in ((90, "sac", ""), (180, "kepi", "#8b7a4a"), (270, "sac", ""))]; ln(f, [(106, 1250), (150, 1196)], kc, 12); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 5), Katman(bitir(d), 8), Katman(bitir(c), 13), Katman(bitir(g), 42, 9)]
def s_hangar(p, t):
    """Atölyede yapılan uçak ve ustalar."""
    b, e, kk = _oda(p, t); [ln(e, [(x, 1402), (x, 1080)], kk, 16) for x in (60, 1180)]; [ln(e, [(x, 1034), (x + 100, 1084), (x + 200, 1034)], kk, 8) for x in range(20, 1200, 200)]; [(ln(e, [(x, 1034), (x, 1070)], kk, 4), pg(e, [(x - 26, 1090), (x, 1066), (x + 26, 1090)], p[6])) for x in (330, 910)]; c, f, kc = _yer(p, t); _cifte(f, 640, 1294, 1.3, karis(rgb("#8a5a34"), rgb(kc), .15), karis(rgb("#d6c49a"), rgb(kc), .15), False); kisi(f, 200, YER + 8, 1.2, kc, "sac", ""); ln(f, [(222, 1208), (300, 1230), (346, 1214)], kc, 16)
    kisi(f, 1020, YER + 8, 1.1, kc, "kepi", "", "#5b6b7a", -1); ln(f, [(1000, 1222), (930, 1244)], kc, 15); rc(f, 900, 1360, 990, YER + 8, "#8a5526"); rc(f, 1090, 1330, 1180, YER + 8, karis(rgb("#8a5526"), rgb(kc), .3)); return [Katman(bitir(b), 5), Katman(bitir(c), 11)]
def s_ada(p, t):
    """Tutsak adası: baraka, gözcü kulesi ve uzaklaşan kayık."""
    b, e = tuval(); k = _k(p, 1); pg(e, [(560, 1330), (640, 1262), (800, 1216), (1000, 1210), (1180, 1250), (AW, 1290), (AW, 1330)], k); [(rc(e, x, 1176, x + 110, 1236, _u(p)), pg(e, [(x - 12, 1180), (x + 55, 1142), (x + 122, 1180)], _k(p, 2)), rc(e, x + 40, 1194, x + 62, 1216, p[6])) for x in (800, 940)]; [ln(e, [(x, 1250), (x2, 1100)], _k(p, 2), 7) for x, x2 in ((1080, 1096), (1160, 1144))]; rc(e, 1084, 1060, 1156, 1106, _k(p, 2)); pg(e, [(1070, 1064), (1120, 1030), (1170, 1064)], _k(p, 2)); pg(e, [(1084, 1076), (1084, 1092), (560, 1250), (420, 1210)], karis(rgb(p[1]), rgb(p[6]), .3)); el(e, 1090, 1084, 11, 11, p[6]); su(e, 1318, rgb(k), rgb(p[2]), t)
    c, f = tuval(); kc = _k(p, 2); pg(f, [(150, 1330), (470, 1330), (420, 1376), (200, 1376)], kc); [(pg(f, [(x - 26, 1336), (x - 20, 1272), (x + 20, 1272), (x + 26, 1336)], kc), el(f, x + 2, 1252, 15, 18, "#e2bf9c"), pg(f, [(x - 16, 1250), (x - 12, 1230), (x + 14, 1230), (x + 18, 1246)], "#4b3a2a")) for x in (250, 370)]; ln(f, [(370, 1292), (330, 1310), (520, 1392)], kc, 8); return [Katman(bitir(_uzak(p, t, 1180)), 3), Katman(bitir(b), 6), Katman(bitir(c), -26, 4), Katman(bitir(_deniz(p, t, 1364)), 20, 5)]
BEYAZ = "#dfe3e6"
def _onluk(f, x, y, z, kc, yon=1, renk=None): kisi(f, x, y, z, karis(rgb(BEYAZ), rgb(kc), .12), "sac", "", "", yon); q = lambda *a: [(x + yon * z * u, y + z * v) for u, v in a]; [pg(f, q((u - 9, 0), (u - 9, -50), (u + 9, -50), (u + 12, 0)), kc) for u in (-13, 13)]; pg(f, q((-3, -178), (12, -178), (6, -140)), renk or "#2f5f8a")
def s_mikroskop(p, t):
    """Hekim mikroskop başında."""
    b, e, kk = _oda(p, t); [(rc(e, 700, y, 1150, y + 10, kk), [(rc(e, x, y - h, x + 30, y, karis(rgb(r), rgb(kk), .3)), rc(e, x + 8, y - h - 14, x + 22, y - h, kk)) for x, h, r in zip(range(716, 1130, 48), (56, 40, 64, 48, 58, 44, 60, 50, 42), ("#a3392d", "#c98a2b", "#2f7f88", "#6b4a7d", "#8a7a52", "#4b6e8c", "#a3392d", "#2f7f88", "#c98a2b"))]) for y in (1130, 1236)]
    c, f, kc = _yer(p, t); ah = karis(rgb("#8a5a34"), rgb(kc), .2); rc(f, 420, 1290, 1060, 1314, ah); [rc(f, u, 1312, u + 24, YER + 8, ah) for u in (446, 1010)]; _onluk(f, 330, YER + 8, 1.45, kc); ln(f, [(352, 1170), (430, 1236), (510, 1258)], karis(rgb(BEYAZ), rgb(kc), .25), 20); mt, al = "#c9ced3", "#e0b040"
    rc(f, 540, 1274, 680, 1290, mt); ln(f, [(652, 1280), (672, 1210), (640, 1150)], mt, 18); rc(f, 556, 1236, 662, 1248, mt); ln(f, [(604, 1220), (560, 1110)], al, 26); ln(f, [(610, 1232), (602, 1210)], mt, 14); ln(f, [(560, 1112), (552, 1092)], mt, 18); el(f, 674, 1222, 14, 14, al); rc(f, 780, 1262, 930, 1290, "#a3392d"); rc(f, 790, 1238, 920, 1262, "#2f7f88"); return [Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_klinik(p, t):
    """Hastane odası: yataktaki hasta ve hekim."""
    b, e, kk = _oda(p, t); rc(e, 700, 1064, 900, 1230, karis(rgb(p[1]), rgb(p[6]), .35)); ln(e, [(800, 1064), (800, 1230)], kk, 8); ln(e, [(700, 1146), (900, 1146)], kk, 8); c, f, kc = _yer(p, t); mt = "#9aa3ab"; [ln(f, [(x, YER + 8), (x, y)], mt, 11) for x, y in ((520, 1290), (1120, 1210))]; rc(f, 520, 1322, 1120, 1346, mt); [ln(f, [(1120 + 0 * i, 1224 + 26 * i), (1090, 1224 + 26 * i)], mt, 6) for i in range(4)]; rc(f, 530, 1282, 1112, 1324, BEYAZ); pg(f, [(540, 1290), (560, 1256), (760, 1246), (940, 1252), (950, 1300), (540, 1312)], "#5f8fa8"); pg(f, [(960, 1284), (970, 1236), (1090, 1226), (1104, 1284)], "#f3ede0"); el(f, 1004, 1240, 24, 21, "#e2bf9c"); pg(f, [(1012, 1220), (1034, 1226), (1030, 1258), (1016, 1256)], "#3a2616")
    _onluk(f, 330, YER + 8, 1.5, kc); ln(f, [(354, 1160), (430, 1220), (500, 1236)], karis(rgb(BEYAZ), rgb(kc), .25), 20); pg(f, [(486, 1212), (548, 1196), (560, 1250), (498, 1264)], "#c98a2b"); pg(f, [(494, 1216), (544, 1204), (552, 1244), (502, 1256)], "#f3ede0"); return [Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_dna(p, t):
    """DNA sarmalı: kopan basamak ve onarım."""
    a, d = tuval(); r = random.Random(t); [el(d, r.uniform(0, AW), r.uniform(980, 1500), q, q, karis(rgb(p[0]), rgb(p[2]), .28)) for q in [r.uniform(14, 60) for _ in range(16)]]; c, f = tuval(); R = ("#c8202f", "#ffc247", "#35a3b0", "#6f9f4a"); y0, G = 1240, 118; X = range(0, AW + 1, 10); w = lambda x, o: y0 + G * math.sin(x * .0092 + o)
    for i, x in enumerate(range(20, AW, 40)):
        u, v = w(x, 0), w(x, math.pi); m = (u + v) / 2
        if abs(u - v) < 24: continue
        if x in (620, 660): ln(f, [(x, u), (x, u + (m - u) * .55)], R[i % 4], 11); ln(f, [(x, v), (x, v + (m - v) * .55)], R[(i + 2) % 4], 11); continue
        ln(f, [(x, u), (x, m)], R[i % 4], 11); ln(f, [(x, m), (x, v)], R[(i + 2) % 4], 11)
    [ln(f, [(x, w(x, o)) for x in X], cc, 20) for o, cc in ((math.pi, karis(rgb("#cfd6dc"), rgb(p[1]), .4)), (0, "#efe3c6"))]; g, h = tuval(); el(h, 640, 1240, 92, 92, karis(rgb(p[1]), rgb(p[6]), .32)); el(h, 640, 1240, 62, 62, karis(rgb(p[1]), rgb(p[6]), .55)); k, l = tuval(); [el(l, 640 + u, 1240 + v, q, q * .9, cc) for u, v, q, cc in ((-34, -20, 34, "#d9952e"), (30, -26, 30, "#e8a93a"), (-22, 26, 31, "#e8a93a"), (32, 22, 35, "#d9952e"), (0, 0, 34, "#ffc247"), (-38, -26, 12, "#f3cf7a"), (28, -32, 10, "#fbe3a8"))]
    return [Katman(bitir(a), 4), Katman(bitir(_yer(p, t)[0]), 9), Katman(bitir(g), 16), Katman(bitir(c), 16), Katman(bitir(k), 34, 5)]
def s_tasev(p, t):
    """Yamaca yaslanan taş evli Anadolu kasabası."""
    b, e, k = _orta(p, t, 1310); r = random.Random(t); m = karis(rgb("#d2b07a"), rgb(k), .25); pg(e, [(120, 1402), (380, 1160), (620, 1070), (860, 1120), (1160, 1402)], _u(p, 0, 1))
    for y, x0, x1 in ((1120, 540, 760), (1180, 440, 900), (1250, 330, 1000), (1326, 220, 1090)):
        x = x0
        while x < x1: w, h = r.randint(74, 104), r.randint(66, 92); cc = karis(rgb(m), rgb(k), r.uniform(0, .3)); rc(e, x, y - h, x + w, y + 80, cc); rc(e, x - 4, y - h - 7, x + w + 4, y - h, karis(rgb(cc), rgb("#ffffff"), .18)); [kemer(e, x + u, y - h + 24, y - h + 56, 11, p[6] if r.random() > .4 else _k(p, 2)) for u in (w * .3, w * .7)]; x += w + 6
    c, f, kc = _yer(p, t); [kisi(f, x, YER + 8, z, kc, tp, "", rr, y) for x, z, tp, rr, y in ((150, 1.1, "kepi", "#8b7a4a", 1), (260, 1.05, "kadin", "#efe3c6", 1), (370, .7, "sac", "", 1), (450, .6, "cocuk", "#c98a2b", 1))]; return [Katman(bitir(_uzak(p, t)), 4), Katman(bitir(b), 8), Katman(bitir(c), 14)]
def s_kampus(p, t):
    """Avrupa/Amerika üniversitesi: kule ve gotik cephe."""
    b, e, k = _orta(p, t, 1310); m = karis(rgb("#b9a68a"), rgb(k), .35); r = karis(rgb("#5b4a5a"), rgb(k), .35); rc(e, 200, 1190, 1040, 1402, m); pg(e, [(180, 1196), (240, 1130), (1000, 1130), (1060, 1196)], r); rc(e, 556, 990, 684, 1402, karis(rgb(m), rgb("#ffffff"), .1)); [ucgen_kule(e, x, 1000, 13, 44, m, r) for x in (566, 674)]; pg(e, [(560, 990), (620, 900), (680, 990)], r); el(e, 620, 1050, 30, 30, "#efe3c6"); ln(e, [(620, 1050), (620, 1030)], k, 4); ln(e, [(620, 1050), (634, 1056)], k, 4); [ucgen_kule(e, x, 1402, 26, 250, m, r) for x in (200, 1040)]
    [kemer(e, x, 1226, 1300, 17, p[6]) for x in (270, 350, 430, 510, 730, 810, 890, 970)]; [kemer(e, x, 1326, 1402, 20, _k(p, 2)) for x in (270, 390, 510, 730, 850, 970)]; kemer(e, 620, 1290, 1402, 36, _k(p, 2)); c, f, kc = _yer(p, t); [(kisi(f, x, YER + 8, z, kc, "sac", "", "", y), rc(f, x + 18 * y - 14, 1310, x + 18 * y + 14, 1346, cc)) for x, z, y, cc in ((130, 1.0, 1, "#a3392d"), (420, 1.3, 1, "#c98a2b"), (870, 1.0, -1, "#35a3b0"), (1080, 1.0, -1, "#a3392d"))]; return [Katman(bitir(_uzak(p, t)), 4), Katman(bitir(b), 8), Katman(bitir(c), 14)]
def s_kitaplik(p, t):
    """Kitap rafları arasında çalışan araştırmacı."""
    b, e, kk = _oda(p, t, 960); r = random.Random(t)
    for y in (1060, 1172, 1284, 1396):
        x = 30
        while x < AW - 30: w, h = r.randint(16, 34), r.randint(62, 94); r.random() > .06 and rc(e, x, y - h, x + w, y, karis(rgb(r.choice(("#a3392d", "#c98a2b", "#2f7f88", "#6b4a7d", "#8a7a52", "#4b6e8c"))), rgb(kk), .42)); x += w + 4
        rc(e, 0, y, AW, y + 12, kk)
    c, f, kc = _yer(p, t); ah = karis(rgb("#8a5a34"), rgb(kc), .15); kisi(f, 440, YER + 8, 1.5, kc, "sac", ""); rc(f, 420, 1290, 940, 1314, ah); [rc(f, u, 1312, u + 24, YER + 8, ah) for u in (440, 900)]; ln(f, [(462, 1170), (530, 1250), (600, 1272)], kc, 20); pg(f, [(660, 1288), (560, 1274), (560, 1244), (660, 1262)], "#efe3c6"); pg(f, [(660, 1288), (760, 1274), (760, 1244), (660, 1262)], "#dccca4"); [rc(f, 800 + d, 1266 - 24 * i, 910 + d, 1290 - 24 * i, cc) for i, (d, cc) in enumerate(((0, "#a3392d"), (8, "#2f7f88"), (-4, "#c98a2b"), (6, "#6b4a7d")))]; return [Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_molekul(p, t):
    """Çekirdek ve yörüngelerde elektronlar."""
    a, d = tuval(); r = random.Random(t); [el(d, r.uniform(0, AW), r.uniform(940, 1480), 3, 3, "#fff3cf") for _ in range(60)]; c, f = tuval(); x, y = 620, 1180; E = lambda q, w: (x + 300 * math.cos(q) * math.cos(w) - 96 * math.sin(q) * math.sin(w), y + (300 * math.cos(q) * math.sin(w) + 96 * math.sin(q) * math.cos(w)) * .82)
    [ln(f, [E(i * .1, w) for i in range(64)], cc, 6) for w, cc in ((0, "#35a3b0"), (1.047, "#c98a2b"), (2.094, "#c0504a"))]; g, h = tuval(); [el(h, x + 26 * math.cos(q), y + 26 * math.sin(q), 25, 25, cc) for q, cc in ((0, "#c8202f"), (1.05, "#ffc247"), (2.1, "#c8202f"), (3.14, "#ffc247"), (4.2, "#c8202f"), (5.24, "#ffc247"))]; el(h, x, y, 25, 25, "#efe3c6"); k, l = tuval(); [(el(l, *E(q, w), 24, 24, karis(rgb(p[1]), rgb(p[6]), .4)), el(l, *E(q, w), 15, 15, "#fff3cf")) for q, w in ((.5, 0), (3.6, 0), (1.9, 1.047), (5.2, 1.047), (.2, 2.094), (3.1, 2.094))]; return [Katman(bitir(a), 4), Katman(bitir(_yer(p, t)[0]), 8), Katman(bitir(c), 12), Katman(bitir(g), 12), Katman(bitir(k), 22, 6)]
def s_gorelilik(p, t):
    """Kütlenin büktüğü uzay-zaman ağı."""
    a, d = tuval(); r = random.Random(t); [el(d, r.uniform(0, AW), r.uniform(700, 1240), q, q, "#fff3cf") for q in [r.uniform(2, 4) for _ in range(70)]]; c, f = tuval(); cc = karis(rgb("#35a3b0"), rgb(p[6]), .25)
    def n(u, v): z = .55 + v * .75; X = 620 + u * 760 * z; Y = 1170 + v * 260; g = math.hypot(u * 1.5, (v - .42) * 1.1); return X, Y + 120 * math.exp(-(g / .3) ** 2)
    [ln(f, [n(-1 + i * .05, j / 9) for i in range(41)], cc, 4) for j in range(10)]; [ln(f, [n(-1 + i / 8, j * .05) for j in range(21)], cc, 4) for i in range(17)]; g, h = tuval(); el(h, 620, 1262, 96, 96, karis(rgb(p[1]), rgb("#ffc247"), .4)); el(h, 620, 1262, 72, 72, "#ffc247"); el(h, 602, 1244, 30, 30, "#ffe3a0"); k, l = tuval(); el(l, 930, 1236, 24, 24, "#4f8fc0"); el(l, 924, 1230, 9, 9, "#a9d3ea"); return [Katman(bitir(a), 4), Katman(bitir(_yer(p, t)[0]), 7), Katman(bitir(c), 10), Katman(bitir(g), 10, 2), Katman(bitir(k), 26, 5)]
def s_okulyeni(p, t):
    """Cumhuriyet dönemi okulu/üniversitesi: bayraklı bina, şapkasız öğrenciler."""
    b, e, k = _orta(p, t, 1300); yapi(e, p, 220, 1020, 1160, p[6], "#7c4a3a", True); c, f, kc = _yer(p, t); bayrak(f, 900, 1040, 105, YER - 1032); [kisi(f, x, YER + 8, z, kc, tp, "", r, y) for x, z, tp, r, y in ((130, 1.05, "sac", "", 1), (250, .95, "sac", "", 1), (350, .92, "kadin", "#3a2616", 1), (450, 1.0, "sac", "", 1), (800, .95, "kadin", "#5b3d26", -1), (1000, 1.0, "sac", "", -1), (1100, 1.05, "sac", "", -1))]; return [Katman(bitir(_uzak(p, t)), 4), Katman(bitir(b), 8), Katman(bitir(c), 14)]
def s_makine(p, t):
    """Oda büyüklüğünde eski bilgisayar ve ona bakan bilgin."""
    b, e, kk = _oda(p, t); c, f, kc = _yer(p, t); mt = karis(rgb("#7f8c96"), rgb(kc), .3); r = random.Random(t)
    for i, x in enumerate((430, 620, 810, 1000)):
        rc(f, x, 1080, x + 176, YER + 8, mt); rc(f, x + 10, 1092, x + 166, 1240, karis(rgb(mt), rgb(kc), .65))
        if i % 2 == 0: [(el(f, x + u, 1166, 34, 34, "#c9ced3"), el(f, x + u, 1166, 12, 12, "#3a4650"), [el(f, x + u + 22 * math.cos(q), 1166 + 22 * math.sin(q), 5, 5, "#3a4650") for q in (0, 2.1, 4.2)]) for u in (50, 126)]; ln(f, [(x + 50, 1132), (x + 126, 1132)], "#8a5526", 4)
        else: [el(f, x + 28 + 30 * u, 1114 + 28 * v, 8, 8, r.choice(("#ffc247", "#c8202f", "#6fcf8a", "#3a4650"))) for u in range(5) for v in range(5)]
        [rc(f, x + 16, y, x + 160, y + 8, karis(rgb(mt), rgb(kc), .5)) for y in (1270, 1296, 1322, 1348)]
    kisi(f, 230, YER + 8, 1.45, kc, "sac", ""); ln(f, [(254, 1170), (310, 1200), (296, 1140)], kc, 18); return [Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_anitkabir(p, t):
    """Sütunlu anıt mezar, merdivenler ve bayrak."""
    b, e, k = _orta(p, t, 1310); m = karis(rgb("#d8c08c"), rgb(k), .22); g = karis(rgb(m), rgb(k), .5); rc(e, 380, 1070, 860, 1110, m); rc(e, 330, 1110, 910, 1146, karis(rgb(m), rgb("#ffffff"), .15)); rc(e, 340, 1146, 900, 1300, g); [rc(e, 346 + 61 * i, 1146, 374 + 61 * i, 1300, m) for i in range(10)]; rc(e, 590, 1190, 650, 1300, p[6]); [rc(e, 320 - 26 * i, 1300 + 20 * i, 920 + 26 * i, 1322 + 20 * i, karis(rgb(m), rgb(k), .12 * (i % 2) + .1)) for i in range(5)]
    c, f, kc = _yer(p, t); bayrak(f, 1010, 1010, 120, YER - 1002); [kisi(f, x, YER + 8, z, kc, tp, "", r, y) for x, z, tp, r, y in ((150, 1.0, "sac", "", 1), (250, 1.0, "kadin", "#3a2616", 1), (330, .7, "sac", "", 1), (620, 1.3, "sac", "", 1), (930, 1.0, "sac", "", -1))]; return [Katman(bitir(_uzak(p, t)), 4), Katman(bitir(b), 7), Katman(bitir(c), 14)]
def s_muze(p, t):
    """Bilim tarihi müzesi: gök küresi, usturlap ve ziyaretçiler."""
    b, e, kk = _oda(p, t); [kemer(e, x, 1064, 1402, 100, kk) for x in (200, 620, 1040)]; c, f, kc = _yer(p, t); al = "#e0b040"; [(rc(f, x - 62, 1310, x + 62, YER + 8, karis(rgb("#efe3c6"), rgb(kc), .35)), rc(f, x - 74, 1298, x + 74, 1314, karis(rgb("#efe3c6"), rgb(kc), .2))) for x in (400, 640, 880)]
    el(f, 400, 1206, 74, 74, "#2f7f88"); [el(f, x, y, 5, 5, "#ffe3a0") for x, y in ((370, 1180), (404, 1160), (430, 1200), (390, 1226), (424, 1244), (360, 1220))]; ln(f, [(400 + 92 * math.cos(q), 1206 + 92 * math.sin(q)) for q in [i * .105 for i in range(61)]], al, 8); ln(f, [(306, 1222), (400, 1240), (494, 1222)], al, 7); rc(f, 392, 1290, 408, 1302, al); el(f, 640, 1200, 82, 82, al); el(f, 640, 1200, 66, 66, karis(rgb(al), rgb(kc), .6)); [el(f, 640 + a, 1200 + b2, q, q, al) for a, b2, q in ((0, 12, 34), (0, -30, 14))]; el(f, 640, 1212, 24, 24, karis(rgb(al), rgb(kc), .6)); ln(f, [(582, 1236), (698, 1164)], "#efe3c6", 7); el(f, 640, 1106, 13, 13, al); rc(f, 630, 1280, 650, 1302, al)
    ln(f, [(824, 1296), (880, 1130), (936, 1296)], al, 9); ln(f, [(824, 1240), (936, 1180)], "#efe3c6", 8); el(f, 880, 1210, 36, 36, "#a3392d"); el(f, 880, 1210, 24, 24, "#efe3c6"); [kisi(f, x, YER + 8, z, kc, tp, "", r, y) for x, z, tp, r, y in ((130, 1.25, "sac", "", 1), (240, .75, "cocuk", "#c98a2b", 1), (1030, 1.2, "kadin", "#35a3b0", -1), (1130, .8, "sac", "", -1))]; return [Katman(bitir(b), 5), Katman(bitir(c), 12)]
GONUL = 1                                                                    # Gönül erleri ve Osmanlı Tarihi 4-6
def _dervis(f, x, y, z, kc, yon=1, sakal="#d9d2c4", kul="#b08a5a"):
    """Keçe külahlı, uzun hırkalı derviş (yüzsüz siluet)."""
    q = lambda *a: [(x + yon * z * u, y + z * v) for u, v in a]; pg(f, q((-34, 0), (-28, -120), (-30, -164), (-15, -178), (16, -178), (31, -164), (28, -120), (36, 0)), kc); el(f, *q((3, -194))[0], 14 * z, 17 * z, "#e2bf9c"); pg(f, q((-8, -190), (17, -190), (15, -168), (5, -154), (-4, -168)), sakal); pg(f, q((-17, -200), (-13, -244), (14, -246), (20, -200)), kul); ln(f, q((-26, -112), (28, -112)), kul, 6 * z)
def _semazen(f, x, y, z, et):
    q = lambda *a: [(x + z * u, y + z * v) for u, v in a]; g = karis(rgb(et), rgb("#8f97a6"), .35); pg(f, q((-16, -100), (16, -100), (44, -62), (104, -22), (60, -8), (0, -2), (-60, -8), (-104, -22), (-44, -62)), et); [ln(f, q((a, -94), (b, c)), g, 3 * z) for a, b, c in ((-8, -66, -14), (-3, -24, -6), (3, 24, -6), (8, 66, -14))]; rc(f, *q((-8, -8))[0], *q((8, 4))[0], "#3a2616")
    pg(f, q((-22, -98), (-24, -164), (-12, -176), (12, -176), (24, -164), (22, -98)), et); ln(f, q((-20, -166), (-62, -196), (-84, -232)), et, 15 * z); ln(f, q((20, -166), (66, -178), (96, -160)), et, 15 * z); ln(f, q((-23, -102), (23, -102)), "#3a2616", 7 * z); el(f, *q((4, -190))[0], 13 * z, 16 * z, "#e2bf9c"); pg(f, q((-13, -194), (-8, -240), (16, -238), (20, -192)), "#b08a5a")
def s_semazen(p, t):
    """Semahanede dönen semazenler."""
    b, e, kk = _oda(p, t); [kemer(e, x, 1064, 1402, 96, kk) for x in (150, 385, 620, 855, 1090)]; [(ln(e, [(x, 1020), (x, 1090)], kk, 4), el(e, x, 1104, 15, 20, p[6])) for x in (268, 502, 738, 972)]; c, f, kc = _yer(p, t); g, h = tuval(); _semazen(h, 270, YER - 2, 1.0, "#d8d4ca"); _semazen(h, 970, YER - 2, 1.0, "#d8d4ca"); k, l = tuval(); _semazen(l, 620, YER + 10, 1.42, "#f3ede0"); return [Katman(bitir(b), 5), Katman(bitir(c), 8), Katman(bitir(g), 16, 3), Katman(bitir(k), 24, 4)]
def s_sems(p, t):
    """Konya çarşısında karşılaşan iki derviş."""
    b, e, k = _orta(p, t, 1310); [(kemer(e, x, 1150, 1402, 66, _k(p, 2)), rc(e, x - 90, 1120, x + 90, 1150, k)) for x in (120, 1110)]; [rc(e, x, 1120, x + 26, 1402, k) for x in (20, 200, 1010, 1190)]; minare(e, 330, 1310, 330, k); kubbe(e, 460, 1230, 90, k); rc(e, 370, 1230, 550, 1320, k); kemer(e, 460, 1250, 1320, 22, p[6]); c, f, kc = _yer(p, t); kisi(f, 440, YER + 8, 1.45, kc, "sarik", "", "#35a3b0"); _dervis(f, 760, YER + 8, 1.45, "#1c1c22", -1, "#3a2c24", "#2a2228"); ln(f, [(724, 1180), (650, 1210)], "#1c1c22", 17); ln(f, [(470, 1176), (548, 1210)], kc, 17); return [Katman(bitir(_uzak(p, t)), 4), Katman(bitir(b), 8), Katman(bitir(c), 14)]
def s_dergah(p, t):
    """Dergâh avlusu: ocak, kazan ve dervişler."""
    b, e, k = _orta(p, t, 1310); m = karis(rgb("#b89a70"), rgb(k), .35); rc(e, 640, 1170, 1180, 1402, m); kubbe(e, 780, 1176, 104, _u(p, 1, 0)); konik(e, 1040, 1180, 84, 150, _u(p, 1, 0)); [kemer(e, x, 1220, 1290, 20, p[6]) for x in (700, 1140)]; kemer(e, 910, 1230, 1402, 48, _k(p, 2)); c, f, kc = _yer(p, t); [ln(f, [(x, YER + 8), (430, 1170)], "#6b4024", 9) for x in (350, 510)]; ln(f, [(430, 1172), (430, 1250)], "#9aa3ab", 5); el(f, 430, 1306, 62, 46, "#2a2a30"); rc(f, 366, 1262, 494, 1300, "#2a2a30"); el(f, 430, 1262, 64, 13, "#8a5a34")
    [pg(f, [(430 + u - 18, YER + 4), (430 + u, 1342 - v), (430 + u + 18, YER + 4)], cc) for u, v, cc in ((-26, 6, "#e2571f"), (24, 0, "#e2571f"), (0, 14, "#ffc247"))]; _dervis(f, 220, YER + 8, 1.25, kc); ln(f, [(250, 1210), (330, 1244), (400, 1254)], kc, 15); _dervis(f, 640, YER + 8, 1.2, kc, -1, "#8a7a6a"); _dervis(f, 1060, YER + 8, 1.05, kc, -1); return [Katman(bitir(_uzak(p, t)), 4), Katman(bitir(b), 8), Katman(duman(430, 1230, 12, karis(rgb("#d9d2c4"), rgb(p[1]), .5), t), 14), Katman(bitir(c), 14)]
def s_odun(p, t):
    """Sırtında dümdüz odunlarla dergâha dönen derviş."""
    b, e, k = _orta(p, t); r = random.Random(t); [(rc(e, x, 1130, x + 22, 1402, k), [el(e, x + 11 + r.uniform(-52, 52), 1110 + r.uniform(-60, 46), 52, 44, _u(p, 1, 0, .4)) for _ in range(6)]) for x in (40, 230, 960, 1140)]; c, f, kc = _yer(p, t); _dervis(f, 600, YER + 8, 1.6, kc, 1, "#3a2c24"); [ln(f, [(410 + 5 * i, 1106 + 17 * i), (640 + 5 * i, 1066 + 17 * i)], cc, 14) for i, cc in enumerate(("#a8703c", "#8a5526", "#b5824c", "#8a5526", "#a8703c", "#74451f"))]; ln(f, [(560, 1080), (590, 1180)], "#e9d9b0", 6); ln(f, [(640, 1176), (612, 1130)], kc, 18); ln(f, [(740, YER + 8), (716, 1150)], "#6b4024", 9); ln(f, [(640, 1190), (720, 1200)], kc, 16); return [Katman(bitir(_uzak(p, t)), 4), Katman(bitir(b), 9), Katman(bitir(c), 18)]
def s_yesevi(p, t):
    """Yesi'deki türbe: dev taç kapı ve turkuaz kubbe."""
    b, e, k = _orta(p, t, 1310); m = karis(rgb("#cfa56a"), rgb(k), .28); tq = karis(rgb("#2fa3a8"), rgb(k), .15); rc(e, 330, 1200, 960, 1402, m); rc(e, 700, 1120, 880, 1210, m); el(e, 790, 1112, 98, 112, tq); rc(e, 690, 1114, 890, 1130, karis(rgb(m), rgb("#ffffff"), .2)); [ln(e, [(790 + u, 1104), (790 + u * .5, 1012)], karis(rgb(tq), rgb("#0c4654"), .4), 4) for u in (-78, -50, -22, 22, 50, 78)]
    rc(e, 400, 1060, 640, 1402, m); [rc(e, x, 1030, x + 44, 1402, karis(rgb(m), rgb(k), .15)) for x in (372, 624)]; kemer(e, 520, 1110, 1402, 78, _k(p, 2)); kemer(e, 520, 1270, 1402, 34, p[6]); [ln(e, [(x, 1230), (x + 30, 1260), (x, 1290)], tq, 6) for x in range(700, 940, 40)]; c, f, kc = _yer(p, t); [atli(f, x, 1364, .8, kc, False, False, "#c8202f") for x in (120, 1080)]; [_dervis(f, x, YER + 8, .9, kc, y) for x, y in ((290, 1), (760, -1), (860, -1))]; return [Katman(bitir(_uzak(p, t)), 4), Katman(bitir(b), 8), Katman(bitir(c), 14)]
def s_cilehane(p, t):
    """Yer altındaki hücre: merdiven, kandil, tek derviş."""
    b, e = tuval(); k = _k(p, 1); rc(e, 0, 1010, AW, H, k); r = random.Random(t); [el(e, r.uniform(0, AW), r.uniform(1030, 1400), r.uniform(8, 26), r.uniform(6, 14), _u(p, 1, 2, .3)) for _ in range(46)]; pg(e, [(300, 1402), (300, 1170), (360, 1090), (480, 1050), (760, 1050), (880, 1090), (940, 1170), (940, 1402)], _k(p, 2)); el(e, 740, 1230, 150, 140, karis(rgb(_k(p, 2)), rgb(p[6]), .22)); rc(e, 372, 980, 470, 1100, _k(p, 2)); c, f, kc = _yer(p, t); [ln(f, [(x, YER + 8), (x + 10, 990)], "#8a5a34", 10) for x in (386, 446)]; [ln(f, [(388 + .2 * i, 1370 - 48 * i), (450 + .2 * i, 1370 - 48 * i)], "#8a5a34", 8) for i in range(8)]
    x, y, z = 640, YER + 6, 1.35; q = lambda *a: [(x + z * u, y + z * v) for u, v in a]; h = karis(rgb("#cfc4ac"), rgb(kc), .3); pg(f, q((-74, 0), (-56, -30), (-28, -52), (-28, -112), (-14, -124), (14, -124), (28, -112), (28, -52), (56, -30), (74, 0)), h); el(f, *q((3, -140))[0], 18, 22, "#e2bf9c"); pg(f, q((-7, -136), (16, -136), (12, -112), (4, -100), (-3, -112)), "#f3ede0"); pg(f, q((-15, -146), (-11, -186), (14, -186), (19, -146)), "#b08a5a"); rc(f, 800, 1330, 830, YER + 6, "#8a5526"); el(f, 815, 1322, 26, 11, "#8a5526"); pg(f, [(804, 1316), (815, 1272), (826, 1316)], p[6]); return [Katman(bitir(b), 6), Katman(bitir(c), 11)]
def s_aslanceylan(p, t):
    """Derviş, yanında uysal duran aslan ve ceylan."""
    b, e, k = _orta(p, t); c, f, kc = _yer(p, t); _dervis(f, 620, YER + 8, 1.55, kc); a = karis(rgb("#c98a2b"), rgb(kc), .2); q = lambda *v: [(330 + 1.25 * u, YER + 6 + 1.25 * w) for u, w in v]; pg(f, q((-80, 0), (-86, -50), (-40, -84), (30, -92), (62, -40), (60, 0)), a); [pg(f, q((u, 0), (u, -40), (u + 20, -40), (u + 24, 0)), a) for u in (-70, 34)]; el(f, *q((52, -106))[0], 58, 60, karis(rgb("#7a4a1c"), rgb(kc), .15)); el(f, *q((58, -104))[0], 37, 40, a); el(f, *q((78, -96))[0], 17, 13, "#e9cf9a"); el(f, *q((90, -100))[0], 6, 5, "#2a1d14"); el(f, *q((66, -114))[0], 5, 5, "#2a1d14"); ln(f, q((-84, -10), (-112, -34), (-104, -66)), a, 9); el(f, *q((-103, -70))[0], 11, 12, "#7a4a1c")
    g = karis(rgb("#b5824c"), rgb(kc), .12); s = lambda *v: [(900 + 1.25 * u, YER + 6 + 1.25 * w) for u, w in v]; pg(f, s((-42, -100), (50, -104), (62, -78), (46, -58), (-34, -58)), g); [ln(f, s((u, -66), (u + d, 0)), g, 9) for u, d in ((-34, -4), (-22, 4), (40, -2), (52, 4))]; pg(f, s((-42, -92), (-62, -150), (-46, -154), (-22, -100)), g); pg(f, s((-88, -146), (-60, -164), (-42, -156), (-46, -140), (-78, -136)), g); [ln(f, s((-52, -160), (-50 + d, -186), (-56 + d, -208)), "#3a2616", 5) for d in (0, 10)]; el(f, *s((-64, -152))[0], 4, 4, "#2a1d14"); ln(f, [(652, 1190), (740, 1236), (800, 1214)], kc, 17); ln(f, [(588, 1190), (500, 1236), (442, 1230)], kc, 17); return [Katman(bitir(_uzak(p, t)), 4), Katman(bitir(b), 9), Katman(bitir(c), 14)]
def _hoca(f, x, y, z, kc, yon=1): q = lambda *a: [(x + yon * z * u, y + z * v) for u, v in a]; pg(f, q((-36, 0), (-30, -120), (-32, -164), (-15, -178), (16, -178), (33, -164), (32, -110), (38, 0)), karis(rgb("#7a3f2a"), rgb(kc), .35)); pg(f, q((-5, -176), (13, -176), (15, 0), (-3, 0)), "#cfc4ac"); el(f, *q((3, -194))[0], 15 * z, 17 * z, "#e2bf9c"); pg(f, q((-9, -190), (18, -190), (17, -164), (6, -146), (-4, -164)), "#f3ede0"); el(f, *q((2, -224))[0], 40 * z, 25 * z, "#f3ede0"); el(f, *q((2, -242))[0], 21 * z, 14 * z, "#c8202f")
def _koy(e, p, y=1310, xs=(60, 200, 960, 1100)):
    k = _k(p, 1); [(rc(e, x, y - 90, x + 110, y + 20, _u(p, 1, 0, .25)), pg(e, [(x - 14, y - 86), (x + 55, y - 136), (x + 124, y - 86)], k), rc(e, x + 40, y - 56, x + 66, y - 26, p[6])) for x in xs]
def s_esek(p, t):
    """Eşeğine ters binmiş Hoca."""
    b, e, k = _orta(p, t, 1310); _koy(e, p); c, f = tuval(); kc = _k(p, 2); a = karis(rgb("#8f8a84"), rgb(kc), .3); q = lambda *v: [(620 + 1.5 * u, YER + 6 + 1.5 * w) for u, w in v]; [pg(f, q((u, -60), (u + 17, -60), (u + 14 + d, 0), (u + 2 + d, 0)), a) for u, d in ((-66, -6), (-46, 8), (38, 8), (56, -4))]; pg(f, q((-74, -108), (-20, -112), (60, -112), (80, -86), (72, -52), (-66, -50)), a); pg(f, q((58, -108), (96, -168), (122, -162), (82, -74)), a); pg(f, q((90, -176), (116, -172), (152, -138), (144, -124), (112, -138), (92, -150)), a); [pg(f, q((96 + d, -166), (86 + d, -212), (104 + d, -206), (110 + d, -168)), a) for d in (0, 14)]; el(f, *q((118, -156))[0], 5, 5, "#1c1c22"); ln(f, q((-74, -100), (-90, -66), (-86, -38)), a, 8); el(f, *q((-86, -34))[0], 9, 14, "#2a2228"); rc(f, *q((-36, -116))[0], *q((40, -84))[0], "#a3392d")
    s = lambda *v: [(620 - 1.35 * u, YER - 118 + 1.35 * w) for u, w in v]; hk = karis(rgb("#7a3f2a"), rgb(kc), .3); pg(f, s((-34, 0), (-30, -96), (-14, -108), (16, -108), (32, -96), (34, 0), (52, 46), (34, 52), (6, 6)), hk); pg(f, s((36, 40), (56, 38), (70, 52), (38, 56)), "#c98a2b"); el(f, *s((4, -124))[0], 20, 23, "#e2bf9c"); pg(f, s((-8, -120), (19, -120), (18, -94), (7, -76), (-3, -94)), "#f3ede0"); el(f, *s((2, -154))[0], 54, 33, "#f3ede0"); el(f, *s((2, -172))[0], 27, 18, "#c8202f"); ln(f, s((20, -90), (44, -54), (60, -60)), hk, 16); g, h, _ = _yer(p, t); return [Katman(bitir(_uzak(p, t)), 4), Katman(bitir(b), 8), Katman(bitir(g), 13), Katman(bitir(c), 26, 3)]
def s_golmaya(p, t):
    """Göle maya çalan Hoca, elinde kaşık ve bakraç."""
    b, e = tuval(); k = _k(p, 1); tepe(e, 1230, 40, k, t + 1); _koy(e, p, 1290, (820, 960, 1090)); su(e, 1300, rgb(k), rgb(p[2]), t); c, f = tuval(); kc = _k(p, 2); pg(f, [(0, H), (0, 1350), (260, 1356), (520, 1380), (610, 1430), (560, H)], kc); _hoca(f, 330, 1372, 1.4, kc); ln(f, [(366, 1160), (450, 1214), (520, 1232)], karis(rgb("#7a3f2a"), rgb(kc), .3), 18); ln(f, [(500, 1210), (612, 1330)], "#c98a2b", 9); el(f, 622, 1340, 26, 13, "#c98a2b"); pg(f, [(150, 1300), (236, 1300), (224, 1374), (162, 1374)], "#9aa3ab"); el(f, 193, 1300, 43, 11, "#f3ede0"); g, h = tuval(); [h.arc([(690 - w) * S, (1376 - w * .16) * S, (690 + w) * S, (1376 + w * .16) * S], 0, 360, fill=karis(rgb(k), rgb("#efe3c6"), .5), width=5 * S) for w in (50, 100, 160)]
    return [Katman(bitir(_uzak(p, t, 1180)), 3), Katman(bitir(b), 6), Katman(bitir(g), 9), Katman(bitir(c), 12)]
def s_turbekilit(p, t):
    """Yanları açık türbe, kapısında kocaman kilit."""
    b, e, k = _orta(p, t, 1310); [pg(e, [(x - 30, 1320), (x, 1090), (x + 30, 1320)], _u(p, 1, 2, .3)) for x in (90, 190, 1050, 1150)]; c, f, kc = _yer(p, t); m = karis(rgb("#cdbb98"), rgb(kc), .15); kr = karis(rgb("#5f6f7f"), rgb(kc), .15); pg(f, [(330, 1130), (620, 960), (910, 1130)], kr); ln(f, [(620, 962), (620, 920)], "#e0b040", 8); rc(f, 340, 1126, 900, 1156, m); [rc(f, x, 1156, x + 28, YER + 8, m) for x in (352, 484, 728, 860)]; rc(f, 560, 1330, 680, YER + 8, "#2f7f6a"); el(f, 584, 1318, 26, 22, "#f3ede0"); [ln(f, [(x, 1180), (x, YER + 6)], "#6b4024", 9) for x in range(530, 730, 30)]; ln(f, [(516, 1236), (726, 1236)], "#6b4024", 10)
    al = "#e0b040"; f.arc([586 * S, 1206 * S, 656 * S, 1290 * S], 180, 360, fill="#c9ced3", width=11 * S); rc(f, 572, 1246, 670, 1326, al); el(f, 621, 1276, 11, 11, "#2a1d14"); pg(f, [(616, 1280), (626, 1280), (631, 1308), (611, 1308)], "#2a1d14"); kisi(f, 220, YER + 8, 1.1, kc, "kepi", "", "#8b7a4a"); kisi(f, 1000, YER + 8, .75, kc, "cocuk", "", "#c98a2b", -1); return [Katman(bitir(_uzak(p, t)), 4), Katman(bitir(b), 8), Katman(bitir(c), 13)]
def s_kopuz(p, t):
    """Ateş başında kopuz çalan ozan ve dinleyen Oğuzlar."""
    b, e, k = _orta(p, t); [(pg(e, [(x - 90, 1330), (x - 84, 1250), (x, 1190), (x + 84, 1250), (x + 90, 1330)], _u(p, 1, 0, .3)), rc(e, x - 17, 1268, x + 17, 1330, p[6])) for x in (130, 1090)]; c, f, kc = _yer(p, t)
    x, y, z = 500, YER + 6, 1.4; q = lambda *a: [(x + z * u, y + z * v) for u, v in a]; h = karis(rgb("#5b3a5a"), rgb(kc), .3); pg(f, q((-76, 0), (-56, -32), (-28, -54), (-30, -116), (-14, -130), (14, -130), (30, -116), (28, -54), (56, -32), (76, 0)), h); el(f, *q((4, -146))[0], 19, 23, "#e2bf9c"); pg(f, q((-9, -142), (18, -142), (18, -112), (8, -84), (-4, -110)), "#f3ede0"); pg(f, q((-20, -152), (-14, -182), (20, -182), (25, -152)), "#6b4024"); rc(f, *q((-22, -160))[0], *q((27, -148))[0], "#e9d9b0")
    ln(f, q((-26, -46), (70, -128)), "#c98a2b", 13); el(f, *q((-24, -46))[0], 42, 32, "#c98a2b"); el(f, *q((-24, -46))[0], 10, 9, "#3a2616"); ln(f, q((-22, -110), (-42, -70), (-20, -48)), h, 16); ln(f, q((26, -110), (54, -92), (50, -110)), h, 16); [ln(f, [(690, YER + 4), (790, YER - 24)], "#6b4024", 14), ln(f, [(790, YER + 4), (690, YER - 24)], "#6b4024", 14)]; [pg(f, [(740 + u - w, YER - 10), (740 + u, YER - 10 - v), (740 + u + w, YER - 10)], cc) for u, w, v, cc in ((-18, 24, 78, "#e2571f"), (20, 24, 70, "#e2571f"), (0, 26, 110, "#ff9a3c"), (0, 14, 62, "#ffe3a0"))]; [kisi(f, x, YER + 8, zz, kc, tp, "", r, -1) for x, zz, tp, r in ((890, 1.05, "kalpak", "#c98a2b"), (985, .7, "cocuk", "#35a3b0"), (1080, 1.05, "kadin", "#c8202f"))]; return [Katman(bitir(_uzak(p, t)), 4), Katman(bitir(b), 8), Katman(bitir(c), 14)]
def s_ejderha(p, t):
    """Yedi başlı ejderhanın karşısında tek savaşçı."""
    b, e, k = _orta(p, t); pg(e, [(620, 1340), (760, 1120), (860, 1040), (1000, 1080), (1120, 1010), (AW, 1090), (AW, 1340)], k); d, f = tuval(); kc = _k(p, 2); g = karis(rgb("#2f6f5a"), rgb(kc), .25); g2 = karis(rgb(g), rgb("#e9cf9a"), .3); g3 = "#c8202f"; el(f, 960, 1370, 210, 96, g); ln(f, [(1100, 1370), (1190, 1300), (1230, 1190)], g, 46)
    B = ((560, 1240), (600, 1130), (680, 1050), (790, 1000), (910, 1010), (1010, 1070), (1070, 1160))
    for i, (x, y) in enumerate(B):
        x0 = 850 + 34 * i; P = [((1-u)**2 * x0 + 2*u*(1-u) * (x0 + (x - x0) * .1) + u*u * (x + 20), (1-u)**2 * 1330 + 2*u*(1-u) * (y - 10) + u*u * y) for u in [j / 14 for j in range(15)]]; ln(f, P, g if i % 2 else karis(rgb(g), rgb(kc), .18), 34); [el(f, *P[j], 8, 6, g2) for j in range(2, 14, 3)]
        s = lambda *a: [(x + u, y + v) for u, v in a]; pg(f, s((34, -24), (6, -34), (-44, -10), (-62, 2), (-20, 8), (-50, 22), (4, 26), (36, 16)), g); el(f, x - 4, y - 12, 6, 6, "#ffc247"); [pg(f, s((8 + d, -30), (26 + d, -62), (26 + d, -26)), g2) for d in (0, 14)]; pg(f, s((-20, 8), (-54, 10), (-46, 18)), g3)
    c, f, _ = _yer(p, t); kisi(f, 300, YER + 8, 1.35, kc, "kalpak", "", "#ffc247"); ln(f, [(330, 1180), (392, 1150)], kc, 17); pg(f, [(384, 1156), (396, 1142), (486, 1070), (494, 1078)], "#dfe5ea"); el(f, 262, 1250, 40, 46, "#a3392d"); el(f, 262, 1250, 13, 15, "#e0b040"); return [Katman(bitir(_uzak(p, t)), 4), Katman(bitir(b), 8), Katman(bitir(d), 14, 3), Katman(bitir(c), 14)]
def s_seyyah(p, t):
    """Şehirlerden geçen atlı seyyah, heybesinde defterler."""
    b, e, k = _orta(p, t, 1310); camii(e, 980, 1310, .62, k, p[6], 2); _surlar(e, 1310, k, p[6], 40, 460, 140, 60, 90); c, f, kc = _yer(p, t); g, h = tuval(); binici(h, 600, 1362, 1.6, kc, "sarik2", "#f3ede0"); q = lambda *a: [(600 + 1.6 * u, 1362 + 1.6 * v) for u, v in a]; pg(h, q((-34, -40), (-8, -42), (-10, -10), (-36, -8)), "#a3392d"); [rc(h, *q((-32 + 8 * i, -54))[0], *q((-26 + 8 * i, -38))[0], cc) for i, cc in enumerate(("#efe3c6", "#2f7f88", "#c98a2b"))]; ln(f, [(1010, YER + 8), (1010, 1230)], "#6b4024", 13); pg(f, [(930, 1236), (1060, 1236), (1090, 1256), (1060, 1276), (930, 1276)], "#c98a2b"); return [Katman(bitir(_uzak(p, t)), 4), Katman(bitir(b), 9), Katman(bitir(c), 14), Katman(bitir(g), 34, 4)]
def s_ruya(p, t):
    """Uyuyan genç ve rüyasındaki cami."""
    b, e, kk = _oda(p, t); bl = karis(rgb(p[1]), rgb("#efe3c6"), .42); [el(e, x, y, r, r * .74, bl) for x, y, r in ((620, 1130, 190), (470, 1150, 120), (790, 1140, 130), (560, 1070, 110), (700, 1070, 110), (380, 1262, 34), (330, 1300, 20))]; camii(e, 625, 1206, .5, karis(rgb(kk), rgb(p[1]), .2), p[6], 2); c, f, kc = _yer(p, t); rc(f, 150, 1350, 640, YER + 8, "#a3392d"); rc(f, 150, 1336, 640, 1356, "#efe3c6"); pg(f, [(260, 1344), (300, 1292), (460, 1284), (620, 1310), (636, 1346)], "#2f7f88"); rc(f, 160, 1306, 260, 1340, "#f3ede0"); el(f, 226, 1296, 24, 21, "#e2bf9c"); pg(f, [(200, 1290), (206, 1272), (232, 1270), (240, 1282), (216, 1290), (212, 1308)], "#3a2616"); rc(f, 900, 1310, 1000, YER + 8, "#8a5a34"); el(f, 950, 1300, 34, 12, "#8a5526"); pg(f, [(938, 1294), (950, 1248), (962, 1294)], p[6]); return [Katman(bitir(b), 8, 4), Katman(bitir(c), 11)]
def s_deri(p, t):
    """Debbağ atölyesi: gerili deriler, tekneler, ustalar."""
    b, e, kk = _oda(p, t); ln(e, [(60, 1070), (1180, 1070)], "#8a5a34", 12); [pg(e, [(x - 50, 1072), (x + 50, 1072), (x + 62, 1110), (x + 44, 1150), (x + 56, 1216), (x + 14, 1196), (x, 1226), (x - 16, 1196), (x - 56, 1214), (x - 44, 1150), (x - 62, 1108)], cc) for x, cc in ((160, "#b5824c"), (330, "#8a5526"), (900, "#a3392d"), (1080, "#c9a878"))]; c, f, kc = _yer(p, t); [(pg(f, [(x - 90, 1330), (x + 90, 1330), (x + 74, YER + 8), (x - 74, YER + 8)], "#6b4024"), el(f, x, 1330, 90, 17, cc)) for x, cc in ((420, "#2f7f88"), (850, "#7c1f27"))]; _dervis(f, 620, YER + 8, 1.5, kc, -1); ln(f, [(584, 1186), (520, 1250), (450, 1316)], kc, 18); kisi(f, 1040, YER + 8, 1.05, kc, "kepi", "", "#c98a2b", -1); ln(f, [(1016, 1226), (930, 1310)], kc, 14); kisi(f, 200, YER + 8, .8, kc, "kepi", "", "#35a3b0"); return [Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_carsi(p, t):
    """Esnaf çarşısı: tenteli dükkânlar, ustalar ve terazi."""
    b, e, k = _orta(p, t, 1300)
    for i, x in enumerate((30, 330, 630, 930)):
        rc(e, x, 1110, x + 270, 1402, _u(p, 1, 0, .25)); rc(e, x + 24, 1190, x + 246, 1330, karis(rgb(p[1]), rgb(p[6]), .32)); [pg(e, [(x - 8 + 48 * j, 1130), (x + 40 + 48 * j, 1130), (x + 40 + 48 * j, 1186), (x + 16 + 48 * j, 1202), (x - 8 + 48 * j, 1186)], "#efe3c6" if j % 2 else ("#a3392d", "#2f7f88", "#c98a2b", "#5fa35a")[i]) for j in range(6)]; rc(e, x + 10, 1330, x + 260, 1402, "#6b4024")
        if i == 0: [pg(e, [(x + 50 + 62 * j, 1230), (x + 90 + 62 * j, 1230), (x + 96 + 62 * j, 1300), (x + 44 + 62 * j, 1300)], cc) for j, cc in enumerate(("#8a5526", "#a3392d", "#c9a878"))]
        elif i == 1: [el(e, x + 60 + 50 * j, 1306, 22, 26, cc) for j, cc in enumerate(("#c98a2b", "#b5651d", "#c98a2b", "#8a5526"))]
        elif i == 2: ln(e, [(x + 135, 1210), (x + 135, 1320)], "#e0b040", 7); ln(e, [(x + 80, 1230), (x + 190, 1230)], "#e0b040", 7); [(ln(e, [(x + u, 1230), (x + u, 1276)], "#e0b040", 3), el(e, x + u, 1280, 26, 8, "#e0b040")) for u in (80, 190)]
        else: [rc(e, x + 40, 1306 - 24 * j, x + 226, 1326 - 24 * j, cc) for j, cc in enumerate(("#a3392d", "#2f7f88", "#c98a2b", "#6b4a7d"))]
    c, f, kc = _yer(p, t); [kisi(f, x, YER + 8, z, kc, tp, "", r, y) for x, z, tp, r, y in ((190, 1.05, "sarik", "#35a3b0", 1), (300, 1.0, "kadin", "#efe3c6", -1), (560, 1.1, "sarik", "#c8202f", 1), (690, 1.0, "kepi", "#8b7a4a", -1), (980, 1.0, "kadin", "#c98a2b", 1), (1090, .7, "cocuk", "#35a3b0", 1))]; return [Katman(bitir(_uzak(p, t)), 4), Katman(bitir(b), 9), Katman(bitir(c), 15)]
def s_tohum(p, t):
    """Mercek içinde büyütülmüş, gözle görülmeyen tohumlar."""
    b, e, kk = _oda(p, t); c, f, kc = _yer(p, t); al = "#c98a2b"; ln(f, [(760, 1310), (900, 1420)], "#8a5526", 34); el(f, 620, 1190, 206, 206, al); el(f, 620, 1190, 184, 184, karis(rgb("#dfe9e2"), rgb(p[1]), .12)); r = random.Random(t)
    for i in range(26): w, u = r.uniform(0, 6.28), 158 * math.sqrt(r.random()); x, y = 620 + u * math.cos(w), 1190 + u * math.sin(w); cc = r.choice(("#5fa35a", "#2f7f88", "#a3392d")); a = r.uniform(0, 3.14); ln(f, [(x - 12 * math.cos(a), y - 12 * math.sin(a)), (x + 12 * math.cos(a), y + 12 * math.sin(a))], cc, 13); [el(f, x + d * 12 * math.cos(a), y + d * 12 * math.sin(a), 6.5, 6.5, cc) for d in (-1, 1)]
    _dervis(f, 210, YER + 8, 1.3, kc, 1, "#f3ede0", "#f0e6d0"); return [Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_surhoca(p, t):
    """Surların önünde genç sultan ve hocası."""
    b, e, k = _orta(p, t, 1310); _surlar(e, 1310, _u(p, 1, 0, .4), p[6]); c, f, kc = _yer(p, t); cadir(f, 170, YER + 8, 1.0, kc, _u(p, 1, 2, .3)); kisi(f, 520, YER + 8, 1.42, kc, "sarik", "", "#c8202f"); pg(f, [(478, 1250), (482, 1172), (560, 1172), (572, 1398), (470, 1398)], karis(rgb("#7c1f27"), rgb(kc), .3)); _dervis(f, 760, YER + 8, 1.45, kc, -1, "#f3ede0", "#f0e6d0"); ln(f, [(724, 1180), (660, 1190), (640, 1150)], kc, 17); [kisi(f, x, YER + 8, .95, kc, "kepi", "yer", "#e9e1cc", -1) for x in (980, 1070, 1160)]; return [Katman(bitir(_uzak(p, t)), 4), Katman(bitir(b), 8), Katman(bitir(c), 14)]
def s_koy(p, t):
    """Yedi evlik köy ve yoldan gelen derviş."""
    b, e, k = _orta(p, t, 1320); _koy(e, p, 1250, (560, 720)); _koy(e, p, 1330, (430, 600, 770, 930, 1090)); c, f, kc = _yer(p, t); _dervis(f, 250, YER + 8, 1.35, kc); ln(f, [(330, YER + 8), (318, 1160)], "#6b4024", 8); ln(f, [(280, 1200), (322, 1220)], kc, 15); return [Katman(bitir(_uzak(p, t)), 4), Katman(bitir(b), 8), Katman(bitir(c), 14)]
EDEBIYAT = 1                                                                 # Edebiyatçılar ve Osmanlı Tarihi 7-9
def s_dunyaharita(p, t):
    """Yuvarlak eski dünya haritası (temsilî) ve bilgin."""
    b, e, kk = _oda(p, t); c, f, kc = _yer(p, t); kg = karis(rgb("#e6cf9c"), rgb(kc), .06); rc(f, 420, 1050, 1060, 1360, kg); [rc(f, x, 1040, x + 20, 1370, "#8a5526") for x in (406, 1054)]; el(f, 740, 1205, 140, 140, "#2f7f88"); el(f, 740, 1205, 122, 122, kg); r = random.Random(t)
    [ln(f, [(740 + 118 * math.cos(q), 1205 + 118 * math.sin(q)), (740 + 50 * math.cos(q + .5), 1205 + 50 * math.sin(q + .5))], cc, 7) for q, cc in ((.4, "#2f7f88"), (2.3, "#2f7f88"), (4.1, "#a3392d"), (5.4, "#2f7f88"))]; [el(f, 740 + u * math.cos(w), 1205 + u * math.sin(w), 6, 6, "#a3392d") for u, w in [(r.uniform(18, 100), r.uniform(0, 6.28)) for _ in range(26)]]; el(f, 740, 1205, 13, 13, "#e0b040"); rc(f, 480, YER - 30, 500, YER + 8, "#6b4024"); rc(f, 980, YER - 30, 1000, YER + 8, "#6b4024"); kisi(f, 250, YER + 8, 1.45, kc, "sarik", "", "#35a3b0"); ln(f, [(276, 1170), (360, 1190), (440, 1180)], kc, 18); return [Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_sahaf(p, t):
    """Sahaf dükkânı: kitap yığınları, satıcı ve kitap meraklısı."""
    b, e, kk = _oda(p, t, 980); r = random.Random(t)
    for y in (1080, 1190):
        x = 40
        while x < AW - 40: w, h = r.randint(18, 34), r.randint(58, 88); r.random() > .1 and rc(e, x, y - h, x + w, y, karis(rgb(r.choice(("#a3392d", "#c98a2b", "#2f7f88", "#6b4a7d", "#8a7a52"))), rgb(kk), .35)); x += w + 4
        rc(e, 0, y, AW, y + 12, "#6b4024")
    c, f, kc = _yer(p, t); rc(f, 420, 1290, 860, YER + 8, "#6b4024"); rc(f, 404, 1276, 876, 1296, "#8a5526"); [rc(f, x + r.randint(-6, 6), 1276 - 22 * (i + 1), x + 92 + r.randint(-6, 6), 1276 - 22 * i, r.choice(("#a3392d", "#2f7f88", "#c98a2b", "#6b4a7d"))) for x, n in ((430, 5), (760, 4)) for i in range(n)]; pg(f, [(640, 1270), (560, 1258), (560, 1222), (640, 1240)], "#efe3c6"); pg(f, [(640, 1270), (720, 1258), (720, 1222), (640, 1240)], "#dccca4"); kisi(f, 300, YER + 8, 1.42, kc, "kepi", "", "#a3392d"); ln(f, [(324, 1176), (430, 1236), (556, 1244)], kc, 18); kisi(f, 1000, YER + 8, 1.3, kc, "sarik", "", "#c98a2b", -1); ln(f, [(978, 1196), (870, 1262)], kc, 16); return [Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_yazar(p, t, tip="kepi", renk="#a3392d"):
    """Gece masada yazan edip: lamba, kâğıtlar, pencere."""
    b, e, kk = _oda(p, t); rc(e, 760, 1050, 980, 1240, karis(rgb(p[0]), rgb(p[1]), .5)); el(e, 910, 1100, 24, 24, "#f3e8cd"); el(e, 920, 1094, 20, 20, karis(rgb(p[0]), rgb(p[1]), .5)); [rc(e, *q, "#6b4024") for q in ((750, 1040, 990, 1054), (750, 1236, 990, 1250), (750, 1040, 764, 1250), (976, 1040, 990, 1250), (863, 1050, 875, 1240))]; c, f, kc = _yer(p, t); ah = karis(rgb("#8a5a34"), rgb(kc), .12); kisi(f, 430, YER + 8, 1.55, kc, tip, "", renk); rc(f, 380, 1290, 960, 1316, ah); [rc(f, x, 1314, x + 26, YER + 8, ah) for x in (400, 914)]; rc(f, 430, 1316, 560, 1380, ah)
    ln(f, [(456, 1166), (530, 1250), (610, 1272)], kc, 21); pg(f, [(570, 1290), (596, 1262), (720, 1262), (706, 1290)], "#efe3c6"); [ln(f, [(608 - 5 * i, 1269 + 6 * i), (700 - 4 * i, 1269 + 6 * i)], "#9a8a68", 2.5) for i in range(3)]; ln(f, [(612, 1270), (640, 1216)], "#e0b040", 6); el(f, 830, 1210, 74, 74, karis(rgb(kk), rgb(p[6]), .3)); rc(f, 816, 1230, 844, 1290, "#c98a2b"); el(f, 830, 1290, 34, 8, "#c98a2b"); pg(f, [(806, 1232), (812, 1180), (848, 1180), (854, 1232)], "#ffe9b0"); pg(f, [(822, 1226), (830, 1194), (838, 1226)], "#ff9a3c"); return [Katman(bitir(b), 5), Katman(bitir(c), 11)]
def s_yazarsac(p, t): return s_yazar(p, t, "sac")
def s_yazarkalpak(p, t): return s_yazar(p, t, "kalpak", "#1c1c22")
def s_yazarsarik(p, t): return s_yazar(p, t, "sarik", "#35a3b0")
def s_tiyatro(p, t):
    """Perdesi açık sahne ve ayağa kalkan seyirciler."""
    b, e, kk = _oda(p, t, 960); rc(e, 200, 1000, 1040, 1330, karis(rgb(p[1]), rgb(p[6]), .38)); _surlar(e, 1322, karis(rgb(kk), rgb("#8a5a34"), .3), p[6], 320, 920, 150, 54, 80); [pg(e, [(x, 980), (x + sg * 190, 980), (x + sg * 120, 1130), (x + sg * 84, 1330), (x, 1330)], "#a3262e") for x, sg in ((170, 1), (1070, -1))]; [pg(e, [(170 + 90 * i, 966), (260 + 90 * i, 966), (246 + 90 * i, 1022), (215 + 90 * i, 1040), (184 + 90 * i, 1022)], "#c8323a") for i in range(10)]; rc(e, 150, 1326, 1090, 1360, "#6b4024"); bayrak(e, 640, 1080, 74, 240); [kisi(e, x, 1328, .92, _k(p, 2), "kepi", tu, "#a3392d", y) for x, tu, y in ((470, "omuz", 1), (570, "omuz", 1), (760, "", -1))]
    c, f, kc = _yer(p, t); [(kisi(f, x, YER + 40, .95, kc, "kepi", "", "#a3392d"), i % 2 and ln(f, [(x + 20, 1290), (x + 42, 1216)], kc, 13)) for i, x in enumerate(range(90, 1200, 122))]; return [Katman(bitir(b), 6), Katman(bitir(c), 14, 3)]
def s_miting(p, t):
    """Meydanda kürsüdeki kadın hatip ve büyük kalabalık."""
    b, e, k = _orta(p, t, 1320); camii(e, 640, 1320, 1.0, k, p[6], 4); r = random.Random(t); [(el(e, x, y, 15, 17, karis(rgb(k), rgb("#e2bf9c"), .4)), pg(e, [(x - 24, y + 60), (x - 18, y + 16), (x + 18, y + 16), (x + 24, y + 60)], _u(p, 1, 2, .6)), rc(e, x - 14, y - 26, x + 14, y - 8, "#8a3029")) for y in (1290, 1322) for x in range(20 + y % 40, AW, 48)]
    c, f, kc = _yer(p, t); rc(f, 520, 1290, 760, YER + 8, "#6b4024"); rc(f, 506, 1278, 774, 1298, "#8a5526"); kisi(f, 640, 1282, 1.2, "#17141c", "kadin", "", "#17141c"); ln(f, [(664, 1100), (736, 1040)], "#17141c", 15); [(ln(f, [(x, YER), (x, 1010)], "#e9dcc0", 7), bayrak(f, x, 1016, 104, 20), rc(f, x, 1010, x + 104, 1018, "#17141c")) for x in (260, 900)]; [(el(f, x, 1352, 20, 23, "#c9a585" if i % 3 else "#e2bf9c"), pg(f, [(x - 38, 1420), (x - 28, 1376), (x + 28, 1376), (x + 38, 1420)], kc), rc(f, x - 18, 1318, x + 18, 1344, "#a3392d") if i % 3 else pg(f, [(x - 26, 1380), (x - 24, 1340), (x, 1322), (x + 24, 1340), (x + 26, 1380), (x, 1356)], "#17141c")) for i, x in enumerate(range(40, 1230, 84))]; return [Katman(bitir(_uzak(p, t)), 4), Katman(bitir(b), 8), Katman(bitir(c), 14)]
def s_matbaa(p, t, tip="kepi"):
    """Matbaa: baskı makinesi, asılı dergi sayfaları, ustalar."""
    b, e, kk = _oda(p, t); ln(e, [(40, 1080), (1200, 1080)], "#8a7a62", 5); [(rc(e, x, 1082, x + 84, 1190, karis(rgb("#efe3c6"), rgb(kk), .15)), rc(e, x + 12, 1096, x + 72, 1112, "#a3392d"), [ln(e, [(x + 12, y), (x + 72, y)], "#9a8a68", 3) for y in range(1126, 1184, 12)]) for x in range(70, 1160, 130)]; c, f, kc = _yer(p, t); mt = karis(rgb("#5b6b7a"), rgb(kc), .2); rc(f, 430, 1300, 860, YER + 8, mt); rc(f, 460, 1210, 500, 1304, mt); rc(f, 790, 1210, 830, 1304, mt); rc(f, 450, 1196, 840, 1218, mt); el(f, 645, 1262, 60, 40, "#9aa3ab"); el(f, 645, 1262, 20, 14, mt); cark(f, 900, 1310, 66, "#c98a2b", mt, 14); pg(f, [(520, 1300), (770, 1300), (800, 1330), (490, 1330)], "#efe3c6"); kisi(f, 330, YER + 8, 1.35, kc, tip, "", "#a3392d"); ln(f, [(354, 1186), (440, 1262), (500, 1306)], kc, 17); kisi(f, 1060, YER + 8, 1.25, kc, tip, "", "#a3392d", -1); ln(f, [(1040, 1206), (962, 1274)], kc, 16); return [Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_matbaasac(p, t): return s_matbaa(p, t, "sac")
def s_yazarkadin(p, t): return s_yazar(p, t, "kadin", "#2a1d24")
def s_asik(p, t):
    """Toros yolunda sazıyla yürüyen âşık, yayla çadırları."""
    a, d = tuval(); k0 = _k(p, 0); pg(d, [(0, 1320), (140, 1080), (260, 1170), (420, 990), (600, 1160), (760, 1040), (900, 1150), (1060, 1000), (AW, 1140), (AW, 1320)], k0); [pg(d, [(x - w, y + w * 1.2), (x, y), (x + w, y + w * 1.2), (x + w * .3, y + w * .9), (x - w * .3, y + w * 1.15)], karis(rgb("#efe9dc"), rgb(k0), .25)) for x, y, w in ((420, 990, 38), (1060, 1000, 36), (760, 1040, 28))]; b, e = tuval(); k = _k(p, 1); tepe(e, 1300, 36, k, t); rc(e, 0, 1330, AW, H, k); [cadir(e, x, 1326, .8, _u(p, 1, 2, .6), p[6]) for x in (180, 1040)]; [koyun(e, x, 1330, .8, "#e9dfca") for x in (820, 900)]
    c, f, kc = _yer(p, t); kisi(f, 600, YER + 8, 1.6, kc, "sarik", "", "#c8202f"); pg(f, [(560, 1180), (640, 1180), (648, 1212), (554, 1212)], "#a3392d"); ln(f, [(566, 1272), (770, 1130)], "#8a5526", 12); el(f, 556, 1280, 50, 36, "#c98a2b"); el(f, 556, 1280, 11, 10, "#3a2616"); [ln(f, [(560, 1276 + d), (766, 1132 + d)], "#efe3c6", 1.6) for d in (-3, 3)]; ln(f, [(630, 1160), (700, 1186), (712, 1168)], kc, 18); ln(f, [(570, 1160), (536, 1230), (560, 1270)], kc, 18); return [Katman(bitir(a), 4), Katman(bitir(b), 9), Katman(bitir(c), 16)]
def s_mecnun(p, t):
    """Ay ışığında çölde Mecnun, ceylanlar ve uzakta Leylâ'nın çadırı."""
    a, d = tuval(); el(d, 880, 1040, 84, 84, "#f6e7c1"); b, e = tuval(); k = _k(p, 1); tepe(e, 1280, 70, k, t); rc(e, 0, 1330, AW, H, k); cadir(e, 1010, 1300, .7, _k(p, 2), p[6]); kisi(e, 890, 1302, .62, _k(p, 2), "kadin", "", "#c8202f", -1); c, f, kc = _yer(p, t); x, y, z = 380, YER + 6, 1.3; q = lambda *v: [(x + z * u, y + z * w) for u, w in v]; h = karis(rgb("#b08a5a"), rgb(kc), .3); pg(f, q((-70, 0), (-52, -30), (-26, -52), (-30, -112), (-14, -126), (14, -126), (30, -112), (26, -52), (56, -34), (74, 0)), h); el(f, *q((6, -142))[0], 18, 22, "#e2bf9c"); pg(f, q((-16, -100), (-20, -150), (-6, -168), (16, -166), (22, -152), (4, -154), (-2, -136), (-4, -100)), "#2a1d14")
    g = karis(rgb("#b5824c"), rgb(kc), .15)
    for gx, gz, yo in ((610, 1.0, -1), (740, .85, -1), (170, .8, 1)): s = lambda *v: [(gx + yo * gz * u, YER + 6 + gz * w) for u, w in v]; pg(f, s((-42, -100), (50, -104), (62, -78), (46, -58), (-34, -58)), g); [ln(f, s((u, -66), (u + dd, 0)), g, 8 * gz) for u, dd in ((-34, -4), (-22, 4), (40, -2), (52, 4))]; pg(f, s((38, -96), (62, -150), (46, -154), (22, -100)), g); pg(f, s((88, -146), (60, -164), (42, -156), (46, -140), (78, -136)), g); [ln(f, s((52, -160), (50 - dd, -200)), "#3a2616", 4) for dd in (0, 10)]
    return [Katman(bitir(a), 2), Katman(bitir(b), 6), Katman(bitir(c), 12)]
def s_yaban(p, t):
    """Köye gelen şehirli: elinde bavul, uzaktan bakan köylüler."""
    b, e, k = _orta(p, t, 1320); _koy(e, p, 1300, (640, 800, 960, 1110)); c, f, kc = _yer(p, t); kisi(f, 320, YER + 8, 1.5, kc, "sac", ""); rc(f, 366, 1330, 450, YER + 4, "#8a5526"); rc(f, 394, 1314, 422, 1332, "#6b4024"); rc(f, 366, 1354, 450, 1362, "#6b4024"); [kisi(f, x, YER + 8, z, kc, tp, "", rr, -1) for x, z, tp, rr in ((760, 1.05, "kepi", "#8b7a4a"), (860, 1.0, "kadin", "#efe3c6"), (950, .7, "cocuk", "#c98a2b"), (1060, 1.05, "kepi", "#6b4024"))]; return [Katman(bitir(_uzak(p, t)), 4), Katman(bitir(b), 8), Katman(bitir(c), 14)]
def s_sato(p, t):
    """Nehir kıyısında yuvarlak kuleli şato; tek ışıklı pencere."""
    b, e = tuval(); k = _k(p, 1); m = karis(rgb("#9a8f86"), rgb(k), .45); cat = karis(rgb("#4a4a66"), rgb(k), .3); tepe(e, 1280, 40, k, t); rc(e, 380, 1130, 900, 1310, m); [rc(e, x, 1108, x + 26, 1134, m) for x in range(380, 890, 50)]; [(rc(e, x - w, 1300 - h, x + w, 1310, m), pg(e, [(x - w - 10, 1302 - h), (x, 1302 - h - w * 2.4), (x + w + 10, 1302 - h)], cat)) for x, w, h in ((380, 46, 210), (640, 62, 330), (900, 46, 210))]; kemer(e, 640, 1010, 1070, 17, p[6]); [kemer(e, x, 1160, 1206, 11, _k(p, 2)) for x in (380, 470, 540, 740, 810, 900)]; kemer(e, 640, 1200, 1310, 36, _k(p, 2)); su(e, 1304, rgb(k), rgb(p[2]), t)
    c, f = tuval(); kc = _k(p, 2); pg(f, [(0, H), (0, 1376), (420, 1384), (640, 1420), (900, 1396), (AW, 1382), (AW, H)], kc); [(kisi(f, x, 1392, 1.0, kc, "kepi", "", "#8b95a0", y), ln(f, [(x + 32 * y, 1392), (x + 32 * y, 1150)], kc, 6), pg(f, [(x + 32 * y - 9, 1154), (x + 32 * y, 1118), (x + 32 * y + 9, 1154)], "#c9ced3")) for x, y in ((150, 1), (1080, -1))]; return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 7), Katman(bitir(c), 15)]
def s_rodos(p, t):
    """Kaleli liman; sultanı taşıyan gemi yaklaşıyor."""
    b, e = tuval(); k = _k(p, 1); _surlar(e, 1300, k, p[6], 560, AW, 170, 80, 120); [ucgen_kule(e, x, 1300, 40, 230, k, _u(p, 1, 0, .3)) for x in (620, 1010)]; ln(e, [(820, 1180), (820, 1010)], k, 7); rc(e, 820, 1014, 906, 1070, "#a3262e"); rc(e, 856, 1014, 868, 1070, "#f3ede0"); rc(e, 820, 1036, 906, 1047, "#f3ede0"); su(e, 1298, rgb(k), rgb(p[2]), t); c, f = tuval(); kc = _k(p, 2); gemi(f, 330, 1366, 1.05, kc, "#efe3c6"); return [Katman(bitir(_uzak(p, t, 1180)), 3), Katman(bitir(b), 6), Katman(bitir(c), 26, 4), Katman(bitir(_deniz(p, t)), 24, 5)]
def s_palto(p, t):
    """Karlı pencere önünde boş askı ve masadaki şiir."""
    b, e, kk = _oda(p, t); g = karis(rgb(p[0]), rgb("#8fa6bf"), .3); rc(e, 640, 1040, 960, 1260, g); r = random.Random(t); [el(e, r.uniform(650, 950), r.uniform(1048, 1250), 4, 4, "#f3f6fa") for _ in range(60)]; pg(e, [(640, 1260), (640, 1236), (760, 1222), (960, 1240), (960, 1260)], "#e9eef4"); [rc(e, *q, "#6b4024") for q in ((628, 1030, 972, 1044), (628, 1256, 972, 1272), (628, 1030, 642, 1270), (958, 1030, 972, 1270), (793, 1040, 807, 1260))]; rc(e, 160, 1084, 420, 1100, "#6b4024"); [rc(e, x, 1096, x + 9, 1124, "#c98a2b") for x in (200, 285, 370)]
    c, f, kc = _yer(p, t); kisi(f, 330, YER + 8, 1.4, kc, "sac", ""); ah = karis(rgb("#8a5a34"), rgb(kc), .12); rc(f, 560, 1310, 960, 1332, ah); [rc(f, x, 1330, x + 22, YER + 8, ah) for x in (580, 920)]; pg(f, [(680, 1310), (700, 1284), (820, 1284), (812, 1310)], "#efe3c6"); return [Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_hucre(p, t):
    """19-20. yüzyıl kale hücresi: demirli pencere, masada yazan tutuklu, kapıda nöbetçi."""
    b, e, kk = _oda(p, t); r = random.Random(t); [rc(e, x + (y // 54 % 2) * 60, y, x + 114 + (y // 54 % 2) * 60, y + 48, karis(rgb(_k(p, 1)), rgb(kk), r.uniform(.1, .7))) for y in range(1036, 1400, 54) for x in range(-60, AW, 120)]; kemer(e, 640, 1050, 1220, 74, karis(rgb(p[1]), rgb(p[2]), .55)); [ln(e, [(x, 1060), (x, 1220)], "#2a2a30", 9) for x in (592, 624, 656, 688)]; ln(e, [(566, 1140), (714, 1140)], "#2a2a30", 9); rc(e, 1000, 1090, 1180, 1402, "#4a3020"); [rc(e, 1000, y, 1180, y + 14, "#2a2a30") for y in (1130, 1330)]
    c, f, kc = _yer(p, t); kisi(f, 400, YER + 8, 1.4, kc, "sac", ""); rc(f, 470, 1310, 760, 1330, "#6b4024"); [rc(f, x, 1328, x + 20, YER + 8, "#6b4024") for x in (486, 724)]; ln(f, [(424, 1180), (490, 1262), (560, 1292)], kc, 18); pg(f, [(540, 1310), (560, 1286), (660, 1286), (650, 1310)], "#efe3c6"); rc(f, 700, 1282, 716, 1310, "#efe3c6"); pg(f, [(700, 1282), (708, 1254), (716, 1282)], p[6]); kisi(f, 930, YER + 8, 1.25, kc, "kepi", "omuz", "#a3392d", -1); return [Katman(bitir(b), 5), Katman(bitir(c), 11)]
OSMANLI3 = 1                                                                 # Osmanlı Tarihi 10-18
def s_safevi(p, t):
    """Kızıl başlıklı Safevi süvarileri hücumda."""
    b, e, k = _orta(p, t); [atli(e, x, 1262, .62, k, True, False, "#2f7f5a") for x in (120, 330, 540, 750, 960, 1130)]; c, f, kc = _yer(p, t)
    for x, m in ((170, True), (600, False), (1010, True)): z = 1.35; atli(f, x, 1364, z, kc, m, not m, "#2f7f5a"); q = lambda *a: [(x + z * u, 1364 + z * v) for u, v in a]; el(f, *q((7, -124))[0], 21, 13, "#efe3c6"); pg(f, q((-3, -130), (4, -164), (10, -164), (17, -130)), "#c8202f")
    return [Katman(bitir(_uzak(p, t)), 5), Katman(bitir(b), 20, 3), Katman(bitir(c), 34, 5)]
def s_macar(p, t):
    """Ağır zırhlı Macar süvarileri."""
    b, e, k = _orta(p, t); [atli(e, x, 1262, .62, k, True, False, "#c8202f") for x in (120, 330, 540, 750, 960, 1130)]; c, f, kc = _yer(p, t); g = "#aab4bd"
    for x in (190, 620, 1030): z = 1.4; atli(f, x, 1364, z, kc, True, False, "#c8202f"); q = lambda *a: [(x + z * u, 1364 + z * v) for u, v in a]; el(f, *q((7, -122))[0], 21, 24, g); pg(f, q((-10, -124), (24, -124), (24, -118), (-10, -118)), kc); pg(f, q((-16, -104), (20, -104), (24, -62), (-16, -62)), karis(rgb(g), rgb(kc), .25)); pg(f, q((4, -142), (-22, -156), (-14, -134)), "#c8202f")
    return [Katman(bitir(_uzak(p, t)), 5), Katman(bitir(b), 20, 3), Katman(bitir(c), 32, 5)]
def s_bataklik(p, t):
    """Sazlık, su birikintileri ve başıboş bir at."""
    b, e, k = _orta(p, t); c, f, kc = _yer(p, t); r = random.Random(t); [(el(f, x, y, w, 14, karis(rgb(kc), rgb(p[2]), .4)), el(f, x + 10, y - 2, w * .6, 6, karis(rgb(kc), rgb(p[2]), .62))) for x, y, w in ((200, 1420, 170), (640, 1440, 220), (1060, 1416, 150))]
    for x in [r.uniform(0, AW) for _ in range(46)]: h = r.uniform(70, 210); ln(f, [(x, 1420), (x + r.uniform(-16, 16), 1420 - h)], kc, 5); r.random() > .4 and el(f, x, 1420 - h, 6, 20, "#6b4024")
    g, h = tuval(); q = lambda *a: [(660 + 1.5 * u, 1384 + 1.5 * v) for u, v in a]; _govde(h, q, kc, 1.5); pg(h, q((-20, -52), (14, -52), (10, -38), (-16, -38)), "#a3392d"); return [Katman(bitir(_uzak(p, t)), 4), Katman(bitir(b), 8), Katman(bitir(g), 12, 2), Katman(bitir(c), 17)]
def s_sultanotag(p, t):
    """Padişahın süslü otağı, kapıda yeniçeriler."""
    b, e, k = _orta(p, t); [cadir(e, x, 1320, .7, k, _u(p, 1, 2, .4)) for x in (90, 260, 980, 1150)]; c, f, kc = _yer(p, t); ot = karis(rgb("#a3262e"), rgb(kc), .2); al = "#e0b040"; pg(f, [(330, YER + 8), (350, 1180), (620, 1010), (890, 1180), (910, YER + 8)], ot); pg(f, [(320, 1186), (620, 1000), (920, 1186), (900, 1226), (340, 1226)], karis(rgb(ot), rgb("#ffffff"), .1)); [pg(f, [(340 + 56 * i, 1222), (396 + 56 * i, 1222), (368 + 56 * i, 1254)], al) for i in range(10)]; ln(f, [(330, 1188), (620, 1004), (910, 1188)], al, 7); [ln(f, [(x, 1254), (x + (620 - x) * -.02, YER + 6)], al, 5) for x in (430, 520, 720, 810)]; pg(f, [(560, YER + 8), (566, 1270), (620, 1236), (674, 1270), (680, YER + 8)], _k(p, 2)); el(f, 620, 992, 13, 16, al); ln(f, [(330, 1190), (250, YER)], "#e9d9b0", 4); ln(f, [(910, 1190), (990, YER)], "#e9d9b0", 4)
    for x, y in ((200, 1), (470, 1), (770, -1), (1040, -1)): kisi(f, x, YER + 10, 1.12, kc, "kepi", "yer", "#efe3c6", y); pg(f, [(x - 18 * y, YER - 214), (x - 15 * y, YER - 268), (x + 20 * y, YER - 268), (x + 22 * y, YER - 214)], "#efe3c6"); pg(f, [(x - 14 * y, YER - 262), (x - 30 * y, YER - 180), (x - 14 * y, YER - 184)], "#efe3c6")
    return [Katman(bitir(_uzak(p, t)), 4), Katman(bitir(b), 8), Katman(bitir(c), 13)]
def s_araba(p, t):
    """Gece yolunda perdeleri kapalı saltanat arabası."""
    b, e, k = _orta(p, t); [atli(e, x, 1266, .55, k, True, False, "#c8202f") for x in (120, 300, 480, 1000, 1150)]; c, f, kc = _yer(p, t); g, h = tuval(); y = YER - 4; [(_govde(h, (lambda X: lambda *a: [(X + 1.15 * u, y - 14 + 1.15 * v) for u, v in a])(x), kc, 1.15)) for x in (860, 990)]; ln(h, [(560, 1340), (880, 1322)], "#6b4024", 9); ot = karis(rgb("#a3262e"), rgb(kc), .25); pg(h, [(250, 1200), (290, 1130), (540, 1130), (580, 1200)], ot); rc(h, 262, 1196, 568, 1330, karis(rgb("#7c1f27"), rgb(kc), .2)); [rc(h, x, 1212, x + 74, 1300, "#e9d9b0") for x in (290, 378, 466)]; [ln(h, [(x + 18 * i, 1214), (x + 18 * i, 1298)], "#b89a66", 3) for x in (290, 378, 466) for i in range(1, 4)]; ln(h, [(256, 1200), (574, 1200)], "#e0b040", 8); el(h, 415, 1122, 14, 14, "#e0b040"); [teker(h, x, y - 44, 52, "#8a5526", kc) for x in (320, 512)]; kisi(h, 650, 1330, .62, kc, "sarik", "", "#c98a2b"); [(kisi(f, x, YER + 10, 1.0, kc, "sarik", "yer", rr)) for x, rr in ((90, "#35a3b0"), (180, "#c8202f"))]; return [Katman(bitir(_uzak(p, t)), 4), Katman(bitir(b), 14), Katman(bitir(c), 10), Katman(bitir(g), 24, 2)]
def s_haremoda(p, t):
    """Çinili odada mektup yazan sultan."""
    b, e, kk = _oda(p, t); r = random.Random(t); [(rc(e, x, y, x + 54, y + 54, karis(rgb("#dfe9ea"), rgb(kk), .45)), pg(e, [(x + 27, y + 8), (x + 44, y + 27), (x + 27, y + 46), (x + 10, y + 27)], karis(rgb("#2f7f9a"), rgb(kk), .25)), el(e, x + 27, y + 27, 6, 6, "#c8434a")) for x in range(0, AW, 58) for y in (1040, 1098)]; [(kemer(e, x, 1170, 1402, 84, karis(rgb(p[0]), rgb(p[1]), .5)), [ln(e, [(x + u, 1180), (x + u, 1400)], kk, 4) for u in (-42, 0, 42)], ln(e, [(x - 80, 1290), (x + 80, 1290)], kk, 4)) for x in (200, 1040)]; c, f, kc = _yer(p, t); rc(f, 360, 1340, 900, YER + 8, "#7c1f27"); [rc(f, x, 1300, x + 96, 1344, cc) for x, cc in ((370, "#c98a2b"), (790, "#2f7f88"))]
    x, y, z = 560, 1346, 1.35; q = lambda *a: [(x + z * u, y + z * v) for u, v in a]; el_ = karis(rgb("#2f6f5a"), rgb(kc), .15); pg(f, q((-72, 0), (-50, -34), (-26, -54), (-28, -112), (-13, -124), (14, -124), (28, -112), (26, -54), (54, -36), (76, 0)), el_); pg(f, q((-6, -122), (10, -122), (18, -50), (-12, -50)), "#e0b040"); el(f, *q((4, -142))[0], 17, 21, "#e9cdb0"); pg(f, q((-16, -104), (-19, -146), (-6, -164), (15, -162), (20, -150), (3, -152), (-4, -134), (-6, -104)), "#a8481f"); pg(f, q((-13, -156), (-9, -178), (14, -178), (18, -156)), "#c8202f"); pg(f, q((-12, -174), (-34, -60), (-14, -70), (-8, -150)), "#f3ede0"); rc(f, 660, 1290, 820, 1306, "#8a5a34"); [rc(f, u, 1304, u + 12, 1344, "#8a5a34") for u in (668, 800)]; pg(f, [(680, 1290), (700, 1268), (790, 1268), (778, 1290)], "#efe3c6"); ln(f, [(590, 1196), (640, 1250), (710, 1272)], el_, 16); ln(f, [(710, 1272), (732, 1232)], "#e0b040", 5); return [Katman(bitir(b), 5), Katman(bitir(c), 11)]
def s_isyan(p, t):
    """Meşaleli yeniçeriler saray kapısında."""
    b, e, k = _orta(p, t, 1320); _surlar(e, 1320, k, p[6], 0, AW, 240, 70, 110); rc(e, 500, 1080, 740, 1330, _u(p, 1, 2, .35)); [ucgen_kule(e, x, 1330, 44, 270, k, _u(p, 1, 0, .3)) for x in (490, 750)]; kemer(e, 620, 1150, 1330, 56, _k(p, 2)); c, f, kc = _yer(p, t); r = random.Random(t)
    for i, x in enumerate(range(50, 1230, 104)):
        y = 1 if x < 620 else -1; X = x + r.randint(-10, 10); kisi(f, X, YER + 12, 1.06, kc, "kepi", "", "#efe3c6", y); pg(f, [(X - 17 * y, YER - 200), (X - 14 * y, YER - 250), (X + 19 * y, YER - 250), (X + 21 * y, YER - 200)], "#efe3c6"); pg(f, [(X - 13 * y, YER - 245), (X - 28 * y, YER - 168), (X - 13 * y, YER - 172)], "#efe3c6")
        if i % 2 == 0: a = X + 40 * y; ln(f, [(X + 22 * y, 1240), (a, 1190), (a + 4 * y, 1110)], kc, 11); el(f, a + 4 * y, 1086, 40, 44, karis(rgb(p[1]), rgb("#ff9a3c"), .3)); pg(f, [(a - 13, 1112), (a - 9, 1078), (a + 4 * y, 1050), (a + 15, 1080), (a + 17, 1112)], "#e2571f"); pg(f, [(a - 5, 1112), (a + 3 * y, 1076), (a + 10, 1112)], "#ffd166")
    return [Katman(bitir(_uzak(p, t)), 4), Katman(bitir(b), 8), Katman(bitir(c), 15, 3)]
def s_yedikule(p, t):
    """Yedikule Hisarı: kalın kuleler, tek ışık, nöbetçiler."""
    b, e, k = _orta(p, t, 1320); m = karis(rgb("#9a8f86"), rgb(k), .5); rc(e, 60, 1200, 1180, 1402, m); [rc(e, x, 1178, x + 28, 1204, m) for x in range(60, 1170, 56)]
    for x, w, h in ((150, 76, 300), (420, 66, 260), (820, 66, 260), (1090, 76, 300)): rc(e, x - w, 1402 - h, x + w, 1402, karis(rgb(m), rgb("#ffffff"), .06)); [rc(e, x - w - 6 + 34 * i, 1380 - h, x - w + 14 + 34 * i, 1406 - h, karis(rgb(m), rgb("#ffffff"), .06)) for i in range(int(2 * w / 34) + 1)]; kemer(e, x, 1440 - h, 1490 - h, 11, p[6] if x == 820 else _k(p, 2))
    kemer(e, 620, 1240, 1402, 58, _k(p, 2)); c, f, kc = _yer(p, t); [kisi(f, x, YER + 10, 1.05, kc, "sarik", "yer", "#c8202f", y) for x, y in ((510, 1), (730, -1))]; [pg(f, [(x - 26, YER + 8), (x, 1200), (x + 26, YER + 8)], _k(p, 2)) for x in (290, 960)]; return [Katman(bitir(_uzak(p, t)), 4), Katman(bitir(b), 8), Katman(bitir(c), 14)]
def s_kahvehane(p, t):
    """Kapısına kilit vurulan kahvehane."""
    b, e, k = _orta(p, t, 1320); _koy(e, p, 1320, (40, 1100)); c, f, kc = _yer(p, t); m = karis(rgb("#8a5a34"), rgb(kc), .2); rc(f, 320, 1130, 920, YER + 8, m); pg(f, [(280, 1136), (360, 1050), (880, 1050), (960, 1136)], karis(rgb("#7a3f2a"), rgb(kc), .25)); [(rc(f, x, 1186, x + 130, 1310, _k(p, 2)), [ln(f, [(x + u, 1186), (x + u, 1310)], m, 6) for u in (32, 65, 98)], ln(f, [(x, 1248), (x + 130, 1248)], m, 6)) for x in (360, 750)]; rc(f, 550, 1190, 690, YER + 8, "#4a3020"); ln(f, [(620, 1194), (620, YER + 6)], kc, 5); [ln(f, [(556, 1230 + d), (684, 1330 - d)], "#9aa3ab", 9) for d in (0, 100)]; rc(f, 594, 1262, 646, 1308, "#e0b040"); el(f, 620, 1282, 6, 6, "#2a1d14"); [kisi(f, x, YER + 10, 1.05, kc, "sarik", "", rr, y) for x, rr, y in ((160, "#35a3b0", 1), (250, "#c98a2b", 1), (1040, "#c8202f", -1))]; return [Katman(bitir(_uzak(p, t)), 4), Katman(bitir(b), 8), Katman(bitir(c), 13)]
def s_kosk(p, t):
    """Kubbeli, geniş saçaklı saray köşkü ve Haliç."""
    b, e = tuval(); k = _k(p, 1); su(e, 1240, rgb(_u(p, 1, 0)), rgb(p[2]), t); pg(e, [(0, 1250), (180, 1200), (400, 1222), (520, 1250)], k); camii(e, 210, 1212, .5, k, p[6], 2); c, f, kc = _yer(p, t); rc(f, 0, 1360, AW, YER + 8, karis(rgb("#cdbb98"), rgb(kc), .35)); m = karis(rgb("#e4dcc8"), rgb(kc), .18); ci = karis(rgb("#2f7f9a"), rgb(kc), .15); kr = karis(rgb("#7f8c96"), rgb(kc), .2); rc(f, 470, 1180, 1010, 1364, m); rc(f, 490, 1196, 990, 1250, ci); [pg(f, [(500 + 40 * i, 1223), (518 + 40 * i, 1204), (536 + 40 * i, 1223), (518 + 40 * i, 1242)], "#dfe9ea") for i in range(12)]; pg(f, [(400, 1186), (500, 1130), (980, 1130), (1080, 1186)], kr); kubbe(f, 740, 1134, 116, kr); ln(f, [(740, 1034), (740, 990)], "#e0b040", 7); [kemer(f, x, 1262, 1364, 30, p[6]) for x in (540, 640, 840, 940)]; kemer(f, 740, 1256, 1364, 38, _k(p, 2)); [rc(f, x, 1186, x + 12, 1364, m) for x in (412, 1056)]; kisi(f, 300, 1366, 1.2, kc, "sarik", "", "#c8202f"); return [Katman(bitir(_uzak(p, t, 1180)), 3), Katman(bitir(b), 6), Katman(bitir(c), 12)]
YAZARLAR2 = 1                                                                # 20. yüzyıl yazarları
def s_kaldirim(p, t):
    """Gece sokağı: lambalar, kaldırım ve tek başına yürüyen adam."""
    b, e, k = _orta(p, t, 1320); r = random.Random(t); x = -20
    while x < AW: w = r.randint(130, 190); h = r.randint(260, 380); m = _u(p, 1, 0, .25); rc(e, x, 1402 - h, x + w, 1402, m); pg(e, [(x - 8, 1404 - h), (x + w / 2, 1362 - h), (x + w + 8, 1404 - h)], k); [rc(e, x + 24 + 50 * i, 1430 - h + 74 * j, x + 48 + 50 * i, 1466 - h + 74 * j, p[6] if r.random() > .72 else _k(p, 2)) for i in range(int((w - 30) // 50)) for j in range(3)]; x += w + 6
    c, f, kc = _yer(p, t); rc(f, 0, YER + 2, AW, YER + 16, karis(rgb("#8b8f98"), rgb(kc), .45))
    for x in (230, 640, 1050): rc(f, x - 5, 1130, x + 5, YER + 6, kc); el(f, x, 1112, 62, 62, karis(rgb(p[1]), rgb(p[6]), .3)); el(f, x, 1112, 21, 25, p[6]); pg(f, [(x - 22, 1092), (x, 1074), (x + 22, 1092)], kc)
    g, h = tuval(); kisi(h, 470, YER + 10, 1.15, kc, "sac", "", None, 1); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13), Katman(bitir(g), 24, 2)]
def s_saatci(p, t):
    """Duvarı farklı vakitleri gösteren saatlerle dolu dükkân."""
    b, e, k = _oda(p, t); r = random.Random(t)
    for i, (x, y, q) in enumerate(((130, 1140, 58), (300, 1100, 44), (450, 1170, 66), (640, 1110, 50), (800, 1180, 60), (960, 1100, 46), (1110, 1170, 62), (250, 1240, 46), (620, 1250, 44), (960, 1240, 46))):
        el(e, x, y, q, q, ("#8a5a34", "#c98a2b", "#2f7f88")[i % 3]); el(e, x, y, q - 9, q - 9, "#f3ead4"); a, z = r.uniform(0, 6.28), r.uniform(0, 6.28); [el(e, x + (q - 17) * math.cos(j * math.pi / 6), y + (q - 17) * math.sin(j * math.pi / 6), 3, 3, "#4a3020") for j in range(12)]; ln(e, [(x, y), (x + q * .42 * math.cos(a), y + q * .42 * math.sin(a))], "#2a1d14", 6); ln(e, [(x, y), (x + q * .64 * math.cos(z), y + q * .64 * math.sin(z))], "#2a1d14", 4); el(e, x, y, 5, 5, "#c8202f")
    c, f, kc = _yer(p, t); rc(f, 380, 1322, 860, 1340, "#8a5a34"); rc(f, 396, 1338, 844, YER + 8, "#6b4024"); teker(f, 720, 1298, 24, "#e0b040", kc); kisi(f, 250, YER + 10, 1.1, kc, "sac", "", None, 1); kisi(f, 990, YER + 10, 1.1, kc, "sac", "", None, -1); return [Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_pamuk(p, t):
    """Çukurova: pamuk tarlasında çalışan ırgatlar, arkada Toroslar."""
    b, e = tuval(); k = _k(p, 1); pg(e, [(0, 1300), (120, 1130), (240, 1210), (400, 1060), (560, 1200), (720, 1090), (880, 1210), (1040, 1070), (1240, 1230), (1240, 1420), (0, 1420)], _u(p, 1, 0, .4)); rc(e, 0, 1290, AW, 1420, k); c, f, kc = _yer(p, t); [kisi(f, x, YER - 6, 1.0, kc, tp, "", rr, y) for x, tp, rr, y in ((260, "kadin", "#c8434a", 1), (560, "sac", None, -1), (860, "kadin", "#c98a2b", 1), (1080, "cocuk", None, -1))]; r = random.Random(t)
    for y in (1392, 1424, 1462):
        for x in range(-10, AW, 58): X = x + r.randint(-10, 10); [ln(f, [(X, y + 14), (X + u, y - 24)], "#3f5a34", 5) for u in (-15, 0, 15)]; [el(f, X + u, y - 26 + v, 11, 10, "#f6f1e6") for u, v in ((-15, 0), (15, 2), (0, -9))]
    return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 14)]
def s_diken(p, t):
    """Dikenli düzlükte ateşler, dağa bakan genç."""
    b, e = tuval(); k = _k(p, 1); pg(e, [(300, 1420), (520, 1200), (640, 1230), (860, 1010), (1010, 1130), (1100, 1080), (1300, 1300), (1300, 1420)], _u(p, 1, 0, .3)); rc(e, 0, 1330, AW, 1420, k); c, f, kc = _yer(p, t); r = random.Random(t)
    for x in [r.uniform(0, AW) for _ in range(38)]:
        h = r.uniform(40, 96); ln(f, [(x, 1424), (x, 1416 - h)], kc, 5); [ln(f, [(x, 1416 - h * q), (x + s * 20, 1400 - h * q)], kc, 4) for q in (.35, .65) for s in (-1, 1)]; el(f, x, 1412 - h, 10, 10, "#7a4a8a"); [ln(f, [(x, 1412 - h), (x + 17 * math.cos(a), 1412 - h + 17 * math.sin(a))], "#7a4a8a", 3) for a in (3.5, 4.2, 4.7, 5.3, 5.9)]
    kisi(f, 380, YER + 10, 1.3, kc, "sac", "", None, 1); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 14)]
def s_arzuhalci(p, t):
    """Şemsiye altında daktilosuyla arzuhalci ve sıra bekleyen köylüler."""
    b, e, k = _orta(p, t, 1320); _koy(e, p, 1320, (60, 1060)); c, f, kc = _yer(p, t); ln(f, [(420, 1040), (420, YER)], "#8a5a34", 10); [pg(f, [(420, 1010), (220 + 80 * i, 1100), (300 + 80 * i, 1100)], cc) for i, cc in enumerate(("#c8434a", "#efe3c6", "#c8434a", "#efe3c6", "#c8434a"))]; kisi(f, 380, YER + 6, 1.05, kc, "sac", "", None, 1); rc(f, 450, 1312, 690, 1326, "#8a5a34"); [rc(f, x, 1324, x + 12, YER + 6, "#6b4024") for x in (462, 666)]; pg(f, [(520, 1312), (532, 1272), (632, 1272), (644, 1312)], "#3b4a57"); rc(f, 514, 1258, 650, 1274, "#5c6d7b"); rc(f, 544, 1212, 620, 1262, "#f6f1e6"); [ln(f, [(552, 1224 + 11 * i), (612 - 14 * (i % 2), 1224 + 11 * i)], "#7d8791", 3) for i in range(3)]; [el(f, 542 + 14 * i, 1300, 4, 4, "#f6f1e6") for i in range(7)]; [kisi(f, x, YER + 10, 1.12, kc, tp, "", rr, -1) for x, tp, rr in ((800, "kadin", "#c98a2b"), (920, "sac", None), (1040, "kadin", "#2f7f88"))]; return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_kuzeysehir(p, t):
    """Karlı kuzey şehri: soğan kubbeler ve tek başına yürüyen adam."""
    b, e, k = _orta(p, t, 1320); m = _u(p, 1, 0, .3)
    for x, w, h, cc in ((170, 34, 210, "#2f7f88"), (300, 46, 300, "#c98a2b"), (420, 34, 230, "#a3392d"), (860, 40, 260, "#2f7f5a"), (1010, 30, 200, "#c98a2b")): cc = karis(rgb(cc), rgb(k), .3); rc(e, x - w, 1402 - h, x + w, 1402, m); el(e, x, 1372 - h, w * 1.12, w * 1.1, cc); pg(e, [(x - w * .7, 1348 - h), (x, 1290 - h), (x + w * .7, 1348 - h)], cc); ln(e, [(x, 1292 - h), (x, 1268 - h)], "#e0b040", 5); [rc(e, x - 9, 1430 - h + 60 * i, x + 9, 1456 - h + 60 * i, p[6]) for i in range(2)]
    rc(e, 500, 1250, 780, 1402, m); [rc(e, 524 + 52 * i, 1280 + 56 * j, 548 + 52 * i, 1312 + 56 * j, p[6] if (i + j) % 2 else k) for i in range(5) for j in range(2)]; c, f, kc = _yer(p, t); r = random.Random(t); [el(f, x, YER + 14, 130, 16, "#dfe6ee") for x in range(0, AW + 100, 120)]; rc(f, 0, YER + 12, AW, YER + 44, "#dfe6ee"); [el(f, r.uniform(0, AW), r.uniform(960, 1390), 4, 4, "#f4f7fb") for _ in range(80)]; kisi(f, 660, YER + 12, 1.25, kc, "sac", "", None, -1); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 14)]
def s_yolyari(p, t):
    """Uzayan yolun tam ortasında duran adam."""
    b, e, k = _orta(p, t, 1300); rc(e, 0, 1296, AW, 1420, k); pg(e, [(600, 1296), (640, 1296), (930, 1420), (310, 1420)], _u(p, 1, 2, .5)); [pg(e, [(620 - w, y), (620 + w, y), (620 + w * 1.25, y + h), (620 - w * 1.25, y + h)], p[6]) for y, w, h in ((1304, 2, 8), (1320, 4, 12), (1344, 6, 18), (1378, 9, 26))]
    for i in range(5):
        for s in (-1, 1): d = i / 4; x = 620 + s * (70 + 460 * d ** 1.4); y = 1298 + 90 * d; h = 70 + 210 * d; ln(e, [(x, y), (x, y - h)], k, 4 + 8 * d); el(e, x, y - h, 18 + 44 * d, 34 + 74 * d, _u(p, 1, 0, .2) if s < 0 else karis(rgb("#b5642a"), rgb(k), .45))
    c, f, kc = _yer(p, t); kisi(f, 620, YER + 10, 1.2, kc, "sac", "", None, 1); return [Katman(bitir(_uzak(p, t, 1180)), 3), Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_tablo(p, t):
    """Sergide kürk mantolu bir kadın portresine bakan adam (temsilî, yüzsüz)."""
    b, e, k = _oda(p, t); rc(e, 500, 1040, 760, 1352, "#c98a2b"); rc(e, 518, 1058, 742, 1334, "#3b2a3f"); pg(e, [(536, 1334), (556, 1236), (600, 1206), (660, 1206), (704, 1236), (724, 1334)], "#8a5a34"); [el(e, x, y, 24, 19, "#a8744a") for x, y in ((574, 1226), (600, 1208), (660, 1208), (686, 1226), (630, 1220))]; rc(e, 616, 1176, 644, 1212, "#e6c8ab"); el(e, 630, 1146, 34, 44, "#2a1a16"); el(e, 630, 1154, 25, 34, "#e6c8ab"); pg(e, [(600, 1140), (616, 1108), (652, 1110), (662, 1146), (636, 1124)], "#2a1a16"); [(rc(e, x, 1120, x + 150, 1270, "#8a5a34"), rc(e, x + 12, 1132, x + 138, 1258, cc)) for x, cc in ((150, "#2f5f6a"), (940, "#5a6b3a"))]; c, f, kc = _yer(p, t); kisi(f, 400, YER + 10, 1.35, kc, "sac", "", None, 1); [ln(f, [(x, YER), (x, 1300)], "#c98a2b", 7) for x in (480, 780)]; ln(f, [(480, 1306), (630, 1330), (780, 1306)], "#a3262e", 7); return [Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_orman(p, t):
    """Sınır ormanı: sisli ağaçlar, yerde kalmış bavul ve gözlük."""
    b, e, k = _orta(p, t); r = random.Random(t); [(rc(e, x, 1010, x + w, 1410, _u(p, 1, 0, .2)), [ln(e, [(x + w / 2, y), (x + w / 2 + s * 60, y - 40)], _u(p, 1, 0, .2), 6) for y, s in ((1110, 1), (1170, -1))]) for x, w in ((60, 20), (210, 26), (360, 18), (520, 24), (690, 20), (840, 26), (1000, 18), (1130, 24))]; c, f, kc = _yer(p, t); [(rc(f, x, 960, x + w, YER + 8, kc), [ln(f, [(x + w / 2, y), (x + w / 2 + s * 90, y - 60)], kc, 10) for y, s in ((1080, 1), (1150, -1), (1220, 1))]) for x, w in ((120, 42), (960, 46), (1150, 40))]; rc(f, 560, 1316, 720, 1402, "#8a5a34"); rc(f, 560, 1350, 720, 1360, "#5a3820"); [ln(f, [(612, 1316), (612, 1298), (668, 1298), (668, 1316)], "#5a3820", 8)]; [el(f, x, 1352, 9, 9, "#e0b040") for x in (590, 690)]; [(el(f, x, 1398, 17, 14, "#dfe6ee"), el(f, x, 1398, 12, 9, kc)) for x in (780, 820)]; ln(f, [(795, 1397), (805, 1397)], "#dfe6ee", 4); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_bogazbank(p, t):
    """Boğaz kıyısında bankta oturan adam, martılar ve vapur."""
    b, e = tuval(); k = _k(p, 1); su(e, 1240, rgb(_u(p, 1, 0)), rgb(p[2]), t); pg(e, [(0, 1250), (200, 1190), (420, 1220), (640, 1180), (900, 1216), (1240, 1170), (1240, 1250)], k); camii(e, 960, 1200, .5, k, p[6], 2); g, h = tuval(); pg(h, [(300, 1296), (330, 1334), (590, 1334), (624, 1296)], "#1f2a36"); rc(h, 340, 1262, 580, 1298, "#efe6d2"); rc(h, 380, 1236, 540, 1264, "#efe6d2"); rc(h, 440, 1184, 478, 1240, "#c98a2b"); rc(h, 440, 1184, 478, 1198, "#1f2a36"); [rc(h, 356 + 34 * i, 1272, 374 + 34 * i, 1288, p[6]) for i in range(6)]; c, f, kc = _yer(p, t); [ln(f, [(x - 24, y - 10), (x - 8, y - 18), (x, y), (x + 8, y - 18), (x + 24, y - 10)], "#f4f0e6", 5) for x, y in ((250, 1080), (420, 1130), (700, 1060), (820, 1130))]; rc(f, 740, 1330, 1010, 1344, "#8a5a34"); rc(f, 740, 1284, 1010, 1298, "#8a5a34"); [rc(f, x, 1284, x + 10, YER + 8, kc) for x in (760, 980)]; z = 1.25; q = lambda *a: [(850 - z * u, 1332 + z * v) for u, v in a]; pg(f, q((-20, 2), (-24, -62), (-12, -80), (12, -80), (24, -62), (22, 2)), kc); pg(f, q((-14, -14), (46, -14), (48, 54), (32, 54), (30, 6), (-14, 6)), kc); el(f, *q((2, -100))[0], 21, 24, "#e6c8ab"); pg(f, q((-20, -92), (-20, -118), (0, -128), (19, -118), (14, -108), (-6, -106), (-10, -90)), "#2a1a16"); return [Katman(bitir(_uzak(p, t, 1180)), 3), Katman(bitir(b), 6), Katman(bitir(g), 22, 2), Katman(bitir(c), 12)]
def s_otelpencere(p, t):
    """Otel odası: büyük pencereden Boğaz, masada kitaplaşmamış şiirler."""
    b, e, k = _oda(p, t); rc(e, 330, 1030, 910, 1310, "#8a5a34"); rc(e, 346, 1046, 894, 1294, karis(rgb(p[2]), rgb(p[6]), .25)); el(e, 740, 1130, 38, 38, p[6]); rc(e, 346, 1206, 894, 1294, _u(p, 1, 0, .4)); camii(e, 500, 1208, .5, k, p[6], 2); ln(e, [(620, 1046), (620, 1294)], "#8a5a34", 12); [pg(e, [(x, 1020), (x + 90 * s, 1020), (x + 60 * s, 1180), (x + 80 * s, 1330), (x, 1330)], "#a3262e") for x, s in ((300, 1), (940, -1))]; c, f, kc = _yer(p, t); rc(f, 520, 1326, 960, 1342, "#8a5a34"); [rc(f, x, 1340, x + 14, YER + 8, "#6b4024") for x in (536, 930)]; r = random.Random(t); [pg(f, [(x, 1326 - 4 * i), (x + 6, 1318 - 4 * i), (x + 92, 1318 - 4 * i), (x + 88, 1326 - 4 * i)], "#f3ead4" if i % 2 else "#d9cbaa") for x in (560, 690) for i in range(9)]; rc(f, 860, 1290, 868, 1326, "#e0b040"); pg(f, [(836, 1290), (850, 1256), (878, 1256), (892, 1290)], p[6]); kisi(f, 400, YER + 10, 1.35, kc, "sac", "", None, 1); return [Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_cezaevi(p, t):
    """Cumhuriyet dönemi cezaevi: demirli pencere, masada yazan tutuklu, kapıda nöbetçi (şapkalı değil)."""
    b, e, kk = _oda(p, t); r = random.Random(t); [rc(e, x + (y // 54 % 2) * 60, y, x + 114 + (y // 54 % 2) * 60, y + 48, karis(rgb(_k(p, 1)), rgb(kk), r.uniform(.1, .7))) for y in range(1036, 1400, 54) for x in range(-60, AW, 120)]; kemer(e, 640, 1050, 1220, 74, karis(rgb(p[1]), rgb(p[2]), .55)); [ln(e, [(x, 1060), (x, 1220)], "#2a2a30", 9) for x in (592, 624, 656, 688)]; ln(e, [(566, 1140), (714, 1140)], "#2a2a30", 9); rc(e, 1000, 1090, 1180, 1402, "#4a3020"); [rc(e, 1000, y, 1180, y + 14, "#2a2a30") for y in (1130, 1330)]
    c, f, kc = _yer(p, t); kisi(f, 400, YER + 8, 1.4, kc, "sac", ""); rc(f, 470, 1310, 760, 1330, "#6b4024"); [rc(f, x, 1328, x + 20, YER + 8, "#6b4024") for x in (486, 724)]; ln(f, [(424, 1180), (490, 1262), (560, 1292)], kc, 18); pg(f, [(540, 1310), (560, 1286), (660, 1286), (650, 1310)], "#efe3c6"); rc(f, 700, 1282, 716, 1310, "#efe3c6"); pg(f, [(700, 1282), (708, 1254), (716, 1282)], p[6]); kisi(f, 930, YER + 8, 1.25, kc, "sac", "", None, -1); pg(f, [(900, 1152), (902, 1126), (956, 1126), (958, 1152)], "#4a5a3c"); pg(f, [(884, 1158), (890, 1150), (958, 1150), (958, 1158)], "#33402a"); return [Katman(bitir(b), 5), Katman(bitir(c), 11)]
OSMANLI4 = 1                                                                 # Osmanlı Tarihi 19-26 ve 23 Nisan
def _kafa(f, x, y, z, bas, kc):
    """Omuz üstü figür: fes, kalpak, sarık ya da şapkasız."""
    pg(f, [(x - 34 * z, y + 78 * z), (x - 26 * z, y + 18 * z), (x + 26 * z, y + 18 * z), (x + 34 * z, y + 78 * z)], kc); el(f, x, y, 17 * z, 20 * z, "#d9b48f")
    if bas == "fes": pg(f, [(x - 16 * z, y - 8 * z), (x - 13 * z, y - 34 * z), (x + 13 * z, y - 34 * z), (x + 16 * z, y - 8 * z)], "#a3262e")
    elif bas == "kalpak": pg(f, [(x - 19 * z, y - 6 * z), (x - 16 * z, y - 36 * z), (x + 16 * z, y - 36 * z), (x + 19 * z, y - 6 * z)], "#33281f")
    elif bas == "sarik": el(f, x, y - 17 * z, 22 * z, 12 * z, "#efe9dc"); el(f, x, y - 27 * z, 11 * z, 9 * z, "#a3262e")
def s_meclis1920(p, t):
    """İlk Meclis salonu: okul sıraları, kürsü, sac soba ve asma lambalar."""
    b, e, k = _oda(p, t); [(rc(e, x, 1080, x + 110, 1250, karis(rgb(p[2]), rgb(p[6]), .3)), rc(e, x + 50, 1080, x + 60, 1250, k), rc(e, x, 1160, x + 110, 1168, k)) for x in (110, 1020)]; [(ln(e, [(x, 1036), (x, 1110)], "#c9a15a", 5), el(e, x, 1140, 54, 50, karis(rgb(k), rgb(p[6]), .35)), pg(e, [(x - 34, 1126), (x, 1096), (x + 34, 1126)], "#c9a15a"), el(e, x, 1140, 13, 17, p[6])) for x in (390, 850)]; bayrak(e, 452, 1064, 116, 0); bayrak(e, 672, 1064, 116, 0); kisi(e, 620, 1318, .95, "#17141c", "kalpak", "", None, 1); rc(e, 520, 1250, 720, 1402, "#8a5a34"); rc(e, 506, 1238, 734, 1256, "#a9733f"); rc(e, 250, 1240, 306, 1402, "#3a3f46"); rc(e, 268, 1040, 288, 1242, "#3a3f46"); rc(e, 260, 1320, 296, 1350, "#ff8a3c"); c, f, kc = _yer(p, t); r = random.Random(t)
    for j, y in enumerate((1310, 1362)):
        for i, x in enumerate(range(70 + 50 * j, AW - 20, 124)): 390 < x < 830 and j == 0 or _kafa(f, x, y, 1.0 + .14 * j, r.choice(("fes", "kalpak", "sarik", "kalpak")), kc)
        for x in range(10 + 60 * j, AW, 248): 380 < x + 110 < 850 and j == 0 or rc(f, x, y + 48, x + 220, y + 66, "#8a5a34")
    return [Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_acilisalaysiz(p, t): return s_acilisalay(p, t, 0)
def s_acilisalay(p, t, by=1):
    """Cami önünde toplanan halk (by: ay yıldızlı bayraklarla)."""
    b, e, k = _orta(p, t, 1320); camii(e, 620, 1320, .95, k, p[6], 2); _koy(e, p, 1320, (20, 1080)); c, f, kc = _yer(p, t); [(ln(f, [(x, YER), (x, 1060)], "#e9dcc0", 6), bayrak(f, x, 1064, 110, 0) if by else pg(f, [(x, 1064), (x + 110, 1080), (x + 96, 1106), (x + 110, 1132), (x, 1140)], "#2f7f5a")) for x in ((230, 640, 1010) if by else (640,))]; r = random.Random(t); [_kafa(f, x, y, z, r.choice(("fes", "kalpak", "sarik", "sarik")), kc) for y, z, a in ((1300, .95, 0), (1348, 1.15, 40)) for x in range(30 + a, AW, 82)]; return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_cocukbayram(p, t):
    """Bayram günü: bayrak sallayan çocuklar ve balonlar."""
    b, e, k = _orta(p, t, 1320); _koy(e, p, 1320, (40, 1060)); c, f, kc = _yer(p, t); [(ln(f, [(x + 200 * i, 1050), (x + 200 * i + 100, 1086), (x + 200 * i + 200, 1050)], "#e9dcc0", 4), [pg(f, [(x + 200 * i + u, y), (x + 200 * i + u + 34, y + 4), (x + 200 * i + u + 17, y + 44)], cc) for u, y, cc in ((14, 1056, "#e2434a"), (62, 1072, "#ffd166"), (110, 1074, "#35a3b0"), (156, 1060, "#e2434a"))]) for x in (0,) for i in range(6)]
    for i, (x, kiz, y) in enumerate(((120, 0, 1), (300, 1, 1), (480, 0, 1), (720, 1, -1), (900, 0, -1), (1090, 1, -1))):
        cc = ("#e2434a", "#35a3b0", "#ffc247", "#e2434a", "#35a3b0", "#ffc247")[i]; Y = YER + 8; sc = ("#2a1a16", "#6b4024")[i % 2]; X = x + 62 * y
        [rc(f, x + u, Y - 54, x + u + 17, Y, "#d9b48f" if kiz else "#22304a") for u in (-22, 5)]; [rc(f, x + u, Y - 12, x + u + 21, Y, "#17141c") for u in (-25, 4)]
        pg(f, [(x - 26, Y - 128), (x + 26, Y - 128), (x + (46 if kiz else 30), Y - 46), (x - (46 if kiz else 30), Y - 46)], cc); pg(f, [(x - 15, Y - 128), (x + 15, Y - 128), (x, Y - 106)], "#f6f1e6")
        ln(f, [(x + 24 * y, Y - 116), (X - 14 * y, Y - 150), (X, Y - 190)], cc, 14); el(f, X, Y - 194, 9, 9, "#e2bf9c"); ln(f, [(x - 24 * y, Y - 116), (x - 42 * y, Y - 74)], cc, 14)
        el(f, x, Y - 168, 34, 38, "#e2bf9c"); pg(f, [(x - 36, Y - 164), (x - 34, Y - 198), (x, Y - 214), (x + 34, Y - 198), (x + 36, Y - 164), (x + 24, Y - 184), (x - 24, Y - 184)], sc); [el(f, x + u, Y - 166, 4, 5, "#17141c") for u in (-12, 12)]; ln(f, [(x - 10, Y - 150), (x, Y - 145), (x + 10, Y - 150)], "#a3392d", 4)
        if kiz: [(el(f, x + u, Y - 150, 11, 20, sc), el(f, x + u, Y - 170, 8, 8, "#f6f1e6")) for u in (-38, 38)]
        if i % 2 == 0: ln(f, [(X, Y - 186), (X, Y - 262)], "#e9dcc0", 5); bayrak(f, X, Y - 262, 84, 0)
        else: ln(f, [(X, Y - 190), (X + 6, Y - 240)], "#e9dcc0", 3); el(f, X + 6, Y - 272, 27, 34, ("#ffd166", "#35a3b0", "#e2434a")[i // 2])
    return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13, 1)]
def s_bariscadiri(p, t):
    """Barış görüşmesi: masanın iki yanında sarıklı ve şapkalı elçiler."""
    b, e, k = _oda(p, t); [pg(e, [(x, 1036), (x + 70, 1036), (x + 35 + s, 1200), (x + 20 * (s > 0), 1402), (x, 1402)], "#a3262e") for x, s in ((0, 10), (380, 10), (790, 10), (1170, 10))]; [pg(e, [(x, 1036), (x + 154, 1036), (x + 77, 1096)], "#e0b040") for x in range(0, AW, 154)]; kemer(e, 620, 1150, 1402, 70, karis(rgb(p[2]), rgb(p[6]), .3)); c, f, kc = _yer(p, t); [kisi(f, x, YER + 8, 1.2, kc, "sarik", "", rr, 1) for x, rr in ((110, "#2f7f88"), (225, "#c98a2b"), (345, "#c8202f"))]
    for x, cc in ((900, "#2f4f7a"), (1015, "#5a6b3a"), (1130, "#7a3f5a")): kisi(f, x, YER + 8, 1.2, kc, "sac", "", None, -1); z = 1.2; y = YER + 8 - 212 * z; pg(f, [(x - 40, y + 30), (x - 18, y + 4), (x + 18, y + 4), (x + 40, y + 30), (x, y + 38)], cc); ln(f, [(x - 38, y + 29), (x, y + 36), (x + 38, y + 29)], "#e0b040", 4)
    el(f, 620, 1318, 196, 26, "#8a5a34"); rc(f, 596, 1320, 644, YER + 8, "#6b4024"); pg(f, [(520, 1318), (550, 1300), (700, 1300), (690, 1318)], "#efe3c6"); el(f, 640, 1311, 9, 6, "#c8202f"); [ln(f, [(x, 1308), (x + 24, 1262)], "#f3ede0", 5) for x in (470, 736)]; return [Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_lale(p, t):
    """Kandillerle aydınlanan lale bahçesi, sırtında mum taşıyan kaplumbağalar."""
    b, e, k = _orta(p, t, 1300); rc(e, 0, 1300, AW, 1420, k); m = karis(rgb("#e4dcc8"), rgb(k), .45); rc(e, 420, 1190, 820, 1310, m); pg(e, [(380, 1196), (450, 1140), (790, 1140), (860, 1196)], karis(rgb("#7f8c96"), rgb(k), .3)); kubbe(e, 620, 1144, 62, karis(rgb("#7f8c96"), rgb(k), .3)); [kemer(e, x, 1226, 1310, 22, p[6]) for x in (480, 550, 690, 760)]; kemer(e, 620, 1222, 1310, 26, p[6]); [_servi(e, x, 1310, 170, k) if "_servi" in globals() else pg(e, [(x - 24, 1310), (x, 1120), (x + 24, 1310)], k) for x in (120, 250, 990, 1120)]; c, f, kc = _yer(p, t); r = random.Random(t)
    for j, y in enumerate((1392, 1440)):
        for x in range(16 + 28 * j, AW, 56): h = r.randint(56, 84) + 14 * j; cc = r.choice(("#e2434a", "#ffc247", "#f3ede0", "#c8569a")); ln(f, [(x, y + 20), (x, y - h)], "#3f7a4a", 5); pg(f, [(x, y + 6), (x - 16, y - h * .5), (x - 5, y + 4)], "#3f7a4a"); pg(f, [(x - 13, y - h - 4), (x - 15, y - h - 40), (x - 6, y - h - 24), (x, y - h - 46), (x + 6, y - h - 24), (x + 15, y - h - 40), (x + 13, y - h - 4), (x, y - h + 6)], cc)
    g, h = tuval(); [(el(h, x, 1476, 36, 22, "#6b7a3a"), rc(h, x - 40, 1478, x + 40, 1490, "#4a5a2c"), el(h, x + 44, 1474, 11, 9, "#8a9a4a"), rc(h, x - 5, 1424, x + 5, 1456, "#f3ede0"), el(h, x, 1412, 26, 28, karis(rgb(kc), rgb(p[6]), .35)), pg(h, [(x - 6, 1424), (x, 1400), (x + 6, 1424)], p[6])) for x in (240, 660, 1040)]; return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13), Katman(bitir(g), 22)]
def s_matbaasarik(p, t): return s_matbaa(p, t, "sarik")
def s_nizam(p, t):
    """Talim yapan yeni ordu: düzgün saflar, önde subay."""
    b, e, k = _orta(p, t, 1310); m = _u(p, 1, 0, .3); rc(e, 140, 1170, 1100, 1402, m); pg(e, [(110, 1176), (170, 1124), (1070, 1124), (1130, 1176)], k); [rc(e, x, y, x + 34, y + 46, p[6] if (x // 70 + y) % 3 else k) for x in range(180, 1070, 70) for y in (1200, 1276)]; c, f, kc = _yer(p, t); ln(f, [(150, YER), (150, 1010)], kc, 8); pg(f, [(150, 1014), (300, 1036), (276, 1066), (300, 1098), (150, 1100)], "#c8202f")
    for x in range(330, 1200, 92): kisi(f, x, YER + 8, 1.08, "#22304a", "kepi", "omuz", "#c8202f", -1); [ln(f, [(x - 12, 1240 + 26 * j), (x + 12, 1258 + 26 * j)], "#e9dcc0", 4) for j in range(1)]
    kisi(f, 230, YER + 8, 1.2, kc, "kepi", "yer", "#c8202f", 1); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_neyzen(p, t):
    """Sarayda ney üfleyen padişah ve dinleyenler."""
    b, e, k = _oda(p, t); [kemer(e, x, 1070, 1300, 80, karis(rgb(p[0]), rgb(p[1]), .5)) for x in (200, 620, 1040)]; [el(e, x, 1090, 5, 5, "#ffe9b0") for x in (180, 640, 1020)]; [(ln(e, [(x, 1036), (x, 1100)], "#c9a15a", 4), el(e, x, 1130, 48, 48, karis(rgb(k), rgb(p[6]), .35)), pg(e, [(x - 16, 1112), (x + 16, 1112), (x + 10, 1150), (x - 10, 1150)], p[6])) for x in (410, 830)]; c, f, kc = _yer(p, t); rc(f, 430, 1330, 810, YER + 8, "#7c1f27"); rc(f, 430, 1326, 810, 1340, "#e0b040"); z = 1.35
    q = lambda *a: [(600 + z * u, 1334 + z * v) for u, v in a]; pg(f, q((-74, 0), (-50, -32), (-26, -52), (-28, -112), (-12, -124), (14, -124), (28, -110), (26, -52), (52, -32), (74, 0)), "#2f5f7a"); pg(f, q((-6, -122), (8, -122), (14, -40), (-10, -40)), "#e0b040"); el(f, *q((4, -142))[0], 23, 28, "#e2bf9c"); el(f, *q((2, -164))[0], 33, 19, "#f3ede0"); el(f, *q((2, -178))[0], 15, 13, "#c8202f"); pg(f, q((-10, -132), (16, -132), (6, -112)), "#4a3020"); ln(f, q((14, -134), (78, -66)), "#e9c98a", 9); ln(f, q((-20, -104), (18, -84), (40, -104)), "#2f5f7a", 20); ln(f, q((26, -96), (46, -66), (58, -86)), "#2f5f7a", 18)
    [kisi(f, x, YER + 8, 1.12, kc, "sarik", "", rr, y) for x, rr, y in ((130, "#c8202f", 1), (250, "#c98a2b", 1), (980, "#2f7f88", -1), (1100, "#c8202f", -1))]; return [Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_kazan(p, t):
    """Et Meydanı: devrilmiş yeniçeri kazanı, boş kışla, uzakta duman."""
    b, e, k = _orta(p, t, 1320); m = _u(p, 1, 0, .3); rc(e, 60, 1180, 1180, 1402, m); [kemer(e, x, 1230, 1402, 34, _k(p, 2) if i % 3 else "#ff9a3c") for i, x in enumerate(range(130, 1160, 98))]; pg(e, [(40, 1186), (90, 1130), (1150, 1130), (1200, 1186)], k); [el(e, x, y, w, w * .8, karis(rgb(p[1]), rgb(k), .45)) for x, y, w in ((300, 1100, 50), (350, 1050, 64), (420, 1000, 78), (860, 1090, 46), (910, 1040, 60))]; c, f, kc = _yer(p, t); el(f, 640, 1320, 160, 92, "#8a5526"); el(f, 760, 1320, 44, 92, "#4a2c18"); el(f, 760, 1320, 34, 78, "#1c120c"); [ln(f, [(560, y), (540, y + s * 34), (590, y + s * 40)], "#c98a2b", 9) for y, s in ((1240, -1), (1398, 1))]; pg(f, [(806, 1396), (850, 1376), (960, 1384), (1010, 1400)], "#d9cbaa"); [pg(f, [(x, YER + 8), (x + 4, YER - 44), (x + 40, YER - 52), (x + 46, YER + 8)], "#efe9dc") for x in (250, 1060)]; return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 14)]
def s_gulhane(p, t):
    """Gülhane'de kürsüden okunan ferman ve dinleyen kalabalık."""
    b, e, k = _orta(p, t, 1310); [(rc(e, x - 8, 1190, x + 8, 1400, k), el(e, x, 1150, 74, 84, _u(p, 1, 0, .25))) for x in (60, 240, 1010, 1180)]; m = karis(rgb("#e4dcc8"), rgb(k), .4); rc(e, 380, 1150, 620, 1402, m); pg(e, [(350, 1156), (420, 1100), (580, 1100), (650, 1156)], k); [kemer(e, x, 1186, 1270, 24, p[6]) for x in (430, 500, 570)]; c, f, kc = _yer(p, t); rc(f, 700, 1270, 900, YER + 8, "#8a5a34"); rc(f, 684, 1256, 916, 1276, "#a9733f"); kisi(f, 800, 1262, 1.1, kc, "kepi", "", "#a3262e", -1); pg(f, [(720, 1096), (778, 1090), (780, 1180), (722, 1186)], "#f3ead4"); [ln(f, [(730, y), (770, y - 4)], "#9a8a68", 3) for y in (1112, 1128, 1144, 1160)]; ln(f, [(790, 1110), (750, 1140)], kc, 14); r = random.Random(t); [_kafa(f, x, y, z, r.choice(("fes", "sarik", "fes", "kalpak", "yok")), kc) for y, z, a in ((1306, .95, 0), (1356, 1.15, 40)) for x in range(30 + a, AW, 84) if not (660 < x < 940 and y < 1320)]; return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_yanangemi(p, t):
    """Limanda yanan yelkenli savaş gemileri."""
    b, e = tuval(); k = _k(p, 1); pg(e, [(0, 1260), (180, 1160), (380, 1210), (600, 1130), (860, 1210), (1060, 1150), (1240, 1220), (1240, 1290), (0, 1290)], k); su(e, 1264, rgb(_u(p, 1, 0)), rgb("#ff9a3c"), t); L = [Katman(bitir(_uzak(p, t, 1180)), 3), Katman(bitir(b), 6)]
    for x, y, z in ((250, 1320, .9), (960, 1310, .85), (600, 1400, 1.25)):
        g, h = tuval(); q = lambda *a: [(x + z * u, y + z * v) for u, v in a]; c1 = _k(p, 2); [el(h, *q((u, v))[0], z * w, z * w * .85, karis(rgb(p[1]), rgb("#3a3036"), .6)) for u, v, w in ((40, -230, 46), (76, -290, 58), (124, -350, 70))]; [ln(h, q((u, -40), (u, -v)), c1, 9 * z) for u, v in ((-90, 210), (0, 250), (90, 200))]; [ln(h, q((u - w, -v), (u + w, -v)), c1, 6 * z) for u, v, w in ((-90, 170, 40), (0, 200, 48), (0, 130, 56), (90, 160, 38))]; pg(h, q((-90, -166), (-50, -166), (-58, -100), (-86, -110)), "#d9cbaa"); pg(h, q((-170, -56), (170, -56), (190, -78), (140, 10), (-130, 10)), c1); [rc(h, *q((u, -36))[0], *q((u + 14, -22))[0], "#ff9a3c") for u in range(-110, 120, 34)]
        for u, w in ((-70, 40), (10, 56), (90, 44)): pg(h, q((u - w * .6, -54), (u - w * .5, -100), (u - w * .1, -80), (u, -60 - w * 1.9), (u + w * .3, -96), (u + w * .6, -112), (u + w * .6, -54)), "#e2571f"); pg(h, q((u - w * .3, -54), (u, -58 - w), (u + w * .34, -54)), "#ffd166")
        L.append(Katman(bitir(g), 10 + 8 * z, 2))
    return L
def s_telgraf(p, t):
    """Bozkırda uzanan telgraf direkleri."""
    b, e, k = _orta(p, t); c, f, kc = _yer(p, t); X = [(90, 470, 1.0), (430, 400, .84), (700, 330, .7), (910, 270, .56), (1070, 220, .45), (1190, 180, .36)]
    for i, (x, h, z) in enumerate(X):
        rc(f, x - 9 * z, YER + 10 - h, x + 9 * z, YER + 10, "#6b4024"); [(rc(f, x - 70 * z, YER + 10 - h + y * z, x + 70 * z, YER + 10 - h + (y + 12) * z, "#6b4024"), [rc(f, x + u * z - 6 * z, YER + 10 - h + (y - 18) * z, x + u * z + 6 * z, YER + 10 - h + y * z, "#dfe9ea") for u in (-60, 60)]) for y in (24, 74)]
        if i + 1 < len(X): x2, h2, z2 = X[i + 1]; [ln(f, [(x + u * z + (x2 + u * z2 - x - u * z) * q, YER + 10 - h + (y - 14) * z + (h - h2 + (y - 14) * (z2 - z)) * q + 60 * z * 4 * q * (1 - q) * .5) for q in [j / 10 for j in range(11)]], "#f3ede0", 3) for y in (24, 74) for u in (-60, 60)]
    [el(f, x, y, 9, 7, p[6]) for x, y in ((262, 968), (566, 1042))]; kisi(f, 250, YER + 8, 1.05, kc, "kepi", "", "#a3262e", 1); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 12)]
def s_koguslamba(p, t):
    """Askerî hastane koğuşu: elinde lambayla dolaşan hemşire."""
    b, e, k = _oda(p, t); [kemer(e, x, 1060, 1230, 46, karis(rgb(p[0]), rgb(p[1]), .5)) for x in (150, 440, 800, 1090)]; c, f, kc = _yer(p, t); [(rc(f, x, 1330, x + 300, 1352, "#dfe6ea"), rc(f, x, 1350, x + 300, 1364, "#6b4024"), [rc(f, x + u, 1362, x + u + 12, YER + 8, "#6b4024") for u in (8, 280)], pg(f, [(x + 70, 1332), (x + 90, 1300), (x + 270, 1306), (x + 296, 1332)], "#a3b4bd"), rc(f, x + 6, 1312, x + 64, 1332, "#f3ede0"), el(f, x + 44, 1302, 19, 17, "#d9b48f"), ln(f, [(x + 30, 1292), (x + 58, 1290)], "#f6f1e6", 9)) for x in (20, 880)]; el(f, 700, 1252, 120, 120, karis(rgb(kc), rgb(p[6]), .22)); el(f, 700, 1252, 62, 62, karis(rgb(kc), rgb(p[6]), .45)); kisi(f, 590, YER + 8, 1.35, kc, "kadin", "", "#f3ede0", 1); pg(f, [(566, 1260), (612, 1260), (626, YER + 4), (560, YER + 4)], "#f3ede0"); ln(f, [(606, 1230), (650, 1250), (694, 1226)], kc, 15); ln(f, [(694, 1226), (700, 1240)], "#c9a15a", 4); rc(f, 684, 1240, 716, 1280, p[6]); rc(f, 680, 1234, 720, 1242, "#c9a15a"); rc(f, 680, 1278, 720, 1286, "#c9a15a"); return [Katman(bitir(b), 5), Katman(bitir(c), 12)]
OSMANLI5 = 1                                                                 # Osmanlı Tarihi 27-31 ve yazarlar 3
def _fesli(f, x, y, z, kc, yon=1, kar=0, tuf=1):
    """Geç Osmanlı askeri: haki palto, fes ya da kabalak, omuzda tüfek."""
    kisi(f, x, y, z, kc, "kepi", "omuz" if tuf else "", "#a3262e" if not kar else "#6b5a44", yon)
def s_plevne(p, t):
    """Toprak tabya: siperde fesli askerler, uzun namlulu top, uzakta kuşatan ateşler."""
    b, e, k = _orta(p, t, 1300); r = random.Random(t); [(cadir(e, x, 1306, .42, k, "#ffb45c")) for x in range(40, AW, 110)]; [el(e, x, 1240 - r.randint(0, 60), 26, 20, karis(rgb(p[1]), rgb(k), .5)) for x in range(90, AW, 210)]; g, h = tuval(); kc = _k(p, 2); [_fesli(h, x, 1360, 1.05, "#2c3550", y) for x, y in ((110, 1), (230, 1), (350, 1), (900, 1), (1020, 1), (1140, 1))]; rc(h, 560, 1262, 800, 1286, "#5b6470"); rc(h, 540, 1254, 610, 1294, "#5b6470"); teker(h, 610, 1306, 46, "#8a5526", kc); el(h, 822, 1274, 30, 24, "#ffd166"); el(h, 850, 1268, 22, 18, "#ff9a3c"); c, f = tuval(); pg(f, [(0, H), (0, 1330), (420, 1316), (470, 1352), (740, 1352), (790, 1316), (1240, 1330), (1240, H)], kc); [(el(f, x, 1326 + (x // 62 % 2) * 6, 38, 17, karis(rgb("#b89a66"), rgb(kc), .35))) for x in list(range(20, 440, 62)) + list(range(812, 1240, 62))]; return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(g), 11), Katman(bitir(c), 14)]
def s_geyik(p, t):
    """Makedonya dağları: bir avuç asker ve onlara eşlik eden geyik."""
    b, e = tuval(); k = _k(p, 1); pg(e, [(0, 1420), (0, 1220), (200, 1060), (380, 1200), (560, 1010), (780, 1190), (960, 1040), (1240, 1230), (1240, 1420)], k); [pg(e, [(x - 30, 1400), (x, 1250 - x % 50), (x + 30, 1400)], _k(p, 2)) for x in (60, 170, 1010, 1130, 1210)]; c, f, kc = _yer(p, t); [_fesli(f, x, YER + 8, 1.1, kc) for x in (120, 230, 340, 450)]; z = 1.5; q = lambda *a: [(840 + z * u, YER + 6 + z * v) for u, v in a]; br = "#a8703f"
    [pg(f, q((u, -62), (u + 12, -62), (u + 9, 0), (u + 3, 0)), br) for u in (-52, -36, 26, 40)]; pg(f, q((-60, -66), (-54, -98), (-10, -104), (36, -100), (56, -92), (58, -64), (30, -56), (-40, -56)), br); pg(f, q((34, -98), (52, -146), (70, -140), (58, -84)), br); pg(f, q((50, -148), (62, -160), (76, -154), (94, -140), (90, -132), (66, -136)), br); el(f, *q((70, -149))[0], 4, 4, "#1c120c"); pg(f, q((-60, -92), (-72, -80), (-58, -78)), "#f3e4c8"); [ln(f, q(*a), "#e9d9b0", 6) for a in (((58, -158), (48, -190), (58, -222)), ((50, -190), (30, -206)), ((52, -204), (72, -222)), ((66, -158), (80, -188), (98, -210)), ((79, -186), (62, -200)), ((86, -196), (106, -194)))]; [el(f, *q((u, v))[0], 5, 4, "#f3e4c8") for u, v in ((-30, -88), (-12, -92), (6, -86), (-20, -78))]; return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_hurriyet(p, t):
    """Meydanda bayraklarla kutlama yapan fesli kalabalık."""
    b, e, k = _orta(p, t, 1320); r = random.Random(t); x = -10
    while x < AW: w = r.randint(150, 200); h = r.randint(200, 280); m = _u(p, 1, 0, .25); rc(e, x, 1402 - h, x + w, 1402, m); pg(e, [(x - 8, 1404 - h), (x + w / 2, 1366 - h), (x + w + 8, 1404 - h)], k); [rc(e, x + 26 + 52 * i, 1430 - h + 70 * j, x + 52 + 52 * i, 1466 - h + 70 * j, p[6]) for i in range(int((w - 30) // 52)) for j in range(2)]; x += w + 6
    c, f, kc = _yer(p, t); [(ln(f, [(x, YER), (x, y)], "#e9dcc0", 6), bayrak(f, x, y + 4, 104, 0)) for x, y in ((130, 1080), (420, 1030), (760, 1060), (1040, 1026))]
    for y, z, a in ((1296, .95, 0), (1350, 1.15, 40)):
        for i, x in enumerate(range(30 + a, AW, 82)): (ln(f, [(x + 22 * z, y + 26), (x + 40 * z, y - 44)], kc, 13), el(f, x + 41 * z, y - 50, 9, 9, "#d9b48f")) if i % 3 == 0 else None; _kafa(f, x, y, z, r.choice(("fes", "fes", "fes", "sarik", "yok")), kc)
    return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13, 1)]
def s_colucak(p, t):
    """Çölde siper alan askerler ve tepelerinde ilk savaş uçağı."""
    b, e, k = _orta(p, t, 1320); [ (rc(e, x - 5, 1230, x + 5, 1402, k), [pg(e, [(x, 1232), (x + s * 60, 1206), (x + s * 84, 1256), (x + s * 40, 1232)], k) for s in (-1, 1)], [pg(e, [(x, 1232), (x + s * 30, 1172), (x + s * 66, 1184), (x + s * 26, 1206)], k) for s in (-1, 1)]) for x in (140, 1090)]; c, f, kc = _yer(p, t); [_fesli(f, x, YER + 8, 1.08, kc, y) for x, y in ((230, 1), (350, 1))]; [(kisi(f, x, YER + 8, 1.08, kc, "sarik", "omuz", "#c98a2b", y)) for x, y in ((470, 1), (900, -1), (1010, -1))]; g, h = tuval(); q = lambda *a: [(640 + 1.5 * u, 1010 + 1.5 * v) for u, v in a]; c1 = "#d9cbaa"; c2 = "#6b4024"
    pg(h, q((-110, -4), (60, -12), (74, 0), (60, 12), (-110, 6)), c1); rc(h, *q((-10, -46))[0], *q((40, -38))[0], c2); rc(h, *q((-16, 14))[0], *q((36, 22))[0], c2); pg(h, q((-14, -46), (46, -46), (40, -38), (-20, -38)), c1); pg(h, q((-20, 14), (42, 14), (36, 22), (-26, 22)), c1); [ln(h, q((u, -38), (u - 4, 14)), c2, 4) for u in (-8, 30)]; pg(h, q((-110, -4), (-128, -34), (-106, -34), (-92, -6)), c1); ln(h, q((76, -34), (76, 34)), c2, 6); el(h, *q((14, -20))[0], 13, 15, "#4a3020"); [el(h, *q((u, 36))[0], 13, 13, c2) for u in (2, 24)]; g2, h2 = tuval(); el(h2, 650, 1120, 11, 15, "#3a3f46"); el(h2, 650, 1176, 11, 15, "#3a3f46"); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 12), Katman(bitir(g), 34, 4), Katman(bitir(g2), 20)]
def s_edirne(p, t):
    """Edirne: dört minareli büyük cami, surlar ve kuşatma ateşi."""
    b, e, k = _orta(p, t, 1310); camii(e, 640, 1310, 1.15, k, p[6], 4); _surlar(e, 1330, k, p[6], 0, AW, 90, 40, 130); r = random.Random(t); [el(e, x + u, y + v, w, w * .8, karis(rgb(p[1]), rgb(k), .45)) for x, y in ((160, 1170), (1090, 1150)) for u, v, w in ((0, 0, 34), (26, -44, 46), (64, -100, 58))]; c, f, kc = _yer(p, t); [_fesli(f, x, YER + 8, 1.05, kc, y) for x, y in ((120, 1), (230, 1), (340, 1), (900, -1), (1010, -1), (1120, -1))]; return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_muhacir(p, t):
    """Göç yolu: kağnı, bohçalar ve yürüyen aileler."""
    b, e, k = _orta(p, t, 1310); _koy(e, p, 1310, (60, 190)); [el(e, x, y, w, w * .8, karis(rgb(p[1]), rgb(k), .5)) for x, y, w in ((130, 1150, 30), (150, 1110, 42), (184, 1060, 54))]; c, f, kc = _yer(p, t); g, h = tuval(); y = YER + 4; pg(h, [(330, 1310), (640, 1310), (660, 1270), (310, 1270)], "#8a5a34"); [el(h, x, 1254, 48, 30, cc) for x, cc in ((370, "#c8434a"), (450, "#efe3c6"), (530, "#2f7f88"), (600, "#c98a2b"))]; el(h, 440, 1214, 44, 28, "#7a3f5a"); teker(h, 420, y - 52, 50, "#8a5526", kc); teker(h, 580, y - 52, 50, "#8a5526", kc); ln(h, [(650, 1300), (850, 1312)], "#6b4024", 9); X, z = 830, 1.15; o = lambda *a: [(X + z * u, y + z * v) for u, v in a]; pg(h, o((-70, -88), (50, -92), (74, -110), (100, -106), (112, -84), (92, -72), (66, -70), (56, -46), (-64, -42)), "#4a3428"); [rc(h, *o((u, -50))[0], *o((u + 13, 0))[0], "#4a3428") for u in (-60, -40, 30, 48)]; ln(h, o((84, -108), (96, -132), (112, -130)), "#efe3c6", 6); [kisi(f, x, YER + 8, zz, kc, tp, "", rr, 1) for x, zz, tp, rr in ((90, 1.05, "kadin", "#c98a2b"), (190, .8, "cocuk", None), (1000, 1.1, "sarik", "#a3262e"), (1100, 1.05, "kadin", "#c8434a"), (1185, .8, "cocuk", None))]; return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 12), Katman(bitir(g), 14, 1)]
def s_karyuruyus(p, t):
    """Karlı dağda tipiye karşı tek sıra yürüyen askerler."""
    b, e = tuval(); k = _k(p, 1); r = random.Random(t); D = [(0, 1190), (180, 1050), (330, 1160), (560, 960), (760, 1130), (960, 1010), (1240, 1200)]; pg(e, [(0, 1420)] + D + [(1240, 1420)], k); [pg(e, [(x, y), (x - 70, y + 66), (x - 34, y + 52), (x - 10, y + 82), (x + 24, y + 50), (x + 70, y + 72)], "#dfe6ee") for x, y in ((180, 1050), (560, 960), (960, 1010))]; c, f = tuval(); ak = karis(rgb("#dfe6ee"), rgb(p[0]), .12); pg(f, [(0, H), (0, 1400), (300, 1376), (640, 1394), (960, 1360), (1240, 1384), (1240, H)], ak)
    for i, x in enumerate(range(90, 1230, 126)):
        y = 1404 - 12 * math.sin(x / 200); kisi(f, x, y, 1.02 - .03 * (i % 3), "#2c3040", "sac", "omuz", None, 1); pg(f, [(x - 22, y - 196), (x - 18, y - 230), (x + 18, y - 230), (x + 24, y - 196)], "#6b5a44"); rc(f, x - 22, y - 172, x + 20, y - 156, "#8a7a62"); el(f, x, y + 2, 46, 11, "#ffffff"); el(f, x - 2, y - 230, 20, 6, "#f3f6fa")
    g, h = tuval(); [ln(h, [(x, y), (x - 26, y + 9)], "#f4f7fb", 4) for x, y in [(r.uniform(0, AW), r.uniform(860, 1460)) for _ in range(130)]]; return [Katman(bitir(_uzak(p, t, 1180)), 3), Katman(bitir(b), 6), Katman(bitir(c), 12), Katman(bitir(g), 40, 6)]
def s_karmezar(p, t):
    """Karın altında kalmış tüfekler ve bir fener: anma."""
    b, e = tuval(); k = _k(p, 1); pg(e, [(0, 1420), (0, 1200), (260, 1040), (480, 1170), (740, 990), (980, 1140), (1240, 1060), (1240, 1420)], k); [pg(e, [(x, y), (x - 60, y + 56), (x - 24, y + 44), (x + 6, y + 70), (x + 60, y + 58)], "#dfe6ee") for x, y in ((260, 1040), (740, 990))]; c, f = tuval(); ak = karis(rgb("#dfe6ee"), rgb(p[0]), .12); pg(f, [(0, H), (0, 1380), (320, 1360), (700, 1386), (1240, 1356), (1240, H)], ak); r = random.Random(t)
    for x in (150, 300, 450, 790, 940, 1090): ln(f, [(x, 1390), (x + 6, 1230)], "#6b4024", 9); ln(f, [(x + 4, 1262), (x + 7, 1190)], "#3a3f46", 6); el(f, x + 7, 1204, 27, 19, "#6b5a44"); el(f, x + 7, 1194, 20, 7, "#f4f7fb"); el(f, x, 1392, 40, 13, "#ffffff")
    el(f, 620, 1340, 96, 96, karis(rgb(ak), rgb(p[6]), .5)); rc(f, 600, 1312, 640, 1372, p[6]); rc(f, 594, 1304, 646, 1314, "#3a3f46"); rc(f, 594, 1370, 646, 1380, "#3a3f46"); [el(f, r.uniform(0, AW), r.uniform(880, 1360), 4, 4, "#f4f7fb") for _ in range(70)]; return [Katman(bitir(_uzak(p, t, 1180)), 3), Katman(bitir(b), 6), Katman(bitir(c), 12)]
def s_yediarkadas(p, t):
    """Tepede yan yana yedi arkadaş, aşağıda şehrin ışıkları."""
    b, e, k = _orta(p, t, 1320); r = random.Random(t); [rc(e, x, 1402 - h, x + 40, 1402, _u(p, 1, 0, .25)) for x in range(0, AW, 46) for h in (r.randint(50, 130),)]; [rc(e, x, y, x + 9, y + 12, p[6]) for x, y in [(r.randrange(6, AW, 23), r.randrange(1300, 1396, 24)) for _ in range(60)]]; c, f, kc = _yer(p, t); pg(f, [(120, YER + 10), (330, 1366), (900, 1362), (1120, YER + 10)], kc); [kisi(f, x, 1376 - 6 * (i % 2), 1.06 + .05 * (i % 3), kc, "sac", "", None, 1 if i < 4 else -1) for i, x in enumerate(range(350, 920, 90))]; return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_kuslar(p, t):
    """Ağaç altında kitap okuyan çocuk ve çevresinde kuşlar."""
    b, e, k = _orta(p, t, 1320); _koy(e, p, 1320, (900, 1060)); c, f, kc = _yer(p, t); pg(f, [(300, YER + 8), (330, 1200), (318, 1060), (392, 1060), (384, 1200), (420, YER + 8)], "#6b4024"); [el(f, x, y, w, w * .82, cc) for x, y, w, cc in ((240, 1070, 110, "#2f6f4a"), (460, 1060, 116, "#2f6f4a"), (350, 1000, 140, "#3a8457"), (350, 1070, 90, "#3a8457"))]; Y = YER + 6; pg(f, [(560, Y), (576, Y - 88), (640, Y - 88), (656, Y)], "#e2434a"); rc(f, 600, Y - 26, 740, Y, "#22304a"); rc(f, 726, Y - 34, 748, Y, "#17141c"); el(f, 608, Y - 126, 34, 38, "#e2bf9c"); pg(f, [(572, Y - 122), (574, Y - 156), (608, Y - 172), (642, Y - 156), (644, Y - 122), (632, Y - 142), (584, Y - 142)], "#2a1a16"); [el(f, 608 + u, Y - 124, 4, 5, "#17141c") for u in (4, 22)]; ln(f, [(634, Y - 78), (680, Y - 58)], "#e2434a", 15); pg(f, [(650, Y - 74), (690, Y - 60), (730, Y - 74), (730, Y - 42), (690, Y - 28), (650, Y - 42)], "#f6f1e6"); ln(f, [(690, Y - 60), (690, Y - 28)], "#c9b98f", 4)
    for x, y, cc, s in ((800, 1376, "#c98a2b", 1), (880, 1384, "#35a3b0", -1), (960, 1372, "#e2434a", -1), (520, 1000, "#ffc247", 1), (720, 1130, "#35a3b0", 1), (840, 1080, "#ffc247", -1), (980, 1150, "#c98a2b", -1)): el(f, x, y, 24, 17, cc); el(f, x + 20 * s, y - 13, 12, 12, cc); pg(f, [(x + 30 * s, y - 16), (x + 44 * s, y - 11), (x + 30 * s, y - 8)], "#ff9a3c"); pg(f, [(x - 16 * s, y - 4), (x - 46 * s, y - 14), (x - 40 * s, y + 6)], cc); pg(f, [(x - 6 * s, y - 6), (x - 26 * s, y - (34 if y < 1200 else 2)), (x + 10 * s, y - 2)], karis(rgb(cc), rgb("#ffffff"), .3)); el(f, x + 23 * s, y - 15, 2.6, 2.6, "#17141c")
    return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_okuyankiz(p, t):
    """Kitaplık önünde koltukta koyu gözlüklü düşünür, ona kitap okuyan kızı."""
    b, e, k = _oda(p, t); r = random.Random(t)
    for y in (1040, 1130, 1220):
        rc(e, 0, y + 80, AW, y + 90, "#6b4024"); x = 6
        while x < AW - 20: w = r.randint(14, 30); h = r.randint(48, 74); rc(e, x, y + 80 - h, x + w, y + 80, karis(rgb(r.choice(("#a3392d", "#2f7f88", "#c98a2b", "#5a6b3a", "#7a3f5a"))), rgb(k), .35)); x += w + 3
    c, f, kc = _yer(p, t); Y = YER + 6; sk = "#e2bf9c"; pg(f, [(250, Y), (250, 1200), (290, 1160), (410, 1160), (440, 1200), (440, Y)], "#7c1f27"); rc(f, 240, 1290, 540, 1350, "#8f2a33"); rc(f, 250, 1346, 530, Y, "#7c1f27"); pg(f, [(316, 1300), (310, 1212), (334, 1190), (396, 1190), (420, 1212), (426, 1300)], "#22304a"); pg(f, [(330, 1290), (500, 1290), (512, 1306), (512, Y), (480, Y), (476, 1324), (330, 1324)], "#22304a"); rc(f, 472, Y - 14, 530, Y, "#17141c"); el(f, 368, 1150, 31, 37, sk); pg(f, [(336, 1146), (338, 1116), (368, 1102), (400, 1114), (402, 1140), (388, 1128), (350, 1130)], "#8f8f96"); rc(f, 366, 1140, 402, 1156, "#17141c"); ln(f, [(338, 1144), (368, 1146)], "#17141c", 5); ln(f, [(408, 1220), (440, 1284), (490, 1282)], "#22304a", 18)
    pg(f, [(780, Y), (790, 1330), (930, 1330), (940, Y)], "#6b4024"); pg(f, [(700, Y), (724, 1318), (770, 1300), (792, 1216), (812, 1204), (858, 1204), (880, 1220), (888, 1336), (740, 1350), (736, Y)], "#c98a2b"); el(f, 832, 1164, 28, 34, sk); pg(f, [(800, 1160), (806, 1126), (836, 1114), (866, 1130), (878, 1190), (884, 1240), (856, 1230), (854, 1150), (822, 1138)], "#4a2c18"); ln(f, [(806, 1226), (766, 1262), (732, 1256)], "#c98a2b", 17); pg(f, [(666, 1238), (704, 1252), (744, 1238), (744, 1276), (704, 1290), (666, 1276)], "#f6f1e6"); ln(f, [(704, 1252), (704, 1290)], "#c9b98f", 4); return [Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_enstitu(p, t):
    """Köy enstitüsü: duvar ören, fidan diken, mandolin çalan öğrenciler."""
    b, e, k = _orta(p, t, 1310); m = karis(rgb("#d9c29a"), rgb(k), .35); rc(e, 330, 1170, 900, 1402, m); pg(e, [(300, 1176), (380, 1112), (850, 1112), (930, 1176)], karis(rgb("#a3392d"), rgb(k), .3)); [rc(e, x, 1212, x + 44, 1270, p[6]) for x in (370, 450, 530, 660, 740, 820)]; rc(e, 588, 1290, 642, 1402, "#6b4024"); ln(e, [(980, 1402), (980, 1080)], "#e9dcc0", 6); bayrak(e, 980, 1084, 110, 0); c, f, kc = _yer(p, t); [rc(f, 40 + 62 * i + 31 * (j % 2), YER - 30 * j - 24, 98 + 62 * i + 31 * (j % 2), YER - 30 * j + 2, "#b5642a") for j in range(4) for i in range(4 - j // 2)]; kisi(f, 330, YER + 8, 1.12, kc, "sac", "", None, -1); ln(f, [(316, 1236), (270, 1262), (240, 1256)], kc, 14); rc(f, 210, 1240, 262, 1264, "#b5642a")
    kisi(f, 560, YER + 8, 1.1, "#5a2f3a", "sac", "", None, 1); el(f, 584, 1268, 30, 24, "#c98a2b"); el(f, 588, 1266, 8, 8, "#4a2c18"); ln(f, [(608, 1256), (668, 1216)], "#8a5a34", 10); ln(f, [(556, 1230), (584, 1276)], "#5a2f3a", 13); [ln(f, [(x, YER), (x, YER - 76)], "#6b4024", 6) or el(f, x, YER - 92, 27, 33, "#3a8457") for x in (780, 1150)]; kisi(f, 900, YER + 8, 1.1, kc, "sac", "", None, -1); ln(f, [(892, 1240), (846, 1282)], kc, 13); ln(f, [(858, 1220), (818, YER + 4)], "#8a5a34", 8); pg(f, [(806, YER - 26), (832, YER - 22), (824, YER + 12), (800, YER + 6)], "#aab4bd"); kisi(f, 1040, YER + 8, 1.05, "#2f4f5a", "sac", "", None, -1); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_ozan(p, t):
    """Köy evinin önünde, ağaç altında oturup bağlama çalan kasketli ozan."""
    b, e, k = _orta(p, t, 1310); _koy(e, p, 1310, (880, 1030, 1150)); c, f, kc = _yer(p, t); pg(f, [(170, YER + 8), (196, 1200), (188, 1050), (250, 1050), (246, 1200), (280, YER + 8)], "#6b4024"); [el(f, x, y, w, w * .8, cc) for x, y, w, cc in ((120, 1056, 104, "#2f6f4a"), (320, 1050, 110, "#2f6f4a"), (220, 990, 130, "#3a8457"))]; Y = YER + 6; rc(f, 440, 1330, 720, 1348, "#8a5a34"); [rc(f, x, 1346, x + 14, Y, "#6b4024") for x in (460, 690)]; el_ = "#2c3550"; pg(f, [(528, 1332), (522, 1226), (548, 1200), (612, 1200), (638, 1226), (640, 1332)], el_); pg(f, [(556, 1204), (580, 1252), (604, 1204)], "#f3ede0"); [pg(f, [(u, 1322), (u + 42, 1322), (u + 40, Y - 8), (u + 8, Y - 8)], "#22263a") for u in (532, 594)]; [rc(f, u, Y - 14, u + 50, Y, "#17141c") for u in (532, 598)]; el(f, 582, 1160, 31, 37, "#d9b48f"); ln(f, [(574, 1160), (588, 1161)], "#4a3020", 4); ln(f, [(598, 1161), (608, 1160)], "#4a3020", 4); ln(f, [(584, 1180), (604, 1180)], "#4a3a30", 6); pg(f, [(550, 1138), (556, 1112), (584, 1104), (612, 1114), (616, 1138)], "#5a4a3a"); pg(f, [(584, 1132), (634, 1138), (630, 1146), (584, 1142)], "#4a3a2c")
    pg(f, [(500, 1300), (510, 1262), (556, 1250), (596, 1268), (590, 1296), (548, 1322)], "#c98a2b"); el(f, 548, 1286, 9, 9, "#4a2c18"); ln(f, [(588, 1274), (790, 1186)], "#8a5a34", 11); [ln(f, [(780 + 10 * i, 1196 - 6 * i), (776 + 10 * i, 1178 - 6 * i)], "#e9d9b0", 4) for i in range(3)]; ln(f, [(530, 1230), (506, 1276), (546, 1290)], el_, 19); ln(f, [(632, 1230), (680, 1262), (706, 1226)], el_, 18); el(f, 548, 1290, 11, 9, "#d9b48f"); el(f, 706, 1222, 11, 11, "#d9b48f"); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_kalabalik(p, t):
    """Aynı yöne yürüyen şehir kalabalığı ve ters yönde duran tek kişi."""
    b, e, k = _orta(p, t, 1320); r = random.Random(t); x = -10
    while x < AW: w = r.randint(90, 150); h = r.randint(260, 460); rc(e, x, 1402 - h, x + w, 1402, _u(p, 1, 0, .25)); [rc(e, x + 16 + 32 * i, 1424 - h + 46 * j, x + 34 + 32 * i, 1448 - h + 46 * j, p[6] if r.random() > .6 else k) for i in range(int((w - 20) // 32)) for j in range(int((h - 30) // 46))]; x += w + 5
    c, f, kc = _yer(p, t); [kisi(f, x, YER - 10, 1.0, _u(p, 1, 2, .5), "sac", "", None, 1) for x in range(40, AW, 92)]; [kisi(f, x, YER + 10, 1.14, kc, "sac", "", None, 1) for x in (90, 200, 310, 420, 850, 960, 1070, 1180)]; kisi(f, 635, YER + 14, 1.3, "#e0a040", "sac", "", None, -1); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 14)]
def s_teodolit(p, t):
    """Yol ve köprü şantiyesinde ölçüm yapan mühendis."""
    b, e = tuval(); k = _k(p, 1); pg(e, [(0, 1420), (0, 1200), (240, 1170), (330, 1420)], k); pg(e, [(900, 1420), (980, 1160), (1240, 1130), (1240, 1420)], k); rc(e, 200, 1190, 1060, 1214, "#8b8f98"); [kemer(e, x, 1232, 1420, 74, karis(rgb(p[2]), rgb(p[1]), .4)) for x in (440, 620, 800)]; [rc(e, x - 8, 1212, x + 8, 1420, "#8b8f98") for x in (350, 530, 710, 890)]; ln(e, [(1000, 1160), (1000, 960), (760, 960)], "#e0a040", 11); ln(e, [(1000, 990), (900, 960)], "#e0a040", 6); ln(e, [(790, 960), (790, 1080)], "#e9dcc0", 4); rc(e, 760, 1080, 820, 1104, "#b5642a"); c, f, kc = _yer(p, t); kisi(f, 330, YER + 8, 1.3, kc, "sac", "", None, 1); [ln(f, [(452, 1240), (x, YER + 6)], "#e0a040", 9) for x in (400, 456, 510)]; rc(f, 424, 1196, 484, 1242, "#c8202f"); rc(f, 480, 1206, 512, 1226, "#3a3f46"); el(f, 454, 1190, 15, 11, "#3a3f46"); ln(f, [(980, YER + 6), (980, 1180)], "#f3ede0", 12); [rc(f, 974, y, 986, y + 26, "#c8202f") for y in range(1190, 1390, 52)]; kisi(f, 1050, YER + 8, 1.15, kc, "sac", "", None, -1); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
SPOR1 = 1                                                                    # Sporcular, bestekârlar, Osmanlı 32-34, 19 Mayıs
_TEN = "#e2bf9c"
def _spor(f, x, Y, z, ust, sort, kol, bacak, sac="#2a1a16", egim=0, coz="#f3ede0"):
    """Sporcu: kol ve bacaklar omuz/kalçaya göre nokta listeleriyle verilir."""
    q = lambda a: [(x + z * u, Y + z * v) for u, v in a]
    for b in bacak: ln(f, q(b), _TEN, 17 * z); ln(f, q([((b[-2][0] + b[-1][0]) / 2, (b[-2][1] + b[-1][1]) / 2), b[-1]]), coz, 17 * z); X, V = q([b[-1]])[0]; el(f, X + 5 * z, V, 15 * z, 8 * z, "#17141c")
    for a in kol: ln(f, q(a), _TEN, 13 * z); X, V = q([a[-1]])[0]; el(f, X, V, 8 * z, 8 * z, _TEN)
    pg(f, q([(-24 + egim, -176), (24 + egim, -176), (22, -92), (-22, -92)]), ust); pg(f, q([(-24, -98), (24, -98), (32, -58), (4, -58), (0, -72), (-4, -58), (-32, -58)]), sort)
    for a in kol: ln(f, q([a[0], ((a[0][0] + a[1][0]) / 2, (a[0][1] + a[1][1]) / 2)]), ust, 18 * z)
    ex = egim * 1.35; el(f, *q([(ex, -204)])[0], 20 * z, 24 * z, _TEN); pg(f, q([(ex - 21, -204), (ex - 20, -224), (ex, -234), (ex + 20, -224), (ex + 21, -206), (ex + 13, -216), (ex - 13, -216)]), sac)
def _tribun(e, p, t, y0=1130, y1=1330):
    r = random.Random(t); k = _u(p, 1, 0, .25); pg(e, [(0, y0), (AW, y0), (AW, y1), (0, y1)], k)
    for y in range(int(y0) + 18, int(y1) - 6, 26): [(el(e, x, y, 8, 10, karis(rgb(r.choice(("#d9b48f", "#c98a2b", "#c8434a", "#efe3c6", "#35a3b0"))), rgb(k), .45))) for x in range(-6 + (y // 26 % 2) * 12, AW, 25)]
    for x in (110, 1130): rc(e, x - 6, 900, x + 6, y0, k); rc(e, x - 62, 866, x + 62, 912, k); [el(e, x + u, v, 9, 9, "#fff3c4") for u in (-44, -15, 15, 44) for v in (879, 899)]
def s_halter(p, t):
    """Podyumda halteri başının üstünde tutan kısa boylu halterci."""
    b, e, k = _orta(p, t, 1320); _tribun(e, p, t, 1140, 1330); c, f, kc = _yer(p, t); rc(f, 330, 1368, 910, YER + 8, "#8a5a34"); rc(f, 318, 1358, 922, 1372, "#c98a2b"); el(f, 620, 1186, 250, 170, karis(rgb(p[1]), rgb(p[6]), .3)) if False else None
    ln(f, [(330, 1090), (910, 1090)], "#cfd6dc", 11); [rc(f, x - w / 2, 1090 - h, x + w / 2, 1090 + h, cc) for x, w, h, cc in ((372, 26, 86, "#c8202f"), (404, 22, 78, "#2f5f9a"), (430, 16, 50, "#ffc247"), (868, 26, 86, "#c8202f"), (836, 22, 78, "#2f5f9a"), (810, 16, 50, "#ffc247"))]
    _spor(f, 620, 1356, 1.18, "#c8202f", "#c8202f", (((-22, -166), (-58, -196), (-78, -224)), ((22, -166), (58, -196), (78, -224))), (((-12, -64), (-34, -34), (-36, -4)), ((12, -64), (34, -34), (36, -4)))); rc(f, 590, 1236, 650, 1250, "#3a2a20"); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_halterbos(p, t):
    """Yerde bekleyen halter ve karşısında duran çocuk."""
    b, e, k = _oda(p, t); [rc(e, x, 1080, x + 120, 1240, karis(rgb(p[2]), rgb(p[6]), .35)) for x in (120, 980)]; [rc(e, x + 56, 1080, x + 64, 1240, k) for x in (120, 980)]; [(rc(e, 480, y, 760, y + 9, "#6b4024"), [el(e, x, y - 20, 20, 20, "#4a5560") for x in range(505, 750, 48)]) for y in (1150, 1230)]; c, f, kc = _yer(p, t); ln(f, [(460, 1330), (1080, 1330)], "#cfd6dc", 11); [rc(f, x - w / 2, 1330 - h, x + w / 2, 1330 + h, cc) for x, w, h, cc in ((520, 26, 72, "#c8202f"), (552, 20, 60, "#2f5f9a"), (1020, 26, 72, "#c8202f"), (988, 20, 60, "#2f5f9a"))]; _spor(f, 320, YER, .84, "#ffc247", "#22304a", (((-22, -166), (-34, -130), (-30, -100)), ((22, -166), (36, -132), (34, -102))), (((-12, -64), (-13, -34), (-13, -6)), ((12, -64), (13, -34), (13, -6)))); return [Katman(bitir(b), 5), Katman(bitir(c), 12)]
def _mac(p, t, ust, sort, delik=0):
    b, e, k = _orta(p, t, 1330); _tribun(e, p, t, 1120, 1330); c, f = tuval(); ci = karis(rgb("#3f8a4a"), rgb(_k(p, 2)), .25); rc(f, 0, 1326, AW, H, ci); [rc(f, x, 1326, x + 124, H, karis(rgb(ci), rgb("#ffffff"), .05)) for x in range(0, AW, 248)]; ln(f, [(0, 1352), (AW, 1352)], "#e9efe4", 5); ln(f, [(700, 1352), (560, 1500), (AW, 1500)], "#e9efe4", 6)
    [ln(f, [(x, 1130), (x + 30, 1352)], "#dfe6ea", 2) for x in range(860, 1190, 22)]; [ln(f, [(850, y), (1200, y)], "#dfe6ea", 2) for y in range(1140, 1352, 20)]; ln(f, [(850, 1358), (850, 1126), (1200, 1126), (1200, 1358)], "#ffffff", 12)
    if delik: pg(f, [(960, 1190), (1000, 1172), (1044, 1184), (1060, 1222), (1040, 1258), (996, 1264), (962, 1240)], _u(p, 1, 0, .25)); [ln(f, [(1010 + 46 * math.cos(a), 1218 + 42 * math.sin(a)), (1010 + 66 * math.cos(a + .2), 1218 + 60 * math.sin(a + .2))], "#dfe6ea", 3) for a in (0, .8, 1.7, 2.6, 3.5, 4.4, 5.3)]
    _spor(f, 420, 1452, 1.32, ust, sort, (((-22, -166), (-62, -140), (-84, -160)), ((22, -166), (58, -136), (82, -112))), (((-8, -64), (-16, -34), (-30, -4)), ((10, -64), (56, -58), (96, -66))), egim=-8); rc(f, 396, 1238, 440, 1250, sort) if ust != sort else None
    _spor(f, 780, 1392, .95, "#3a4450", "#22262e", (((-22, -166), (-52, -190), (-70, -214)), ((22, -166), (54, -186), (76, -204))), (((-12, -64), (-26, -36), (-30, -4)), ((12, -64), (26, -36), (32, -4))))
    g, h = tuval(); bx, by = (1130, 1090) if delik else (690, 1240); el(h, bx, by, 24, 24, "#f6f1e6"); pg(h, [(bx - 8, by - 6), (bx, by - 12), (bx + 8, by - 6), (bx + 5, by + 5), (bx - 5, by + 5)], "#2a1a16"); [el(h, bx + 17 * math.cos(a), by + 17 * math.sin(a), 5, 5, "#2a1a16") for a in (.3, 1.6, 2.8, 4.1, 5.4)]; [ln(h, [(bx - 34 - 14 * i, by + 10 + 12 * i), (bx - 60 - 14 * i, by + 20 + 12 * i)], "#f6f1e6", 4) for i in range(3)]; return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 5), Katman(bitir(c), 12), Katman(bitir(g), 24, 4)]
def s_maclacivert(p, t): return _mac(p, t, "#ffc247", "#1f2f5a")
def s_mackirmizi(p, t): return _mac(p, t, "#c8202f", "#ffc247")
def s_agdelen(p, t): return _mac(p, t, "#c8202f", "#ffc247", 1)
def s_macmilli(p, t): return _mac(p, t, "#d81f2a", "#f6f1e6")
def s_mahalletop(p, t):
    """Sokakta top oynayan çocuklar."""
    b, e, k = _orta(p, t, 1320); r = random.Random(t); x = -10
    while x < AW: w = r.randint(140, 200); h = r.randint(190, 270); m = _u(p, 1, 0, .25); rc(e, x, 1402 - h, x + w, 1402, m); pg(e, [(x - 8, 1404 - h), (x + w / 2, 1360 - h), (x + w + 8, 1404 - h)], karis(rgb("#a3392d"), rgb(k), .5)); [rc(e, x + 24 + 50 * i, 1430 - h, x + 48 + 50 * i, 1470 - h, p[6]) for i in range(int((w - 30) // 50))]; rc(e, x + w / 2 - 16, 1340, x + w / 2 + 16, 1402, k); x += w + 4
    ln(e, [(200, 1150), (620, 1184), (1040, 1146)], "#e9dcc0", 3); [pg(e, [(x, y), (x + 46, y + 3), (x + 42, y + 52), (x + 4, y + 50)], cc) for x, y, cc in ((330, 1162, "#efe3c6"), (450, 1172, "#c8434a"), (720, 1176, "#35a3b0"), (850, 1164, "#efe3c6"))]; c, f, kc = _yer(p, t); kos = lambda s: ((((-22 * s, -166), (-52 * s, -140), (-40 * s, -112)), ((22 * s, -166), (54 * s, -150), (70 * s, -176))), (((-8 * s, -64), (-38 * s, -40), (-62 * s, -22)), ((10 * s, -64), (34 * s, -40), (30 * s, -4))))
    for x, s, cc in ((260, 1, "#c8202f"), (470, 1, "#35a3b0"), (930, -1, "#ffc247"), (1090, -1, "#3a8457")): _spor(f, x, YER + 4, .86, cc, "#22304a", *kos(s), sac=r.choice(("#2a1a16", "#6b4024")))
    g, h = tuval(); el(h, 690, 1366, 20, 20, "#f6f1e6"); [el(h, 690 + 12 * math.cos(a), 1366 + 12 * math.sin(a), 4, 4, "#2a1a16") for a in (0, 1.3, 2.5, 3.8, 5)]; return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13), Katman(bitir(g), 20, 2)]
def _guresci(f, x, Y, z, s, mayo, ten=_TEN, kispet=0):
    q = lambda a: [(x + z * s * u, Y + z * v) for u, v in a]; bk = mayo if kispet else ten
    for b in (((-14, -84), (-56, -46), (-60, -2)), ((14, -84), (44, -48), (30, -2))): ln(f, q(b), bk, 26 * z); X, V = q([b[-1]])[0]; el(f, X + 6 * s * z, V, 17 * z, 8 * z, ten if kispet else "#17141c")
    pg(f, q([(-30, -96), (24, -96), (70, -158), (34, -184), (-6, -164)]), ten); pg(f, q([(-32, -88), (24, -84), (34, -112), (-22, -118)]) if kispet else q([(-32, -84), (26, -82), (58, -136), (46, -160), (22, -150), (4, -160), (-20, -124)]), mayo); [ln(f, q(a), ten, 19 * z) for a in (((50, -164), (92, -160), (120, -176)), ((36, -146), (78, -128), (112, -132)))]; el(f, *q([(74, -192)])[0], 20 * z, 23 * z, ten); pg(f, q([(56, -196), (56, -212), (74, -220), (92, -210), (90, -202), (72, -206)]), "#2a1a16")
def s_minder(p, t):
    """Salonda minderde kapışan iki güreşçi."""
    b, e, k = _orta(p, t, 1330); _tribun(e, p, t, 1130, 1340); c, f, kc = _yer(p, t); el(f, 620, 1412, 480, 46, "#c98a2b"); el(f, 620, 1408, 400, 36, "#2f5f9a"); el(f, 620, 1406, 330, 28, "#c98a2b"); _guresci(f, 500, 1404, 1.18, 1, "#c8202f"); _guresci(f, 740, 1404, 1.18, -1, "#2f4f9a", "#d9b48f"); kisi(f, 1010, YER + 8, 1.12, "#efe9dc", "sac", "", None, -1); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_yagligures(p, t):
    """Er meydanında kispetli iki pehlivan, davul zurna ve çadırlar."""
    b, e, k = _orta(p, t, 1310); [cadir(e, x, 1316, .8, k, p[6]) for x in (110, 300, 940, 1130)]; [_kafa(e, x, 1300, .62, "fes" if x // 46 % 3 else "sarik", k) for x in range(20, AW, 46)]; c, f, kc = _yer(p, t); rc(f, 0, YER + 2, AW, YER + 16, karis(rgb("#4f8a4a"), rgb(kc), .35)); [ln(f, [(x, YER + 6), (x + 5, YER - 14)], karis(rgb("#4f8a4a"), rgb(kc), .3), 4) for x in range(8, AW, 26)]; _guresci(f, 500, 1404, 1.26, 1, "#1c1714", "#dcae82", 1); _guresci(f, 752, 1404, 1.26, -1, "#1c1714", "#cf9f74", 1); kisi(f, 120, YER + 8, 1.1, kc, "efe", "yer" if False else "", "#c8202f", 1); el(f, 172, 1290, 42, 42, "#c98a2b"); el(f, 172, 1290, 33, 33, "#efe3c6"); kisi(f, 1110, YER + 8, 1.1, kc, "kepi", "", "#a3262e", -1); pg(f, [(1082, 1222), (1030, 1246), (1024, 1276), (1086, 1234)], "#8a5a34"); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_sisgemi(p, t):
    """Sisli okyanusta yan yatan yolcu gemisi ve filikalar."""
    b, e = tuval(); k = _k(p, 1); g, h = tuval(); th = -.13; co, sn = math.cos(th), math.sin(th); q = lambda *a: [(640 + u * co - v * sn, 1290 + u * sn + v * co) for u, v in a]; c1 = _k(p, 2)
    pg(h, q((-360, -60), (390, -60), (340, 70), (-310, 70)), c1); pg(h, q((-260, -120), (250, -120), (270, -60), (-290, -60)), "#d9cbaa"); [pg(h, q((u, -108), (u + 24, -108), (u + 24, -84), (u, -84)), p[6]) for u in range(-240, 240, 46)]; [pg(h, q((u, -230), (u + 54, -230), (u + 58, -118), (u - 4, -118)), "#a3392d") for u in (-120, 60)]; [pg(h, q((u, -230), (u + 54, -230), (u + 54, -206), (u, -206)), c1) for u in (-120, 60)]; [ln(h, q((u, -60), (u, -270)), c1, 7) for u in (-220, 210)]; [el(h, *q((u, -20))[0], 8, 8, p[6]) for u in range(-300, 330, 54)]
    c, f = tuval(); su(f, 1330, rgb(_u(p, 1, 2)), rgb(p[2]), t)
    for x in (170, 1040): pg(f, [(x - 74, 1392), (x + 74, 1392), (x + 52, 1428), (x - 52, 1428)], "#8a5a34"); [(el(f, x + u, 1362, 11, 13, _TEN), pg(f, [(x + u - 16, 1394), (x + u - 11, 1374), (x + u + 11, 1374), (x + u + 16, 1394)], kc)) for u, kc in ((-38, "#22304a"), (0, "#7c2f2a"), (38, "#3a4450"))]
    s, m = tuval(); w = karis(rgb("#cfd6dc"), rgb(p[1]), .35); [el(m, x, y, a, 17, w) for x, y, a in ((180, 1180, 240), (980, 1110, 260), (640, 1350, 300), (1120, 1270, 200), (90, 1310, 170))]; return [Katman(bitir(_uzak(p, t, 1180)), 3), Katman(bitir(g), 8, 3), Katman(bitir(c), 14, 3), Katman(bitir(s), 34, 3)]
def s_okmeydani(p, t):
    """Okmeydanı: yayını geren kemankeş ve menzil taşları."""
    b, e, k = _orta(p, t, 1310); camii(e, 1010, 1304, .55, k, p[6], 2); c, f, kc = _yer(p, t); tas = karis(rgb("#d9d2c4"), rgb(kc), .12)
    for x, h, w in ((820, 150, 26), (960, 190, 30), (1110, 130, 24)): rc(f, x - w, YER - h + 24, x + w, YER + 8, tas); el(f, x, YER - h + 24, w, w, tas); [ln(f, [(x - w + 10, YER - h + 40 + 20 * i), (x + w - 10, YER - h + 40 + 20 * i)], "#8a8276", 4) for i in range(int((h - 50) // 20))]
    z = 1.35; X, Y = 400, YER + 6; q = lambda *a: [(X + z * u, Y + z * v) for u, v in a]; pg(f, q((-30, 0), (-34, -90), (-24, -176), (24, -176), (32, -90), (34, 0), (6, 0), (0, -60), (-6, 0)), "#2f5f7a"); rc(f, *q((-30, -108))[0], *q((31, -92))[0], "#c8202f"); el(f, *q((4, -202))[0], 27, 32, "#e2bf9c"); el(f, *q((2, -224))[0], 38, 21, "#f3ede0"); el(f, *q((2, -240))[0], 17, 14, "#c8202f"); ln(f, q((18, -164), (62, -190), (100, -214)), "#2f5f7a", 21); ln(f, q((-18, -164), (-46, -168), (-16, -190)), "#2f5f7a", 20); [el(f, *q(a)[0], 11, 11, "#e2bf9c") for a in ((102, -215), (-14, -192))]
    yay = [(102 + 62 * math.sin(a) * -.12 - 46 * abs(math.sin(a)) ** 1.7, -215 + 118 * math.sin(a)) for a in [i * math.pi / 16 - math.pi / 2 for i in range(17)]]; yay = [(u * .86 - v * .5 + 102 * .14 + -215 * .5, u * .5 + v * .86 - 102 * .5 + -215 * .14) for u, v in yay]; ln(f, q(*yay), "#c98a2b", 11); ln(f, q(yay[0], (-14, -192), yay[-1]), "#f3ede0", 3); ln(f, q((-14, -192), (140, -240)), "#e9d9b0", 5); pg(f, q((140, -240), (124, -243), (128, -230)), "#cfd6dc")
    g, h = tuval(); [(ln(h, [(x, y), (x + 74, y - 16)], "#f3ede0", 5), pg(h, [(x + 74, y - 16), (x + 60, y - 21), (x + 62, y - 6)], "#cfd6dc")) for x, y in ((720, 1010),)]; return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13), Katman(bitir(g), 60, 4)]
def s_fasil(p, t):
    """Sarayda fasıl: ney, tanbur, kudüm ve hanende."""
    b, e, k = _oda(p, t); [kemer(e, x, 1070, 1300, 80, karis(rgb(p[0]), rgb(p[1]), .5)) for x in (200, 620, 1040)]; [(ln(e, [(x, 1036), (x, 1100)], "#c9a15a", 4), el(e, x, 1130, 48, 48, karis(rgb(k), rgb(p[6]), .35)), pg(e, [(x - 16, 1112), (x + 16, 1112), (x + 10, 1150), (x - 10, 1150)], p[6])) for x in (410, 830)]; c, f, kc = _yer(p, t); rc(f, 120, 1346, 1120, YER + 8, "#7c1f27"); rc(f, 120, 1340, 1120, 1352, "#e0b040"); z = 1.12
    for i, (x, cc) in enumerate(((250, "#2f7f88"), (490, "#a3262e"), (740, "#c98a2b"), (980, "#3a5a8a"))):
        q = lambda *a: [(x + z * u, 1346 + z * v) for u, v in a]; pg(f, q((-68, 0), (-48, -32), (-25, -50), (-27, -110), (-12, -122), (14, -122), (27, -110), (25, -50), (50, -32), (70, 0)), cc); el(f, *q((2, -142))[0], 19, 23, _TEN); el(f, *q((1, -160))[0], 28, 15, "#f3ede0"); el(f, *q((1, -171))[0], 12, 10, "#c8202f")
        if i == 0: ln(f, q((12, -134), (66, -74)), "#e9c98a", 8); ln(f, q((20, -100), (36, -84), (42, -104)), cc, 16)
        elif i == 1: el(f, *q((-14, -58))[0], 31, 28, "#c98a2b"); el(f, *q((-14, -58))[0], 7, 7, "#4a2c18"); ln(f, q((8, -72), (112, -130)), "#8a5a34", 8); ln(f, q((24, -100), (52, -76), (74, -106)), cc, 15); ln(f, q((-24, -100), (-40, -66), (-16, -56)), cc, 15)
        elif i == 2: [(el(f, *q((u, -20))[0], 27, 22, "#8a5526"), el(f, *q((u, -34))[0], 27, 9, "#efe3c6")) for u in (-28, 30)]; [ln(f, q((s * 22, -102), (s * 46, -72), (s * 26, -40)), cc, 14) for s in (-1, 1)]
        else: pg(f, q((-44, -84), (0, -76), (0, -44), (-44, -52)), "#f6f1e6"); ln(f, q((-22, -100), (-38, -76), (-26, -62)), cc, 15); ln(f, q((24, -102), (58, -112), (74, -136)), cc, 15); el(f, *q((76, -140))[0], 8, 8, _TEN)
    return [Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_hamam(p, t):
    """Kubbeli hamam: göbek taşı, kurnalar, ışık huzmeleri."""
    b, e, k = _oda(p, t); m = karis(rgb("#cfc4ac"), rgb(k), .5); rc(e, 0, 1150, AW, 1402, m); kubbe(e, 620, 1156, 470, karis(rgb(m), rgb(k), .25)); r = random.Random(t); [el(e, 620 + 380 * u, 1130 - 210 * math.sqrt(1 - u * u) * v, 11, 11, p[6]) for u, v in ((-.6, .5), (-.35, .8), (-.1, .55), (.1, .9), (.35, .6), (.6, .75), (-.75, .3), (.8, .35), (0, .25), (.4, .25), (-.4, .3))]; [(kemer(e, x, 1220, 1402, 66, karis(rgb(m), rgb(k), .35)), rc(e, x - 40, 1340, x + 40, 1380, "#efe9dc"), rc(e, x - 5, 1296, x + 5, 1322, "#c9a15a")) for x in (120, 330, 910, 1120)]
    c, f, kc = _yer(p, t); pg(f, [(420, YER + 8), (460, 1340), (780, 1340), (820, YER + 8)], "#e4dcc8"); pg(f, [(440, 1340), (480, 1322), (760, 1322), (800, 1340)], "#f6f1e6"); kisi(f, 300, YER + 8, 1.1, kc, "sarik", "", "#c98a2b", 1); _spor(f, 940, YER + 2, .74, "#c8434a", "#f3ede0", (((-22, -166), (-34, -130), (-30, -100)), ((22, -166), (36, -132), (34, -102))), (((-12, -64), (-13, -34), (-13, -6)), ((12, -64), (13, -34), (13, -6)))); s, n = tuval(); [el(n, r.uniform(0, AW), r.uniform(1160, 1360), r.uniform(60, 120), 12, karis(rgb("#efe9dc"), rgb(p[1]), .55)) for _ in range(6)]; return [Katman(bitir(b), 5), Katman(bitir(s), 26, 5), Katman(bitir(c), 12)]
def s_cikarma(p, t):
    """Şafakta kıyıya yaklaşan çıkarma tekneleri, tepede siperdeki askerler."""
    b, e = tuval(); k = _k(p, 1); [(pg(e, [(x - 90 * z, 1200), (x + 96 * z, 1200), (x + 78 * z, 1224), (x - 76 * z, 1224)], k), rc(e, x - 34 * z, 1200 - 30 * z, x + 34 * z, 1202, k), [rc(e, x + u * z, 1200 - 74 * z, x + (u + 13) * z, 1172, k) for u in (-20, 8)], ln(e, [(x + 40 * z, 1200), (x + 40 * z, 1200 - 96 * z)], k, 4)) for x, z in ((760, 1), (980, .7), (1140, .9))]; su(e, 1220, rgb(_u(p, 1, 0)), rgb(p[2]), t); g, h = tuval(); c1 = _k(p, 2)
    for x, y, z in ((600, 1290, .7), (830, 1320, .85), (1080, 1300, .75)): pg(h, [(x - 100 * z, y), (x + 100 * z, y), (x + 78 * z, y + 34 * z), (x - 78 * z, y + 34 * z)], c1); [(el(h, x + u * z, y - 26 * z, 11 * z, 12 * z, "#cfae8a"), pg(h, [(x + (u - 17) * z, y - 28 * z), (x + (u + 17) * z, y - 28 * z), (x + (u + 9) * z, y - 42 * z), (x + (u - 9) * z, y - 42 * z)], "#6b6a4a"), pg(h, [(x + (u - 15) * z, y + 2), (x + (u - 10) * z, y - 16 * z), (x + (u + 10) * z, y - 16 * z), (x + (u + 15) * z, y + 2)], "#4a4a36")) for u in (-62, -31, 0, 31, 62)]
    c, f = tuval(); tp = karis(rgb("#8a6a44"), rgb(c1), .45); pg(f, [(0, H), (0, 1190), (150, 1196), (330, 1250), (470, 1360), (620, 1420), (1240, 1440), (1240, H)], tp); [el(f, x, y, 34, 15, "#b89a66") for x, y in ((40, 1190), (100, 1192), (160, 1200), (220, 1216), (280, 1236))]
    for x, y in ((50, 1300), (130, 1306), (215, 1330)): kisi(f, x, y + 30, .92, c1, "sac", "", None, 1); pg(f, [(x - 20, y - 146), (x - 16, y - 176), (x + 16, y - 176), (x + 20, y - 146)], "#6b5a44"); ln(f, [(x - 6, y - 92), (x + 82, y - 104)], "#3a2a20", 7)
    return [Katman(bitir(_uzak(p, t, 1180)), 3), Katman(bitir(b), 6), Katman(bitir(g), 16, 3), Katman(bitir(c), 11)]
def s_siper(p, t):
    """Karşılıklı iki siper: birkaç adım arayla bekleyen askerler."""
    b, e, k = _orta(p, t, 1290); r = random.Random(t); [ln(e, [(x, 1300), (x + r.randint(-14, 14), 1220 - r.randint(0, 60))], k, 7) for x in range(60, AW, 150)]; g, h = tuval(); c1 = _k(p, 2)
    for x, cc, bs, s in ((110, "#5c5236", 0, 1), (230, "#5c5236", 0, 1), (350, "#5c5236", 0, 1), (890, "#6b6a4a", 1, -1), (1010, "#6b6a4a", 1, -1), (1130, "#6b6a4a", 1, -1)):
        pg(h, [(x - 30, 1420), (x - 26, 1316), (x + 26, 1316), (x + 30, 1420)], cc); el(h, x, 1290, 21, 25, "#d9b48f"); pg(h, [(x - 34, 1280), (x + 34, 1280), (x + 18, 1254), (x - 18, 1254)] if bs else [(x - 22, 1282), (x - 18, 1246), (x + 18, 1246), (x + 22, 1282)], "#8a7a4a" if bs else "#6b5a44"); ln(h, [(x - 10 * s, 1336), (x + 96 * s, 1306)], "#3a2a20", 9)
    c, f = tuval(); tp = karis(rgb("#8a6a44"), rgb(c1), .5); pg(f, [(0, H), (0, 1344), (440, 1336), (480, 1300), (760, 1300), (800, 1336), (1240, 1344), (1240, H)], tp); [el(f, x, 1340, 36, 16, "#b89a66") for x in list(range(30, 440, 62)) + list(range(830, 1240, 62))]; [(ln(f, [(x, 1304), (x, 1250)], "#6b4024", 6)) for x in (500, 560, 620, 680, 740)]; [ln(f, [(500 + 6 * i, y + 5 * math.sin(i * 1.1)) for i in range(41)], "#9aa3ab", 3) for y in (1262, 1284)]; [el(f, x, 1296, 8, 8, "#c8202f") for x in (530, 594, 650, 712)]; return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(g), 11), Katman(bitir(c), 14)]
def s_dicle(p, t):
    """Dicle kıvrımında kuşatılmış kasaba, hurmalıklar ve çevresinde siperler."""
    b, e, k = _orta(p, t, 1260); rc(e, 0, 1256, AW, 1420, _u(p, 1, 2, .4)); sr = karis(rgb("#3f8fb0"), rgb(p[1]), .3); pg(e, [(0, 1300), (260, 1290), (420, 1340), (620, 1390), (840, 1340), (980, 1288), (1240, 1296), (1240, 1336), (1010, 1330), (860, 1392), (620, 1430), (380, 1392), (240, 1332), (0, 1344)], sr); m = karis(rgb("#cfae7a"), rgb(k), .4); [(rc(e, x, 1330 - h, x + 62, 1336, m), rc(e, x + 20, 1350 - h, x + 40, 1374 - h, p[6])) for x, h in ((450, 90), (516, 130), (582, 100), (648, 140), (714, 96))]; minare(e, 800, 1336, 180, m); [(rc(e, x - 5, 1180, x + 5, 1300, k), [pg(e, [(x, 1182), (x + s * a, 1182 + d), (x + s * a * 1.2, 1196 + d * 2), (x + s * 12, 1194)], k) for s in (-1, 1) for a, d in ((46, -16), (54, 14))]) for x in (90, 200, 1060, 1170)]; c, f, kc = _yer(p, t); [_fesli(f, x, YER + 10, 1.02, kc, y) for x, y in ((110, 1), (220, 1), (330, 1), (910, -1), (1020, -1), (1130, -1))]; return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_medine(p, t):
    """Yeşil kubbeli mescit, minareler ve nöbetteki askerler."""
    b, e, k = _orta(p, t, 1310); m = karis(rgb("#d9c29a"), rgb(k), .4); rc(e, 250, 1200, 990, 1402, m); [rc(e, x, 1184, x + 26, 1204, m) for x in range(250, 980, 48)]; [kemer(e, x, 1250, 1402, 34, _k(p, 2)) for x in range(310, 960, 104)]; [minare(e, x, 1310, 370, m) for x in (260, 980)]; ye = karis(rgb("#2f8a5a"), rgb(k), .12); rc(e, 550, 1160, 690, 1204, m); kubbe(e, 620, 1166, 78, ye); ln(e, [(620, 1096), (620, 1062)], "#e0b040", 6); c, f, kc = _yer(p, t); [(rc(f, x - 6, 1190, x + 6, YER + 6, "#6b4024"), [pg(f, [(x, 1192), (x + s * a, 1190 + d), (x + s * a * 1.25, 1212 + d * 2), (x + s * 14, 1208)], "#3f7a4a") for s in (-1, 1) for a, d in ((56, -20), (66, 14))]) for x in (90, 1150)]; [_fesli(f, x, YER + 8, 1.06, kc, y) for x, y in ((220, 1), (400, 1), (840, -1), (1020, -1))]; return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_bandirma(p, t):
    """Dalgalı denizde yol alan eski vapur."""
    c1 = _k(p, 2); g, h = tuval(); th = -.05; q = lambda *a: [(620 + u * math.cos(th) - v * math.sin(th), 1290 + u * math.sin(th) + v * math.cos(th)) for u, v in a]; pg(h, q((-300, -40), (330, -56), (270, 76), (-250, 76)), "#22262e"); pg(h, q((-296, -26), (322, -40), (318, -28), (-292, -14)), "#a3392d"); pg(h, q((-180, -110), (120, -110), (120, -46), (-180, -46)), "#d9cbaa"); [pg(h, q((u, -96), (u + 26, -96), (u + 26, -70), (u, -70)), p[6]) for u in range(-164, 110, 46)]; pg(h, q((-60, -220), (0, -220), (4, -108), (-64, -108)), "#22262e"); pg(h, q((-60, -196), (0, -196), (1, -174), (-61, -174)), "#c98a2b"); [ln(h, q((u, -46), (u, -250)), "#22262e", 8) for u in (-230, 210)]; [ln(h, q((-230, -250), (-30, -222)), "#22262e", 3), ln(h, q((210, -250), (-30, -222)), "#22262e", 3)]; bayrak(h, *q((-300, -120))[0], 62, 0); ln(h, q((-300, -120), (-300, -40)), "#e9dcc0", 5)
    def dalga(y, c, a, f0):
        w, d = tuval(); pg(d, [(0, H)] + [(x, y - a * abs(math.sin(x / 92 + f0)) ** 1.6) for x in range(0, AW + 20, 14)] + [(AW, H)], c); return w
    return [Katman(bitir(_uzak(p, t, 1180)), 3), Katman(bitir(dalga(1290, _u(p, 1, 0), 46, .4)), 12, 5), Katman(duman(596, 1060, 26, karis(rgb(c1), rgb(p[1]), .4), t), 18), Katman(bitir(g), 16, 6), Katman(bitir(dalga(1366, _u(p, 1, 2, .5), 54, 1.5)), 24, 7), Katman(bitir(dalga(1440, c1, 48, 2.6)), 34, 5)]
def s_genclik(p, t):
    """19 Mayıs: bayraklarla kosan gençler."""
    b, e, k = _orta(p, t, 1330); _tribun(e, p, t, 1170, 1340); c, f, kc = _yer(p, t); K = lambda s: ((((-22 * s, -166), (-50 * s, -138), (-34 * s, -112)), ((22 * s, -166), (46 * s, -190), (50 * s, -228))), (((-8 * s, -64), (-38 * s, -42), (-66 * s, -30)), ((10 * s, -64), (36 * s, -42), (34 * s, -4))))
    for i, x in enumerate((130, 330, 530, 730, 930, 1120)):
        cc = ("#c8202f", "#f6f1e6")[i % 2]; _spor(f, x, YER + 4 - 8 * (i % 2), 1.0, cc, "#22304a" if i % 2 else "#f6f1e6", *K(1), sac=("#2a1a16", "#6b4024", "#4a2c18")[i % 3]); i in (1, 4) and [el(f, x - 26, YER - 214, 9, 22, "#6b4024")]; Y = YER - 232 - 8 * (i % 2); ln(f, [(x + 50, Y + 20), (x + 50, Y - 84)], "#e9dcc0", 5); bayrak(f, x + 50, Y - 82, 78, 0)
    return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 16, 2)]
def s_jet(p, t):
    """Gün batımında alçalan yolcu uçağı ve havaalanı."""
    b, e, k = _orta(p, t, 1330); rc(e, 60, 1270, 620, 1402, k); [rc(e, x, 1296, x + 34, 1330, p[6]) for x in range(84, 600, 58)]; rc(e, 700, 1140, 740, 1402, k); pg(e, [(672, 1140), (768, 1140), (752, 1092), (688, 1092)], k); rc(e, 690, 1106, 750, 1126, p[6]); c, f, kc = _yer(p, t); [rc(f, x, YER + 34, x + 90, YER + 42, "#efe3c6") for x in range(20, AW, 170)]; [el(f, x, YER, 7, 7, "#ffd76a") for x in range(40, AW, 110)]
    g, h = tuval(); th = .09; q = lambda *a: [(640 + u * math.cos(th) - v * math.sin(th), 1000 + u * math.sin(th) + v * math.cos(th)) for u, v in a]; gv = karis(rgb("#e9e4d8"), rgb(p[1]), .12); pg(h, q((-300, -20), (-346, -120), (-296, -120), (-230, -28)), "#c8202f"); pg(h, q((-300, -26), (210, -34), (268, -18), (292, 6), (262, 24), (200, 32), (-190, 30), (-310, -8)), gv); pg(h, q((230, -26), (262, -16), (270, -4), (226, -6)), "#22304a"); [el(h, *q((u, -8))[0], 6, 7, "#22304a") for u in range(-200, 210, 27)]; pg(h, q((40, 10), (-60, 10), (-170, 112), (-130, 112)), karis(rgb(gv), rgb("#22304a"), .35)); pg(h, q((-262, -10), (-300, -10), (-350, 28), (-326, 28)), karis(rgb(gv), rgb("#22304a"), .35)); pg(h, q((-60, 44), (10, 40), (16, 66), (-54, 68)), "#3a4450"); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13), Katman(bitir(g), 40, 5)]
def s_salongures(p, t):
    """19. yüzyıl sonu salonunda kispetli iki pehlivan, perdeler ve gaz lambaları."""
    b, e, k = _oda(p, t); pr = karis(rgb("#8a1f2a"), rgb(k), .25); [pg(e, [(x, 1010), (x + 62, 1010), (x + 50 , 1402), (x + 12, 1402)], pr if i % 2 else karis(rgb(pr), rgb("#000000"), .2)) for i, x in enumerate(range(-10, AW, 56))]; pg(e, [(0, 1000), (AW, 1000)] + [(x, 1050 + 24 * abs(math.sin(x / 78))) for x in range(AW, -1, -13)], "#c98a2b"); c, f, kc = _yer(p, t); rc(f, 60, 1366, 1180, YER + 10, "#8a5a34"); rc(f, 50, 1358, 1190, 1372, "#c98a2b"); [(rc(f, x - 5, 1330, x + 5, 1360, kc), el(f, x, 1320, 13, 17, "#ffe7a0")) for x in range(110, 1160, 114) if not 380 < x < 870]
    _guresci(f, 496, 1362, 1.24, 1, "#1c1714", "#dcae82", 1); _guresci(f, 746, 1362, 1.24, -1, "#3a4450", "#d9b48f", 1); g, h = tuval(); [(el(h, x, 1466, 25, 30, kc), rc(h, x - 38, 1444, x + 38, 1452, kc), rc(h, x - 24, 1402, x + 24, 1448, kc), pg(h, [(x - 54, 1560), (x - 36, 1498), (x + 36, 1498), (x + 54, 1560)], kc)) for x in range(50, AW, 126)]; return [Katman(bitir(b), 5), Katman(bitir(c), 12), Katman(bitir(g), 24, 2)]
def s_adaiskele(p, t):
    """Ada iskelesi: tepede çamlar, köşkler, kıyıda balıkçı kayıkları."""
    b, e = tuval(); k = _k(p, 1); pg(e, [(0, 1320), (0, 1240)] + [(x, 1240 - 130 * math.sin(math.pi * x / 1000) ** 1.2) for x in range(0, 1001, 40)] + [(1080, 1262), (1130, 1320)], k); r = random.Random(t); [(rc(e, x - 3, y - 26, x + 3, y, k), el(e, x, y - 38, 24, 17, karis(rgb("#3a7a4a"), rgb(k), .55))) for x in range(120, 900, 62) for y in [1240 - 130 * math.sin(math.pi * x / 1000) ** 1.2 + 8]]
    for x, y, m in ((180, 1300, "#efe3c6"), (330, 1290, "#c98a2b"), (490, 1284, "#e9d9c0"), (650, 1290, "#a3392d"), (810, 1300, "#efe3c6")): m = karis(rgb(m), rgb(k), .35); rc(e, x, y - 84, x + 94, y + 22, m); pg(e, [(x - 8, y - 84), (x + 47, y - 122), (x + 102, y - 84)], karis(rgb("#7c2f2a"), rgb(k), .3)); [rc(e, x + u, y - v, x + u + 16, y - v + 22, p[6]) for u in (14, 39, 64) for v in (70, 32)]
    c, f = tuval(); su(f, 1318, rgb(_u(p, 1, 2)), rgb(p[2]), t); kc = _k(p, 2); rc(f, 880, 1304, AW, 1318, "#8a5a34"); [rc(f, x, 1318, x + 10, 1362, "#6b4024") for x in range(900, AW, 70)]; g, h = tuval()
    for x, y, z, cc in ((280, 1400, 1.1, "#2f7f88"), (640, 1440, 1.25, "#a3392d")): pg(h, [(x - 110 * z, y - 12), (x + 116 * z, y - 18), (x + 76 * z, y + 34 * z), (x - 80 * z, y + 34 * z)], cc); ln(h, [(x - 104 * z, y - 6), (x + 110 * z, y - 11)], "#efe3c6", 6); el(h, x - 10, y - 76 * z, 15 * z, 18 * z, _TEN); pg(h, [(x - 10 - 21 * z, y - 82 * z), (x - 10 + 23 * z, y - 82 * z), (x - 10 + 13 * z, y - 98 * z), (x - 10 - 15 * z, y - 98 * z)], "#22304a"); pg(h, [(x - 10 - 26 * z, y - 6), (x - 10 - 18 * z, y - 58 * z), (x - 10 + 18 * z, y - 58 * z), (x - 10 + 26 * z, y - 6)], "#efe3c6"); ln(h, [(x + 6, y - 40 * z), (x + 70 * z, y - 30 * z), (x + 128 * z, y + 30 * z)], "#8a5a34", 7)
    return [Katman(bitir(_uzak(p, t, 1180)), 3), Katman(bitir(b), 6), Katman(bitir(c), 12), Katman(bitir(g), 20, 5)]
SPOR2 = 1                                                                    # Sanatçılar, Osmanlı 35-39
def _oturan(f, x, Y, z, cc, sac="#2a1a16", bas="sac", pan="#22262e"):
    """Sandalyede oturan figür; elleri çağıran çizer."""
    q = lambda *a: [(x + z * u, Y + z * v) for u, v in a]; rc(f, *q((-34, -78))[0], *q((34, -68))[0], "#6b4024"); [rc(f, *q((u, -70))[0], *q((u + 7, 0))[0], "#6b4024") for u in (-34, 27)]; [ln(f, q((s * 14, -78), (s * 26, -72), (s * 24, -4)), pan, 21 * z) for s in (-1, 1)]; [el(f, *q((s * 28, -3))[0], 15 * z, 7 * z, "#17141c") for s in (-1, 1)]; pg(f, q((-28, -170), (28, -170), (30, -76), (-30, -76)), cc); el(f, *q((0, -198))[0], 20 * z, 24 * z, _TEN)
    if bas == "sac": pg(f, q((-21, -198), (-20, -218), (0, -228), (20, -218), (21, -200), (13, -210), (-13, -210)), sac)
    elif bas == "takke": pg(f, q((-21, -204), (-18, -224), (0, -230), (18, -224), (21, -204)), "#f3ede0")
    return q
def s_kaplumbaga(p, t):
    """Taş avluda dolaşan kaplumbağalar ve onları izleyen adam."""
    b, e, k = _oda(p, t); ci = karis(rgb("#2f7f88"), rgb(k), .3); rc(e, 0, 1090, AW, 1402, karis(rgb("#cfc4ac"), rgb(k), .62)); [(pg(e, [(x, 1290), (x + 31, 1259), (x + 62, 1290), (x + 31, 1321)], ci), el(e, x + 31, 1290, 9, 9, "#c98a2b")) for x in range(0, AW, 62)]; kemer(e, 940, 1110, 1402, 100, p[6]); [ln(e, [(x, 1130), (x, 1402)], karis(rgb("#6b4024"), rgb(k), .3), 7) for x in (890, 940, 990)]; [ln(e, [(842, y), (1038, y)], karis(rgb("#6b4024"), rgb(k), .3), 7) for y in (1200, 1300)]
    c, f, kc = _yer(p, t); kisi(f, 250, YER + 8, 1.28, "#a3262e", "sarik", "", "#c98a2b", 1)
    for x, y, z in ((470, 1384, 1), (640, 1404, 1.15), (800, 1386, .9), (980, 1406, 1.05), (1120, 1388, .8)): [el(f, x + u * z, y - 5 * z, 11 * z, 8 * z, "#7a8a4a") for u in (-34, 34)]; el(f, x + 62 * z, y - 26 * z, 15 * z, 11 * z, "#7a8a4a"); el(f, x + 66 * z, y - 28 * z, 2.5, 2.5, "#17141c"); d = [(x + 50 * z * math.cos(a), y - 8 * z - 40 * z * math.sin(a)) for a in [i * math.pi / 14 for i in range(15)]]; pg(f, d, "#8a5a34"); [pg(f, [(x + (u - 10) * z, y - 14 * z), (x + (u + 10) * z, y - 14 * z), (x + (u + 7) * z, y - 32 * z), (x + (u - 7) * z, y - 32 * z)], "#c98a2b") for u in (-24, 0, 24)]
    return [Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_lahit(p, t):
    """Yeraltı mezar odasında bulunan mermer lahit ve kazıcılar."""
    b, e, k = _oda(p, t); tp = karis(rgb("#7a5a3a"), rgb(k), .55); rc(e, 0, 1000, AW, 1402, tp); pg(e, [(500, 1000), (740, 1000), (820, 1402), (420, 1402)], karis(rgb(p[6]), rgb(tp), .72)); r = random.Random(t); [el(e, r.uniform(0, AW), r.uniform(1010, 1380), r.uniform(10, 26), r.uniform(6, 14), karis(rgb(tp), rgb("#000000"), .2)) for _ in range(26)]; ln(e, [(620, 1000), (620, 1130)], "#e9d9b0", 5)
    c, f, kc = _yer(p, t); m = "#e4dcc8"; g2 = "#b8ab8f"; rc(f, 370, 1372, 870, YER + 8, g2); rc(f, 392, 1226, 848, 1372, m); rc(f, 374, 1206, 866, 1230, g2); pg(f, [(380, 1206), (620, 1138), (860, 1206)], m); [el(f, x, y, 13, 13, g2) for x, y in ((384, 1200), (856, 1200), (620, 1138))]
    for x in range(424, 840, 58): el(f, x, 1268, 10, 12, g2); pg(f, [(x - 14, 1346), (x - 9, 1282), (x + 9, 1282), (x + 14, 1346)], g2); ln(f, [(x, 1290), (x + 24, 1272)], g2, 7)
    kisi(f, 250, YER + 8, 1.15, "#22304a", "kepi", "", "#a3262e", 1); el(f, 306, 1290, 15, 19, "#ffd76a"); rc(f, 300, 1264, 312, 1274, "#6b4024"); kisi(f, 990, YER + 8, 1.05, "#c9b48a", "kepi", "", "#a3262e", -1); ln(f, [(1040, 1250), (1100, YER + 4)], "#6b4024", 9); pg(f, [(1084, YER + 6), (1118, YER + 6), (1112, YER - 34), (1086, YER - 28)], "#9aa3ab"); return [Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_fotografci(p, t):
    """Köprüde makinesiyle İstanbul'u çeken fotoğrafçı."""
    b, e, k = _orta(p, t, 1290); camii(e, 330, 1286, .8, k, p[6], 4); camii(e, 880, 1290, .6, k, p[6], 2); su(e, 1290, rgb(_u(p, 1, 0)), rgb(p[2]), t); g, h = tuval(); kc = _k(p, 2); pg(h, [(640, 1300), (980, 1300), (940, 1346), (680, 1346)], "#f1e9d6"); rc(h, 720, 1262, 900, 1302, "#d9cbaa"); [rc(h, x, 1272, x + 22, 1290, "#22304a") for x in range(734, 890, 36)]; rc(h, 790, 1210, 830, 1264, "#22262e"); rc(h, 790, 1224, 830, 1240, "#c98a2b"); [ln(h, [(x - 20, y - 9), (x, y), (x + 20, y - 9)], "#f6f1e6", 5) for x, y in ((560, 1130), (640, 1086), (1010, 1120), (740, 1150))]
    c, f, kc = _yer(p, t); rc(f, 0, 1352, AW, 1362, kc); [rc(f, x, 1352, x + 8, YER + 6, kc) for x in range(14, AW, 44)]; z = 1.32; X, Y = 300, YER + 6; q = lambda *a: [(X + z * u, Y + z * v) for u, v in a]; pg(f, q((-26, 0), (-30, -96), (30, -96), (28, 0), (6, 0), (0, -76), (-4, 0)), "#22262e"); pg(f, q((-30, -176), (30, -176), (36, -70), (-34, -70)), "#8a6a44"); el(f, *q((4, -202))[0], 27, 32, _TEN); pg(f, q((-20, -196), (-20, -222), (2, -232), (24, -220), (22, -212), (-6, -210), (-10, -190)), "#d9d2c4"); [ln(f, q((s * 24, -164), (s * 24 + 26, -140), (44, -190)), "#8a6a44", 19) for s in (-1, 1)]; rc(f, *q((26, -216))[0], *q((58, -190))[0], "#17141c"); rc(f, *q((58, -211))[0], *q((74, -195))[0], "#4a5560"); el(f, *q((74, -203))[0], 5, 11, p[6]); return [Katman(bitir(_uzak(p, t, 1200)), 3), Katman(bitir(b), 6), Katman(bitir(g), 14, 3), Katman(bitir(c), 12)]
def s_karanlikoda(p, t):
    """Kırmızı ışıklı karanlık odada ipe asılmış siyah beyaz baskılar."""
    b, e, k = _oda(p, t); el(e, 620, 1080, 200, 120, karis(rgb("#c8202f"), rgb(p[1]), .55)); ln(e, [(620, 1000), (620, 1050)], k, 5); el(e, 620, 1072, 24, 28, "#ff5a4a"); ln(e, [(0, 1140), (620, 1166), (AW, 1140)], "#d9d2c4", 4)
    for i, x in enumerate(range(60, 1150, 184)): y = 1144 + 22 * (1 - abs(x + 66 - 620) / 620); rc(e, x, y, x + 132, y + 128, "#f1ece2"); rc(e, x + 9, y + 9, x + 123, y + 119, "#8a8a8a"); rc(e, x + 9, y + 80, x + 123, y + 119, "#4a4a4a"); rc(e, x + 60, y - 10, x + 72, y + 10, "#8a5a34"); ((kubbe(e, x + 66, y + 82, 26, "#2a2a2a"), rc(e, x + 28, y + 40, x + 33, y + 84, "#2a2a2a"), rc(e, x + 99, y + 40, x + 104, y + 84, "#2a2a2a")) if i % 3 == 0 else (pg(e, [(x + 26, y + 90), (x + 106, y + 90), (x + 92, y + 106), (x + 40, y + 106)], "#1c1c1c"), pg(e, [(x + 66, y + 30), (x + 66, y + 86), (x + 98, y + 86)], "#dcdcdc")) if i % 3 == 1 else (el(e, x + 66, y + 54, 16, 19, "#dcdcdc"), pg(e, [(x + 34, y + 119), (x + 44, y + 78), (x + 88, y + 78), (x + 98, y + 119)], "#1c1c1c")))
    c, f, kc = _yer(p, t); rc(f, 420, 1340, 1120, 1356, "#6b4024"); [rc(f, x, 1356, x + 16, YER + 8, "#4a2c18") for x in (440, 1084)]; [(rc(f, x, 1322, x + 150, 1342, "#4a5560"), rc(f, x + 12, 1318, x + 138, 1326, "#f1ece2")) for x in (500, 700, 900)]; kisi(f, 300, YER + 8, 1.2, "#4a3a34", "sac", "", None, 1); return [Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_tezene(p, t):
    """Bozkırda sandalyede bağlama çalan ozan."""
    b, e, k = _orta(p, t, 1310); r = random.Random(t); [(rc(e, x, 1318, x + w, 1402, _u(p, 1, 0)), rc(e, x + 18, 1346, x + 38, 1370, p[6])) for x, w in ((60, 120), (200, 90), (960, 110), (1090, 100))]; [ln(e, [(x, 1402), (x + r.randint(-14, 14), 1370 - r.randint(0, 24))], "#c98a2b", 4) for x in range(320, 940, 16)]; c, f, kc = _yer(p, t); q = _oturan(f, 620, YER + 8, 1.4, "#22304a"); pg(f, q((-9, -170), (9, -170), (0, -140)), "#f3ede0"); ln(f, q((16, -112), (150, -186)), "#8a5a34", 12); [ln(f, q((x, y - 9), (x + 6, y + 5)), "#c9a15a", 4) for x, y in ((112, -164), (126, -172), (140, -180))]; el(f, *q((-10, -100))[0], 62, 48, "#c98a2b"); el(f, *q((-10, -100))[0], 50, 38, "#e0a850"); el(f, *q((2, -106))[0], 8, 8, "#4a2c18"); ln(f, q((-30, -98), (150, -188)), "#f3ede0", 2); ln(f, q((26, -160), (56, -118), (92, -148)), "#22304a", 22); el(f, *q((94, -152))[0], 12, 12, _TEN); ln(f, q((-26, -160), (-52, -116), (-14, -104)), "#22304a", 22); el(f, *q((-10, -104))[0], 12, 12, _TEN); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_plak(p, t):
    """Pikapta dönen plak ve raflarda dizili kapaklar."""
    b, e, k = _oda(p, t); r = random.Random(t); [(rc(e, 90, y, 1150, y + 10, "#6b4024"), [rc(e, x, y - 74, x + 15, y, karis(rgb(r.choice(("#a3262e", "#2f7f88", "#c98a2b", "#efe3c6", "#3a5a8a"))), rgb(k), .3)) for x in range(104, 1130, 19)]) for y in (1130, 1230)]; c, f, kc = _yer(p, t); rc(f, 330, 1346, 910, YER + 8, "#6b4024"); rc(f, 316, 1330, 924, 1350, "#8a5a34"); el(f, 590, 1322, 236, 36, "#17141c"); [el(f, 590, 1321, a, a * .153, cc) for a, cc in ((200, "#2c2833"), (190, "#17141c"), (150, "#2c2833"), (142, "#17141c"), (74, "#c8202f"), (9, "#f3ede0"))]; rc(f, 850, 1262, 874, 1332, "#9aa3ab"); ln(f, [(862, 1268), (742, 1306)], "#cfd6dc", 9); g, h = tuval(); [(el(h, x, y, 15, 11, p[6]), ln(h, [(x + 13, y), (x + 13, y - 58)], p[6], 5), ln(h, [(x + 13, y - 58), (x + 36, y - 44)], p[6], 7)) for x, y in ((960, 1080), (1050, 1010), (300, 1040))]; return [Katman(bitir(b), 5), Katman(bitir(c), 12), Katman(bitir(g), 30, 6)]
def _tuvalci(p, t, fes):
    b, e, k = _oda(p, t); rc(e, 800, 1010, 1140, 1300, p[6]); [rc(e, x, 1010, x + 9, 1300, k) for x in (800, 966, 1131)]; [rc(e, 800, y, 1140, y + 9, k) for y in (1010, 1150, 1291)]; [(rc(e, x, y, x + w, y + h, "#8a5a34"), rc(e, x + 9, y + 9, x + w - 9, y + h - 9, cc)) for x, y, w, h, cc in ((60, 1060, 130, 110, "#2f7f88"), (60, 1200, 130, 100, "#c98a2b"))]
    c, f, kc = _yer(p, t); [ln(f, a, "#6b4024", 11) for a in (((520, 1060), (450, YER + 8)), ((640, 1060), (710, YER + 8)))]; rc(f, 440, 1090, 720, 1316, "#e9dcc0"); rc(f, 454, 1104, 706, 1302, "#7fb0b8"); rc(f, 454, 1240, 706, 1302, "#4f8a6a"); rc(f, 430, 1316, 730, 1328, "#6b4024")
    pg(f, [(556, 1290), (604, 1290), (612, 1228), (548, 1228)], "#a3392d"); [(el(f, x, y, 26, 20, "#f6f1e6"), el(f, x - 12, y + 3, 14, 17, "#e4dcc8"), el(f, x, y, 7, 7, "#ffc247")) for x, y in ((556, 1196), (606, 1180), (580, 1150))]; [el(f, x, y, 19, 9, "#2f6a4a") for x, y in ((526, 1216), (636, 1206), (580, 1222))]
    kisi(f, 300, YER + 8, 1.32, "#efe9dc" if not fes else "#22304a", "kepi" if fes else "sac", "", "#a3262e" if fes else None, 1); ln(f, [(326, 1206), (396, 1218), (446, 1190)], "#efe9dc" if not fes else "#22304a", 22); el(f, 448, 1188, 11, 11, _TEN); ln(f, [(446, 1190), (494, 1172)], "#c98a2b", 6); el(f, 262, 1262, 42, 27, "#c98a2b"); [el(f, 262 + u, 1262 + v, 7, 6, cc) for u, v, cc in ((-22, -6, "#c8202f"), (-4, -14, "#f6f1e6"), (16, -8, "#2f7f88"), (18, 8, "#3a8457"))]; return [Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_tuvalci(p, t): return _tuvalci(p, t, 0)
def s_tuvalfes(p, t): return _tuvalci(p, t, 1)
def s_savasatolye(p, t):
    """Atölyede ressamlar ve büyük bir savaş tablosu."""
    b, e, k = _oda(p, t); rc(e, 300, 1010, 940, 1330, "#c98a2b"); rc(e, 318, 1028, 922, 1312, "#d9a86a"); pg(e, [(318, 1312), (318, 1220), (520, 1180), (720, 1230), (922, 1190), (922, 1312)], "#7a5a3a"); el(e, 780, 1100, 40, 40, "#f3dfa0"); [el(e, x, y, a, a * .7, "#a89a88") for x, y, a in ((420, 1120, 46), (460, 1100, 38), (400, 1090, 30))]; [(el(e, x, 1216 + d, 10, 12, "#4a3a2a"), pg(e, [(x - 16, 1290 + d), (x - 10, 1230 + d), (x + 10, 1230 + d), (x + 16, 1290 + d)], "#4a3a2a"), ln(e, [(x, 1250 + d), (x + 46, 1218 + d)], "#4a3a2a", 5)) for x, d in ((430, 0), (520, -14), (610, 4), (700, 14))]; c, f, kc = _yer(p, t); [(kisi(f, x, YER + 8, 1.2, cc, "kepi", "", "#a3262e", s), ln(f, [(x + 26 * s, 1214), (x + 84 * s, 1206), (x + 120 * s, 1180)], cc, 20), ln(f, [(x + 120 * s, 1180), (x + 158 * s, 1164)], "#c98a2b", 6)) for x, s, cc in ((190, 1, "#22304a"), (1050, -1, "#4a3a34"))]; return [Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_rahle(p, t):
    """Kandiller altında rahle başında okuyan hafız ve dinleyenler."""
    b, e, k = _oda(p, t); [kemer(e, x, 1060, 1402, 104, karis(rgb(p[0]), rgb(p[1]), .5)) for x in (200, 620, 1040)]; [(ln(e, [(x, 1000), (x, 1090)], "#c9a15a", 3), el(e, x, 1108, 18, 22, p[6])) for x in (90, 330, 480, 760, 910, 1150)]; c, f, kc = _yer(p, t); rc(f, 0, YER - 6, AW, YER + 10, "#7c1f27"); z = 1.5
    q = lambda *a: [(620 + z * u, YER - 4 + z * v) for u, v in a]; pg(f, q((-66, 0), (-48, -34), (-27, -56), (-29, -116), (-12, -128), (12, -128), (29, -116), (27, -56), (48, -34), (66, 0)), "#4a5560"); el(f, *q((0, -150))[0], 30, 36, _TEN); pg(f, q((-21, -156), (-18, -176), (0, -182), (18, -176), (21, -156)), "#f3ede0"); [rc(f, *q((u, -155))[0], *q((u + 14, -147))[0], "#17141c") for u in (-16, 2)]; ln(f, q((-16, -152), (16, -152)), "#17141c", 3); [ln(f, q((s * 27, -108), (s * 40, -72), (s * 14, -58)), "#4a5560", 22) for s in (-1, 1)]; [ln(f, q((s * -26, 0), (s * 26, -44)), "#8a5a34", 12) for s in (-1, 1)]; pg(f, q((-34, -52), (0, -44), (34, -52), (34, -58), (0, -50), (-34, -58)), "#f6f1e6")
    for x, cc in ((110, "#22304a"), (250, "#6b4a34"), (390, "#3a4450"), (850, "#3a4450"), (990, "#22304a"), (1130, "#6b4a34")): pg(f, [(x - 62, YER - 2), (x - 32, YER - 60), (x - 24, YER - 118), (x + 24, YER - 118), (x + 32, YER - 60), (x + 62, YER - 2)], cc); el(f, x, YER - 142, 21, 25, _TEN); pg(f, [(x - 22, YER - 146), (x - 18, YER - 168), (x, YER - 174), (x + 18, YER - 168), (x + 22, YER - 146)], "#f3ede0" if cc != "#3a4450" else "#2a1a16")
    return [Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_radyo(p, t):
    """Radyo stüdyosu: mikrofon, okuyan sanatçı ve saz heyeti."""
    b, e, k = _oda(p, t); [rc(e, x, 1010, x + 30, 1402, karis(rgb("#6b4a34"), rgb(k), .45)) for x in range(0, AW, 62)]; rc(e, 420, 1050, 820, 1200, p[6]); rc(e, 432, 1062, 808, 1188, karis(rgb("#22304a"), rgb(k), .3)); el(e, 620, 1110, 24, 28, _TEN); pg(e, [(572, 1188), (584, 1142), (656, 1142), (668, 1188)], "#4a5560"); rc(e, 540, 1000, 700, 1034, "#c8202f"); c, f, kc = _yer(p, t); q = _oturan(f, 420, YER + 8, 1.3, "#3a4450"); [rc(f, *q((u, -203))[0], *q((u + 14, -195))[0], "#17141c") for u in (-15, 2)]; [ln(f, q((s * 26, -160), (s * 38, -110), (s * 20, -84)), "#3a4450", 22) for s in (-1, 1)]; rc(f, 540, 1150, 550, YER + 8, "#9aa3ab"); el(f, 545, YER + 6, 40, 9, "#4a5560"); el(f, 545, 1140, 21, 31, "#cfd6dc"); [ln(f, [(526, y), (564, y)], "#4a5560", 3) for y in (1124, 1136, 1148, 1158)]
    for x, cc, tip in ((790, "#22304a", 0), (1020, "#6b3a34", 1)):
        q = _oturan(f, x, YER + 8, 1.2, cc)
        if tip: el(f, *q((-8, -100))[0], 52, 44, "#c98a2b"); el(f, *q((-8, -100))[0], 11, 11, "#4a2c18"); ln(f, q((22, -112), (92, -150)), "#6b4024", 13); [ln(f, q(*a), cc, 18) for a in (((26, -160), (52, -124), (74, -140)), ((-26, -160), (-48, -116), (-12, -104)))]
        else: ln(f, q((6, -186), (62, -108)), "#e9c98a", 9); [ln(f, q(*a), cc, 18) for a in (((26, -160), (46, -122), (40, -140)), ((-26, -160), (-10, -128), (18, -166)))]
    return [Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_konser(p, t):
    """Sahnede frakıyla ayakta okuyan solist ve arkasında saz heyeti."""
    b, e, k = _oda(p, t); pr = karis(rgb("#8a1f2a"), rgb(k), .25); [pg(e, [(x, 1010), (x + 62, 1010), (x + 50, 1402), (x + 12, 1402)], pr if i % 2 else karis(rgb(pr), rgb("#000000"), .2)) for i, x in enumerate(range(-10, AW, 56))]; pg(e, [(0, 1000), (AW, 1000)] + [(x, 1046 + 24 * abs(math.sin(x / 78))) for x in range(AW, -1, -13)], "#c98a2b"); c, f, kc = _yer(p, t); rc(f, 40, 1366, 1200, YER + 10, "#8a5a34"); rc(f, 30, 1356, 1210, 1370, "#c98a2b")
    for i, x in enumerate((180, 350, 890, 1060)):
        q = _oturan(f, x, 1358, .98, "#22262e"); pg(f, q((-9, -170), (9, -170), (0, -136)), "#f6f1e6")
        if i % 2: el(f, *q((-8, -100))[0], 42, 36, "#c98a2b"); el(f, *q((-8, -100))[0], 9, 9, "#4a2c18"); ln(f, q((20, -112), (92, -150)), "#6b4024", 11); [ln(f, q(*a), "#22262e", 15) for a in (((26, -160), (52, -124), (74, -140)), ((-26, -160), (-48, -116), (-12, -104)))]
        else: pg(f, q((-52, -92), (52, -92), (34, -72), (-52, -72)), "#c98a2b"); [ln(f, q((s * 26, -160), (s * 42, -118), (s * 18, -96)), "#22262e", 15) for s in (-1, 1)]
    z = 1.42; q = lambda *a: [(620 + z * u, 1358 + z * v) for u, v in a]; pg(f, q((-24, 0), (-26, -96), (26, -96), (24, 0), (5, 0), (0, -80), (-5, 0)), "#17141c"); pg(f, q((-29, -178), (29, -178), (30, -60), (16, -50), (12, -92), (-12, -92), (-16, -50), (-30, -60)), "#17141c"); pg(f, q((-13, -178), (13, -178), (10, -98), (-10, -98)), "#f6f1e6"); pg(f, q((-10, -174), (0, -169), (10, -174), (10, -164), (0, -168), (-10, -164)), "#ffffff"); el(f, *q((0, -203))[0], 28, 34, _TEN); pg(f, q((-21, -204), (-20, -224), (0, -234), (20, -224), (21, -206), (13, -216), (-13, -216)), "#2a1a16"); [(ln(f, q((s * 25, -166), (s * 44, -120), (s * 20, -104)), "#17141c", 21), el(f, *q((s * 14, -103))[0], 11, 11, _TEN)) for s in (-1, 1)]
    g, h = tuval(); [(el(h, x, 1478, 25, 30, kc), pg(h, [(x - 54, 1570), (x - 36, 1508), (x + 36, 1508), (x + 54, 1570)], kc)) for x in range(50, AW, 114)]; return [Katman(bitir(b), 5), Katman(bitir(c), 12), Katman(bitir(g), 24, 2)]
def s_imzamasa(p, t):
    """Porselen vazolu salonda, masa başında antlaşma imzası."""
    b, e, k = _oda(p, t); m = karis(rgb("#cfd6dc"), rgb(k), .6); rc(e, 0, 1000, AW, 1402, m); [(rc(e, x, 1010, x + 120, 1230, p[6]), rc(e, x + 56, 1010, x + 64, 1230, m)) for x in (250, 560, 870)]
    for x in (120, 1120): rc(e, x - 46, 1316, x + 46, 1402, karis(rgb("#e4dcc8"), rgb(k), .3)); pg(e, [(x - 18, 1316), (x + 18, 1316), (x + 44, 1250), (x + 24, 1194), (x + 34, 1166), (x - 34, 1166), (x - 24, 1194), (x - 44, 1250)], "#e9eef2"); [el(e, x + u, v, 9, 9, "#2f5f9a") for u, v in ((-18, 1250), (0, 1236), (18, 1250), (0, 1266))]; rc(e, x - 24, 1192, x + 24, 1198, "#c98a2b")
    c, f, kc = _yer(p, t); [(kisi(f, x, YER - 20, 1.16, kc, "sac", "", None, s)) for x, s in ((330, 1), (430, 1), (820, -1), (920, -1))]; kisi(f, 625, YER - 20, 1.2, "#22304a", "kepi", "", "#a3262e", 1); rc(f, 240, 1306, 1000, 1330, "#7c1f27"); pg(f, [(250, 1330), (990, 1330), (1010, YER + 10), (230, YER + 10)], "#5a161d"); pg(f, [(560, 1306), (700, 1306), (686, 1290), (574, 1290)], "#f6f1e6"); ln(f, [(650, 1300), (676, 1258)], "#17141c", 5); [rc(f, x, 1286, x + 30, 1306, "#22262e") for x in (430, 780)]; return [Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_ordugiris(p, t):
    """Bayraklarla karşılanan Türk birlikleri İstanbul'a giriyor."""
    b, e, k = _orta(p, t, 1290); camii(e, 300, 1288, .8, k, p[6], 4); camii(e, 930, 1290, .6, k, p[6], 2); ln(e, [(0, 1120), (310, 1150), (620, 1124), (930, 1150), (AW, 1120)], "#e9dcc0", 3); [bayrak(e, x, 1126 + 20 * math.sin(math.pi * ((x % 310) / 310)), 52, 0) for x in range(20, 1200, 104)]; g, h = tuval(); c1 = _k(p, 2); [_kafa(h, x, 1330, .8, ("fes", "kalpak", "fes", "yok")[i % 4], c1) for i, x in enumerate(range(20, AW, 62))]; [(rc(h, x, 1216, x + 5, 1310, "#e9dcc0"), bayrak(h, x + 5, 1216, 60, 0)) for x in (120, 400, 720, 1010)]
    c, f, kc = _yer(p, t); atli(f, 1010, YER + 8, 1.25, kc, "kalpak", "#b3262e", 1) if False else None; [kisi(f, x, YER + 10, 1.12, kc, "kalpak", "omuz", "#b3262e", 1) for x in (100, 230, 360, 490, 620, 750, 880)]; kisi(f, 1060, YER + 10, 1.24, kc, "kalpak", "", "#b3262e", 1); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(g), 9), Katman(bitir(c), 14, 2)]
def s_kadindoktor(p, t):
    """Muayenehanede kadın doktor, anne ve bebek."""
    b, e, k = _oda(p, t); rc(e, 140, 1050, 330, 1250, p[6]); [rc(e, *a, k) for a in ((140, 1050, 149, 1250), (231, 1050, 239, 1250), (321, 1050, 330, 1250), (140, 1146, 330, 1154))]; rc(e, 850, 1050, 1130, 1402, karis(rgb("#e9eef2"), rgb(k), .45)); [(rc(e, 864, y, 1116, y + 8, k), [rc(e, x, y - 42, x + 24, y, cc) for x, cc in zip(range(876, 1100, 38), ("#a3392d", "#2f7f88", "#c98a2b", "#efe3c6", "#3a8457", "#a3392d"))]) for y in (1120, 1190, 1260)]
    c, f, kc = _yer(p, t); z = 1.38; q = lambda *a: [(470 + z * u, YER + 8 + z * v) for u, v in a]; pg(f, q((-20, 0), (-22, -60), (22, -60), (20, 0), (6, 0), (0, -40), (-6, 0)), "#22304a"); pg(f, q((-27, -176), (27, -176), (24, -120), (38, -34), (-38, -34), (-24, -120)), "#f3f1ea"); ln(f, q((0, -172), (0, -36)), "#cfd6dc", 3); el(f, *q((0, -192))[0], 34, 40, "#4a2c18"); el(f, *q((4, -202))[0], 26, 32, _TEN); pg(f, q((-20, -204), (-17, -226), (4, -234), (24, -222), (25, -208), (6, -218), (-8, -208)), "#4a2c18"); ln(f, q((-12, -174), (0, -132), (12, -174)), "#22262e", 4); el(f, *q((0, -128))[0], 8, 8, "#9aa3ab"); ln(f, q((24, -164), (54, -140), (84, -136)), "#f3f1ea", 22); el(f, *q((88, -136))[0], 11, 11, _TEN); ln(f, q((-24, -164), (-34, -124), (-24, -92)), "#f3f1ea", 20)
    z = 1.3; q = lambda *a: [(720 + z * u, YER + 8 + z * v) for u, v in a]; pg(f, q((-26, -174), (26, -174), (24, -112), (42, -4), (-42, -4), (-24, -112)), "#a3392d"); el(f, *q((0, -194))[0], 34, 40, "#2f7f88"); el(f, *q((-4, -200))[0], 23, 29, _TEN); el(f, *q((-26, -128))[0], 44, 24, "#f6f1e6"); el(f, *q((-50, -138))[0], 18, 19, _TEN); ln(f, q((24, -160), (34, -118), (-20, -110)), "#a3392d", 21); return [Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_antikkoy(p, t):
    """Köy evlerinin arasında yükselen antik sütunlar."""
    b, e, k = _orta(p, t, 1310); [(rc(e, x, 1300, x + w, 1402, _u(p, 1, 0)), pg(e, [(x - 10, 1302), (x + w / 2, 1262), (x + w + 10, 1302)], karis(rgb("#8a3f2a"), rgb(k), .4)), rc(e, x + 22, 1332, x + 46, 1360, p[6])) for x, w in ((40, 150), (980, 170))]; c, f, kc = _yer(p, t); m = "#e4dcc8"; g2 = "#b8ab8f"
    for x, h in ((300, 330), (420, 330), (540, 330), (680, 200), (810, 270), (920, 110)):
        rc(f, x - 30, YER - 8, x + 30, YER + 8, g2); rc(f, x - 21, YER - h, x + 21, YER - 6, m); [ln(f, [(x + u, YER - h + 8), (x + u, YER - 10)], g2, 3) for u in (-10, 1, 12)]
        if h > 260: pg(f, [(x - 21, YER - h), (x + 21, YER - h), (x + 32, YER - h - 26), (x - 32, YER - h - 26)], g2)
    rc(f, 262, YER - 384, 578, YER - 354, m); rc(f, 254, YER - 394, 586, YER - 382, g2); el(f, 620, YER - 2, 30, 18, g2); kisi(f, 1050, YER + 8, 1.05, "#8a6a44", "sac", "", None, -1); rc(f, 1014, 1190, 1034, 1208, "#17141c"); el(f, 170, YER - 30, 30, 19, "#d9d2c4"); el(f, 204, YER - 42, 12, 10, "#4a3a30"); [rc(f, x, YER - 18, x + 6, YER + 6, "#4a3a30") for x in (152, 184)]; return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_kadinogrenci(p, t):
    """Kütüphanede ders çalışan genç kadın."""
    b, e, k = _oda(p, t); r = random.Random(t); [(rc(e, 0, y, AW, y + 9, "#6b4024"), [rc(e, x, y - r.randint(56, 74), x + 18, y, karis(rgb(r.choice(("#a3262e", "#2f7f88", "#c98a2b", "#efe3c6", "#3a5a8a"))), rgb(k), .5)) for x in range(4, AW, 22)]) for y in (1110, 1200, 1290, 1380)]; c, f, kc = _yer(p, t); z = 1.45; q = lambda *a: [(600 + z * u, YER + z * v) for u, v in a]; el(f, *q((0, -178))[0], 40, 52, "#4a2c18"); pg(f, q((-30, -148), (30, -148), (40, -40), (-40, -40)), "#a3392d"); pg(f, q((-10, -148), (10, -148), (0, -126)), "#f3ede0"); el(f, *q((0, -174))[0], 27, 33, _TEN); pg(f, q((-20, -174), (-19, -196), (0, -206), (19, -196), (20, -174), (8, -190), (-10, -188)), "#4a2c18"); [ln(f, q((s * 27, -136), (s * 40, -88), (s * 14, -74)), "#a3392d", 21) for s in (-1, 1)]
    rc(f, 330, 1318, 890, 1336, "#8a5a34"); [rc(f, x, 1336, x + 18, YER + 8, "#6b4024") for x in (350, 852)]; pg(f, [(520, 1318), (600, 1308), (680, 1318), (690, 1296), (600, 1290), (510, 1296)], "#f6f1e6"); [rc(f, 740, 1318 - 17 * (i + 1), 850 - 8 * i, 1318 - 17 * i, cc) for i, cc in enumerate(("#2f7f88", "#c98a2b", "#3a5a8a"))]; rc(f, 420, 1240, 428, 1318, "#c98a2b"); pg(f, [(392, 1244), (456, 1244), (442, 1206), (406, 1206)], "#3a8457"); return [Katman(bitir(b), 5), Katman(bitir(c), 12)]
KADIN1 = 1                                                                   # Öncü kadınlar
def _kadin(f, x, Y, z, ust, etek, sac="#4a2c18", kol=(((-25, -164), (-36, -124), (-28, -92)), ((25, -164), (36, -124), (28, -92))), yaka="#f3ede0", boy=-30, topuz=0, pan=0):
    """Ayakta kadın; kollar omuza göre nokta listeleri. pan: pantolonlu."""
    q = lambda *a: [(x + z * u, Y + z * v) for u, v in a]; el(f, *q((0, -194))[0], 30 * z if not topuz else 23 * z, 36 * z if not topuz else 27 * z, sac)
    if topuz: el(f, *q((0, -230))[0], 14 * z, 12 * z, sac)
    if pan: pg(f, q((-22, -104), (22, -104), (24, 0), (5, 0), (0, -72), (-5, 0), (-24, 0)), etek)
    else: [ln(f, q((s * 9, boy - 6), (s * 9, -4)), _TEN if boy > -60 else etek, 10 * z) for s in (-1, 1)]; pg(f, q((-20, -112), (20, -112), (38, boy), (-38, boy)), etek)
    [el(f, *q((s * 11, -3))[0], 12 * z, 6 * z, "#17141c") for s in (-1, 1)]; pg(f, q((-27, -176), (27, -176), (21, -104), (-21, -104)), ust); pg(f, q((-10, -176), (10, -176), (0, -152)), yaka)
    for a in kol: ln(f, q(*a), ust, 15 * z); el(f, *q(a[-1])[0], 8 * z, 8 * z, _TEN)
    el(f, *q((0, -200))[0], 19 * z, 24 * z, _TEN); pg(f, q((-20, -198), (-19, -220), (0, -229), (19, -220), (20, -198), (9, -213), (-11, -211)), sac); return q
def s_kimyager(p, t):
    """Laboratuvarda deney yapan kadın kimyacı."""
    b, e, k = _oda(p, t); rc(e, 0, 1040, AW, 1402, karis(rgb("#e9eef2"), rgb(k), .7)); r = random.Random(t); [(rc(e, 90, y, 1150, y + 9, "#6b4024"), [(rc(e, x, y - h, x + 26, y, karis(rgb(cc), rgb(k), .3)), rc(e, x + 8, y - h - 12, x + 18, y - h, "#e9dcc0")) for x, h, cc in ((x, r.randint(30, 54), r.choice(("#2f7f88", "#a3392d", "#c98a2b", "#3a8457", "#6a4a8a"))) for x in range(106, 1130, 44))]) for y in (1110, 1200)]
    c, f, kc = _yer(p, t); _kadin(f, 470, YER + 8, 1.45, "#f3f1ea", "#f3f1ea", kol=(((-25, -164), (-34, -126), (-10, -100)), ((25, -164), (56, -140), (80, -156)))); el(f, 595, 1172, 9, 9, _TEN)
    rc(f, 300, 1296, 1080, 1314, "#cfd6dc"); [rc(f, x, 1314, x + 20, YER + 8, "#8a949c") for x in (320, 1040)]; rc(f, 588, 1146, 604, 1212, "#bfe3e0"); rc(f, 588, 1180, 604, 1212, "#c8434a")
    for x, z, cc in ((700, 1, "#35a3b0"), (980, .85, "#c98a2b")): pg(f, [(x - 12 * z, 1210), (x + 12 * z, 1210), (x + 12 * z, 1240), (x + 46 * z, 1296), (x - 46 * z, 1296), (x - 12 * z, 1240)], "#dfeeee"); pg(f, [(x - 26 * z, 1262), (x + 26 * z, 1262), (x + 46 * z, 1296), (x - 46 * z, 1296)], cc)
    el(f, 840, 1236, 34, 34, "#dfeeee"); el(f, 840, 1246, 28, 22, "#6fbf73"); rc(f, 832, 1186, 848, 1210, "#dfeeee"); rc(f, 836, 1274, 844, 1296, "#4a5560"); pg(f, [(830, 1282), (840, 1262), (850, 1282)], "#ff9a3c"); g, h = tuval(); [el(h, x, y, a, a, "#dfeeee") for x, y, a in ((702, 1180, 7), (694, 1154, 5), (840, 1160, 8), (850, 1130, 5))]; return [Katman(bitir(b), 5), Katman(bitir(c), 12), Katman(bitir(g), 24, 6)]
def s_gozlemevi(p, t):
    """Kubbe altında büyük teleskop ve kadın gökbilimci."""
    b, e, k = _orta(p, t, 1330); m = karis(rgb("#cfd6dc"), rgb(k), .5); kubbe(e, 640, 1240, 430, m, .8); pg(e, [(690, 1230), (780, 1230), (900, 920), (790, 880)], _k(p, 0) if False else p[0]); r = random.Random(t); [el(e, 740 + u * .36 + r.uniform(-34, 34), 1220 - u, 3, 3, "#fff3c4") for u in range(20, 300, 24)]; rc(e, 210, 1236, 1070, 1402, karis(rgb(m), rgb(k), .4)); rc(e, 196, 1228, 1084, 1244, m)
    c, f, kc = _yer(p, t); rc(f, 700, 1300, 730, YER + 8, "#4a5560"); pg(f, [(660, YER + 8), (770, YER + 8), (740, 1366), (690, 1366)], "#4a5560"); d = (.42, -.907); n = (.907, .42); P = lambda u, v: (715 + u * d[0] + v * n[0], 1290 + u * d[1] + v * n[1]); pg(f, [P(-120, -20), P(-120, 20), P(60, 26), P(60, -26)], "#c98a2b"); pg(f, [P(60, -34), P(60, 34), P(270, 40), P(270, -40)], "#e4dcc8"); pg(f, [P(270, -46), P(270, 46), P(290, 46), P(290, -46)], "#c98a2b"); pg(f, [P(-160, -10), P(-160, 10), P(-120, 10), P(-120, -10)], "#17141c"); el(f, 715, 1290, 22, 22, "#8a5a34")
    _kadin(f, 560, YER + 8, 1.3, "#22304a", "#7c2f2a", kol=(((-25, -164), (-38, -124), (-26, -96)), ((25, -164), (50, -136), (66, -116)))); g, h = tuval(); [pg(h, [(x, y - a), (x + a * .25, y - a * .25), (x + a, y), (x + a * .25, y + a * .25), (x, y + a), (x - a * .25, y + a * .25), (x - a, y), (x - a * .25, y - a * .25)], "#fff3c4") for x, y, a in ((930, 830, 18), (300, 860, 13), (1080, 960, 11), (190, 1010, 9))]; return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 12), Katman(bitir(g), 60, 2)]
def s_santiye(p, t):
    """Köprü şantiyesinde elinde planla kadın mühendis."""
    b, e, k = _orta(p, t, 1300); m = karis(rgb("#cfc4ac"), rgb(k), .3); rc(e, 0, 1210, AW, 1240, m); su(e, 1350, rgb(_u(p, 1, 0)), rgb(p[2]), t)
    for x in (300, 690, 1080): pg(e, [(x - 190, 1240), (x + 190, 1240), (x + 190, 1352)] + [(x + 160 * math.cos(a), 1352 - 96 * math.sin(a)) for a in [i * math.pi / 14 for i in range(15)]] + [(x - 190, 1352)], m)
    [ln(e, [(x, 1210), (x, 1090)], "#8a5a34", 7) for x in range(720, 1240, 74)]; [ln(e, [(706, y), (AW, y)], "#8a5a34", 7) for y in (1106, 1160)]; [ln(e, [(x, 1206), (x + 74, 1110)], "#8a5a34", 4) for x in range(720, 1180, 148)]; ln(e, [(1010, 1210), (1010, 940)], "#c98a2b", 13); ln(e, [(1010, 950), (780, 960)], "#c98a2b", 10); ln(e, [(790, 960), (790, 1050)], "#e9dcc0", 3); rc(e, 756, 1050, 824, 1072, "#8a949c"); [(kisi(e, x, 1212, .5, k, "sac", "", None, 1)) for x in (120, 210, 560)]
    c, f, kc = _yer(p, t); _kadin(f, 330, YER + 10, 1.5, "#c98a2b", "#4a3a2a", pan=1, kol=(((-25, -164), (-30, -126), (6, -114)), ((25, -164), (44, -132), (40, -110)))); pg(f, [(320, 1226), (460, 1212), (470, 1290), (330, 1304)], "#dce8f0"); [ln(f, [(338, 1250 + d), (456, 1238 + d)], "#2f5f9a", 3) for d in (0, 16, 32)]; pg(f, [(294, 1086), (300, 1050), (330, 1040), (360, 1050), (366, 1086)], "#efe3c6"); rc(f, 286, 1082, 374, 1090, "#efe3c6"); kisi(f, 620, YER + 10, 1.2, "#6b4a34", "sac", "", None, -1); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 7), Katman(bitir(c), 14)]
def s_voleybol(p, t):
    """1920'lerin sahasında erkeklerle voleybol oynayan genç kadın."""
    b, e, k = _orta(p, t, 1330); r = random.Random(t); [(el(e, x, 1296 + r.uniform(-5, 5), 13, 16, karis(rgb("#d9b48f"), rgb(k), .35)), pg(e, [(x - 25, 1402), (x - 18, 1316), (x + 18, 1316), (x + 25, 1402)], karis(rgb(r.choice(("#22304a", "#6b4a34", "#a3392d", "#3a4450"))), rgb(k), .4))) for x in range(20, AW, 46)]; c, f, kc = _yer(p, t); [rc(f, x, 1090, x + 10, YER + 8, "#8a5a34") for x in (610,)]; [ln(f, [(x, 1110), (x, 1200)], "#efe9dc", 2) for x in range(560, 676, 14)]; [ln(f, [(560, y), (676, y)], "#efe9dc", 3) for y in range(1110, 1206, 18)]
    J = (((-12, -64), (-28, -36), (-40, -14)), ((12, -64), (22, -34), (8, -6)))
    _kadin(f, 420, YER - 26, 1.25, "#ffc247", "#22304a", yaka="#22304a", boy=-62, kol=(((-25, -164), (-44, -196), (-30, -236)), ((25, -164), (56, -200), (70, -238)))); _spor(f, 200, YER + 6, 1.15, "#ffc247", "#22304a", (((-22, -166), (-40, -136), (-20, -112)), ((22, -166), (46, -140), (66, -150))), (((-12, -64), (-26, -34), (-22, -4)), ((12, -64), (28, -36), (30, -4))))
    [_spor(f, x, YER + d, 1.15, "#f3ede0", "#a3392d", (((-22, -166), (-50, -190), (-62, -222)), ((22, -166), (30, -200), (10, -232))), J) for x, d in ((800, -12), (1040, 6))]; g, h = tuval(); el(h, 566, 1050, 26, 26, "#f6f1e6"); [ln(h, [(566 - 24, 1050 + d), (566, 1050 + d * 1.6), (566 + 24, 1050 + d)], "#c9b48a", 3) for d in (-9, 7)]; return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13), Katman(bitir(g), 24, 5)]
def s_durusma(p, t):
    """Duruşma salonunda cübbesiyle savunma yapan kadın avukat."""
    b, e, k = _oda(p, t); rc(e, 0, 1034, AW, 1402, karis(rgb("#7a5230"), rgb(k), .5)); [rc(e, x, 1034, x + 8, 1402, k) for x in range(60, AW, 130)]; X = 870; ln(e, [(X, 1056), (X, 1150)], "#e0b040", 6); ln(e, [(X - 62, 1080), (X + 62, 1080)], "#e0b040", 6); [(ln(e, [(X + s * 62, 1080), (X + s * 62 - 26, 1122)], "#e0b040", 2), ln(e, [(X + s * 62, 1080), (X + s * 62 + 26, 1122)], "#e0b040", 2), pg(e, [(X + s * 62 - 30, 1122), (X + s * 62 + 30, 1122), (X + s * 62 + 16, 1138), (X + s * 62 - 16, 1138)], "#e0b040")) for s in (-1, 1)]
    c, f, kc = _yer(p, t)
    for x in (740, 870, 1000): pg(f, [(x - 46, 1300), (x - 34, 1222), (x + 34, 1222), (x + 46, 1300)], "#17141c"); pg(f, [(x - 12, 1222), (x + 12, 1222), (x, 1256)], "#c8202f"); el(f, x, 1192, 22, 27, _TEN); pg(f, [(x - 23, 1190), (x - 21, 1168), (x, 1158), (x + 21, 1168), (x + 23, 1190), (x + 13, 1177), (x - 13, 1177)], "#8a8276" if x == 870 else "#2a1a16")
    rc(f, 640, 1284, 1110, 1304, "#c98a2b"); rc(f, 654, 1304, 1096, YER + 8, "#6b4024"); [rc(f, x, 1322, x + 110, 1384, "#8a5a34") for x in (676, 820, 964)]; z = 1.55; q = _kadin(f, 340, YER + 8, z, "#17141c", "#17141c", sac="#1c120e", yaka="#c8202f", boy=-14, kol=(((-25, -164), (-36, -124), (-20, -100)), ((25, -164), (62, -158), (92, -182)))); pg(f, q((-32, -120), (-6, -126), (0, -84), (-26, -78)), "#f6f1e6"); [_kafa(f, x, 1376, .9, "yok", "#22262e") for x in (80, 180, 520)] if False else None; return [Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_lokanta(p, t):
    """Lokantada tek başına oturan genç kadın, çevrede erkek müşteriler."""
    b, e, k = _oda(p, t); [(rc(e, x, 1060, x + 130, 1230, p[6]), rc(e, x + 61, 1060, x + 69, 1230, k)) for x in (90, 555, 1020)]; [(ln(e, [(x, 1034), (x, 1080)], "#c9a15a", 3), pg(e, [(x - 32, 1106), (x + 32, 1106), (x + 14, 1076), (x - 14, 1076)], "#a3392d")) for x in (330, 880)]; c, f, kc = _yer(p, t)
    for x, cc in ((130, "#3a4450"), (260, "#4a3a34"), (960, "#22304a"), (1100, "#4a3a34")): _oturan(f, x, YER + 8, 1.08, cc)
    for x in (195, 1030): rc(f, x - 70, 1322, x + 70, 1332, "#efe9dc"); rc(f, x - 5, 1332, x + 5, YER + 8, "#6b4024"); el(f, x - 26, 1318, 20, 6, "#cfd6dc"); rc(f, x + 20, 1296, x + 32, 1322, "#bfe3e0")
    q = _oturan(f, 620, YER + 8, 1.35, "#a3392d", pan="#a3392d"); el(f, *q((0, -194))[0], 38, 46, "#4a2c18"); el(f, *q((0, -198))[0], 26, 32, _TEN); pg(f, q((-20, -198), (-19, -220), (0, -229), (19, -220), (20, -198), (9, -213), (-11, -211)), "#4a2c18"); pg(f, q((-10, -170), (10, -170), (0, -146)), "#f3ede0"); [ln(f, q((s * 26, -160), (s * 42, -112), (s * 22, -90)), "#a3392d", 20) for s in (-1, 1)]; pg(f, [(520, 1292), (720, 1292), (742, 1356), (498, 1356)], "#f6f1e6"); rc(f, 612, 1356, 628, YER + 8, "#6b4024"); el(f, 620, 1290, 42, 10, "#cfd6dc"); el(f, 620, 1287, 28, 7, "#c98a2b"); rc(f, 690, 1258, 704, 1290, "#bfe3e0"); return [Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_eskrim(p, t):
    """Pistte karşılaşan iki eskrimci."""
    b, e, k = _orta(p, t, 1330); _tribun(e, p, t, 1120, 1330); c, f, kc = _yer(p, t); rc(f, 90, YER - 10, 1150, YER + 12, "#8a949c"); [rc(f, x, YER - 10, x + 8, YER + 12, "#f6f1e6") for x in (330, 616, 900)]; bz = "#f3f1ea"
    for x, s, sac in ((420, 1, "#4a2c18"), (830, -1, "#c98a2b")):
        z = 1.42; Y = YER - 8; q = lambda *a: [(x + s * z * u, Y + z * v) for u, v in a]; ln(f, q((-14, -84), (-50, -48), (-66, -4)), bz, 27); ln(f, q((14, -84), (62, -66), (62, -4)), bz, 27); [el(f, *q(a)[0], 21, 9, "#17141c") for a in ((-62, -3), (70, -3))]; pg(f, q((-24, -92), (28, -92), (44, -168), (0, -176)), bz); ln(f, q((6, -166), (-34, -182), (-48, -222)), bz, 19); el(f, *q((-49, -226))[0], 11, 11, "#e4dcc8"); ln(f, q((38, -160), (74, -150), (106, -156)), bz, 19); el(f, *q((112, -157))[0], 14, 14, "#c98a2b"); ln(f, q((112, -157), (228, -172 if s == 1 else -140)), "#dfe6ea", 4); el(f, *q((6, -196))[0], 32, 32, sac); el(f, *q((24, -202))[0], 27, 33, "#4a5560"); [ln(f, q((10 + i * 9, -222), (12 + i * 9, -182)), "#9aa3ab", 2) for i in range(4)]
    return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_karatepe(p, t):
    """Çamların altında aslan heykelleri ve kabartmalı taşlar arasında kadın arkeolog."""
    b, e, k = _orta(p, t, 1300); r = random.Random(t); [(rc(e, x - 9, 1180, x + 9, 1402, karis(rgb("#6b4024"), rgb(k), .4)), [pg(e, [(x - a, 1230 - i * 62), (x + a, 1230 - i * 62), (x, 1130 - i * 62)], karis(rgb("#2f6a4a"), rgb(k), .4)) for i, a in enumerate((84, 68, 50))]) for x in (70, 240, 1010, 1180)]; c, f, kc = _yer(p, t); m = "#8a8a84"; g2 = "#5f605c"
    for x in (470, 580, 690, 800): rc(f, x, 1236, x + 96, YER + 8, m); el(f, x + 48, 1272, 13, 15, g2); pg(f, [(x + 28, 1360), (x + 34, 1288), (x + 62, 1288), (x + 68, 1360)], g2); ln(f, [(x + 56, 1300), (x + 82, 1282)], g2, 8); [ln(f, [(x + 12 + 16 * i, 1374), (x + 20 + 16 * i, 1386)], g2, 4) for i in range(5)]
    for x, s in ((390, -1), (980, 1)): pg(f, [(x - 62, YER + 8), (x - 60, 1290), (x - 34, 1262), (x + 40, 1262), (x + 62, 1300), (x + 62, YER + 8)], m); el(f, x + 26 * s, 1240, 44, 46, g2); el(f, x + 34 * s, 1240, 32, 34, m); [el(f, x + 34 * s + u, 1230, 5, 5, "#17141c") for u in (-13, 13)]; pg(f, [(x + 34 * s - 15, 1252), (x + 34 * s + 15, 1252), (x + 34 * s, 1268)], "#17141c"); [rc(f, x + u, 1330, x + u + 6, YER + 8, g2) for u in (-26, 20)]
    q = _kadin(f, 190, YER + 8, 1.35, "#c9b48a", "#6b5a44", pan=1, kol=(((-25, -164), (-34, -126), (4, -116)), ((25, -164), (58, -140), (74, -126)))); pg(f, q((-16, -130), (18, -134), (24, -100), (-10, -96)), "#f6f1e6"); pg(f, q((-42, -214), (42, -214), (20, -220), (16, -242), (-16, -242), (-20, -220)), "#e4d3a4"); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_civitablet(p, t):
    """Raflar dolusu kil tablet ve masada büyüteçle okuyan kadın."""
    b, e, k = _oda(p, t); r = random.Random(t); kl = ("#b8875a", "#a3764c", "#c99a6a", "#8f6844")
    for y in (1110, 1200, 1290): rc(e, 0, y, AW, y + 10, "#5a3a22"); [(rc(e, x, y - h, x + 40, y, karis(rgb(cc), rgb(k), .3)), [ln(e, [(x + 7, y - h + 9 + 9 * i), (x + 32, y - h + 9 + 9 * i)], karis(rgb("#5a3a22"), rgb(k), .3), 2) for i in range(int((h - 10) // 9))]) for x, h, cc in ((x, r.randint(40, 62), r.choice(kl)) for x in range(14, AW, 54))]
    c, f, kc = _yer(p, t); q = _kadin(f, 480, YER + 8, 1.5, "#3a5a8a", "#22304a", sac="#6b4024", topuz=1, kol=(((-25, -164), (-38, -120), (-8, -96)), ((25, -164), (52, -128), (70, -112)))); rc(f, 340, 1318, 1000, 1336, "#8a5a34"); [rc(f, x, 1336, x + 18, YER + 8, "#6b4024") for x in (360, 964)]; pg(f, [(560, 1318), (556, 1236), (660, 1232), (668, 1318)], "#c99a6a"); [ln(f, [(570 + 17 * j, 1250 + 14 * i), (580 + 17 * j, 1250 + 14 * i)], "#6b4024", 4) for i in range(5) for j in range(5) if (i * 5 + j) % 4]; [pg(f, [(570 + 17 * j, 1246 + 14 * i), (570 + 17 * j, 1254 + 14 * i), (576 + 17 * j, 1250 + 14 * i)], "#6b4024") for i in range(5) for j in range(5) if (i * 5 + j) % 4]; el(f, 612, 1214, 24, 24, "#c98a2b"); el(f, 612, 1214, 18, 18, "#dfeeee"); ln(f, [(592, 1226), (578, 1236)], "#6b4024", 8); [rc(f, 760 + 84 * i, 1276, 824 + 84 * i, 1318, kl[i]) for i in range(3)]; return [Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_kadinpilot(p, t):
    """Pistte çift kanatlı uçağın yanında deri başlıklı kadın pilot."""
    b, e, k = _orta(p, t, 1320); rc(e, 60, 1240, 380, 1402, k); pg(e, [(48, 1242), (220, 1186), (392, 1242)], k); rc(e, 130, 1290, 310, 1402, p[6]); [ln(e, [(1110, 1330), (1110, 1190)], k, 6)]; pg(e, [(1110, 1192), (1190, 1204), (1190, 1224), (1110, 1232)], "#e0752a")
    c, f, kc = _yer(p, t); gv = "#c8202f"; k2 = "#e4dcc8"; pg(f, [(560, 1244), (980, 1258), (1120, 1236), (1126, 1262), (980, 1312), (590, 1330)], gv); pg(f, [(1050, 1244), (1130, 1170), (1150, 1172), (1130, 1262)], k2); pg(f, [(1030, 1262), (1170, 1254), (1170, 1266), (1040, 1276)], k2); rc(f, 560, 1150, 850, 1166, k2); rc(f, 580, 1326, 830, 1340, k2); [ln(f, [(x, 1164), (x + 6, 1328)], "#8a5a34", 6) for x in (610, 790)]; ln(f, [(610, 1326), (790, 1168)], "#9aa3ab", 2); ln(f, [(612, 1168), (790, 1326)], "#9aa3ab", 2); el(f, 566, 1288, 24, 44, "#4a5560"); el(f, 548, 1288, 9, 104, "#8a5a34"); el(f, 546, 1288, 11, 13, "#c98a2b"); [ln(f, [(690, 1330), (x, 1376)], "#4a5560", 7) for x in (650, 720)]; [(el(f, x, 1380, 25, 25, "#17141c"), el(f, x, 1380, 10, 10, "#9aa3ab")) for x in (650, 720)]; pg(f, [(850, 1254), (930, 1258), (920, 1236), (866, 1232)], "#17141c")
    q = _kadin(f, 340, YER + 8, 1.55, "#6b4024", "#4a3a2a", pan=1, yaka="#f3ede0"); pg(f, q((-23, -190), (-23, -218), (0, -232), (23, -218), (23, -190), (18, -178), (17, -208), (-17, -208), (-18, -178)), "#4a2c18"); [el(f, *q((s * 9, -217))[0], 12, 10, "#c98a2b") for s in (-1, 1)]; [el(f, *q((s * 9, -217))[0], 8, 7, "#bfe3e0") for s in (-1, 1)]; pg(f, q((-14, -176), (16, -176), (44, -150), (38, -140), (8, -160)), "#f3ede0"); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_belediyekadin(p, t):
    """Palmiyeli liman kentinde kürsüde konuşan kadın başkan."""
    b, e, k = _orta(p, t, 1300); m = karis(rgb("#e4dcc8"), rgb(k), .35); rc(e, 330, 1130, 910, 1402, m); rc(e, 316, 1118, 924, 1136, karis(rgb("#a3392d"), rgb(k), .3)); [rc(e, x, y, x + 42, y + 58, p[6]) for x in range(366, 880, 88) for y in (1160, 1256)]; [(rc(e, x - 6, 1150, x + 6, 1402, karis(rgb("#6b4024"), rgb(k), .3)), [pg(e, [(x, 1152), (x + s * a, 1150 + d), (x + s * a * 1.25, 1176 + d * 2), (x + s * 14, 1170)], karis(rgb("#3f7a4a"), rgb(k), .3)) for s in (-1, 1) for a, d in ((64, -22), (76, 14))]) for x in (150, 1090)]; rc(e, 617, 1030, 623, 1120, "#e9dcc0"); bayrak(e, 623, 1032, 84, 0)
    c, f, kc = _yer(p, t); rc(f, 400, 1352, 840, YER + 10, "#6b4024"); _kadin(f, 620, 1356, 1.32, "#2f5f7a", "#2f5f7a", kol=(((-25, -164), (-46, -132), (-34, -106)), ((25, -164), (58, -178), (74, -212)))); pg(f, [(556, 1250), (684, 1250), (672, 1356), (568, 1356)], "#8a5a34"); rc(f, 546, 1240, 694, 1254, "#c98a2b"); ln(f, [(590, 1242), (598, 1192)], "#4a5560", 5); el(f, 598, 1186, 9, 13, "#17141c"); g, h = tuval(); r = random.Random(t); [(el(h, x, 1440 + (i % 2) * 14, 25, 30, r.choice(("#2a1a16", "#4a2c18", "#17141c", "#8a5a34"))), pg(h, [(x - 54, 1560), (x - 36, 1472 + (i % 2) * 14), (x + 36, 1472 + (i % 2) * 14), (x + 54, 1560)], r.choice(("#22304a", "#6b3a34", "#3a4450", "#4a5a3a")))) for i, x in enumerate(range(30, AW, 98))]; return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 12), Katman(bitir(g), 24, 2)]
def s_konakyazar(p, t):
    """Konakta lamba ışığında yazan Osmanlı hanımı."""
    b, e, k = _oda(p, t); [(rc(e, x, 1050, x + 120, 1260, _u(p, 0, 1) if False else karis(rgb(p[6]), rgb(k), .55)), [ln(e, [(x, 1050 + d), (x + 120, 1050 + d)], k, 4) for d in range(0, 211, 30)], [ln(e, [(x + d, 1050), (x + d, 1260)], k, 4) for d in range(0, 121, 30)]) for x in (120, 1000)]; rc(e, 330, 1080, 900, 1090, "#6b4024"); r = random.Random(t); [rc(e, x, 1080 - r.randint(40, 58), x + 17, 1080, karis(rgb(r.choice(("#a3262e", "#2f7f88", "#c98a2b", "#3a5a8a"))), rgb(k), .4)) for x in range(344, 884, 21)]; el(e, 800, 1210, 120, 110, karis(rgb(p[6]), rgb(k), .72)); c, f, kc = _yer(p, t); q = lambda *a: [(540 + 1.45 * u, YER + 8 + 1.45 * v) for u, v in a]; pg(f, q((-28, -160), (28, -160), (54, 0), (-54, 0)), "#7a3a5a"); pg(f, q((-32, -196), (0, -224), (32, -196), (34, -140), (-34, -140)), "#efe3c6"); el(f, *q((2, -184))[0], 26, 31, _TEN); ln(f, q((24, -146), (56, -110), (86, -106)), "#7a3a5a", 22); ln(f, q((-24, -146), (-30, -108), (20, -96)), "#7a3a5a", 22); el(f, *q((90, -106))[0], 11, 11, _TEN); ln(f, q((90, -106), (108, -138)), "#f3ede0", 5)
    rc(f, 480, 1258, 960, 1274, "#8a5a34"); [rc(f, x, 1274, x + 16, YER + 8, "#6b4024") for x in (500, 924)]; pg(f, [(600, 1258), (720, 1258), (700, 1246), (610, 1246)], "#f6f1e6"); rc(f, 790, 1212, 810, 1258, "#c98a2b"); el(f, 800, 1196, 22, 28, "#ffe7a0"); [rc(f, 860, 1258 - 14 * (i + 1), 930 - 6 * i, 1258 - 14 * i, cc) for i, cc in enumerate(("#a3262e", "#2f7f88", "#3a5a8a"))]; return [Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_kizatolye(p, t):
    """Kız öğrencilerin resim atölyesi ve kadın hoca."""
    b, e, k = _oda(p, t); [(rc(e, x, 1040, x + 190, 1260, p[6]), rc(e, x + 90, 1040, x + 99, 1260, k), rc(e, x, 1146, x + 190, 1154, k)) for x in (60, 380, 700, 1010)]; c, f, kc = _yer(p, t)
    for x, cc, sac, rs in ((420, "#2f7f88", "#4a2c18", 0), (700, "#c98a2b", "#2a1a16", 1), (980, "#7a3a5a", "#8a5a34", 2)):
        _kadin(f, x, YER + 8, 1.2, cc, "#f3ede0", sac=sac, boy=-14, kol=(((-25, -164), (-38, -124), (-26, -96)), ((25, -164), (54, -146), (72, -150)))); [ln(f, a, "#6b4024", 8) for a in (((x + 90, 1140), (x + 66, YER + 8)), ((x + 150, 1140), (x + 178, YER + 8)))]; rc(f, x + 66, 1140, x + 176, 1290, "#f6f1e6"); [el(f, x + 120, 1190, 20, 24, _TEN), pg(f, [(x + 90, 1284), (x + 100, 1220), (x + 140, 1220), (x + 150, 1284)], "#a3392d")] if rs == 0 else ([rc(f, x + 74, 1230, x + 168, 1282, "#4f8a6a"), el(f, x + 140, 1180, 16, 16, "#ffc247")] if rs == 1 else [el(f, x + 120, 1200, 26, 22, "#c8434a"), rc(f, x + 104, 1226, x + 136, 1276, "#3a5a8a")])
    _kadin(f, 170, YER + 8, 1.42, "#22304a", "#22304a", topuz=1, boy=-14, kol=(((-25, -164), (-38, -124), (-26, -96)), ((25, -164), (62, -150), (94, -160)))); return [Katman(bitir(b), 5), Katman(bitir(c), 12)]
def _sahne(p, t):
    b, e, k = _oda(p, t); rc(e, 0, 1000, AW, 1402, karis(rgb("#1c1420"), rgb(k), .4)); pr = karis(rgb("#8a1f2a"), rgb(k), .15)
    for s in (0, 1): [pg(e, [(x, 1000), (x + 46, 1000), (x + 36, 1402), (x + 8, 1402)], pr if i % 2 else karis(rgb(pr), rgb("#000000"), .22)) for i, x in enumerate(range(-10, 230, 42) if not s else range(1010, 1240, 42))]
    pg(e, [(0, 992), (AW, 992)] + [(x, 1050 + 30 * abs(math.sin(x / 88))) for x in range(AW, -1, -13)], pr); ln(e, [(x, 1058 + 30 * abs(math.sin(x / 88))) for x in range(0, AW + 1, 13)], "#c98a2b", 7); return b, e, k
def _seyirci(kc, t):
    g, h = tuval(); [(el(h, x, 1474 + (i % 2) * 16, 25, 30, kc), pg(h, [(x - 54, 1590), (x - 36, 1506 + (i % 2) * 16), (x + 36, 1506 + (i % 2) * 16), (x + 54, 1590)], kc)) for i, x in enumerate(range(20, AW, 82))]; return g
def s_afife(p, t):
    """Spot ışığında sahnedeki genç kadın oyuncu."""
    b, e, k = _sahne(p, t); pg(e, [(600, 1000), (640, 1000), (800, 1402), (440, 1402)], karis(rgb("#ffe7a0"), rgb(k), .62)); c, f, kc = _yer(p, t); rc(f, 40, 1366, 1200, YER + 10, "#8a5a34"); rc(f, 30, 1356, 1210, 1370, "#c98a2b"); el(f, 620, 1364, 170, 12, "#ffe7a0"); _kadin(f, 620, 1360, 1.5, "#f3ede0", "#f3ede0", yaka="#c8434a", boy=-10, kol=(((-25, -164), (-62, -168), (-94, -196)), ((25, -164), (62, -168), (94, -196)))); rc(f, 300, 1262, 330, 1360, "#6b4024"); rc(f, 300, 1300, 384, 1312, "#6b4024"); rc(f, 368, 1312, 384, 1360, "#6b4024"); rc(f, 850, 1296, 960, 1306, "#6b4024"); [rc(f, x, 1306, x + 9, 1360, "#6b4024") for x in (860, 940)]; el(f, 905, 1280, 16, 16, "#c8434a"); rc(f, 898, 1284, 912, 1298, "#2f7f88"); return [Katman(bitir(b), 5), Katman(bitir(c), 12), Katman(bitir(_seyirci(kc, t)), 24, 2)]
def s_bossahne(p, t):
    """Işığı sönmüş boş sahne."""
    b, e, k = _sahne(p, t); c, f, kc = _yer(p, t); rc(f, 40, 1366, 1200, YER + 10, "#6b4024"); rc(f, 30, 1356, 1210, 1370, "#8a5a34"); rc(f, 588, 1226, 602, 1360, "#8a5a34"); rc(f, 588, 1288, 676, 1300, "#8a5a34"); rc(f, 662, 1300, 676, 1360, "#8a5a34"); pg(f, [(600, 1282), (664, 1276), (668, 1288), (604, 1290)], "#f3ede0"); el(f, 690, 1352, 11, 8, "#c8434a"); ln(f, [(700, 1352), (744, 1350)], "#3a8457", 4); return [Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_opera(p, t):
    """Opera sahnesinde soprano, sütunlar ve orkestra."""
    b, e, k = _sahne(p, t); m = karis(rgb("#cfd6dc"), rgb(k), .4); [(rc(e, x - 22, 1120, x + 22, 1360, m), rc(e, x - 32, 1104, x + 32, 1122, m)) for x in (330, 450, 790, 910)]; pg(e, [(580, 1000), (660, 1000), (840, 1402), (400, 1402)], karis(rgb("#ffe7a0"), rgb(k), .7)); c, f, kc = _yer(p, t); rc(f, 40, 1366, 1200, YER + 10, "#8a5a34"); rc(f, 30, 1356, 1210, 1370, "#c98a2b"); z = 1.55; q = lambda *a: [(620 + z * u, 1360 + z * v) for u, v in a]; pg(f, q((-20, -112), (20, -112), (44, -40), (72, 0), (-72, 0), (-44, -40)), "#a3262e"); [ln(f, q((u * .3, -106), (u, -4)), "#7c1f27", 3) for u in (-44, -16, 16, 44)]; _kadin(f, 620, 1360, z, "#a3262e", "#a3262e", sac="#2a1a16", topuz=1, yaka=_TEN, boy=-60, kol=(((-25, -164), (-58, -140), (-84, -164)), ((25, -164), (58, -140), (84, -164)))); el(f, *q((0, -190))[0], 6, 7, "#7c1f27"); [el(f, *q((u, -170 + abs(u) * -.3))[0], 4, 4, "#e0b040") for u in (-9, -3, 3, 9)]
    pg(f, q((-20, -114), (20, -114), (44, -40), (72, 0), (-72, 0), (-44, -40)), "#a3262e"); [ln(f, q((u * .3, -106), (u, -4)), "#7c1f27", 3) for u in (-44, -16, 16, 44)]; g, h = tuval()
    for i, x in enumerate(range(60, AW, 160)): el(h, x, 1474, 24, 29, kc); pg(h, [(x - 52, 1590), (x - 34, 1504), (x + 34, 1504), (x + 52, 1590)], kc); (el(h, x + 46, 1500, 14, 22, "#a3602c"), ln(h, [(x + 46, 1482), (x + 62, 1420)], "#6b4024", 6), ln(h, [(x + 20, 1470), (x + 84, 1510)], "#efe3c6", 3)) if i % 2 == 0 else (ln(h, [(x + 14, 1486), (x + 90, 1440)], "#e0b040", 9), pg(h, [(x + 84, 1428), (x + 108, 1416), (x + 112, 1456), (x + 92, 1452)], "#e0b040"))
    return [Katman(bitir(b), 5), Katman(bitir(c), 12), Katman(bitir(g), 24, 2)]
SEHIR1 = 1                                                                   # Şehirlerin hikâyeleri
def _ada(f, x, y, z, cc, sac="#2a1a16", s=1):
    """Yalın giysili küçük insan (tarih öncesi/antik)."""
    q = lambda *a: [(x + s * z * u, y + z * v) for u, v in a]; [ln(f, q((u, -40), (u * 1.1, 0)), _TEN, 9 * z) for u in (-9, 9)]; pg(f, q((-20, -104), (20, -104), (26, -30), (-26, -30)), cc); [ln(f, q((u, -98), (u * 1.6, -58)), _TEN, 9 * z) for u in (-18, 18)]; el(f, *q((0, -124))[0], 15 * z, 18 * z, _TEN); pg(f, q((-16, -122), (-15, -138), (0, -146), (15, -138), (16, -122), (9, -134), (-9, -134)), sac)
def s_neolitikkoy(p, t):
    """Damlarından girilen bitişik kerpiç evler, merdivenler ve insanlar."""
    b, e, k = _orta(p, t, 1290); pg(e, [(820, 1310), (960, 1130), (1010, 1130), (1160, 1310)], k); r = random.Random(t); m = "#c9a06a"
    for j, y in enumerate((1190, 1260)): [(rc(e, x, y - r.randint(0, 24), x + 150, 1402, karis(rgb(m), rgb(k), .45 - .15 * j + .06 * (i % 3))), rc(e, x + 54, y + 34, x + 76, y + 54, p[6])) for i, x in enumerate(range(-20 + 60 * j, AW, 152))]
    c, f, kc = _yer(p, t)
    for i, x in enumerate((-30, 180, 400, 640, 860, 1060)): h = (70, 100, 78, 104, 74, 96)[i]; w = 214; mm = karis(rgb(m), rgb(kc), .12 + .07 * (i % 3)); rc(f, x, YER - h, x + w, YER + 10, mm); rc(f, x, YER - h, x + w, YER - h + 10, karis(rgb(mm), rgb("#ffffff"), .15)); rc(f, x + 130, YER - h - 6, x + 176, YER - h + 4, "#3a2a1c"); (ln(f, [(x + 146, YER - h - 66), (x + 160, YER - h + 2)], "#6b4024", 6), ln(f, [(x + 168, YER - h - 66), (x + 182, YER - h + 2)], "#6b4024", 6), [ln(f, [(x + 148 + 3 * u, YER - h - 54 + 15 * u), (x + 170 + 3 * u, YER - h - 54 + 15 * u)], "#6b4024", 5) for u in range(4)]) if i % 2 else _ada(f, x + 60, YER - h, .82, ("#a3602c", "#7a5a3a", "#b8875a")[i // 2])
    _ada(f, 470, YER - 78, .9, "#b8875a", s=-1); _ada(f, 960, YER - 74, .7, "#a3602c"); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 12)]
def s_catalev(p, t):
    """Kerpiç evin içi: ocak, boğa boynuzları, duvar resmi ve damdan inen merdiven."""
    b, e, k = _oda(p, t); m = karis(rgb("#d9b98a"), rgb(k), .4); rc(e, 0, 1010, AW, 1402, m); pg(e, [(870, 1000), (1000, 1000), (1090, 1402), (840, 1402)], karis(rgb(p[6]), rgb(m), .55)); [ln(e, [(860 + d, 1000), (920 + d, 1402)], "#6b4024", 10) for d in (0, 60)]; [ln(e, [(868 + 6.6 * i, 1040 + 42 * i), (928 + 6.6 * i, 1040 + 42 * i)], "#6b4024", 8) for i in range(9)]
    for x in (200, 400, 600): el(e, x, 1130, 30, 36, "#efe3c6"); pg(e, [(x - 24, 1112), (x - 78, 1070), (x - 66, 1040), (x - 56, 1072), (x - 10, 1100)], "#8a5a34"); pg(e, [(x + 24, 1112), (x + 78, 1070), (x + 66, 1040), (x + 56, 1072), (x + 10, 1100)], "#8a5a34")
    [pg(e, [(x, 1250), (x + 22, 1222), (x + 44, 1250), (x + 22, 1278)], "#a3392d") for x in range(110, 720, 52)]; c, f, kc = _yer(p, t); rc(f, 90, 1352, 520, YER + 10, "#c9a06a"); _ada(f, 210, 1354, 1.25, "#a3602c"); _ada(f, 400, 1354, 1.15, "#7a5a3a", s=-1); el(f, 690, YER, 74, 20, "#6b4a34"); [pg(f, [(690 + u - 18, YER - 4), (690 + u, 1330 - v), (690 + u + 18, YER - 4)], cc) for u, v, cc in ((-26, 0, "#e2571f"), (24, -8, "#e2571f"), (0, 18, "#ffc247"))]; return [Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_agora(p, t):
    """Kemerli, sütunlu antik çarşı ve kalabalığı."""
    b, e, k = _orta(p, t, 1300); pg(e, [(640, 1310), (860, 1120), (1010, 1130), (1240, 1310)], k); rc(e, 860, 1090, 1000, 1134, k); [rc(e, x, 1074, x + 24, 1096, k) for x in (860, 916, 976)]; c, f, kc = _yer(p, t); m = "#e4dcc8"; g2 = "#b8ab8f"; rc(f, 40, 1150, 1200, 1176, m); rc(f, 30, 1140, 1210, 1152, g2)
    for x in range(80, 1200, 130): rc(f, x - 17, 1196, x + 17, YER, m); [ln(f, [(x + u, 1200), (x + u, YER - 6)], g2, 3) for u in (-8, 2, 11)]; pg(f, [(x - 26, 1176), (x + 26, 1176), (x + 17, 1200), (x - 17, 1200)], g2); rc(f, x - 25, YER - 6, x + 25, YER + 8, g2)
    [_ada(f, x, YER + 8, 1.12, cc, s=s) for x, cc, s in ((145, "#f1ece2", 1), (275, "#a3392d", -1), (530, "#f1ece2", 1), (665, "#2f7f88", -1), (920, "#c98a2b", 1), (1060, "#f1ece2", -1))]; [(el(f, x, YER - 14, 20, 24, "#b8653a"), rc(f, x - 8, YER - 46, x + 8, YER - 34, "#b8653a")) for x in (400, 445, 795)]; return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 12)]
def s_mardin(p, t):
    """Yamaca basamak basamak dizilmiş taş evler, tepede kale, önde ova."""
    b, e, k = _orta(p, t, 1330); m = "#d9b47a"; pg(e, [(60, 1402), (330, 1120), (470, 1040), (800, 1040), (930, 1110), (1190, 1402)], karis(rgb(m), rgb(k), .72)); rc(e, 480, 1000, 790, 1044, karis(rgb(m), rgb(k), .6)); [rc(e, x, 984, x + 24, 1004, karis(rgb(m), rgb(k), .6)) for x in range(480, 780, 47)]; r = random.Random(t)
    for j, (y, x0, x1) in enumerate(((1118, 390, 880), (1172, 320, 940), (1228, 250, 1010), (1288, 170, 1090), (1350, 90, 1160))):
        x = x0
        while x < x1: w = r.randint(62, 104); mm = karis(rgb(m), rgb(k), .42 - .08 * j + r.uniform(-.05, .05)); rc(e, x, y - r.randint(26, 40), x + w, y + 54, mm); [(rc(e, x + u, y - 2, x + u + 13, y + 24, p[6]), el(e, x + u + 6.5, y - 2, 6.5, 7, p[6])) for u in range(12, w - 16, 26)]; x += w + 3
    minare(e, 640, 1230, 170, karis(rgb(m), rgb(k), .15), 20); kubbe(e, 820, 1190, 34, karis(rgb(m), rgb(k), .2)); kubbe(e, 470, 1250, 30, karis(rgb(m), rgb(k), .2)); c, f, kc = _yer(p, t); [ln(f, [(0, YER + 14 + 16 * i), (AW, YER + 14 + 16 * i)], karis(rgb("#c98a2b"), rgb(kc), .75), 4) for i in range(3)]; return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 7), Katman(bitir(c), 14)]
def s_abbara(p, t):
    """Evlerin altından geçen kemerli sokak ve yüklü eşek."""
    b, e, k = _orta(p, t, 1320); m = "#d9b47a"; mm = karis(rgb(m), rgb(k), .3); rc(e, 0, 1010, AW, 1402, mm); [ln(e, [(0, y), (AW, y)], karis(rgb(mm), rgb("#000000"), .1), 3) for y in range(1040, 1402, 34)]; [ln(e, [(x + (y // 34 % 2) * 40, y), (x + (y // 34 % 2) * 40, y + 34)], karis(rgb(mm), rgb("#000000"), .1), 3) for y in range(1040, 1380, 34) for x in range(20, AW, 84)]
    kemer(e, 620, 1130, 1402, 190, karis(rgb(mm), rgb("#000000"), .3)); kemer(e, 620, 1164, 1402, 158, p[6]); [(rc(e, x, 1090, x + 64, 1180, p[6]), el(e, x + 32, 1092, 32, 34, p[6]), rc(e, x + 28, 1062, x + 36, 1180, mm)) for x in (130, 250, 930, 1050)]; ln(e, [(620, 1130), (620, 1180)], "#4a5560", 4); el(e, 620, 1192, 12, 16, "#fff3c4"); c, f, kc = _yer(p, t); [rc(f, 420 + 14 * i, YER - 8 * i + 2, 820 - 14 * i, YER - 8 * i + 12, karis(rgb(m), rgb(kc), .45)) for i in range(3)]
    ec = "#5a5148"; X, Y = 660, YER - 14; el(f, X, Y - 74, 70, 34, ec); [rc(f, X + u, Y - 60, X + u + 11, Y, ec) for u in (-54, -36, 32, 50)]; pg(f, [(X + 46, Y - 92), (X + 92, Y - 140), (X + 122, Y - 132), (X + 130, Y - 112), (X + 100, Y - 104), (X + 74, Y - 66)], ec); [pg(f, [(X + 88 + u, Y - 136), (X + 84 + u, Y - 172), (X + 98 + u, Y - 138)], ec) for u in (0, 14)]; ln(f, [(X - 68, Y - 84), (X - 88, Y - 44)], ec, 6); [el(f, X + u, Y - 82, 30, 30, "#a3392d") for u in (-22, 22)]; kisi(f, 500, YER - 10, 1.2, kc, "sarik", "", "#c98a2b", 1); return [Katman(bitir(b), 6), Katman(bitir(c), 14)]
def s_telkari(p, t):
    """Tezgâhında gümüş tel işleyen telkâri ustası."""
    b, e, k = _oda(p, t); m = karis(rgb("#d9b47a"), rgb(k), .55); rc(e, 0, 1010, AW, 1402, m); [kemer(e, x, 1060, 1290, 84, karis(rgb(m), rgb("#000000"), .25)) for x in (180, 1060)]; gm = "#dfe6ea"
    for x, y in ((180, 1150), (180, 1230), (1060, 1150), (1060, 1230)): [ln(e, [(x - 60, y + 30), (x + 60, y + 30)], "#6b4024", 6)]; [(el(e, x + u, y, 15, 15, gm), el(e, x + u, y, 9, 9, m), el(e, x + u, y, 4, 4, gm)) for u in (-38, 0, 38)]
    c, f, kc = _yer(p, t); q = _oturan(f, 480, YER + 8, 1.42, "#4a5560", sac="#cfc8bd"); pg(f, q((-20, -150), (20, -150), (30, -70), (-30, -70)), "#8a5a34"); [ln(f, q((s * 26, -160), (s * 44, -116), (s * 30 + 24, -98)), "#4a5560", 21) for s in (-1, 1)]; rc(f, 380, 1282, 960, 1300, "#8a5a34"); [rc(f, x, 1300, x + 18, YER + 8, "#6b4024") for x in (400, 922)]; el(f, 560, 1262, 12, 12, _TEN); el(f, 610, 1262, 12, 12, _TEN)
    X, Y = 760, 1222; [ln(f, [(X + 46 * math.cos(a), Y + 46 * math.sin(a)), (X + 14 * math.cos(a + .6), Y + 14 * math.sin(a + .6))], gm, 4) for a in [i * math.pi / 6 for i in range(12)]]; [(el(f, X + 46 * math.cos(a), Y + 46 * math.sin(a), 11, 11, gm), el(f, X + 46 * math.cos(a), Y + 46 * math.sin(a), 6, 6, kc)) for a in [i * math.pi / 6 for i in range(12)]]; el(f, X, Y, 16, 16, gm); el(f, X, Y, 8, 8, "#2f7f88"); rc(f, X - 4, Y + 54, X + 4, 1282, "#6b4024"); ln(f, [(610, 1262), (690, 1236)], gm, 3); rc(f, 880, 1252, 906, 1282, "#c98a2b"); pg(f, [(884, 1252), (893, 1226), (902, 1252)], "#ffc247"); return [Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_manastir(p, t):
    """Sarı taştan manastır, çan kulesi ve bağlar."""
    b, e, k = _orta(p, t, 1300); m = karis(rgb("#dcb878"), rgb(k), .22); rc(e, 240, 1190, 1000, 1402, m); rc(e, 230, 1178, 1010, 1194, karis(rgb(m), rgb("#ffffff"), .15)); rc(e, 380, 1110, 620, 1190, m); kubbe(e, 500, 1114, 84, karis(rgb(m), rgb("#a3602c"), .25)); rc(e, 770, 1040, 860, 1190, m); [kemer(e, x, 1070, 1130, 15, p[6]) for x in (794, 836)]; pg(e, [(762, 1040), (815, 990), (868, 1040)], karis(rgb(m), rgb("#a3602c"), .25)); [(rc(e, x - 2, y, x + 2, y + 30, "#4a3a2a"), rc(e, x - 9, y + 8, x + 9, y + 12, "#4a3a2a")) for x, y in ((815, 962), (500, 1014))]
    [kemer(e, x, 1240, 1330, 24, _k(p, 2)) for x in range(300, 960, 92) if x != 576]; kemer(e, 620, 1230, 1402, 48, p[6]); c, f, kc = _yer(p, t); r = random.Random(t); [(ln(f, [(x, YER + 6), (x + 3, YER - 28)], "#6b4024", 5), el(f, x, YER - 38, 24, 17, "#4f7a3a"), [el(f, x + r.randint(-14, 14), YER - 32 + r.randint(-6, 8), 4, 5, "#7a3a6a") for _ in range(4)]) for x in list(range(40, 520, 66)) + list(range(740, AW, 66))]; [(ln(f, [(x, YER + 8), (x, YER - 12)], "#4f7a3a", 3), el(f, x, YER - 16, 6, 8, "#9a6ab8")) for x in range(530, 740, 22) if not 575 < x < 665]; return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 7), Katman(bitir(c), 14)]
def s_ayasofyatr(p, t):
    """Deniz kıyısında kubbeli taş kilise ve kulesi, arkada yeşil dağlar."""
    b, e, k = _orta(p, t, 1270); ds = karis(rgb("#2f6a4a"), rgb(k), .35); pg(e, [(0, 1290), (0, 1130), (160, 1050), (330, 1160), (520, 1060), (720, 1180), (930, 1080), (1240, 1200), (1240, 1290)], ds); su(e, 1290, rgb(_u(p, 1, 0)), rgb(p[2]), t); c, f, kc = _yer(p, t); m = "#d9cbaa"; cr = "#a3563a"; tp = karis(rgb("#3f6a42"), rgb(kc), .3); pg(f, [(0, YER + 10), (0, 1370), (300, 1346), (900, 1346), (1240, 1376), (1240, YER + 10)], tp)
    rc(f, 380, 1226, 760, 1350, m); pg(f, [(366, 1228), (430, 1190), (710, 1190), (774, 1228)], cr); rc(f, 510, 1120, 630, 1192, m); pg(f, [(496, 1122), (570, 1066), (644, 1122)], cr); [kemer(f, x, 1138, 1182, 9, "#3a2a20") for x in (532, 570, 608)]; rc(f, 330, 1262, 384, 1350, m); pg(f, [(322, 1264), (357, 1232), (392, 1264)], cr); [kemer(f, x, 1256, 1350, 24, "#3a2a20") for x in (450, 690)]; kemer(f, 570, 1244, 1350, 34, p[6]); rc(f, 850, 1080, 926, 1350, m); pg(f, [(838, 1082), (888, 1028), (938, 1082)], cr); [kemer(f, 888, y, y + 44, 13, "#3a2a20") for y in (1106, 1186, 1266)]; return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 12)]
def s_sumela(p, t):
    """Sarp kayalığa yapışmış manastır ve çam ormanı."""
    b, e, k = _orta(p, t, 1330); ky = karis(rgb("#8a7a6a"), rgb(k), .4); pg(e, [(140, 1402), (200, 1010), (330, 900), (640, 860), (930, 910), (1060, 1040), (1110, 1402)], ky); r = random.Random(t); [ln(e, [(x, 900 + r.randint(0, 80)), (x + r.randint(-26, 26), 1330)], karis(rgb(ky), rgb("#000000"), .14), 7) for x in range(240, 1060, 62)]; pg(e, [(330, 1130), (420, 1060), (860, 1060), (930, 1130), (930, 1160), (330, 1160)], karis(rgb(ky), rgb("#000000"), .4)); m = "#e4dcc8"
    x = 350
    for w, h in ((92, 104), (80, 128), (104, 96), (86, 134), (110, 110), (84, 90)): rc(e, x, 1210 - h, x + w, 1250, karis(rgb(m), rgb(k), .15 + .08 * (h % 3))); pg(e, [(x - 6, 1212 - h), (x + w / 2, 1190 - h), (x + w + 6, 1212 - h)], "#a3563a"); [rc(e, x + u, y, x + u + 13, y + 20, p[6]) for u in range(12, w - 14, 25) for y in range(1226 - h, 1226, 36)]; x += w + 2
    ln(e, [(910, 1250), (1000, 1300), (960, 1352), (1060, 1402)], "#cfc4ac", 9); c, f, kc = _yer(p, t); [(rc(f, x - 6, YER - 40, x + 6, YER + 8, "#4a3020"), [pg(f, [(x - a, YER - 26 - i * 44), (x + a, YER - 26 - i * 44), (x, YER - 96 - i * 44)], karis(rgb("#2f6a4a"), rgb(kc), .25 + .1 * (x // 60 % 2))) for i, a in enumerate((52, 42, 30))]) for x in list(range(20, 420, 74)) + list(range(860, 1250, 74))]; s, n = tuval(); [el(n, x, y, a, 16, karis(rgb("#e9eef2"), rgb(p[1]), .4)) for x, y, a in ((200, 1090, 170), (1060, 1180, 200), (640, 1300, 210))]; return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 7), Katman(bitir(s), 26, 3), Katman(bitir(c), 14)]
def s_surbazalt(p, t):
    """Kara taş surlar ve burçlar, altında bahçeler ve Dicle."""
    b, e, k = _orta(p, t, 1270); m = karis(rgb("#4a4a50"), rgb(k), .25); mm = karis(rgb(m), rgb("#ffffff"), .08); rc(e, 0, 1140, AW, 1330, m); [rc(e, x, 1120, x + 28, 1144, m) for x in range(0, AW, 56)]
    for x in (150, 480, 810, 1120): rc(e, x - 66, 1080, x + 66, 1340, mm); el(e, x, 1340, 66, 16, mm); [rc(e, x - 66 + 38 * i, 1060, x - 44 + 38 * i, 1084, mm) for i in range(4)]; rc(e, x - 66, 1150, x + 66, 1168, "#c9b48a"); [ln(e, [(x - 54 + 18 * i, 1154), (x - 46 + 18 * i, 1164)], "#4a4a50", 4) for i in range(7)]; [kemer(e, x + u, 1200, 1244, 10, p[6]) for u in (-30, 30)]
    kemer(e, 315, 1210, 1336, 40, p[6]); c, f = tuval(); r = random.Random(t); kc = _k(p, 2); rc(f, 0, 1326, AW, H, karis(rgb("#3f6a3a"), rgb(kc), .35)); [rc(f, 0, 1334 + 18 * i, AW, 1340 + 18 * i, karis(rgb("#6a9a4a"), rgb(kc), .3)) for i in range(4)]; [(rc(f, x - 5, 1290, x + 5, 1350, "#6b4024"), el(f, x, 1282, r.randint(26, 36), 28, karis(rgb("#4f8a4a"), rgb(kc), .15))) for x in range(40, AW, 118)]; su(f, 1412, rgb(_u(p, 1, 0)), rgb(p[2]), t); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 7), Katman(bitir(c), 14)]
def s_taskopru(p, t):
    """Nehrin üstünde çok gözlü taş köprü."""
    b, e, k = _orta(p, t, 1280); c, f = tuval(); kc = _k(p, 2); su(f, 1330, rgb(_u(p, 1, 0)), rgb(p[2]), t); m = karis(rgb("#7a7066"), rgb(kc), .15); m2 = karis(rgb(m), rgb("#ffffff"), .12); P = lambda x: 1236 - 44 * math.sin(math.pi * max(0, min(1, x / AW))); X = list(range(0, AW + 1, 20)); pg(f, [(x, P(x)) for x in X] + [(AW, 1386), (0, 1386)], m); su_c = _u(p, 1, 0)
    for i in range(10): x = 68 + 122 * i; h = 1290 - 18 * math.sin(math.pi * x / AW); pg(f, [(x - 42, 1390)] + [(x - 42 * math.cos(a), h + 26 - 46 * math.sin(a)) for a in [j * math.pi / 12 for j in range(13)]] + [(x + 42, 1390)], p[1]); rc(f, x - 42, 1358, x + 42, 1392, su_c); pg(f, [(x + 48, 1392), (x + 61, 1330), (x + 74, 1392)], m2)
    ln(f, [(x, P(x)) for x in X], m2, 12); kisi(f, 380, P(380) - 4, .62, kc, "sarik", "", "#c98a2b", 1); kisi(f, 850, P(850) - 4, .62, kc, "kadin", "", "#a3392d", -1); el(f, 610, P(610) - 26, 34, 17, "#4a3a30"); [rc(f, 610 + u, P(610) - 22, 616 + u, P(610) - 2, "#4a3a30") for u in (-26, -14, 12, 24)]; pg(f, [(638, P(610) - 34), (664, P(610) - 54), (672, P(610) - 40), (648, P(610) - 20)], "#4a3a30"); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def _mozaik(f, x0, y0, w, h, t, kus=1):
    r = random.Random(t); C = ("#e4dcc8", "#c99a6a", "#a3392d", "#2f5f7a", "#4a3a30", "#7a9a7a"); rc(f, x0, y0, x0 + w, y0 + h, "#8a7a6a"); s = 13
    for j in range(int(h // s)):
        for i in range(int(w // s)):
            n, d = int(w // s), int(h // s); kn = min(i, n - 1 - i, j, d - 1 - j); cc = C[2] if kn == 0 else C[0] if kn == 1 else (C[3] if (i + j) % 4 < 2 else C[0]) if kn == 2 else C[4] if kn == 3 else C[0]; u, v = (i - n / 2 + .5) / (n / 2 - 4), (j - d / 2 + .5) / (d / 2 - 4)
            if kn > 3 and kus: g = u * u * 1.0 + v * v; cc = C[3] if .62 < g < .8 else C[1] if g < .62 and (abs(u) < .2 and abs(v) < .55 or abs(v) < .22 and abs(u) < .6) else C[2] if g < .62 and abs(abs(u) - abs(v)) < .16 else C[5] if g < .62 and r.random() < .22 else C[0]
            rc(f, x0 + i * s + 1, y0 + j * s + 1, x0 + i * s + s - 1, y0 + j * s + s - 1, karis(rgb(cc), rgb("#000000"), r.uniform(0, .14)))
def s_mozaikkazi(p, t):
    """Yükselen suyun kıyısında mozaik kurtaran arkeologlar."""
    b, e, k = _orta(p, t, 1290); su(e, 1290, rgb(_u(p, 1, 0)), rgb(p[2]), t); rc(e, 880, 1230, 1240, 1292, karis(rgb("#9aa3ab"), rgb(k), .4)); [ln(e, [(x, 1232), (x, 1290)], k, 4) for x in range(900, 1240, 44)]; c, f, kc = _yer(p, t); tp = karis(rgb("#9a7448"), rgb(kc), .3); pg(f, [(0, YER + 10), (0, 1290), (150, 1300), (230, 1360), (1010, 1360), (1090, 1306), (1240, 1296), (1240, YER + 10)], tp); _mozaik(f, 330, 1200, 560, 170, t); m = "#e4dcc8"; [(rc(f, x, 1220, x + 34, 1366, m), rc(f, x - 8, 1210, x + 42, 1224, "#b8ab8f")) for x in (270, 916)]
    for x, s, cc in ((180, 1, "#c98a2b"), (1060, -1, "#2f7f88")): kisi(f, x, YER - 60 if 0 else 1352, 1.1, "#8a6a44", "sac", "", None, s); pg(f, [(x - 26, 1140), (x + 26, 1140), (x + 15, 1118), (x - 15, 1118)], cc)
    return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 12)]
def s_mozaikmuze(p, t):
    """Müzede dev mozaiğe bakan ziyaretçiler."""
    b, e, k = _oda(p, t); rc(e, 0, 1000, AW, 1402, karis(rgb("#1c1c24"), rgb(k), .5)); [pg(e, [(x - 12, 1000), (x + 12, 1000), (x + 110, 1200), (x - 110, 1200)], karis(rgb("#ffe7a0"), rgb(k), .78)) for x in (400, 620, 840)]; _mozaik(e, 280, 1040, 680, 260, t); c, f, kc = _yer(p, t); [rc(f, x, 1330, x + 8, YER + 6, "#c98a2b") for x in (250, 490, 740, 980)]; ln(f, [(254, 1338), (370, 1352), (494, 1338), (616, 1352), (744, 1338), (860, 1352), (984, 1338)], "#a3392d", 7); [kisi(f, x, YER + 10, z, kc, tp, "", rn, s) for x, z, tp, rn, s in ((130, 1.2, "sac", None, 1), (430, 1.15, "kadin", "#c98a2b", 1), (530, .8, "cocuk", None, 1), (1090, 1.2, "sac", None, -1))]; return [Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_vankale(p, t):
    """Göl kıyısında uzun kaya kütlesi üstündeki kale."""
    b, e, k = _orta(p, t, 1300); [pg(e, [(x - 150, 1300), (x, 1120), (x + 150, 1300)], k) for x in (120, 1120)]; [pg(e, [(x - 40, 1168), (x, 1120), (x + 40, 1168), (x + 14, 1156), (x - 12, 1170)], "#dfe6ea") for x in (120, 1120)]; su(e, 1300, rgb(karis(rgb("#2f7f98"), rgb(_u(p, 1, 0)), .4)), rgb(p[2]), t); c, f, kc = _yer(p, t); m = karis(rgb("#9a8a72"), rgb(kc), .25); pg(f, [(130, YER + 8), (190, 1290), (290, 1200), (430, 1170), (760, 1160), (930, 1210), (1030, 1300), (1090, YER + 8)], m); r = random.Random(t); [ln(f, [(x, 1220 + r.randint(0, 50)), (x + r.randint(-20, 20), YER)], karis(rgb(m), rgb("#000000"), .16), 6) for x in range(230, 1040, 58)]; m2 = karis(rgb("#cfae7a"), rgb(kc), .12)
    rc(f, 330, 1106, 850, 1176, m2); [rc(f, x, 1090, x + 24, 1110, m2) for x in range(330, 840, 46)]; [(rc(f, x, 1064, x + 66, 1180, m2), [rc(f, x + 24 * i, 1048, x + 16 + 24 * i, 1066, m2) for i in range(3)]) for x in (330, 560, 784)]; [kemer(f, x, 1270, 1320, 18, "#2a1f18") for x in (430, 520, 700)]; [[ln(f, [(600 + 9 * j, 1262 + 10 * i), (606 + 9 * j, 1262 + 10 * i)], "#4a3a2a", 3) for j in range(6)] for i in range(5)]; return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_kanal(p, t):
    """Dağ eteğinden akan taş su kanalı, kavaklar ve bahçeler."""
    b, e, k = _orta(p, t, 1290); [pg(e, [(x - 190, 1310), (x, y), (x + 190, 1310)], k) for x, y in ((230, 1070), (980, 1040))]; [pg(e, [(x - 46, y + 50), (x, y), (x + 46, y + 50), (x + 16, y + 40), (x - 14, y + 54)], "#dfe6ea") for x, y in ((230, 1070), (980, 1040))]; [(rc(e, x - 4, 1240, x + 4, 1402, karis(rgb("#6b4024"), rgb(k), .4)), el(e, x, 1210, 20, 86, karis(rgb("#4f8a4a"), rgb(k), .35))) for x in range(40, AW, 92)]; c, f, kc = _yer(p, t); m = karis(rgb("#a8987e"), rgb(kc), .15); sc = "#4fa0b8"
    pg(f, [(0, 1300), (420, 1320), (800, 1300), (1240, 1330), (1240, YER + 8), (0, YER + 8)], m); pg(f, [(0, 1304), (420, 1324), (800, 1304), (1240, 1334), (1240, 1360), (800, 1330), (420, 1350), (0, 1330)], sc); [ln(f, [(x, 1318 + 9 * math.sin(x / 190)), (x + 44, 1319 + 9 * math.sin((x + 44) / 190))], "#dff0f4", 4) for x in range(20, AW, 96)]; [ln(f, [(x + (j % 2) * 42, 1352 + 16 * j), (x + (j % 2) * 42 + 70, 1352 + 16 * j)], karis(rgb(m), rgb("#000000"), .22), 3) for j in range(3) for x in range(-20, AW, 84)]; _ada(f, 300, 1312, 1.15, "#a3602c"); el(f, 350, 1290, 15, 18, "#b8653a"); _ada(f, 900, 1306, 1.05, "#c98a2b", s=-1); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_vankedi(p, t):
    """Göl kenarında bir gözü mavi, bir gözü kehribar beyaz kedi."""
    b, e, k = _orta(p, t, 1290); [pg(e, [(x - 170, 1300), (x, 1130), (x + 170, 1300)], k) for x in (160, 1080)]; su(e, 1296, rgb(karis(rgb("#2f7f98"), rgb(_u(p, 1, 0)), .4)), rgb(p[2]), t); c, f, kc = _yer(p, t); w = "#f6f3ec"; g2 = "#ddd6c8"; X, Y = 620, YER + 8; [el(f, X + 90 + 120 * math.sin(a), Y - 104 + 84 * math.cos(a), 18, 18, w) for a in [i * 2.7 / 60 for i in range(61)]]; el(f, X, Y - 92, 118, 104, w); el(f, X, Y - 150, 82, 70, w); [el(f, X + u, Y - 14, 34, 18, w) for u in (-52, 52)]; [ln(f, [(X + u, Y - 20), (X + u, Y - 6)], g2, 4) for u in (-62, -42, 42, 62)]; hy = Y - 240; [pg(f, [(X + s * 26, hy - 56), (X + s * 88, hy - 108), (X + s * 92, hy - 20)], w) for s in (-1, 1)]; [pg(f, [(X + s * 44, hy - 58), (X + s * 78, hy - 88), (X + s * 80, hy - 36)], "#e8b8a8") for s in (-1, 1)]; el(f, X, hy, 98, 84, w)
    for s, cc in ((-1, "#3f9ad0"), (1, "#e0a030")): el(f, X + s * 40, hy - 6, 23, 22, cc); el(f, X + s * 40, hy - 6, 7, 18, "#17141c"); el(f, X + s * 40 - 6, hy - 14, 5, 5, "#ffffff")
    pg(f, [(X - 11, hy + 26), (X + 11, hy + 26), (X, hy + 38)], "#d98a7a"); [ln(f, [(X, hy + 38), (X + s * 9, hy + 48), (X + s * 20, hy + 46)], "#8a7a6a", 4) for s in (-1, 1)]; [ln(f, [(X + s * 44, hy + 28 + d), (X + s * 124, hy + 20 + d * 2.4)], g2, 3) for s in (-1, 1) for d in (0, 9)]; return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def _karkat(t):
    s, n = tuval(); r = random.Random(t + 5); [el(n, r.uniform(0, AW), r.uniform(860, 1500), a, a, "#f3f6f8") for a in [r.uniform(2.5, 6) for _ in range(120)]]; return s
def s_baltik(p, t):
    """Karlı caddede taş Baltık yapıları ve atlı kızak."""
    b, e, k = _orta(p, t, 1330); c, f, kc = _yer(p, t); r = random.Random(t)
    for x, w, h, cc in ((-40, 330, 230, "#8a7f78"), (310, 420, 280, "#9a8a7a"), (750, 330, 220, "#7f858a"), (1100, 240, 250, "#8a7a6a")):
        m = karis(rgb(cc), rgb(_k(p, 1)), .25); y = YER - h; m2 = karis(rgb(m), rgb("#ffffff"), .2); rc(e, x, y, x + w, 1402, m); rc(e, x - 8, y - 12, x + w + 8, y + 4, m2); rc(e, x - 8, y - 22, x + w + 8, y - 10, "#eef2f5"); pg(e, [(x + w / 2 - 70, y - 20), (x + w / 2, y - 66), (x + w / 2 + 70, y - 20)], m); ln(e, [(x + w / 2 - 74, y - 20), (x + w / 2, y - 68), (x + w / 2 + 74, y - 20)], "#eef2f5", 9); [rc(e, u, y, u + 12, 1402, m2) for u in range(int(x), int(x + w), max(70, int(w // 4)))]; [(rc(e, u, v, u + 28, v + 56, p[6]), rc(e, u - 5, v - 9, u + 33, v - 2, m2), rc(e, u + 12, v, u + 16, v + 56, m)) for u in range(int(x) + 30, int(x + w) - 34, max(70, int(w // 4))) for v in range(int(y) + 34, 1330, 104)]
    rc(f, 0, YER - 8, AW, H, karis(rgb("#dfe6ea"), rgb(kc), .3)); at = kc; X, Y = 760, YER + 14; el(f, X, Y - 92, 78, 38, at); [ln(f, [(X + a, Y - 74), (X + a + d, Y - 38), (X + a + d2, Y)], at, 12) for a, d, d2 in ((-60, -10, -26), (-44, 10, 2), (46, 24, 18), (60, 34, 56))]; pg(f, [(X + 44, Y - 108), (X + 98, Y - 186), (X + 142, Y - 170), (X + 148, Y - 146), (X + 112, Y - 142), (X + 80, Y - 78)], at); pg(f, [(X + 98, Y - 184), (X + 102, Y - 206), (X + 114, Y - 182)], at); ln(f, [(X - 76, Y - 100), (X - 112, Y - 48)], at, 10); [ln(f, [(X + 40, Y - 96 + d), (X - 190, Y - 60 + d)], "#6b4024", 5) for d in (0, 14)]
    pg(f, [(X - 420, Y - 96), (X - 390, Y - 44), (X - 210, Y - 44), (X - 184, Y - 78), (X - 216, Y - 70), (X - 370, Y - 70)], "#a3262e"); ln(f, [(X - 420, Y - 10), (X - 210, Y - 10), (X - 176, Y - 26), (X - 178, Y - 44)], "#c98a2b", 8); [ln(f, [(X - u, Y - 44), (X - u, Y - 12)], "#c98a2b", 6) for u in (370, 240)]; [_kafa(f, X - u, Y - 138, .95, "kalpak", cc) for u, cc in ((340, "#22304a"), (264, "#5a3a2a"))]; return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 7), Katman(bitir(c), 14), Katman(bitir(_karkat(t)), 40, 6)]
def s_karskilise(p, t):
    """Karlı kale altında külah kubbeli taş yapı."""
    b, e, k = _orta(p, t, 1310); pg(e, [(520, 1320), (680, 1130), (820, 1080), (1130, 1080), (1240, 1130), (1240, 1320)], k); km = karis(rgb("#6a6058"), rgb(k), .4); rc(e, 800, 1020, 1160, 1090, km); [rc(e, x, 1002, x + 26, 1024, km) for x in range(800, 1150, 52)]; [rc(e, x, 984, x + 60, 1090, km) for x in (800, 1100)]; ln(e, [(690, 1130), (820, 1084), (1130, 1084), (1240, 1132)], "#e4eaee", 9); c, f, kc = _yer(p, t); m = karis(rgb("#7a6a5c"), rgb(kc), .1); m2 = karis(rgb(m), rgb("#ffffff"), .14)
    rc(f, 220, 1240, 580, YER + 8, m); [kubbe(f, x, 1246, 70, m2) for x in (264, 536)]; rc(f, 290, 1130, 510, 1250, m2); [rc(f, x, 1130, x + 8, 1250, m) for x in range(290, 510, 36)]; [kemer(f, x, 1156, 1214, 10, p[6]) for x in (326, 400, 474)]; pg(f, [(272, 1132), (400, 990), (528, 1132)], m); pg(f, [(336, 1062), (400, 990), (464, 1062), (430, 1050), (400, 1066), (370, 1052)], "#eef2f5"); kemer(f, 400, 1280, YER + 8, 36, p[6]); rc(f, 220, 1234, 290, 1244, "#eef2f5"); rc(f, 510, 1234, 580, 1244, "#eef2f5"); rc(f, 0, YER - 2, AW, H, karis(rgb("#dfe6ea"), rgb(kc), .3)); [kisi(f, x, YER + 12, 1.0, kc, "kalpak", "", "#5a4a3a", s) for x, s in ((690, -1), (780, -1))]; return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13), Katman(bitir(_karkat(t)), 40, 6)]
def s_kordonbugun(p, t):
    """Bugünkü sahil: saat kulesi, palmiyeler, vapur ve gezinen insanlar."""
    b, e, k = _orta(p, t, 1270); su(e, 1270, rgb(_u(p, 1, 0)), rgb(p[2]), t); pg(e, [(60, 1296), (430, 1296), (390, 1336), (100, 1336)], "#f1e9d6"); rc(e, 130, 1258, 340, 1298, "#d9cbaa"); [rc(e, x, 1268, x + 20, 1286, "#22304a") for x in range(144, 330, 34)]; rc(e, 210, 1214, 246, 1260, "#c98a2b"); [ln(e, [(x - 18, y - 8), (x, y), (x + 18, y - 8)], "#f6f1e6", 5) for x, y in ((420, 1130), (490, 1090), (120, 1110), (930, 1100))]
    c, f, kc = _yer(p, t); m = "#d9cbaa"; m2 = "#b8a888"; X = 640; rc(f, X - 74, 1290, X + 74, YER + 8, m); [kemer(f, X + u, 1306, YER + 8, 20, kc) for u in (-44, 0, 44)]; rc(f, X - 84, 1280, X + 84, 1292, m2); rc(f, X - 40, 1140, X + 40, 1282, m); kemer(f, X, 1190, 1268, 22, p[6]); rc(f, X - 48, 1130, X + 48, 1142, m2); rc(f, X - 32, 1046, X + 32, 1132, m); el(f, X, 1090, 23, 23, "#f6f1e6"); ln(f, [(X, 1090), (X, 1075)], "#2a1a16", 4); ln(f, [(X, 1090), (X + 11, 1094)], "#2a1a16", 4); kubbe(f, X, 1050, 30, m2); ln(f, [(X, 1024), (X, 996)], "#c98a2b", 5)
    [(rc(f, x - 6, 1160, x + 6, YER + 6, "#6b4024"), [pg(f, [(x, 1162), (x + s * a, 1158 + d), (x + s * a * 1.25, 1184 + d * 2), (x + s * 14, 1180)], "#3f7a4a") for s in (-1, 1) for a, d in ((62, -22), (72, 14))]) for x in (300, 1010)]; kisi(f, 180, YER + 8, 1.12, "#2f5f7a", "sac", "", None, 1); _kadin(f, 450, YER + 8, 1.0, "#c98a2b", "#22304a"); _kadin(f, 800, YER + 8, 1.0, "#f3ede0", "#a3392d", sac="#8a5a34"); kisi(f, 885, YER + 8, 1.12, "#4a5560", "sac", "", None, -1); _spor(f, 1140, YER + 8, .72, "#c8434a", "#22304a", (((-22, -166), (-34, -130), (-30, -100)), ((22, -166), (36, -132), (34, -102))), (((-12, -64), (-13, -34), (-13, -6)), ((12, -64), (13, -34), (13, -6)))); return [Katman(bitir(_uzak(p, t, 1180)), 3), Katman(bitir(b), 7), Katman(bitir(c), 13)]
SEHIR2 = 1                                                                   # Şehirlerin hikâyeleri 10-18
def s_urfaadami(p, t):
    """Taş kaide üstünde, gözleri koyu taştan, elleri önde kavuşmuş kadim heykel."""
    b, e, k = _oda(p, t); rc(e, 0, 1000, AW, 1402, karis(rgb("#1c1c24"), rgb(k), .5)); pg(e, [(600, 1000), (640, 1000), (820, 1402), (420, 1402)], karis(rgb("#ffe7a0"), rgb(k), .72)); c, f, kc = _yer(p, t); m = "#d8c29a"; g2 = "#b89f74"; X = 620; rc(f, X - 110, 1346, X + 110, YER + 8, "#4a4a50"); rc(f, X - 122, 1336, X + 122, 1350, "#6a6a70"); pg(f, [(X - 62, 1336), (X - 76, 1180), (X - 56, 1124), (X + 56, 1124), (X + 76, 1180), (X + 62, 1336)], m); el(f, X, 1066, 48, 60, m); [(el(f, X + s * 20, 1056, 16, 13, g2), el(f, X + s * 20, 1056, 10, 8, "#1c1714")) for s in (-1, 1)]; pg(f, [(X - 7, 1062), (X + 7, 1062), (X + 10, 1090), (X - 10, 1090)], g2)
    ln(f, [(X - 46, 1132), (X, 1162), (X + 46, 1132)], g2, 6); ln(f, [(X - 44, 1144), (X, 1176), (X + 44, 1144)], g2, 6); [ln(f, [(X + s * 66, 1164), (X + s * 60, 1240), (X + s * 14, 1270)], g2, 20) for s in (-1, 1)]; [ln(f, [(X + s * 14, 1262 + 8 * i), (X + s * 2, 1264 + 8 * i)], m, 4) for s in (-1, 1) for i in range(3)]; [kisi(f, x, YER + 10, z, kc, tp, "", rn, s) for x, z, tp, rn, s in ((230, 1.2, "sac", None, 1), (330, .8, "cocuk", None, 1), (1000, 1.15, "kadin", "#c98a2b", -1))]; return [Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_balikligol(p, t):
    """Kemerli cami önünde balık dolu havuz."""
    b, e, k = _orta(p, t, 1290); m = karis(rgb("#dcc08a"), rgb(k), .22); rc(e, 830, 1150, 900, 1300, karis(rgb(m), rgb("#000000"), .2)) if False else None; [(rc(e, x, 1010, x + 30, 1180, karis(rgb("#a89878"), rgb(k), .4)), pg(e, [(x - 6, 1012), (x + 36, 1012), (x + 30, 994), (x, 994)], karis(rgb("#a89878"), rgb(k), .3))) for x in (980, 1070)]; pg(e, [(820, 1300), (900, 1180), (1240, 1160), (1240, 1300)], karis(rgb("#8a7a5a"), rgb(k), .5)); rc(e, 60, 1150, 820, 1320, m); [kemer(e, x, 1186, 1320, 34, _k(p, 2)) for x in range(110, 800, 82)]; [kubbe(e, x, 1154, 46, karis(rgb(m), rgb("#6a7a7a"), .4)) for x in (250, 370, 490)]; minare(e, 700, 1160, 200, m, 24)
    c, f = tuval(); kc = _k(p, 2); st = karis(rgb("#cfb98a"), rgb(kc), .15); rc(f, 0, 1312, AW, 1336, st); su(f, 1334, rgb(karis(rgb("#2f8a86"), rgb(_u(p, 1, 0)), .35)), rgb(p[2]), t); r = random.Random(t)
    for _ in range(17): x, y, s, z = r.uniform(60, 1180), r.uniform(1372, 1560), r.choice((-1, 1)), r.uniform(.8, 1.25); cc = r.choice(("#4a5a4a", "#5a6a52", "#c98a2b", "#3a4a42")); el(f, x, y, 32 * z, 11 * z, cc); pg(f, [(x - s * 26 * z, y), (x - s * 50 * z, y - 12 * z), (x - s * 50 * z, y + 12 * z)], cc); el(f, x + s * 20 * z, y - 2, 2.5, 2.5, "#f3ede0")
    return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 14)]
def s_harran(p, t):
    """Ovada arı kovanı biçimli kerpiç evler ve yıkık kule."""
    b, e, k = _orta(p, t, 1320); m0 = karis(rgb("#c9a06a"), rgb(k), .5); rc(e, 940, 1080, 1000, 1402, m0); pg(e, [(934, 1082), (950, 1060), (968, 1078), (986, 1056), (1006, 1084)], m0); [pg(e, [(x - 50, 1402)] + [(x + 50 * math.cos(a), 1330 - 90 * math.sin(a)) for a in [math.pi - i * math.pi / 12 for i in range(13)]] + [(x + 50, 1402)], m0) for x in (60, 170, 1110, 1210)]; c, f, kc = _yer(p, t)
    for i, (x, w, h) in enumerate(((240, 84, 190), (400, 92, 230), (570, 88, 205), (740, 94, 235), (900, 82, 185))):
        m = karis(rgb("#cfa66e"), rgb(kc), .08 + .08 * (i % 2)); rc(f, x - w, YER - 74, x + w, YER + 8, m); pts = [(x + w * .94 * math.cos(a) ** 1.0 * (1 if True else 1), YER - 70 - (h - 70) * math.sin(a) ** .8) for a in [i2 * math.pi / 2 / 10 for i2 in range(11)]]; pg(f, [(2 * x - u, v) for u, v in pts] + pts[::-1], m); [ln(f, [(x - w * .94 * math.cos(a), YER - 70 - (h - 70) * math.sin(a) ** .8), (x + w * .94 * math.cos(a), YER - 70 - (h - 70) * math.sin(a) ** .8)], karis(rgb(m), rgb("#000000"), .12), 3) for a in (.25, .5, .75, 1.0, 1.2)]; kemer(f, x, YER - 66, YER + 8, 20, "#3a2a1c" if i % 2 else p[6])
    kisi(f, 1070, YER + 8, 1.05, kc, "sarik", "", "#a3392d", -1); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_kaleici(p, t):
    """Falez üstünde kırmızı damlı evler, yivli minare ve yat limanı."""
    b, e, k = _orta(p, t, 1270); [pg(e, [(x - 210, 1290), (x, y), (x + 210, 1290)], k) for x, y in ((150, 1080), (480, 1050), (1120, 1070))]; su(e, 1290, rgb(karis(rgb("#2f8a9a"), rgb(_u(p, 1, 0)), .4)), rgb(p[2]), t); c, f = tuval(); kc = _k(p, 2); fl = karis(rgb("#b8a07a"), rgb(kc), .25); pg(f, [(0, 1420), (0, 1220), (420, 1212), (700, 1230), (760, 1300), (770, 1420)], fl); r = random.Random(t); [ln(f, [(x, 1236 + r.randint(0, 20)), (x + r.randint(-14, 14), 1410)], karis(rgb(fl), rgb("#000000"), .14), 6) for x in range(24, 740, 46)]; x = 10
    while x < 660: w = r.randint(74, 104); h = r.randint(60, 104); m = karis(rgb("#efe3c6"), rgb(kc), r.uniform(.05, .18)); y = 1226; rc(f, x, y - h, x + w, y, m); pg(f, [(x - 8, y - h), (x + w / 2, y - h - 32), (x + w + 8, y - h)], "#a3492d"); [rc(f, x + u, y - h + 16, x + u + 14, y - h + 38, "#4a3a2a") for u in range(14, w - 18, 27)]; x += w + 5
    X = 430; tg = "#a3563a"; rc(f, X - 26, 1130, X + 26, 1222, "#d9cbaa"); [rc(f, X - 24 + 8 * i, 940, X - 18 + 8 * i, 1132, tg if i % 2 else "#8a4530") for i in range(6)]; rc(f, X - 24, 940, X + 24, 1132, tg); [rc(f, X - 21 + 11 * i, 944, X - 16 + 11 * i, 1130, "#c97a5a") for i in range(4)]; rc(f, X - 32, 928, X + 32, 944, "#d9cbaa"); rc(f, X - 13, 880, X + 13, 930, tg); pg(f, [(X - 17, 882), (X, 838), (X + 17, 882)], "#4a5a60")
    for x2, z, cc in ((860, 1.2, "#f3ede0"), (1050, 1, "#a3392d"), (960, .8, "#f3ede0")): y = 1400 if z > 1 else 1372; pg(f, [(x2 - 80 * z, y - 20), (x2 + 80 * z, y - 20), (x2 + 54 * z, y + 16 * z), (x2 - 60 * z, y + 16 * z)], cc); ln(f, [(x2, y - 20), (x2, y - 180 * z)], "#6b4024", 6); pg(f, [(x2 + 6, y - 172 * z), (x2 + 64 * z, y - 34), (x2 + 6, y - 34)], "#f6f1e6")
    s2, n = tuval(); su(n, 1412, rgb(karis(rgb("#2f8a9a"), rgb(kc), .45)), rgb(p[2]), t + 3); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13), Katman(bitir(s2), 18, 3)]
def s_uckapi(p, t):
    """Üç kemerli mermer kapı ve iki yanında kuleler."""
    b, e, k = _orta(p, t, 1310); [(rc(e, x - 5, 1200, x + 5, 1402, k), [pg(e, [(x, 1202), (x + s * a, 1200 + d), (x + s * a * 1.25, 1224 + d * 2), (x + s * 14, 1220)], karis(rgb("#3f7a4a"), rgb(k), .35)) for s in (-1, 1) for a, d in ((56, -20), (66, 12))]) for x in (60, 1180)]; c, f, kc = _yer(p, t); m = "#ece4d2"; g2 = "#c4b698"; ks = karis(rgb("#a8916a"), rgb(kc), .1)
    for x in (110, 960): rc(f, x, 1090, x + 170, YER + 8, ks); [rc(f, x + 34 * i, 1070, x + 22 + 34 * i, 1094, ks) for i in range(5)]; [ln(f, [(x, y), (x + 170, y)], karis(rgb(ks), rgb("#000000"), .15), 3) for y in range(1120, YER, 38)]
    rc(f, 290, 1110, 950, YER + 8, m); [(kemer(f, x, 1176, YER + 8, 70, p[6]), [ln(f, [(x + 82 * math.cos(a), 1240 - 74 * math.sin(a)) for a in [i * math.pi / 14 for i in range(15)]], g2, 7)]) for x in (400, 620, 840)]; rc(f, 278, 1090, 962, 1116, g2); rc(f, 268, 1076, 972, 1092, m); [(rc(f, x - 12, 1130, x + 12, YER, "#f6f1e6"), pg(f, [(x - 18, 1130), (x + 18, 1130), (x + 12, 1150), (x - 12, 1150)], g2), rc(f, x - 18, YER - 16, x + 18, YER + 8, g2)) for x in (304, 510, 730, 936)]; [_ada(f, x, YER + 10, 1.05, cc, s=s) for x, cc, s in ((400, "#a3392d", 1), (840, "#f1ece2", -1))]; return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_ipek(p, t):
    """Dut yaprakları üstünde kozalar, çıkrık ve renkli ipekler."""
    b, e, k = _oda(p, t); [kemer(e, x, 1050, 1402, 110, karis(rgb(p[0]), rgb(p[1]), .5)) for x in (200, 620, 1040)]; ln(e, [(60, 1040), (1180, 1040)], "#8a5a34", 9)
    for x, cc in ((110, "#a3262e"), (220, "#2f7f88"), (330, "#c98a2b"), (900, "#7a3a6a"), (1010, "#3a8457"), (1120, "#efe3c6")): pg(e, [(x - 42, 1040), (x + 42, 1040), (x + 34, 1230), (x + 12, 1250), (x - 12, 1226), (x - 36, 1246)], karis(rgb(cc), rgb(k), .15)); [ln(e, [(x + u, 1046), (x + u * .8, 1226)], karis(rgb(cc), rgb("#ffffff"), .2), 3) for u in (-20, 6, 26)]
    c, f, kc = _yer(p, t); el(f, 430, YER - 26, 210, 34, "#8a5a34"); el(f, 430, YER - 34, 194, 26, "#6b4024"); r = random.Random(t); [pg(f, [(x, y - 13), (x + 24, y), (x, y + 13), (x - 24, y)], r.choice(("#4f8a4a", "#3f7a3a", "#6a9a4a"))) for x, y in ((r.uniform(270, 590), r.uniform(YER - 54, YER - 26)) for _ in range(30))]; [el(f, 290 + 40 * i + (j % 2) * 18, YER - 54 - 24 * j, 22, 14, cc) for j in range(3) for i, cc in enumerate(("#f6f1e6", "#f3e2a8", "#f6f1e6", "#f6f1e6", "#f3e2a8", "#f6f1e6", "#f6f1e6")[:7 - 2 * j])]
    X, Y = 820, YER - 120; [ln(f, [(X, Y), (X + 96 * math.cos(a), Y + 96 * math.sin(a))], "#8a5a34", 6) for a in [i * math.pi / 5 for i in range(10)]]; [ln(f, [(X + rr * math.cos(a), Y + rr * math.sin(a)) for a in [i * math.pi / 20 for i in range(41)]], cc, w) for rr, cc, w in ((96, "#8a5a34", 11), (84, "#f3e2a8", 8))]; el(f, X, Y, 14, 14, "#c98a2b"); [ln(f, [(X, Y), (X + s * 56, YER + 6)], "#6b4024", 12) for s in (-1, 1)]; ln(f, [(X - 90, Y - 20), (620, YER - 90), (560, YER - 70)], "#f6f1e6", 3); kisi(f, 1030, YER + 8, 1.2, kc, "kadin", "", "#efe3c6", -1); return [Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_golgeoyunu(p, t):
    """Aydınlık perdede iki gölge kuklası ve seyreden çocuklar."""
    b, e, k = _oda(p, t); rc(e, 0, 1000, AW, 1402, karis(rgb("#1c1420"), rgb(k), .4)); rc(e, 300, 1020, 940, 1330, "#a3392d"); [rc(e, 300 + 40 * i, 1020, 320 + 40 * i, 1330, "#c98a2b") for i in range(16)]; rc(e, 340, 1056, 900, 1296, "#ffe9b0"); el(e, 620, 1190, 200, 100, "#fff6da")
    for x, s, c1, c2, kl in ((500, 1, "#a3262e", "#2f7f88", "sapka"), (740, -1, "#3a8457", "#7a3a6a", "kulah")):
        q = lambda *a: [(x + s * u, 1290 + v) for u, v in a]; pg(e, q((-30, -118), (22, -122), (30, -40), (-36, -40)), c1); pg(e, q((-34, -42), (28, -42), (22, -4), (4, -4), (-2, -26), (-12, -4), (-30, -4)), c2); [pg(e, q((u, -8), (u + 34, -4), (u + 34, 0), (u - 4, 0)), "#4a2c18") for u in (-26, 6)]; ln(e, q((10, -108), (54, -120), (70, -150)), c1, 13); el(e, *q((72, -154))[0], 7, 7, "#e2bf9c"); el(e, *q((-2, -142))[0], 22, 24, "#e2bf9c"); pg(e, q((14, -146), (32, -138), (14, -132)), "#e2bf9c"); pg(e, q((6, -128), (24, -126), (8, -104), (-6, -118)), "#2a1a16"); (el(e, *q((-6, -168))[0], 28, 15, c2) if kl == "sapka" else pg(e, q((-26, -158), (22, -160), (4, -204), (-10, -204)), c2)); [el(e, *q((u, -80))[0], 4, 4, "#ffc247") for u in (-16, 0, 14)]; ln(e, q((-20, -90), (-120 if s == 1 else -110, -60)), "#8a5a34", 4)
    c, f, kc = _yer(p, t); [(el(f, x, YER - 60 - (i % 2) * 14, 27, 32, kc), pg(f, [(x - 52, YER + 20), (x - 36, YER - 30 - (i % 2) * 14), (x + 36, YER - 30 - (i % 2) * 14), (x + 52, YER + 20)], kc), pg(f, [(x - 22, YER - 78 - (i % 2) * 14), (x - 17, YER - 106 - (i % 2) * 14), (x + 17, YER - 106 - (i % 2) * 14), (x + 22, YER - 78 - (i % 2) * 14)], "#a3262e") if i % 3 == 0 else None) for i, x in enumerate((110, 240, 370, 500, 640, 770, 900, 1030, 1150))]; return [Katman(bitir(b), 5), Katman(bitir(c), 16, 2)]
def s_cumalikizik(p, t):
    """Arnavut kaldırımlı sokakta renkli cumbalı evler."""
    b, e, k = _orta(p, t, 1290); pg(e, [(300, 1310), (620, 1060), (940, 1310)], k); pg(e, [(560, 1106), (620, 1060), (680, 1106), (640, 1096), (600, 1110)], "#dfe6ea"); c, f, kc = _yer(p, t); rc(f, 0, YER - 6, AW, H, karis(rgb("#8a8278"), rgb(kc), .5)); r = random.Random(t); [el(f, r.uniform(0, AW), r.uniform(YER + 8, 1600), r.uniform(14, 26), 8, karis(rgb("#a89e90"), rgb(kc), .45)) for _ in range(70)]
    for x, w, cc in ((-30, 230, "#3f7fae"), (210, 220, "#d9a03a"), (440, 130, "#a3563a"), (690, 140, "#8a5a9a"), (840, 200, "#c8604a"), (1050, 220, "#4f8a5a")):
        m = karis(rgb(cc), rgb(kc), .12); rc(f, x + 14, 1290, x + w - 14, YER + 4, karis(rgb("#b8a68a"), rgb(kc), .15)); rc(f, x, 1130, x + w, 1294, m); [ln(f, [(u, 1130), (u, 1294)], "#5a3a22", 6) for u in (x + 3, x + w / 2, x + w - 3)]; ln(f, [(x, 1292), (x + w, 1292)], "#5a3a22", 9); pg(f, [(x - 20, 1132), (x + w / 2, 1080), (x + w + 20, 1132)], "#8a4530"); [(rc(f, u, 1168, u + 34, 1236, p[6]), rc(f, u + 15, 1168, u + 19, 1236, "#5a3a22"), rc(f, u, 1200, u + 34, 1204, "#5a3a22")) for u in (x + w / 4 - 17, x + 3 * w / 4 - 17)]; rc(f, x + w / 2 - 22, 1312, x + w / 2 + 22, YER + 4, "#5a3a22")
    kisi(f, 610, YER + 8, 1.0, kc, "kadin", "", "#efe3c6", 1); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_ciftemin(p, t):
    """Taç kapısı üstünde çift tuğla minare."""
    b, e, k = _orta(p, t, 1310); c, f, kc = _yer(p, t); m = karis(rgb("#cdb98e"), rgb(kc), .08); g2 = karis(rgb(m), rgb("#6b4a2a"), .35); rc(f, 200, 1260, 1040, YER + 8, karis(rgb(m), rgb(kc), .2)); [kemer(f, x, 1296, YER + 8, 28, kc) for x in (260, 350, 890, 980)]; rc(f, 420, 1090, 820, YER + 8, m); rc(f, 410, 1078, 830, 1096, g2)
    for x in (440, 780): rc(f, x, 1100, x + 20, YER, g2); [el(f, x + 10, y, 6, 6, m) for y in range(1114, 1390, 21)]
    [ln(f, [(468 + 9 * i, YER), (468 + 9 * i, 1120 + 9 * i), (772 - 9 * i, 1120 + 9 * i), (772 - 9 * i, YER)], g2, 3) for i in range(5)]; kemer(f, 620, 1160, YER + 8, 92, karis(rgb(m), rgb("#000000"), .35)); kemer(f, 620, 1250, YER + 8, 40, p[6]); [el(f, x, y, 8, 8, g2) for x in range(556, 700, 21) for y in (1190,)]
    for x in (470, 770): tg = "#a3563a"; rc(f, x - 27, 850, x + 27, 1080, tg); [rc(f, x - 27, y, x + 27, y + 7, "#2f8a9a") for y in range(870, 1080, 34)]; [rc(f, x - 27 + 9 * i, y, x - 23 + 9 * i, y + 27, "#8a4530") for i in range(6) for y in range(878, 1072, 34)]; rc(f, x - 37, 836, x + 37, 852, "#cdb98e"); rc(f, x - 15, 790, x + 15, 838, tg); pg(f, [(x - 19, 792), (x, 748), (x + 19, 792)], "#4a5a60")
    [kisi(f, x, YER + 10, .95, kc, "sarik", "", rn, s) for x, rn, s in ((540, "#35a3b0", 1), (720, "#c98a2b", -1))]; return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_kongre(p, t):
    """1919 kongresi: lise salonunda sıralarda oturan delegeler."""
    b, e, k = _oda(p, t); m = karis(rgb("#d9cba8"), rgb(k), .6); rc(e, 0, 1010, AW, 1402, m); [(rc(e, x, 1040, x + 110, 1220, p[6]), rc(e, x + 51, 1040, x + 59, 1220, m), rc(e, x, 1124, x + 110, 1132, m)) for x in (110, 310, 820, 1020)]; rc(e, 500, 1040, 740, 1190, "#7c1f27"); bayrak(e, 556, 1064, 130, 0); c, f, kc = _yer(p, t); kisi(f, 620, 1330, 1.15, kc, "kalpak", "", "#5a4a3a", 1); rc(f, 440, 1286, 800, 1304, "#c98a2b"); rc(f, 456, 1304, 784, YER + 6, "#6b4024"); [_kafa(f, x, 1240, .9, bs, kc) for x, bs in ((500, "fes"), (740, "fes"))]; g, h = tuval()
    for i, x in enumerate(range(50, AW, 126)): _kafa(h, x, 1398, 1.05, ("fes", "kalpak", "sarik", "fes")[i % 4], kc)
    rc(h, 0, 1462, AW, 1480, "#8a5a34"); rc(h, 0, 1480, AW, 1560, "#5a3a22"); return [Katman(bitir(b), 5), Katman(bitir(c), 12), Katman(bitir(g), 22, 2)]
def s_kaniskervan(p, t):
    """Karlı Erciyes önünde yüklü eşeklerle gelen tüccarlar."""
    b, e, k = _orta(p, t, 1330); pg(e, [(140, 1340), (520, 1010), (600, 960), (660, 950), (740, 1000), (1140, 1340)], k); pg(e, [(442, 1078), (520, 1010), (600, 960), (660, 950), (740, 1000), (826, 1072), (770, 1056), (720, 1092), (660, 1050), (600, 1096), (540, 1056), (490, 1086)], "#e4ebf0"); m = karis(rgb("#c9a06a"), rgb(k), .4); rc(e, 960, 1250, 1240, 1402, m); [rc(e, x, 1232, x + 24, 1254, m) for x in range(960, 1230, 46)]; kemer(e, 1100, 1290, 1402, 34, p[6]); c, f, kc = _yer(p, t); ec = "#5a5148"
    for X in (230, 520, 810): Y = YER + 8; el(f, X, Y - 74, 68, 33, ec); [rc(f, X + u, Y - 60, X + u + 11, Y, ec) for u in (-54, -36, 32, 50)]; pg(f, [(X + 46, Y - 92), (X + 92, Y - 140), (X + 122, Y - 132), (X + 130, Y - 112), (X + 100, Y - 104), (X + 74, Y - 66)], ec); [pg(f, [(X + 88 + u, Y - 136), (X + 84 + u, Y - 172), (X + 98 + u, Y - 138)], ec) for u in (0, 14)]; ln(f, [(X - 66, Y - 84), (X - 86, Y - 44)], ec, 6); rc(f, X - 44, Y - 122, X + 34, Y - 74, "#a3392d"); [ln(f, [(X - 44, Y - 112 + d), (X + 34, Y - 112 + d)], "#e0b040", 5) for d in (0, 22)]
    [_ada(f, x, YER + 8, 1.2, cc) for x, cc in ((385, "#2f7f88"), (668, "#c98a2b"), (980, "#a3392d"))]; return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 14)]
def s_kiltablet(p, t):
    """Kil zarfından çıkmış çivi yazılı mektup."""
    b, e, k = _oda(p, t); rc(e, 0, 1010, AW, 1402, karis(rgb("#7a5a3a"), rgb(k), .6)); [(rc(e, x, y, x + 46, y + 60, karis(rgb("#b8875a"), rgb(k), .45)), [ln(e, [(x + 8, y + 12 + 12 * i), (x + 38, y + 12 + 12 * i)], karis(rgb("#5a3a22"), rgb(k), .4), 3) for i in range(4)]) for y in (1040, 1150) for x in range(20, AW, 74)]; c, f, kc = _yer(p, t); rc(f, 180, 1370, 1060, YER + 8, "#6b4024"); z1 = "#a3764c"; pg(f, [(280, 1370), (270, 1150), (330, 1120), (560, 1130), (590, 1370)], z1); pg(f, [(360, 1122), (420, 1070), (470, 1096), (520, 1060), (560, 1130)], karis(rgb(z1), rgb("#000000"), .25)); [(el(f, 430, 1240, 62, 34, karis(rgb(z1), rgb("#000000"), .22)), [_ada(f, x, 1268, .42, karis(rgb(z1), rgb("#ffffff"), .22), sac=karis(rgb(z1), rgb("#000000"), .4)) for x in (396, 430, 464)])]
    m = "#cf9f6c"; pg(f, [(640, 1370), (632, 1090), (650, 1072), (930, 1076), (946, 1094), (938, 1370)], m); r = random.Random(t)
    for j in range(10):
        ln(f, [(652, 1122 + 25 * j), (926, 1122 + 25 * j)], karis(rgb(m), rgb("#000000"), .16), 2)
        for i in range(11): x, y = 660 + 24 * i, 1100 + 25 * j; r.random() < .86 and (pg(f, [(x, y), (x + 10, y), (x + 5, y + 8)], "#5a3a22"), ln(f, [(x + 5, y + 6), (x + 5, y + 18)], "#5a3a22", 3)) if r.random() < .6 else (pg(f, [(x, y + 4), (x, y + 14), (x + 8, y + 9)], "#5a3a22"), ln(f, [(x + 6, y + 9), (x + 18, y + 9)], "#5a3a22", 3))
    return [Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_sutunlucadde(p, t):
    """Gece meşalelerle aydınlatılmış sütunlu cadde."""
    b, e, k = _orta(p, t, 1290); [pg(e, [(x - 260, 1310), (x, 1080), (x + 260, 1310)], k) for x in (260, 940)]; ln(e, [(90, 1230), (260, 1080), (420, 1220)], karis(rgb("#cfb98a"), rgb(k), .5), 8); c, f, kc = _yer(p, t); m = "#e4dcc8"; g2 = "#b8ab8f"; pg(f, [(520, 1290), (720, 1290), (1160, YER + 160), (80, YER + 160)], karis(rgb("#cfc4ac"), rgb(kc), .55)); [ln(f, [(520 - 110 * i ** 1.2, 1300 + 36 * i ** 1.3), (720 + 110 * i ** 1.2, 1300 + 36 * i ** 1.3)], karis(rgb("#8a7a6a"), rgb(kc), .5), 4) for i in range(5)]
    for i, (x, h, w) in enumerate(((490, 120, 9), (440, 160, 12), (370, 214, 16), (270, 290, 22), (130, 390, 30))):
        for xx in (x, AW - x): y = 1296 + 26 * i; rc(f, xx - w, y - h, xx + w, y, m); rc(f, xx - w * 1.4, y - h - w * .8, xx + w * 1.4, y - h, g2); rc(f, xx - w * 1.4, y - w * .7, xx + w * 1.4, y, g2); s = 1 if xx < 620 else -1; ln(f, [(xx + s * w, y - h * .55), (xx + s * w * 2.4, y - h * .66)], "#6b4024", w * .35); el(f, xx + s * w * 2.4, y - h * .74, w * 1.9, w * 2.3, karis(rgb("#ff9a3c"), rgb(p[1]), .45)); pg(f, [(xx + s * w * 2.4 - w * .6, y - h * .68), (xx + s * w * 2.4, y - h * .68 - w * 2.2), (xx + s * w * 2.4 + w * .6, y - h * .68)], "#ffc247")
    [_ada(f, x, y, z, cc, s=s) for x, y, z, cc, s in ((560, 1330, .55, "#f1ece2", 1), (670, 1340, .6, "#a3392d", -1), (510, YER + 4, .95, "#2f7f88", 1), (760, YER + 10, 1.0, "#f1ece2", -1))]; return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_magarakilise(p, t):
    """Kayalığın dibinde, taş cepheli mağara kilisesi."""
    b, e, k = _orta(p, t, 1330); ky = karis(rgb("#a8947a"), rgb(k), .4); pg(e, [(80, 1402), (140, 1060), (300, 940), (620, 890), (940, 950), (1110, 1080), (1170, 1402)], ky); r = random.Random(t); [ln(e, [(x, 960 + r.randint(0, 90)), (x + r.randint(-26, 26), 1390)], karis(rgb(ky), rgb("#000000"), .13), 7) for x in range(150, 1130, 66)]; [el(e, x, y, 22, 28, karis(rgb(ky), rgb("#000000"), .45)) for x, y in ((250, 1090), (980, 1110), (860, 1020), (400, 1030))]; c, f, kc = _yer(p, t); m = "#d9cbaa"; g2 = "#b8a682"; rc(f, 400, 1190, 840, YER + 8, m); pg(f, [(390, 1192), (430, 1150), (810, 1150), (850, 1192)], g2); [(kemer(f, x, 1240, YER + 8, w, "#3a2a20" if x != 620 else p[6]), ln(f, [(x + (w + 9) * math.cos(a), 1240 + w * .75 - (w * .95) * math.sin(a)) for a in [i * math.pi / 12 for i in range(13)]], g2, 7)) for x, w in ((480, 38), (620, 50), (760, 38))]; [el(f, x, 1216, 10, 10, "#3a2a20") for x in (550, 690)]; ln(f, [(620, 1150), (620, 1116)], g2, 6); ln(f, [(607, 1128), (633, 1128)], g2, 6); [kisi(f, x, YER + 10, 1.0, kc, tp, "", rn, s) for x, tp, rn, s in ((290, "kadin", "#efe3c6", 1), (960, "sac", None, -1))]; return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 7), Katman(bitir(c), 14)]
def s_yenidenkur(p, t):
    """Nehir kıyısında yeniden kurulan şehir: iskeleler, vinç, fidan dikenler."""
    b, e, k = _orta(p, t, 1290); pg(e, [(560, 1310), (860, 1060), (1240, 1200), (1240, 1310)], k); m = karis(rgb("#e4dcc8"), rgb(k), .3); [(rc(e, x, 1402 - h, x + 104, 1402, m), [rc(e, x + u, y, x + u + 20, y + 28, p[6] if (u + y) % 3 else k) for u in (16, 44, 72) for y in range(1420 - h, 1370, 46)]) for x, h in ((60, 210), (180, 170), (300, 230))]; [ln(e, [(x, 1402), (x, 1180)], "#c98a2b", 5) for x in range(440, 640, 48)]; [ln(e, [(440, y), (632, y)], "#c98a2b", 5) for y in (1190, 1250, 1310, 1370)]; rc(e, 456, 1250, 616, 1402, m); ln(e, [(720, 1402), (720, 1010)], "#e0752a", 11); ln(e, [(640, 1030), (980, 1030)], "#e0752a", 9); ln(e, [(720, 990), (640, 1030)], "#e0752a", 4); ln(e, [(720, 990), (960, 1030)], "#e0752a", 4); ln(e, [(900, 1030), (900, 1130)], "#e9dcc0", 3); rc(e, 868, 1130, 932, 1150, "#8a949c")
    c, f, kc = _yer(p, t); kisi(f, 860, YER + 8, 1.15, "#2f5f7a", "sac", "", None, 1); _kadin(f, 1080, YER + 8, 1.05, "#c98a2b", "#22304a"); X = 970; ln(f, [(X, YER + 6), (X, YER - 90)], "#6b4024", 7); [el(f, X + u, YER - v, 25, 18, "#5fa05a") for u, v in ((-17, 96), (17, 100), (0, 122))]; el(f, X, YER + 4, 34, 9, "#6b4a34"); _spor(f, 740, YER + 8, .72, "#c8434a", "#22304a", (((-22, -166), (-34, -130), (-30, -100)), ((22, -166), (48, -150), (66, -160))), (((-12, -64), (-13, -34), (-13, -6)), ((12, -64), (13, -34), (13, -6)))); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 7), Katman(bitir(c), 14)]
def s_tahtaat(p, t):
    """Surların önünde dev tahta at."""
    b, e, k = _orta(p, t, 1310); m = karis(rgb("#b8a07a"), rgb(k), .42); rc(e, 0, 1190, AW, 1402, m); [rc(e, x, 1170, x + 30, 1194, m) for x in range(0, AW, 60)]; [(rc(e, x, 1120, x + 130, 1402, m), [rc(e, x + 34 * i, 1100, x + 22 + 34 * i, 1124, m) for i in range(4)]) for x in (60, 1050)]; [el(e, x, y, 3, 3, "#ffe7a0") for x, y in ((120, 1180), (1110, 1180))]; c, f, kc = _yer(p, t); w = "#a8703c"; w2 = "#7a4c26"; rc(f, 380, YER - 22, 880, YER - 6, w2); [(el(f, x, YER - 4, 28, 28, w2), el(f, x, YER - 4, 10, 10, w)) for x in (430, 830)]
    [pg(f, [(x, 1200), (x + 46, 1200), (x + 38, YER - 20), (x + 6, YER - 20)], w) for x in (430, 500, 730, 800)]; pg(f, [(420, 1100), (470, 1070), (800, 1070), (856, 1100), (856, 1210), (420, 1210)], w); pg(f, [(760, 1090), (850, 910), (900, 880), (930, 900), (1010, 970), (1000, 1000), (940, 990), (900, 1010), (870, 1120)], w); pg(f, [(872, 900), (886, 850), (908, 886)], w); [pg(f, [(752 + 17 * i, 1080 - 36 * i), (730 + 17 * i, 1050 - 36 * i), (772 + 17 * i, 1046 - 36 * i)], w2) for i in range(6)]; pg(f, [(424, 1100), (376, 1130), (362, 1240), (392, 1200), (410, 1150)], w2); el(f, 936, 932, 7, 7, "#17141c")
    [ln(f, [(424, y), (852, y)], w2, 4) for y in (1106, 1142, 1178)]; [ln(f, [(x, 1074), (x, 1208)], w2, 3) for x in range(480, 850, 62)]; rc(f, 590, 1116, 660, 1180, w2); [(kisi(f, x, YER + 10, .8, kc, "kepi", "", "#8b95a0", s), ln(f, [(x + 24, YER + 8), (x + 24, 1230)], kc, 5)) for x, s in ((180, 1), (270, 1), (1010, -1), (1100, -1))]; return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 14)]
def s_katmanlar(p, t):
    """Üst üste binmiş şehir katmanları ve kazıcılar."""
    b, e, k = _orta(p, t, 1080); rc(e, 0, 1100, AW, 1402, karis(rgb("#8a6a44"), rgb(k), .5)); c, f, kc = _yer(p, t); C = ("#c9a878", "#8a6844", "#b8905e", "#6b4e34", "#a8845a", "#7a5a3c", "#c09a68", "#5f452e", "#94704a"); r = random.Random(t)
    for i, cc in enumerate(C): y = 1096 + 34 * i; pg(f, [(200, y)] + [(x, y + 5 * math.sin(x / 60 + i)) for x in range(200, 1041, 30)] + [(1040, YER + 10), (200, YER + 10)], karis(rgb(cc), rgb(kc), .06)); [rc(f, x, y + 9, x + r.randint(26, 54), y + 26, karis(rgb("#d9cbaa"), rgb(cc), .35)) for x in range(230 + r.randint(0, 60), 980, r.randint(96, 170))]; (el(f, r.randint(300, 940), y + 18, 11, 13, "#b8653a") if i % 2 else None); rc(f, 1050, y + 6, 1074, y + 28, "#f6f1e6"); [ln(f, [(1056 + 5 * j, y + 11), (1056 + 5 * j, y + 23)], "#2a1a16", 2) for j in range(min(3, 9 - i if i > 5 else 3))]
    kisi(f, 560, 1100, .95, "#8a6a44", "sac", "", None, 1); pg(f, [(530, 920), (590, 920), (576, 896), (544, 896)], "#e4d3a4"); kisi(f, 110, YER + 8, 1.05, "#c9b48a", "sac", "", None, 1); ln(f, [(150, 1290), (206, 1270)], "#6b4024", 7); _kadin(f, 1160, YER + 8, 1.05, "#2f7f88", "#6b5a44", pan=1); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 12)]
def s_kayamezar(p, t):
    """Sarp kayada kral mezarları, altında nehir ve ahşap yalılar."""
    b, e, k = _orta(p, t, 1300); ky = karis(rgb("#9a8a74"), rgb(k), .38); pg(e, [(0, 1320), (60, 1060), (240, 930), (560, 880), (860, 920), (1080, 1050), (1240, 1200), (1240, 1320)], ky); r = random.Random(t); [ln(e, [(x, 960 + r.randint(0, 60)), (x + r.randint(-30, 30), 1260)], karis(rgb(ky), rgb("#000000"), .12), 7) for x in range(70, 1200, 70)]; km = karis(rgb(ky), rgb("#ffffff"), .12); rc(e, 460, 862, 700, 890, km); [rc(e, x, 848, x + 20, 866, km) for x in range(460, 690, 36)]
    for x, y, z in ((250, 1090, 1), (380, 1080, 1.1), (520, 1074, 1.15), (800, 1080, 1.1), (940, 1110, 1)): rc(e, x - 44 * z, y - 62 * z, x + 44 * z, y + 44 * z, karis(rgb(ky), rgb("#000000"), .28)); kemer(e, x, y - 54 * z, y + 44 * z, 32 * z, km); rc(e, x - 14 * z, y - 12 * z, x + 14 * z, y + 24 * z, "#241a14")
    c, f = tuval(); kc = _k(p, 2)
    for i, x in enumerate(range(-20, AW, 158)): m = karis(rgb("#efe6d2"), rgb(kc), .1); rc(f, x + 12, 1296, x + 140, 1372, karis(rgb("#a89a82"), rgb(kc), .2)); rc(f, x, 1196, x + 152, 1300, m); [ln(f, [(x + u, 1196), (x + u, 1300)], "#5a3a22", 6) for u in (2, 51, 101, 150)]; ln(f, [(x, 1298), (x + 152, 1298)], "#5a3a22", 8); pg(f, [(x - 14, 1198), (x + 34, 1154), (x + 118, 1154), (x + 166, 1198)], "#8a4530"); [rc(f, x + u, 1224, x + u + 24, 1272, p[6]) for u in (15, 64, 113)]
    su(f, 1370, rgb(karis(rgb("#3f7a5a"), rgb(_u(p, 1, 0)), .45)), rgb(p[2]), t); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_tiftik(p, t):
    """Bozkırda uzun kıvırcık tüylü beyaz tiftik keçileri ve çoban."""
    b, e, k = _orta(p, t, 1310); pg(e, [(760, 1330), (860, 1160), (900, 1110), (1080, 1110), (1140, 1170), (1240, 1330)], k); [rc(e, x, 1090, x + 26, 1114, k) for x in range(900, 1070, 46)]; rc(e, 900, 1108, 1076, 1150, k); r = random.Random(t); [rc(e, x, 1230 + r.randint(0, 40), x + 34, 1330, k) for x in range(800, 1200, 46)]; c, f, kc = _yer(p, t); [ln(f, [(x, YER + 6), (x + r.randint(-8, 8), YER - r.randint(8, 24))], "#b8902f", 4) for x in range(10, AW, 24)]; kisi(f, 150, YER + 8, 1.25, kc, "sarik", "", "#c98a2b", 1); ln(f, [(206, YER + 6), (206, 1170), (190, 1150), (176, 1164)], "#6b4024", 7)
    for X, z, s in ((390, 1.15, 1), (620, 1.3, -1), (850, 1.1, 1), (1060, 1.2, -1)):
        q = lambda *a: [(X + s * z * u, YER + 8 + z * v) for u, v in a]; w = "#f3efe4"; g2 = "#d8d0bc"; [ln(f, q((u, -40), (u, 0)), "#8a7a62", 9 * z) for u in (-44, -26, 24, 42)]; el(f, *q((0, -78))[0], 66 * z, 38 * z, w); [ln(f, q((u, -86), (u - 4, -62), (u + 3, -40), (u - 2, -22 - abs(u) * .08)), w if i % 2 else g2, 11 * z) for i, u in enumerate(range(-58, 62, 13))]; pg(f, q((46, -96), (62, -134), (96, -138), (108, -118), (84, -104), (66, -76)), w); el(f, *q((92, -124))[0], 21 * z, 14 * z, "#e8dcc4"); el(f, *q((94, -128))[0], 3 * z, 3 * z, "#17141c"); ln(f, q((74, -138), (58, -166), (36, -166)), "#8a7a62", 8 * z); pg(f, q((66, -128), (46, -118), (62, -116)), w); ln(f, q((98, -112), (94, -94)), g2, 6 * z)
    return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 14)]
def s_yazilitapinak(p, t):
    """Duvarları yazıyla kaplı Roma tapınağı kalıntısı."""
    b, e, k = _orta(p, t, 1310); c, f, kc = _yer(p, t); m = "#dccfb0"; g2 = "#a8997a"; pg(f, [(240, YER + 8), (240, 1110), (300, 1090), (360, 1112), (430, 1080), (560, 1098), (700, 1070), (820, 1096), (900, 1084), (930, 1130), (930, YER + 8)], m); [ln(f, [(240, y), (930, y)], karis(rgb(m), rgb("#000000"), .1), 3) for y in range(1140, YER, 62)]; r = random.Random(t)
    for y in range(1150, 1330, 17): x = 270; [None for _ in ()]; 
    for y in range(1150, 1336, 17):
        x = 268
        while x < 560: w = r.randint(8, 30); ln(f, [(x, y), (x + w, y)], "#7a6a4a", 5); x += w + 7
        x = 740
        while x < 896: w = r.randint(8, 30); ln(f, [(x, y), (x + w, y)], "#7a6a4a", 5); x += w + 7
    rc(f, 590, 1160, 710, YER + 8, g2); rc(f, 604, 1176, 696, YER + 8, p[6]); [(rc(f, x - 22, YER - h, x + 22, YER, m), [ln(f, [(x + u, YER - h + 6), (x + u, YER - 6)], g2, 3) for u in (-10, 2, 13)], rc(f, x - 30, YER - 10, x + 30, YER + 8, g2), h > 250 and pg(f, [(x - 22, YER - h), (x + 22, YER - h), (x + 32, YER - h - 24), (x - 32, YER - h - 24)], g2)) for x, h in ((130, 290), (1020, 300), (1110, 170))]; _ada(f, 660, YER + 10, 1.0, "#a3392d"); _ada(f, 470, YER + 10, 1.05, "#f1ece2"); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_ankarabugun(p, t):
    """Kale ve eski evler, arkada modern şehir."""
    b, e, k = _orta(p, t, 1310); r = random.Random(t); x = 0
    while x < AW: w = r.randint(52, 84); h = r.randint(130, 330) if x > 560 or x < 200 else r.randint(100, 180); m = karis(rgb("#4a5560"), rgb(k), .45); rc(e, x, 1402 - h, x + w, 1402, m); [rc(e, x + u, y, x + u + 9, y + 13, p[6]) for u in range(9, w - 10, 17) for y in range(1414 - h, 1390, 25) if r.random() < .6]; x += w + r.randint(4, 14)
    c, f, kc = _yer(p, t); tp = karis(rgb("#7a6a52"), rgb(kc), .35); pg(f, [(120, YER + 8), (230, 1240), (330, 1160), (640, 1150), (760, 1230), (900, YER + 8)], tp); ks = karis(rgb("#c9a878"), rgb(kc), .08); rc(f, 300, 1100, 680, 1170, ks); [rc(f, x, 1084, x + 24, 1104, ks) for x in range(300, 670, 44)]; [(rc(f, x, 1050, x + 62, 1176, ks), [rc(f, x + 23 * i, 1034, x + 15 + 23 * i, 1054, ks) for i in range(3)]) for x in (290, 460, 630)]; ln(f, [(491, 1034), (491, 940)], "#e9dcc0", 6); bayrak(f, 494, 942, 92, 0)
    for i, x in enumerate((210, 310, 420, 530, 640, 750)): y = 1300 + 18 * (i % 2); m = karis(rgb("#efe6d2"), rgb(kc), .1 + .06 * (i % 2)); rc(f, x, y - 60, x + 92, y + 40, m); pg(f, [(x - 10, y - 58), (x + 46, y - 94), (x + 102, y - 58)], "#8a4530"); [rc(f, x + u, y - 38, x + u + 17, y - 10, p[6]) for u in (14, 40, 64)]
    kisi(f, 980, YER + 8, 1.12, "#2f5f7a", "sac", "", None, -1); _kadin(f, 1080, YER + 8, 1.0, "#c98a2b", "#22304a"); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_altinvitrin(p, t):
    """Müzede altın takılar ve toprak kaplar bulunan cam vitrin."""
    b, e, k = _oda(p, t); rc(e, 0, 1010, AW, 1402, karis(rgb("#3a4450"), rgb(k), .55)); [pg(e, [(x - 20, 1010), (x + 20, 1010), (x + 90, 1402), (x - 90, 1402)], karis(rgb("#ffe7a0"), rgb(k), .8)) for x in (440, 620, 800)]; c, f, kc = _yer(p, t); rc(f, 340, 1300, 900, YER + 8, "#4a3a34"); rc(f, 352, 1100, 888, 1300, "#25313c"); G = "#f0bf4a"; g2 = "#c98a2b"
    [ln(f, [(450 + 62 * math.cos(a), 1160 + 60 * math.sin(a)) for a in [i * math.pi / 14 for i in range(15)]], G, w) for w in (9,)]; [el(f, 450 + 62 * math.cos(a), 1172 + 60 * math.sin(a), 7, 10, g2) for a in [i * math.pi / 8 for i in range(9)]]
    rc(f, 560, 1140, 680, 1154, G); [(ln(f, [(x, 1152), (x, 1152 + h)], G, 4), pg(f, [(x - 6, 1152 + h), (x + 6, 1152 + h), (x, 1166 + h)], g2)) for x, h in ((566, 90), (580, 80), (594, 34), (608, 30), (622, 30), (636, 34), (660, 80), (674, 90))]
    el(f, 790, 1238, 44, 46, "#b8653a"); rc(f, 774, 1170, 806, 1202, "#b8653a"); rc(f, 764, 1162, 816, 1174, "#8a4530"); [ln(f, [(790 + s * 18, 1182), (790 + s * 46, 1196), (790 + s * 38, 1220)], "#8a4530", 7) for s in (-1, 1)]; [ln(f, a, "#dfe6ea", 5) for a in ([(352, 1100), (888, 1100)], [(352, 1100), (352, 1300)], [(888, 1100), (888, 1300)])]
    kisi(f, 200, YER + 8, 1.15, "#2f5f7a", "sac", "", None, 1); _kadin(f, 1020, YER + 8, 1.05, "#c98a2b", "#22304a"); return [Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_capa(p, t):
    """Bozkırda toprağa yarı gömülü eski gemi çapası ve taçlı kral."""
    b, e, k = _orta(p, t, 1310); [pg(e, [(x - 150, 1330), (x - 40, y), (x + 40, y), (x + 150, 1330)], k) for x, y in ((180, 1200), (1060, 1180))]; c, f, kc = _yer(p, t); m = "#8a949c"; X = 620; rc(f, X - 11, 1150, X + 11, 1380, m); [ln(f, [(X + 24 * math.cos(a), 1128 + 24 * math.sin(a)) for a in [i * math.pi / 10 for i in range(21)]], m, 10)]; rc(f, X - 70, 1180, X + 70, 1200, "#6b4024"); ln(f, [(X + 130 * math.cos(a), 1270 + 108 * math.sin(a)) for a in [math.pi * (.06 + .88 * i / 16) for i in range(17)]], m, 20); [pg(f, [(X + s * 104, 1310), (X + s * 160, 1300), (X + s * 134, 1250)], m) for s in (-1, 1)]; pg(f, [(X - 190, YER + 10), (X - 90, 1362), (X + 100, 1358), (X + 200, YER + 10)], karis(rgb("#7a5a3a"), rgb(kc), .3))
    _ada(f, 340, YER + 8, 1.4, "#7a3a8a"); _ada(f, 930, YER + 8, 1.25, "#c98a2b", s=-1); _ada(f, 1030, YER + 8, 1.2, "#2f7f88", s=-1); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 14)]
def s_katilim(p, t):
    """1939: bayraklı hükümet binası önünde sevinen kalabalık."""
    b, e, k = _orta(p, t, 1300); [pg(e, [(x - 200, 1320), (x, y), (x + 200, 1320)], k) for x, y in ((180, 1110), (1060, 1090))]; m = karis(rgb("#dccfb0"), rgb(k), .2); rc(e, 330, 1130, 910, 1402, m); rc(e, 318, 1116, 922, 1134, karis(rgb("#a8997a"), rgb(k), .2)); [(rc(e, x, 1160, x + 44, 1226, p[6]), rc(e, x, 1270, x + 44, 1336, p[6])) for x in (366, 450, 746, 830)]; kemer(e, 620, 1250, 1402, 50, p[6]); rc(e, 556, 1206, 684, 1218, karis(rgb("#a8997a"), rgb(k), .2)); ln(e, [(620, 1116), (620, 960)], "#e9dcc0", 7); bayrak(e, 624, 962, 130, 0)
    c, f, kc = _yer(p, t); [(ln(f, [(x + 34, 1300), (x + 34, 1176)], "#e9dcc0", 5), bayrak(f, x + 37, 1178, 62, 0)) for x in (130, 330, 860, 1060)]
    for i, (x, z) in enumerate(((100, 1.1), (300, 1.15), (520, 1.05), (830, 1.15), (1030, 1.1))): kisi(f, x, YER + 8, z, ("#2f4f6a", "#5a5148", "#4a5560")[i % 3], "sac", "", None, 1 if x < 620 else -1)
    [_kadin(f, x, YER + 8, 1.02, u, v) for x, u, v in ((205, "#c98a2b", "#22304a"), (420, "#f1ece2", "#a3392d"), (725, "#2f7f88", "#22304a"), (930, "#c8604a", "#3a3a44"))]; return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 14)]
SEHIR3 = 1                                                                   # Şehirlerin hikâyeleri 19-27
def _amfora(f, x, y, z, cc="#b8653a"): el(f, x, y, 26 * z, 44 * z, cc); rc(f, x - 9 * z, y - 74 * z, x + 9 * z, y - 36 * z, cc); rc(f, x - 15 * z, y - 80 * z, x + 15 * z, y - 72 * z, cc); [ln(f, [(x + s * 9 * z, y - 68 * z), (x + s * 27 * z, y - 56 * z), (x + s * 22 * z, y - 26 * z)], cc, 6 * z) for s in (-1, 1)]
def _tapinak(f, x0, x1, yt, yb, n, m, g2, ic):
    """Alınlıklı, sütunlu antik cephe."""
    rc(f, x0 + 20, yt, x1 - 20, yb, ic); [(rc(f, x - 14, yt, x + 14, yb, m), [ln(f, [(x + u, yt + 8), (x + u, yb - 8)], g2, 2) for u in (-6, 5)], rc(f, x - 21, yt - 4, x + 21, yt + 10, m), rc(f, x - 21, yb - 10, x + 21, yb, m)) for x in [x0 + 24 + i * (x1 - x0 - 48) / (n - 1) for i in range(n)]]; rc(f, x0 - 8, yt - 30, x1 + 8, yt - 4, g2); pg(f, [(x0 - 14, yt - 30), ((x0 + x1) / 2, yt - 96), (x1 + 14, yt - 30)], m); pg(f, [(x0 + 40, yt - 38), ((x0 + x1) / 2, yt - 82), (x1 - 40, yt - 38)], g2); [rc(f, x0 - 10 - 12 * i, yb + 9 * i, x1 + 10 + 12 * i, yb + 9 + 9 * i, m if i % 2 else g2) for i in range(3)]
def s_oltutasi(p, t):
    """Tezgâhında kara taştan tespih işleyen usta."""
    b, e, k = _oda(p, t); rc(e, 0, 1010, AW, 1402, karis(rgb("#6b4a30"), rgb(k), .6)); [ln(e, [(60, y), (1180, y)], "#8a5a34", 9) for y in (1150,)]; r = random.Random(t)
    for i, x in enumerate(range(110, 1160, 104)): h = 52 + 14 * (i % 3); [el(e, x + 26 * math.cos(a), 1158 + h + h * math.sin(a) * .9, 6.5, 6.5, "#15131a") for a in [j * math.pi / 13 for j in range(26)]]; ln(e, [(x, 1158 + 1.9 * h), (x, 1186 + 1.9 * h)], "#c9d0d6", 5)
    c, f, kc = _yer(p, t); kisi(f, 430, YER + 8, 1.3, kc, "sac", "", None, 1); rc(f, 300, 1322, 980, 1344, "#8a5a34"); [rc(f, x, 1344, x + 26, YER + 8, "#6b4024") for x in (330, 930)]; [pg(f, [(x, 1322), (x + 8, 1294), (x + 38, 1286), (x + 60, 1322)], "#1b1822") for x in (560, 640)]; [el(f, 760 + 20 * i, 1313 - (i % 2) * 3, 9, 9, "#15131a") for i in range(8)]; [el(f, 757 + 20 * i, 1310 - (i % 2) * 3, 2.5, 2.5, "#e9e4da") for i in range(8)]; ln(f, [(470, 1230), (540, 1280), (572, 1284)], kc, 20); return [Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_palandoken(p, t):
    """Karlı dağ yamacında kayakçılar ve teleferik."""
    b, e, k = _orta(p, t, 1330); dg = karis(rgb("#8a97a8"), rgb(k), .5); kr = "#e6edf3"; pg(e, [(0, 1402), (0, 1200), (260, 980), (420, 1070), (700, 900), (980, 1080), (1240, 1000), (1240, 1402)], dg); [pg(e, q, kr) for q in ([(170, 1056), (260, 980), (352, 1032), (300, 1050), (250, 1030)], [(560, 988), (700, 900), (846, 994), (770, 974), (700, 1020), (640, 970)], [(1130, 1034), (1240, 1000), (1240, 1060), (1180, 1040)])]; c, f, kc = _yer(p, t); pg(f, [(0, 1230), (380, 1270), (820, 1350), (1240, YER + 4), (1240, H), (0, H)], kr); ln(f, [(60, 1000), (1200, 1180)], "#25313c", 5); [(ln(f, [(x, 1000 + (x - 60) * .158), (x, 1034 + (x - 60) * .158)], "#25313c", 5), rc(f, x - 30, 1034 + (x - 60) * .158, x + 30, 1076 + (x - 60) * .158, cc)) for x, cc in ((260, "#c8434a"), (640, "#e0a02a"), (1000, "#2f7f88"))]
    for x, y, cc in ((330, 1290, "#c8434a"), (620, 1332, "#2f7f88"), (930, 1392, "#e0a02a")): ln(f, [(x - 70, y - 8), (x + 64, y + 14), (x + 82, y + 6)], "#25313c", 7); ln(f, [(x - 6, y), (x + 16, y - 34), (x - 10, y - 62)], "#22304a", 17); ln(f, [(x - 10, y - 62), (x + 14, y - 112)], cc, 30); ln(f, [(x + 14, y - 106), (x + 48, y - 80)], cc, 12); ln(f, [(x + 48, y - 84), (x + 10, y + 2)], "#25313c", 4); el(f, x + 24, y - 142, 18, 20, "#e2bf9c"); el(f, x + 22, y - 152, 20, 14, cc)
    g, h = tuval(); _kar(h, t); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 14), Katman(bitir(g), 26)]
def s_amazon(p, t):
    """At üstünde ok atan kadın savaşçılar."""
    b, e, k = _orta(p, t, 1300); su(e, 1330, rgb(karis(rgb("#2f7f88"), rgb(_u(p, 1, 0)), .5)), rgb(p[2]), t); c, f, kc = _yer(p, t)
    for X, z, cc, at in ((330, 1.15, "#a3392d", "#6b4024"), (860, 1.3, "#2f7f88", "#3a2a22")):
        q = lambda *a: [(X + z * u, YER + 8 + z * v) for u, v in a]; el(f, *q((0, -124))[0], 104 * z, 44 * z, at); [ln(f, q(*a), at, 16 * z) for a in (((-78, -104), (-96, -56), (-128, -26)), ((-58, -100), (-60, -50), (-90, -6)), ((74, -104), (122, -78), (150, -100)), ((58, -100), (96, -50), (130, -44)))]; pg(f, q((62, -150), (116, -224), (146, -232), (184, -192), (174, -174), (138, -188), (100, -112)), at); pg(f, q((118, -226), (126, -252), (136, -228)), at); ln(f, q((108, -226), (78, -190), (58, -156)), "#17141c", 14 * z); ln(f, q((-98, -138), (-142, -118), (-158, -78)), "#17141c", 13 * z)
        pg(f, q((-32, -160), (-22, -240), (24, -240), (34, -160)), cc); ln(f, q((6, -160), (34, -122), (22, -84)), "#d9ab84", 17 * z); pg(f, q((-34, -168), (36, -168), (44, -132), (-30, -134)), cc); rc(f, *q((-30, -176))[0], *q((32, -166))[0], "#e0b040"); el(f, *q((2, -268))[0], 23 * z, 26 * z, "#d9ab84"); pg(f, q((-22, -272), (-14, -298), (14, -298), (22, -278), (6, -284), (-10, -262), (-26, -206), (-40, -210)), "#2a1a16"); ln(f, q((16, -228), (76, -238)), "#d9ab84", 13 * z); ln(f, q((-14, -228), (-34, -246), (10, -240)), "#d9ab84", 13 * z); ln(f, q(*[(60 + 26 * math.cos(a), -238 + 66 * math.sin(a)) for a in [math.pi * (-.5 + i / 12) for i in range(13)]]), "#8a5a34", 7 * z); ln(f, q((60, -304), (10, -240), (60, -172)), "#e9e4da", 2.5 * z); ln(f, q((8, -240), (112, -238)), "#e9dcc0", 4 * z); pg(f, q((108, -246), (126, -238), (108, -230)), "#c9d0d6")
    return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 15)]
def s_tutun(p, t):
    """Kurutma iplerinde tütün yaprakları, dizen kadınlar."""
    b, e, k = _orta(p, t, 1310); c, f, kc = _yer(p, t); [rc(f, x, 1080, x + 18, YER + 8, "#6b4024") for x in (60, 430, 800, 1160)]; [ln(f, [(60, y), (1178, y)], "#8a5a34", 7) for y in (1090, 1210)]; r = random.Random(t)
    for y in (1096, 1216):
        for x in range(84, 1160, 27):
            if min(abs(x - q) for q in (69, 439, 809, 1169)) > 14: h = r.randint(74, 96); cc = r.choice(("#a8792f", "#8a6a2a", "#6f7a34", "#b88a3a")); pg(f, [(x, y), (x + 12, y + h * .45), (x, y + h), (x - 12, y + h * .45)], cc); ln(f, [(x, y), (x, y + h - 6)], karis(rgb(cc), rgb("#000000"), .25), 2)
    [_kadin(f, x, YER + 8, 1.12, u, v, "#e9dcc0") for x, u, v in ((250, "#a3392d", "#3a3a44"), (960, "#2f7f88", "#6b5a44"))]; el(f, 620, YER - 8, 96, 22, "#8a5a34"); [pg(f, [(620 + u, YER - 60 - abs(u) * -.3), (640 + u, YER - 22), (600 + u, YER - 22)], "#6f7a34" if u % 40 else "#8a6a2a") for u in range(-70, 71, 20)]; return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_seyhankopru(p, t, dag=False):
    """Geniş nehir üstünde çok kemerli taş köprü."""
    b, e, k = _orta(p, t, 1290); [(pg(e, [(x - 260, 1310), (x, y), (x + 260, 1310)], k), pg(e, [(x - 80, y + 90), (x, y), (x + 80, y + 90), (x + 30, y + 72), (x - 20, y + 98)], karis(rgb("#e4ebf0"), rgb(k), .12))) for x, y in (((250, 1030), (900, 1000)) if dag else ())]; [(rc(e, x - 5, 1180, x + 5, 1300, k), [pg(e, [(x, 1182), (x + s * a, 1178 + d), (x + s * a * 1.2, 1200 + d * 2), (x + s * 12, 1198)], karis(rgb("#3f7a4a"), rgb(k), .35)) for s in (-1, 1) for a, d in ((50, -18), (60, 10))]) for x in (() if dag else (90, 1140))]; r = random.Random(t); [rc(e, x, 1290 - r.randint(40, 90), x + 60, 1310, k) for x in range(180, 1080, 72)]; c, f = tuval(); kc = _k(p, 2); m = karis(rgb("#c9b48e"), rgb(kc), .1); g2 = karis(rgb(m), rgb("#000000"), .16); su(f, 1384, rgb(karis(rgb("#2f7a86"), rgb(kc), .4)), rgb(p[2]), t)
    pts = [(x, 1262 - 40 * math.sin(math.pi * x / AW)) for x in range(0, AW + 1, 40)]; pg(f, pts + [(AW, 1400), (0, 1400)], m); ln(f, [(x, y + 5) for x, y in pts], g2, 9); W = karis(rgb("#1c4a56"), rgb(kc), .45)
    for i in range(9): x = 70 + 137 * i; w = 46 + (9 if i == 4 else 0); yy = 1300 - 26 * math.sin(math.pi * x / AW); pg(f, [(x - w, 1402)] + [(x + w * math.cos(a), yy + w - w * math.sin(a)) for a in [math.pi - j * math.pi / 14 for j in range(15)]] + [(x + w, 1402)], W); pg(f, [(x + 60, 1402), (x + 68, 1340), (x + 78, 1402)], g2)
    [kisi(f, x, 1262 - 40 * math.sin(math.pi * x / AW) + 2, .62, kc, tp, "", rn, s) for x, tp, rn, s in ((430, "sac", None, 1), (560, "kadin", "#c98a2b", -1), (800, "cocuk", None, 1))]; return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_saatkule(p, t, yeni=False):
    """Çarşının üstünde yükselen kare tuğla saat kulesi."""
    b, e, k = _orta(p, t, 1310); c, f, kc = _yer(p, t); m = "#c08a5a"; g2 = "#8a5a3a"; X = 620; rc(f, X - 74, 1300, X + 74, YER + 8, "#cdb98e"); rc(f, X - 52, 860, X + 52, 1302, m); [ln(f, [(X - 52, y), (X + 52, y)], karis(rgb(m), rgb("#000000"), .1), 2) for y in range(880, 1300, 15)]; [rc(f, X - 66, y, X + 66, y + 14, "#cdb98e") for y in (850, 1296)]; el(f, X, 930, 42, 42, g2); el(f, X, 930, 36, 36, "#f6f1e6"); ln(f, [(X, 930), (X, 904)], "#17141c", 5); ln(f, [(X, 930), (X + 18, 938)], "#17141c", 5); [el(f, X + 30 * math.cos(a), 930 + 30 * math.sin(a), 2.4, 2.4, "#17141c") for a in [i * math.pi / 6 for i in range(12)]]; [kemer(f, X, y, y + 54, 13, g2) for y in (1010, 1110, 1210)]; rc(f, X - 40, 812, X + 40, 852, m); kemer(f, X, 818, 852, 14, g2); kubbe(f, X, 816, 34, "#6a7a7a"); kemer(f, X, 1326, YER + 8, 24, g2)
    for i, x in enumerate((20, 190, 360, 740, 910, 1080)): cc = ("#a3392d", "#c98a2b", "#2f7f88")[i % 3]; rc(f, x, 1290, x + 150, YER + 8, karis(rgb("#8a6a4a"), rgb(kc), .3)); [pg(f, [(x - 6 + 27 * j, 1290), (x + 21 + 27 * j, 1290), (x + 21 + 27 * j, 1324), (x - 6 + 27 * j, 1324)], cc if j % 2 else "#f1ece2") for j in range(6)]; rc(f, x + 20, 1352, x + 130, YER + 8, "#5a3a22")
    if yeni: [kisi(f, x, YER + 10, 1.05, cc, "sac", "", None, s) for x, cc, s in ((290, "#2f5f7a", 1), (930, "#5a6a72", -1))]; [_kadin(f, x, YER + 10, 1.0, u, "#22304a") for x, u in ((400, "#c98a2b"), (820, "#c8604a"))]
    else: [kisi(f, x, YER + 10, 1.0, kc, tp, "", rn, s) for x, tp, rn, s in ((300, "kepi", "#a3262e", 1), (480, "kadin", "#efe3c6", -1), (830, "kepi", "#a3262e", -1))]
    return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_lokman(p, t):
    """Köprüden geçerken elindeki sayfaları nehre uçan hekim."""
    b, e, k = _orta(p, t, 1290); su(e, 1330, rgb(karis(rgb("#2f7a86"), rgb(_u(p, 1, 0)), .45)), rgb(p[2]), t); c, f = tuval(); kc = _k(p, 2); m = karis(rgb("#c9b48e"), rgb(kc), .12); pg(f, [(0, 1330), (200, 1270), (520, 1240), (820, 1270), (1000, 1330), (1000, 1420), (0, 1420)], m); [kemer(f, x, 1300, 1424, 56, karis(rgb("#1c4a56"), rgb(kc), .45)) for x in (150, 340, 530, 720, 890)]; su(f, 1404, rgb(karis(rgb("#2f7a86"), rgb(kc), .4)), rgb(p[2]), t + 2); kisi(f, 480, 1246, 1.25, kc, "sarik", "", "#f1ece2", 1); ln(f, [(520, 1080), (580, 1040), (620, 1030)], kc, 19); r = random.Random(t)
    [pg(f, [(x + 18 * math.cos(a + u), y + 18 * math.sin(a + u)) for u in (.6, 2.5, 3.8, 5.6)], "#f3e8cc") for x, y, a in ((660, 1000, .3), (730, 1060, 1.2), (800, 1010, 2.1), (850, 1120, .8), (920, 1190, 1.7), (980, 1290, .4), (1060, 1370, 2.4), (770, 1170, 2.8))]; [ln(f, [(x, 1290), (x, 1240)], "#4f8a4a", 5) for x in ()]; return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 14)]
def _oto(f, X, Y, z, cc):
    """1960'lar tarzı, belirli bir modele benzemeyen sıradan otomobil."""
    q = lambda *a: [(X + z * u, Y + z * v) for u, v in a]; pg(f, q((-190, -26), (-186, -74), (-96, -82), (-62, -128), (60, -128), (98, -84), (180, -76), (194, -50), (194, -26)), cc); pg(f, q((-82, -84), (-54, -118), (-6, -118), (-6, -84)), "#bcd4de"); pg(f, q((6, -84), (6, -118), (54, -118), (82, -84)), "#bcd4de"); ln(f, q((-186, -56), (192, -56)), "#c9d0d6", 5 * z); rc(f, *q((-198, -36))[0], *q((-170, -24))[0], "#c9d0d6"); rc(f, *q((172, -36))[0], *q((202, -24))[0], "#c9d0d6"); el(f, *q((184, -62))[0], 10 * z, 10 * z, "#ffe7a0"); [(el(f, *q((u, -24))[0], 31 * z, 31 * z, "#17141c"), el(f, *q((u, -24))[0], 15 * z, 15 * z, "#c9d0d6")) for u in (-118, 116)]
def s_otofabrika(p, t):
    """1961: demiryolu atölyesinde otomobil yapan mühendis ve işçiler."""
    b, e, k = _oda(p, t); rc(e, 0, 1010, AW, 1402, karis(rgb("#5a646c"), rgb(k), .5)); [(rc(e, x, 1050, x + 130, 1190, p[6]), [rc(e, x + u, 1050, x + u + 6, 1190, k) for u in (40, 84)], rc(e, x, 1116, x + 130, 1122, k)) for x in (60, 260, 850, 1050)]; ln(e, [(0, 1030), (AW, 1030)], "#e0a02a", 14); ln(e, [(620, 1030), (620, 1130)], "#c9d0d6", 5); rc(e, 575, 1130, 665, 1180, "#8a949c"); c, f, kc = _yer(p, t); _oto(f, 620, YER + 6, 1.55, "#25262e"); [kisi(f, x, YER + 8, z, cc, "sac", "", None, s) for x, z, cc, s in ((170, 1.2, "#2f5f7a", 1), (270, 1.15, "#e9e4da", 1), (1000, 1.15, "#2f5f7a", -1), (1100, 1.2, "#6b7a86", -1))]; ln(f, [(306, 1240), (350, 1290)], "#e9e4da", 13); return [Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_ototoren(p, t):
    """Bayraklı caddede duran otomobil ve şaşkın kalabalık."""
    b, e, k = _orta(p, t, 1310); m = karis(rgb("#cfc4ac"), rgb(k), .35); [(rc(e, x, 1402 - h, x + 180, 1402, m), [rc(e, x + u, y, x + u + 24, y + 34, p[6]) for u in (22, 78, 134) for y in range(1424 - h, 1370, 62)]) for x, h in ((0, 250), (200, 310), (850, 290), (1050, 240))]; ln(e, [(0, 1090), (420, 1126), (840, 1126), (1240, 1090)], "#e9dcc0", 4); [bayrak(e, x, 1124 - abs(x - 600) * .045, 62, 0) for x in range(60, 1180, 160)]; c, f, kc = _yer(p, t); [kisi(f, x, YER - 4, 1.0, cc, "sac", "", None, s) for x, cc, s in ((90, "#4a5560", 1), (190, "#5a5148", 1), (1050, "#2f4f6a", -1), (1150, "#4a5560", -1))]; _kadin(f, 290, YER - 2, .95, "#c98a2b", "#22304a"); _kadin(f, 950, YER - 2, .95, "#a3392d", "#22304a"); _oto(f, 620, YER + 26, 1.35, "#25262e"); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_luletasi(p, t):
    """Beyaz taşı bıçakla oyan usta, rafta biblolar."""
    b, e, k = _oda(p, t); rc(e, 0, 1010, AW, 1402, karis(rgb("#5a4634"), rgb(k), .55)); rc(e, 80, 1160, 1160, 1174, "#8a5a34"); W = "#f3efe4"; G = "#d2c9b4"
    for i, x in enumerate(range(130, 1150, 112)):
        if i % 3 == 0: el(e, x, 1128, 22, 32, W); el(e, x, 1090, 13, 15, W); rc(e, x - 20, 1150, x + 20, 1161, G)
        elif i % 3 == 1: pg(e, [(x - 26, 1160), (x - 18, 1100), (x + 18, 1100), (x + 26, 1160)], W); [el(e, x, y, 7, 7, G) for y in (1116, 1138)]
        else: [el(e, x + 24 * math.cos(a), 1130 + 24 * math.sin(a), 8, 8, W) for a in [j * math.pi / 5 for j in range(10)]]
    c, f, kc = _yer(p, t); kisi(f, 440, YER + 8, 1.3, kc, "sac", "", None, 1); rc(f, 320, 1322, 960, 1344, "#8a5a34"); [rc(f, x, 1344, x + 26, YER + 8, "#6b4024") for x in (350, 910)]; pg(f, [(600, 1322), (590, 1272), (620, 1240), (664, 1250), (680, 1290), (668, 1322)], W); [ln(f, a, G, 5) for a in ([(606, 1286), (660, 1276)], [(612, 1304), (664, 1300)])]; r = random.Random(t); [el(f, r.uniform(700, 900), r.uniform(1310, 1320), r.uniform(4, 11), 4, W) for _ in range(22)]; ln(f, [(480, 1226), (546, 1270), (580, 1262)], kc, 20); ln(f, [(576, 1262), (612, 1256)], "#c9d0d6", 6); return [Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_mozole(p, t):
    """Sütunlu dev anıt mezar, piramit çatı ve at arabalı heykel."""
    b, e, k = _orta(p, t, 1290); su(e, 1320, rgb(karis(rgb("#2f7a96"), rgb(_u(p, 1, 0)), .45)), rgb(p[2]), t); c, f, kc = _yer(p, t); m = "#ece4d2"; g2 = "#c4b698"; rc(f, 360, 1230, 880, YER + 8, m); [ln(f, [(360, y), (880, y)], g2, 4) for y in (1262, 1310, 1356)]; rc(f, 340, 1214, 900, 1234, g2); rc(f, 400, 1060, 840, 1216, karis(rgb("#8a7a62"), rgb(kc), .3)); [(rc(f, x - 11, 1062, x + 11, 1214, m), ln(f, [(x + 3, 1070), (x + 3, 1206)], g2, 2)) for x in range(396, 850, 56)]; rc(f, 370, 1040, 870, 1064, g2); [rc(f, 386 + 22 * i, 1022 - 17 * i, 854 - 22 * i, 1041 - 17 * i, m if i % 2 else g2) for i in range(9)]; rc(f, 576, 868, 664, 888, g2); [pg(f, [(x, 868), (x + 6, 838), (x + 40, 834), (x + 54, 812), (x + 66, 824), (x + 56, 842), (x + 50, 868), (x + 40, 868), (x + 34, 850), (x + 14, 852), (x + 10, 868)], m) for x in (592, 612)]; [(rc(f, x - 26, 1192, x + 26, 1216, g2)) for x in ()]
    [_ada(f, x, YER + 10, 1.0, cc, s=s) for x, cc, s in ((180, "#a3392d", 1), (270, "#f1ece2", 1), (980, "#2f7f88", -1))]; return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_batik(p, t):
    """Deniz dibinde batık gemi kalıntısı, külçeler, amforalar ve dalgıç."""
    b, e = tuval(); d1 = karis(rgb("#0f4a66"), rgb(p[0]), .25); rc(e, 0, 0, AW, H, d1); [pg(e, [(x - 60, 0), (x + 30, 0), (x + 200 + i * 20, 1420), (x - 20 + i * 20, 1420)], karis(rgb(d1), rgb("#7ac0cc"), .1)) for i, x in enumerate((140, 480, 860))]; r = random.Random(t); [el(e, r.uniform(0, AW), r.uniform(700, 1240), r.uniform(3, 7), r.uniform(3, 7), karis(rgb(d1), rgb("#cfeef2"), .4)) for _ in range(46)]; [(el(e, x, y, 26, 10, "#e0a02a"), pg(e, [(x - 22, y), (x - 40, y - 11), (x - 40, y + 11)], "#e0a02a")) for x, y in ((880, 960), (960, 1000), (850, 1030))]
    c, f = tuval(); km = karis(rgb("#b8a06a"), rgb(d1), .5); pg(f, [(0, 1330)] + [(x, 1340 + 16 * math.sin(x / 90)) for x in range(0, AW + 1, 40)] + [(AW, H), (0, H)], km); w = "#5a3f28"; [ln(f, [(x, 1370), (x - 26, 1300 - h * .3), (x - 8, 1250 - h)], w, 13) for x, h in ((420, 0), (510, 26), (600, 36), (690, 26), (780, 0))]; ln(f, [(330, 1350), (600, 1376), (880, 1346)], w, 22); [_amfora(f, x, y, z, cc) for x, y, z, cc in ((180, 1350, 1.1, "#b8653a"), (260, 1376, .9, "#a3563a"), (960, 1360, 1.1, "#b8653a"), (1070, 1376, .95, "#a3563a"))]; [pg(f, [(x - 34, y - 20), (x, y - 12), (x + 34, y - 20), (x + 26, y), (x + 34, y + 20), (x, y + 12), (x - 34, y + 20), (x - 26, y)], "#3f9a86") for x, y in ((470, 1400), (560, 1412), (650, 1404), (740, 1414), (610, 1372))]
    X, Y = 560, 1010; ln(f, [(X - 20, Y + 10), (X - 110, Y - 30), (X - 170, Y - 26)], "#17202c", 26); ln(f, [(X - 20, Y + 16), (X - 100, Y + 30), (X - 160, Y + 20)], "#17202c", 26); [pg(f, [(a, b2 - 10), (a - 60, b2 - 26), (a - 58, b2 + 14), (a, b2 + 10)], "#e0a02a") for a, b2 in ((X - 166, Y - 26), (X - 156, Y + 20))]; ln(f, [(X - 24, Y + 12), (X + 66, Y + 34)], "#17202c", 46); ln(f, [(X - 10, Y - 18), (X + 48, Y - 4)], "#8a949c", 26); ln(f, [(X + 56, Y + 40), (X + 110, Y + 90), (X + 140, Y + 120)], "#17202c", 17); el(f, X + 98, Y + 40, 25, 25, "#17202c"); el(f, X + 110, Y + 46, 16, 13, "#bcd4de"); [el(f, X + 120 + 8 * i, Y - 10 - 40 * i, 7 + 2 * i, 7 + 2 * i, "#bfe4ea") for i in range(5)]
    return [Katman(bitir(b), 4), Katman(bitir(c), 14)]
def s_bodrumkale(p, t):
    """Kayalık burunda kale ve önünde tekneler."""
    b, e, k = _orta(p, t, 1270); su(e, 1300, rgb(karis(rgb("#2f8a9a"), rgb(_u(p, 1, 0)), .4)), rgb(p[2]), t); r = random.Random(t); [rc(e, x, 1262 - 6 * (x % 4), x + 34, 1300, karis(rgb("#f3ede0"), rgb(k), .3)) for x in range(10, 300, 42)]; c, f = tuval(); kc = _k(p, 2); m = karis(rgb("#cdb48a"), rgb(kc), .12); m2 = karis(rgb(m), rgb("#000000"), .12); pg(f, [(330, 1410), (400, 1310), (1180, 1290), (1240, 1320), (1240, 1410)], karis(rgb("#8a7a62"), rgb(kc), .35)); rc(f, 420, 1220, 1200, 1316, m); [rc(f, x, 1204, x + 22, 1224, m) for x in range(420, 1190, 42)]
    for x, w, h in ((470, 90, 1100), (690, 110, 1010), (850, 90, 1060), (1040, 120, 1090)): rc(f, x, h, x + w, 1300, m2 if h > 1050 else m); [rc(f, x + u, h - 18, x + u + 18, h + 2, m2 if h > 1050 else m) for u in range(0, w - 10, 32)]; [kemer(f, x + w / 2, y, y + 36, 9, p[6]) for y in range(h + 34, 1200, 74)]
    ln(f, [(745, 992), (745, 920)], "#e9dcc0", 6); bayrak(f, 748, 922, 84, 0); [(pg(f, [(x - 74 * z, 1396), (x + 74 * z, 1396), (x + 48 * z, 1396 + 28 * z), (x - 54 * z, 1396 + 28 * z)], "#8a5a34"), ln(f, [(x, 1396), (x, 1396 - 150 * z)], "#6b4024", 6), pg(f, [(x + 6, 1396 - 142 * z), (x + 60 * z, 1384), (x + 6, 1384)], "#f6f1e6")) for x, z in ((130, 1.2), (290, .9))]; s2, n = tuval(); su(n, 1412, rgb(karis(rgb("#2f8a9a"), rgb(kc), .45)), rgb(p[2]), t + 3); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13), Katman(bitir(s2), 18, 3)]
def _peri(f, x, y, w, h, m, sp, pen=None):
    pg(f, [(x - w, y), (x - w * .5, y - h * .7), (x - w * .34, y - h), (x + w * .34, y - h), (x + w * .5, y - h * .7), (x + w, y)], m); pg(f, [(x - w * .62, y - h + 6), (x - w * .1, y - h - w * .95), (x + w * .16, y - h - w * .9), (x + w * .62, y - h + 6)], sp)
    if pen: [kemer(f, x + u * w, y - v * h, y - v * h + 34, 9, pen) for u, v in ((-.16, .62), (.2, .4), (-.3, .3))]
def s_peribaca(p, t):
    """Peribacaları vadisi ve gökte balonlar."""
    b, e, k = _orta(p, t, 1320); [_peri(e, x, 1402, w, h, karis(rgb("#d8b890"), rgb(k), .5), karis(rgb("#6b5a4a"), rgb(k), .5)) for x, w, h in ((60, 50, 190), (330, 46, 230), (560, 44, 170), (900, 50, 210), (1160, 54, 240))]
    for x, y, z, c1, c2 in ((250, 830, 1.1, "#c8434a", "#f1ece2"), (640, 760, .8, "#e0a02a", "#2f7f88"), (980, 850, 1.25, "#2f7f88", "#f1ece2")): el(e, x, y, 62 * z, 66 * z, c1); el(e, x, y, 34 * z, 66 * z, c2); el(e, x, y, 12 * z, 66 * z, c1); pg(e, [(x - 40 * z, y + 48 * z), (x + 40 * z, y + 48 * z), (x + 13 * z, y + 92 * z), (x - 13 * z, y + 92 * z)], c1); [ln(e, [(x + s * 12 * z, y + 92 * z), (x + s * 11 * z, y + 110 * z)], "#5a3a22", 2) for s in (-1, 1)]; rc(e, x - 14 * z, y + 110 * z, x + 14 * z, y + 130 * z, "#6b4024")
    c, f, kc = _yer(p, t); [_peri(f, x, YER + 8, w, h, karis(rgb("#e4c8a0"), rgb(kc), d), "#6b5a4a", p[6] if h > 230 else None) for x, w, h, d in ((170, 78, 270, .1), (300, 60, 190, .18), (760, 84, 290, .08), (900, 70, 240, .16), (1030, 60, 180, .1))]; kisi(f, 500, YER + 10, 1.0, "#2f5f7a", "sac", "", None, 1); _kadin(f, 580, YER + 10, .95, "#c98a2b", "#22304a"); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_yeralti(p, t):
    """Kesit: yer altında kat kat odalar, kuyu ve taş kapı."""
    b, e, k = _orta(p, t, 1000); [_peri(e, x, 1010, w, h, karis(rgb("#e4c8a0"), rgb(k), .3), karis(rgb("#6b5a4a"), rgb(k), .3)) for x, w, h in ((150, 44, 130), (1050, 50, 150))]; rc(e, 560, 930, 680, 1010, karis(rgb("#d8c09a"), rgb(k), .2)); pg(e, [(548, 932), (620, 890), (692, 932)], "#8a4530"); rc(e, 606, 962, 634, 1010, p[6]); c, f = tuval(); kc = _k(p, 2); m = karis(rgb("#b8946a"), rgb(kc), .28); rc(f, 0, 1000, AW, H, m); D = "#2a1c14"; I = "#e8a84a"; rc(f, 606, 1000, 634, 1500, D)
    for j, (y, xs) in enumerate(((1040, (120, 350, 800, 1030)), (1170, (210, 440, 760, 980)), (1300, (110, 330, 850, 1080)), (1430, (240, 460, 780, 1000)))):
        rc(f, xs[0], y + 52, xs[-1], y + 78, D)
        for i, x in enumerate(xs): pg(f, [(x - 84, y + 84), (x - 84, y + 26), (x - 60, y), (x + 60, y), (x + 84, y + 26), (x + 84, y + 84)], D); el(f, x + 54, y + 34, 20, 20, karis(rgb(I), rgb(D), .55)); el(f, x + 54, y + 34, 6, 9, "#ffd27a"); (_ada(f, x - 26, y + 84, .52, ("#a3392d", "#2f7f88", "#c98a2b", "#f1ece2")[(i + j) % 4]) if (i + j) % 3 else [_amfora(f, x + u, y + 64, .42) for u in (-50, -20, 10)])
    [el(f, x, y, 36, 36, karis(rgb("#8a7050"), rgb(kc), .15)) or el(f, x, y, 9, 9, D) for x, y in ((706, 1100), (560, 1366))]; return [Katman(bitir(_uzak(p, t, 1000)), 3), Katman(bitir(b), 5), Katman(bitir(c), 10)]
def s_duvarkirik(p, t):
    """Evin bodrumunda yıkılan duvarın ardında karanlık tünel."""
    b, e, k = _oda(p, t); rc(e, 0, 1000, AW, 1402, karis(rgb("#a08a6a"), rgb(k), .5)); [ln(e, [(0, y), (AW, y)], karis(rgb("#5a4a3a"), rgb(k), .5), 4) for y in range(1000, 1402, 52)]; r = random.Random(t); [ln(e, [(x + (26 if j % 2 else 0), 1000 + 52 * j), (x + (26 if j % 2 else 0), 1052 + 52 * j)], karis(rgb("#5a4a3a"), rgb(k), .5), 4) for j in range(8) for x in range(0, AW, 104)]; pg(e, [(560, 1402), (530, 1300), (570, 1210), (550, 1130), (640, 1070), (730, 1090), (800, 1060), (880, 1140), (860, 1230), (910, 1320), (890, 1402)], "#120d0b"); pg(e, [(640, 1402), (660, 1230), (720, 1170), (780, 1230), (800, 1402)], "#2a1c14"); el(e, 720, 1290, 34, 40, "#5a3418"); el(e, 720, 1294, 9, 14, "#ffc247"); c, f, kc = _yer(p, t); [pg(f, [(x - z, YER + 8), (x - z * .7, YER - z * .8), (x + z * .5, YER - z), (x + z, YER + 8)], "#a08a6a") for x, z in ((500, 34), (570, 48), (650, 26), (860, 38), (930, 30), (990, 20))]; kisi(f, 340, YER + 8, 1.3, "#6b7a86", "sac", "", None, 1); ln(f, [(380, 1220), (440, 1180)], "#6b7a86", 18); ln(f, [(410, 1240), (478, 1120)], "#8a5a34", 9); rc(f, 446, 1096, 520, 1130, "#8a949c"); return [Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_kerpicsaray(p, t):
    """Höyük üstünde kerpiç saray, avluda yiyecek sırası."""
    b, e, k = _orta(p, t, 1310); c, f, kc = _yer(p, t); m = karis(rgb("#c9955e"), rgb(kc), .08); g2 = karis(rgb(m), rgb("#000000"), .16); pg(f, [(60, YER + 8), (200, 1330), (1040, 1330), (1180, YER + 8)], karis(rgb("#8a6a44"), rgb(kc), .3)); [(rc(f, x, y, x2, 1334, m), [rc(f, u, y - 10, u + 14, y + 2, g2) for u in range(x + 8, x2 - 10, 34)]) for x, y, x2 in ((230, 1170, 430), (400, 1110, 840), (810, 1160, 1010))]; [ln(f, [(400, y), (840, y)], g2, 2) for y in range(1130, 1330, 22)]; rc(f, 566, 1200, 674, 1334, "#3a2416"); [(el(f, x, 1240, 24, 26, "#a3392d"), el(f, x, 1240, 15, 17, "#f1ece2"), el(f, x, 1240, 6, 8, "#17141c"), pg(f, [(x - 26, 1300), (x, 1264), (x + 26, 1300)], "#a3392d")) for x in (480, 760)]; [rc(f, x, 1220, x + 34, 1262, "#3a2416") for x in (290, 900)]
    [_ada(f, x, YER + 10, 1.05, cc, s=1) for x, cc in ((150, "#a3392d"), (240, "#f1ece2"), (330, "#2f7f88"), (420, "#c98a2b"))]; _ada(f, 640, YER + 10, 1.15, "#7a3a8a", s=-1); [_amfora(f, x, YER - 22, .72) for x in (730, 780, 830)]; [el(f, x, YER - 2, 28, 12, "#d8b06a") for x in (520, 570)]; return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_kilicvitrin(p, t):
    """Müzede dokuz eski kılıçlık vitrin."""
    b, e, k = _oda(p, t); rc(e, 0, 1010, AW, 1402, karis(rgb("#3a4450"), rgb(k), .55)); [pg(e, [(x - 20, 1010), (x + 20, 1010), (x + 90, 1402), (x - 90, 1402)], karis(rgb("#ffe7a0"), rgb(k), .8)) for x in (400, 620, 840)]; c, f, kc = _yer(p, t); rc(f, 280, 1330, 960, YER + 8, "#4a3a34"); rc(f, 292, 1064, 948, 1330, "#25313c")
    for i in range(9): x = 336 + 71 * i; pg(f, [(x, 1092), (x + 11, 1120), (x + 8, 1240), (x - 8, 1240), (x - 11, 1120)], "#8fa08a"); ln(f, [(x, 1104), (x, 1238)], "#c2ccb8", 3); rc(f, x - 17, 1240, x + 17, 1250, "#6f8070"); rc(f, x - 6, 1250, x + 6, 1290, "#6f8070"); el(f, x, 1296, 11, 9, "#6f8070")
    [ln(f, a, "#dfe6ea", 5) for a in ([(292, 1064), (948, 1064)], [(292, 1064), (292, 1330)], [(948, 1064), (948, 1330)])]; kisi(f, 150, YER + 8, 1.15, "#2f5f7a", "sac", "", None, 1); _kadin(f, 1080, YER + 8, 1.05, "#c98a2b", "#22304a"); return [Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_kayisi(p, t, mv="#f0a03a"):
    """Kayısı ağaçları ve sepet dolduran köylüler."""
    b, e, k = _orta(p, t, 1310); c, f, kc = _yer(p, t); r = random.Random(t)
    for x, z in ((180, 1.1), (620, 1.25), (1060, 1.1)): ln(f, [(x, YER + 8), (x - 6, 1290), (x + 4, 1200)], "#5a3a22", 26 * z); [ln(f, [(x, 1260), (x + s * 70 * z, 1170)], "#5a3a22", 13 * z) for s in (-1, 1)]; [el(f, x + u * z, 1130 + v * z, w * z, w * .8 * z, cc) for u, v, w, cc in ((-80, 10, 74, "#3f7a3a"), (80, 10, 74, "#3f7a3a"), (0, -50, 88, "#4f8a4a"), (0, 20, 80, "#4f8a4a"))]; [el(f, x + r.uniform(-130, 130) * z, 1130 + r.uniform(-90, 60) * z, 11, 11, mv) for _ in range(26)]
    _kadin(f, 390, YER + 8, 1.12, "#a3392d", "#3a3a44", "#e9dcc0"); kisi(f, 850, YER + 8, 1.2, "#5a6a72", "sac", "", None, -1); [(pg(f, [(x - 52, YER - 46), (x + 52, YER - 46), (x + 38, YER + 8), (x - 38, YER + 8)], "#a8743a"), [el(f, x + u, YER - 50 - (j % 2) * 9, 13, 13, mv) for j, u in enumerate(range(-40, 41, 16))]) for x in (490, 750)]; return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_sapka(p, t):
    """1925: elinde şapkayla halkı selamlayan adam."""
    b, e, k = _orta(p, t, 1310); m = karis(rgb("#efe6d2"), rgb(k), .3)
    for x in (0, 190, 380, 720, 910, 1100): rc(e, x + 8, 1290, x + 150, 1402, karis(rgb("#a89a82"), rgb(k), .35)); rc(e, x, 1170, x + 160, 1294, m); [ln(e, [(x + u, 1170), (x + u, 1294)], "#5a3a22", 6) for u in (2, 80, 158)]; pg(e, [(x - 14, 1172), (x + 80, 1118), (x + 174, 1172)], "#8a4530"); [rc(e, x + u, 1204, x + u + 28, 1256, p[6]) for u in (26, 106)]
    c, f, kc = _yer(p, t); X = 620; kisi(f, X, YER + 8, 1.35, "#e4dcc8", "sac", "", None, 1); ln(f, [(X + 40, 1190), (X + 92, 1120), (X + 100, 1070)], "#e4dcc8", 21); el(f, X + 102, 1056, 46, 11, "#f3ecd8"); pg(f, [(X + 74, 1054), (X + 80, 1022), (X + 124, 1022), (X + 130, 1054)], "#f3ecd8"); rc(f, X + 76, 1042, X + 129, 1052, "#3a2a22"); [kisi(f, x, YER + 10, 1.05, kc, tp, "", rn, s) for x, tp, rn, s in ((130, "kepi", "#a3262e", 1), (240, "kadin", "#efe3c6", 1), (350, "sac", None, 1), (900, "sac", None, -1), (1010, "kepi", "#a3262e", -1), (1120, "kadin", "#c98a2b", -1))]; return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 14)]
def s_civisizcami(p, t):
    """Kalem işi süslü ahşap cami içi."""
    b, e, k = _oda(p, t); w = "#8a5230"; rc(e, 0, 1000, AW, 1402, karis(rgb("#e4d6b4"), rgb(k), .5)); [rc(e, x, 1000, x + 46, 1030, w) for x in range(0, AW, 92)]; rc(e, 0, 1028, AW, 1052, w); [(pg(e, [(x, 1034), (x + 9, 1040), (x, 1046), (x - 9, 1040)], "#e0b040"), pg(e, [(x + 30, 1034), (x + 39, 1040), (x + 30, 1046), (x + 21, 1040)], "#c8434a")) for x in range(20, AW, 60)]; [kemer(e, x, 1120, 1240, 36, p[6]) for x in (110, 340, 900, 1130)]; kemer(e, 620, 1110, 1402, 84, "#2f7f88"); kemer(e, 620, 1140, 1402, 58, "#1f5560"); [el(e, 620, y, 11, 11, "#e0b040") for y in (1200, 1250, 1300)]; c, f, kc = _yer(p, t)
    for x in (230, 460, 780, 1010): rc(f, x - 19, 1090, x + 19, YER + 8, w); pg(f, [(x - 48, 1056), (x + 48, 1056), (x + 19, 1110), (x - 19, 1110)], w); [pg(f, [(x, y), (x + 13, y + 16), (x, y + 32), (x - 13, y + 16)], cc) for y, cc in ((1070, "#e0b040"), (1130, "#c8434a"), (1190, "#2f8a7a"), (1250, "#e0b040"), (1310, "#c8434a"))]
    [kisi(f, x, YER + 10, 1.0, kc, "sarik", "", rn, s) for x, rn, s in ((345, "#f1ece2", 1), (895, "#f1ece2", -1))]; rc(f, 0, YER + 6, AW, 1470, "#7a2a2a"); [pg(f, [(x, 1412), (x + 30, 1436), (x, 1460), (x - 30, 1436)], "#d9a03a") for x in range(40, AW, 96)]; return [Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_zeustapinak(p, t):
    """Yüksek platformda sütunları ayakta duran tapınak."""
    b, e, k = _orta(p, t, 1310); c, f, kc = _yer(p, t); m = "#e4dac2"; g2 = "#b8ab8f"; pg(f, [(120, YER + 8), (220, 1340), (1020, 1340), (1120, YER + 8)], karis(rgb("#9a8a6a"), rgb(kc), .25)); _tapinak(f, 280, 960, 1110, 1316, 8, m, g2, karis(rgb("#7a6a52"), rgb(kc), .3)); rc(f, 580, 1160, 660, 1316, p[6]); [el(f, x, YER - 6, 24, 24, g2) for x in (160, 1090)]; [_ada(f, x, YER + 10, .95, cc, s=s) for x, cc, s in ((420, "#a3392d", 1), (800, "#f1ece2", -1))]; return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_fiyatduvar(p, t):
    """Yuvarlak pazar yapısının yazılı duvarı önünde alışveriş."""
    b, e, k = _orta(p, t, 1310); c, f, kc = _yer(p, t); m = "#dccfb0"; g2 = "#a8997a"; pg(f, [(180, YER + 8), (180, 1130), (300, 1100), (620, 1088), (940, 1100), (1060, 1130), (1060, YER + 8)], m); ln(f, [(180, 1134), (300, 1104), (620, 1092), (940, 1104), (1060, 1134)], g2, 14); r = random.Random(t)
    for y in range(1150, 1300, 18):
        x = 220
        while x < 1010:
            w = r.randint(10, 32)
            if not 575 < x < 665 and not 575 < x + w < 665: ln(f, [(x, y), (x + w, y)], "#7a6a4a", 5)
            x += w + 8
    kemer(f, 620, 1150, YER + 8, 46, "#5a4a36"); [(rc(f, x, 1336, x + 170, 1350, "#8a5a34"), [rc(f, x + u, 1350, x + u + 12, YER + 8, "#6b4024") for u in (10, 148)]) for x in (240, 830)]; [_amfora(f, x, 1312, .5) for x in (270, 310)]; [el(f, x, 1326, 17, 13, cc) for x, cc in ((350, "#c8434a"), (384, "#7a9a3a"), (860, "#e0a02a"), (896, "#c8434a"), (932, "#7a9a3a"))]; [_ada(f, x, YER + 10, z, cc, s=s) for x, z, cc, s in ((200, 1.1, "#2f7f88", 1), (470, 1.1, "#f1ece2", -1), (780, 1.1, "#a3392d", 1), (1040, 1.1, "#c98a2b", -1))]; return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_cini(p, t):
    """Tabağa fırçayla çini deseni işleyen usta."""
    b, e, k = _oda(p, t); rc(e, 0, 1010, AW, 1402, karis(rgb("#e4dcc8"), rgb(k), .62)); M = "#1f5fa0"; T = "#2f9aa0"; K = "#c8434a"
    def tabak(d, x, y, z): el(d, x, y, 52 * z, 52 * z, M); el(d, x, y, 46 * z, 46 * z, "#f6f3ea"); [el(d, x + 33 * z * math.cos(a), y + 33 * z * math.sin(a), 7 * z, 7 * z, T if j % 2 else M) for j, a in enumerate([i * math.pi / 6 for i in range(12)])]; [pg(d, [(x, y), (x + 20 * z * math.cos(a - .3), y + 20 * z * math.sin(a - .3)), (x + 26 * z * math.cos(a), y + 26 * z * math.sin(a)), (x + 20 * z * math.cos(a + .3), y + 20 * z * math.sin(a + .3))], K) for a in [i * math.pi / 3 for i in range(6)]]; el(d, x, y, 6 * z, 6 * z, M)
    [tabak(e, x, 1096, 1.1) for x in range(100, 1200, 148)]; rc(e, 40, 1162, 1200, 1174, "#8a5a34"); c, f, kc = _yer(p, t); kisi(f, 420, YER + 8, 1.3, kc, "sarik", "", "#f1ece2", 1); rc(f, 300, 1322, 1000, 1344, "#8a5a34"); [rc(f, x, 1344, x + 26, YER + 8, "#6b4024") for x in (330, 950)]; tabak(f, 660, 1246, 1.45); ln(f, [(462, 1226), (530, 1262), (560, 1250)], kc, 20); ln(f, [(556, 1254), (608, 1240)], "#8a5a34", 6); [(rc(f, x, 1290, x + 38, 1322, cc)) for x, cc in ((790, M), (838, T), (886, K))]; return [Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_fincan(p, t):
    """1766: atölyede fincan yapan ustalar, kâtip deftere yazıyor."""
    b, e, k = _oda(p, t); rc(e, 0, 1010, AW, 1402, karis(rgb("#8a6a4a"), rgb(k), .55)); [rc(e, 40, y, 1200, y + 10, "#6b4024") for y in (1110, 1200)]; [(pg(e, [(x - 17, y - 28), (x + 17, y - 28), (x + 11, y), (x - 11, y)], "#f3efe4"), ln(e, [(x - 15, y - 17), (x + 15, y - 17)], "#1f5fa0", 5)) for y in (1110, 1200) for x in range(76, 1180, 52)]; c, f, kc = _yer(p, t); [kisi(f, x, YER + 8, 1.15, kc, "sarik", "", rn, s) for x, rn, s in ((170, "#c98a2b", 1), (400, "#35a3b0", -1), (1040, "#f1ece2", -1))]; el(f, 285, 1330, 62, 14, "#8a5a34"); rc(f, 276, 1340, 294, YER + 6, "#6b4024"); pg(f, [(262, 1322), (258, 1286), (312, 1286), (308, 1322)], "#b8794a"); rc(f, 700, 1300, 990, 1320, "#8a5a34"); [rc(f, x, 1320, x + 20, YER + 8, "#6b4024") for x in (720, 950)]; pg(f, [(780, 1296), (850, 1284), (920, 1296), (920, 1302), (780, 1302)], "#f3e8cc"); ln(f, [(1000, 1220), (940, 1262), (900, 1278)], kc, 18); ln(f, [(902, 1286), (924, 1240)], "#f1ece2", 5); return [Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_saatbugun(p, t):
    """Aynı saat kulesi, günümüz insanlarıyla."""
    return s_saatkule(p, t, True)
def s_sarimsak(p, t):
    """Tarlada sarımsak toplayanlar, asılı örgüler ve sepet."""
    b, e, k = _orta(p, t, 1310); c, f, kc = _yer(p, t); W = "#f3ecdf"; G = "#cdbfae"
    def bas(x, y, z): pg(f, [(x - 5 * z, y - 18 * z), (x - 3 * z, y - 52 * z), (x + 3 * z, y - 52 * z), (x + 5 * z, y - 18 * z)], G); el(f, x, y, 22 * z, 20 * z, W); pg(f, [(x - 12 * z, y - 14 * z), (x, y - 34 * z), (x + 12 * z, y - 14 * z)], W); [ln(f, [(x, y - 26 * z), (x + u * z, y), (x + u * .5 * z, y + 17 * z)], G, 2.5) for u in (-11, 0, 11)]
    [rc(f, x, 1080, x + 16, YER + 8, "#6b4024") for x in (330, 894)]; rc(f, 320, 1074, 920, 1088, "#8a5a34"); [(ln(f, [(x, 1086), (x, 1310)], "#a8925a", 9), [bas(x + (15 if j % 2 else -15), 1142 + 34 * j, .95) for j in range(6)]) for x in (410, 515, 620, 725, 830)]; kisi(f, 170, YER + 8, 1.2, "#5a6a72", "sac", "", None, 1); _kadin(f, 1060, YER + 8, 1.12, "#a3392d", "#3a3a44", "#e9dcc0"); [bas(620 + u, YER - 52, 1) for u in (-46, -16, 16, 46)]; pg(f, [(544, YER - 46), (696, YER - 46), (674, YER + 8), (566, YER + 8)], "#a8743a"); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
SEHIR4 = 1                                                                   # Şehirlerin hikâyeleri 28-36
def s_madalya(p, t):
    """Kale burcunda, üstüne kırmızı kurdeleli madalya takılmış bayrak."""
    b, e, k = _orta(p, t, 1310); c, f, kc = _yer(p, t); pg(f, [(120, YER + 8), (260, 1290), (980, 1290), (1120, YER + 8)], karis(rgb("#7a6a52"), rgb(kc), .35)); ks = karis(rgb("#c9a878"), rgb(kc), .1); rc(f, 280, 1200, 960, 1300, ks); [rc(f, x, 1184, x + 26, 1204, ks) for x in range(280, 950, 48)]; [(rc(f, x, 1140, x + 100, 1306, ks), [rc(f, x + 36 * i, 1122, x + 24 + 36 * i, 1144, ks) for i in range(3)], kemer(f, x + 50, 1190, 1236, 11, p[6])) for x in (270, 870)]
    ln(f, [(500, 1200), (500, 800)], "#e9dcc0", 10); el(f, 500, 796, 10, 10, "#e0b040"); bayrak(f, 506, 812, 330, 0); X, Y = 560, 1050; pg(f, [(X - 24, Y - 34), (X + 24, Y - 34), (X + 24, Y + 30), (X, Y + 46), (X - 24, Y + 30)], "#d8232a"); ln(f, [(X - 24, Y - 34), (X + 24, Y - 34)], "#e0b040", 6); el(f, X, Y + 72, 30, 30, "#e0b040"); el(f, X, Y + 72, 21, 21, "#f3d27a"); [kisi(f, x, YER + 10, 1.0, kc, tp, "", rn, s) for x, tp, rn, s in ((150, "kepi", "#a3262e", 1), (260, "kadin", "#efe3c6", 1), (990, "kalpak", None, -1), (1100, "kadin", "#c98a2b", -1))]; return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_dondurma(p, t):
    """Bakır kazandan uzun kepçeyle dondurma çeken usta ve çocuklar."""
    b, e, k = _orta(p, t, 1310); m = karis(rgb("#d9c8a4"), rgb(k), .4); [(rc(e, x, 1180, x + 190, 1402, m), pg(e, [(x - 12, 1184), (x + 95, 1130), (x + 202, 1184)], karis(rgb("#8a4530"), rgb(k), .3)), [rc(e, x + u, 1220, x + u + 34, 1276, p[6]) for u in (30, 122)]) for x in (20, 1030)]; c, f, kc = _yer(p, t); [pg(f, [(330 + 58 * i, 1090), (388 + 58 * i, 1090), (388 + 58 * i, 1140), (359 + 58 * i, 1156), (330 + 58 * i, 1140)], "#a3262e" if i % 2 else "#f1ece2") for i in range(10)]; [rc(f, x, 1100, x + 12, YER + 8, "#6b4024") for x in (330, 898)]; rc(f, 350, 1330, 890, YER + 8, "#8a3a2a"); rc(f, 340, 1316, 900, 1334, "#c98a2b"); kisi(f, 470, 1330, 1.05, "#f1ece2", "sac", "", None, 1); el(f, 470, 1125, 26, 12, "#a3262e"); rc(f, 340, 1316, 900, 1334, "#c98a2b"); [(rc(f, x - 40, 1262, x + 40, 1318, "#b8693a"), el(f, x, 1262, 40, 11, "#8a4a28"), el(f, x, 1258, 32, 9, "#f8f3e6")) for x in (640, 760)]; ln(f, [(510, 1210), (560, 1180)], "#f1ece2", 16); ln(f, [(540, 1200), (820, 1150)], "#c9d0d6", 8); el(f, 826, 1146, 21, 24, "#f8f3e6"); ln(f, [(640, 1256), (690, 1210), (740, 1166)], "#f8f3e6", 9)
    _spor(f, 990, YER + 8, .82, "#c8434a", "#22304a", (((-22, -166), (-54, -190), (-76, -220)), ((22, -166), (34, -130), (30, -100))), (((-12, -64), (-13, -34), (-13, -6)), ((12, -64), (13, -34), (13, -6)))); _kadin(f, 1090, YER + 8, 1.0, "#2f7f88", "#22304a"); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_traverten(p, t):
    """Bembeyaz traverten teraslarında turkuaz havuzlar."""
    b, e, k = _orta(p, t, 1240); [rc(e, x, 1130, x + 20, 1250, karis(rgb("#cfc4ac"), rgb(k), .4)) for x in (760, 820, 880, 940)]; rc(e, 750, 1114, 970, 1132, karis(rgb("#cfc4ac"), rgb(k), .4)); c, f = tuval(); kc = _k(p, 2); W = karis(rgb("#f8f6f0"), rgb(kc), .06); G = karis(rgb("#cfd6d8"), rgb(kc), .15); T = "#4fb8c8"; pg(f, [(0, 1290), (300, 1230), (700, 1210), (1240, 1250), (1240, H), (0, H)], G); r = random.Random(t)
    for j, (y, n) in enumerate(((1262, 5), (1330, 5), (1408, 4), (1500, 4), (1610, 3))):
        for i in range(n + 1): x = (i - .5 * (j % 2)) * AW / n + 40; w = AW / n * .56; h = 22 + 5 * j; pg(f, [(x - w, y)] + [(x + w * math.cos(a), y + (h + 30) * math.sin(a)) for a in [math.pi - q * math.pi / 12 for q in range(13)]], W); [ln(f, [(x + u * w, y + 6), (x + u * w, y + (h + 20) * math.sqrt(max(0, 1 - u * u)))], G, 3) for u in (-.6, -.3, 0, .3, .6)]; el(f, x, y, w * .96, h * .62, W); el(f, x, y, w * .86, h * .46, T)
    kisi(f, 330, 1326, .8, "#2f5f7a", "sac", "", None, 1); _kadin(f, 800, 1322, .8, "#c98a2b", "#22304a"); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_cehennemkapi(p, t):
    """Mermer cepheli küçük mağara ağzı, yerden süzülen gaz, uzakta duran rahip."""
    b, e, k = _orta(p, t, 1310); ky = karis(rgb("#8a7a6a"), rgb(k), .4); pg(e, [(140, 1402), (220, 1120), (420, 1010), (820, 1000), (1030, 1110), (1110, 1402)], ky); c, f, kc = _yer(p, t); m = "#dccfb0"; g2 = "#a8997a"; rc(f, 420, 1130, 820, YER + 8, m); pg(f, [(400, 1132), (620, 1050), (840, 1132)], g2); pg(f, [(450, 1122), (620, 1066), (790, 1122)], m); [(rc(f, x - 13, 1140, x + 13, YER, "#f1ece2"), rc(f, x - 20, 1134, x + 20, 1148, g2)) for x in (446, 516, 724, 794)]; kemer(f, 620, 1190, YER + 8, 72, "#120d14"); kemer(f, 620, 1250, YER + 8, 44, "#2a1430")
    _ada(f, 230, YER + 8, 1.4, "#f1ece2"); X = 1010; ec = "#4a3428"; Y = YER + 8; el(f, X, Y - 82, 76, 38, ec); [rc(f, X + u, Y - 66, X + u + 14, Y, ec) for u in (-60, -38, 34, 56)]; pg(f, [(X - 56, Y - 104), (X - 100, Y - 128), (X - 132, Y - 104), (X - 120, Y - 78), (X - 70, Y - 66)], ec); [ln(f, [(X - 100, Y - 124), (X - 108 + s * 12, Y - 152)], "#e9e4da", 7) for s in (-1, 1)]
    g, h = tuval(); r = random.Random(t); [el(h, r.uniform(430, 860), r.uniform(1340, 1420), r.uniform(50, 110), r.uniform(11, 20), karis(rgb("#c8d0b8"), rgb(p[1]), .55) + (90,) if False else "#8f9a86") for _ in range(9)]; return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13), Katman(bitir(g), 24)]
def s_testere(p, t):
    """Su çarkıyla dönen kolun çalıştırdığı taş testeresi."""
    b, e, k = _orta(p, t, 1310); c, f, kc = _yer(p, t); w = "#8a5a34"; w2 = "#6b4024"; X, Y = 330, 1240; [ln(f, [(X, Y), (X + 142 * math.cos(a), Y + 142 * math.sin(a))], w2, 9) for a in [i * math.pi / 6 for i in range(12)]]; [ln(f, [(X + rr * math.cos(a), Y + rr * math.sin(a)) for a in [i * math.pi / 24 for i in range(49)]], w, 13) for rr in (142, 104)]; [pg(f, [(X + 130 * math.cos(a) + u * math.sin(a), Y + 130 * math.sin(a) - u * math.cos(a)) if q == 0 else (X + 172 * math.cos(a) + u * math.sin(a), Y + 172 * math.sin(a) - u * math.cos(a)) for q, u in ((0, -6), (1, -6), (1, 6), (0, 6))], w2) for a in [i * math.pi / 9 for i in range(18)]]; rc(f, 0, 1062, 250, 1082, w2); pg(f, [(0, 1050), (250, 1050), (276, 1068), (266, 1200), (240, 1200), (246, 1078), (0, 1066)], "#5ab0c0"); el(f, X, Y, 20, 20, "#c9d0d6")
    ln(f, [(X, Y), (X + 44, Y - 30)], "#c9d0d6", 13); ln(f, [(X + 44, Y - 30), (640, 1200)], w, 14); [ln(f, a, w2, 13) for a in ([(640, 1150), (980, 1150)], [(640, 1150), (640, 1250)], [(980, 1150), (980, 1250)])]; ln(f, [(640, 1244), (980, 1244)], "#c9d0d6", 7); [pg(f, [(x, 1246), (x + 14, 1246), (x + 7, 1256)], "#c9d0d6") for x in range(646, 970, 18)]; pg(f, [(720, YER + 8), (720, 1236), (900, 1226), (910, YER + 8)], "#e4dcc8"); rc(f, 806, 1232, 814, 1300, "#a8997a"); _ada(f, 1080, YER + 8, 1.35, "#2f7f88", s=-1); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_horoz(p, t):
    """Şafakta duvarın üstünde öten iri horoz."""
    b, e, k = _orta(p, t, 1310); m = karis(rgb("#d9c8a4"), rgb(k), .5); [(rc(e, x, 1240, x + 130, 1402, m), pg(e, [(x - 12, 1244), (x + 65, 1194), (x + 142, 1244)], karis(rgb("#8a4530"), rgb(k), .4))) for x in (60, 980)]; c, f, kc = _yer(p, t); rc(f, 300, 1330, 960, YER + 8, karis(rgb("#a8916a"), rgb(kc), .15)); [ln(f, [(300, y), (960, y)], karis(rgb("#6b5a44"), rgb(kc), .2), 3) for y in (1356, 1382)]; X, Y = 620, 1326; S = "#17151d"; [ln(f, [(X + u, Y - 80), (X + u, Y)], "#e0a02a", 8) for u in (-20, 26)]; [ln(f, [(X + u, Y - 2), (X + u + d, Y + 4)], "#e0a02a", 6) for u in (-20, 26) for d in (-18, 20)]
    for i, cc in enumerate(("#2f6f58", S, "#3a7a88", S, "#2f6f58", "#7a2a2a")): ln(f, [(X - 90 + 4 * i, Y - 140 - 6 * i), (X - 170 - 12 * i + 26 * (i > 3) * (i - 3), Y - 220 - 22 * i), (X - 236 + 22 * i, Y - 160 - 34 * i + 30 * (5 - i))], cc, 19)
    el(f, X, Y - 134, 112, 70, S); pg(f, [(X + 30, Y - 180), (X + 84, Y - 312), (X + 132, Y - 316), (X + 122, Y - 150)], "#e4d8b8"); [ln(f, [(X + 62 + 11 * i, Y - 190 + 3 * i), (X + 86 + 8 * i, Y - 290)], "#c9a860", 4) for i in range(5)]; pg(f, [(X - 60, Y - 158), (X + 50, Y - 172), (X + 30, Y - 104), (X - 40, Y - 100)], "#7a2a2a"); [ln(f, [(X - 50, Y - 146 + 14 * i), (X + 34 - 6 * i, Y - 156 + 14 * i)], "#c9a860", 4) for i in range(3)]; el(f, X + 112, Y - 334, 32, 32, S); pg(f, [(X + 78, Y - 348), (X + 72, Y - 402), (X + 92, Y - 372), (X + 100, Y - 416), (X + 114, Y - 376), (X + 130, Y - 412), (X + 136, Y - 356)], "#d8232a"); pg(f, [(X + 136, Y - 354), (X + 186, Y - 366), (X + 142, Y - 336)], "#e0a02a"); pg(f, [(X + 138, Y - 332), (X + 176, Y - 326), (X + 136, Y - 318)], "#e0a02a"); el(f, X + 124, Y - 294, 11, 22, "#d8232a"); el(f, X + 118, Y - 340, 6, 6, "#f6f1e6"); el(f, X + 119, Y - 340, 3, 3, "#17141c")
    return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 14)]
def s_altinelma(p, t):
    """Dağda altın elmayı uzatan çoban ve üç tanrıça."""
    b, e, k = _orta(p, t, 1310); pg(e, [(160, 1330), (560, 1000), (680, 1000), (1100, 1330)], k); pg(e, [(500, 1050), (560, 1000), (680, 1000), (744, 1052), (680, 1036), (620, 1064), (560, 1032)], karis(rgb("#e4ebf0"), rgb(k), .25)); c, f, kc = _yer(p, t); [(rc(f, x - 6, 1330, x + 6, YER + 8, "#4a3322"), [pg(f, [(x - w, 1350 - h), (x, 1290 - h), (x + w, 1350 - h)], "#2f5a42") for w, h in ((58, 0), (46, 50), (32, 96))]) for x in (70, 1180)]; _ada(f, 320, YER + 8, 1.5, "#a8743a"); ln(f, [(356, 1240), (430, 1210)], "#d9ab84", 14); el(f, 446, 1196, 21, 21, "#f0bf4a"); el(f, 440, 1188, 6, 6, "#fff0b8"); ln(f, [(446, 1176), (452, 1164)], "#5a3a22", 4)
    [(_ada(f, x, YER + 8, 1.6, cc, s=-1), [ln(f, [(x - 22, 1190 - 0), (x - 11 * q, 1168)], "#f0bf4a", 4) for q in ()], el(f, x, YER + 8 - 1.6 * 156, 0, 0, cc)) for x, cc in ((680, "#f1ece2"), (840, "#2f7f88"), (1000, "#c8607a"))]; return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_sarikiz(p, t):
    """Dağ tepesinde kazlarıyla sarı saçlı kız."""
    b, e, k = _orta(p, t, 1320); [pg(e, [(x - 260, 1402), (x, y), (x + 260, 1402)], k) for x, y in ((200, 1100), (1000, 1060))]; c, f, kc = _yer(p, t); pg(f, [(0, YER + 8), (260, 1330), (620, 1290), (980, 1330), (1240, YER + 8)], karis(rgb("#5a7a4a"), rgb(kc), .4)); kisi(f, 600, 1300, 1.35, "#c8434a", "kadin", "", "#e8b84a", 1)
    for x, y, s, z in ((330, 1352, 1, 1), (440, 1330, 1, .9), (780, 1326, -1, .95), (900, 1346, -1, 1.05), (240, 1390, 1, 1.1), (1020, 1384, -1, 1)): q = lambda *a: [(x + s * z * u, y + z * v) for u, v in a]; el(f, *q((0, -32))[0], 36 * z, 21 * z, "#f6f3ea"); pg(f, q((-30, -40), (-56, -50), (-30, -22)), "#f6f3ea"); ln(f, q((24, -40), (36, -72), (38, -86)), "#f6f3ea", 11 * z); el(f, *q((42, -90))[0], 11 * z, 9 * z, "#f6f3ea"); pg(f, q((50, -94), (68, -87), (50, -84)), "#e0852a"); [ln(f, q((u, -14), (u, 2)), "#e0852a", 4 * z) for u in (-6, 8)]
    return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_lidyapara(p, t):
    """İki aslan başlı, kabaca basılmış eski sikke ve para basan usta."""
    b, e, k = _oda(p, t); rc(e, 0, 1010, AW, 1402, karis(rgb("#5a3a2a"), rgb(k), .55)); pg(e, [(900, 1402), (920, 1180), (1000, 1120), (1080, 1180), (1100, 1402)], karis(rgb("#8a6a52"), rgb(k), .4)); kemer(e, 1000, 1260, 1402, 44, "#ff8a3a"); c, f, kc = _yer(p, t); _ada(f, 170, YER + 8, 1.55, "#a3392d"); rc(f, 240, 1340, 330, YER + 8, "#5a4030"); rc(f, 256, 1322, 314, 1342, "#8a949c"); ln(f, [(214, 1250), (270, 1270)], "#d9ab84", 14); ln(f, [(262, 1290), (290, 1220)], "#6b4024", 9); rc(f, 262, 1192, 326, 1226, "#8a949c")
    X, Y = 620, 1200; G = "#e8c05a"; g2 = "#b8872a"; pg(f, [(X + (150 + 9 * math.sin(5 * a)) * math.cos(a), Y + (128 + 7 * math.cos(3 * a)) * math.sin(a)) for a in [i * math.pi / 20 for i in range(40)]], g2); pg(f, [(X - 6 + (138 + 9 * math.sin(5 * a)) * math.cos(a), Y - 6 + (116 + 7 * math.cos(3 * a)) * math.sin(a)) for a in [i * math.pi / 20 for i in range(40)]], G)
    [(lambda q: (pg(f, q((-12, -58), (-52, -66), (-84, -34), (-92, 6), (-72, 14), (-88, 34), (-60, 46), (-40, 66), (-12, 60)), g2), pg(f, q((-30, -38), (-62, -30), (-86, 4), (-60, 8), (-78, 30), (-40, 36), (-20, 10)), "#f3d88a"), el(f, *q((-52, -16))[0], 6, 6, g2), [ln(f, q((-10, y), (-26, y - 8)), "#f3d88a", 5) for y in range(-44, 60, 17)]))(lambda *a: [(X - 6 + s * u, Y - 4 + v) for u, v in a]) for s in (-1, 1)]
    rc(f, 460, 1344, 780, YER + 8, "#6b4024"); [el(f, x, y, 17, 9, G) for x, y in ((490, 1338), (530, 1340), (705, 1338), (745, 1340), (510, 1326), (725, 1326))]; return [Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_tumulus(p, t):
    """Ovada dev kral mezarı tepeleri."""
    b, e, k = _orta(p, t, 1330); [pg(e, [(x + w * math.cos(a), 1402 - h * math.sin(a) ** 1.3) for a in [math.pi * i / 20 for i in range(21)]], karis(rgb("#8a7a4a"), rgb(k), .55)) for x, w, h in ((150, 150, 120), (1080, 180, 150), (880, 100, 80))]; c, f, kc = _yer(p, t); m = karis(rgb("#a8924f"), rgb(kc), .15); pg(f, [(560 + 420 * math.cos(a), YER + 8 - 330 * max(0, math.sin(a)) ** 1.3) for a in [math.pi * i / 30 for i in range(31)]], m); r = random.Random(t)
    for _ in range(70):
        x = r.uniform(180, 940); a = math.acos((x - 560) / 420); y = YER - 330 * math.sin(a) ** 1.3 * r.uniform(.1, .95); ln(f, [(x, y), (x + r.randint(-5, 5), y - 14)], karis(rgb(m), rgb("#000000"), .16), 4)
    rc(f, 530, 1340, 590, YER + 8, "#2a1c14"); rc(f, 516, 1326, 604, 1342, "#d9cbaa"); [_ada(f, x, YER + 10, .85, cc) for x, cc in ((420, "#a3392d"), (470, "#f1ece2"), (690, "#c98a2b"))]; return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_mesir(p, t):
    """Cami kubbesinden kalabalığa renkli macun saçılması."""
    b, e, k = _orta(p, t, 1310); m = karis(rgb("#d9cba8"), rgb(k), .28); rc(e, 330, 1150, 910, 1402, m); kubbe(e, 620, 1156, 150, karis(rgb("#7a8a94"), rgb(k), .3)); [kubbe(e, x, 1154, 56, karis(rgb("#7a8a94"), rgb(k), .3)) for x in (400, 840)]; [minare(e, x, 1160, 260, m, 24) for x in (300, 940)]; [kemer(e, x, 1220, 1290, 17, p[6]) for x in (390, 480, 760, 850)]; kemer(e, 620, 1230, 1402, 46, p[6]); c, f, kc = _yer(p, t); [kisi(f, x, 1152, .55, cc, "sac", "", None, s) for x, cc, s in ((470, "#a3262e", 1), (760, "#2f5f7a", -1))]; r = random.Random(t); [(lambda x, y, a, cc: ln(f, [(x - 9 * math.cos(a), y - 9 * math.sin(a)), (x + 9 * math.cos(a), y + 9 * math.sin(a))], cc, 10))(r.uniform(180, 1060), r.uniform(960, 1290), r.uniform(0, 3), r.choice(("#e0a02a", "#c8434a", "#3a9a7a", "#f1ece2", "#7a3a8a"))) for _ in range(46)]
    for i, x in enumerate(range(50, 1220, 88)):
        cc = ("#2f5f7a", "#a3392d", "#c98a2b", "#5a6a72", "#2f7f88")[i % 5]; y = YER + 10 + 12 * (i % 2); pg(f, [(x - 34, y + 60), (x - 27, y - 70), (x + 27, y - 70), (x + 34, y + 60)], cc); [ln(f, [(x + s * 22, y - 62), (x + s * 40, y - 108), (x + s * 30, y - 146)], cc, 13) for s in (-1, 1)]; [el(f, x + s * 30, y - 152, 8, 8, "#e2bf9c") for s in (-1, 1)]; el(f, x, y - 94, 21, 24, "#e2bf9c"); el(f, x, y - 105, 22, 15, ("#2a1a16", "#5a3a22", "#e9dcc0")[i % 3])
    return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 15)]
def s_tutulma(p, t):
    """Güneş tutulması altında gökyüzünü gösteren bilge ve şaşkın askerler."""
    b, e, k = _orta(p, t, 1310); X, Y = 620, 860; [el(e, X, Y, rr, rr, karis(rgb(p[2]), rgb("#ffd98a"), q)) for rr, q in ((150, .12), (118, .3), (96, .6))]; [ln(e, [(X + 92 * math.cos(a), Y + 92 * math.sin(a)), (X + (150 + 26 * (i % 2)) * math.cos(a), Y + (150 + 26 * (i % 2)) * math.sin(a))], "#ffd98a", 5) for i, a in enumerate([i * math.pi / 10 for i in range(20)])]; el(e, X, Y, 86, 86, "#0f0d16"); c, f, kc = _yer(p, t); _ada(f, 620, YER + 8, 1.6, "#f1ece2"); ln(f, [(648, 1240), (690, 1170), (684, 1120)], "#d9ab84", 15)
    for x, s, cc in ((150, 1, "#a3392d"), (260, 1, "#a3392d"), (370, 1, "#a3392d"), (870, -1, "#2f7f88"), (980, -1, "#2f7f88"), (1090, -1, "#2f7f88")): _ada(f, x, YER + 10, 1.2, cc, s=s); el(f, x + s * 30, 1320, 26, 32, "#c98a2b"); el(f, x + s * 30, 1320, 9, 11, "#6b4024"); ln(f, [(x - s * 34, YER + 8), (x - s * 34, 1190)], "#6b4024", 6); pg(f, [(x - s * 34 - 8, 1192), (x - s * 34, 1160), (x - s * 34 + 8, 1192)], "#c9d0d6")
    return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 5), Katman(bitir(c), 13)]
def s_ezgitasi(p, t):
    """Üstünde sözler ve notalar kazılı mermer sütun, yanında lir çalan kadın."""
    b, e, k = _orta(p, t, 1310); c, f, kc = _yer(p, t); m = "#ece4d2"; g2 = "#a8997a"; X = 700; rc(f, X - 100, 1366, X + 100, YER + 8, g2); rc(f, X - 66, 1010, X + 66, 1368, m); el(f, X, 1010, 66, 15, "#f8f4ea"); r = random.Random(t)
    for y in range(1060, 1350, 38):
        x = X - 52
        while x < X + 40: w = r.randint(8, 20); ln(f, [(x, y), (x + w, y)], "#6b5a44", 5); r.random() < .7 and ln(f, [(x + 3, y - 13), (x + 10, y - 13)], "#a3392d", 4); x += w + 7
    q = _ada(f, 400, YER + 8, 1.55, "#a3392d"); LX, LY = 480, 1250; [ln(f, [(LX + s * 26, LY + 40), (LX + s * 44, LY - 10), (LX + s * 32, LY - 66)], "#c98a2b", 9) for s in (-1, 1)]; ln(f, [(LX - 38, LY - 60), (LX + 38, LY - 60)], "#c98a2b", 8); pg(f, [(LX - 32, LY + 30), (LX + 32, LY + 30), (LX + 24, LY + 62), (LX - 24, LY + 62)], "#8a5a34"); [ln(f, [(LX + u, LY - 58), (LX + u * .7, LY + 34)], "#f3e8cc", 2.5) for u in (-18, -6, 6, 18)]; ln(f, [(430, 1240), (462, 1262)], "#d9ab84", 12); _ada(f, 960, YER + 8, 1.35, "#2f7f88", s=-1); [(el(f, x, y, 11, 8, "#ffd98a"), ln(f, [(x + 9, y), (x + 9, y - 38)], "#ffd98a", 4)) for x, y in ((540, 1130), (580, 1070), (520, 1030), (870, 1090), (920, 1040))]; return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_heykeltras(p, t):
    """Mermer atölyesinde heykel yontan ustalar."""
    b, e, k = _orta(p, t, 1310); [(rc(e, x - 10, 1120, x + 10, 1402, karis(rgb("#cfc4ac"), rgb(k), .4))) for x in (90, 180, 1060, 1150)]; [rc(e, x, 1104, x + 130, 1122, karis(rgb("#cfc4ac"), rgb(k), .4)) for x in (70, 1040)]; c, f, kc = _yer(p, t); W = "#f3efe6"; G = "#cfc8b8"; rc(f, 540, 1350, 700, YER + 8, G); pg(f, [(566, 1350), (572, 1210), (590, 1150), (650, 1150), (668, 1210), (676, 1350)], W); [ln(f, [(590 + 16 * i, 1220), (582 + 20 * i, 1346)], G, 4) for i in range(5)]; el(f, 620, 1112, 27, 32, W); el(f, 620, 1096, 29, 18, G); rc(f, 610, 1136, 630, 1156, W); ln(f, [(664, 1170), (700, 1220), (690, 1270)], W, 19); [(pg(f, [(x, YER + 8), (x + 6, y), (x + w, y - 12), (x + w + 10, YER + 8)], W)) for x, y, w in ((880, 1290, 110), (240, 1330, 80))]; _ada(f, 440, YER + 8, 1.5, "#a8743a"); ln(f, [(476, 1240), (556, 1236)], "#d9ab84", 14); ln(f, [(556, 1238), (580, 1232)], "#8a949c", 7); _ada(f, 820, YER + 8, 1.35, "#2f7f88", s=1); r = random.Random(t); [el(f, r.uniform(480, 760), YER + r.uniform(-4, 8), r.uniform(4, 9), 4, W) for _ in range(20)]; return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_diyojen(p, t):
    """Fıçısının önünde oturan filozof ve karşısında duran genç kral."""
    b, e, k = _orta(p, t, 1310); [(rc(e, x - 10, 1120, x + 10, 1402, karis(rgb("#cfc4ac"), rgb(k), .4))) for x in (930, 1010, 1090, 1170)]; rc(e, 910, 1102, 1200, 1122, karis(rgb("#cfc4ac"), rgb(k), .4)); c, f, kc = _yer(p, t); X = 300; el(f, X, 1282, 132, 122, "#8a5a34"); el(f, X + 26, 1282, 104, 100, "#5a3a22"); el(f, X + 32, 1284, 88, 86, "#1c1210"); [ln(f, [(X - 130 + 12 * i, 1240 + 30 * i), (X - 92 + 6 * i, 1236 + 32 * i)], "#6b4024", 5) for i in range(4)]
    Y = YER + 8; pg(f, [(X + 60, Y - 10), (X + 70, Y - 110), (X + 116, Y - 116), (X + 128, Y - 50), (X + 210, Y - 46), (X + 216, Y - 10)], "#a8844a"); ln(f, [(X + 200, Y - 30), (X + 246, Y - 8)], "#d9ab84", 17); el(f, X + 94, Y - 142, 25, 28, "#d9ab84"); pg(f, [(X + 72, Y - 138), (X + 118, Y - 136), (X + 106, Y - 88), (X + 84, Y - 90)], "#d8d4cc"); el(f, X + 90, Y - 160, 24, 14, "#d8d4cc"); ln(f, [(X + 110, Y - 100), (X + 160, Y - 118), (X + 196, Y - 140)], "#d9ab84", 14); rc(f, X + 262, Y - 60, X + 296, Y - 8, "#c98a2b"); rc(f, X + 268, Y - 52, X + 290, Y - 16, "#ffe7a0"); ln(f, [(X + 264, Y - 60), (X + 279, Y - 84), (X + 294, Y - 60)], "#c98a2b", 4)
    _ada(f, 800, YER + 8, 1.75, "#a3262e", s=-1); el(f, 800, YER + 8 - 1.75 * 150, 0, 0, kc); pg(f, [(838, 1210), (890, 1392), (826, 1392)], "#7a3a8a"); [_ada(f, x, YER + 8, 1.35, cc, s=-1) for x, cc in ((960, "#2f7f88"), (1080, "#c98a2b"))]; return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 14)]
def s_fener(p, t):
    """Kayalık burunda deniz feneri, balıkçı kayıkları ve martılar."""
    b, e, k = _orta(p, t, 1270); su(e, 1290, rgb(karis(rgb("#2f7a96"), rgb(_u(p, 1, 0)), .45)), rgb(p[2]), t); pg(e, [(800, 1000), (0, 900), (0, 1010)], karis(rgb(p[2]), rgb("#ffe7a0"), .25)); c, f = tuval(); kc = _k(p, 2); pg(f, [(620, 1420), (720, 1310), (900, 1260), (1240, 1240), (1240, 1420)], karis(rgb("#5a5a52"), rgb(kc), .3)); pg(f, [(776, 1290), (792, 1010), (848, 1010), (866, 1290)], "#f3efe6"); [pg(f, [(780 + 4 * i, 1230 - 80 * i), (862 - 4 * i, 1230 - 80 * i), (859 - 4 * i, 1190 - 80 * i), (783 + 4 * i, 1190 - 80 * i)], "#c8434a") for i in range(3)]; rc(f, 780, 996, 860, 1012, "#25313c"); rc(f, 798, 950, 842, 996, "#ffe7a0"); pg(f, [(788, 952), (820, 916), (852, 952)], "#c8434a"); rc(f, 920, 1200, 1060, 1262, "#e4dcc8"); pg(f, [(906, 1202), (990, 1156), (1074, 1202)], "#8a4530"); [rc(f, x, 1218, x + 24, 1244, p[6]) for x in (946, 1010)]
    for x, y, z, cc in ((220, 1400, 1.2, "#2f7f88"), (440, 1372, .9, "#a3392d")): pg(f, [(x - 90 * z, y - 26 * z), (x + 90 * z, y - 30 * z), (x + 60 * z, y + 14 * z), (x - 66 * z, y + 14 * z)], cc); rc(f, x - 30 * z, y - 66 * z, x + 20 * z, y - 26 * z, "#f3efe6"); ln(f, [(x + 40 * z, y - 28 * z), (x + 40 * z, y - 120 * z)], "#6b4024", 5)
    [ln(f, [(x - 26, y - 9), (x - 10, y - 15), (x, y), (x + 10, y - 15), (x + 26, y - 9)], "#f3efe6", 4) for x, y in ((300, 1080), (430, 1030), (560, 1110), (170, 1140))]; s2, n = tuval(); su(n, 1408, rgb(karis(rgb("#2f7a96"), rgb(kc), .45)), rgb(p[2]), t + 3); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13), Katman(bitir(s2), 18, 3)]
def s_romaordu(p, t):
    """Kısa bir mektup yazan komutan, arkasında kare kalkanlı askerler."""
    b, e, k = _orta(p, t, 1310); [(pg(e, [(x - 90, 1402), (x, 1230), (x + 90, 1402)], karis(rgb("#cfc4ac"), rgb(k), .4))) for x in (120, 1120)]; c, f, kc = _yer(p, t)
    for x in (110, 220, 330, 910, 1020, 1130): _ada(f, x, YER + 8, 1.3, "#a3262e", s=1 if x < 600 else -1); rc(f, x - 30, 1286, x + 30, 1386, "#8a1f26"); rc(f, x - 25, 1291, x + 25, 1381, "#b3262e"); el(f, x, 1336, 11, 13, "#e0b040"); pg(f, [(x - 26, 1212), (x - 22, 1176), (x + 22, 1176), (x + 26, 1212)], "#a8b0b8"); ln(f, [(x + 42, YER + 6), (x + 42, 1120)], "#6b4024", 6); pg(f, [(x + 35, 1124), (x + 42, 1086), (x + 49, 1124)], "#c9d0d6")
    ln(f, [(520, YER + 6), (520, 1030)], "#c98a2b", 8); rc(f, 470, 1050, 570, 1110, "#b3262e"); pg(f, [(496, 1030), (520, 1000), (544, 1030)], "#e0b040"); _ada(f, 640, YER + 8, 1.65, "#f1ece2"); pg(f, [(604, 1240), (586, 1396), (612, 1396)], "#a3262e"); rc(f, 700, 1310, 830, 1324, "#8a5a34"); [rc(f, x, 1324, x + 10, YER + 8, "#6b4024") for x in (710, 810)]; pg(f, [(724, 1308), (806, 1308), (800, 1262), (730, 1262)], "#f3e8cc"); [ln(f, [(740, y), (740 + w, y)], "#5a3a22", 5) for y, w in ((1276, 30), (1288, 34), (1300, 28))]; ln(f, [(676, 1250), (724, 1280)], "#d9ab84", 13); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_yazma(p, t):
    """Ahşap kalıpla kumaşa çiçek basan usta."""
    b, e, k = _oda(p, t); rc(e, 0, 1010, AW, 1402, karis(rgb("#7a5a3a"), rgb(k), .6)); ln(e, [(40, 1040), (1200, 1040)], "#8a5a34", 8); r = random.Random(t)
    def cicek(d, x, y, z, c1, c2): [el(d, x + 9 * z * math.cos(a), y + 9 * z * math.sin(a), 6 * z, 6 * z, c1) for a in [i * 2 * math.pi / 5 for i in range(5)]]; el(d, x, y, 5 * z, 5 * z, c2)
    for x, cc, c1 in ((130, "#a3262e", "#f1ece2"), (330, "#25313c", "#e0a02a"), (900, "#f1ece2", "#c8434a"), (1100, "#2f6f58", "#f3d27a")): rc(e, x - 76, 1040, x + 76, 1216, karis(rgb(cc), rgb(k), .1)); [cicek(e, x + u, 1070 + 40 * j, 1.1, c1, "#17151d") for j in range(4) for u in (-50, 0, 50)]
    c, f, kc = _yer(p, t); kisi(f, 420, YER + 8, 1.3, kc, "sac", "", None, 1); rc(f, 260, 1320, 1040, 1342, "#8a5a34"); [rc(f, x, 1342, x + 26, YER + 8, "#6b4024") for x in (300, 980)]; pg(f, [(480, 1320), (520, 1284), (1010, 1284), (1030, 1320)], "#f3efe4"); [cicek(f, x, y, .95, "#c8434a", "#2f6f58") for x in range(660, 1000, 46) for y in (1296, 1312)]; rc(f, 566, 1236, 636, 1290, "#8a5a34"); rc(f, 588, 1212, 614, 1238, "#6b4024"); ln(f, [(462, 1220), (540, 1230), (592, 1222)], kc, 20); return [Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_magara(p, t):
    """Sarkıt ve dikitlerle dolu renkli mağara, yürüyüş yolunda ziyaretçiler."""
    b, e = tuval(); D = karis(rgb("#241c2c"), rgb(p[0]), .3); rc(e, 0, 0, AW, H, D); el(e, 620, 1180, 520, 300, karis(rgb("#7a4a3a"), rgb(D), .45)); el(e, 620, 1220, 330, 200, karis(rgb("#c98a4a"), rgb(D), .4)); r = random.Random(t); [pg(e, [(x - w, 930 - 40), (x + w, 890), (x, 890 + h)], karis(rgb("#8a6a5a"), rgb(D), .35)) for x, w, h in ((r.uniform(0, AW), r.uniform(12, 26), r.uniform(60, 190)) for _ in range(26))]; rc(e, 0, 800, AW, 892, karis(rgb("#5a4440"), rgb(D), .5)); c, f = tuval(); C = ("#d8a878", "#c98a6a", "#e4c8a0", "#a87a8a", "#8aa0a0"); el(f, 620, 1520, 900, 170, karis(rgb("#4a3a34"), rgb(D), .25))
    for i, x in enumerate((40, 150, 260, 980, 1090, 1200)): w = r.randint(30, 50); h = r.randint(120, 260); pg(f, [(x - w, 1420), (x - w * .3, 1420 - h), (x + w * .3, 1420 - h - 8), (x + w, 1420)], C[i % 5]); ln(f, [(x - w * .2, 1410), (x - 2, 1424 - h)], karis(rgb(C[i % 5]), rgb("#ffffff"), .25), 5); pg(f, [(x - w, 800), (x + w, 800), (x + 3, 1010 + r.randint(0, 90)), (x - 3, 1010)], C[(i + 2) % 5])
    [pg(f, [(x - 24, 800), (x + 24, 800), (x, y)], C[i % 5]) for i, (x, y) in enumerate(((370, 960), (470, 1000), (580, 940), (700, 1010), (800, 950), (890, 990)))]; rc(f, 330, 1396, 910, 1410, "#8a5a34"); [ln(f, [(x, 1396), (x, 1340)], "#8a5a34", 6) for x in range(340, 910, 93)]; ln(f, [(336, 1342), (906, 1342)], "#8a5a34", 6); kisi(f, 520, 1398, .95, "#2f5f7a", "sac", "", None, 1); _kadin(f, 650, 1398, .92, "#c98a2b", "#22304a"); return [Katman(bitir(b), 4), Katman(bitir(c), 12)]
def s_karahisar(p, t):
    """Şehrin ortasından yükselen kapkara kaya ve tepesinde kale."""
    b, e, k = _orta(p, t, 1310); c, f, kc = _yer(p, t); ky = karis(rgb("#3a3640"), rgb(kc), .2); pg(f, [(330, YER + 8), (380, 1230), (430, 1060), (500, 930), (560, 880), (720, 870), (780, 930), (830, 1080), (880, 1240), (930, YER + 8)], ky); r = random.Random(t); [ln(f, [(x, 930 + r.randint(0, 80)), (x + r.randint(-22, 22), 1290)], karis(rgb(ky), rgb("#ffffff"), .1), 7) for x in range(480, 810, 42)]; ks = "#c9a878"; rc(f, 530, 850, 750, 888, ks); [rc(f, x, 838, x + 18, 854, ks) for x in range(530, 745, 32)]; [rc(f, x, 816, x + 40, 886, ks) for x in (524, 712)]; ln(f, [(640, 850), (640, 770)], "#e9dcc0", 5); bayrak(f, 643, 772, 74, 0)
    for i, x in enumerate(range(10, 1210, 104)): y = YER + 6; h = 78 + 14 * (i % 3); m = karis(rgb(("#efe6d2", "#d9a86a", "#b8c4c8")[i % 3]), rgb(kc), .12); rc(f, x, y - h, x + 94, y, m); pg(f, [(x - 9, y - h + 2), (x + 47, y - h - 36), (x + 103, y - h + 2)], "#8a4530"); [rc(f, x + u, y - h + 20, x + u + 17, y - h + 46, p[6]) for u in (14, 39, 64)]
    return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_aslantas(p, t):
    """Kayaya oyulmuş mezar kapısı ve karşılıklı ayağa kalkmış iki aslan."""
    b, e, k = _orta(p, t, 1310); c, f, kc = _yer(p, t); m = karis(rgb("#c9a878"), rgb(kc), .1); d = karis(rgb(m), rgb("#000000"), .2); l = karis(rgb(m), rgb("#ffffff"), .16); pg(f, [(270, YER + 8), (260, 1100), (330, 980), (480, 920), (760, 910), (920, 990), (980, 1120), (970, YER + 8)], m); rc(f, 574, 1240, 666, 1330, "#2a1c14"); rc(f, 560, 1226, 680, 1242, d); pg(f, [(604, 1226), (636, 1226), (630, 970), (610, 970)], d)
    for s in (-1, 1): q = lambda *a: [(620 + s * u, v) for u, v in a]; pg(f, q((60, 1330), (72, 1230), (92, 1120), (150, 1090), (206, 1150), (220, 1260), (214, 1340), (170, 1340), (160, 1270), (116, 1260), (104, 1332)), l); ln(f, q((104, 1146), (52, 1172), (26, 1150)), l, 24); ln(f, q((110, 1176), (58, 1206), (30, 1190)), l, 21); el(f, *q((112, 1062))[0], 56, 54, d); el(f, *q((94, 1062))[0], 37, 38, l); pg(f, q((70, 1056), (42, 1066), (46, 1088), (76, 1092)), l); el(f, *q((82, 1050))[0], 5, 5, "#2a1c14"); ln(f, q((214, 1290), (252, 1240), (242, 1190)), l, 11)
    [_ada(f, x, YER + 10, .95, cc, s=s) for x, cc, s in ((170, "#a3392d", 1), (1070, "#2f7f88", -1))]; return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_mermer(p, t):
    """Basamak basamak kesilmiş mermer ocağı ve bloklar."""
    b, e, k = _orta(p, t, 1310); W = karis(rgb("#f1ede4"), rgb(k), .22); G = karis(rgb("#c4bdb0"), rgb(k), .25); [(rc(e, 120 + 90 * i, 1330 - 74 * i, 1240, 1402, W if i % 2 else G), [ln(e, [(x, 1330 - 74 * i), (x, 1404 - 74 * i)], G if i % 2 else W, 3) for x in range(160 + 90 * i, 1240, 96)]) for i in range(5)]; c, f, kc = _yer(p, t); [(rc(f, x, y, x + w, YER + 8, "#f3efe6"), pg(f, [(x, y), (x + 24, y - 22), (x + w + 24, y - 22), (x + w, y)], "#ffffff"), pg(f, [(x + w, y), (x + w + 24, y - 22), (x + w + 24, YER - 14), (x + w, YER + 8)], "#c4bdb0"), ln(f, [(x + 14, y + 30), (x + w * .5, y + 50), (x + w - 12, y + 24)], "#b8a8c0", 4)) for x, y, w in ((420, 1290, 170), (700, 1310, 130))]; _ada(f, 310, YER + 8, 1.4, "#a8743a"); ln(f, [(344, 1250), (410, 1230)], "#d9ab84", 13); ln(f, [(380, 1270), (420, 1190)], "#6b4024", 8); rc(f, 396, 1166, 452, 1196, "#8a949c"); _ada(f, 940, YER + 8, 1.35, "#2f7f88", s=-1); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_kocatepe(p, t):
    """Şafakta tepede dürbünle bakan subaylar, aşağıda top ateşi."""
    b, e, k = _orta(p, t, 1300); [(el(e, x, y, 46, 40, "#ff9a3c"), el(e, x, y, 26, 24, "#ffe7a0"), [el(e, x + 20 * i - 20, y - 40 - 26 * i, 34 + 7 * i, 27 + 5 * i, karis(rgb("#4a4450"), rgb(k), .4)) for i in range(3)]) for x, y in ((820, 1240), (960, 1210), (1110, 1250))]; c, f, kc = _yer(p, t); pg(f, [(0, H), (0, 1290), (180, 1230), (430, 1210), (640, 1270), (860, 1370), (1240, 1420), (1240, H)], kc); [kisi(f, x, y, z, "#6b6248", "kalpak", "", None, 1) for x, y, z in ((330, 1222, 1.35), (450, 1222, 1.15), (190, 1240, 1.1))]; ln(f, [(352, 1050), (396, 1034)], "#6b6248", 14); rc(f, 366, 1014, 406, 1028, "#17141c"); ln(f, [(560, 1244), (560, 1090)], "#e9dcc0", 5); bayrak(f, 563, 1092, 84, 0)
    for x in (840, 1010): el(f, x, 1392, 26, 26, "#25282e"); ln(f, [(x - 20, 1392), (x + 66, 1350)], "#25282e", 16); ln(f, [(x, 1392), (x - 54, 1410)], "#25282e", 9)
    return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 14)]
def s_ahlattas(p, t):
    """Göl kıyısında oymalı dev mezar taşları ve kümbet."""
    b, e, k = _orta(p, t, 1290); su(e, 1300, rgb(karis(rgb("#2f7a96"), rgb(_u(p, 1, 0)), .45)), rgb(p[2]), t); pg(e, [(700, 1310), (980, 1080), (1240, 1230), (1240, 1310)], k); pg(e, [(920, 1130), (980, 1080), (1050, 1118), (1000, 1112), (960, 1134)], karis(rgb("#e4ebf0"), rgb(k), .15)); c, f, kc = _yer(p, t); m0 = "#a8604a"; rc(f, 960, 1190, 1130, YER + 8, karis(rgb("#b8785a"), rgb(kc), .1)); pg(f, [(944, 1194), (1045, 1060), (1146, 1194)], karis(rgb("#8a5440"), rgb(kc), .1)); kemer(f, 1045, 1260, YER + 8, 30, p[6]); r = random.Random(t)
    for x, h, w in ((110, 210, 60), (240, 280, 70), (380, 230, 62), (520, 310, 74), (670, 250, 64), (810, 190, 54)):
        m = karis(rgb(m0), rgb(kc), r.uniform(.04, .2)); g2 = karis(rgb(m), rgb("#000000"), .22); l = karis(rgb(m), rgb("#ffffff"), .2); y = YER + 8; rc(f, x - w / 2, y - h, x + w / 2, y, m); pg(f, [(x - w / 2 - 5, y - h), (x - w / 2 + 6, y - h - 16), (x + w / 2 - 6, y - h - 16), (x + w / 2 + 5, y - h)], g2); ln(f, [(x - w / 2 + 7, y - 10), (x - w / 2 + 7, y - h + 12), (x + w / 2 - 7, y - h + 12), (x + w / 2 - 7, y - 10)], g2, 3)
        for j in range(int((h - 60) / 34)): yy = y - h + 40 + 34 * j; pg(f, [(x, yy - 13), (x + 13, yy), (x, yy + 13), (x - 13, yy)], l if j % 2 else g2); [el(f, x + s * w * .32, yy, 3.5, 3.5, l) for s in (-1, 1)]
    kisi(f, 595, YER + 12, .9, kc, "sac", "", None, -1); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_krater(p, t):
    """Yanardağın ağzında masmavi göl."""
    b, e, k = _orta(p, t, 1200); c, f = tuval(); kc = _k(p, 2); m = karis(rgb("#7a6a5a"), rgb(kc), .3); pg(f, [(0, 1240), (120, 1120), (300, 1060), (480, 1090), (640, 1050), (820, 1084), (1000, 1050), (1140, 1110), (1240, 1220), (1240, H), (0, H)], m); [pg(f, q, karis(rgb("#e4ebf0"), rgb(kc), .08)) for q in ([(230, 1084), (300, 1060), (380, 1076), (310, 1086)], [(590, 1064), (640, 1050), (710, 1064), (650, 1076)], [(950, 1060), (1000, 1050), (1064, 1078), (1000, 1074)])]; el(f, 620, 1290, 520, 112, karis(rgb(m), rgb("#000000"), .25)); el(f, 620, 1300, 480, 94, "#2f7fae"); el(f, 560, 1294, 330, 54, "#4fa0c8"); el(f, 1000, 1330, 70, 22, "#5fb08a"); r = random.Random(t); [ln(f, [(x, y), (x + r.randint(30, 70), y)], "#bfe4ea", 3) for x, y in ((r.uniform(260, 900), r.uniform(1250, 1350)) for _ in range(16))]; [pg(f, [(x - 22 * z, y), (x, y - 62 * z), (x + 22 * z, y)], "#2f5a42") for x, y, z in ((90, 1400, 1.2), (170, 1420, 1.4), (1120, 1400, 1.2), (1190, 1430, 1.5), (260, 1430, 1.1))]; kisi(f, 480, 1440, 1.0, "#c8434a", "sac", "", None, 1); _kadin(f, 580, 1440, .97, "#e0a02a", "#22304a"); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_besminare(p, t):
    """Vadide taş evler arasında beş minare ve kale."""
    b, e, k = _orta(p, t, 1300); [pg(e, [(x, 1402), (x2, y), (x3, 1402)], k) for x, x2, x3, y in ((-300, 80, 560, 1000), (700, 1180, 1560, 980))]; ks = karis(rgb("#8a6a52"), rgb(k), .35); pg(e, [(470, 1320), (520, 1210), (740, 1210), (800, 1320)], ks); rc(e, 520, 1160, 740, 1214, ks); [rc(e, x, 1146, x + 20, 1164, ks) for x in range(520, 730, 38)]; c, f, kc = _yer(p, t); m = karis(rgb("#b8896a"), rgb(kc), .12); [minare(f, x, 1330, h, m, 24) for x, h in ((130, 250), (350, 310), (590, 270), (830, 330), (1080, 260))]; r = random.Random(t)
    for i, x in enumerate(range(-10, 1230, 112)): h = 82 + 22 * (i % 3); mm = karis(rgb("#a87a5c"), rgb(kc), .1 + .07 * (i % 2)); rc(f, x, YER + 8 - h, x + 106, YER + 8, mm); rc(f, x - 5, YER + 2 - h, x + 111, YER + 14 - h, karis(rgb("#6b4a34"), rgb(kc), .15)); [kemer(f, x + u, YER + 30 - h, YER + 66 - h, 10, p[6]) for u in (26, 53, 80)]
    return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_hutbe(p, t):
    """1923: cami içinde minberden halka seslenen konuşmacı."""
    b, e, k = _oda(p, t); m = karis(rgb("#e4dac2"), rgb(k), .5); rc(e, 0, 990, AW, 1402, m); [kemer(e, x, 1060, 1190, 40, p[6]) for x in (90, 260, 980, 1150)]; kemer(e, 470, 1080, 1402, 82, "#2f7f88"); kemer(e, 470, 1110, 1402, 58, "#1f5560"); [(ln(e, [(x, 990), (x, 1040)], "#c98a2b", 3), el(e, x, 1056, 13, 17, "#ffe7a0")) for x in (180, 360, 580, 890, 1070)]
    c, f, kc = _yer(p, t); w = "#8a5230"; pg(f, [(640, YER + 8), (800, 1210), (900, 1210), (900, YER + 8)], w); [rc(f, 650 + 19 * i, YER - 14 - 23 * i, 680 + 19 * i, YER + 8, "#6b3a20") for i in range(8)]; kisi(f, 850, 1212, 1.05, "#5a5148", "kalpak", "", None, -1); rc(f, 800, 1150, 900, 1212, w); [ln(f, [(x, 1150), (x, 1212)], "#6b3a20", 5) for x in (804, 850, 896)]; [rc(f, x, 940, x + 9, 1212, w) for x in (780, 912)]; pg(f, [(766, 944), (850, 850), (934, 944)], "#2f6f58"); g, h = tuval()
    for i, x in enumerate(range(40, AW, 116)): _kafa(h, x, 1392 + 16 * (i % 2), 1.05, ("fes", "kalpak", "sarik")[i % 3], kc); pg(h, [(x - 50, 1520), (x - 40, 1436 + 16 * (i % 2)), (x + 40, 1436 + 16 * (i % 2)), (x + 50, 1520)], kc)
    rc(h, 0, 1500, AW, H, "#5a2226"); [pg(h, [(x, 1516), (x + 26, 1538), (x, 1560), (x - 26, 1538)], "#c98a2b") for x in range(40, AW, 96)]; return [Katman(bitir(b), 5), Katman(bitir(c), 12), Katman(bitir(g), 20, 2)]
SEHIR5 = 1                                                                   # Şehirlerin hikâyeleri 37-45
def _fil(f, x, y, z, cc, s=1, kule=None):
    q = lambda *a: [(x + s * z * u, y + z * v) for u, v in a]; el(f, *q((0, -96))[0], 92 * z, 62 * z, cc); [pg(f, q((u, -80), (u + 32, -80), (u + 29, 0), (u + 3, 0)), cc) for u in (-78, -42, 14, 48)]; el(f, *q((92, -122))[0], 44 * z, 46 * z, cc); el(f, *q((66, -122))[0], 27 * z, 40 * z, karis(rgb(cc), rgb("#000000"), .18)); [ln(f, q((122, -112), (142, -70), (136, -26), (150, -10)), cc, w * z) for w in (21,)]; ln(f, q((116, -98), (150, -84), (162, -100)), "#f3efe4", 8 * z); el(f, *q((104, -134))[0], 4 * z, 4 * z, "#17141c"); ln(f, q((-90, -110), (-106, -60)), cc, 7 * z)
    if kule: pg(f, q((-46, -150), (40, -150), (34, -120), (-40, -120)), kule); rc(f, *q((-40 if s > 0 else 34, -204))[0], *q((34 if s > 0 else -40, -150))[0], "#8a5a34"); [_kafa(f, *q((u, -222))[0], .7 * z, "sac", "#3a2a22") for u in (-20, 16)]
def s_hannibal(p, t):
    """Karlı dağların önünde filleriyle yürüyen antik ordu."""
    b, e, k = _orta(p, t, 1320); [(pg(e, [(x - 230, 1340), (x, y), (x + 230, 1340)], k), pg(e, [(x - 66, y + 86), (x, y), (x + 66, y + 86), (x + 28, y + 66), (x, y + 94), (x - 30, y + 66)], karis(rgb("#e4ebf0"), rgb(k), .12))) for x, y in ((180, 1040), (560, 960), (980, 1010))]; c, f, kc = _yer(p, t); _fil(f, 260, YER + 8, 1.15, "#6b6a72", 1, "#a3262e"); _fil(f, 700, YER + 8, 1.4, "#7a7880", 1, "#7a3a8a")
    for x in (60, 480, 960, 1050, 1140): _ada(f, x, YER + 10, 1.15, "#a3392d" if x < 900 else "#2f7f88"); ln(f, [(x + 32, YER + 8), (x + 32, 1180)], "#6b4024", 5); el(f, x + 20, 1322, 22, 28, "#c98a2b")
    return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 14)]
def s_kagitfab(p, t):
    """Kâğıt fabrikası: silindirlerden geçen dev kâğıt şeridi ve işçiler."""
    b, e, k = _oda(p, t); rc(e, 0, 1010, AW, 1402, karis(rgb("#5a646c"), rgb(k), .5)); [(rc(e, x, 1040, x + 120, 1160, p[6]), rc(e, x + 56, 1040, x + 64, 1160, k), rc(e, x, 1096, x + 120, 1104, k)) for x in (40, 230, 890, 1080)]; c, f, kc = _yer(p, t); W = "#f6f3ea"; rc(f, 180, 1360, 1060, YER + 8, "#3a4248"); [(el(f, x, y, 52, 52, "#8a949c"), el(f, x, y, 42, 42, "#aab2b8"), el(f, x, y, 9, 9, "#3a4248")) for x, y in ((290, 1310), (420, 1230), (550, 1310), (680, 1230), (810, 1310))]; ln(f, [(230, 1310), (244, 1350), (300, 1364), (340, 1290), (372, 1210), (420, 1176), (470, 1210), (505, 1290), (550, 1364), (596, 1290), (632, 1210), (680, 1176), (730, 1210), (766, 1290), (810, 1364), (880, 1300), (950, 1230)], W, 12); el(f, 970, 1290, 82, 82, W); [el(f, 970, 1290, rr, rr, karis(rgb(W), rgb("#8a8478"), .3)) or el(f, 970, 1290, rr - 4, rr - 4, W) for rr in (64, 44)]; el(f, 970, 1290, 15, 15, "#8a5a34"); [kisi(f, x, YER + 8, 1.15, "#2f5f7a", "sac", "", None, s) for x, s in ((100, 1), (1150, -1))]; return [Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_asmakopru(p, t):
    """Körfez üstünde modern asma köprü ve gemi."""
    b, e, k = _orta(p, t, 1270); su(e, 1290, rgb(karis(rgb("#2f7a96"), rgb(_u(p, 1, 0)), .45)), rgb(p[2]), t); m = karis(rgb("#dfe6ea"), rgb(k), .15); rc(e, 0, 1190, AW, 1202, m)
    for x in (330, 910): [rc(e, x + u, 930, x + u + 11, 1300, m) for u in (-17, 8)]; [rc(e, x - 17, y, x + 19, y + 9, m) for y in (936, 1030, 1120)]
    f1 = lambda x: 936 + 236 * ((x - 620) / 290) ** 2 * -1 + 236; ln(e, [(x, f1(x)) for x in range(330, 911, 20)], m, 5); ln(e, [(0, 1180), (120, 1096), (330, 936)], m, 5); ln(e, [(1240, 1180), (1120, 1096), (910, 936)], m, 5); [ln(e, [(x, f1(x)), (x, 1192)], m, 2) for x in range(350, 900, 28)]; [el(e, x, 1186, 5, 4, "#ffe7a0") for x in range(20, 1230, 54)]; c, f = tuval(); kc = _k(p, 2); pg(f, [(480, 1340), (840, 1340), (806, 1396), (520, 1396)], "#8a2a2a"); rc(f, 740, 1284, 800, 1342, "#f1ede4"); [rc(f, 512 + 44 * i, 1312 - 20 * (i % 2), 552 + 44 * i, 1342, ("#c98a2b", "#2f7f88", "#c8604a")[i % 3]) for i in range(5)]; su(f, 1390, rgb(karis(rgb("#2f7a96"), rgb(kc), .45)), rgb(p[2]), t + 3); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 14)]
def s_beskopru(p, t):
    """Çayırın ortasında, altından yalnızca ince bir dere geçen uzun taş köprü."""
    b, e, k = _orta(p, t, 1290); c, f, kc = _yer(p, t); rc(f, 0, 1392, AW, H, karis(rgb("#4a6a3a"), rgb(kc), .45)); pg(f, [(700, 1392), (780, 1392), (900, H), (640, H)], karis(rgb("#2f7a86"), rgb(kc), .25)); m = karis(rgb("#cdb98e"), rgb(kc), .08); g2 = karis(rgb(m), rgb("#000000"), .15); D = karis(rgb(p[1]), rgb(kc), .35); rc(f, 0, 1196, AW, 1398, m); rc(f, 0, 1188, AW, 1202, g2)
    for i in range(8): x = 78 + 155 * i; pg(f, [(x - 60, 1398)] + [(x + 60 * math.cos(a), 1298 - 60 * math.sin(a)) for a in [math.pi - j * math.pi / 14 for j in range(15)]] + [(x + 60, 1398)], D); ln(f, [(x + 66 * math.cos(a), 1298 - 66 * math.sin(a)) for a in [math.pi - j * math.pi / 14 for j in range(15)]], g2, 7); pg(f, [(x + 66, 1398), (x + 77, 1330), (x + 89, 1398)], g2)
    r = random.Random(t); [ln(f, [(x, y), (x + r.randint(-5, 5), y - 16)], "#7a9a4a", 4) for x, y in ((r.uniform(0, AW), r.uniform(1410, 1540)) for _ in range(70)) if not 660 < x < 890]; [kisi(f, x, 1190, .62, kc, tp, "", rn, s) for x, tp, rn, s in ((360, "sac", None, 1), (900, "kadin", "#c98a2b", -1))]; return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_kanalplani(p, t):
    """Masada göl, nehir ve denizleri birleştiren kanal çizimi; sarıklı mimar."""
    b, e, k = _oda(p, t); rc(e, 0, 1010, AW, 1402, karis(rgb("#6b4a30"), rgb(k), .6)); [kemer(e, x, 1050, 1190, 44, p[6]) for x in (120, 1120)]; X0, Y0, X1, Y1 = 330, 1020, 910, 1330; rc(e, X0, Y0, X1, Y1, "#ecdcb4"); rc(e, X0 - 12, Y0 - 8, X0 + 6, Y1 + 8, "#8a5a34"); rc(e, X1 - 6, Y0 - 8, X1 + 12, Y1 + 8, "#8a5a34"); M = "#5a9ab0"; pg(e, [(X0 + 6, Y0), (X1 - 6, Y0), (X1 - 6, Y0 + 50), (740, Y0 + 66), (560, Y0 + 40), (430, Y0 + 62), (X0 + 6, Y0 + 44)], M); pg(e, [(X0 + 6, 1240), (470, 1250), (500, 1266), (470, 1284), (X0 + 6, 1296)], M); el(e, 620, 1262, 54, 17, M); ln(e, [(760, Y0 + 60), (742, 1130), (770, 1180), (736, 1230), (760, 1326)], M, 9); [ln(e, [(x, 1264), (x + 14, 1264)], "#a3262e", 7) for x in list(range(506, 562, 24)) + list(range(682, 738, 24))]; [ln(e, [(x, y), (x + 14, y - 15), (x + 28, y)], "#8a7a5a", 4) for x, y in ((430, 1150), (480, 1170), (830, 1190), (850, 1290), (600, 1150))]
    c, f, kc = _yer(p, t); kisi(f, 230, YER + 8, 1.3, kc, "sarik", "", "#f1ece2", 1); ln(f, [(268, 1210), (340, 1220), (420, 1210)], kc, 19); kisi(f, 1020, YER + 8, 1.2, kc, "sarik", "", "#35a3b0", -1); return [Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_golkiyi(p, t):
    """Ağaçlı göl kıyısında ahşap iskele, kayık ve aile."""
    b, e, k = _orta(p, t, 1280); [pg(e, [(x - 220, 1300), (x, y), (x + 220, 1300)], k) for x, y in ((160, 1130), (600, 1090), (1050, 1120))]; r = random.Random(t); [pg(e, [(x - 17, 1296), (x, 1296 - h), (x + 17, 1296)], karis(rgb("#2f5a42"), rgb(k), .4)) for x, h in ((q, r.randint(50, 96)) for q in range(10, 1240, 30))]; c, f = tuval(); kc = _k(p, 2); su(f, 1290, rgb(karis(rgb("#3f8aa0"), rgb(kc), .35)), rgb(p[2]), t); rc(f, 0, 1440, AW, H, karis(rgb("#4a6a3a"), rgb(kc), .45)); pg(f, [(560, 1450), (640, 1340), (720, 1340), (700, 1450)], "#8a5a34"); [ln(f, [(560 + 18 * i, 1450 - 25 * i), (702 + 4 * i, 1450 - 25 * i)], "#6b4024", 4) for i in range(5)]; pg(f, [(240, 1362), (430, 1362), (400, 1392), (270, 1392)], "#a3392d"); _spor(f, 330, 1366, .6, "#e0a02a", "#22304a", (((-22, -166), (-50, -130), (-70, -110)), ((22, -166), (50, -130), (70, -110))), (((-12, -64), (-13, -34), (-13, -6)), ((12, -64), (13, -34), (13, -6)))); pg(f, [(240, 1362), (430, 1362), (400, 1392), (270, 1392)], "#a3392d"); kisi(f, 900, 1452, 1.0, "#2f5f7a", "sac", "", None, -1); _kadin(f, 990, 1452, .97, "#c8604a", "#22304a"); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 12)]
def s_aslankapi(p, t):
    """Dev taşlardan sur kapısı, iki yanında kükreyen taş aslanlar."""
    b, e, k = _orta(p, t, 1300); c, f, kc = _yer(p, t); m = karis(rgb("#b8a68a"), rgb(kc), .12); d = karis(rgb(m), rgb("#000000"), .2); l = karis(rgb(m), rgb("#ffffff"), .22); r = random.Random(t); rc(f, 60, 1090, 1180, YER + 8, m)
    for j, y in enumerate(range(1090, 1400, 62)):
        x = 60 - 40 * (j % 2)
        while x < 1180: w = r.randint(90, 150); ln(f, [(max(60, x), y), (min(1180, x + w), y), (min(1180, x + w), y + 62)], d, 4); x += w
    [rc(f, x, 1062, x + 60, 1094, m) for x in range(60, 1170, 106)]; pg(f, [(500, YER + 8), (510, 1200), (560, 1090), (680, 1090), (730, 1200), (740, YER + 8)], p[6]); ln(f, [(494, YER + 8), (504, 1200), (558, 1082), (682, 1082), (736, 1200), (746, YER + 8)], d, 17)
    for s, X in ((1, 400), (-1, 840)): q = lambda *a: [(X + s * u, v) for u, v in a]; pg(f, q((-60, YER + 8), (-64, 1230), (-30, 1170), (40, 1170), (62, 1230), (58, YER + 8)), l); el(f, X, 1190, 62, 60, d); el(f, X, 1196, 44, 45, l); [el(f, X + u, 1184, 6, 7, "#2a1c14") for u in (-16, 16)]; pg(f, [(X - 8, 1198), (X + 8, 1198), (X, 1210)], d); pg(f, [(X - 20, 1216), (X + 20, 1216), (X + 12, 1236), (X - 12, 1236)], "#3a1c18"); [rc(f, X + u, 1290, X + u + 30, YER + 8, l) for u in (-44, 14)]; ln(f, [(X, 1290), (X, YER + 6)], d, 8); [ln(f, [(X + u + w, YER - 8), (X + u + w, YER + 6)], d, 3) for u in (-44, 14) for w in (8, 18)]
    [_ada(f, x, YER + 10, 1.0, cc) for x, cc in ((590, "#a3392d"), (655, "#f1ece2"))]; return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_sfenks(p, t):
    """Müzede kadın başlı, kanatlı taş sfenks ve ziyaretçiler."""
    b, e, k = _oda(p, t); rc(e, 0, 1010, AW, 1402, karis(rgb("#3a4450"), rgb(k), .55)); pg(e, [(590, 1010), (650, 1010), (820, 1402), (420, 1402)], karis(rgb("#ffe7a0"), rgb(k), .78)); c, f, kc = _yer(p, t); m = "#d8c49a"; d = "#b09a70"; X = 620; rc(f, 440, 1362, 800, YER + 8, "#4a4a50"); pg(f, [(470, 1362), (476, 1270), (540, 1210), (700, 1210), (764, 1270), (770, 1362)], m); [pg(f, [(X + s * 40, 1230), (X + s * 150, 1120), (X + s * 166, 1180), (X + s * 150, 1270), (X + s * 70, 1290)], d) for s in (-1, 1)]; [[ln(f, [(X + s * 62, 1262 - 10 * i), (X + s * (152 - 4 * i), 1246 - 32 * i)], m, 4) for i in range(4)] for s in (-1, 1)]; rc(f, X - 30, 1160, X + 30, 1240, m); el(f, X, 1130, 56, 62, d); el(f, X, 1136, 40, 47, m); [el(f, X + u, 1128, 6, 4, "#5a4a34") for u in (-15, 15)]; pg(f, [(X - 5, 1130), (X + 5, 1130), (X + 7, 1148), (X - 7, 1148)], d); ln(f, [(X - 11, 1160), (X + 11, 1160)], d, 4); [ln(f, [(X + s * 50, 1130), (X + s * 60, 1200), (X + s * 40, 1230)], d, 18) for s in (-1, 1)]; [rc(f, X + u, 1290, X + u + 46, 1362, d) for u in (-70, 24)]; kisi(f, 240, YER + 8, 1.15, "#2f5f7a", "sac", "", None, 1); _kadin(f, 340, YER + 8, 1.0, "#c98a2b", "#22304a"); _kadin(f, 1000, YER + 8, 1.05, "#c8604a", "#3a3a44"); return [Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_guneskursu(p, t):
    """Kafes desenli tunç güneş kursu, kazı alanında yükselen büyük betim."""
    b, e, k = _orta(p, t, 1310); c, f, kc = _yer(p, t); B = "#c98a3a"; d = "#8a5a26"; X, Y = 620, 1140; rc(f, X - 90, 1340, X + 90, YER + 8, "#4a4a50"); [ln(f, [(X + s * 14, 1340), (X + s * 60, 1250)], B, 13) for s in (-1, 1)]; [ln(f, [(X + 126 * math.cos(a), Y + 126 * math.sin(a)) for a in [i * math.pi / 24 for i in range(49)]], cc, w) for cc, w in ((d, 24), (B, 15))]
    for i in range(-4, 5):
        h = math.sqrt(max(0, 118 ** 2 - (27 * i) ** 2)); ln(f, [(X + 27 * i, Y - h), (X + 27 * i, Y + h)], B, 6); ln(f, [(X - h, Y + 27 * i), (X + h, Y + 27 * i)], B, 6)
    [(el(f, X + 146 * math.cos(a), Y + 146 * math.sin(a), 15, 15, B), el(f, X + 146 * math.cos(a), Y + 146 * math.sin(a), 6, 6, d)) for a in [math.pi * (1.08 + .84 * i / 6) for i in range(7)]]; [ln(f, [(X + s * 92, Y + 104), (X + s * 160, Y + 70), (X + s * 190, Y - 10), (X + s * 160, Y - 60)], B, 13) for s in (-1, 1)]; [_ada(f, x, YER + 10, 1.25, cc, s=s) for x, cc, s in ((210, "#a3392d", 1), (320, "#f1ece2", 1), (920, "#2f7f88", -1), (1030, "#c98a2b", -1))]; return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_kayatanri(p, t):
    """Kaya yüzeyine oyulmuş, sivri külahlı yürüyen tanrılar dizisi."""
    b, e, k = _orta(p, t, 1290); c, f, kc = _yer(p, t); m = karis(rgb("#b0a08a"), rgb(kc), .15); d = karis(rgb(m), rgb("#000000"), .15); l = karis(rgb(m), rgb("#ffffff"), .26); pg(f, [(40, YER + 8), (60, 1110), (180, 1020), (420, 980), (640, 1010), (860, 970), (1080, 1030), (1200, 1120), (1210, YER + 8)], m); rc(f, 120, 1150, 1130, 1356, d)
    for i, x in enumerate(range(170, 1110, 78)): pg(f, [(x - 14, 1200), (x, 1156), (x + 14, 1200)], l); el(f, x + 2, 1208, 12, 14, l); pg(f, [(x - 17, 1224), (x + 17, 1224), (x + 19, 1288), (x - 19, 1288)], l); [ln(f, [(x, 1284), (x + u, 1318), (x + u + 5, 1348)], l, 11) for u in (-15, 13)]; ln(f, [(x + 14, 1234), (x + 32, 1250), (x + 28, 1222)], l, 8); ln(f, [(x - 14, 1234), (x - 28, 1262)], l, 8)
    [_ada(f, x, YER + 12, 1.0, cc, s=s) for x, cc, s in ((90, "#a3392d", 1), (1150, "#2f7f88", -1))]; return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_leblebi(p, t):
    """Bakır tavada leblebi kavuran usta, çuvallar."""
    b, e, k = _oda(p, t); rc(e, 0, 1010, AW, 1402, karis(rgb("#7a5a3a"), rgb(k), .55)); [rc(e, 60, y, 1180, y + 9, "#6b4024") for y in (1110, 1200)]; [(rc(e, x, y - 52, x + 44, y, karis(rgb("#c9d8d8"), rgb(k), .35)), rc(e, x + 3, y - 38, x + 41, y - 2, cc), rc(e, x - 2, y - 60, x + 46, y - 50, "#8a3a2a")) for y in (1110, 1200) for x, cc in ((90, "#e0b86a"), (160, "#c98a4a"), (230, "#f1e4c0"), (930, "#e0b86a"), (1000, "#a3563a"), (1070, "#f1e4c0"))]; c, f, kc = _yer(p, t); rc(f, 470, 1320, 770, YER + 8, "#6b5a50"); kemer(f, 620, 1336, YER + 8, 36, "#ff8a3a"); el(f, 620, 1310, 170, 36, "#8a4a28"); el(f, 620, 1302, 156, 28, "#b8693a"); r = random.Random(t); [el(f, 620 + 138 * u * math.cos(a), 1300 + 20 * u * math.sin(a), 9, 8, r.choice(("#e8c27a", "#d9a85a", "#f0d08a"))) for u, a in ((r.random() ** .5, r.uniform(0, 6.3)) for _ in range(64))]; kisi(f, 380, YER + 8, 1.3, "#f1ece2", "sac", "", None, 1); ln(f, [(420, 1210), (480, 1240)], "#f1ece2", 19); ln(f, [(460, 1210), (640, 1296)], "#8a5a34", 9)
    for x in (900, 1030): pg(f, [(x - 54, YER + 8), (x - 60, 1310), (x + 60, 1310), (x + 54, YER + 8)], "#c9b48e"); el(f, x, 1308, 60, 16, "#e0b86a"); [el(f, x + r.uniform(-48, 48), 1304 + r.uniform(-9, 7), 8, 7, "#f0d08a") for _ in range(18)]
    return [Katman(bitir(b), 5), Katman(bitir(c), 12)]
def _gul(f, x, y, z, cc="#e88aa8"): [el(f, x + 9 * z * math.cos(a), y + 9 * z * math.sin(a), 9 * z, 9 * z, cc) for a in [i * 2 * math.pi / 5 for i in range(5)]]; el(f, x, y, 9 * z, 9 * z, karis(rgb(cc), rgb("#a3264e"), .35)); el(f, x, y, 4 * z, 4 * z, "#f3d27a")
def s_gultarla(p, t):
    """Pembe gül bahçesinde sabah hasadı."""
    b, e, k = _orta(p, t, 1300); [pg(e, [(x - 240, 1320), (x, y), (x + 240, 1320)], k) for x, y in ((230, 1070), (980, 1050))]; c, f, kc = _yer(p, t); r = random.Random(t); _kadin(f, 330, YER - 10, 1.15, "#f1ece2", "#6b5a44", "#a3392d"); kisi(f, 720, YER - 10, 1.2, "#5a6a72", "sac", "", None, -1); _kadin(f, 1000, YER - 10, 1.1, "#2f7f88", "#3a3a44", "#e9dcc0")
    for y, n, z in ((1360, 12, 1.0), (1420, 10, 1.25), (1500, 8, 1.55)):
        for i in range(n + 1): x = i * AW / n + r.uniform(-14, 14); el(f, x, y + 10, 60 * z, 38 * z, karis(rgb("#3f7a3a"), rgb(kc), .15)); [_gul(f, x + r.uniform(-46, 46) * z, y + r.uniform(-20, 24) * z, z * .95) for _ in range(5)]
    pg(f, [(500, 1330), (610, 1330), (592, 1400), (518, 1400)], "#a8743a"); [_gul(f, 512 + 18 * i, 1326 - 9 * (i % 2), 1) for i in range(6)]; return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 14)]
def s_baston(p, t):
    """Sınır kapısında, içi oyuk bastonuyla yürüyen fesli adam; bastonun kesitinde fidan."""
    b, e, k = _orta(p, t, 1310); m = karis(rgb("#cfc4ac"), rgb(k), .35); rc(e, 880, 1190, 1090, 1402, m); pg(e, [(864, 1194), (985, 1130), (1106, 1194)], karis(rgb("#8a4530"), rgb(k), .3)); rc(e, 950, 1270, 1020, 1402, p[6]); ln(e, [(700, 1310), (880, 1310)], "#c8434a", 11); [ln(e, [(x, 1310), (x + 22, 1310)], "#f1ece2", 11) for x in range(722, 870, 44)]; c, f, kc = _yer(p, t); kisi(f, 330, YER + 8, 1.4, "#4a3a34", "kepi", "", "#a3262e", 1); ln(f, [(372, 1220), (430, 1262)], "#4a3a34", 20); ln(f, [(436, 1262), (470, YER + 6)], "#8a5a34", 13); ln(f, [(404, 1262), (416, 1248), (436, 1262)], "#8a5a34", 13)
    X, Y = 640, 1000; ln(f, [(462, 1330), (560, 1080)], "#ffe7a0", 3); el(f, X, Y, 124, 124, "#f3e8cc"); el(f, X, Y, 114, 114, "#e4d3a4"); rc(f, X - 40, Y - 104, X + 40, Y + 104, "#8a5a34"); rc(f, X - 25, Y - 106, X + 25, Y + 106, "#4a2c18"); [ln(f, [(X + u, Y + 88), (X + u * 1.2, Y - 60)], "#6a9a4a", 6) for u in (-11, 3, 14)]; [pg(f, [(X + u, Y + v), (X + u + s * 17, Y + v - 13), (X + u + s * 5, Y + v - 21)], "#7ab05a") for u, v, s in ((-11, 30, -1), (3, 10, 1), (14, -20, -1), (-11, -26, 1), (3, -50, -1))]; return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_imbik(p, t):
    """Bakır imbikte gül damıtan usta, şişede gülyağı."""
    b, e, k = _oda(p, t); rc(e, 0, 1010, AW, 1402, karis(rgb("#7a5a4a"), rgb(k), .55)); [kemer(e, x, 1050, 1180, 42, p[6]) for x in (120, 1110)]; c, f, kc = _yer(p, t); B = "#c0703a"; d = "#8a4a28"; rc(f, 440, 1330, 640, YER + 8, "#6b5a50"); kemer(f, 540, 1342, YER + 8, 34, "#ff8a3a"); pg(f, [(450, 1330), (436, 1250), (470, 1200), (610, 1200), (644, 1250), (630, 1330)], B); pg(f, [(480, 1200), (500, 1120), (580, 1120), (600, 1200)], B); el(f, 540, 1120, 42, 28, B); ln(f, [(452, 1262), (630, 1262)], d, 6); ln(f, [(566, 1108), (700, 1130), (790, 1210), (800, 1290)], B, 17); rc(f, 740, 1290, 860, YER + 8, "#8a5a34"); [ln(f, [(740, y), (860, y)], "#5a3a22", 6) for y in (1312, 1374)]; ln(f, [(858, 1376), (900, 1376), (906, 1386)], B, 9); pg(f, [(890, YER + 8), (890, 1388), (926, 1388), (926, YER + 8)], "#f3d27a"); kisi(f, 300, YER + 8, 1.3, kc, "kepi", "", "#a3262e", 1); pg(f, [(960, YER + 8), (946, 1330), (1090, 1330), (1076, YER + 8)], "#a8743a"); [_gul(f, 962 + 19 * i, 1326 - 12 * (i % 2), 1.15) for i in range(7)]; r = random.Random(t); [el(f, 540 + 30 * math.sin(i), 1080 - 26 * i, 17 + 3 * i, 12 + 2 * i, karis(rgb("#e4d8d4"), rgb(_u(p, 1, 0)), .2 + .12 * i)) for i in range(5)]; return [Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_halitezgah(p, t):
    """Dikey tezgâhta halı dokuyan kadınlar."""
    b, e, k = _oda(p, t); rc(e, 0, 1010, AW, 1402, karis(rgb("#8a6a4a"), rgb(k), .55)); [(el(e, x, 1070, 26, 26, cc), ln(e, [(x, 1010), (x, 1046)], "#c98a2b", 3)) for x, cc in ((70, "#a3262e"), (140, "#2f7f88"), (210, "#e0a02a"), (1030, "#3a8457"), (1100, "#a3262e"), (1170, "#25405f"))]; c, f, kc = _yer(p, t); w = "#6b4024"; [rc(f, x, 1030, x + 22, YER + 8, w) for x in (300, 918)]; [rc(f, 290, y, 950, y + 20, w) for y in (1030, 1340)]; [ln(f, [(x, 1050), (x, 1340)], "#efe3c6", 2) for x in range(330, 916, 10)]; rc(f, 326, 1170, 916, 1340, "#8a1f2a"); rc(f, 344, 1186, 898, 1340, "#25405f"); rc(f, 364, 1202, 878, 1340, "#a3262e"); [(pg(f, [(x, 1220), (x + 44, 1272), (x, 1324), (x - 44, 1272)], "#e0b040"), pg(f, [(x, 1240), (x + 27, 1272), (x, 1304), (x - 27, 1272)], "#25405f"), el(f, x, 1272, 9, 9, "#f1ece2")) for x in (450, 620, 790)]; [el(f, x, 1194, 5, 5, "#f1ece2") for x in range(352, 900, 22)]; [_kadin(f, x, YER + 40, 1.12, u, v, "#e9dcc0") for x, u, v in ((480, "#c8604a", "#3a3a44"), (760, "#2f7f88", "#6b5a44"))]; return [Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_egirdir(p, t):
    """Dağların arasında mavi göl ve göle uzanan yarımada kasabası."""
    b, e, k = _orta(p, t, 1250); [(pg(e, [(x - 250, 1290), (x, y), (x + 250, 1290)], k), pg(e, [(x - 50, y + 54), (x, y), (x + 50, y + 54), (x, y + 38)], karis(rgb("#e4ebf0"), rgb(k), .2))) for x, y in ((150, 1010), (620, 960), (1080, 1000))]; c, f = tuval(); kc = _k(p, 2); su(f, 1284, rgb(karis(rgb("#2f86b0"), rgb(kc), .28)), rgb(p[2]), t); pg(f, [(0, 1420), (0, 1330), (300, 1318), (640, 1322), (820, 1340), (860, 1362), (780, 1392), (400, 1420)], karis(rgb("#7a6a4a"), rgb(kc), .25)); r = random.Random(t)
    for i, x in enumerate(range(10, 780, 62)): h = r.randint(42, 74); y = 1346 + 6 * (i % 2); rc(f, x, y - h, x + 54, y, karis(rgb("#efe3c6"), rgb(kc), r.uniform(.05, .2))); pg(f, [(x - 5, y - h), (x + 27, y - h - 24), (x + 59, y - h)], "#a3492d"); [rc(f, x + u, y - h + 13, x + u + 10, y - h + 28, p[6]) for u in (10, 32)]
    [(pg(f, [(x - 54, y), (x + 54, y), (x + 36, y + 20), (x - 38, y + 20)], cc), ln(f, [(x, y), (x, y - 96)], "#6b4024", 5), pg(f, [(x + 5, y - 92), (x + 46, y - 10), (x + 5, y - 10)], "#f6f1e6")) for x, y, cc in ((960, 1380, "#2f7f88"), (1120, 1350, "#a3392d"))]; return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_kleopatra(p, t):
    """Mor yelkenli altın gemide kraliçe, kıyıda bekleyen Romalı."""
    b, e, k = _orta(p, t, 1290); [rc(e, x, 1180, x + 22, 1310, karis(rgb("#e4dcc8"), rgb(k), .3)) for x in range(960, 1220, 62)]; rc(e, 944, 1160, 1230, 1182, karis(rgb("#e4dcc8"), rgb(k), .3)); c, f = tuval(); kc = _k(p, 2); G = "#e0b040"; pg(f, [(150, 1290), (210, 1330), (760, 1330), (850, 1250), (880, 1190), (904, 1200), (890, 1290), (800, 1410), (240, 1410), (170, 1350), (120, 1240), (142, 1230)], G); ln(f, [(196, 1352), (820, 1352)], "#a3262e", 9); el(f, 896, 1184, 21, 21, "#a3262e"); rc(f, 470, 900, 484, 1330, "#6b4024"); pg(f, [(300, 930), (650, 930), (690, 1160), (270, 1160)], "#7a3a8a"); [ln(f, [(300 + 70 * i, 930), (276 + 82 * i, 1160)], "#94569f", 5) for i in range(6)]; ln(f, [(290, 926), (660, 926)], "#6b4024", 11); [ln(f, [(x, 1376), (x - 46, 1450)], "#d8dce0", 8) for x in range(280, 800, 58)]
    rc(f, 660, 1290, 730, 1332, "#7a2a3a"); _ada(f, 694, 1332, 1.15, "#f1ece2"); pg(f, [(670, 1186), (680, 1158), (694, 1146), (708, 1158), (718, 1186), (712, 1230), (676, 1230)], "#17141c"); el(f, 696, 1184, 15, 18, "#d9ab84"); ln(f, [(680, 1168), (708, 1168)], G, 6); [_ada(f, x, 1332, .92, cc) for x, cc in ((230, "#2f7f88"), (560, "#c8607a"))]; su(f, 1396, rgb(karis(rgb("#2f7a96"), rgb(kc), .4)), rgb(p[2]), t); pg(f, [(960, H), (980, 1388), (1240, 1370), (1240, H)], karis(rgb("#8a7a5a"), rgb(kc), .3)); _ada(f, 1060, 1392, 1.3, "#a3262e", s=-1); _ada(f, 1160, 1386, 1.15, "#a8b0b8", s=-1); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 5), Katman(bitir(c), 14)]
def s_kizkale(p, t):
    """Denizin ortasında adacık üstünde kale, kumsaldan bakanlar."""
    b, e, k = _orta(p, t, 1270); su(e, 1280, rgb(karis(rgb("#2f8a9a"), rgb(_u(p, 1, 0)), .35)), rgb(p[2]), t); m = karis(rgb("#e0c898"), rgb(k), .1); m2 = karis(rgb(m), rgb("#000000"), .13); el(e, 620, 1316, 330, 22, karis(rgb("#8a7a5a"), rgb(k), .3)); rc(e, 330, 1200, 910, 1314, m); [rc(e, x, 1186, x + 21, 1204, m) for x in range(330, 900, 40)]
    for x, w, h in ((310, 84, 1110), (490, 74, 1140), (690, 74, 1130), (850, 90, 1090)): rc(e, x, h, x + w, 1314, m2); [rc(e, x + u, h - 17, x + u + 17, h + 2, m2) for u in range(0, w - 10, 30)]; [kemer(e, x + w / 2, y, y + 34, 9, p[6]) for y in range(h + 26, 1280, 70)]
    kemer(e, 620, 1244, 1314, 26, "#3a2a1c"); c, f = tuval(); kc = _k(p, 2); pg(f, [(0, H), (0, 1430), (400, 1410), (820, 1424), (1240, 1404), (1240, H)], karis(rgb("#d8bc8a"), rgb(kc), .25)); kisi(f, 250, 1444, 1.05, "#2f5f7a", "sac", "", None, 1); _kadin(f, 350, 1444, 1.0, "#c98a2b", "#22304a"); ln(f, [(960, 1440), (960, 1290)], "#e9e4da", 6); pg(f, [(880, 1306), (900, 1270), (960, 1252), (1020, 1270), (1040, 1306)], "#c8434a"); [pg(f, [(960 + u, 1254), (960 + u * 2.1 - 14, 1306), (960 + u * 2.1 + 14, 1306)], "#f1ece2") for u in (-18, 18)]; return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_yediuyur(p, t):
    """Mağarada uyuyan gençler ve başlarında bekleyen köpek."""
    b, e = tuval(); D = karis(rgb("#241c2c"), rgb(p[0]), .3); rc(e, 0, 0, AW, H, D); el(e, 620, 1200, 560, 330, karis(rgb("#5a4438"), rgb(D), .35)); el(e, 1010, 1090, 100, 120, karis(rgb(p[2]), rgb("#ffe7a0"), .35)); pg(e, [(910, 1100), (1110, 1100), (760, 1420), (400, 1420)], karis(rgb("#8a6a4a"), rgb(D), .35)); r = random.Random(t); [pg(e, [(x - 22, 830), (x + 22, 830), (x, 890 + r.randint(0, 90))], karis(rgb("#5a4438"), rgb(D), .3)) for x in range(80, 1200, 70)]; c, f, kc = _yer(p, t)
    for i, (x, y) in enumerate(((150, 1330), (330, 1320), (510, 1330), (240, 1384), (430, 1390), (620, 1384), (800, 1390))): cc = ("#a3392d", "#2f7f88", "#c98a2b", "#f1ece2", "#7a3a8a", "#3a8457", "#c8604a")[i]; pg(f, [(x - 20, y), (x - 10, y - 32), (x + 90, y - 26), (x + 118, y)], cc); el(f, x - 34, y - 17, 19, 18, "#d9ab84"); el(f, x - 42, y - 22, 17, 17, "#2a1a16")
    Y = 1396; X = 980; g2 = "#c8a878"; el(f, X, Y - 26, 54, 25, g2); [ln(f, [(X + 28, Y - 10), (X + 86, Y - 2)], g2, 13)]; el(f, X + 54, Y - 54, 25, 21, g2); pg(f, [(X + 68, Y - 60), (X + 98, Y - 50), (X + 70, Y - 42)], g2); [pg(f, [(X + u, Y - 66), (X + u + 6, Y - 90), (X + u + 17, Y - 68)], "#8a6a44") for u in (38, 56)]; el(f, X + 60, Y - 58, 3, 3, "#17141c"); ln(f, [(X - 50, Y - 24), (X - 84, Y - 40)], g2, 8); return [Katman(bitir(b), 4), Katman(bitir(c), 12)]
def s_sahmeran(p, t):
    """Masalsı mağara bahçesinde yarı kadın yarı yılan efsane varlığı ve genç."""
    b, e = tuval(); D = karis(rgb("#143034"), rgb(p[0]), .35); rc(e, 0, 0, AW, H, D); el(e, 620, 1180, 520, 330, karis(rgb("#2f6a5a"), rgb(D), .4)); r = random.Random(t); [(el(e, x, y, 7, 7, cc), el(e, x, y, 3, 3, "#fff6da")) for x, y, cc in ((r.uniform(60, 1180), r.uniform(860, 1300), r.choice(("#e0b040", "#c8607a", "#7ac0cc"))) for _ in range(40))]; c, f, kc = _yer(p, t); C = "#3a9a7a"; d = "#e0b040"
    pts = [(700 + 150 * math.sin(u * 2.6) * (1 - .22 * u) + 60 * u, 1290 + 32 * u) for u in [i / 12 for i in range(40)]]; ln(f, pts, C, 52); [el(f, x, y, 9, 9, d) for x, y in pts[2::3]]; pg(f, [(664, 1300), (650, 1180), (676, 1130), (728, 1130), (752, 1180), (738, 1300)], "#a3264e"); [ln(f, [(664 + 14 * i, 1296), (668 + 13 * i, 1240)], C, 11) for i in range(6)]; [ln(f, [(702 + s * 42, 1144), (702 + s * 82, 1190), (702 + s * 66, 1230)], "#d9ab84", 15) for s in (-1, 1)]; pg(f, [(664, 1080), (676, 1040), (728, 1040), (742, 1080), (752, 1190), (720, 1150), (684, 1150), (654, 1190)], "#17141c"); el(f, 702, 1090, 27, 32, "#d9ab84"); pg(f, [(668, 1052), (672, 1014), (688, 1036), (702, 1004), (716, 1036), (732, 1014), (738, 1052)], d); [el(f, 702 + u, 1088, 3.5, 3.5, "#17141c") for u in (-9, 9)]; _ada(f, 330, YER + 8, 1.5, "#c98a2b"); return [Katman(bitir(b), 4), Katman(bitir(c), 12)]
def s_caybahce(p, t):
    """Sisli dağ yamacında sıra sıra çaylıklar ve sepetli çay toplayanlar."""
    b, e, k = _orta(p, t, 1240); [pg(e, [(x - 260, 1300), (x, y), (x + 260, 1300)], k) for x, y in ((180, 1000), (640, 950), (1090, 1010))]; r = random.Random(t); [el(e, r.uniform(0, AW), r.uniform(1080, 1190), r.uniform(110, 210), 17, karis(rgb("#e4ebe8"), rgb(k), .55)) for _ in range(6)]; c, f = tuval(); kc = _k(p, 2)
    for j, y in enumerate((1270, 1322, 1384, 1460, 1550)): cc = karis(rgb("#3f8a3a" if j % 2 else "#2f7433"), rgb(kc), .22 - .04 * j); pts = [(x, y + 20 * math.sin(x / 210 + j * .7)) for x in range(-20, AW + 40, 20)]; pg(f, pts + [(AW, H), (0, H)], cc); [el(f, x, yy + 4, 25 + 3 * j, 17 + 2 * j, cc) for x, yy in pts[::2]]; [el(f, x + r.uniform(-10, 10), yy + r.uniform(-7, 9), 5, 4, "#8aca5a") for x, yy in pts[::1]]
    for x, y, z, u, v, b2 in ((260, 1356, .95, "#c8434a", "#22304a", "#e9dcc0"), (640, 1350, .9, "#e0a02a", "#3a3a44", "#a3392d"), (980, 1378, 1.05, "#2f7f88", "#6b5a44", "#e9dcc0")): _kadin(f, x, y, z, u, v, b2); pg(f, [(x + 26 * z, y - 130 * z), (x + 70 * z, y - 130 * z), (x + 60 * z, y - 56 * z), (x + 32 * z, y - 56 * z)], "#a8743a"); [el(f, x + (34 + 9 * i) * z, y - 134 * z, 9 * z, 7 * z, "#7aba4a") for i in range(4)]
    return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 5), Katman(bitir(c), 13)]
def s_caybardak(p, t):
    """Buharı tüten ince belli çay bardağı, arkasında çaydanlık."""
    b, e, k = _oda(p, t); rc(e, 0, 1010, AW, 1402, karis(rgb("#6a7a5a"), rgb(k), .55)); [(rc(e, x, 1040, x + 200, 1230, p[6]), rc(e, x + 96, 1040, x + 104, 1230, k), rc(e, x, 1130, x + 200, 1138, k)) for x in (60, 980)]; c, f, kc = _yer(p, t); rc(f, 160, 1350, 1080, 1376, "#8a5a34"); [rc(f, x, 1376, x + 28, YER + 30, "#6b4024") for x in (200, 1010)]; S = "#c9d0d6"; pg(f, [(720, 1350), (706, 1250), (740, 1210), (870, 1210), (904, 1250), (890, 1350)], S); ln(f, [(706, 1270), (650, 1240), (640, 1212)], S, 17); ln(f, [(900, 1240), (950, 1250), (944, 1320), (894, 1330)], "#25282e", 11); pg(f, [(752, 1210), (744, 1150), (770, 1122), (842, 1122), (866, 1150), (858, 1210)], "#b8c0c6"); ln(f, [(746, 1160), (706, 1140), (700, 1118)], "#b8c0c6", 12); el(f, 806, 1114, 13, 10, "#25282e")
    X = 440; el(f, X, 1344, 104, 17, "#f3efe4"); el(f, X, 1340, 84, 11, "#d8d0bc"); G = "#dfeaec"; q = [(56, 1140), (50, 1180), (36, 1224), (42, 1266), (54, 1300), (44, 1334)]; pg(f, [(X - a, y) for a, y in q] + [(X + a, y) for a, y in q[::-1]], G); q2 = [(48, 1166), (44, 1186), (31, 1226), (37, 1266), (48, 1300), (38, 1328)]; pg(f, [(X - a, y) for a, y in q2] + [(X + a, y) for a, y in q2[::-1]], "#b8401f"); ln(f, [(X - 26, 1190), (X - 17, 1228), (X - 24, 1290)], "#e07a4a", 6); [ln(f, [(X + u + 12 * math.sin(v / 17 + u), 1130 - v) for v in range(0, 110, 8)], karis(rgb("#ffffff"), rgb(k), .45), 6) for u in (-20, 6, 28)]; [rc(f, X + 116 + 26 * i, 1326, X + 136 + 26 * i, 1346, "#ffffff") for i in range(2)]; return [Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_zilkale(p, t):
    """Sisli ormanlı vadide uçurumun kenarında ince kuleli kale."""
    b, e, k = _orta(p, t, 1200); [pg(e, [(x - 280, 1402), (x, y), (x + 280, 1402)], k) for x, y in ((80, 930), (1150, 900))]; r = random.Random(t); [pg(e, [(x - 15, y), (x, y - 62), (x + 15, y)], karis(rgb("#1f4a34"), rgb(k), .35)) for x, y in ((r.uniform(0, AW), r.uniform(1150, 1400)) for _ in range(70))]; c, f, kc = _yer(p, t); pg(f, [(330, YER + 8), (380, 1270), (470, 1190), (780, 1180), (880, 1250), (930, YER + 8)], karis(rgb("#5a5a52"), rgb(kc), .3)); m = karis(rgb("#a8a08e"), rgb(kc), .1); pg(f, [(440, 1210), (440, 1110), (520, 1090), (760, 1080), (820, 1110), (820, 1200)], m); [rc(f, x, y - 14, x + 18, y + 4, m) for x, y in zip(range(444, 810, 38), (1108, 1100, 1092, 1090, 1088, 1086, 1084, 1082, 1088, 1100))]; rc(f, 580, 930, 670, 1100, m); [rc(f, x, 914, x + 18, 934, m) for x in (580, 616, 652)]; [kemer(f, x, y, y + 38, 10, p[6]) for x, y in ((625, 970), (625, 1040), (490, 1130), (740, 1120))]; [pg(f, [(x - 24, y), (x, y - 100), (x + 24, y)], "#1f4a34") for x, y in ((90, 1400), (160, 1410), (240, 1396), (320, 1410), (960, 1410), (1040, 1396), (1120, 1410), (1200, 1400), (420, 1404), (850, 1404))]; g, h = tuval(); [el(h, r.uniform(0, AW), r.uniform(1230, 1370), r.uniform(150, 260), 15, karis(rgb("#dfe8e4"), rgb(k), .5)) for _ in range(5)]; return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 5), Katman(bitir(c), 12), Katman(bitir(g), 24)]
def _bas(f, x, y, z, tur, m, d):
    """Toprağa yarı gömülü dev taş baş."""
    pg(f, [(x - 52 * z, y), (x - 56 * z, y - 90 * z), (x - 38 * z, y - 128 * z), (x + 38 * z, y - 128 * z), (x + 56 * z, y - 90 * z), (x + 52 * z, y)], m); [(el(f, x + s * 21 * z, y - 82 * z, 12 * z, 7 * z, d), ln(f, [(x + s * 7 * z, y - 98 * z), (x + s * 37 * z, y - 100 * z)], d, 6 * z)) for s in (-1, 1)]; pg(f, [(x - 6 * z, y - 90 * z), (x + 6 * z, y - 90 * z), (x + 13 * z, y - 48 * z), (x - 13 * z, y - 48 * z)], d); ln(f, [(x - 17 * z, y - 32 * z), (x + 17 * z, y - 32 * z)], d, 6 * z)
    if tur == "kulah": pg(f, [(x - 46 * z, y - 116 * z), (x - 26 * z, y - 206 * z), (x + 6 * z, y - 222 * z), (x + 26 * z, y - 200 * z), (x + 46 * z, y - 116 * z)], m); ln(f, [(x - 46 * z, y - 120 * z), (x + 46 * z, y - 120 * z)], d, 8 * z)
    elif tur == "sakal": pg(f, [(x - 46 * z, y - 116 * z), (x - 26 * z, y - 200 * z), (x + 26 * z, y - 200 * z), (x + 46 * z, y - 116 * z)], m); pg(f, [(x - 50 * z, y - 46 * z), (x, y - 26 * z), (x + 50 * z, y - 46 * z), (x + 44 * z, y), (x - 44 * z, y)], d); ln(f, [(x - 46 * z, y - 120 * z), (x + 46 * z, y - 120 * z)], d, 8 * z)
    elif tur == "tac": [el(f, x + u * z, y - (132 + 12 * (1 - abs(u) / 44)) * z, 13 * z, 15 * z, d) for u in (-44, -22, 0, 22, 44)]
def s_nemrutdag(p, t):
    """Zirvede gün doğumu: taş yığını tepe ve önünde dev taş başlar."""
    b, e, k = _orta(p, t, 1330); m0 = karis(rgb("#a8987a"), rgb(k), .4); pg(e, [(220, 1402), (560, 1050), (620, 1030), (690, 1050), (1040, 1402)], m0); r = random.Random(t); [el(e, x, y, 6, 4, karis(rgb(m0), rgb("#000000"), .13)) for x, y in ((r.uniform(330, 930), r.uniform(1120, 1390)) for _ in range(130)) if abs(x - 620) < (y - 1040) * .92]; c, f, kc = _yer(p, t); m = karis(rgb("#d9cbaa"), rgb(kc), .06); d = karis(rgb(m), rgb("#000000"), .24); [_bas(f, x, YER + 12, z, tu, m, d) for x, z, tu in ((170, 1.05, "kulah"), (400, 1.15, "tac"), (650, 1.35, "sakal"), (890, 1.1, "kulah"), (1090, 1.0, "sakal"))]; [kisi(f, x, YER + 14, .72, cc, "sac", "", None, s) for x, cc, s in ((525, "#2f5f7a", 1), (1190, "#c8434a", -1))]; return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 5), Katman(bitir(c), 13)]
def s_nemrutkazi(p, t):
    """1880'ler: katırlarla zirveye çıkan fesli araştırmacılar ve taş baş."""
    b, e, k = _orta(p, t, 1310); pg(e, [(500, 1402), (860, 1040), (930, 1030), (1240, 1330), (1240, 1402)], karis(rgb("#a8987a"), rgb(k), .45)); c, f, kc = _yer(p, t); m = karis(rgb("#d9cbaa"), rgb(kc), .06); d = karis(rgb(m), rgb("#000000"), .24); _bas(f, 900, YER + 12, 1.5, "sakal", m, d); [kisi(f, x, YER + 8, z, cc, "kepi", "", "#a3262e", 1) for x, z, cc in ((560, 1.25, "#4a3a34"), (660, 1.15, "#c9b48a"))]; pg(f, [(600, 1236), (670, 1226), (676, 1286), (606, 1296)], "#f3e8cc"); ln(f, [(616, 1252), (660, 1246)], "#8a7a5a", 4); X, Y, ec = 270, YER + 8, "#5a4a40"; el(f, X, Y - 92, 80, 38, ec); [rc(f, X + u, Y - 74, X + u + 13, Y, ec) for u in (-64, -42, 38, 58)]; pg(f, [(X + 54, Y - 112), (X + 104, Y - 172), (X + 142, Y - 162), (X + 150, Y - 140), (X + 116, Y - 130), (X + 86, Y - 80)], ec); [pg(f, [(X + 100 + u, Y - 168), (X + 96 + u, Y - 208), (X + 112 + u, Y - 170)], ec) for u in (0, 15)]; rc(f, X - 50, Y - 160, X + 36, Y - 100, "#8a5a34"); rc(f, X - 40, Y - 190, X + 26, Y - 160, "#c9b48e"); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_cendere(p, t):
    """İki kaya arasında tek kemerli Roma köprüsü ve uçlarında sütunlar."""
    b, e, k = _orta(p, t, 1280); [pg(e, q, k) for q in ([(0, 1402), (0, 960), (150, 1010), (300, 1200), (380, 1402)], [(1240, 1402), (1240, 930), (1080, 1000), (930, 1190), (860, 1402)])]; c, f = tuval(); kc = _k(p, 2); su(f, 1396, rgb(karis(rgb("#2f8a96"), rgb(kc), .35)), rgb(p[2]), t); m = karis(rgb("#d8c49a"), rgb(kc), .08); d = karis(rgb(m), rgb("#000000"), .16); pg(f, [(60, 1420), (60, 1300), (330, 1220), (620, 1160), (910, 1220), (1180, 1300), (1180, 1420)] , m); pg(f, [(620 + 260 * math.cos(a), 1420 - 196 * math.sin(a)) for a in [math.pi * i / 24 for i in range(25)]], karis(rgb("#1c4a56"), rgb(p[1]), .4)); ln(f, [(620 + 270 * math.cos(a), 1420 - 206 * math.sin(a)) for a in [math.pi * i / 24 for i in range(25)]], d, 13); [ln(f, a, d, 9) for a in ([(60, 1300), (330, 1220), (620, 1160)], [(620, 1160), (910, 1220), (1180, 1300)])]; [(rc(f, x - 15, y - 190, x + 15, y, "#efe4c8"), rc(f, x - 23, y - 204, x + 23, y - 188, d), rc(f, x - 23, y - 14, x + 23, y, d)) for x, y in ((150, 1282), (1020, 1262), (1100, 1284))]; [pg(f, q, karis(rgb("#6b5a44"), rgb(kc), .35)) for q in ([(0, H), (0, 1290), (90, 1310), (330, 1400), (300, H)], [(1240, H), (1240, 1290), (1150, 1310), (910, 1400), (940, H)])]; [kisi(f, x, y, .68, kc, tp, "", rn, s) for x, y, tp, rn, s in ((520, 1186, "sac", None, 1), (700, 1182, "kadin", "#c98a2b", -1))]; return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_surgunkonak(p, t):
    """Denize bakan ahşap konakta mektup yazan sürgün prens."""
    b, e, k = _oda(p, t); rc(e, 0, 1000, AW, 1402, karis(rgb("#8a6a4a"), rgb(k), .5)); rc(e, 420, 1030, 900, 1260, karis(rgb(p[2]), rgb("#ffe7a0"), .2)); rc(e, 420, 1160, 900, 1260, karis(rgb("#2f7a96"), rgb(p[1]), .3)); [(pg(e, [(x - 30, 1184), (x + 30, 1184), (x + 20, 1200), (x - 22, 1200)], "#5a3a22"), pg(e, [(x, 1130), (x + 26, 1180), (x, 1180)], "#f3ede0")) for x in (540, 780)]; [rc(e, x, 1030, x + 10, 1260, "#5a3a22") for x in (415, 575, 735, 895)]; rc(e, 410, 1140, 905, 1148, "#5a3a22"); rc(e, 80, 1040, 330, 1210, "#5a3a22"); rc(e, 94, 1054, 316, 1196, "#c9b48e"); [ln(e, [(110 + 40 * i, 1180), (130 + 40 * i, 1120 + 8 * (i % 2)), (150 + 40 * i, 1180)], "#8a7a5a", 6) for i in range(5)]; c, f, kc = _yer(p, t); rc(f, 560, 1300, 960, 1322, "#6b4024"); [rc(f, x, 1322, x + 22, YER + 8, "#4a2c18") for x in (590, 910)]; pg(f, [(690, 1298), (780, 1284), (850, 1298), (850, 1304), (690, 1304)], "#f3e8cc"); kisi(f, 480, YER + 8, 1.35, "#7a2a3a", "sac", "", None, 1); [ln(f, [(470 + 8 * i, 1190), (474 + 8 * i, 1300)], "#e0b040", 3) for i in (0, 3)]; ln(f, [(520, 1206), (620, 1262), (720, 1284)], "#7a2a3a", 20); ln(f, [(722, 1288), (752, 1226)], "#f1ece2", 6); rc(f, 900, 1246, 914, 1300, "#f3efe4"); pg(f, [(900, 1244), (907, 1220), (914, 1244)], "#ffc247"); return [Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_karatahta(p, t):
    """1928: meydanda kara tahta önünde yeni harfleri gösteren öğretmen ve halk."""
    b, e, k = _orta(p, t, 1310); m = karis(rgb("#efe6d2"), rgb(k), .35); [(rc(e, x, 1180, x + 160, 1402, m), pg(e, [(x - 12, 1184), (x + 80, 1126), (x + 172, 1184)], karis(rgb("#8a4530"), rgb(k), .3)), [rc(e, x + u, 1220, x + u + 28, 1272, p[6]) for u in (28, 104)]) for x in (0, 180, 900, 1080)]; c, f, kc = _yer(p, t); [ln(f, [(x, YER + 8), (x + d, 1050)], "#6b4024", 11) for x, d in ((440, 26), (820, -26))]; rc(f, 420, 1040, 840, 1290, "#6b4024"); rc(f, 434, 1054, 826, 1276, "#1f3a34"); W = "#f3f0e6"
    ln(f, [(480, 1150), (508, 1080), (536, 1150)], W, 7); ln(f, [(490, 1126), (526, 1126)], W, 7); ln(f, [(590, 1150), (590, 1082), (626, 1090), (626, 1108), (592, 1114), (632, 1124), (630, 1146), (590, 1150)], W, 7); ln(f, [(730, 1092), (700, 1082), (682, 1112), (700, 1148), (732, 1142)], W, 7); [ln(f, [(480 + 86 * i, 1220), (540 + 86 * i, 1220)], W, 5) for i in range(4)]; kisi(f, 900, YER + 8, 1.35, "#4a5560", "sac", "", None, -1); ln(f, [(864, 1210), (800, 1170), (752, 1130)], "#4a5560", 19); g, h = tuval()
    for i, x in enumerate(range(60, 1230, 124)): _kafa(h, x, 1420 + 14 * (i % 2), 1.05, "sac", kc); el(h, x, 1412 + 14 * (i % 2), 29, 30, ("#2a1a16", "#4a2c1c", "#1c1614")[i % 3]); pg(h, [(x - 52, H), (x - 42, 1462 + 14 * (i % 2)), (x + 42, 1462 + 14 * (i % 2)), (x + 52, H)], ("#3a4a5a", "#5a4a40", "#4a3a4a")[i % 3])
    rc(h, 0, 1540, AW, H, kc)
    return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13), Katman(bitir(g), 22, 2)]
def s_aycicek(p, t):
    """Trakya ovasında ayçiçeği tarlası ve deniz."""
    b, e, k = _orta(p, t, 1280); su(e, 1290, rgb(karis(rgb("#2f7a96"), rgb(_u(p, 1, 0)), .45)), rgb(p[2]), t); c, f = tuval(); kc = _k(p, 2); pg(f, [(0, H), (0, 1330), (620, 1310), (1240, 1330), (1240, H)], karis(rgb("#3f6a34"), rgb(kc), .3)); r = random.Random(t); kisi(f, 560, 1420, 1.1, "#f1ece2", "sac", "", None, 1); el(f, 562, 1420 - 1.1 * 206, 36, 8, "#d9b45a")
    for y, n, z in ((1350, 17, .6), (1420, 13, .85), (1520, 9, 1.2)):
        for i in range(n + 1): x = i * AW / n + r.uniform(-12, 12); yy = y - 44 * z + r.uniform(-8, 8); ln(f, [(x, y + 60 * z), (x, yy)], "#4f8a3a", 8 * z); [pg(f, [(x, y + 20 * z), (x + s * 42 * z, y - 2 * z), (x + s * 30 * z, y + 28 * z)], "#4f8a3a") for s in (-1, 1)]; [pg(f, [(x + 17 * z * math.cos(a - .24), yy + 17 * z * math.sin(a - .24)), (x + 42 * z * math.cos(a), yy + 42 * z * math.sin(a)), (x + 17 * z * math.cos(a + .24), yy + 17 * z * math.sin(a + .24))], "#f0b428") for a in [q * math.pi / 7 for q in range(14)]]; el(f, x, yy, 20 * z, 20 * z, "#5a3418"); el(f, x, yy, 11 * z, 11 * z, "#3a2010")
    return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 5), Katman(bitir(c), 14)]
def s_yoruksenlik(p, t):
    """Yörük şenliği: kara çadırlar, davul zurna ve halay."""
    b, e, k = _orta(p, t, 1310); [pg(e, [(x - 120, 1402), (x - 80, 1270), (x, 1210), (x + 80, 1270), (x + 120, 1402)], karis(rgb("#4a3a34"), rgb(k), .25)) for x in (120, 1120)]; [(ln(e, [(x, 1310), (x, 1090)], "#e9dcc0", 5), bayrak(e, x + 3, 1092, 84, 0)) for x in (330, 860)]; c, f, kc = _yer(p, t)
    for i, x in enumerate((430, 530, 630, 730, 830)): (kisi if i % 2 else (lambda f_, a, b_, z, cc, tip, ar, rn, yn: _kadin(f_, a, b_, z * .92, cc, "#6b2a34", "#e9dcc0")))(f, x, YER + 8, 1.12, ("#c8434a", "#2f5f7a", "#e0a02a", "#5a4a40", "#2f7f88")[i], "sac", "", None, 1); 
    [ln(f, [(x + 24, 1250), (x + 50, 1222), (x + 76, 1250)], "#e2bf9c", 11) for x in (430, 530, 630, 730)]; kisi(f, 210, YER + 8, 1.2, "#f1ece2", "sac", "", None, 1); el(f, 262, 1290, 44, 48, "#a3262e"); el(f, 268, 1290, 34, 40, "#f3e8cc"); ln(f, [(236, 1230), (296, 1262)], "#6b4024", 8); kisi(f, 1030, YER + 8, 1.2, "#5a6a72", "sac", "", None, -1); pg(f, [(1008, 1176), (940, 1216), (926, 1190), (1004, 1168)], "#8a5a34"); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 14)]
def s_limanvinc(p, t):
    """Günümüz konteyner limanı: vinçler, konteynerler, yük gemisi."""
    b, e, k = _orta(p, t, 1270); su(e, 1300, rgb(karis(rgb("#2f7a96"), rgb(_u(p, 1, 0)), .45)), rgb(p[2]), t); c, f = tuval(); kc = _k(p, 2); C = ("#c8434a", "#2f7f88", "#e0a02a", "#3f6a9a", "#c8604a", "#4f8a5a"); r = random.Random(t); pg(f, [(40, 1318), (760, 1318), (700, 1396), (100, 1396)], "#25405f"); rc(f, 70, 1190, 150, 1320, "#f1ede4"); [rc(f, 82 + 20 * i, 1210, 94 + 20 * i, 1224, p[6]) for i in range(3)]
    [rc(f, 170 + 62 * i, 1318 - 30 * (j + 1), 228 + 62 * i, 1316 - 30 * j, C[(i * 2 + j) % 6]) for i in range(8) for j in range(2 + (i % 2) + (i % 3 == 0))]; su(f, 1384, rgb(karis(rgb("#2f7a96"), rgb(kc), .4)), rgb(p[2]), t + 3); rc(f, 790, 1370, AW, H, karis(rgb("#7a7a78"), rgb(kc), .45)); [rc(f, 1000 + 82 * i, 1370 - 36 * (j + 1), 1076 + 82 * i, 1368 - 36 * j, C[(i + 2 * j) % 6]) for i in range(3) for j in range(3 - (i % 2))]
    for x in (830, 1010): O = "#e0752a"; [ln(f, [(x + u, 1372), (x + u, 1000)], O, 11) for u in (0, 74)]; ln(f, [(x, 1180), (x + 74, 1180)], O, 8); ln(f, [(x - 270, 1050), (x + 130, 1050)], O, 11); ln(f, [(x + 37, 930), (x - 250, 1048)], O, 4); ln(f, [(x + 37, 930), (x + 120, 1048)], O, 4); [ln(f, [(x + u, 1002), (x + 37, 930)], O, 8) for u in (0, 74)]
    ln(f, [(640, 1056), (640, 1170)], "#e9dcc0", 3); rc(f, 608, 1170, 672, 1200, "#e0a02a"); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
SEHIR6 = 1                                                                   # Şehirlerin hikâyeleri 46-54
def s_yildizkuyu(p, t):
    """Medrese avlusunda, tepedeki açıklıktan kuyuya yansıyan yıldızları izleyen talebeler."""
    b, e, k = _oda(p, t); m = karis(rgb("#cdb98e"), rgb(k), .5); rc(e, 0, 980, AW, 1402, m); pg(e, [(400, 980), (840, 980), (780, 1060), (460, 1060)], "#0f1430"); r = random.Random(t); [el(e, r.uniform(430, 810), r.uniform(985, 1050), r.uniform(2, 5), r.uniform(2, 5), "#fff2c8") for _ in range(26)]; pg(e, [(470, 1060), (770, 1060), (700, 1330), (540, 1330)], karis(rgb("#ffe7a0"), rgb(m), .72)); [(kemer(e, x, 1120, 1402, 62, karis(rgb(m), rgb("#000000"), .4)), kemer(e, x, 1180, 1402, 34, p[6])) for x in (110, 280, 960, 1130)]; c, f, kc = _yer(p, t); el(f, 620, YER - 4, 170, 44, "#8a7a62"); el(f, 620, YER - 14, 150, 36, "#b8a684"); el(f, 620, YER - 14, 122, 28, "#0f1430"); [el(f, 620 + 104 * math.cos(a) * q, YER - 14 + 21 * math.sin(a) * q, 4, 3, "#fff2c8") for a, q in ((r.uniform(0, 6.3), r.random() ** .5) for _ in range(16))]; [kisi(f, x, YER + 8, z, kc, "sarik", "", rn, s) for x, z, rn, s in ((390, 1.25, "#f1ece2", 1), (270, 1.05, "#35a3b0", 1), (850, 1.2, "#c98a2b", -1), (980, 1.05, "#f1ece2", -1))]; return [Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_japonbahce(p, t):
    """Bozkırda kırmızı köprülü, göletli Japon bahçesi."""
    b, e, k = _orta(p, t, 1300); c, f, kc = _yer(p, t); rc(f, 0, 1384, AW, H, karis(rgb("#4a7a3a"), rgb(kc), .35)); el(f, 620, 1440, 430, 62, karis(rgb("#2f7f96"), rgb(kc), .2)); R = "#c8322a"; ln(f, [(340 + 28 * i, 1390 - 110 * math.sin(math.pi * i / 20)) for i in range(21)], R, 20); ln(f, [(340 + 28 * i, 1330 - 110 * math.sin(math.pi * i / 20)) for i in range(21)], R, 9); [ln(f, [(340 + 28 * i, 1390 - 110 * math.sin(math.pi * i / 20)), (340 + 28 * i, 1322 - 110 * math.sin(math.pi * i / 20))], R, 9) for i in range(0, 21, 3)]; r = random.Random(t)
    for x, s in ((130, 1), (1100, -1)): ln(f, [(x, 1400), (x + s * 14, 1290), (x + s * 60, 1190)], "#4a3024", 19); ln(f, [(x + s * 14, 1290), (x - s * 50, 1200)], "#4a3024", 12); [el(f, x + s * 20 + r.uniform(-120, 120), 1160 + r.uniform(-60, 60), 22, 18, r.choice(("#f0a8c0", "#f6c4d4", "#e888a8"))) for _ in range(40)]
    [(rc(f, x - 9, 1340, x + 9, 1398, "#a8a498"), rc(f, x - 25, 1306, x + 25, 1342, "#c4c0b4"), rc(f, x - 13, 1312, x + 13, 1336, p[6]), pg(f, [(x - 42, 1308), (x, 1280), (x + 42, 1308)], "#8a867a")) for x in (270, 980)]; [el(f, x, y, 34, 10, "#5a9a4a") for x, y in ((430, 1460), (780, 1440), (560, 1474))]; kisi(f, 600, 1286, .8, "#2f5f7a", "sac", "", None, 1); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_golgekapi(p, t):
    """Selçuklu taç kapısının süslerinde beliren taçlı kadın başı gölgesi."""
    b, e, k = _orta(p, t, 1310); c, f, kc = _yer(p, t); m = karis(rgb("#dcc08a"), rgb(kc), .06); g2 = karis(rgb(m), rgb("#6b4a2a"), .3); G = karis(rgb(m), rgb("#2a1a16"), .62); rc(f, 120, 1210, 1120, YER + 8, karis(rgb(m), rgb(kc), .18)); rc(f, 390, 920, 850, YER + 8, m); rc(f, 378, 904, 862, 924, g2); [ln(f, [(412 + 12 * i, YER), (412 + 12 * i, 948 + 10 * i), (828 - 12 * i, 948 + 10 * i), (828 - 12 * i, YER)], g2, 4) for i in range(4)]
    kemer(f, 620, 1010, YER + 8, 132, karis(rgb(m), rgb("#000000"), .2)); [[pg(f, [(620 + u - 13, y), (620 + u + 13, y), (620 + u, y + 21)], m) for u in range(-90 + 13 * (j % 2), 95, 27) if abs(u) < 104 - 14 * (4 - j)] for j, y in enumerate((1066, 1090, 1114, 1138, 1162))]; kemer(f, 620, 1210, YER + 8, 62, "#5a3a22")
    X, Y = 672, 1112; el(f, X, Y, 42, 50, G); pg(f, [(X - 36, Y - 22), (X - 44, Y + 2), (X - 58, Y + 14), (X - 42, Y + 20), (X - 46, Y + 32), (X - 34, Y + 46), (X, Y + 40), (X, Y - 30)], G); pg(f, [(X - 6, Y + 30), (X + 30, Y + 26), (X + 34, Y + 72), (X + 58, Y + 96), (X - 36, Y + 96), (X - 12, Y + 72)], G); ln(f, [(X + 34, Y - 10), (X + 52, Y + 30), (X + 50, Y + 84)], G, 19); pg(f, [(X - 44, Y - 36), (X - 54, Y - 84), (X - 28, Y - 62), (X - 4, Y - 98), (X + 18, Y - 62), (X + 46, Y - 84), (X + 40, Y - 36)], G); ln(f, [(X - 44, Y - 32), (X + 42, Y - 32)], karis(rgb(m), rgb("#2a1a16"), .3), 5); kisi(f, 250, YER + 8, 1.15, "#2f5f7a", "sac", "", None, 1); ln(f, [(284, 1236), (350, 1180)], "#2f5f7a", 15); _kadin(f, 1000, YER + 8, 1.1, "#c98a2b", "#22304a"); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_maden(p, t):
    """Daracık galeride çocuk ve yetişkin Tunç Çağı madencileri."""
    b, e = tuval(); D = karis(rgb("#2a201c"), rgb(p[0]), .25); rc(e, 0, 0, AW, H, D); pg(e, [(0, 1180), (240, 1120), (520, 1160), (820, 1090), (1240, 1130), (1240, 1420), (0, 1420)], karis(rgb("#6b4a34"), rgb(D), .3)); r = random.Random(t); [pg(e, [(x, y), (x + 15, y - 8), (x + 22, y + 9), (x + 5, y + 14)], "#8a96a0") for x, y in ((r.uniform(20, 1220), r.choice((r.uniform(860, 1080), r.uniform(1420, 1600)))) for _ in range(46))]; c, f, kc = _yer(p, t); [_ada(f, x, YER + 8, z, cc, s=s) for x, z, cc, s in ((250, 1.35, "#a8743a", 1), (420, .95, "#c98a2b", 1), (960, 1.3, "#a3392d", -1), (820, .9, "#2f7f88", -1))]; [(ln(f, [(x, y), (x + s * 62, y - 50)], "#6b4024", 8), pg(f, [(x + s * 48, y - 74), (x + s * 88, y - 50), (x + s * 62, y - 28)], "#8a8a84")) for x, y, s in ((290, 1250, 1), (920, 1256, -1))]; pg(f, [(560, YER + 8), (548, 1350), (680, 1350), (668, YER + 8)], "#a8743a"); [pg(f, [(x, 1352), (x + 13, 1330), (x + 30, 1350)], "#9aa6b0") for x in (556, 588, 618, 646)]; [(el(f, x, 1196, 28, 34, karis(rgb("#ff9a3c"), rgb(D), .5)), pg(f, [(x - 9, 1208), (x, 1176), (x + 9, 1208)], "#ffc247"), rc(f, x - 14, 1208, x + 14, 1218, "#b8653a")) for x in (120, 620, 1110)]; return [Katman(bitir(b), 4), Katman(bitir(c), 12)]
def s_kayaavlu(p, t):
    """Kayaya oyulmuş kemerli manastır avlusu."""
    b, e, k = _orta(p, t, 1310); ky = karis(rgb("#d0b08a"), rgb(k), .3); pg(e, [(60, 1402), (80, 1060), (240, 960), (620, 930), (1000, 960), (1160, 1070), (1180, 1402)], ky); d = karis(rgb(ky), rgb("#000000"), .5); dd = karis(rgb(ky), rgb("#000000"), .16); r = random.Random(t); [ln(e, [(x, 960 + r.randint(0, 60)), (x + r.randint(-16, 16), 1080)], dd, 6) for x in range(140, 1120, 72)]
    [(kemer(e, x, 1110, 1200, 36, d), rc(e, x - 46, 1100, x + 46, 1108, dd)) for x in range(170, 1110, 112)]; [kemer(e, x, 1250, 1402, 46, d if i % 3 else p[6]) for i, x in enumerate(range(170, 1110, 112))]; c, f, kc = _yer(p, t); [kisi(f, x, YER + 10, 1.05, cc, "sac", "", None, s) for x, cc, s in ((420, "#2f5f7a", 1),)]; _kadin(f, 520, YER + 10, 1.0, "#c8604a", "#22304a"); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_sukemer(p, t):
    """Ovada uzanan Roma su kemerleri."""
    b, e, k = _orta(p, t, 1320); pg(e, [(560, 1340), (820, 1050), (900, 1000), (1000, 1070), (1240, 1300), (1240, 1340)], k); pg(e, [(770, 1106), (820, 1050), (900, 1000), (1000, 1070), (1060, 1130), (960, 1096), (900, 1130), (840, 1086)], karis(rgb("#e4ebf0"), rgb(k), .12)); c, f, kc = _yer(p, t); m = karis(rgb("#d8c49a"), rgb(kc), .08); d = karis(rgb(m), rgb("#000000"), .15)
    for i in range(9): x = 60 + 145 * i; rc(f, x - 24, 1140, x + 24, YER + 8, m); rc(f, x - 31, 1190, x + 31, 1202, d); [ln(f, [(x - 24, y), (x + 24, y)], d, 3) for y in range(1230, 1400, 34)]
    rc(f, 0, 1090, 1240, 1130, m); [pg(f, [(x - 48, 1128), (x - 48, 1194)] + [(x + 48 * math.cos(a), 1186 - 46 * math.sin(a)) for a in [math.pi - j * math.pi / 12 for j in range(13)]] + [(x + 48, 1194), (x + 48, 1128)], m) for x in range(132, 1240, 145)]; rc(f, 0, 1078, 1240, 1092, d); ln(f, [(0, 1082), (1240, 1082)], "#6ab8c8", 6); r = random.Random(t); [ln(f, [(x, YER + 6), (x + r.randint(-6, 6), YER - r.randint(8, 22))], "#b8902f", 4) for x in range(10, AW, 26)]; [_ada(f, x, YER + 10, 1.05, cc, s=s) for x, cc, s in ((420, "#a3392d", 1), (780, "#f1ece2", -1))]; return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_elmabahce(p, t):
    """Kırmızı elma ağaçları."""
    return s_kayisi(p, t, "#d8322a")
def _boga(f, X, Y, z, cc, s):
    q = lambda *a: [(X + s * z * u, Y + z * v) for u, v in a]; el(f, *q((0, -94))[0], 98 * z, 47 * z, cc); el(f, *q((52, -112))[0], 50 * z, 44 * z, cc); [ln(f, q(*a), cc, 21 * z) for a in (((-74, -76), (-88, -36), (-80, 0)), ((-50, -70), (-54, -34), (-62, 0)), ((48, -70), (58, -34), (44, 0)), ((72, -76), (88, -38), (80, 0)))]; el(f, *q((112, -86))[0], 34 * z, 28 * z, cc); pg(f, q((122, -104), (152, -76), (142, -58), (112, -62)), cc); ln(f, q((104, -110), (118, -138), (146, -140)), "#f1ece2", 9 * z); ln(f, q((94, -106), (92, -138), (112, -152)), "#f1ece2", 8 * z); el(f, *q((122, -92))[0], 4 * z, 4 * z, "#f6f1e6"); ln(f, q((-92, -104), (-122, -74), (-116, -36)), cc, 7 * z)
def s_bogagures(p, t):
    """Yaylada kafa kafaya gelen iki boğa ve çevrede halk."""
    b, e, k = _orta(p, t, 1290); r = random.Random(t); [pg(e, [(x - 27, 1310), (x, 1310 - h), (x + 27, 1310)], karis(rgb("#1f4a34"), rgb(k), .35)) for x, h in ((q, r.randint(90, 170)) for q in range(10, 1240, 44))]
    for y, n in ((1250, 26), (1290, 24)):
        for i in range(n): x = i * AW / n + 24; el(e, x, y, 13, 15, "#d9ab84"); el(e, x, y - 8, 14, 9, r.choice(("#2a1a16", "#e9dcc0", "#a3392d", "#3a2a22"))); pg(e, [(x - 19, y + 52), (x - 15, y + 14), (x + 15, y + 14), (x + 19, y + 52)], r.choice(("#2f5f7a", "#a3392d", "#c98a2b", "#5a6a72", "#2f7f88", "#c8604a")))
    rc(e, 0, 1322, AW, 1334, "#8a5a34"); [rc(e, x, 1306, x + 12, 1402, "#8a5a34") for x in range(20, AW, 110)]; c, f, kc = _yer(p, t); rc(f, 0, 1388, AW, H, karis(rgb("#4a7a3a"), rgb(kc), .4)); _boga(f, 430, YER + 14, 1.4, "#3a2620", 1); _boga(f, 810, YER + 14, 1.4, "#17141a", -1); [el(f, 620 + u, YER + 10, 28, 9, "#a89878") for u in (-60, 0, 60)]; return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 14)]
def s_coruh(p, t):
    """Dik vadide köpüren nehirde rafting botu."""
    b, e, k = _orta(p, t, 1250); [pg(e, q, k) for q in ([(0, 1402), (0, 880), (170, 940), (330, 1130), (470, 1402)], [(1240, 1402), (1240, 850), (1050, 930), (900, 1120), (780, 1402)])]; pg(e, [(330, 1130), (170, 940), (0, 880), (0, 1000), (180, 1090)], karis(rgb("#2f5a42"), rgb(k), .5)); c, f = tuval(); kc = _k(p, 2); S = karis(rgb("#3f9aa8"), rgb(kc), .2); pg(f, [(560, 1290), (690, 1290), (1240, 1480), (1240, H), (0, H), (0, 1480)], S); r = random.Random(t); [ln(f, [(x, y), (x + r.randint(26, 80), y + r.randint(-9, 9))], "#e4f2f4", 7) for x, y in ((r.uniform(40, 1160), r.uniform(1450, 1640)) for _ in range(34))]; [el(f, x, y, z, z * .6, "#5a5a56") for x, y, z in ((250, 1450, 56), (1010, 1470, 66), (420, 1390, 30), (860, 1384, 34))]; [el(f, x, y, z, z * .45, "#e4f2f4") for x, y, z in ((250, 1476, 66), (1010, 1500, 76))]
    pg(f, [(400, 1440), (430, 1390), (830, 1370), (880, 1420), (830, 1480), (440, 1496)], "#e0752a"); pg(f, [(470, 1436), (490, 1412), (790, 1398), (820, 1424), (790, 1452), (490, 1466)], "#8a3a1a"); [(ln(f, [(x, 1440), (x + 5, 1376)], cc, 38), el(f, x + 7, 1340, 19, 21, "#e2bf9c"), el(f, x + 6, 1330, 22, 15, "#25405f"), ln(f, [(x + 4, 1386), (x + s * 40, 1420), (x + s * 74, 1500)], "#6b4024", 7)) for x, cc, s in ((500, "#c8434a", -1), (590, "#e0a02a", 1), (690, "#c8434a", -1), (780, "#e0a02a", 1))]; ln(f, [(390, 1500), (890, 1484)], "#e4f2f4", 13); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 14)]
def s_baraj(p, t):
    """Vadiyi kapatan kemerli dev baraj."""
    b, e, k = _orta(p, t, 1200); [pg(e, q, k) for q in ([(0, 1402), (0, 850), (190, 910), (360, 1090), (430, 1402)], [(1240, 1402), (1240, 830), (1040, 910), (880, 1090), (810, 1402)])]; pg(e, [(268, 1000), (972, 1000), (890, 1090), (350, 1090)], karis(rgb("#2f86b0"), rgb(k), .15)); c, f, kc = _yer(p, t); m = karis(rgb("#cfd0cc"), rgb(kc), .1); d = karis(rgb(m), rgb("#000000"), .13); pg(f, [(300, 1070), (460, 1100), (620, 1108), (780, 1100), (940, 1070), (860, 1290), (780, YER + 8), (460, YER + 8), (380, 1290)], m); ln(f, [(300, 1070), (460, 1100), (620, 1108), (780, 1100), (940, 1070)], d, 15); [ln(f, [(330 + 9 * i, 1140 + 46 * i), (620, 1172 + 46 * i), (910 - 9 * i, 1140 + 46 * i)], d, 3) for i in range(5)]; [(pg(f, [(x - 15, 1300), (x + 15, 1300), (x + 30, YER + 8), (x - 30, YER + 8)], "#e4f2f4")) for x in (560, 680)]; pg(f, [(0, YER + 8), (0, 1180), (300, 1050), (400, 1300), (470, YER + 8)], karis(rgb("#5a5248"), rgb(kc), .35)); pg(f, [(1240, YER + 8), (1240, 1160), (940, 1050), (840, 1300), (770, YER + 8)], karis(rgb("#5a5248"), rgb(kc), .35)); pg(f, [(480, YER + 4), (760, YER + 4), (860, H), (380, H)], karis(rgb("#3f9aa8"), rgb(kc), .3)); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_sualtikasaba(p, t):
    """Göl sularının altında kalan eski kasaba, yamaçta yeni evler."""
    b, e, k = _orta(p, t, 1200); [pg(e, [(x - 330, 1300), (x, y), (x + 330, 1300)], k) for x, y in ((170, 960), (1060, 930))]; r = random.Random(t); m = karis(rgb("#efe6d2"), rgb(k), .15)
    for i, x in enumerate(range(420, 830, 68)): h = 70 + 24 * (i % 3); rc(e, x, 1190 - h, x + 60, 1196, m); pg(e, [(x - 5, 1192 - h), (x + 30, 1168 - h), (x + 65, 1192 - h)], "#a3492d"); [rc(e, x + u, y, x + u + 12, y + 15, p[6]) for u in (11, 36) for y in range(1204 - h, 1176, 26)]
    c, f = tuval(); kc = _k(p, 2); S = karis(rgb("#2a7a94"), rgb(kc), .15); rc(f, 0, 1196, AW, H, S); [ln(f, [(x, y), (x + r.randint(40, 100), y)], "#9ad0dc", 3) for x, y in ((r.uniform(0, 1150), r.uniform(1204, 1236)) for _ in range(16))]; u2 = karis(rgb("#12405a"), rgb(S), .25); rc(f, 0, 1560, AW, H, u2)
    for i, x in enumerate(range(60, 1180, 126)): h = 90 + 34 * (i % 3); y = 1566; rc(f, x, y - h, x + 104, y, u2); pg(f, [(x - 9, y - h + 2), (x + 52, y - h - 40), (x + 113, y - h + 2)], u2); [rc(f, x + u, y - h + 22, x + u + 19, y - h + 48, S) for u in (17, 66)]
    rc(f, 610, 1330, 630, 1470, u2); pg(f, [(604, 1332), (620, 1286), (636, 1332)], u2); [(el(f, x, y, 24, 10, "#c9d8d8"), pg(f, [(x - 20, y), (x - 36, y - 10), (x - 36, y + 10)], "#c9d8d8")) for x, y in ((300, 1330), (380, 1360), (900, 1310), (980, 1350))]; pg(f, [(180, 1182), (330, 1182), (306, 1210), (204, 1210)], "#a3392d"); kisi(f, 256, 1190, .55, "#25282e", "sac", "", None, 1); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_yayla(p, t):
    """Sisli çam ormanı arasında ahşap yayla evleri ve inekler."""
    b, e, k = _orta(p, t, 1260); [pg(e, [(x - 280, 1320), (x, y), (x + 280, 1320)], k) for x, y in ((200, 990), (700, 940), (1120, 1000))]; r = random.Random(t); [pg(e, [(x - 20, 1300), (x, 1300 - h), (x + 20, 1300)], karis(rgb("#1f4a34"), rgb(k), .35)) for x, h in ((q, r.randint(60, 130)) for q in range(5, 1240, 34))]; [el(e, r.uniform(0, AW), r.uniform(1150, 1230), r.uniform(120, 220), 14, karis(rgb("#e4ebe8"), rgb(k), .5)) for _ in range(5)]; c, f, kc = _yer(p, t); pg(f, [(0, H), (0, 1310), (420, 1280), (860, 1330), (1240, 1300), (1240, H)], karis(rgb("#4f8a3f"), rgb(kc), .28))
    for x, y, z in ((150, 1330, 1.1), (470, 1312, .95), (930, 1346, 1.2)): rc(f, x, y - 110 * z, x + 190 * z, y, "#8a5a34"); [ln(f, [(x, y - 110 * z + q * z), (x + 190 * z, y - 110 * z + q * z)], "#6b4024", 3) for q in range(18, 110, 18)]; pg(f, [(x - 20 * z, y - 108 * z), (x + 40 * z, y - 180 * z), (x + 150 * z, y - 180 * z), (x + 210 * z, y - 108 * z)], "#5a4a42"); [rc(f, x + u * z, y - 84 * z, x + (u + 32) * z, y - 46 * z, p[6]) for u in (24, 134)]; rc(f, x + 76 * z, y - 74 * z, x + 112 * z, y, "#4a2c18"); [ln(f, [(x + 150 * z + 8 * math.sin(i), y - 180 * z - 22 * i), (x + 150 * z + 8 * math.sin(i + 1), y - 202 * z - 22 * i)], "#c9d0d0", 9 + i) for i in range(4)]
    for X, Y, z, cc in ((400, 1420, .7, "#8a4a28"), (760, 1450, .8, "#efe6d8")): el(f, X, Y - 62 * z, 72 * z, 32 * z, cc); [rc(f, X + u * z, Y - 44 * z, X + (u + 11) * z, Y, cc) for u in (-54, -36, 34, 50)]; el(f, X + 82 * z, Y - 74 * z, 25 * z, 19 * z, cc)
    _kadin(f, 610, 1430, 1.0, "#a3392d", "#3a3a44", "#e9dcc0"); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 5), Katman(bitir(c), 13)]
def s_ilkhekim(p, t):
    """Kerpiç evde ateş başında hastanın başını saran kadim şifacı."""
    b, e, k = _oda(p, t); rc(e, 0, 1000, AW, 1402, karis(rgb("#a8743a"), rgb(k), .52)); [ln(e, [(0, y), (AW, y)], karis(rgb("#6b4024"), rgb(k), .5), 3) for y in range(1040, 1400, 46)]; rc(e, 900, 1040, 1010, 1130, p[6]); ln(e, [(80, 1060), (420, 1060)], "#6b4024", 7); [(ln(e, [(x, 1060), (x, 1090)], "#6b4024", 3), [pg(e, [(x, 1090), (x + u, 1130), (x + u * .4, 1140)], "#6a8a4a") for u in (-16, 0, 16)]) for x in range(110, 420, 60)]; c, f, kc = _yer(p, t); pg(f, [(420, YER + 8), (430, 1340), (860, 1340), (870, YER + 8)], "#b8905e"); pg(f, [(500, 1342), (520, 1296), (800, 1304), (856, 1340)], "#c9a878"); el(f, 468, 1312, 31, 28, "#d9ab84"); el(f, 456, 1304, 27, 25, "#2a1a16"); ln(f, [(452, 1290), (486, 1296), (494, 1318)], "#f3efe4", 13); _ada(f, 350, YER + 8, 1.55, "#8a5a3a"); ln(f, [(384, 1240), (440, 1280)], "#d9ab84", 14); _ada(f, 930, YER + 8, 1.35, "#a3392d", s=-1); [(pg(f, [(1050 + u, YER + 6), (1070 + u, 1320 - v), (1090 + u, YER + 6)], cc)) for u, v, cc in ((0, 0, "#e0752a"), (24, 24, "#ffc247"), (50, 4, "#e0752a"))]; [el(f, 1060 + 26 * i, YER + 6, 19, 11, "#5a5248") for i in range(4)]; [pg(f, [(x, 1338), (x + 9, 1310), (x + 18, 1338)], "#17151d") for x in (700, 730)]; return [Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_egriminare(p, t):
    """Yana yatmış kırmızı tuğla minare."""
    b, e, k = _orta(p, t, 1310); r = random.Random(t); [(rc(e, x, 1402 - h, x + 84, 1402, karis(rgb("#d9cba8"), rgb(k), .5)), [rc(e, x + u, 1420 - h, x + u + 14, 1442 - h, p[6]) for u in (14, 50)]) for x, h in ((q, r.randint(80, 150)) for q in range(0, 1240, 94))]; c, f, kc = _yer(p, t); T = "#a8482e"; T2 = "#8a3a24"; G = "#d9cbaa"; q = lambda u, v: (620 + v * .13 + u, YER + 8 - v); rc(f, 420, 1290, 560, YER + 8, karis(rgb(G), rgb(kc), .15)); kubbe(f, 490, 1294, 62, karis(rgb("#7a8a94"), rgb(kc), .2)); kemer(f, 490, 1326, YER + 8, 20, p[6]); pg(f, [q(-62, 0), q(-56, 90), q(56, 90), q(62, 0)], G); pg(f, [q(-46, 90), q(-37, 460), q(37, 460), q(46, 90)], T); [ln(f, [q(-44, v), q(44 - (v - 90) * .02, v)], T2, 4) for v in range(108, 460, 17)]; [pg(f, [q(u, v), q(u + 11, v + 13), q(u, v + 26), q(u - 11, v + 13)], "#2f8a9a") for v in (180, 280, 380) for u in (-22, 0, 22)]; pg(f, [q(-37, 456), q(-58, 484), q(58, 484), q(37, 456)], G); pg(f, [q(-25, 484), q(-21, 560), q(21, 560), q(25, 484)], T); pg(f, [q(-28, 558), q(0, 640), q(28, 558)], "#4a5a60"); [ln(f, [(980, 1300 - 34 * i), (980, 1284 - 34 * i)], "#f1ece2", 4) for i in range(12)]; kisi(f, 860, YER + 8, 1.1, "#2f5f7a", "sac", "", None, -1); _kadin(f, 960, YER + 8, 1.05, "#c98a2b", "#22304a"); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_kanyon(p, t):
    """Derin kanyon, tabanında yeşil ırmak, duvarlarda oyma pencereler."""
    b, e, k = _orta(p, t, 1100); [pg(e, q, k) for q in ([(0, 1402), (0, 1010), (470, 1030), (520, 1402)], [(1240, 1402), (1240, 1000), (780, 1026), (720, 1402)])]; c, f = tuval(); kc = _k(p, 2); m = karis(rgb("#c8986a"), rgb(kc), .12); d = karis(rgb(m), rgb("#000000"), .2)
    for s in (0, 1):
        X = (lambda x: x) if s == 0 else (lambda x: AW - x); pg(f, [(X(0), H), (X(0), 1040), (X(330), 1056), (X(380), 1130), (X(400), 1260), (X(470), 1420), (X(500), H)], m); [ln(f, [(X(0), y), (X(330 + (y - 1056) * .35), y + 12)], d, 5) for y in range(1090, 1560, 62)]; [(kemer(f, X(x), y, y + 44, 14, "#3a2418")) for x, y in ((90, 1170), (170, 1190), (250, 1180), (130, 1300), (230, 1320), (320, 1310))]
    pg(f, [(520, 1390), (720, 1390), (860, H), (380, H)], karis(rgb("#3f8a7a"), rgb(kc), .25)); r = random.Random(t); [el(f, x, y, 30, 27, r.choice(("#3f7a3a", "#4f8a4a", "#2f6a34"))) for x, y in [(r.uniform(400, 520), r.uniform(1390, 1560)) for _ in range(16)] + [(r.uniform(730, 850), r.uniform(1390, 1560)) for _ in range(16)]]; kisi(f, 180, 1048, .8, "#c8434a", "sac", "", None, 1); _kadin(f, 250, 1052, .78, "#e0a02a", "#22304a"); return [Katman(bitir(_uzak(p, t, 1100)), 3), Katman(bitir(b), 5), Katman(bitir(c), 13)]
def s_flamingo(p, t):
    """Tuz Gölü'nde pembe flamingolar."""
    b, e, k = _orta(p, t, 1290); pg(e, [(700, 1310), (920, 1130), (980, 1100), (1050, 1140), (1240, 1290), (1240, 1310)], k); c, f = tuval(); kc = _k(p, 2); rc(f, 0, 1296, AW, H, karis(rgb("#f3eef0"), rgb(p[1]), .3)); rc(f, 0, 1330, AW, 1480, karis(rgb("#e8a8b8"), rgb(p[2]), .35)); r = random.Random(t); [ln(f, [(x, y), (x + r.randint(40, 130), y)], "#ffffff", 4) for x, y in ((r.uniform(0, 1150), r.uniform(1310, 1640)) for _ in range(40))]; P = "#f08aa0"; P2 = "#e0607c"
    for x, y, z, s in ((160, 1440, 1.1, 1), (330, 1410, .9, 1), (500, 1460, 1.25, -1), (680, 1420, 1, 1), (850, 1450, 1.15, -1), (1010, 1410, .9, -1), (1130, 1460, 1.1, -1)): q = lambda *a: [(x + s * z * u, y + z * v) for u, v in a]; [ln(f, q(*a), P2, 6 * z) for a in (((-6, -84), (-8, -40), (-4, 0)), ((8, -84), (12, -44), (8, 0)))]; el(f, *q((0, -106))[0], 45 * z, 25 * z, P); pg(f, q((-34, -112), (-68, -94), (-30, -90)), P2); ln(f, q((34, -112), (58, -144), (42, -178), (54, -208), (74, -204)), P, 11 * z); el(f, *q((70, -206))[0], 12 * z, 10 * z, P); pg(f, q((78, -210), (96, -198), (88, -184), (76, -198)), "#17141c")
    return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 14)]
def s_somun(p, t):
    """Fırınının önünde halka ekmek dağıtan yaşlı derviş."""
    b, e, k = _orta(p, t, 1310); m = karis(rgb("#d9c8a4"), rgb(k), .4); [(rc(e, x, 1200, x + 170, 1402, m), rc(e, x + 34, 1240, x + 68, 1290, p[6]), rc(e, x + 104, 1240, x + 138, 1290, p[6])) for x in (0, 1070)]; c, f, kc = _yer(p, t); pg(f, [(200, YER + 8), (200, 1220), (260, 1140), (430, 1140), (490, 1220), (490, YER + 8)], "#b8905e"); kemer(f, 345, 1230, YER - 40, 62, "#2a1410"); [pg(f, [(300 + u, YER - 42), (318 + u, YER - 42 - v), (336 + u, YER - 42)], cc) for u, v, cc in ((0, 60, "#e0752a"), (26, 84, "#ffc247"), (54, 58, "#e0752a"))]; rc(f, 180, YER - 40, 510, YER - 24, "#8a6a44"); kisi(f, 620, YER + 8, 1.4, "#8a6a4a", "sarik", "", "#f1ece2", 1); pg(f, [(608, 1160), (640, 1158), (634, 1210), (614, 1206)], "#e4dfd4"); S = "#d8a050"; ln(f, [(660, 1230), (740, 1250)], "#8a6a4a", 19); el(f, 762, 1246, 36, 20, S); [ln(f, [(746 + 14 * i, 1236), (752 + 14 * i, 1250)], "#a8703a", 3) for i in range(3)]; [kisi(f, x, YER + 8, z, kc, tp, "", rn, -1) for x, z, tp, rn in ((860, 1.15, "sarik", "#c98a2b"), (950, 1.1, "kadin", "#efe3c6"), (1030, .8, "cocuk", None))]; [el(f, 545 + 22 * i - 40 * (i > 2), YER - 6 - 24 * (i > 2), 25, 14, S) for i in range(5)]; return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_kayakale(p, t, deniz=True):
    """Sivri kaya tepesinde kale, yüzlerce basamak, aşağıda deniz."""
    b, e, k = _orta(p, t, 1280); deniz and su(e, 1290, rgb(karis(rgb("#2f7a96"), rgb(_u(p, 1, 0)), .45)), rgb(p[2]), t); c, f = tuval(); kc = _k(p, 2); ky = karis(rgb("#6b6a5a"), rgb(kc), .25); pg(f, [(180, H), (230, 1400), (380, 1230), (500, 1040), (600, 950), (760, 950), (840, 1050), (940, 1240), (1060, 1410), (1100, H)], ky); r = random.Random(t); [el(f, x, y, 34, 25, karis(rgb("#2f5a3a"), rgb(kc), .25)) for x, y in ((r.uniform(230, 1050), r.uniform(1340, 1460)) for _ in range(46))]; m = "#cdb98e"; pts = [(420, 1400), (560, 1330), (470, 1260), (610, 1190), (540, 1120), (650, 1050), (670, 960)]; [ln(f, [pts[i], pts[i + 1]], m, 17) for i in range(6)]; [[ln(f, [(pts[i][0] + (pts[i + 1][0] - pts[i][0]) * j / 9 - 9, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * j / 9), (pts[i][0] + (pts[i + 1][0] - pts[i][0]) * j / 9 + 9, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * j / 9)], "#8a7a5a", 3) for j in range(10)] for i in range(6)]
    rc(f, 580, 880, 790, 956, m); [rc(f, x, 866, x + 19, 884, m) for x in range(580, 780, 34)]; rc(f, 720, 830, 790, 950, m); [rc(f, x, 816, x + 17, 834, m) for x in (720, 746, 773)]; kemer(f, 660, 906, 956, 15, "#3a2a1c"); [_ada(f, x, y, .6, cc) for x, y, cc in ((520, 1352, "#a3392d"), (560, 1216, "#f1ece2"))]; return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 12)]
def s_dagkale(p, t):
    """Karasal dağda sivri kaya üstünde kale."""
    return s_kayakale(p, t, False)
def s_anatanrica(p, t):
    """Kazıda, taş nişin içinde tahtında oturan ana tanrıça heykeli."""
    b, e, k = _orta(p, t, 1310); c, f, kc = _yer(p, t); T = karis(rgb("#8a6a44"), rgb(kc), .2); pg(f, [(120, YER + 8), (160, 1140), (330, 1080), (910, 1080), (1080, 1140), (1120, YER + 8)], T); r = random.Random(t); [pg(f, [(x, y), (x + 40, y - 6), (x + 46, y + 22), (x + 4, y + 26)], karis(rgb("#b8a684"), rgb(T), .4)) for x, y in ((r.uniform(180, 1000), r.uniform(1110, 1350)) for _ in range(34))]; rc(f, 470, 1090, 770, YER + 8, "#b8a684"); kemer(f, 620, 1130, YER + 8, 118, "#3a2e24"); W = "#f3efe6"; G = "#cfc8b8"; X = 620; rc(f, X - 84, 1220, X + 84, YER + 8, G); rc(f, X - 84, 1190, X - 62, 1330, W); rc(f, X + 62, 1190, X + 84, 1330, W); pg(f, [(X - 58, 1370), (X - 50, 1290), (X - 40, 1200), (X + 40, 1200), (X + 50, 1290), (X + 58, 1370)], W); [ln(f, [(X + u, 1300), (X + u * 1.25, 1368)], G, 4) for u in (-32, -11, 11, 32)]; ln(f, [(X - 40, 1290), (X + 40, 1290)], G, 6); [ln(f, [(X + s * 38, 1212), (X + s * 58, 1256), (X + s * 66, 1290)], W, 17) for s in (-1, 1)]; el(f, X, 1166, 27, 32, W); rc(f, X - 25, 1108, X + 25, 1142, G); [rc(f, X - 25 + 14 * i, 1098, X - 17 + 14 * i, 1112, G) for i in range(4)]
    kisi(f, 280, YER + 8, 1.2, "#c9b48a", "sac", "", None, 1); pg(f, [(248, 1160), (312, 1160), (298, 1138), (262, 1138)], "#e4d3a4"); _kadin(f, 940, YER + 8, 1.15, "#2f7f88", "#6b5a44", pan=1); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_onbinler(p, t):
    """Dağdan inen yorgun antik askerler denizi görüp sevinçle el kaldırıyor."""
    b, e, k = _orta(p, t, 1240); su(e, 1240, rgb(karis(rgb("#2f86a8"), rgb(_u(p, 1, 0)), .3)), rgb(p[2]), t); [(pg(e, [(x - 60, 1290), (x + 60, 1290), (x + 42, 1312), (x - 46, 1312)], "#6b4024"), ln(e, [(x, 1290), (x, 1200)], "#6b4024", 5), pg(e, [(x - 34, 1210), (x + 34, 1210), (x + 30, 1262), (x - 30, 1262)], "#f1e4c8")) for x in (860, 1040)]; c, f, kc = _yer(p, t); pg(f, [(0, H), (0, 1210), (260, 1230), (560, 1330), (820, 1410), (1240, 1440), (1240, H)], karis(rgb("#5a6a42"), rgb(kc), .45))
    for i, (x, y, z) in enumerate(((90, 1236, 1.2), (200, 1244, 1.25), (320, 1268, 1.2), (440, 1306, 1.25), (560, 1348, 1.2), (690, 1388, 1.25))): _ada(f, x, y, z, ("#a3392d", "#8a5a3a", "#a3392d")[i % 3]); pg(f, [(x - 25, y - 176), (x - 20, y - 208), (x + 20, y - 208), (x + 25, y - 176)], "#c98a2b"); pg(f, [(x - 5, y - 206), (x + 5, y - 238), (x + 26, y - 222)], "#a3262e"); ln(f, [(x + 24, y - 126), (x + 46, y - 170), (x + 42, y - 214)], "#d9ab84", 12) if i % 2 == 0 else (el(f, x + 30, y - 82, 28, 34, "#c98a2b"), el(f, x + 30, y - 82, 10, 12, "#6b4024")); ln(f, [(x - 34, y), (x - 34, y - 250)], "#6b4024", 5)
    return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 5), Katman(bitir(c), 14)]
def s_findik(p, t):
    """Fındık dalları ve çuvallar dolusu fındık toplayanlar."""
    b, e, k = _orta(p, t, 1280); su(e, 1290, rgb(karis(rgb("#2f7a96"), rgb(_u(p, 1, 0)), .45)), rgb(p[2]), t); c, f, kc = _yer(p, t); r = random.Random(t)
    for x in (90, 1140): [ln(f, [(x, YER + 8), (x + u, 1200)], "#6b4a30", 13) for u in (-56, -18, 22, 60)]; [el(f, x + r.uniform(-140, 140), 1160 + r.uniform(-90, 90), 38, 32, r.choice(("#3f7a3a", "#4f8a4a", "#5a9a4a"))) for _ in range(30)]; [(el(f, a, b2, 15, 13, "#8aba5a"), el(f, a, b2 + 6, 10, 10, "#b8783a")) for a, b2 in ((x + r.uniform(-120, 120), 1170 + r.uniform(-80, 90)) for _ in range(12))]
    _kadin(f, 360, YER + 8, 1.2, "#c8434a", "#3a3a44", "#e9dcc0"); kisi(f, 860, YER + 8, 1.25, "#5a6a72", "sac", "", None, -1)
    for x in (520, 700): pg(f, [(x - 60, YER + 8), (x - 66, 1290), (x + 66, 1290), (x + 60, YER + 8)], "#c9b48e"); el(f, x, 1288, 66, 18, "#8a5a2a"); [(el(f, a, b2, 13, 12, "#b8783a"), el(f, a, b2 - 5, 8, 4, "#dcb48a")) for a, b2 in ((x + r.uniform(-52, 52), 1282 + r.uniform(-12, 8)) for _ in range(20))]
    return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_argo(p, t):
    """Altın postu arayan kahramanların kürekli gemisi, burunda fener ışığı."""
    b, e, k = _orta(p, t, 1290); su(e, 1300, rgb(karis(rgb("#2f7a96"), rgb(_u(p, 1, 0)), .4)), rgb(p[2]), t); pg(e, [(900, 1310), (980, 1200), (1240, 1160), (1240, 1310)], k); rc(e, 1060, 1120, 1150, 1190, karis(rgb("#d9cbaa"), rgb(k), .3)); pg(e, [(1048, 1124), (1105, 1086), (1162, 1124)], karis(rgb("#8a4530"), rgb(k), .3)); c, f = tuval(); kc = _k(p, 2); w = "#7a4a26"; pg(f, [(180, 1250), (220, 1330), (820, 1330), (900, 1240), (936, 1250), (900, 1360), (810, 1420), (270, 1420), (170, 1350), (140, 1256)], w); ln(f, [(210, 1352), (850, 1352)], "#c98a2b", 9); el(f, 838, 1368, 21, 15, "#f6f1e6"); el(f, 842, 1368, 8, 9, "#17141c"); rc(f, 520, 880, 534, 1330, "#5a3a22"); pg(f, [(340, 910), (720, 910), (700, 1170), (360, 1170)], "#f1e4c8"); [ln(f, [(340 + 76 * i, 910), (360 + 68 * i, 1170)], "#d8c49a", 5) for i in range(6)]; el(f, 530, 1040, 62, 62, "#e0b040"); pg(f, [(486, 1020), (530, 990), (574, 1020), (560, 1080), (500, 1080)], "#f3d27a"); [ln(f, [(x, 1390), (x - 60, 1470)], "#c9a878", 9) for x in range(290, 830, 60)]; [_ada(f, x, 1336, .85, cc) for x, cc in ((270, "#a3392d"), (350, "#2f7f88"), (430, "#c98a2b"), (620, "#a3392d"), (700, "#f1ece2"), (780, "#2f7f88"))]; su(f, 1408, rgb(karis(rgb("#2f7a96"), rgb(kc), .4)), rgb(p[2]), t + 3); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 15)]
def s_kiraz(p, t):
    """Kiraz ağacı altında fidan alan Romalı komutan."""
    b, e, k = _orta(p, t, 1280); su(e, 1290, rgb(karis(rgb("#2f7a96"), rgb(_u(p, 1, 0)), .45)), rgb(p[2]), t); c, f, kc = _yer(p, t); r = random.Random(t); X = 330; ln(f, [(X, YER + 8), (X - 8, 1240), (X + 6, 1120)], "#5a3024", 34); [ln(f, [(X, 1210), (X + s * 100, 1090)], "#5a3024", 16) for s in (-1, 1)]; [el(f, X + u, 1050 + v, w, w * .8, cc) for u, v, w, cc in ((-120, 20, 90, "#3f7a3a"), (120, 20, 92, "#3f7a3a"), (0, -60, 112, "#4f8a4a"), (0, 40, 96, "#4f8a4a"))]; [(ln(f, [(a, b2), (a - 8, b2 + 26)], "#6a9a4a", 3), ln(f, [(a, b2), (a + 10, b2 + 24)], "#6a9a4a", 3), el(f, a - 8, b2 + 32, 11, 11, "#c8142a"), el(f, a + 10, b2 + 30, 11, 11, "#d8322a")) for a, b2 in ((X + r.uniform(-180, 180), 1040 + r.uniform(-100, 90)) for _ in range(20))]
    _ada(f, 700, YER + 8, 1.65, "#f1ece2", s=-1); pg(f, [(736, 1220), (770, 1394), (716, 1394)], "#a3262e"); ln(f, [(668, 1240), (610, 1220)], "#d9ab84", 15); ln(f, [(600, 1260), (606, 1130)], "#6b4024", 7); [pg(f, [(604, y), (604 + s * 28, y - 15), (604 + s * 8, y - 24)], "#5fa05a") for y, s in ((1200, 1), (1180, -1), (1160, 1), (1140, -1))]; pg(f, [(584, 1258), (622, 1258), (614, 1292), (592, 1292)], "#b8653a"); [(_ada(f, x, YER + 8, 1.3, "#a3262e", s=-1), pg(f, [(x - 26, 1212), (x - 22, 1178), (x + 22, 1178), (x + 26, 1212)], "#a8b0b8")) for x in (890, 1010)]; return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_islik(p, t):
    """Derin vadinin iki yamacında ıslıkla konuşan iki kişi."""
    b, e, k = _orta(p, t, 1200); [pg(e, [(x - 260, 1402), (x, y), (x + 260, 1402)], k) for x, y in ((620, 1010),)]; r = random.Random(t); c, f = tuval(); kc = _k(p, 2); G = karis(rgb("#3f7a3a"), rgb(kc), .3)
    for s in (0, 1): X = (lambda x: x) if s == 0 else (lambda x: AW - x); pg(f, [(X(0), H), (X(0), 1110), (X(230), 1130), (X(350), 1210), (X(470), 1400), (X(560), H)], G); [el(f, X(r.uniform(0, 330)), r.uniform(1270, 1560), 36, 28, r.choice(("#2f6a34", "#4f8a4a", "#3f7a3a"))) for _ in range(24)]; rc(f, X(60) - 40, 1050, X(60) + 40, 1116, "#8a5a34"); pg(f, [(X(60) - 54, 1052), (X(60), 1010), (X(60) + 54, 1052)], "#5a4a42"); rc(f, X(60) - 14, 1070, X(60) + 12, 1096, p[6])
    pg(f, [(540, 1500), (700, 1500), (760, H), (480, H)], karis(rgb("#3f9aa8"), rgb(kc), .25)); kisi(f, 230, 1134, 1.05, "#5a6a72", "sac", "", None, 1); ln(f, [(254, 996), (272, 960), (256, 936)], "#e2bf9c", 10); _kadin(f, 1010, 1134, 1.0, "#c8434a", "#22304a", "#e9dcc0"); ln(f, [(990, 1010), (974, 972), (992, 950)], "#e2bf9c", 10); [ln(f, [(300 + 52 * i + (22 + 7 * i) * math.cos(a), 950 + (30 + 11 * i) * math.sin(a)) for a in [-.9 + 1.8 * j / 8 for j in range(9)]], "#ffe7a0", 6) for i in range(5)]; [ln(f, [(940 - 52 * i - (22 + 7 * i) * math.cos(a), 960 + (30 + 11 * i) * math.sin(a)) for a in [-.9 + 1.8 * j / 8 for j in range(9)]], "#7ac0cc", 6) for i in range(4)]; return [Katman(bitir(_uzak(p, t, 1100)), 3), Katman(bitir(b), 5), Katman(bitir(c), 13)]
def s_efsaneada(p, t):
    """Denizin ortasında ağaçlı ada, sur kalıntısı ve sandal."""
    b, e, k = _orta(p, t, 1270); su(e, 1280, rgb(karis(rgb("#2f7a96"), rgb(_u(p, 1, 0)), .4)), rgb(p[2]), t); pg(e, [(330, 1300), (420, 1230), (820, 1220), (920, 1300)], karis(rgb("#6b6a5a"), rgb(k), .3)); r = random.Random(t); [el(e, r.uniform(420, 830), r.uniform(1150, 1220), 44, 36, karis(rgb(r.choice(("#2f6a34", "#3f7a3a", "#4f8a4a"))), rgb(k), .25)) for _ in range(28)]; m = karis(rgb("#cdb98e"), rgb(k), .2); rc(e, 560, 1080, 640, 1230, m); [rc(e, x, 1066, x + 18, 1084, m) for x in (560, 591, 622)]; kemer(e, 600, 1120, 1156, 11, p[6]); rc(e, 700, 1180, 850, 1240, m); [ln(e, [(x - 22, y - 8), (x - 9, y - 14), (x, y), (x + 9, y - 14), (x + 22, y - 8)], "#f3efe6", 4) for x, y in ((330, 1060), (460, 1010), (840, 1040), (960, 1090))]; c, f = tuval(); kc = _k(p, 2); pg(f, [(240, 1372), (500, 1366), (460, 1418), (280, 1418)], "#a3392d"); kisi(f, 330, 1384, .85, "#2f5f7a", "sac", "", None, 1); _kadin(f, 420, 1384, .82, "#e0a02a", "#22304a"); pg(f, [(240, 1372), (500, 1366), (460, 1418), (280, 1418)], "#a3392d"); su(f, 1406, rgb(karis(rgb("#2f7a96"), rgb(kc), .4)), rgb(p[2]), t + 3); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 15)]
def s_okucu(p, t):
    """Ovada dedektörle savaş alanını arayan arkeologlar, büyüteçte ok ucu."""
    b, e, k = _orta(p, t, 1310); c, f, kc = _yer(p, t); r = random.Random(t); [ln(f, [(x, YER + 6), (x + r.randint(-6, 6), YER - r.randint(8, 24))], "#b8902f", 4) for x in range(10, AW, 22)]; [ln(f, [(x, YER + 6), (x, 1330)], "#e0a02a", 5) for x in range(80, 640, 130)]; ln(f, [(80, 1346), (600, 1346)], "#f1ece2", 3); kisi(f, 240, YER + 8, 1.3, "#c9b48a", "sac", "", None, 1); pg(f, [(206, 1150), (276, 1150), (260, 1126), (222, 1126)], "#e4d3a4"); ln(f, [(276, 1230), (330, 1264), (420, YER)], "#25282e", 9); el(f, 432, YER + 2, 44, 11, "#25282e"); _kadin(f, 560, YER + 8, 1.15, "#2f7f88", "#6b5a44", pan=1); X, Y = 900, 1130; ln(f, [(X + 110, Y + 110), (X + 190, Y + 200)], "#8a5a34", 26); el(f, X, Y, 158, 158, "#c98a2b"); el(f, X, Y, 142, 142, "#efe6d0"); M = "#6a6a62"; pg(f, [(X - 10, Y - 104), (X + 30, Y - 20), (X + 6, Y - 4), (X - 26, Y - 4), (X - 50, Y - 20)], M); rc(f, X - 18, Y - 6, X - 2, Y + 90, M); ln(f, [(X - 10, Y - 94), (X - 10, Y - 12)], "#9a9a90", 5); el(f, X - 26, Y + 30, 9, 7, "#8a5a3a"); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_muratkopru(p, t):
    """Nehir üstünde çok gözlü taş köprü, arkada karlı dağlar."""
    return s_seyhankopru(p, t, True)
def s_laleova(p, t):
    """Karlı dağların önünde kırmızı lalelerle kaplı ova."""
    b, e, k = _orta(p, t, 1290); [(pg(e, [(x - 280, 1310), (x, y), (x + 280, 1310)], k), pg(e, [(x - 96, y + 104), (x, y), (x + 96, y + 104), (x + 50, y + 84), (x + 10, y + 116), (x - 44, y + 80)], karis(rgb("#e4ebf0"), rgb(k), .1))) for x, y in ((180, 1020), (640, 970), (1090, 1010))]; c, f = tuval(); kc = _k(p, 2); pg(f, [(0, H), (0, 1310), (620, 1296), (1240, 1310), (1240, H)], karis(rgb("#4a7a3a"), rgb(kc), .3)); r = random.Random(t); _kadin(f, 480, 1400, 1.05, "#f1ece2", "#25405f"); _spor(f, 590, 1400, .78, "#e0a02a", "#22304a", (((-22, -166), (-44, -190), (-60, -220)), ((22, -166), (44, -190), (60, -220))), (((-12, -64), (-13, -34), (-13, -6)), ((12, -64), (13, -34), (13, -6))))
    for y, n, z in ((1336, 30, .5), (1376, 24, .7), (1430, 18, .95), (1510, 13, 1.35)):
        for i in range(n + 1): x = i * AW / n + r.uniform(-12, 12); yy = y + r.uniform(-10, 10); ln(f, [(x, yy + 44 * z), (x, yy)], "#5a9a4a", 6 * z); pg(f, [(x, yy + 40 * z), (x - 20 * z, yy + 4 * z), (x - 7 * z, yy + 28 * z)], "#5a9a4a"); pg(f, [(x - 15 * z, yy - 34 * z), (x - 7 * z, yy - 22 * z), (x, yy - 38 * z), (x + 7 * z, yy - 22 * z), (x + 15 * z, yy - 34 * z), (x + 13 * z, yy - 4 * z), (x, yy + 4 * z), (x - 13 * z, yy - 4 * z)], r.choice(("#d8232a", "#c8142a", "#e0402a")))
    return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 5), Katman(bitir(c), 13)]
def s_denizati(p, t):
    """Müzede kanatlı denizatı biçimli altın broş ve ziyaretçiler."""
    b, e, k = _oda(p, t); rc(e, 0, 1010, AW, 1402, karis(rgb("#3a4450"), rgb(k), .55)); pg(e, [(590, 1010), (650, 1010), (790, 1402), (450, 1402)], karis(rgb("#ffe7a0"), rgb(k), .75)); c, f, kc = _yer(p, t); rc(f, 470, 1330, 770, YER + 8, "#4a3a34"); rc(f, 482, 1030, 758, 1330, "#25313c"); G = "#f0bf4a"; g2 = "#c98a2b"; X, Y = 620, 1170; ln(f, [(X + 6, Y - 70), (X + 26, Y - 30), (X + 10, Y + 20), (X - 20, Y + 54), (X - 4, Y + 92), (X + 34, Y + 96), (X + 44, Y + 66)], G, 31); pg(f, [(X - 22, Y - 100), (X + 14, Y - 112), (X + 30, Y - 70), (X + 2, Y - 60)], G); pg(f, [(X - 16, Y - 102), (X - 66, Y - 78), (X - 60, Y - 62), (X - 4, Y - 70)], G); [pg(f, [(X + 4 + 10 * i, Y - 106 + 14 * i), (X + 26 + 10 * i, Y - 122 + 14 * i), (X + 24 + 10 * i, Y - 92 + 14 * i)], g2) for i in range(5)]; [ln(f, [(X + 20, Y - 30 + 9 * i), (X + 70 + 7 * i, Y - 84 + 17 * i), (X + 104 - 4 * i, Y - 96 + 26 * i)], g2 if i % 2 else G, 10) for i in range(5)]; el(f, X - 14, Y - 88, 4, 4, "#17141c"); [(ln(f, [(X - 40 + 26 * i, Y + 112), (X - 40 + 26 * i, Y + 136)], g2, 3), el(f, X - 40 + 26 * i, Y + 142, 6, 8, G)) for i in range(4)]; [ln(f, a, "#dfe6ea", 5) for a in ([(482, 1030), (758, 1030)], [(482, 1030), (482, 1330)], [(758, 1030), (758, 1330)])]
    kisi(f, 260, YER + 8, 1.2, "#2f5f7a", "sac", "", None, 1); _kadin(f, 370, YER + 8, 1.05, "#c98a2b", "#22304a"); _kadin(f, 960, YER + 8, 1.1, "#c8604a", "#3a3a44"); return [Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_sandikdonus(p, t):
    """Uçaktan indirilen müze sandıkları ve bekleyen görevliler."""
    b, e, k = _orta(p, t, 1310); c, f, kc = _yer(p, t); W = "#e4e9ec"; pg(f, [(40, 1210), (110, 1140), (900, 1140), (1080, 1100), (1120, 1100), (1090, 1190), (980, 1230), (120, 1240)], W); pg(f, [(980, 1150), (1080, 1000), (1140, 1000), (1100, 1150)], "#c8434a"); [el(f, x, 1178, 11, 13, "#25405f") for x in range(220, 900, 52)]; pg(f, [(420, 1220), (640, 1220), (820, 1300), (740, 1300)], "#b8c0c6"); el(f, 560, 1270, 46, 23, "#8a949c"); [(ln(f, [(x, 1236), (x, 1360)], "#5a6068", 11), el(f, x, 1376, 25, 25, "#25282e")) for x in (200, 760)]; w = "#a8743a"; [(rc(f, x, YER + 8 - h, x + ww, YER + 8, w), [ln(f, [(x, YER + 8 - h + q), (x + ww, YER + 8 - h + q)], "#7a4c26", 4) for q in range(18, h, 26)], pg(f, [(x + ww / 2, YER - h + 30), (x + ww / 2 + 18, YER - h + 62), (x + ww / 2 - 18, YER - h + 62)], "#c8322a")) for x, ww, h in ((330, 150, 110), (500, 120, 90), (860, 140, 104))]; [kisi(f, x, YER + 12, 1.1, cc, "sac", "", None, s) for x, cc, s in ((270, "#2f5f7a", 1), (680, "#5a6a72", -1), (1060, "#25405f", -1))]; return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_sekerfab(p, t, cevher=False):
    """1926: bacası tüten şeker fabrikası, pancar yüklü kağnı ve girişimci."""
    b, e, k = _orta(p, t, 1310); m = karis(rgb("#b8654a"), rgb(k), .25); rc(e, 380, 1130, 1020, 1402, m); [pg(e, [(380 + 128 * i, 1134), (380 + 128 * i, 1080), (508 + 128 * i, 1134)], m) for i in range(5)]; [(rc(e, x, 1180, x + 50, 1260, p[6]), rc(e, x + 22, 1180, x + 28, 1260, m), rc(e, x, 1216, x + 50, 1222, m)) for x in range(420, 990, 96)]; pg(e, [(1060, 1402), (1072, 940), (1118, 940), (1130, 1402)], m); [rc(e, 1068, y, 1122, y + 10, "#f1ece2") for y in (950, 980)]; [el(e, 1096 - 34 * i, 910 - 30 * i, 30 + 10 * i, 22 + 7 * i, karis(rgb("#8a8478"), rgb(k), .3 + .1 * i)) for i in range(5)]; c, f, kc = _yer(p, t); X = 330; pg(f, [(X - 130, 1330), (X - 150, 1262), (X + 130, 1262), (X + 110, 1330)], "#8a5a34"); r = random.Random(t); [(el(f, a, b2, 23, 20, "#6a4638" if cevher else "#e8dcd0"), pg(f, [(a - 7, b2 - 16), (a - 16, b2 - 38), (a + 2, b2 - 28), (a + 14, b2 - 40), (a + 8, b2 - 16)], "#6a4638" if cevher else "#5a9a4a")) for a, b2 in ((X + r.uniform(-120, 104), 1252 + r.uniform(-34, 4)) for _ in range(17))]; pg(f, [(X - 130, 1330), (X - 150, 1270), (X + 130, 1270), (X + 110, 1330)], "#8a5a34"); [(el(f, X + u, 1352, 48, 48, "#6b4024"), el(f, X + u, 1352, 34, 34, "#a8743a"), el(f, X + u, 1352, 9, 9, "#4a2c18")) for u in (-70, 60)]; kisi(f, 580, YER + 8, 1.35, "#4a4038", "sac", "", None, -1); el(f, 580, 1120, 42, 9, "#2a2420"); rc(f, 556, 1090, 604, 1120, "#2a2420"); [kisi(f, x, YER + 8, 1.1, cc, "sac", "", None, -1) for x, cc in ((760, "#5a6a72"), (860, "#8a6a4a"))]; return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_demirfab(p, t):
    """1937: cevher yüklü kağnı ve yeni kurulan demir çelik fabrikası."""
    return s_sekerfab(p, t, True)
def s_antikcesme(p, t):
    """Dağ yamacında sütunlu, heykelli, suyu akan anıtsal antik çeşme."""
    b, e, k = _orta(p, t, 1300); [pg(e, [(x - 320, 1320), (x, y), (x + 320, 1320)], k) for x, y in ((250, 960), (950, 930))]; c, f, kc = _yer(p, t); m = "#e8dcc4"; g2 = "#b8a684"; rc(f, 200, 1130, 1040, 1350, karis(rgb(m), rgb("#000000"), .16)); rc(f, 180, 1106, 1060, 1132, g2)
    for i, x in enumerate(range(200, 1041, 140)): rc(f, x - 14, 1132, x + 14, 1330, ("#a8604a", "#f1ece2", "#7a8a94")[i % 3]); rc(f, x - 21, 1130, x + 21, 1146, m); rc(f, x - 21, 1318, x + 21, 1336, m)
    [pg(f, [(x - 84, 1108), (x, 1054), (x + 84, 1108)], m) for x in (270, 620, 970)]
    for x in (270, 410, 830, 970): kemer(f, x, 1170, 1330, 38, "#6b5a44"); pg(f, [(x - 21, 1330), (x - 17, 1240), (x + 17, 1240), (x + 21, 1330)], "#f6f3ea"); el(f, x, 1222, 13, 16, "#f6f3ea")
    S = "#8ad0dc"; kemer(f, 620, 1160, 1336, 84, "#5a7a80"); pg(f, [(596, 1210), (644, 1210), (672, 1350), (568, 1350)], S); [ln(f, [(608 + 11 * i, 1212), (598 + 17 * i, 1348)], "#e4f6f8", 4) for i in range(4)]; rc(f, 180, 1336, 1060, YER + 8, m); rc(f, 200, 1340, 1040, 1362, S); [ln(f, [(x, 1352), (x + 40, 1352)], "#e4f6f8", 3) for x in range(230, 1010, 90)]; _ada(f, 480, YER + 10, .95, "#a3392d"); _ada(f, 760, YER + 10, .95, "#2f7f88", s=-1); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_devbas(p, t):
    """Müzede insan boyunda dev mermer baş ve ayak."""
    b, e, k = _oda(p, t); rc(e, 0, 1000, AW, 1402, karis(rgb("#4a4450"), rgb(k), .5)); pg(e, [(560, 1000), (680, 1000), (900, 1402), (340, 1402)], karis(rgb("#ffe7a0"), rgb(k), .78)); c, f, kc = _yer(p, t); W = "#efe8da"; G = "#c8bda8"; X = 560; rc(f, X - 170, 1360, X + 170, YER + 8, "#5a5a62"); pg(f, [(X - 62, 1360), (X - 56, 1280), (X + 56, 1280), (X + 70, 1360)], W); el(f, X, 1190, 110, 128, W); r = random.Random(t); [el(f, X + 112 * math.cos(a), 1160 + 118 * math.sin(a), 28, 26, G) for a in [math.pi * (1 + i / 13) for i in range(14)]]; [el(f, X + u, 1070 + v, 27, 24, G) for u, v in ((-60, 0), (-20, -16), (22, -16), (62, 0), (-40, 22), (0, 12), (42, 22))]; [el(f, X + 84 * math.cos(a), 1220 + 92 * math.sin(a), 23, 23, G) for a in [math.pi * (.08 + .84 * i / 8) for i in range(9)]]; [(el(f, X + s * 40, 1172, 20, 11, "#f8f4ea"), el(f, X + s * 40, 1173, 7, 7, G), ln(f, [(X + s * 14, 1146), (X + s * 66, 1142)], G, 9)) for s in (-1, 1)]; pg(f, [(X - 10, 1160), (X + 10, 1160), (X + 21, 1224), (X - 21, 1224)], G); ln(f, [(X - 24, 1246), (X + 24, 1246)], "#a89a84", 8)
    pg(f, [(850, YER + 8), (850, 1330), (890, 1300), (940, 1330), (1060, 1366), (1070, YER + 8)], W); [el(f, 1010 + 14 * i, YER - 4, 11, 13, G) for i in range(5)]; kisi(f, 260, YER + 8, 1.15, "#2f5f7a", "sac", "", None, 1); _kadin(f, 780, YER + 8, 1.05, "#c98a2b", "#22304a"); return [Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_gladyator(p, t):
    """Tribünler önünde selam veren iki gladyatör."""
    b, e, k = _orta(p, t, 1310); m = karis(rgb("#d9c8a4"), rgb(k), .35); r = random.Random(t)
    for j in range(5):
        y = 1330 - 56 * j; rc(e, 60 - 12 * j, y, 1180 + 12 * j, y + 58, m if j % 2 else karis(rgb(m), rgb("#000000"), .12))
        for x in range(80, 1170, 38): r.random() < .8 and (el(e, x, y + 14, 10, 12, "#d9ab84"), pg(e, [(x - 14, y + 50), (x - 11, y + 25), (x + 11, y + 25), (x + 14, y + 50)], r.choice(("#a3392d", "#f1ece2", "#2f7f88", "#c98a2b", "#7a3a8a"))))
    c, f, kc = _yer(p, t); rc(f, 0, 1390, AW, H, karis(rgb("#d8b880"), rgb(kc), .35))
    for X, s, cc in ((440, 1, "#a3392d"), (800, -1, "#2f6f88")): _ada(f, X, YER + 14, 1.75, cc, s=s); Y = YER + 14 - 1.75 * 150; pg(f, [(X - 36, Y + 14), (X - 32, Y - 32), (X, Y - 48), (X + 32, Y - 32), (X + 36, Y + 14)], "#c98a2b"); pg(f, [(X - 7, Y - 44), (X, Y - 92), (X + s * 40, Y - 66), (X + 7, Y - 40)], "#c8322a"); rc(f, X - 18, Y - 14, X + 18, Y - 4, "#3a2a1c"); pg(f, [(X + s * 40, 1236), (X + s * 96, 1236), (X + s * 96, 1370), (X + s * 40, 1370)], "#8a5a34"); el(f, X + s * 68, 1302, 14, 16, "#e0b040"); ln(f, [(X - s * 34, 1220), (X - s * 64, 1160), (X - s * 60, 1090)], "#d9ab84", 16); ln(f, [(X - s * 60, 1094), (X - s * 56, 1000)], "#c9d0d6", 11); ln(f, [(X - s * 78, 1090), (X - s * 42, 1090)], "#6b4024", 8)
    return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 14)]
def s_medusa(p, t):
    """Yuvarlak alanda renkli mermerden yılan saçlı mozaik ve ziyaretçiler."""
    b, e, k = _orta(p, t, 1290); [pg(e, [(0, y), (AW, y), (AW, y + 40), (0, y + 40)], karis(rgb("#d9cbaa"), rgb(k), .4 + .08 * j)) for j, y in enumerate((1130, 1170, 1210, 1250))]; c, f = tuval(); kc = _k(p, 2); rc(f, 0, 1290, AW, H, karis(rgb("#b8a684"), rgb(kc), .3)); X, Y = 620, 1440
    for rr, cc in ((330, "#e8dcc4"), (312, "#8a3a2a"), (288, "#e8dcc4"), (268, "#4a6a72")): el(f, X, Y, rr * 1.35, rr * .5, cc)
    for q in range(5):
        for i in range(28): a = i * 2 * math.pi / 28 + q * .11; r1, r2 = 262 - 32 * q, 230 - 32 * q; pg(f, [(X + 1.35 * r1 * math.cos(a), Y + .5 * r1 * math.sin(a)), (X + 1.35 * r2 * math.cos(a + .11), Y + .5 * r2 * math.sin(a + .11)), (X + 1.35 * r1 * math.cos(a + .2), Y + .5 * r1 * math.sin(a + .2))], ("#c8604a", "#e8dcc4", "#5a7a80")[(i + q) % 3])
    el(f, X, Y, 124, 80, "#f3e8d0"); [ln(f, [(X + 52 * math.cos(a), Y - 6 + 34 * math.sin(a)), (X + 80 * math.cos(a + .2), Y - 6 + 52 * math.sin(a + .2)), (X + 108 * math.cos(a), Y - 6 + 68 * math.sin(a))], "#3f7a5a", 8) for a in [i * 2 * math.pi / 14 for i in range(14)]]; el(f, X, Y - 2, 56, 46, "#e0bc94"); [(el(f, X + s * 20, Y - 8, 11, 7, "#f8f4ea"), el(f, X + s * 20, Y - 8, 5, 5, "#17141c"), ln(f, [(X + s * 8, Y - 21), (X + s * 32, Y - 23)], "#6b4024", 4)) for s in (-1, 1)]; ln(f, [(X - 13, Y + 23), (X + 13, Y + 23)], "#a3392d", 6); kisi(f, 130, 1410, 1.1, "#2f5f7a", "sac", "", None, 1); _kadin(f, 1120, 1410, 1.05, "#c98a2b", "#22304a"); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 12)]
def s_salda(p, t):
    """Bembeyaz kumlu turkuaz göl."""
    b, e, k = _orta(p, t, 1260); [pg(e, [(x - 260, 1280), (x, y), (x + 260, 1280)], k) for x, y in ((180, 1090), (640, 1060), (1080, 1100))]; c, f = tuval(); kc = _k(p, 2); rc(f, 0, 1262, AW, H, karis(rgb("#1f6f9a"), rgb(kc), .18)); pg(f, [(0, H), (0, 1330), (300, 1320), (640, 1344), (960, 1316), (1240, 1330), (1240, H)], karis(rgb("#3fb8c8"), rgb(kc), .1)); pg(f, [(0, H), (0, 1396), (240, 1384), (520, 1420), (800, 1390), (1240, 1410), (1240, H)], karis(rgb("#8adce0"), rgb(kc), .06)); pg(f, [(0, H), (0, 1450), (300, 1430), (640, 1466), (1000, 1436), (1240, 1450), (1240, H)], karis(rgb("#fbf8f2"), rgb(kc), .05)); r = random.Random(t); [el(f, r.uniform(0, AW), r.uniform(1470, 1660), r.uniform(12, 30), 5, "#e0dcd4") for _ in range(24)]; [ln(f, [(x, y), (x + r.randint(40, 90), y)], "#dff4f6", 3) for x, y in ((r.uniform(0, 1150), r.uniform(1280, 1390)) for _ in range(20))]; kisi(f, 420, 1478, 1.05, "#2f5f7a", "sac", "", None, 1); _kadin(f, 520, 1478, 1.0, "#c8434a", "#22304a"); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_boyalicomlek(p, t):
    """Kırmızı boyalı desenli tarihöncesi çömlekler ve çömlekçi kadın."""
    b, e, k = _oda(p, t); rc(e, 0, 1000, AW, 1402, karis(rgb("#a8743a"), rgb(k), .52)); rc(e, 60, 1180, 1180, 1194, "#6b4024"); K = "#a83a24"; C = "#ecd8b0"
    def com(d, x, y, z, ds):
        el(d, x, y - 40 * z, 46 * z, 42 * z, C); rc(d, x - 24 * z, y - 96 * z, x + 24 * z, y - 70 * z, C); rc(d, x - 31 * z, y - 102 * z, x + 31 * z, y - 92 * z, K)
        if ds == 0: ln(d, [(x + (-42 + 14 * i) * z, y - (34 + 20 * (i % 2)) * z) for i in range(7)], K, 8 * z); ln(d, [(x + (-38 + 12.6 * i) * z, y - (18 + 14 * (i % 2)) * z) for i in range(7)], K, 5 * z)
        elif ds == 1: [el(d, x + u * z, y - 42 * z, 13 * z, 17 * z, K) for u in (-28, 0, 28)]; [el(d, x + u * z, y - 42 * z, 5 * z, 8 * z, C) for u in (-28, 0, 28)]
        else: [pg(d, [(x + (u - 12) * z, y - 18 * z), (x + u * z, y - 64 * z), (x + (u + 12) * z, y - 18 * z)], K) for u in (-26, 0, 26)]
    [com(e, x, 1182, .95, i % 3) for i, x in enumerate((130, 260, 390, 850, 980, 1110))]; c, f, kc = _yer(p, t); _ada(f, 420, YER + 8, 1.6, "#a3392d"); ln(f, [(458, 1230), (540, 1260), (572, 1262)], "#d9ab84", 14); ln(f, [(572, 1262), (598, 1268)], "#6b4024", 5); rc(f, 560, 1370, 760, YER + 8, "#6b4024"); com(f, 660, 1372, 1.75, 0); return [Katman(bitir(b), 5), Katman(bitir(c), 12)]
SEHIR7 = 1                                                                   # Şehirlerin hikâyeleri 55-63
def s_tasyol(p, t):
    """Sarp kayaya oyulmuş yol, tüneller ve kazmayla çalışan köylüler."""
    b, e, k = _orta(p, t, 1100); pg(e, [(760, H), (820, 1000), (980, 900), (1240, 860), (1240, H)], k); c, f = tuval(); kc = _k(p, 2); m = karis(rgb("#a89070"), rgb(kc), .25); d = karis(rgb(m), rgb("#000000"), .25); pg(f, [(0, H), (0, 850), (330, 880), (560, 980), (700, 1120), (770, 1330), (800, H)], m); [ln(f, [(0, y), (300, y + 14), (560 + (y - 980) * .3, y + 40)], d, 5) for y in range(930, 1130, 56)]; pg(f, [(0, 1230), (740, 1230), (770, 1330), (0, 1330)], "#3a2e26"); rc(f, 0, 1318, 772, 1340, "#c9b48e"); [kemer(f, x, 1196, 1320, 56, "#17120f") for x in (110, 640)]; [ln(f, [(0, y), (700, y + 20)], d, 5) for y in (1400, 1470, 1540)]
    for x, s, cc, tp in ((270, 1, "#5a6a72", "sarik"), (400, -1, "#8a5a34", "kepi"), (510, 1, "#6a4a3a", "sarik")): kisi(f, x, 1322, .8, cc, tp, "", "#f1ece2", s); ln(f, [(x + s * 14, 1260), (x + s * 54, 1216)], "#6b4024", 7); ln(f, [(x + s * 40, 1200), (x + s * 58, 1212), (x + s * 66, 1234)], "#9aa0a6", 8)
    pg(f, [(800, H), (780, 1500), (1240, 1480), (1240, H)], karis(rgb("#2f8a8a"), rgb(kc), .25)); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_tassukanal(p, t):
    """Kale içinde taş örme su kanalı ve taş tuvalet; antik görevliler."""
    b, e, k = _oda(p, t); m = karis(rgb("#a8a094"), rgb(k), .35); d = karis(rgb(m), rgb("#000000"), .16); rc(e, 0, 1000, AW, 1402, m); [(ln(e, [(0, y), (AW, y)], d, 4), [ln(e, [(x + 50 * (j % 2), y), (x + 50 * (j % 2), y + 58)], d, 4) for x in range(0, AW, 100)]) for j, y in enumerate(range(1000, 1400, 58))]; kemer(e, 1040, 1100, 1402, 86, p[6]); c, f, kc = _yer(p, t); rc(f, 0, YER - 8, 900, YER + 34, "#8a8276"); rc(f, 0, YER + 6, 900, YER + 26, "#5ab0c0"); [ln(f, [(x, YER + 15), (x + 34, YER + 15)], "#dff4f6", 3) for x in range(20, 880, 76)]; rc(f, 300, 1300, 520, YER - 6, "#d8ccb4"); el(f, 410, 1302, 110, 24, "#efe6d0"); pg(f, [(396, 1290), (424, 1290), (432, 1318), (388, 1318)], "#2a2420"); el(f, 410, 1318, 22, 8, "#2a2420"); _ada(f, 180, YER - 6, 1.45, "#a3392d"); pg(f, [(206, 1290), (246, 1282), (240, 1330), (212, 1334)], "#b8653a"); ln(f, [(244, 1290), (296, 1340), (300, YER)], "#8ad0dc", 8); _ada(f, 700, YER - 6, 1.45, "#2f6f88", s=-1); return [Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_selale(p, t):
    """Yeşil kayalardan dökülen şelale ve gezenler."""
    b, e, k = _orta(p, t, 1080); G = karis(rgb("#3f7a4a"), rgb(k), .3); pg(e, [(0, 1402), (0, 990), (260, 930), (980, 930), (1240, 1000), (1240, 1402)], G); r = random.Random(t); [el(e, r.uniform(0, AW), 930 + r.uniform(-10, 40), 46, 34, karis(rgb(r.choice(("#2f6a34", "#4f8a4a", "#3f7a3a"))), rgb(k), .2)) for _ in range(40)]; [pg(e, [(x, 960), (x + w, 960), (x + w + 16, 1400), (x - 16, 1400)], "#bfe4ec") for x, w in ((330, 60), (460, 120), (640, 80), (780, 110))]; [ln(e, [(x, y), (x + r.randint(-4, 4), y + r.randint(50, 130))], "#f6fcfd", 5) for x, y in ((r.choice((r.uniform(335, 385), r.uniform(465, 575), r.uniform(645, 715), r.uniform(785, 885))), r.uniform(965, 1270)) for _ in range(46))]; c, f, kc = _yer(p, t); el(f, 620, YER + 20, 420, 46, karis(rgb("#3f9aa8"), rgb(kc), .15)); [el(f, r.uniform(320, 920), YER - 6 + r.uniform(-14, 10), r.uniform(26, 52), 15, "#e8f6f8") for _ in range(22)]; [el(f, x, YER + 10, z, z * .6, "#5a5a56") for x, z in ((250, 46), (980, 52), (190, 34), (1060, 36))]; kisi(f, 200, YER + 30, 1.1, "#2f5f7a", "sac", "", None, 1); _kadin(f, 1040, YER + 30, 1.05, "#c8434a", "#22304a"); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_bakirci(p, t):
    """Bakırcı ustası çekiçle tepsi döver, duvarda bakır kaplar."""
    b, e, k = _oda(p, t); rc(e, 0, 1000, AW, 1402, karis(rgb("#7a5a44"), rgb(k), .5)); B = "#d07a3a"; B2 = "#e8a060"
    for i, x in enumerate(range(110, 1180, 150)): (el(e, x, 1090, 52, 52, B), el(e, x, 1090, 36, 36, B2), el(e, x, 1090, 13, 13, B)) if i % 2 == 0 else (pg(e, [(x - 30, 1140), (x - 38, 1080), (x - 13, 1056), (x - 15, 1040), (x + 15, 1040), (x + 13, 1056), (x + 38, 1080), (x + 30, 1140)], B), ln(e, [(x + 28, 1064), (x + 54, 1086), (x + 36, 1118)], B, 7), ln(e, [(x - 30, 1096), (x + 30, 1096)], B2, 5))
    c, f, kc = _yer(p, t); kisi(f, 430, YER + 8, 1.4, "#5a6a72", "sac", "", None, 1); pg(f, [(400, 1240), (460, 1240), (470, 1360), (392, 1360)], "#6b4024"); ln(f, [(470, 1230), (540, 1180), (590, 1210)], "#5a6a72", 21); ln(f, [(590, 1214), (640, 1250)], "#6b4024", 9); pg(f, [(622, 1270), (660, 1234), (676, 1252), (640, 1288)], "#8a949c"); rc(f, 610, 1330, 760, YER + 8, "#5a3a24"); el(f, 686, 1322, 128, 21, B); el(f, 686, 1319, 98, 13, B2); [ln(f, [(652 + 9 * i, 1300), (646 + 16 * i, 1276 - 8 * (i % 2))], "#ffe7a0", 4) for i in range(5)]; _kadin(f, 980, YER + 8, 1.15, "#c8604a", "#22304a"); return [Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_batiksur(p, t):
    """Göl yüzeyinin altında antik surlar ve dalgıç."""
    b, e, k = _orta(p, t, 1180); [pg(e, [(x - 320, 1230), (x, y), (x + 320, 1230)], k) for x, y in ((220, 1000), (760, 960), (1120, 1010))]; c, f = tuval(); kc = _k(p, 2); S = karis(rgb("#2a7a94"), rgb(kc), .15); r = random.Random(t); rc(f, 0, 1200, AW, H, S); [ln(f, [(x, y), (x + r.randint(40, 100), y)], "#9ad0dc", 3) for x, y in ((r.uniform(0, 1150), r.uniform(1208, 1240)) for _ in range(16))]; u = karis(rgb("#1a4a60"), rgb(S), .15); rc(f, 0, 1560, AW, H, u); pg(f, [(90, 1566), (90, 1390), (330, 1390), (360, 1430), (420, 1424), (450, 1500), (520, 1506), (540, 1566)], u); [rc(f, x, 1372, x + 30, 1394, u) for x in (90, 160, 230, 298)]; kemer(f, 210, 1450, 1566, 36, S); rc(f, 700, 1400, 1100, 1566, u); pg(f, [(680, 1404), (780, 1340), (880, 1404)], u); [kemer(f, x, 1440, 1520, 24, S) for x in (780, 900, 1020)]; pg(f, [(560, 1370), (650, 1346), (664, 1366), (576, 1392)], "#17141c"); el(f, 676, 1348, 17, 17, "#d9ab84"); rc(f, 668, 1340, 694, 1352, "#3a5a6a"); rc(f, 590, 1334, 640, 1350, "#e0a02a"); ln(f, [(566, 1382), (520, 1400), (488, 1392)], "#17141c", 12); [el(f, 700 + 9 * i, 1318 - 30 * i, 5 + i, 5 + i, "#c9ecf2") for i in range(4)]; pg(f, [(694, 1356), (900, 1420), (900, 1510)], karis(rgb("#ffe7a0"), rgb(S), .6)); pg(f, [(480, 1186), (660, 1186), (640, 1214), (500, 1214)], "#f1ece2"); kisi(f, 570, 1192, .55, "#a3392d", "sac", "", None, 1); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_caydacira(p, t):
    """Gece, ellerinde mumlu tabaklarla oynayan yöresel giysili kızlar."""
    b, e, k = _orta(p, t, 1300); r = random.Random(t); [(rc(e, x, 1402 - h, x + 110, 1402, karis(rgb("#8a7a64"), rgb(k), .5)), [rc(e, x + u, 1424 - h, x + u + 18, 1450 - h, p[6]) for u in (18, 72)]) for x, h in ((q, r.randint(110, 180)) for q in range(0, 1240, 122))]; c, f, kc = _yer(p, t)
    for x, cc in ((190, "#c8323a"), (400, "#2f7f88"), (620, "#e0a02a"), (840, "#c8323a"), (1050, "#7a3a8a")):
        z = 1.2; Y = YER + 8; q = _kadin(f, x, Y, z, cc, cc, "#efe3c6", (((-25, -164), (-54, -180), (-70, -212)), ((25, -164), (54, -180), (70, -212))), "#f1ece2", -14); ln(f, q((-22, -108), (22, -108)), "#f0c040", 9 * z); [el(f, *q((u, -222))[0], 4, 4, "#f0c040") for u in (-14, -5, 5, 14)]
        for s in (-1, 1): a, d = q((s * 70, -218))[0]; el(f, a, d - 28, 38, 42, karis(rgb("#ffcf70"), rgb(p[1]), .62)); el(f, a, d, 23, 7, "#d9a05a"); [(rc(f, a + v - 2, d - 17, a + v + 2, d - 2, "#f6f1e6"), pg(f, [(a + v - 4, d - 17), (a + v, d - 31), (a + v + 4, d - 17)], "#ffc247")) for v in (-11, 0, 11)]
    return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_gozeler(p, t):
    """Kayaların arasından fışkıran pınarlar, elinde süt kovasıyla çoban."""
    b, e, k = _orta(p, t, 1240); [(pg(e, [(x - 300, 1310), (x, y), (x + 300, 1310)], k), pg(e, [(x - 80, y + 82), (x, y), (x + 80, y + 82), (x + 30, y + 66), (x - 20, y + 92)], karis(rgb("#e4ebf0"), rgb(k), .1))) for x, y in ((200, 960), (690, 910), (1120, 980))]; c, f = tuval(); kc = _k(p, 2); r = random.Random(t); pg(f, [(0, H), (0, 1290), (420, 1250), (900, 1290), (1240, 1260), (1240, H)], karis(rgb("#4a7a3a"), rgb(kc), .3)); pg(f, [(330, 1420), (560, 1390), (1240, 1440), (1240, H), (200, H)], karis(rgb("#4aa8b4"), rgb(kc), .15)); R = karis(rgb("#8a867a"), rgb(kc), .15); [el(f, x, y, z, z * .62, R) for x, y, z in ((470, 1370, 70), (610, 1350, 90), (770, 1366, 84), (930, 1376, 78), (1080, 1392, 72))]; [(pg(f, [(x - 13, y), (x + 13, y), (x + 30, y + 78), (x - 30, y + 78)], "#f3fafb"), el(f, x, y + 80, 44, 13, "#f3fafb")) for x, y in ((540, 1366), (694, 1362), (850, 1370), (1008, 1384))]; [ln(f, [(x, y), (x + r.randint(30, 80), y + 4)], "#dff4f6", 4) for x, y in ((r.uniform(300, 1150), r.uniform(1470, 1640)) for _ in range(24))]; kisi(f, 250, 1400, 1.35, "#efe6d2", "sarik", "", "#8a5a34", 1); pg(f, [(200, 1250), (222, 1190), (278, 1190), (300, 1250), (290, 1330), (212, 1330)], "#efe6d2"); pg(f, [(300, 1290), (346, 1290), (340, 1336), (306, 1336)], "#8a5a34"); el(f, 323, 1290, 23, 7, "#fbf8f2"); ln(f, [(342, 1294), (372, 1330), (380, 1392)], "#fbf8f2", 9)
    for X, Y, z in ((90, 1420, .75), (150, 1480, .9)): el(f, X, Y - 42 * z, 46 * z, 29 * z, "#f1ece2"); [rc(f, X + u * z, Y - 26 * z, X + (u + 8) * z, Y, "#2a2420") for u in (-30, -14, 14, 28)]; el(f, X + 50 * z, Y - 50 * z, 17 * z, 14 * z, "#2a2420")
    return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_adakale(p, t):
    """Baraj gölünün ortasında ada gibi kalan kale ve gezi teknesi."""
    b, e, k = _orta(p, t, 1240); [pg(e, [(x - 330, 1310), (x, y), (x + 330, 1310)], k) for x, y in ((150, 1010), (1080, 990))]; su(e, 1290, rgb(karis(rgb("#2f86a8"), rgb(k), .3)), rgb(p[2]), t); ky = karis(rgb("#8a7a62"), rgb(k), .2); pg(e, [(380, 1330), (450, 1210), (560, 1130), (700, 1120), (800, 1190), (880, 1330)], ky); m = karis(rgb("#cdb48a"), rgb(k), .1); rc(e, 520, 1040, 760, 1150, m); [rc(e, x, 1024, x + 20, 1044, m) for x in range(520, 750, 38)]; [(rc(e, x, 980, x + 62, 1160, m), [rc(e, x + u, 964, x + u + 14, 984, m) for u in (0, 24, 48)]) for x in (486, 740)]; kemer(e, 640, 1084, 1150, 19, "#3a2a1c"); [rc(e, x, 1020, x + 10, 1050, "#3a2a1c") for x in (512, 766)]; pg(e, [(486, 1160), (802, 1160), (820, 1210), (470, 1230)], m); c, f = tuval(); kc = _k(p, 2); pg(f, [(180, 1390), (520, 1384), (480, 1440), (220, 1440)], "#f1ece2"); rc(f, 240, 1330, 440, 1388, "#2f5f7a"); [rc(f, x, 1344, x + 34, 1370, p[6]) for x in (256, 304, 352, 398)]; kisi(f, 476, 1388, .6, "#c8434a", "sac", "", None, 1); su(f, 1420, rgb(karis(rgb("#2f86a8"), rgb(kc), .35)), rgb(p[2]), t + 3); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 5), Katman(bitir(c), 13)]
def _keci(f, X, Y, z, s, cc):
    q = lambda *a: [(X + s * z * u, Y + z * v) for u, v in a]; el(f, *q((0, -72))[0], 52 * z, 28 * z, cc); [ln(f, q(*a), cc, 10 * z) for a in (((-38, -60), (-44, -28), (-38, 0)), ((-24, -58), (-24, -28), (-30, 0)), ((26, -60), (32, -28), (26, 0)), ((40, -62), (48, -30), (44, 0)))]; pg(f, q((30, -88), (58, -128), (76, -116), (52, -62)), cc); pg(f, q((52, -132), (74, -138), (102, -112), (92, -104), (66, -108)), cc); pg(f, q((78, -104), (90, -104), (80, -84)), "#3a2a20"); [ln(f, q((62 - d, -134), (56 - d, -178), (24 - d, -204), (-10 - d, -198), (-24 - d, -176)), "#d8c49a", 9 * z) for d in (0, 13)]; el(f, *q((76, -122))[0], 3.5 * z, 3.5 * z, "#17141c"); ln(f, q((-50, -80), (-62, -92)), cc, 8 * z)
def s_dagkecisi(p, t):
    """Kayalıkta uzun boynuzlu yaban keçileri ve ters laleler."""
    b, e, k = _orta(p, t, 1240); [(pg(e, [(x - 300, 1402), (x, y), (x + 300, 1402)], k), pg(e, [(x - 76, y + 100), (x, y), (x + 76, y + 100), (x + 26, y + 80), (x - 24, y + 110)], karis(rgb("#e4ebf0"), rgb(k), .1))) for x, y in ((960, 930), (600, 1010))]; c, f, kc = _yer(p, t); R = karis(rgb("#8a8070"), rgb(kc), .25); pg(f, [(0, YER + 8), (0, 1210), (150, 1180), (420, 1190), (520, 1290), (640, YER + 8)], R); pg(f, [(700, YER + 8), (760, 1330), (980, 1320), (1060, YER + 8)], R); _keci(f, 250, 1190, 1.5, 1, "#a87a4a"); _keci(f, 870, 1326, 1.05, -1, "#b88a5a")
    for x, z in ((560, .9), (1130, 1.1), (1190, .8), (690, .8)): ln(f, [(x, YER + 8), (x, YER - 100 * z)], "#5a9a4a", 8); [pg(f, [(x + u * z - 11 * z, YER - 62 * z), (x + u * z, YER - 96 * z), (x + u * z + 11 * z, YER - 62 * z)], "#e0522a") for u in (-20, 0, 20)]; [pg(f, [(x, YER - 96 * z), (x + u * z, YER - 128 * z), (x + u * .3 * z, YER - 98 * z)], "#6aaa4a") for u in (-24, -8, 8, 24)]
    return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 5), Katman(bitir(c), 13)]
def s_kocmezar(p, t):
    """Koç biçimli eski mezar taşları."""
    b, e, k = _orta(p, t, 1290); [pg(e, [(x - 280, 1310), (x, y), (x + 280, 1310)], k) for x, y in ((240, 1010), (860, 970))]; c, f, kc = _yer(p, t); r = random.Random(t); [ln(f, [(x, YER + 6), (x + r.randint(-6, 6), YER - r.randint(8, 26))], "#6a9a4a", 4) for x in range(8, AW, 20)]
    for X, z, s, m in ((250, 1.05, 1, "#a8a294"), (620, 1.4, 1, "#b8b2a2"), (1000, 1.05, -1, "#a8a294")):
        d = karis(rgb(m), rgb("#000000"), .28); q = lambda *a: [(X + s * z * u, YER + 8 + z * v) for u, v in a]; pg(f, q((-104, 0), (-104, -24), (104, -24), (104, 0)), d); pg(f, q((-88, -24), (-92, -120), (-70, -138), (60, -138), (88, -110), (84, -24), (50, -24), (46, -66), (-46, -66), (-50, -24)), m); pg(f, q((50, -132), (64, -184), (104, -190), (134, -156), (126, -132), (92, -124), (84, -96)), m); [ln(f, q(*[(82 + (28 - 3.4 * i) * math.cos(i * .75 + 3.6), -160 + (28 - 3.4 * i) * math.sin(i * .75 + 3.6)) for i in range(8)]), d, 9 * z)]; el(f, *q((112, -162))[0], 4 * z, 4 * z, d); ln(f, q((-60, -112), (-20, -96)), d, 6 * z); ln(f, q((-46, -90), (-34, -120)), d, 6 * z); el(f, *q((20, -104))[0], 17 * z, 17 * z, d); el(f, *q((20, -104))[0], 10 * z, 10 * z, m)
    return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_komurbul(p, t):
    """Dere kenarında değirmen, siyah parlak taşı eline alan genç."""
    b, e, k = _orta(p, t, 1280); r = random.Random(t); [pg(e, [(x - 27, 1310), (x, 1310 - h), (x + 27, 1310)], karis(rgb("#1f4a34"), rgb(k), .35)) for x, h in ((q, r.randint(100, 190)) for q in range(10, 1240, 42))]; m = karis(rgb("#8a6a4a"), rgb(k), .25); rc(e, 860, 1170, 1080, 1402, m); pg(e, [(836, 1176), (970, 1080), (1104, 1176)], karis(rgb("#5a4a42"), rgb(k), .2)); rc(e, 900, 1220, 940, 1262, p[6]); W = karis(rgb("#5a3a24"), rgb(k), .1); [ln(e, [(820, 1310), (820 + 84 * math.cos(a), 1310 + 84 * math.sin(a))], W, 9) for a in [i * math.pi / 4 for i in range(8)]]; [ln(e, [(820 + 84 * math.cos(a), 1310 + 84 * math.sin(a)), (820 + 84 * math.cos(a + .4), 1310 + 84 * math.sin(a + .4))], W, 13) for a in [i * .4 for i in range(16)]]; c, f, kc = _yer(p, t); pg(f, [(700, YER + 4), (930, YER + 4), (1010, H), (560, H)], karis(rgb("#3f8a9a"), rgb(kc), .3)); kisi(f, 390, YER + 8, 1.6, "#2f5f7a", "sarik", "", "#8a5a34", 1); ln(f, [(424, 1210), (500, 1180), (540, 1140)], "#2f5f7a", 24); el(f, 546, 1134, 15, 14, "#d9ab84"); el(f, 556, 1092, 66, 62, karis(rgb("#ffe7a0"), rgb(p[1]), .6)); pg(f, [(520, 1112), (530, 1072), (564, 1058), (592, 1080), (590, 1116), (556, 1126)], "#17171c"); pg(f, [(536, 1082), (560, 1068), (566, 1088)], "#6a707a"); [pg(f, [(x, YER + 6), (x + 12, YER - 24), (x + 42, YER - 28), (x + 54, YER + 6)], "#17171c") for x in (170, 232, 560)]; return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_komurocak(p, t):
    """Yer altında baretli, lambalı madenciler ve kömür vagonu."""
    b, e = tuval(); D = karis(rgb("#1c1a1c"), rgb(p[0]), .2); rc(e, 0, 0, AW, H, D); pg(e, [(150, 1402), (190, 1010), (1050, 1010), (1090, 1402)], karis(rgb("#3a3432"), rgb(D), .3)); pg(e, [(470, 1402), (500, 1120), (740, 1120), (770, 1402)], "#121012"); [(ln(e, [(x, 1402), (x + s * 28, y)], "#6b4a2c", 21), ln(e, [(x + s * 28, y), (620 + (620 - x - s * 28), y)], "#6b4a2c", 21)) for x, s, y in ((180, 1, 1030), (440, 1, 1130))]; [ln(e, [(1060, 1402), (1032, 1030)], "#6b4a2c", 21), ln(e, [(800, 1402), (772, 1130)], "#6b4a2c", 21)]; c, f, kc = _yer(p, t); [ln(f, [(0, YER + 14 + d), (AW, YER + 14 + d)], "#8a8a88", 6) for d in (0, 34)]; [rc(f, x, YER + 10, x + 16, YER + 52, "#5a3a24") for x in range(10, AW, 70)]; pg(f, [(480, 1290), (780, 1290), (750, 1384), (510, 1384)], "#6a6e74"); r = random.Random(t); [pg(f, [(x, 1292), (x + 15, 1258 - r.randint(0, 22)), (x + 44, 1262), (x + 58, 1292)], "#0f0f12") for x in range(486, 730, 34)]; [(el(f, x, 1390, 25, 25, "#3a3a3e"), el(f, x, 1390, 10, 10, "#9a9a98")) for x in (550, 710)]
    for x, z, s, cc in ((210, 1.35, 1, "#2f4a6a"), (360, 1.25, 1, "#4a5a62"), (900, 1.35, -1, "#2f4a6a"), (1050, 1.25, -1, "#4a5a62")): kisi(f, x, YER + 10, z, cc, "sac", "", None, s); Y = YER + 10 - 178 * z; el(f, x, Y - 2, 26 * z, 21 * z, "#e8b02a"); rc(f, x - 30 * z, Y, x + 30 * z, Y + 9 * z, "#e8b02a"); el(f, x + s * 18 * z, Y - 6, 9, 9, "#fff6c8"); pg(f, [(x + s * 26 * z, Y - 6), (x + s * 180, Y - 30), (x + s * 180, Y + 50)], karis(rgb("#ffe7a0"), rgb(D), .72))
    return [Katman(bitir(b), 4), Katman(bitir(c), 12)]
def s_alemdar(p, t):
    """1921: Karadeniz'de tek bacalı küçük kurtarma vapuru, arkada düşman botu."""
    b, e, k = _orta(p, t, 1280); su(e, 1290, rgb(karis(rgb("#2f6a86"), rgb(_u(p, 1, 0)), .45)), rgb(p[2]), t); pg(e, [(910, 1290), (1190, 1284), (1160, 1330), (940, 1330)], "#5a6470"); rc(e, 990, 1244, 1080, 1288, "#6a7480"); rc(e, 1020, 1196, 1046, 1246, "#5a6470"); ln(e, [(1110, 1286), (1110, 1190)], "#5a6470", 5); [ln(e, [(980 - 20, 1276), (930, 1262)], "#3a4450", 8)]; [el(e, 912 - 16 * i, 1254 - 7 * i, 13 + 4 * i, 11 + 3 * i, "#d8d4cc") for i in range(3)]; c, f = tuval(); kc = _k(p, 2); pg(f, [(150, 1290), (240, 1330), (700, 1330), (820, 1270), (790, 1430), (220, 1430)], "#17171c"); pg(f, [(190, 1400), (796, 1400), (790, 1430), (220, 1430)], "#a3392d"); rc(f, 330, 1230, 600, 1332, "#efe6d6"); rc(f, 400, 1170, 540, 1232, "#e4d8c4"); [el(f, x, 1286, 14, 14, "#25405f") for x in (370, 430, 490, 550)]; [rc(f, x, 1186, x + 26, 1212, p[6]) for x in (418, 456, 496)]; pg(f, [(440, 1170), (446, 1060), (500, 1060), (506, 1170)], "#17171c"); rc(f, 443, 1084, 504, 1104, "#c8323a"); [el(f, 466 - 32 * i, 1030 - 26 * i, 28 + 11 * i, 21 + 8 * i, karis(rgb("#4a4644"), rgb(p[1]), .25 + .12 * i)) for i in range(5)]; ln(f, [(690, 1330), (690, 1030)], "#5a3a22", 9); ln(f, [(240, 1326), (240, 1090)], "#5a3a22", 9); bayrak(f, 244, 1090, 104, 0); [kisi(f, x, 1330, .62, "#25304a", "kepi", "", None, 1) for x in (640, 730)]; su(f, 1408, rgb(karis(rgb("#2f6a86"), rgb(kc), .4)), rgb(p[2]), t + 3); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 15)]
def s_ucbaslikopek(p, t):
    """Mağara ağzında efsanedeki üç başlı köpek ve ona yaklaşan kahraman."""
    b, e, k = _orta(p, t, 1280); m = karis(rgb("#5a5248"), rgb(k), .35); pg(e, [(300, 1402), (360, 1040), (560, 920), (900, 910), (1160, 1010), (1240, 1100), (1240, 1402)], m); kemer(e, 850, 1010, 1402, 230, "#0f0c10"); c, f, kc = _yer(p, t); K = "#3a2c30"; X = 850; pg(f, [(X - 80, YER + 8), (X - 90, 1260), (X - 40, 1210), (X + 70, 1210), (X + 120, 1290), (X + 130, YER + 8)], K); rc(f, X - 86, 1300, X - 50, YER + 8, K); rc(f, X - 30, 1300, X + 6, YER + 8, K); ln(f, [(X + 120, 1330), (X + 170, 1300), (X + 176, 1240)], K, 15)
    for dx, dy, s in ((-96, 1190, -1), (0, 1140, -1), (92, 1186, 1)): ln(f, [(X + dx * .4, 1240), (X + dx, dy)], K, 46); el(f, X + dx, dy, 40, 35, K); pg(f, [(X + dx + s * 14, dy - 19), (X + dx + s * 74, dy + 2), (X + dx + s * 68, dy + 18), (X + dx + s * 14, dy + 28)], K); [pg(f, [(X + dx + u, dy - 23), (X + dx + u + 6, dy - 60), (X + dx + u + 19, dy - 25)], K) for u in (-32, 8)]; el(f, X + dx + s * 16, dy - 7, 6, 6, "#ffb040"); [pg(f, [(X + dx + s * v, dy + 17), (X + dx + s * (v + 5), dy + 29), (X + dx + s * (v + 10), dy + 17)], "#f1ece2") for v in (40, 54)]
    _ada(f, 330, YER + 8, 1.75, "#c98a2b"); ln(f, [(366, 1220), (420, 1190), (470, 1160)], "#d9ab84", 16); ln(f, [(430, 1200), (520, 1090)], "#6b4024", 15); el(f, 526, 1082, 25, 29, "#6b4024"); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_koroglu(p, t):
    """Dağ yolunda kır at üstünde yiğit."""
    b, e, k = _orta(p, t, 1260); r = random.Random(t); [pg(e, [(x - 340, 1402), (x, y), (x + 340, 1402)], k) for x, y in ((210, 950), (880, 900))]; [pg(e, [(x - 25, 1402), (x, 1402 - h), (x + 25, 1402)], karis(rgb("#1f4a34"), rgb(k), .35)) for x, h in ((q, r.randint(90, 180)) for q in range(10, 1240, 40))]; c, f, kc = _yer(p, t); X, Y, z = 600, YER + 10, 1.5; W = "#d8d4cc"; q = lambda *a: [(X + z * u, Y + z * v) for u, v in a]; el(f, *q((0, -112))[0], 92 * z, 40 * z, W); [ln(f, q(*a), W, 17 * z) for a in (((-70, -96), (-88, -50), (-78, 0)), ((-52, -92), (-50, -46), (-66, -6)), ((62, -96), (104, -66), (92, -26)), ((74, -98), (72, -48), (78, 0)))]; pg(f, q((52, -140), (96, -214), (128, -206), (94, -92)), W); pg(f, q((90, -222), (124, -230), (166, -186), (150, -172), (112, -184)), W); pg(f, q((102, -224), (106, -248), (118, -226)), W); pg(f, q((48, -146), (92, -226), (104, -214), (66, -132)), "#8a867e"); ln(f, q((-88, -120), (-122, -96), (-126, -44)), "#8a867e", 15 * z); el(f, *q((134, -202))[0], 5, 5, "#17141c"); [el(f, *q((a, d))[0], 7 * z, 6 * z, "#b8b4ac") for a, d in ((-40, -124), (-20, -104), (-56, -106), (20, -128))]
    pg(f, q((-24, -140), (24, -140), (28, -112), (-28, -112)), "#a3392d"); ln(f, q((6, -140), (26, -100), (20, -66)), "#25405f", 20 * z); pg(f, q((-24, -214), (24, -214), (22, -136), (-22, -136)), "#8a3a2a"); ln(f, q((-22, -152), (22, -152)), "#f0c040", 9 * z); ln(f, q((20, -202), (52, -172), (84, -176)), "#8a3a2a", 13 * z); el(f, *q((2, -238))[0], 19 * z, 22 * z, "#d9ab84"); pg(f, q((2, -232), (22, -236), (26, -226), (4, -224)), "#17141c"); pg(f, q((-20, -242), (-16, -270), (18, -270), (22, -242)), "#c8323a"); ln(f, q((-20, -246), (22, -246)), "#f1ece2", 10 * z); ln(f, q((-30, -210), (-66, -130)), "#6b4024", 8 * z); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 14)]
def s_ascilar(p, t):
    """Saray mutfağında kazan başında aşçılar."""
    b, e, k = _oda(p, t); rc(e, 0, 1000, AW, 1402, karis(rgb("#b8a684"), rgb(k), .5)); [(kemer(e, x, 1070, 1402, 120, karis(rgb("#3a2a22"), rgb(k), .2)), [pg(e, [(x - 46 + 32 * i, 1402), (x - 30 + 32 * i, 1340 - 18 * (i % 2)), (x - 14 + 32 * i, 1402)], ("#e0752a", "#ffc247", "#e0752a")[i]) for i in range(3)]) for x in (210, 620, 1030)]; c, f, kc = _yer(p, t); B = "#c87a3a"
    for x in (330, 860): pg(f, [(x - 92, 1290), (x + 92, 1290), (x + 74, YER), (x - 74, YER)], B); el(f, x, 1290, 92, 19, "#8a4a20"); el(f, x, 1290, 80, 14, "#e8c890"); [ln(f, [(x + u + 8 * math.sin(i), 1262 - 22 * i), (x + u + 8 * math.sin(i + 1), 1240 - 22 * i)], "#e4dfd4", 8) for u in (-40, 0, 40) for i in range(4)]
    for x, s, z in ((170, 1, 1.4), (500, -1, 1.35), (700, 1, 1.35), (1040, -1, 1.4)): kisi(f, x, YER + 8, z, "#f1ece2", "sac", "", None, s); Y = YER + 8 - 184 * z; pg(f, [(x - 21 * z, Y + 4), (x - 24 * z, Y - 40 * z), (x + 24 * z, Y - 40 * z), (x + 21 * z, Y + 4)], "#fbf8f2"); pg(f, [(x - 24 * z, YER - 120), (x + 24 * z, YER - 120), (x + 26 * z, YER - 24), (x - 26 * z, YER - 24)], "#a3392d"); ln(f, [(x + s * 26, 1220), (x + s * 80, 1210), (x + s * 118, 1284)], "#f1ece2", 17); ln(f, [(x + s * 84, 1180), (x + s * 124, 1300)], "#8a5a34", 8)
    return [Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_sonbahargol(p, t):
    """Sarı kızıl ağaçların yansıdığı orman gölü."""
    b, e, k = _orta(p, t, 1180); r = random.Random(t); S = karis(rgb("#2f6a78"), rgb(k), .2); C = ("#e0a02a", "#c8562a", "#d87a2a", "#8a9a3a", "#b8382a"); T = [(q + r.uniform(-8, 8), r.randint(80, 170), r.choice(C)) for q in range(0, 1260, 40)]; [(ln(e, [(x, 1260), (x, 1230 - h * .4)], "#4a3428", 9), el(e, x, 1220 - h * .6, 33, h * .5, karis(rgb(cc), rgb(k), .15))) for x, h, cc in T]; rc(e, 0, 1256, AW, H, S); [el(e, x, 1290 + h * .55, 30, h * .5, karis(rgb(cc), rgb(S), .55)) for x, h, cc in T]; [ln(e, [(x, y), (x + r.randint(50, 130), y)], karis(rgb("#dff4f6"), rgb(S), .4), 3) for x, y in ((r.uniform(0, 1150), r.uniform(1264, 1420)) for _ in range(26))]; c, f = tuval(); kc = _k(p, 2); pg(f, [(0, H), (0, 1430), (380, 1410), (820, 1460), (1240, 1420), (1240, H)], karis(rgb("#5a5a2a"), rgb(kc), .35)); [el(f, r.uniform(0, AW), r.uniform(1450, 1640), 11, 6, r.choice(C)) for _ in range(90)]; pg(f, [(560, 1440), (700, 1440), (720, 1330), (640, 1330)], "#8a5a34"); [ln(f, [(560 + 9 * i, 1440 - 20 * i), (704 + 2 * i, 1440 - 20 * i)], "#5a3a22", 4) for i in range(6)]; kisi(f, 330, 1430, 1.1, "#2f5f7a", "sac", "", None, 1); _kadin(f, 430, 1430, 1.05, "#c8434a", "#22304a"); return [Katman(bitir(_uzak(p, t, 1100)), 3), Katman(bitir(b), 5), Katman(bitir(c), 13)]
def s_yuksekfirin(p, t):
    """Yüksek fırından akan erimiş demir ve işçiler."""
    b, e, k = _oda(p, t); rc(e, 0, 940, AW, 1402, karis(rgb("#3a3a42"), rgb(k), .4)); [ln(e, [(x, 940), (x + 120, 1010), (x + 240, 940)], karis(rgb("#5a5a64"), rgb(k), .3), 9) for x in range(0, AW, 240)]; M = karis(rgb("#6a6e78"), rgb(k), .15); pg(e, [(380, 1402), (420, 1150), (470, 1020), (490, 850), (750, 850), (770, 1020), (820, 1150), (860, 1402)], M); [ln(e, [(620 - w, y), (620 + w, y)], "#3f434c", 10) for y, w in ((900, 134), (1020, 150), (1150, 200), (1270, 222))]; ln(e, [(750, 880), (940, 860), (960, 1402)], M, 34); c, f, kc = _yer(p, t); el(f, 620, 1330, 190, 130, karis(rgb("#ff8a2a"), rgb(p[1]), .7)); kemer(f, 620, 1262, YER + 8, 58, "#ffd060"); kemer(f, 620, 1290, YER + 8, 36, "#fff2b0"); pg(f, [(584, YER + 4), (656, YER + 4), (780, H), (460, H)], "#ff8a2a"); pg(f, [(600, YER + 4), (640, YER + 4), (700, H), (540, H)], "#ffd060"); r = random.Random(t); [ln(f, [(x, y), (x + r.randint(-10, 10), y - r.randint(8, 24))], "#ffe7a0", 4) for x, y in ((r.uniform(470, 770), r.uniform(1150, 1390)) for _ in range(44))]
    for x, s, z, cc in ((250, 1, 1.4, "#4a5a72"), (390, 1, 1.2, "#6a5a4a"), (900, -1, 1.4, "#4a5a72"), (1050, -1, 1.2, "#6a5a4a")): kisi(f, x, YER + 10, z, cc, "sac", "", None, s); Y = YER + 10 - 178 * z; el(f, x, Y - 2, 25 * z, 19 * z, "#8a6a3a"); rc(f, x - 30 * z, Y, x + 30 * z, Y + 7 * z, "#8a6a3a")
    ln(f, [(280, 1220), (540, 1350)], "#9aa0a8", 8); ln(f, [(870, 1220), (700, 1350)], "#9aa0a8", 8); return [Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_safrankonak(p, t):
    """Yamaçta üst katları taşan beyaz ahşap konaklar."""
    b, e, k = _orta(p, t, 1240); W = karis(rgb("#efe8d8"), rgb(k), .3); D = "#5a3a26"; O = karis(rgb("#a3492d"), rgb(k), .2)
    def ev(f, x, y, w, h, z, wc, oc): rc(f, x + 14 * z, y - h, x + w - 14 * z, y, wc); rc(f, x, y - h, x + w, y - h * .45, wc); rc(f, x, y - h * .47, x + w, y - h * .43, D); pg(f, [(x - 20 * z, y - h + 3), (x + w * .2, y - h - 48 * z), (x + w * .8, y - h - 48 * z), (x + w + 20 * z, y - h + 3)], oc); [rc(f, x + (18 + 40 * i) * z, y - h + 24 * z, x + (40 + 40 * i) * z, y - h + 66 * z, D) or rc(f, x + (21 + 40 * i) * z, y - h + 27 * z, x + (37 + 40 * i) * z, y - h + 63 * z, p[6]) for i in range(int((w / z - 10) // 40))]; kemer(f, x + w * .5, y - h * .34, y, 19 * z, D)
    [ev(e, x, y, w, 190, 1, W, O) for x, y, w in ((40, 1260, 170), (270, 1230, 180), (520, 1250, 180), (770, 1225, 175), (1010, 1262, 180))]; c, f, kc = _yer(p, t); [ev(f, x, YER + 8, w, 240, 1.25, "#f1ebdc", "#b8502e") for x, w in ((30, 260), (350, 250), (920, 260))]; kisi(f, 680, YER + 10, 1.1, "#2f5f7a", "sac", "", None, 1); _kadin(f, 780, YER + 10, 1.05, "#c98a2b", "#22304a"); return [Katman(bitir(_uzak(p, t, 1100)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_safran(p, t):
    """Mor safran çiçekleri toplayanlar."""
    b, e, k = _orta(p, t, 1290); c, f = tuval(); kc = _k(p, 2); r = random.Random(t); pg(f, [(0, H), (0, 1330), (620, 1310), (1240, 1330), (1240, H)], karis(rgb("#6a5238"), rgb(kc), .3)); _kadin(f, 330, 1420, 1.2, "#e0a02a", "#3a3a44", "#e9dcc0"); kisi(f, 640, 1410, 1.2, "#5a6a72", "sac", "", None, 1); _kadin(f, 950, 1420, 1.15, "#2f7f88", "#3a3a44", "#efe3c6"); pg(f, [(690, 1330), (780, 1330), (766, 1384), (704, 1384)], "#a8743a"); [el(f, 700 + 14 * i, 1326, 13, 10, "#8a5ac8") for i in range(6)]
    for y, n, z in ((1370, 26, .6), (1430, 19, .9), (1510, 14, 1.2), (1600, 11, 1.5)):
        for i in range(n + 1): x = i * AW / n + r.uniform(-14, 14); [ln(f, [(x, y + 26 * z), (x + u * z, y + 2 * z)], "#5a9a4a", 4 * z) for u in (-16, 16)]; [pg(f, [(x, y + 20 * z), (x + u * z - 8 * z, y - 10 * z), (x + u * 1.2 * z, y - 30 * z), (x + u * z + 8 * z, y - 10 * z)], cc) for u, cc in ((-13, "#8a5ac8"), (13, "#8a5ac8"), (0, "#a87ae0"))]; [ln(f, [(x, y - 4 * z), (x + u * z, y - 28 * z)], "#e0402a", 3.5 * z) for u in (-5, 5)]
    return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_yanansur(p, t):
    """Dağ üstünde alevler içindeki surlu Demir Çağı kenti, kaçanlar."""
    b, e, k = _orta(p, t, 1280); m = karis(rgb("#8a7a68"), rgb(k), .35); pg(e, [(0, 1402), (120, 1200), (1120, 1200), (1240, 1402)], k); r = random.Random(t); [pg(e, [(x - 30, 1140), (x + r.randint(-9, 9), 1140 - h), (x + 30, 1140)], cc) for x, h, cc in ((q, r.randint(70, 180), r.choice(("#e0752a", "#ffc247", "#d8492a"))) for q in range(180, 1080, 34))]; [el(e, 360 + 150 * i + 20 * j, 930 - 40 * j, 44 + 15 * j, 34 + 9 * j, karis(rgb("#3a3432"), rgb(p[1]), .2 + .12 * j)) for i in range(4) for j in range(4)]; rc(e, 100, 1110, 1140, 1260, m); [rc(e, x, 1092, x + 26, 1114, m) for x in range(100, 1130, 48)]; [(rc(e, x, 1060, x + 84, 1290, m), [rc(e, x + u, 1042, x + u + 20, 1064, m) for u in (0, 32, 64)]) for x in (250, 500, 660, 900)]; kemer(e, 622, 1150, 1290, 34, "#ff9a3c"); c, f, kc = _yer(p, t); [_ada(f, x, YER + 8, z, cc, s=s) for x, z, cc, s in ((180, 1.2, "#a3392d", -1), (290, .9, "#c98a2b", -1), (400, 1.15, "#2f7f88", -1), (840, 1.2, "#8a5a3a", 1), (950, .85, "#a3392d", 1), (1070, 1.15, "#f1ece2", 1))]; return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_romahamam(p, t):
    """Kemerli cephe önünde buharı tüten açık Roma havuzu."""
    b, e, k = _orta(p, t, 1310); m = karis(rgb("#e0d2b0"), rgb(k), .15); d = karis(rgb(m), rgb("#000000"), .16); D = karis(rgb(m), rgb("#000000"), .5); rc(e, 110, 1000, 1130, 1402, m); rc(e, 94, 984, 1146, 1006, d); rc(e, 110, 1176, 1130, 1192, d); [(kemer(e, x, 1050, 1176, 38, D), kemer(e, x, 1230, 1402, 42, D), rc(e, x + 53, 1040, x + 67, 1176, d), rc(e, x + 53, 1220, x + 67, 1402, d)) for x in range(170, 1130, 120)]; c, f, kc = _yer(p, t); rc(f, 80, YER - 6, 1160, YER + 74, "#cdbb94"); rc(f, 110, YER + 8, 1130, YER + 62, "#4ab0bc"); r = random.Random(t); [ln(f, [(x, y), (x + 50, y)], "#dff4f6", 3) for x, y in ((r.uniform(120, 1070), r.uniform(YER + 14, YER + 56)) for _ in range(22))]; [ln(f, [(x + 9 * math.sin(i + x), YER + 2 - 26 * i) for i in range(6)], "#e8ecec", 9) for x in (220, 420, 640, 860, 1040)]; _ada(f, 310, YER - 2, 1.15, "#f1ece2"); _ada(f, 540, YER - 2, 1.1, "#e8a0a8"); _ada(f, 950, YER - 2, 1.15, "#f1ece2", s=-1); el(f, 740, YER + 22, 17, 19, "#d9ab84"); pg(f, [(722, YER + 20), (724, YER + 2), (756, YER + 2), (758, YER + 20)], "#2a1a16"); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 12)]
def s_camlik(p, t):
    """Çam ormanında geyik ve yürüyen aile."""
    b, e, k = _orta(p, t, 1240); r = random.Random(t); cam = lambda f, x, y, h, cc: (rc(f, x - h * .03, y - h * .2, x + h * .03, y, "#5a3a24"), [pg(f, [(x - h * w, y - h * a), (x, y - h * (a + .42)), (x + h * w, y - h * a)], cc) for a, w in ((.14, .25), (.34, .2), (.56, .14))]); [cam(e, x, 1402, h, karis(rgb("#2a5a40"), rgb(k), .4)) for x, h in ((q, r.randint(230, 330)) for q in range(0, 1260, 70))]; c, f, kc = _yer(p, t); [cam(f, x, YER + 8, h, karis(rgb("#2f7a4a"), rgb(kc), .15)) for x, h in ((70, 420), (215, 330), (1050, 350), (1180, 440))]; D = "#a86a3a"; q = lambda *a: [(400 + 1.15 * u, YER + 8 + 1.15 * v) for u, v in a]; el(f, *q((0, -88))[0], 62, 32, D); [ln(f, q((u, -74), (u + 3, 0)), D, 9) for u in (-40, -26, 28, 42)]; pg(f, q((34, -100), (58, -156), (74, -150), (58, -84)), D); el(f, *q((74, -160))[0], 23, 14, D); [ln(f, q((62, -170), (62 + s * 16, -204), (62 + s * 10, -236)), "#e4d3a4", 6) or ln(f, q((62 + s * 16, -204), (62 + s * 34, -222)), "#e4d3a4", 6) for s in (-1, 1)]; el(f, *q((78, -163))[0], 3, 3, "#17141c"); kisi(f, 700, YER + 8, 1.2, "#2f5f7a", "sac", "", None, -1); _kadin(f, 800, YER + 8, 1.15, "#c8434a", "#22304a"); _spor(f, 890, YER + 8, .8, "#e0a02a", "#22304a", (((-22, -166), (-34, -130), (-30, -100)), ((22, -166), (34, -130), (30, -100))), (((-12, -64), (-13, -34), (-13, -6)), ((12, -64), (13, -34), (13, -6)))); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_testikebap(p, t):
    """Ateşte testi, testiyi kıran usta."""
    b, e, k = _oda(p, t); rc(e, 0, 1000, AW, 1402, karis(rgb("#8a6a4a"), rgb(k), .5)); kemer(e, 280, 1070, 1402, 160, karis(rgb("#2a1a14"), rgb(k), .15)); rc(e, 760, 1130, 1160, 1142, "#5a3a22"); T = "#b8653a"
    def testi(f, x, y, z): pg(f, [(x - 24 * z, y), (x - 44 * z, y - 50 * z), (x - 36 * z, y - 84 * z), (x - 13 * z, y - 104 * z), (x - 16 * z, y - 128 * z), (x + 16 * z, y - 128 * z), (x + 13 * z, y - 104 * z), (x + 36 * z, y - 84 * z), (x + 44 * z, y - 50 * z), (x + 24 * z, y)], T); ln(f, [(x - 40 * z, y - 62 * z), (x + 40 * z, y - 62 * z)], "#d88a5a", 6 * z)
    [testi(e, x, 1130, .7) for x in (810, 890, 970, 1050, 1120)]; c, f, kc = _yer(p, t); [pg(f, [(150 + 36 * i, YER + 8), (176 + 36 * i, 1310 - 30 * (i % 2)), (204 + 36 * i, YER + 8)], ("#e0752a", "#ffc247")[i % 2]) for i in range(7)]; [testi(f, x, YER - 4, 1) for x in (220, 340)]; rc(f, 560, 1330, 960, YER + 8, "#6b4024"); rc(f, 544, 1316, 976, 1336, "#a8743a"); el(f, 780, 1312, 104, 15, "#f1ece2"); testi(f, 780, 1312, 1.05); ln(f, [(740, 1232), (768, 1244), (790, 1230), (824, 1240)], "#2a1a14", 6); [el(f, x, 1306, 13, 10, cc) for x, cc in ((710, "#a3392d"), (728, "#8a4a28"), (840, "#a3392d"), (858, "#5a9a4a"))]; kisi(f, 500, YER + 8, 1.4, "#f1ece2", "sac", "", None, 1); ln(f, [(534, 1210), (620, 1190), (690, 1220)], "#f1ece2", 18); ln(f, [(684, 1190), (724, 1242)], "#8a949c", 13); _kadin(f, 1070, YER + 8, 1.2, "#c8604a", "#22304a"); return [Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_tahilambar(p, t):
    """Dik kayaya oyulmuş ambarlar, makarayla çekilen çuval ve tırmanan köylü."""
    b, e, k = _orta(p, t, 1310); m = karis(rgb("#d8c090"), rgb(k), .12); d = karis(rgb(m), rgb("#000000"), .16); pg(e, [(60, 1402), (90, 960), (240, 880), (1010, 870), (1160, 950), (1190, 1402)], m); r = random.Random(t); [ln(e, [(x, 890 + r.randint(0, 60)), (x + r.randint(-14, 14), 1390)], d, 4) for x in range(130, 1130, 84)]; [(rc(e, x, y, x + 42, y + 48, "#3a2a1c"), rc(e, x + 5, y + 5, x + 37, y + 48, r.choice(("#7a5230", "#8a5a34", "#5a3a22")))) for j, y in enumerate((950, 1030, 1110, 1190, 1270)) for x in range(140 + 34 * (j % 2), 1080, 92) if r.random() < .9]; c, f, kc = _yer(p, t); ln(f, [(690, 940), (770, 940)], "#5a3a22", 10); el(f, 770, 946, 17, 17, "#8a8a84"); ln(f, [(770, 946), (770, 1160)], "#e4d3a4", 5); ln(f, [(786, 946), (850, 1300)], "#e4d3a4", 5); pg(f, [(740, 1240), (734, 1180), (756, 1158), (784, 1158), (806, 1180), (800, 1240)], "#cdb48a"); kisi(f, 860, YER + 8, 1.15, "#5a6a72", "sac", "", None, -1); kisi(f, 440, 1180, .95, "#8a5a34", "sac", "", None, 1); [ln(f, [(428 + 10 * (i % 2), 1196 + 26 * i), (446 + 10 * (i % 2), 1196 + 26 * i)], "#5a4630", 7) for i in range(8)]; _kadin(f, 300, YER + 8, 1.1, "#c8434a", "#3a3a44", "#e9dcc0"); [pg(f, [(x - 34, YER + 8), (x - 40, 1340), (x - 16, 1316), (x + 16, 1316), (x + 40, 1340), (x + 34, YER + 8)], "#cdb48a") for x in (560, 640)]; return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_harabekilise(p, t):
    """Volkanik dağ eteğinde kemerli taş kilise yıkıntıları."""
    b, e, k = _orta(p, t, 1290); pg(e, [(300, 1310), (560, 1010), (690, 960), (820, 1000), (1100, 1310)], k); m = karis(rgb("#b89a7a"), rgb(k), .2); D = karis(rgb(m), rgb("#000000"), .5); pg(e, [(60, 1402), (60, 1180), (110, 1130), (200, 1130), (230, 1200), (300, 1210), (330, 1402)], m); [kemer(e, x, 1220, 1402, 34, D) for x in (130, 240)]; c, f, kc = _yer(p, t); M = karis(rgb("#cda884"), rgb(kc), .05); DD = karis(rgb(M), rgb("#000000"), .55); pg(f, [(430, YER + 8), (430, 1130), (500, 1070), (640, 1010), (760, 1064), (800, 1130), (870, 1150), (900, 1230), (1010, 1250), (1040, YER + 8)], M); [kemer(f, x, 1220, YER + 8, 50, DD) for x in (520, 650, 780)]; kemer(f, 645, 1080, 1160, 32, DD); kemer(f, 940, 1290, YER + 8, 40, DD); [ln(f, [(436, y), (1000, y)], karis(rgb(M), rgb("#000000"), .1), 3) for y in range(1180, 1240, 28)]; r = random.Random(t); [pg(f, [(x, YER + 8), (x + 6, YER - 18), (x + 34, YER - 20), (x + 42, YER + 8)], M) for x in (350, 390, 1070, 1120)]; [ln(f, [(x, YER + 6), (x + r.randint(-6, 6), YER - r.randint(8, 26))], "#b8902f", 4) for x in range(8, 420, 20)]; kisi(f, 200, YER + 8, 1.1, "#2f5f7a", "sac", "", None, 1); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_ishakpasa(p, t):
    """Tepede kubbeli, çizgili minareli taş saray, arkada karlı dağ."""
    b, e, k = _orta(p, t, 1290); pg(e, [(560, 1310), (860, 960), (960, 920), (1060, 960), (1240, 1130), (1240, 1310)], k); pg(e, [(770, 1064), (860, 960), (960, 920), (1060, 960), (1130, 1026), (1040, 1010), (980, 1060), (900, 1016), (840, 1076)], karis(rgb("#e4ebf0"), rgb(k), .1)); c, f, kc = _yer(p, t); ky = karis(rgb("#9a7a5a"), rgb(kc), .3); pg(f, [(0, YER + 8), (40, 1330), (160, 1290), (900, 1290), (1040, 1340), (1120, YER + 8)], ky); m = karis(rgb("#dcb884"), rgb(kc), .05); d = karis(rgb(m), rgb("#000000"), .14); D = karis(rgb(m), rgb("#000000"), .55); rc(f, 130, 1180, 900, 1296, m); rc(f, 130, 1172, 900, 1184, d); [kemer(f, x, 1210, 1262, 13, D) for x in list(range(330, 890, 48))]; rc(f, 150, 1120, 290, 1296, m); rc(f, 142, 1112, 298, 1126, d); kemer(f, 220, 1150, 1296, 42, D); rc(f, 560, 1090, 760, 1184, m); [kemer(f, x, 1110, 1160, 12, D) for x in (600, 660, 720)]; kubbe(f, 660, 1092, 86, "#c8a070"); ln(f, [(660, 1006), (660, 976)], "#e0b040", 6); rc(f, 470, 900, 512, 1184, m); [rc(f, 470, y, 512, y + 15, "#a85a3a") for y in range(920, 1170, 36)]; rc(f, 460, 896, 522, 910, d); rc(f, 478, 862, 504, 898, m); pg(f, [(472, 864), (491, 812), (510, 864)], "#8a6a4a"); kisi(f, 990, YER + 8, 1.0, "#25405f", "sac", "", None, -1); _kadin(f, 1070, YER + 8, .95, "#c8434a", "#22304a"); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 12)]
def s_zirve(p, t):
    """Tepesi buzlu büyük dağ ve ipe bağlı tırmanan 19. yüzyıl dağcıları."""
    b, e, k = _orta(p, t, 1310); pg(e, [(0, 1402), (420, 1010), (600, 860), (700, 840), (800, 880), (1000, 1070), (1240, 1290), (1240, 1402)], k); W = karis(rgb("#e8eef2"), rgb(k), .08); pg(e, [(400, 1030), (600, 860), (700, 840), (800, 880), (960, 1030), (880, 1010), (830, 1090), (760, 1030), (690, 1120), (610, 1040), (540, 1110), (480, 1030)], W); pg(e, [(900, 1402), (1080, 1170), (1240, 1300), (1240, 1402)], karis(rgb(k), rgb("#000000"), .1)); c, f = tuval(); kc = _k(p, 2); S = karis(rgb("#dfe8ee"), rgb(kc), .15); pg(f, [(0, H), (0, 1470), (300, 1410), (700, 1320), (980, 1230), (1240, 1190), (1240, H)], S); [ln(f, [(x, y), (x + 120, y - 26)], karis(rgb(S), rgb("#5a7a90"), .3), 5) for x, y in ((120, 1520), (420, 1450), (760, 1420), (900, 1520), (300, 1600), (700, 1580), (1000, 1380))]; P = [(300, 1412), (520, 1366), (740, 1312), (960, 1238)]; ln(f, [(x, y - 90) for x, y in P], "#c8a060", 5)
    for (x, y), cc in zip(P, ("#5a4a3a", "#3a4a5a", "#6a3a2a", "#3a4a3a")): kisi(f, x, y + 6, 1.05, cc, "kalpak", "", None, 1); ln(f, [(x + 44, y - 4), (x + 34, y - 130)], "#6b4024", 6)
    return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 5), Katman(bitir(c), 13)]
def s_nuhgemi(p, t):
    """Dağ başında duran büyük ahşap gemi, hayvanlar ve gökkuşağı."""
    b, e, k = _orta(p, t, 1290); C = ("#c8323a", "#e08a2a", "#e8c83a", "#5aa04a", "#3a7ac0", "#7a4aa8"); [ln(e, [(620 + (560 - 17 * i) * math.cos(a), 1330 - (470 - 17 * i) * math.sin(a)) for a in [math.pi * j / 40 for j in range(41)]], karis(rgb(cc), rgb(p[1]), .45), 17) for i, cc in enumerate(C)]; pg(e, [(0, 1402), (300, 1240), (940, 1240), (1240, 1402)], k); c, f, kc = _yer(p, t); w = "#8a5a30"; d = "#6b4422"; pg(f, [(230, 1180), (300, 1200), (900, 1200), (980, 1160), (930, 1330), (860, 1376), (360, 1376), (280, 1320)], w); [ln(f, [(250 + 12 * i, 1230 + 34 * i), (960 - 12 * i, 1230 + 34 * i)], d, 5) for i in range(4)]; rc(f, 400, 1100, 820, 1202, "#a8743a"); pg(f, [(376, 1104), (440, 1046), (780, 1046), (844, 1104)], d); [rc(f, x, 1130, x + 40, 1166, p[6]) for x in (430, 510, 670, 750)]; pg(f, [(580, 1376), (580, 1250), (650, 1250), (650, 1376)], "#2a1a14"); pg(f, [(580, 1376), (650, 1376), (780, YER + 8), (690, YER + 8)], "#a8743a")
    for X, z, s, cc in ((900, .8, 1, "#f1ece2"), (1010, .8, 1, "#f1ece2")): el(f, X, YER - 46 * z + 8, 46 * z, 27 * z, cc); [rc(f, X + u * z, YER - 30 * z + 8, X + (u + 8) * z, YER + 8, "#3a2a22") for u in (-30, -14, 14, 28)]; el(f, X + 50 * z, YER - 58 * z + 8, 16 * z, 13 * z, "#3a2a22")
    for X in (150, 270): el(f, X, YER - 74, 56, 40, "#7a7e88"); [rc(f, X + u, YER - 50, X + u + 17, YER + 8, "#7a7e88") for u in (-46, -20, 8, 30)]; el(f, X - 58, YER - 92, 29, 29, "#7a7e88"); ln(f, [(X - 80, YER - 88), (X - 94, YER - 50), (X - 86, YER - 20)], "#7a7e88", 13); el(f, X - 44, YER - 90, 17, 24, "#63676f"); el(f, X - 70, YER - 98, 3, 3, "#17141c")
    pg(f, [(560, 960), (600, 940), (640, 956), (606, 972)], "#f6f3ea"); pg(f, [(590, 950), (606, 916), (622, 952)], "#f6f3ea"); ln(f, [(640, 956), (662, 966)], "#5a9a4a", 5); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_meteor(p, t):
    """Bozkırda derin yuvarlak çukura bakan ziyaretçiler, gökte iz."""
    b, e, k = _orta(p, t, 1290); pg(e, [(620, 1310), (860, 1030), (940, 1000), (1030, 1040), (1240, 1240), (1240, 1310)], k); pg(e, [(774, 1130), (860, 1030), (940, 1000), (1030, 1040), (1100, 1110), (1010, 1080), (940, 1120), (860, 1076)], karis(rgb("#e4ebf0"), rgb(k), .1)); pg(e, [(150, 860), (430, 1010), (440, 996)], karis(rgb("#ffd27a"), rgb(p[1]), .25)); el(e, 438, 1004, 15, 13, "#fff2c8"); c, f = tuval(); kc = _k(p, 2); m = karis(rgb("#a8824a"), rgb(kc), .3); rc(f, 0, 1300, AW, H, m); el(f, 620, 1430, 350, 88, karis(rgb(m), rgb("#fff0c8"), .25)); el(f, 620, 1436, 322, 76, karis(rgb(m), rgb("#000000"), .35)); el(f, 620, 1452, 290, 58, "#1a120e"); [ln(f, [(620 + 322 * math.cos(a), 1436 + 76 * math.sin(a)), (620 + 286 * math.cos(a), 1454 + 58 * math.sin(a))], karis(rgb(m), rgb("#000000"), .55), 4) for a in [i * math.pi / 13 for i in range(13, 27)]]; kisi(f, 180, 1420, 1.2, "#2f5f7a", "sac", "", None, 1); _kadin(f, 1080, 1420, 1.15, "#c8434a", "#22304a"); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 12)]
SEHIR8 = 1                                                                   # Şehirlerin hikâyeleri 64-72
def s_yuruyenkosk(p, t):
    """Ulu çınarın yanında, raylar üstünde kaydırılan iki katlı ahşap köşk."""
    b, e, k = _orta(p, t, 1290); su(e, 1300, rgb(karis(rgb("#2f86a8"), rgb(_u(p, 1, 0)), .35)), rgb(p[2]), t); c, f, kc = _yer(p, t); r = random.Random(t); X = 270; pg(f, [(X - 46, YER + 8), (X - 28, 1200), (X - 60, 1090), (X + 10, 1130), (X + 30, 1070), (X + 36, 1190), (X + 50, YER + 8)], "#6b4a34"); ln(f, [(X + 20, 1180), (X + 170, 1090), (X + 300, 1060)], "#6b4a34", 23); [el(f, x, y, z, z * .8, cc) for x, y, z, cc in ((150, 1040, 110, "#3f7a3a"), (270, 960, 130, "#4f8a4a"), (400, 1020, 110, "#3f7a3a"), (540, 1040, 82, "#4f8a4a"), (620, 1064, 50, "#5a9a4a"))]; [el(f, r.uniform(80, 620), r.uniform(920, 1080), 15, 11, "#6aaa5a") for _ in range(26)]
    [ln(f, [(520, y), (1230, y)], "#8a8a88", 7) for y in (YER - 2, YER + 22)]; [rc(f, x, YER - 6, x + 17, YER + 30, "#5a3a24") for x in range(530, 1230, 56)]; W = "#f4efe2"; D = "#8a6a4a"; rc(f, 700, 1140, 1040, 1370, W); rc(f, 684, 1364, 1056, 1386, D); pg(f, [(676, 1144), (740, 1080), (1000, 1080), (1064, 1144)], "#a3492d"); rc(f, 700, 1250, 1040, 1260, D); [(rc(f, x, y, x + 42, y + 56, D), rc(f, x + 4, y + 4, x + 38, y + 52, p[6])) for x in (722, 790, 908, 976) for y in (1172, 1280)]; rc(f, 846, 1282, 894, 1366, D); [(el(f, x, 1390, 13, 13, "#4a4a4e")) for x in (720, 800, 940, 1020)]; [ln(f, [(1076, y), (1120, y)], "#ffe7a0", 6) for y in (1180, 1240, 1300)]
    kisi(f, 480, YER + 8, 1.15, "#25282e", "sac", "", None, 1); [kisi(f, x, YER + 8, 1.05, cc, "sac", "", None, 1) for x, cc in ((610, "#5a6a72"), (665, "#8a5a34"))]; return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 12)]
def s_termal(p, t):
    """Orman içinde buharı tüten kaplıca havuzu ve kubbeli hamam."""
    b, e, k = _orta(p, t, 1260); r = random.Random(t); [pg(e, [(x - 30, 1402), (x, 1402 - h), (x + 30, 1402)], karis(rgb("#1f5a3a"), rgb(k), .35)) for x, h in ((q, r.randint(180, 320)) for q in range(0, 1250, 44))]; m = karis(rgb("#d9cbaa"), rgb(k), .15); rc(e, 380, 1220, 860, 1402, m); [kubbe(e, x, 1224, w, karis(rgb("#7a8a94"), rgb(k), .1)) for x, w in ((480, 72), (620, 104), (760, 72))]; [kemer(e, x, 1270, 1402, 33, p[6]) for x in (450, 620, 790)]; c, f, kc = _yer(p, t); el(f, 620, YER + 40, 470, 62, "#b8a684"); el(f, 620, YER + 38, 440, 50, "#5ab8c4"); [ln(f, [(x, y), (x + 54, y)], "#e4f6f8", 4) for x, y in ((r.uniform(260, 920), r.uniform(YER + 10, YER + 70)) for _ in range(18))]; [ln(f, [(x + 12 * math.sin(i * .9 + x), YER + 14 - 30 * i) for i in range(8)], "#e8ecec", 11) for x in (300, 430, 560, 700, 830, 950)]; [(el(f, x, YER + 26, 20, 23, "#e2bf9c"), pg(f, [(x - 21, YER + 24), (x - 18, YER + 2), (x + 18, YER + 2), (x + 21, YER + 24)], cc)) for x, cc in ((500, "#2a1a16"), (760, "#6b4a2c"))]; return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 12)]
def s_sera(p, t):
    """Cam serada renk renk çiçek yetiştirenler."""
    b, e, k = _orta(p, t, 1300); G = karis(rgb("#bfe0e4"), rgb(k), .55); pg(e, [(60, 1402), (60, 1110), (620, 940), (1180, 1110), (1180, 1402)], G); L = karis(rgb("#f1f6f6"), rgb(k), .25); [ln(e, [(x, 1402), (x, 1110 - (560 - abs(x - 620)) * .3036)], L, 6) for x in range(60, 1181, 140)]; ln(e, [(60, 1110), (620, 940), (1180, 1110)], L, 10); ln(e, [(60, 1110), (1180, 1110)], L, 5); c, f, kc = _yer(p, t); r = random.Random(t); _kadin(f, 330, YER - 10, 1.25, "#2f7f88", "#3a3a44"); kisi(f, 860, YER - 10, 1.25, "#5a6a72", "sac", "", None, -1)
    for j, (y, z) in enumerate(((1370, .7), (1420, .95), (1490, 1.25), (1580, 1.6))):
        for x in range(-10, 1260, int(46 * z)): xx = x + r.uniform(-8, 8); ln(f, [(xx, y + 44 * z), (xx, y)], "#4f9a4a", 5 * z); cc = ("#e0405a", "#f0c040", "#f1ece2", "#d86aa8")[(j + x // int(46 * z)) % 4]; [el(f, xx + 9 * z * math.cos(a), y + 9 * z * math.sin(a), 8 * z, 8 * z, cc) for a in (0, 1.26, 2.5, 3.77, 5.0)]; el(f, xx, y, 5 * z, 5 * z, "#f8e8a0")
    return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_dokumhane(p, t):
    """Osmanlı dökümhanesi: ocaktan kalıba akan demir, gülleler ve ustalar."""
    b, e, k = _oda(p, t); m = karis(rgb("#7a6a5a"), rgb(k), .4); rc(e, 0, 980, AW, 1402, m); [ln(e, [(0, y), (AW, y)], karis(rgb(m), rgb("#000000"), .14), 4) for y in range(1020, 1400, 52)]; pg(e, [(120, 1402), (150, 1090), (220, 1000), (260, 860), (340, 860), (380, 1000), (450, 1090), (480, 1402)], karis(rgb("#5a4a42"), rgb(k), .2)); c, f, kc = _yer(p, t); kemer(f, 300, 1220, YER + 8, 82, "#ff9a3c"); kemer(f, 300, 1262, YER + 8, 52, "#ffe08a"); pg(f, [(340, YER - 30), (640, YER - 12), (640, YER + 8), (320, YER + 8)], "#ffb040"); rc(f, 620, 1340, 800, YER + 8, "#5a4630"); el(f, 710, 1340, 88, 19, "#ff9a3c"); el(f, 710, 1340, 60, 11, "#ffe08a"); [(el(f, x, y, 28, 28, "#25282e"), el(f, x - 9, y - 9, 7, 7, "#6a707a")) for x, y in ((900, 1376), (958, 1376), (1016, 1376), (1074, 1376), (929, 1328), (987, 1328), (1045, 1328), (958, 1280), (1016, 1280), (987, 1232))]
    for x, z, s, rn in ((560, 1.35, -1, "#f1ece2"), (850, 1.2, -1, "#c98a2b"), (90, 1.2, 1, "#35a3b0")): kisi(f, x, YER + 8, z, "#5a3a2a" if x != 850 else "#2f4a5a", "sarik", "", rn, s)
    ln(f, [(530, 1230), (400, 1330)], "#9aa0a8", 9); r = random.Random(t); [el(f, r.uniform(330, 660), r.uniform(1240, 1390), 4, 4, "#ffe7a0") for _ in range(30)]; return [Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_longoz(p, t):
    """Kökleri suda duran orman, arasında kayık."""
    b, e, k = _orta(p, t, 1200); S = karis(rgb("#2f6a5a"), rgb(k), .25); rc(e, 0, 1250, AW, H, S); r = random.Random(t); [(ln(e, [(x, 1290), (x + r.randint(-10, 10), 960)], karis(rgb("#5a5248"), rgb(k), .35), r.randint(11, 19)), el(e, x, 950 + r.randint(-40, 40), 84, 74, karis(rgb(r.choice(("#2f6a34", "#3f7a3a", "#4f8a4a"))), rgb(k), .25))) for x in range(10, 1250, 78)]; c, f = tuval(); kc = _k(p, 2); rc(f, 0, 1380, AW, H, karis(rgb("#2f7a6a"), rgb(kc), .3))
    for x, w in ((110, 40), (330, 30), (930, 34), (1140, 44)): T = karis(rgb("#4a3a2c"), rgb(kc), .25); pg(f, [(x - w * 1.6, 1450), (x - w * .5, 1330), (x - w * .4, 820), (x + w * .4, 820), (x + w * .5, 1330), (x + w * 1.6, 1450)], T); el(f, x, 1452, w * 2, 11, karis(rgb("#bfe0d8"), rgb(kc), .45)); rc(f, x - w * .42, 1200, x + w * .3, 1330, "#4f7a3a")
    [el(f, x, 830 + r.randint(-30, 30), 120, 84, r.choice(("#2f6a34", "#3f7a3a", "#4f8a4a"))) for x in (40, 180, 330, 880, 1010, 1160)]; pg(f, [(490, 1470), (800, 1464), (760, 1510), (530, 1510)], "#8a5a34"); kisi(f, 590, 1478, .95, "#2f5f7a", "sac", "", None, 1); _kadin(f, 690, 1478, .92, "#c8434a", "#22304a"); pg(f, [(490, 1470), (800, 1464), (760, 1510), (530, 1510)], "#8a5a34"); [ln(f, [(x, y), (x + r.randint(40, 110), y)], "#9ad0c0", 3) for x, y in ((r.uniform(0, 1150), r.uniform(1400, 1640)) for _ in range(30))]; [el(f, x, y, 28, 9, "#6aaa5a") for x, y in ((410, 1540), (470, 1570), (860, 1550), (240, 1590), (980, 1600))]; return [Katman(bitir(_uzak(p, t, 1100)), 3), Katman(bitir(b), 5), Katman(bitir(c), 13)]
def s_uzumbag(p, t):
    """Bağda üzüm toplayanlar ve küpler."""
    b, e, k = _orta(p, t, 1290); c, f, kc = _yer(p, t); r = random.Random(t)
    for x in (100, 300, 860, 1080): rc(f, x - 5, 1190, x + 5, YER + 8, "#6b4a30"); [el(f, x + r.uniform(-84, 84), 1220 + r.uniform(-44, 60), 34, 28, r.choice(("#3f7a3a", "#4f8a4a", "#5a9a4a"))) for _ in range(16)]; [[el(f, x + u + dx, 1270 + dy, 9, 9, "#5a2a7a" if (x + u) % 3 else "#7a3a9a") for dx, dy in ((-10, 0), (0, 0), (10, 0), (-5, 14), (5, 14), (0, 28))] for u in (-60, -4, 52)]
    ln(f, [(0, 1200), (420, 1200)], "#8a7a62", 4); ln(f, [(740, 1200), (1240, 1200)], "#8a7a62", 4); _kadin(f, 450, YER + 8, 1.25, "#c8434a", "#3a3a44", "#e9dcc0"); kisi(f, 740, YER + 8, 1.25, "#5a6a72", "sac", "", None, -1); pg(f, [(530, 1330), (670, 1330), (650, YER + 8), (550, YER + 8)], "#a8743a"); [el(f, 545 + 19 * i, 1324 - 8 * (i % 2), 13, 13, ("#5a2a7a", "#7a3a9a")[i % 2]) for i in range(7)]; return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 5), Katman(bitir(c), 13)]
def s_tuzmagara(p, t):
    """Bembeyaz tuz galerisi, eski madenci ve yük eşeği."""
    b, e = tuval(); W = karis(rgb("#e4e2e6"), rgb(p[1]), .28); rc(e, 0, 0, AW, H, karis(rgb("#8a8894"), rgb(p[0]), .45)); kemer(e, 620, 860, 1402, 520, W); [ln(e, [(620 - 500 + 9 * i, 1402 - 60 * i), (620 + 500 - 9 * i, 1390 - 60 * i)], karis(rgb(W), rgb("#6a7090"), .2 + .05 * (i % 3)), 11) for i in range(8)]; kemer(e, 620, 1080, 1402, 170, karis(rgb("#4a4854"), rgb(p[0]), .3)); r = random.Random(t); [pg(e, [(x, y), (x + 7, y - 13), (x + 14, y), (x + 7, y + 13)], "#ffffff") for x, y in ((r.uniform(150, 1080), r.uniform(940, 1380)) for _ in range(40))]; c, f, kc = _yer(p, t); rc(f, 0, 1392, AW, H, karis(rgb("#cfccd4"), rgb(kc), .35)); K = "#6a625c"; X, Y = 800, YER + 10; el(f, X, Y - 116, 104, 47, K); [rc(f, X + u, Y - 90, X + u + 17, Y, K) for u in (-86, -56, 44, 70)]; pg(f, [(X - 70, Y - 140), (X - 130, Y - 214), (X - 104, Y - 226), (X - 40, Y - 146)], K); pg(f, [(X - 104, Y - 230), (X - 176, Y - 186), (X - 168, Y - 164), (X - 104, Y - 182)], K); [pg(f, [(X - 112 + u, Y - 222), (X - 116 + u, Y - 276), (X - 98 + u, Y - 226)], K) for u in (0, 17)]; el(f, X - 132, Y - 204, 4, 4, "#17141c"); [(rc(f, X + u, Y - 160, X + u + 70, Y - 86, "#f3f1f5"), rc(f, X + u, Y - 160, X + u + 70, Y - 148, "#b8b4c0")) for u in (-60, 22)]; _ada(f, 400, YER + 10, 1.75, "#a8743a"); ln(f, [(436, 1230), (500, 1160)], "#6b4024", 10); pg(f, [(478, 1140), (536, 1160), (516, 1186), (500, 1166)], "#8a8a84"); [pg(f, [(x, YER + 10), (x + 10, YER - 38), (x + 44, YER - 48), (x + 64, YER + 10)], "#fbfafc") for x in (190, 250, 530, 1030, 1090)]; return [Katman(bitir(b), 4), Katman(bitir(c), 12)]
def s_yilankadeh(p, t):
    """Müzede kadehe sarılı yılan kabartması."""
    b, e, k = _oda(p, t); rc(e, 0, 1000, AW, 1402, karis(rgb("#4a5a58"), rgb(k), .5)); pg(e, [(580, 1000), (660, 1000), (840, 1402), (400, 1402)], karis(rgb("#ffe7a0"), rgb(k), .76)); c, f, kc = _yer(p, t); rc(f, 490, 1330, 750, YER + 8, "#5a5a62"); S = "#e0d2b0"; d = "#a8946a"; X = 620; pg(f, [(X - 94, 1070), (X + 94, 1070), (X + 70, 1170), (X + 24, 1206), (X + 18, 1280), (X + 66, 1330), (X - 66, 1330), (X - 18, 1280), (X - 24, 1206), (X - 70, 1170)], S); el(f, X, 1070, 94, 17, d); ln(f, [(X + 60 * math.cos(i * .55) * (1 - .02 * i), 1310 - 15 * i) for i in range(17)], "#6a8a5a", 23); ln(f, [(X + 60 * math.cos(16 * .55) * .68, 1070), (X - 60, 1030), (X - 20, 1000), (X + 24, 1016)], "#6a8a5a", 23); el(f, X + 36, 1024, 26, 17, "#6a8a5a"); el(f, X + 42, 1018, 4, 4, "#17141c"); ln(f, [(X + 60, 1030), (X + 80, 1040)], "#c8323a", 4); kisi(f, 260, YER + 8, 1.2, "#2f5f7a", "sac", "", None, 1); _kadin(f, 370, YER + 8, 1.1, "#c98a2b", "#22304a"); _kadin(f, 960, YER + 8, 1.15, "#f1ece2", "#25405f"); return [Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_yaran(p, t):
    """Yaran odası: mumlar etrafında sıralanmış yöresel kıyafetli erkekler."""
    b, e, k = _oda(p, t); rc(e, 0, 1000, AW, 1402, karis(rgb("#8a5a3a"), rgb(k), .45)); [(rc(e, x, 1040, x + 120, 1160, "#5a3a24"), rc(e, x + 8, 1048, x + 112, 1152, p[6]), ln(e, [(x + 60, 1048), (x + 60, 1152)], "#5a3a24", 5)) for x in (140, 560, 980)]; rc(e, 0, 1330, AW, 1402, "#a3392d"); [pg(e, [(x, 1366), (x + 24, 1342), (x + 48, 1366), (x + 24, 1390)], "#f0c040") for x in range(6, AW, 72)]; c, f, kc = _yer(p, t)
    for i, x in enumerate((110, 230, 350, 890, 1010, 1130)): cc = ("#2f4a6a", "#7a2a2a", "#2f5a4a")[i % 3]; Y = 1372; pg(f, [(x - 48, Y), (x - 30, Y - 96), (x + 30, Y - 96), (x + 48, Y)], cc); rc(f, x - 32, Y - 44, x + 32, Y - 26, "#e0a02a"); el(f, x, Y - 122, 21, 24, "#d9ab84"); pg(f, [(x - 22, Y - 126), (x - 18, Y - 158), (x + 18, Y - 158), (x + 22, Y - 126)], "#a3262e"); ln(f, [(x - 22, Y - 130), (x + 22, Y - 130)], "#f1ece2", 8)
    rc(f, 560, 1330, 680, YER + 8, "#6b4024"); rc(f, 540, 1318, 700, 1334, "#a8743a"); [(rc(f, x - 5, 1250 - h, x + 5, 1320, "#f6f1e6"), el(f, x, 1230 - h, 28, 36, karis(rgb("#ffcf70"), rgb(p[1]), .6)), pg(f, [(x - 7, 1250 - h), (x, 1216 - h), (x + 7, 1250 - h)], "#ffc247")) for x, h in ((570, 0), (620, 24), (670, 0))]; return [Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_mermiatolye(p, t):
    """1920'ler: tezgâhta top mermisi işleyen işçiler."""
    b, e, k = _oda(p, t); rc(e, 0, 960, AW, 1402, karis(rgb("#5a6068"), rgb(k), .5)); [(rc(e, x, 1000, x + 130, 1130, "#2a3038"), [rc(e, x + 6 + 41 * i, 1006 + 41 * j, x + 42 + 41 * i, 1042 + 41 * j, p[6]) for i in range(3) for j in range(3)]) for x in (90, 380, 730, 1020)]; ln(e, [(0, 1170), (AW, 1170)], "#3a4048", 13); c, f, kc = _yer(p, t); B = "#d0a040"; ucu = lambda x, y, z: (rc(f, x - 15 * z, y - 74 * z, x + 15 * z, y, B), pg(f, [(x - 15 * z, y - 74 * z), (x - 11 * z, y - 104 * z), (x, y - 126 * z), (x + 11 * z, y - 104 * z), (x + 15 * z, y - 74 * z)], "#8a949c"), rc(f, x - 17 * z, y - 9 * z, x + 17 * z, y, "#a87a2a")); rc(f, 400, 1320, 860, 1346, "#6b4024"); [rc(f, x, 1346, x + 21, YER + 8, "#5a3a24") for x in (420, 820)]; [ucu(x, 1320, 1) for x in (460, 530, 600, 670, 740, 810)]; [ucu(x, YER + 8, 1.1) for x in (930, 980, 1030, 1080, 1130)]; [(kisi(f, x, YER + 8, 1.35, cc, "sac", "", None, s), el(f, x, YER + 8 - 262, 31, 13, "#4a4038")) for x, s, cc in ((330, 1, "#4a5a72"), (190, 1, "#6a5a4a"))]; ln(f, [(362, 1220), (440, 1260)], "#4a5a72", 17); return [Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_camsise(p, t):
    """Kazıda bulunan binlerce yıllık mavi cam şişe."""
    b, e, k = _orta(p, t, 1310); c, f, kc = _yer(p, t); T = karis(rgb("#9a7a50"), rgb(kc), .2); pg(f, [(0, YER + 8), (0, 1200), (260, 1200), (300, 1290), (940, 1290), (980, 1200), (1240, 1200), (1240, YER + 8)], T); [ln(f, [(0, y), (270, y)], karis(rgb(T), rgb("#000000"), .15), 5) for y in (1240, 1290, 1340)]; X = 620; el(f, X, 1160, 190, 210, karis(rgb("#ffe7a0"), rgb(p[1]), .72)); G = "#2f7ac0"; L = "#8ad0e8"; pg(f, [(X - 26, 1000), (X + 26, 1000), (X + 20, 1090), (X + 74, 1150), (X + 84, 1230), (X + 50, 1310), (X, 1330), (X - 50, 1310), (X - 84, 1230), (X - 74, 1150), (X - 20, 1090)], G); rc(f, X - 34, 990, X + 34, 1006, L); [ln(f, [(X - w + 2 * w * i / 8, y + (9 if i % 2 else -9)) for i in range(9)], L if j % 2 else "#f0c040", 8) for j, (y, w) in enumerate(((1160, 72), (1196, 80), (1232, 82), (1268, 70)))]; kisi(f, 330, 1296, 1.05, "#c9b48a", "sac", "", None, 1); pg(f, [(302, 1096), (360, 1096), (346, 1076), (316, 1076)], "#e4d3a4"); _kadin(f, 910, 1296, 1.05, "#2f7f88", "#6b5a44", pan=1); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 12)]
def s_cesmicihan(p, t):
    """Tepeden iki koylu yarımada kasabasına bakan padişah ve lalası."""
    b, e, k = _orta(p, t, 1180); su(e, 1180, rgb(karis(rgb("#2f86a8"), rgb(_u(p, 1, 0)), .25)), rgb(p[2]), t); G = karis(rgb("#4a7a4a"), rgb(k), .3); pg(e, [(400, 1330), (520, 1280), (640, 1270), (700, 1230), (860, 1170), (1020, 1180), (1130, 1240), (1000, 1290), (760, 1310), (640, 1340)], G); m = karis(rgb("#e4d6b4"), rgb(k), .15); [(rc(e, x, y - 32, x + 36, y, m), pg(e, [(x - 4, y - 31), (x + 18, y - 50), (x + 40, y - 31)], "#a3492d")) for x, y in ((690, 1262), (740, 1250), (790, 1238), (846, 1226), (900, 1218), (956, 1222), (1010, 1232), (820, 1276), (880, 1264), (940, 1260), (560, 1300), (610, 1296))]; rc(e, 1040, 1160, 1070, 1240, m); [rc(e, x, 1150, x + 8, 1164, m) for x in (1040, 1051, 1062)]; ln(e, [(700, 1300), (860, 1290), (1010, 1272), (1110, 1236)], m, 13); c, f = tuval(); kc = _k(p, 2); pg(f, [(0, H), (0, 1330), (240, 1340), (460, 1410), (620, 1520), (1240, 1600), (1240, H)], karis(rgb("#3a5a34"), rgb(kc), .4)); kisi(f, 200, 1350, 1.4, "#8a1a24", "sarik", "", "#f6f1e6", 1); ln(f, [(232, 1190), (316, 1150)], "#8a1a24", 21); kisi(f, 390, 1400, 1.25, "#2f4a5a", "sarik", "", "#35a3b0", 1); return [Katman(bitir(_uzak(p, t, 1080)), 3), Katman(bitir(b), 5), Katman(bitir(c), 13)]
def s_yolaniti(p, t):
    """Yol kenarındaki kayaya oyulmuş Roma anıtı: insan figürü ve kartal."""
    b, e, k = _orta(p, t, 1290); r = random.Random(t); [el(e, r.uniform(0, AW), r.uniform(1180, 1300), 62, 48, karis(rgb(r.choice(("#2f6a34", "#3f7a3a", "#4f8a4a"))), rgb(k), .3)) for _ in range(44)]; c, f, kc = _yer(p, t); m = karis(rgb("#b8b0a0"), rgb(kc), .1); d = karis(rgb(m), rgb("#000000"), .28); pg(f, [(230, YER + 8), (260, 1090), (370, 960), (620, 920), (900, 950), (1010, 1080), (1040, YER + 8)], m); rc(f, 320, 1090, 490, 1200, d); [ln(f, [(334, y), (476, y)], m, 5) for y in range(1112, 1190, 20)]; kemer(f, 620, 1020, 1330, 82, d); pg(f, [(590, 1330), (584, 1160), (600, 1130), (640, 1130), (656, 1160), (650, 1330)], m); [ln(f, [(600 + 13 * i, 1180), (597 + 14 * i, 1326)], d, 4) for i in range(4)]; rc(f, 780, 1190, 830, 1340, d); rc(f, 768, 1176, 842, 1194, d); X, Y = 805, 1130; pg(f, [(X - 21, Y + 46), (X - 17, Y - 10), (X, Y - 30), (X + 17, Y - 10), (X + 21, Y + 46)], d); [pg(f, [(X + s * 15, Y - 6), (X + s * 62, Y - 44), (X + s * 66, Y + 10), (X + s * 50, Y + 40), (X + s * 19, Y + 36)], d) for s in (-1, 1)]; el(f, X, Y - 38, 14, 14, d); pg(f, [(X + 9, Y - 44), (X + 28, Y - 34), (X + 9, Y - 28)], d); kisi(f, 160, YER + 8, 1.15, "#2f5f7a", "sac", "", None, 1); _kadin(f, 1110, YER + 8, 1.1, "#c8434a", "#22304a"); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_lavsutun(p, t):
    """Deniz kıyısında altıgen lav sütunları."""
    b, e, k = _orta(p, t, 1270); su(e, 1280, rgb(karis(rgb("#2f86a8"), rgb(_u(p, 1, 0)), .35)), rgb(p[2]), t); c, f, kc = _yer(p, t); r = random.Random(t)
    for i in range(22): x = -10 + 42 * i; h = max(16, 420 * math.exp(-((i - 6) / 8) ** 2) + r.randint(-26, 26)); m = karis(rgb("#7a7672"), rgb(kc), .12 + .1 * (i % 3)); rc(f, x, YER + 8 - h, x + 40, YER + 8, m); pg(f, [(x, YER + 8 - h), (x + 10, YER - 6 - h), (x + 30, YER - 6 - h), (x + 40, YER + 8 - h), (x + 30, YER + 21 - h), (x + 10, YER + 21 - h)], karis(rgb(m), rgb("#ffffff"), .2)); ln(f, [(x, YER + 8 - h), (x, YER + 8)], karis(rgb(m), rgb("#000000"), .4), 4); [ln(f, [(x, y), (x + 40, y + r.randint(-4, 4))], karis(rgb(m), rgb("#000000"), .2), 3) for y in range(int(YER - h + 60), YER, 74)]
    rc(f, 0, 1396, AW, H, karis(rgb("#c9b48e"), rgb(kc), .3)); kisi(f, 1000, YER + 14, 1.15, "#2f5f7a", "sac", "", None, -1); _kadin(f, 1090, YER + 14, 1.1, "#e0a02a", "#22304a"); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_telkirma(p, t):
    """Siyah tüle gümüş telle motif işleyen kadınlar."""
    b, e, k = _oda(p, t); rc(e, 0, 1000, AW, 1402, karis(rgb("#b89a7a"), rgb(k), .5)); [(rc(e, x, 1040, x + 110, 1180, "#6b4a30"), rc(e, x + 8, 1048, x + 102, 1172, p[6])) for x in (70, 1060)]; c, f, kc = _yer(p, t); rc(f, 360, 1090, 880, 1120, "#8a5a34"); pg(f, [(376, 1110), (864, 1110), (850, 1350), (390, 1350)], "#17171f"); r = random.Random(t); S = "#e4e8ee"
    for j in range(4):
        for i in range(7 - j % 2): x, y = 430 + 32 * (j % 2) + 64 * i, 1150 + 50 * j; [ln(f, [(x, y), (x + 21 * math.cos(a), y + 19 * math.sin(a))], S, 4) for a in [q * math.pi / 4 for q in range(8)]]; el(f, x, y, 5, 5, "#f0c040")
    [rc(f, x, 1110, x + 15, YER + 8, "#8a5a34") for x in (366, 860)]; _kadin(f, 250, YER + 8, 1.35, "#c8604a", "#3a3a44", "#efe3c6", (((-25, -164), (-36, -124), (-28, -92)), ((25, -164), (60, -150), (92, -156)))); _kadin(f, 990, YER + 8, 1.35, "#2f7f88", "#3a3a44", "#e9dcc0", (((-25, -164), (-60, -150), (-92, -140)), ((25, -164), (36, -124), (28, -92)))); return [Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_antiktiyatro(p, t):
    """Yamaca kurulu Roma tiyatrosu, oyuncular ve seyirci."""
    b, e, k = _orta(p, t, 1300); c, f, kc = _yer(p, t); m = karis(rgb("#e0d2b0"), rgb(kc), .08); r = random.Random(t)
    for j in range(8): w = 560 - 48 * j; y = 1010 + 46 * j; pg(f, [(620 - w, y), (620 - w + 60, y - 26), (620 + w - 60, y - 26), (620 + w, y), (620 + w - 30, y + 56), (620 - w + 30, y + 56)], karis(rgb(m), rgb("#000000"), .05 + .09 * (j % 2))); [(el(f, x, y - 14, 9, 11, "#d9ab84"), pg(f, [(x - 12, y + 18), (x - 9, y - 4), (x + 9, y - 4), (x + 12, y + 18)], r.choice(("#a3392d", "#f1ece2", "#2f7f88", "#c98a2b")))) for x in range(int(620 - w + 70), int(620 + w - 60), 44) if r.random() < .55 and abs(x - 620) > 24]
    pg(f, [(596, 990), (644, 990), (660, 1370), (580, 1370)], karis(rgb(m), rgb("#000000"), .24)); rc(f, 200, 1372, 1040, YER + 40, "#c9b48e"); _ada(f, 480, YER + 6, 1.4, "#a3392d"); _ada(f, 760, YER + 6, 1.4, "#f1ece2", s=-1); el(f, 480, YER - 172, 25, 29, "#f0d9a0"); [el(f, 480 + s * 9, YER - 178, 5, 5, "#2a1a16") for s in (-1, 1)]; ln(f, [(470, YER - 158), (480, YER - 152), (490, YER - 158)], "#2a1a16", 4); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 12)]
def s_medusabas(p, t):
    """Toprakta yarı gömülü yılan saçlı mermer baş ve kazı ekibi."""
    b, e, k = _orta(p, t, 1310); c, f, kc = _yer(p, t); T = karis(rgb("#8a6a44"), rgb(kc), .2); X, Y = 620, 1210; W = "#ece5d6"; G = "#b8ac96"; [ln(f, [(X + 74 * math.cos(a), Y + 78 * math.sin(a)), (X + 112 * math.cos(a + .22), Y + 114 * math.sin(a + .22)), (X + 140 * math.cos(a - .05), Y + 140 * math.sin(a - .05))], G, 23) or el(f, X + 146 * math.cos(a - .05), Y + 146 * math.sin(a - .05), 17, 14, G) for a in [math.pi * (1.0 + i / 8) for i in range(-1, 10)]]; el(f, X, Y, 92, 116, W); el(f, X, Y - 70, 88, 46, G); [(el(f, X + s * 34, Y - 10, 17, 11, "#fbf8f0"), el(f, X + s * 34, Y - 10, 7, 7, G), ln(f, [(X + s * 14, Y - 34), (X + s * 56, Y - 30)], G, 8)) for s in (-1, 1)]; pg(f, [(X - 8, Y - 16), (X + 8, Y - 16), (X + 17, Y + 32), (X - 17, Y + 32)], G); el(f, X, Y + 62, 28, 9, "#8a7a64"); pg(f, [(180, YER + 8), (300, 1330), (460, 1300), (620, 1316), (800, 1296), (960, 1340), (1080, YER + 8)], T); kisi(f, 250, YER + 8, 1.15, "#c9b48a", "sac", "", None, 1); pg(f, [(218, 1174), (282, 1174), (268, 1152), (232, 1152)], "#e4d3a4"); _kadin(f, 1000, YER + 8, 1.15, "#2f7f88", "#6b5a44", pan=1); ln(f, [(970, 1270), (890, 1290)], "#6b4024", 8); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_darphane(p, t):
    """Osmanlı darphanesinde gümüş akçe basan ustalar."""
    b, e, k = _oda(p, t); rc(e, 0, 1000, AW, 1402, karis(rgb("#7a6a5a"), rgb(k), .45)); [kemer(e, x, 1040, 1402, 100, karis(rgb("#3a2e28"), rgb(k), .3)) for x in (200, 620, 1040)]; c, f, kc = _yer(p, t); A = "#dfe4ea"; A2 = "#9aa4b0"; rc(f, 480, 1330, 760, YER + 8, "#6b4024"); rc(f, 580, 1286, 660, 1332, "#5a6068"); r = random.Random(t); kisi(f, 420, YER + 8, 1.4, "#5a3a2a", "sarik", "", "#f1ece2", 1); ln(f, [(454, 1220), (540, 1170), (590, 1200)], "#5a3a2a", 21); ln(f, [(590, 1204), (612, 1262)], "#6b4024", 8); rc(f, 590, 1186, 650, 1218, "#8a949c")
    for x0, n in ((800, 7), (930, 9), (1060, 6)): [(el(f, x0 + (i % 2) * 3, YER + 2 - 13 * i, 46, 12, A2), el(f, x0 + (i % 2) * 3, YER - 2 - 13 * i, 46, 12, A)) for i in range(n)]
    [(el(f, x, y, 17, 6, A2), el(f, x, y - 3, 17, 6, A)) for x, y in ((r.uniform(660, 750), r.uniform(1312, 1328)) for _ in range(7))]; el(f, 230, 1210, 96, 96, A2); el(f, 230, 1210, 88, 88, A); el(f, 230, 1210, 70, 70, A2); el(f, 230, 1210, 64, 64, A); [ln(f, [(200, 1190 + 21 * i), (260, 1186 + 21 * i)], A2, 6) for i in range(3)]; kisi(f, 1000, YER - 4, 1.15, "#2f4a5a", "sarik", "", "#35a3b0", -1); return [Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_bronzbas(p, t):
    """Tarlada toprağı kazan köylünün bulduğu bronz kadın başı."""
    b, e, k = _orta(p, t, 1300); c, f, kc = _yer(p, t); r = random.Random(t); [ln(f, [(x, YER + 6), (x + r.randint(-6, 6), YER - r.randint(8, 24))], "#b8902f", 4) for x in range(8, AW, 22)]; X, Y = 700, 1180; el(f, X, Y + 20, 210, 210, karis(rgb("#ffe7a0"), rgb(p[1]), .74)); B = "#5a8a72"; D = "#3a5f50"; el(f, X, Y - 40, 118, 104, D); [el(f, X + 104 * math.cos(a), Y - 36 + 92 * math.sin(a), 30, 26, D) for a in [math.pi * (1 + i / 8) for i in range(9)]]; el(f, X, Y + 10, 84, 108, B); pg(f, [(X - 44, Y + 90), (X + 44, Y + 90), (X + 58, Y + 170), (X - 58, Y + 170)], B); pg(f, [(X - 86, Y - 20), (X - 60, Y - 70), (X, Y - 84), (X + 60, Y - 70), (X + 86, Y - 20), (X + 40, Y - 52), (X, Y - 60), (X - 40, Y - 52)], D); [(el(f, X + s * 32, Y, 15, 9, D), ln(f, [(X + s * 14, Y - 22), (X + s * 54, Y - 20)], D, 7)) for s in (-1, 1)]; pg(f, [(X - 7, Y - 8), (X + 7, Y - 8), (X + 14, Y + 36), (X - 14, Y + 36)], D); el(f, X, Y + 60, 21, 7, D); pg(f, [(520, YER + 8), (580, 1346), (700, 1330), (830, 1346), (890, YER + 8)], karis(rgb("#7a5a38"), rgb(kc), .15)); kisi(f, 330, YER + 8, 1.35, "#6a4a3a", "kepi", "", "#a3262e", 1); ln(f, [(364, 1240), (470, 1380)], "#6b4024", 9); pg(f, [(456, 1360), (500, 1380), (480, 1400), (450, 1388)], "#8a949c"); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_pestil(p, t):
    """İpte kuruyan pestil ve cevizli köme."""
    b, e, k = _orta(p, t, 1290); m = karis(rgb("#cdb48a"), rgb(k), .3); rc(e, 60, 1130, 420, 1402, m); pg(e, [(36, 1136), (240, 1050), (444, 1136)], karis(rgb("#8a4a34"), rgb(k), .2)); [(rc(e, x, 1190, x + 52, 1260, "#5a3a24"), rc(e, x + 5, 1195, x + 47, 1255, p[6])) for x in (110, 310)]; rc(e, 206, 1270, 276, 1402, "#5a3a24"); c, f, kc = _yer(p, t); [rc(f, x, 1100, x + 13, YER + 8, "#6b4a30") for x in (470, 1130)]; ln(f, [(476, 1120), (1136, 1120)], "#d8c8a8", 5); [(pg(f, [(x, 1120), (x + 84, 1120), (x + 80, 1290), (x + 4, 1296)], "#b8622a"), pg(f, [(x + 8, 1126), (x + 28, 1126), (x + 26, 1284), (x + 11, 1286)], "#d88a4a")) for x in (500, 600, 700)]; [[el(f, x, 1140 + 23 * i, 13, 14, "#7a3a1a") for i in range(8)] for x in (820, 870, 920, 970, 1020, 1070)]; _kadin(f, 390, YER + 8, 1.25, "#c8434a", "#3a3a44", "#e9dcc0", (((-25, -164), (-36, -124), (-28, -92)), ((25, -164), (60, -190), (88, -214)))); rc(f, 620, 1350, 860, 1366, "#8a5a34"); [rc(f, x, 1366, x + 13, YER + 8, "#6b4024") for x in (640, 828)]; [el(f, 660 + 26 * i, 1340, 14, 13, "#a8743a") for i in range(7)]; kisi(f, 930, YER + 8, 1.2, "#5a6a72", "sac", "", None, -1); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_cinikale(p, t):
    """Nehir kıyısında tepeyi saran, turkuaz ve mor çinilerle süslü kale."""
    b, e, k = _orta(p, t, 1290); ky = karis(rgb("#8a7a62"), rgb(k), .25); pg(e, [(80, 1402), (240, 1210), (420, 1130), (900, 1110), (1060, 1200), (1180, 1402)], ky); m = karis(rgb("#d2ba8c"), rgb(k), .08); C = ("#2fa3a8", "#7a4aa8", "#3f9a6a"); rc(e, 250, 1060, 1010, 1190, m); [rc(e, x, 1042, x + 26, 1064, m) for x in range(250, 1000, 48)]
    for x in (230, 430, 630, 830, 990): rc(e, x, 990, x + 84, 1210, m); [rc(e, x + u, 972, x + u + 19, 994, m) for u in (0, 32, 65)]; [pg(e, [(x + 14 + 28 * i, 1040), (x + 28 + 28 * i, 1022), (x + 42 + 28 * i, 1040), (x + 28 + 28 * i, 1058)], C[i % 3]) for i in range(2)]
    [pg(e, [(x, 1110), (x + 13, 1094), (x + 26, 1110), (x + 13, 1126)], C[(x // 30) % 3]) for x in range(324, 980, 30)]; kemer(e, 672, 1130, 1210, 21, "#3a2a1c"); c, f = tuval(); kc = _k(p, 2); rc(f, 0, 1386, AW, H, karis(rgb("#3f8a9a"), rgb(kc), .25)); r = random.Random(t); [(rc(f, x, 1310, x + 74, 1390, "#e0d2b4"), pg(f, [(x - 8, 1314), (x + 37, 1282), (x + 82, 1314)], "#a3492d"), rc(f, x + 14, 1332, x + 32, 1356, p[6]), rc(f, x + 42, 1332, x + 60, 1356, p[6])) for x in range(20, 1200, 100)]; [ln(f, [(x, y), (x + r.randint(40, 100), y)], "#c9ecf0", 4) for x, y in ((r.uniform(0, 1150), r.uniform(1410, 1640)) for _ in range(28))]; return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_dagmuze(p, t):
    """Issız tepede dalga biçimli çağdaş müze."""
    b, e, k = _orta(p, t, 1270); [pg(e, [(x - 300, 1300), (x, y), (x + 300, 1300)], k) for x, y in ((220, 1030), (740, 980), (1120, 1040))]; c, f = tuval(); kc = _k(p, 2); pg(f, [(0, H), (0, 1400), (260, 1330), (620, 1290), (980, 1320), (1240, 1390), (1240, H)], karis(rgb("#8a7a4a"), rgb(kc), .35)); W = "#f1ede4"; pg(f, [(300, 1330), (300, 1230), (380, 1180), (500, 1160), (620, 1190), (740, 1230), (860, 1210), (960, 1150), (960, 1330)], W); ln(f, [(292, 1232), (380, 1180), (500, 1160), (620, 1190), (740, 1230), (860, 1210), (966, 1146)], "#6a707a", 15); [rc(f, x, 1250, x + 48, 1320, "#3a5a6a") or rc(f, x + 4, 1254, x + 44, 1316, p[6]) for x in range(330, 940, 66)]; kisi(f, 200, 1420, 1.1, "#2f5f7a", "sac", "", None, 1); _kadin(f, 1050, 1420, 1.05, "#c8434a", "#22304a"); _spor(f, 1130, 1424, .75, "#e0a02a", "#22304a", (((-22, -166), (-34, -130), (-30, -100)), ((22, -166), (34, -130), (30, -100))), (((-12, -64), (-13, -34), (-13, -6)), ((12, -64), (13, -34), (13, -6)))); return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_golgedag(p, t):
    """Akşam güneşinde yamaca düşen gölgeyi izleyen kalabalık."""
    b, e, k = _orta(p, t, 1310); G = karis(rgb("#8a9a5a"), rgb(k), .25); D = karis(rgb("#2f3a2a"), rgb(k), .3); pg(e, [(0, 1402), (120, 1130), (380, 950), (640, 900), (900, 960), (1140, 1120), (1240, 1402)], G); pg(e, [(300, 1402), (360, 1230), (470, 1150), (560, 1060), (660, 1030), (760, 1080), (800, 1160), (900, 1240), (960, 1402)], D); c, f, kc = _yer(p, t); r = random.Random(t)
    for i, x in enumerate(range(70, 1200, 96)): z = .72 + .1 * (i % 3); (kisi(f, x, YER + 8, z, ("#2f5f7a", "#5a6a72", "#8a5a34")[i % 3], "sac", "", None, 1) if i % 2 else _kadin(f, x, YER + 8, z, ("#c8434a", "#e0a02a", "#2f7f88")[i % 3], "#22304a")); i % 4 == 1 and ln(f, [(x + 16, 1290), (x + 46, 1246)], ("#2f5f7a", "#5a6a72", "#8a5a34")[i % 3], 14)
    [bayrak(f, x, 1064, 66, 0) or ln(f, [(x, YER), (x, 1064)], "#e4dfd4", 5) for x in (116, 1074)]; return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 6), Katman(bitir(c), 13)]
def s_buzgol(p, t):
    """Donmuş gölde atlı kızak ve buzdaki delikten ağ çeken balıkçı."""
    b, e, k = _orta(p, t, 1260); [(pg(e, [(x - 300, 1290), (x, y), (x + 300, 1290)], k), pg(e, [(x - 150, 1290 - (1290 - y) / 2), (x, y), (x + 150, 1290 - (1290 - y) / 2), (x + 60, 1290 - (1290 - y) * .42), (x - 40, 1290 - (1290 - y) * .52)], karis(rgb("#e4ebf0"), rgb(k), .1))) for x, y in ((200, 1050), (700, 1010), (1130, 1060))]; c, f = tuval(); kc = _k(p, 2); I = karis(rgb("#dcecf4"), rgb(kc), .12); rc(f, 0, 1284, AW, H, I); r = random.Random(t); [ln(f, [(x, y), (x + r.randint(-70, 70), y + r.randint(20, 60)), (x + r.randint(-120, 120), y + r.randint(60, 100))], karis(rgb(I), rgb("#4a90b0"), .3), 4) for x, y in ((r.uniform(0, AW), r.uniform(1300, 1580)) for _ in range(14))]; X, Y, z = 700, 1420, 1.15; K = "#6b3f24"; q = lambda *a: [(X + z * u, Y + z * v) for u, v in a]; el(f, *q((0, -112))[0], 80 * z, 36 * z, K); [ln(f, q(*a), K, 15 * z) for a in (((-60, -96), (-74, -46), (-66, 0)), ((-44, -92), (-40, -46), (-52, 0)), ((52, -96), (70, -48), (60, 0)), ((64, -98), (92, -60), (88, -20)))]; pg(f, q((44, -138), (84, -204), (112, -196), (82, -94)), K); pg(f, q((80, -210), (112, -216), (148, -176), (134, -164), (102, -174)), K); pg(f, q((90, -212), (94, -234), (106, -214)), K); ln(f, q((-78, -118), (-108, -90), (-108, -44)), "#2a1a14", 13 * z); ln(f, q((54, -130), (30, -96)), "#e0a02a", 8)
    pg(f, [(330, 1350), (560, 1350), (550, 1396), (350, 1396)], "#c8323a"); pg(f, [(330, 1350), (320, 1300), (346, 1300), (370, 1350)], "#c8323a"); ln(f, [(310, 1420), (580, 1420), (610, 1396)], "#6b4024", 9); [ln(f, [(x, 1396), (x, 1420)], "#6b4024", 8) for x in (370, 530)]; ln(f, [(556, 1364), (640, 1320)], "#6b4024", 6); kisi(f, 400, 1356, .85, "#2f4a6a", "kalpak", "", None, 1); _kadin(f, 480, 1356, .82, "#e0a02a", "#22304a"); el(f, 1010, 1500, 66, 21, "#17405a"); kisi(f, 1110, 1504, 1.2, "#5a4a3a", "kalpak", "", None, -1); ln(f, [(1076, 1380), (1020, 1430), (1010, 1498)], "#c9b48e", 6); [(el(f, x, y, 21, 8, "#8aa4b4"), pg(f, [(x - 18, y), (x - 32, y - 9), (x - 32, y + 9)], "#8aa4b4")) for x, y in ((900, 1520), (860, 1544), (930, 1552))]; return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_ormebebek(p, t):
    """Tezgâhta yöresel giysili bez bebekler ve ustası."""
    b, e, k = _oda(p, t); rc(e, 0, 1000, AW, 1402, karis(rgb("#9a7a5a"), rgb(k), .5)); c, f, kc = _yer(p, t); rc(f, 60, 1220, 780, 1240, "#6b4024"); rc(f, 60, 1380, 780, YER + 8, "#6b4024"); [rc(f, x, 1220, x + 15, YER + 8, "#5a3a22") for x in (60, 765)]
    for j, y in enumerate((1220, 1380)):
        for i, x in enumerate(range(130, 760, 118)): z = .72 if j == 0 else .8; C = ("#c8323a", "#2f7f88", "#e0a02a", "#7a3a8a", "#3f8a4a", "#d8603a")[(i + 2 * j) % 6]; q = lambda *a: [(x + z * u, y + z * v) for u, v in a]; pg(f, q((-20, -90), (20, -90), (56, 0), (-56, 0)), C); pg(f, q((-15, -70), (15, -70), (25, -6), (-25, -6)), "#f1ece2"); [el(f, *q((u, -34))[0], 5, 5, "#c8323a") for u in (-12, 0, 12)]; pg(f, q((-24, -126), (24, -126), (18, -84), (-18, -84)), ("#7a2a2a", "#25405f")[(i + j) % 2]); el(f, *q((0, -146))[0], 21 * z, 23 * z, "#efc8a4"); pg(f, q((-24, -146), (-24, -172), (24, -172), (24, -146), (0, -158)), "#f1ece2"); ln(f, q((-22, -170), (22, -170)), "#f0c040", 8 * z); [el(f, *q((u, -146))[0], 2.6, 2.6, "#17141c") for u in (-7, 7)]
    _kadin(f, 960, YER + 8, 1.5, "#2f7f88", "#3a3a44", "#e9dcc0", (((-25, -164), (-56, -140), (-84, -146)), ((25, -164), (36, -124), (28, -92)))); X, Y = 836, 1180; pg(f, [(X - 13, Y - 44), (X + 13, Y - 44), (X + 32, Y + 14), (X - 32, Y + 14)], "#c8323a"); el(f, X, Y - 58, 14, 15, "#efc8a4"); rc(f, X - 16, Y - 78, X + 16, Y - 64, "#f1ece2"); return [Katman(bitir(b), 5), Katman(bitir(c), 12)]
def s_arikovan(p, t):
    """Çiçekli yaylada renkli kovanlar ve arıcı."""
    b, e, k = _orta(p, t, 1280); [(pg(e, [(x - 280, 1310), (x, y), (x + 280, 1310)], k), pg(e, [(x - 84, y + 82), (x, y), (x + 84, y + 82), (x + 30, y + 66), (x - 24, y + 92)], karis(rgb("#e4ebf0"), rgb(k), .1))) for x, y in ((240, 1020), (820, 980))]; c, f = tuval(); kc = _k(p, 2); rc(f, 0, 1330, AW, H, karis(rgb("#5a8a3f"), rgb(kc), .25)); r = random.Random(t); [(el(f, x, y, 8, 8, r.choice(("#f0c040", "#e86a8a", "#f1ece2", "#9a6ad8"))), el(f, x, y, 3, 3, "#f8e8a0")) for x, y in ((r.uniform(0, AW), r.uniform(1350, 1640)) for _ in range(120))]; [(rc(f, x, 1310, x + 108, 1410, cc), rc(f, x - 8, 1294, x + 116, 1314, "#e4dfd4"), rc(f, x + 30, 1384, x + 78, 1396, "#17141c"), ln(f, [(x, 1360), (x + 108, 1360)], karis(rgb(cc), rgb("#000000"), .2), 4), rc(f, x + 8, 1410, x + 22, 1428, "#6b4024"), rc(f, x + 86, 1410, x + 100, 1428, "#6b4024")) for x, cc in ((90, "#e0a02a"), (240, "#2f86b0"), (390, "#e4e0d4"), (860, "#5aa04a"), (1020, "#e0a02a"))]; [(el(f, x, y, 10, 7, "#f0b030"), ln(f, [(x, y - 7), (x, y + 7)], "#17141c", 4), el(f, x - 3, y - 9, 7, 5, "#e8f0f4")) for x, y in ((r.uniform(120, 1120), r.uniform(1130, 1280)) for _ in range(20))]; X = 660; kisi(f, X, 1430, 1.45, "#f1ede2", "sac", "", None, -1); el(f, X, 1430 - 270, 54, 12, "#e4d3a4"); el(f, X, 1430 - 284, 30, 17, "#e4d3a4"); rc(f, X - 38, 1430 - 268, X + 38, 1430 - 210, "#b8b8ae"); rc(f, 560, 1180, 640, 1290, "#a8743a"); rc(f, 568, 1190, 632, 1282, "#f0b030"); [el(f, 578 + 15 * (i % 4), 1202 + 17 * (i // 4), 5, 5, "#c8801a") for i in range(18)]; return [Katman(bitir(_uzak(p, t)), 3), Katman(bitir(b), 5), Katman(bitir(c), 13)]
SAHNE = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
GUNESSIZ = {"dokumhane", "tuzmagara", "yilankadeh", "yaran", "mermiatolye", "telkirma", "darphane", "ormebebek", "tassukanal", "bakirci", "komurocak", "ascilar", "yuksekfirin", "testikebap", "yildizkuyu", "maden", "ilkhekim", "denizati", "devbas", "boyalicomlek", "kagitfab", "kanalplani", "sfenks", "leblebi", "imbik", "halitezgah", "yediuyur", "sahmeran", "caybardak", "surgunkonak", "hutbe", "lidyapara", "yazma", "magara", "oltutasi", "otofabrika", "luletasi", "batik", "duvarkirik", "kilicvitrin", "civisizcami", "cini", "fincan", "altinvitrin", "urfaadami", "ipek", "golgeoyunu", "kongre", "kiltablet", "catalev", "telkari", "mozaikmuze", "kimyager", "durusma", "lokanta", "civitablet", "konakyazar", "kizatolye", "afife", "bossahne", "opera", "kadinogrenci", "kaplumbaga", "lahit", "karanlikoda", "plak", "tuvalci", "tuvalfes", "savasatolye", "rahle", "radyo", "konser", "imzamasa", "kadindoktor", "salongures", "halterbos", "fasil", "hamam", "okuyankiz", "meclis1920", "bariscadiri", "matbaasarik", "neyzen", "koguslamba", "cezaevi", "saatci", "tablo", "otelpencere", "haremoda", "hucre", "matbaasac", "yazarkadin", "dunyaharita", "sahaf", "yazar", "yazarsac", "yazarkalpak", "yazarsarik", "tiyatro", "matbaa", "mecnun", "palto", "semazen", "cilehane", "ruya", "deri", "tohum", "tahta", "tahtaturkce", "hangar", "mikroskop", "klinik", "dna", "kitaplik", "molekul", "gorelilik", "makine", "muze", "alim", "kutuphane", "kanunsaz", "ay", "kuyruklu", "mekaniksaat", "sekstant", "gokkusagi", "kilic", "gulam", "marangoz", "geometri", "harita", "tablet", "harfler", "sandik", "kagni", "rasat", "agac", "kitap", "yalniz", "inebolu", "kisla", "ziyafet", "zindan", "sifahane", "filsaat", "atolye", "otomat", "divan", "ferman", "ahsapcami", "karlik", "gecis", "tackapi", "yildirim", "bostaht", "patrik", "ressam", "mektup"}
