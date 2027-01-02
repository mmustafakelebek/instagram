"""Ortak kapak: "Tarihten Notlar" defter sayfası. Bölümde "kapak" alanı varsa videonun ilk 0,8 saniyesi olur.
Kullanım: python kapak.py BOLUM_ID...  → cikti/kapak_BOLUM_ID.jpg"""
import json, math, os, sys, zlib
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import sahneler as sh
SURE = .8; W, H = 1080, 1920
KAGIT, MUREKKEP, KIRMIZI, FOSFOR = (246, 236, 212), (28, 32, 48), (178, 34, 42), (255, 205, 84)
def bilgi(b):
    """Kapak bilgisi: bölümün kendi "kapak" alanı, yoksa kapaklar.json kaydı."""
    return b.get("kapak") or json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "kapaklar.json"), encoding="utf-8")).get(b["id"])
def anton(b): return ImageFont.truetype("fontlar/Anton-Regular.ttf", b)
def bitter(b, k=800): f = ImageFont.truetype("fontlar/Bitter.ttf", b); f.set_variation_by_axes([k]); return f
def don(im, aci): return im.rotate(aci, Image.BICUBIC, expand=True)
def golge(k, im, x, y, g=22, a=150):
    s = Image.new("RGBA", (im.width + 4*g, im.height + 4*g), (0,)*4); s.paste((0, 0, 0, a), (2*g, 2*g), im.split()[3]); s = s.filter(ImageFilter.GaussianBlur(g))
    k.alpha_composite(s, (x - 2*g + 8, y - 2*g + 16)); k.alpha_composite(im, (x, y))
def resim(b, k):
    import video
    v = b["sahneler"][k.get("sahne", 0)]; s = video.Sahne({"yazi": "", "sahne": v["sahne"], "palet": k.get("palet", v.get("palet", "gece"))}, 4, zlib.crc32(b["id"].encode()) % 9999)
    s.toz = s.toz[:0]; return Image.fromarray(s.kare(2.0, True))
def sigdir(yaz, gen, buyuk, satir=2):
    """Başlığı en çok iki satıra böler, *yıldızlı* sözcükler fosforlu kalemle çizilir."""
    import video
    ks, ac = [], False
    for w in yaz.split():
        v = ac or w.startswith("*")
        if w.startswith("*"): ac = True
        if w.rstrip(".,!?:;").endswith("*"): ac = False
        ks.append((video.buyuk(w.replace("*", "")), v))
    for p in range(buyuk, 40, -3):
        f = anton(p); bos = f.getlength(" ") * 1.1; sat = [[]]; x = 0
        for w, v in ks:
            u = f.getlength(w)
            if x and x + u > gen: sat.append([]); x = 0
            sat[-1].append((w, v, x, u)); x += u + bos
        if len(sat) <= satir and all(f.getlength(w) <= gen for w, _ in ks): return f, sat
def ciz(b):
    import video
    k = bilgi(b); foto = resim(b, k); ic = (bool(k.get("no")))
    z = foto.filter(ImageFilter.GaussianBlur(9)); z = Image.blend(z, Image.new("RGB", (W, H), (24, 14, 18)), .62).convert("RGBA")
    pw, ph = 900, 1310; p = Image.new("RGBA", (pw, ph), KAGIT + (255,)); d = ImageDraw.Draw(p)
    r = np.random.default_rng(7); g = r.normal(0, 3.2, (ph, pw, 1)) + cv2.GaussianBlur(r.normal(0, 60, (ph, pw)).astype(np.float32), (0, 0), 38)[..., None] * 3
    p = Image.fromarray(np.dstack([np.clip(np.asarray(p)[..., :3] + g, 0, 255), np.full((ph, pw), 255)]).astype(np.uint8), "RGBA"); d = ImageDraw.Draw(p)
    for y in range(292, ph - 20, 54): d.line([(0, y), (pw, y)], fill=(150, 176, 200, 255), width=2)
    d.line([(78, 0), (78, ph)], fill=(214, 110, 110, 255), width=3)
    for y in range(90, ph - 40, 162): d.ellipse([22, y, 50, y + 28], fill=(40, 26, 30, 255))
    # başlık bandı: bütün kapaklarda aynı
    d.rectangle([0, 0, pw, 238], fill=KIRMIZI + (255,)); f = anton(40)
    while f.getlength("TARİHTEN NOTLAR") < pw - 130: f = anton(f.size + 2)
    d.text((pw / 2, 106), "TARİHTEN NOTLAR", font=f, fill=(255, 244, 222, 255), anchor="mm")
    alt = video.buyuk(k["seri"]); f = bitter(33); t = sum(f.getlength(c) + 4 for c in alt) - 4; x = (pw - t) / 2
    for c in alt: d.text((x, 207), c, font=f, fill=FOSFOR + (255,), anchor="lm"); x += f.getlength(c) + 4
    # bölümün sahnesi: bantla yapıştırılmış fotoğraf
    fo = foto.crop((0, k.get("y", 800), W, k.get("y", 800) + 700)).resize((740, 480), Image.LANCZOS); ph_ = Image.new("RGBA", (772, 512), (255, 253, 246, 255)); ph_.paste(fo, (16, 16)); ph_ = don(ph_, 1.6)
    golge(p, ph_, 82, 280, 10, 110)
    for bx, by, ba in ((120, 268, -24), (690, 262, 20)): p.alpha_composite(don(Image.new("RGBA", (150, 44), (240, 220, 160, 205)), ba), (bx, by))
    f, sat = sigdir(k["baslik"], 750, 128 if k.get("alt") else 146); ara = f.size * 1.21; y = 826 + max(0, (360 - ara * len(sat)) / 2); d = ImageDraw.Draw(p)
    for i, s in enumerate(sat):
        yy = y + i * ara
        for w, v, x, u in s:
            if v: d.polygon([(100 + x - 10, yy + f.size * .66), (100 + x + u + 12, yy + f.size * .6), (100 + x + u + 8, yy + f.size * 1.06), (100 + x - 6, yy + f.size * 1.12)], fill=FOSFOR + (255,))
        for w, v, x, u in s: d.text((100 + x, yy + f.size * 1.02), w, font=f, fill=MUREKKEP + (255,), anchor="ls")
    if k.get("alt"):             # tarih yerine bölümü anlatan kısa cümle, en çok iki satır
        for bo in range(42, 20, -1):
            fa = bitter(bo, 700); st = [""]
            for w in k["alt"].split():
                if st[-1] and fa.getlength(st[-1] + " " + w) > 770: st.append("")
                st[-1] = (st[-1] + " " + w).strip()
            if len(st) <= 2: break
        for i, c in enumerate(st): d.text((102, 1246 + (i - (len(st) - 1) / 2) * bo * 1.22), c, font=fa, fill=KIRMIZI + (255,), anchor="lm")
    elif k.get("tarih"): d.text((102, 1252), k["tarih"], font=bitter(48, 750), fill=KIRMIZI + (255,), anchor="lm")
    m = Image.new("RGBA", (230, 230), (0,)*4); dd = ImageDraw.Draw(m); dd.ellipse([4, 4, 226, 226], fill=KIRMIZI + (255,)); dd.ellipse([16, 16, 214, 214], outline=(255, 244, 222, 255), width=5)
    if ic: dd.text((115, 64), "NOT", font=anton(42), fill=FOSFOR + (255,), anchor="mm"); dd.text((115, 138), str(k["no"]), font=anton(112), fill=(255, 244, 222, 255), anchor="mm")
    elif k.get("rozet"):
        for c, yy, rn in zip(k["rozet"], (88, 142), ((255, 244, 222), FOSFOR)):
            q = 58
            while anton(q).getlength(c) > 146: q -= 1
            dd.text((115, yy), c, font=anton(q), fill=rn + (255,), anchor="mm")
    else: dd.text((115, 84), "ÖZEL", font=anton(58), fill=(255, 244, 222, 255), anchor="mm"); dd.text((115, 150), "GÜN", font=anton(58), fill=FOSFOR + (255,), anchor="mm")
    p = don(p, 1.2); golge(z, p, (W - p.width) // 2, 300 - 14, 26, 170); m = don(m.resize((206, 206), Image.LANCZOS), 9); golge(z, m, 26, 486, 8, 130)
    return np.asarray(z.convert("RGB")).copy()
if __name__ == "__main__":
    bs = {b["id"]: b for b in json.load(open("bolumler.json", encoding="utf-8"))}; os.makedirs("cikti", exist_ok=True)
    for i in sys.argv[1:]: Image.fromarray(ciz(bs[i])).save(f"cikti/kapak_{i}.jpg", quality=93)
