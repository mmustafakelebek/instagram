"""Kullanım: python video.py BOLUM_ID [--kare 1.5,6]   → cikti/BOLUM_ID.mp4"""
import json, math, os, subprocess, sys, zlib
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
import ses, sahneler as sh
from altyazi import Altyazi
W, H, FPS = 1080, 1920, 30
KREM = (250, 240, 218); BASLIK = "fontlar/Anton-Regular.ttf"
SOL, GEN, UST, ALT = 84, 900, 300, 1010      # Instagram düğmelerinin dışında kalan alan
def buyuk(s): return s.replace("i", "İ").replace("ı", "I").upper()
def etiket_font(b):
    f = ImageFont.truetype("fontlar/Bitter.ttf", b); f.set_variation_by_axes([800]); return f
def sozcuk(w, f, renk):
    x0, y0, x1, y1 = f.getbbox(w); p = 14
    asc, desc = f.getmetrics(); im = Image.new("RGBA", (int(x1) + 2*p, asc + desc + 2*p), (0,)*4); d = ImageDraw.Draw(im)
    d.text((p + 5, p + 7), w, font=f, fill=(0, 0, 0, 120)); d.text((p, p), w, font=f, fill=renk + (255,)); return np.asarray(im), p
def dizgi(metin, vurgu, ust, alt, en_buyuk=168):
    """*yıldız* arası vurgulanır; metin alana sığana dek küçülür."""
    ks, ac = [], False
    for w in metin.split():
        v = ac or w.startswith("*")
        if w.startswith("*"): ac = True
        if w.rstrip(".,!?:;").endswith("*"): ac = False
        ks.append((buyuk(w.replace("*", "")), v))
    for b in range(en_buyuk, 50, -4):
        f = ImageFont.truetype(BASLIK, b); bos = f.getlength(" ") * 1.15; sat = [[]]; x = 0
        for w, v in ks:
            u = f.getlength(w)
            if x and x + u > GEN: sat.append([]); x = 0
            sat[-1].append((w, v, x)); x += u + bos
        ara = b * 1.24
        if len(sat) * ara <= alt - ust and all(f.getlength(w) <= GEN for w, _ in ks): break
    cik = []
    for i, s in enumerate(sat):
        for w, v, x in s:
            im, p = sozcuk(w, f, vurgu if v else KREM); asc, _ = f.getmetrics()
            cik.append((im, int(SOL + x - p), int(ust + i * ara - (asc - b * 1.0) - p)))
    return cik, ust + len(sat) * ara
def bas(k, im, x, y, a=1.):
    h, w = im.shape[:2]; x, y = int(round(x)), int(round(y)); x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x+w, W), min(y+h, H)
    if a <= 0 or x1 <= x0 or y1 <= y0: return
    im = im[y0-y:y1-y, x0-x:x1-x]; r = k[y0:y1, x0:x1]; al = im[..., 3:].astype(np.float32) * (a / 255)
    r[:] = (r * (1 - al) + im[..., :3] * al).astype(np.uint8)
def yumusak(t): t = min(1, max(0, t)); return 1 - (1 - t) ** 3
class Sahne:
    def __init__(s, v, sure, tohum):
        s.v, s.sure = v, sure; s.p = sh.PALET[v.get("palet", "gece")]; s.vurgu = sh.rgb(s.p[6]); ad = v["sahne"]
        s.gok = sh.gok(s.p, tohum, ad not in sh.GUNESSIZ); s.kat = sh.SAHNE[ad](s.p, tohum); y = UST
        s.et = sozcuk(buyuk(v["ust"]), etiket_font(44), KREM)[0] if v.get("ust") else None
        s.sayi = v.get("sayi")
        if s.sayi is not None:
            s.nf = ImageFont.truetype(BASLIK, 400)
            while s.nf.getlength(s.yaz(s.sayi)) > GEN: s.nf = ImageFont.truetype(BASLIK, s.nf.size - 10)
            y += 490 * s.nf.size / 400
        s.soz, _ = dizgi(v["yazi"], s.vurgu, y, ALT, 116 if s.sayi is not None else 168)
        s.yagis = v.get("palet") == "kar"; r = np.random.default_rng(tohum); s.toz = np.c_[r.uniform(0, W, 46), r.uniform(0, H, 46), r.uniform(12, 60, 46), r.uniform(1.5, 4.5, 46), r.uniform(0, 6, 46)]
        if s.yagis: s.toz = np.c_[r.uniform(0, W, 230), r.uniform(0, H, 230), r.uniform(90, 260, 230), r.uniform(1.5, 6, 230), r.uniform(0, 6, 230)]
    def yaz(s, n): return (str(int(n)) if s.v.get("yil") else f"{int(n):,}".replace(",", ".")) + s.v.get("ek", "")
    def kare(s, t, ilk=False):
        z = 1.0 + .05 * (1 - yumusak(t / .5)) + .012 * t / s.sure
        k = s.gok[:, sh.P:sh.P+W].copy()
        for a in s.kat:
            dx = float(np.clip(a.hiz * (t - s.sure / 2), -sh.P + 1, sh.P - 1)); dy = a.sal * math.sin(t * 1.9 + a.hiz)
            M = np.float32([[1, 0, dx - sh.P], [0, 1, dy]]); hh = a.y1 - a.y0
            re = cv2.warpAffine(a.renk, M, (W, hh), borderMode=cv2.BORDER_REPLICATE if a.y1 >= H else cv2.BORDER_CONSTANT)
            te = cv2.warpAffine(a.ters, M, (W, hh), borderMode=cv2.BORDER_REPLICATE if a.y1 >= H else cv2.BORDER_CONSTANT, borderValue=(255,)*3)
            r = k[a.y0:a.y1]; r[:] = cv2.add(cv2.multiply(r, te, scale=1/255), re)
        for x, y, h, b, q in s.toz:
            yy = (y - h * t) % H; xx = (x + 26 * math.sin(t * .8 + q) - (h * .45 * t if s.yagis else 0)) % W
            cv2.circle(k, (int(xx * 8), int(yy * 8)), int(b * 8), (238, 244, 250) if s.yagis else s.vurgu, -1, cv2.LINE_AA, 3)
        if z > 1.0005: k = cv2.warpAffine(k, np.float32([[z, 0, W/2*(1-z)], [0, z, 1400*(1-z)]]), (W, H))
        if s.et is not None:
            a = 1 if ilk else yumusak(t / .3); bas(k, s.et, SOL - 14, UST - 122, a); cv2.rectangle(k, (SOL, UST - 38), (SOL + int(120 * a), UST - 31), s.vurgu, -1)
        if s.sayi is not None:
            bs = s.v.get("bas", 0); im, p = sozcuk(s.yaz(bs + (s.sayi - bs) * yumusak(t / 1.0)), s.nf, s.vurgu); bas(k, im, SOL - p, UST - p - .12 * s.nf.size)
        n = len(s.soz); adim = min(.2, (s.sure * .5) / max(1, n)); b0 = .45 if s.sayi is not None else .02
        for i, (im, x, y) in enumerate(s.soz):
            u = (t - b0 - i * adim) / .22
            if ilk and i < 3: u = max(u, 1)
            if u > 0: bas(k, im, x, y + 46 * (1 - yumusak(u)), min(1, u * 1.6))
        if t < .1 and not ilk: k = cv2.addWeighted(k, 1, np.full_like(k, 255), .32 * (1 - t / .1), 0)
        return k
def sure_hesapla(v, okuma):
    n = len(v["yazi"].split()); s = max(2.5, 1.15 + .34 * n + (.7 if "sayi" in v else 0))
    return max(s, len(okuma) / ses.SR + .45) if okuma is not None else s
def hazirla(b):
    os.makedirs("cikti", exist_ok=True); ok = []
    for i, v in enumerate(b["sahneler"]):
        m = v.get("ses") or ((v["yaz_ses"] if "yaz_ses" in v else (str(v["sayi"]) + v.get("ek", "") + " " if "sayi" in v else "")) + v["yazi"].replace("*", ""))
        ok.append(ses.seslendir(m, f"cikti/_ses{i}.wav"))
    su = [round(sure_hesapla(v, o) * FPS) / FPS for v, o in zip(b["sahneler"], ok)]
    return ok, su
def uret(b, kareler=None):
    ok, su = hazirla(b); z0 = 0; kap = None
    if "kapak" in b:             # ortak kapak: platformlar ilk kareyi kapak yapar
        import kapak
        kap = kapak.ciz(b); z0 = kapak.SURE
    th = zlib.crc32(b["id"].encode()) % 9999; cik = f"cikti/{b['id']}.mp4"
    print(f"{b['id']}: {sum(su):.1f} sn, {len(su)} sahne"); ff = None
    if not kareler:
        wav = f"cikti/_{b['id']}.wav"; ses.karistir([z0] * bool(kap is not None) + su, [None] * bool(kap is not None) + ok, wav, th); gec = cik.replace(".mp4", ".gecici.mp4")
        ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wav,
            "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-maxrate", "12M", "-bufsize", "24M", "-g", "60",
            "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "128k", "-ar", "44100", "-shortest", "-movflags", "+faststart", gec], stdin=subprocess.PIPE)
    z = z0
    if kap is not None and ff:
        for n in range(round(z0 * FPS)): ff.stdin.write(kap.tobytes())
    for i, (v, d) in enumerate(zip(b["sahneler"], su)):
        if kareler and not any(z <= q < z + d for q in kareler): z += d; continue
        s = Sahne(v, d, th + i * 7); alt = Altyazi(v["ses"], ok[i], ses.SR, s.vurgu) if ok[i] is not None else None
        def ciz(t):
            k = s.kare(t, i == 0)
            if alt: alt.kare(k, t, bas)
            return k
        if kareler:
            for q in kareler:
                if z <= q < z + d: Image.fromarray(ciz(q - z)).save(f"cikti/kare_{b['id']}_{q:g}.jpg", quality=90)
        else:
            for n in range(round(d * FPS)): ff.stdin.write(ciz(n / FPS).tobytes())
        z += d
    if ff:
        ff.stdin.close()
        if ff.wait(): raise SystemExit("ffmpeg hata verdi")
        os.replace(gec, cik)
        for f in os.listdir("cikti"):
            if f.startswith("_"): os.remove("cikti/" + f)
    return cik
if __name__ == "__main__":
    bolumler = {b["id"]: b for b in json.load(open("bolumler.json", encoding="utf-8"))}
    k = [float(x) for x in sys.argv[3].split(",")] if "--kare" in sys.argv else None
    uret(bolumler[sys.argv[1]], k)
