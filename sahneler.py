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
SAHNE = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
GUNESSIZ = {"harita", "tablet", "harfler", "sandik", "kagni", "rasat", "agac", "kitap", "yalniz", "inebolu", "kisla", "ziyafet"}
