"""Konuşmayla eşleşen altyazı: okunan metni kısa parçalara böler, söylenen kelimeyi vurgular."""
import re
import numpy as np
from PIL import Image, ImageDraw, ImageFont
BIR = {"bir":1,"iki":2,"üç":3,"dört":4,"beş":5,"altı":6,"yedi":7,"sekiz":8,"dokuz":9,"on":10,"yirmi":20,"otuz":30,"kırk":40,"elli":50,"altmış":60,"yetmiş":70,"seksen":80,"doksan":90,"yüz":100,"bin":1000}
EK = "den|dan|ten|tan|de|da|te|ta|li|lı|lu|lü"; AY = "Ocak Şubat Mart Nisan Mayıs Haziran Temmuz Ağustos Eylül Ekim Kasım Aralık".split()
kucuk = lambda s: s.replace("I", "ı").replace("İ", "i").lower()
def _sayi(w):
    if kucuk(w).strip(".,!?:;") in ("ondan", "onda", "onlar", "onları"): return None
    m = re.fullmatch(rf"({'|'.join(sorted(BIR, key=len, reverse=True))})({EK})?([.,!?:;]*)", kucuk(w))
    return (BIR[m[1]], m[2] or "", m[3]) if m else None
def parcala(metin):
    """[(gösterilecek yazı, okunuş ağırlığı)]: sayı sözcükleri rakama döner (bin dokuz yüz on beş -> 1915)."""
    for a, b in (("İkinci Mehmed", "II.~Mehmed"), ("Dördüncü Murad", "IV.~Murad"), ("sekiz buçuk", "8.30")): metin = metin.replace(a, b)
    ws = metin.split(); c = []; i = 0
    while i < len(ws):
        j, top, ara, ek, nok, ag = i, 0, 0, "", "", 0
        while j < len(ws) and (n := _sayi(ws[j])):
            d, ek, nok = n; ag += len(ws[j])
            if d == 1000: top += max(1, ara) * 1000; ara = 0
            elif d == 100: ara = max(1, ara) * 100
            else: ara += d
            j += 1
            if ek or nok: break
        tek = j == i + 1 and (kucuk(ws[i]).startswith("yüzden") or (kucuk(ws[i]) == "bir" and not (j < len(ws) and any(ws[j].startswith(a) for a in AY))))
        if j > i and not tek:
            v = top + ara; c.append(((f"{v:,}".replace(",", ".") if v > 2100 or v == 1000 else str(v)) + ("'" + ek if ek else "") + nok, ag)); i = j
        else:
            g = ws[i].replace("~", " "); c.append((g, len(g) + (4 if g[:3] in ("II.", "IV.", "8.3") else 0))); i += 1
    return c
def zamanla(tok, x, sr):
    """Her sözcüğün (başlangıç, bitiş) saniyesi: noktalamadaki duraklar sesteki sessizliklere oturtulur."""
    k = sr // 100; e = np.sqrt((x[:len(x) // k * k].reshape(-1, k) ** 2).mean(1)); sus = e < .045 * e.max()
    bos = []; i = 0
    while i < len(sus):
        if sus[i]:
            j = i
            while j < len(sus) and sus[j]: j += 1
            if j - i >= 7 and i > 5 and j < len(sus) - 5: bos.append((i / 100, j / 100))
            i = j
        else: i += 1
    top = len(x) / sr; ag = np.array([w + 1.2 for _, w in tok]); bek = np.cumsum(ag) / ag.sum() * top
    grup = []; bas = 0; t0 = 0.
    for i, (g, _) in enumerate(tok):
        son = i == len(tok) - 1
        if g[-1] in ".,!?:;" or son:
            if son: b, y = top, top
            else:
                ad = [q for q in bos if q[0] > t0 + .15 and abs((q[0] + q[1]) / 2 - bek[i]) < .7]
                b, y = min(ad, key=lambda q: abs((q[0] + q[1]) / 2 - bek[i]) - (q[1] - q[0])) if ad else (bek[i], bek[i])
            if b <= t0 + .1: b = y = max(t0 + .15, bek[i])
            grup.append((bas, i + 1, t0, b)); bas, t0 = i + 1, y
    z = []
    for a, b, s, f in grup:
        o = np.r_[0, np.cumsum(ag[a:b])] / ag[a:b].sum() * (f - s) + s; z += list(zip(o[:-1], o[1:]))
    return z
class Altyazi:
    Y = 1470                                   # merkez; Instagram'ın alt düğmelerinin üstünde
    def __init__(s, metin, x, sr, vurgu, gecikme=.15):
        s.f = ImageFont.truetype("fontlar/Bitter.ttf", 62); s.f.set_variation_by_axes([800]); s.vurgu = vurgu; s.on = {}
        tok = parcala(metin); s.z = [(a + gecikme, b + gecikme) for a, b in zamanla(tok, x, sr)]; s.p = [[]]
        for i, (g, _) in enumerate(tok):
            sat = " ".join([tok[j][0] for j in s.p[-1]] + [g])
            if s.p[-1] and (s.f.getlength(sat) > 800 or len(s.p[-1]) == 4 or tok[s.p[-1][-1]][0][-1] in ".!?"): s.p.append([])
            s.p[-1].append(i)
        s.tok = tok
    def resim(s, pi, ak):
        if (pi, ak) not in s.on:
            ks = s.p[pi]; bos = s.f.getlength(" "); gen = [s.f.getlength(s.tok[i][0]) for i in ks]; W = int(sum(gen) + bos * (len(ks) - 1)) + 68; H = 116
            im = Image.new("RGBA", (W, H), (0,)*4); d = ImageDraw.Draw(im); d.rounded_rectangle([0, 0, W - 1, H - 1], 26, fill=(8, 8, 14, 190)); u = 34
            for i, g in zip(ks, gen): d.text((u, H / 2 - 3), s.tok[i][0], font=s.f, anchor="lm", fill=(s.vurgu if i == ak else (255, 252, 244)) + (255,)); u += g + bos
            s.on[pi, ak] = np.asarray(im)
        return s.on[pi, ak]
    def kare(s, k, t, bas):
        for pi, ks in enumerate(s.p):
            a = 0 if pi == 0 else s.z[ks[0]][0]; b = s.z[s.p[pi + 1][0]][0] if pi + 1 < len(s.p) else 1e9
            if a <= t < b:
                ak = max([i for i in ks if s.z[i][0] <= t], default=ks[0]); im = s.resim(pi, ak)
                bas(k, im, (k.shape[1] - im.shape[1]) / 2, s.Y - im.shape[0] / 2); return
