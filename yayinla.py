"""Günün bölümünü seçer, videoyu üretir; --yayinla ile Instagram'a yükler.
Ortam: IG_USER_ID, IG_TOKEN (GitHub Secrets)   Seçenekler: --bolum ID  --yayinla  --kontrol"""
import argparse, datetime as dt, json, os, sys, time
from zoneinfo import ZoneInfo
GRAPH = os.environ.get("GRAPH_URL", "https://graph.facebook.com"); SURUM = os.environ.get("GRAPH_SURUM") or "v25.0"
DURUM = "durum.json"
def oku(yol, yok=None): return json.load(open(yol, encoding="utf-8")) if os.path.exists(yol) else yok
def bugun(): return dt.datetime.now(ZoneInfo("Europe/Istanbul")).date()
def metin(b): return b["aciklama"] + "\n\nSeslendirme: yapay zekâ\n\n" + b["etiketler"]
def kontrol(bs):
    from sahneler import SAHNE, PALET
    h = []; ids = [b["id"] for b in bs]
    if len(set(ids)) != len(ids): h.append("Aynı id iki kez kullanılmış")
    for b in bs:
        if len(metin(b)) > 2200: h.append(b["id"] + ": açıklama 2200 karakteri aşıyor")
        if b["etiketler"].count("#") > 30: h.append(b["id"] + ": 30'dan fazla etiket")
        for i, s in enumerate(b["sahneler"], 1):
            if s["sahne"] not in SAHNE: h.append(f"{b['id']} sahne {i}: bilinmeyen sahne {s['sahne']}")
            if s.get("palet", "gece") not in PALET: h.append(f"{b['id']} sahne {i}: bilinmeyen palet")
    if h: sys.exit("\n".join(h))
def sec(bs, durum, gun):
    kalan = [b for b in bs if b["id"] not in {y["id"] for y in durum["yayinlanan"]}]
    if not kalan: sys.exit("Sırada bölüm kalmadı. bolumler.json dosyasına yeni bölüm ekleyin.")
    if len(kalan) <= 4: print(f"::warning::Yalnızca {len(kalan)} bölüm kaldı, yeni bölüm ekleyin.")
    ozel = [b for b in kalan if b.get("tarih") == gun.strftime("%m-%d")]
    # Yıldönümü 45 gün içindeyse bölüm o güne saklanır
    def yakin(b):
        if not b.get("tarih"): return False
        a, g = map(int, b["tarih"].split("-")); f = (dt.date(gun.year, a, g) - gun).days
        return 0 < (f if f >= 0 else (dt.date(gun.year + 1, a, g) - gun).days) <= 45
    return (ozel or [b for b in kalan if not yakin(b)] or kalan)[0]
def cagir(yontem, url, **k):
    import requests
    r = requests.request(yontem, url, timeout=300, **k)
    try: j = r.json()
    except ValueError: j = {"error": {"message": r.text[:300]}}
    if not r.ok or "error" in j: raise RuntimeError(f"Meta API hatası ({r.status_code}): {j.get('error', j)}")
    return j
def yukle(yol, aciklama):
    uid, tok = os.environ.get("IG_USER_ID"), os.environ.get("IG_TOKEN")
    if not uid or not tok: sys.exit("IG_USER_ID ve IG_TOKEN tanımlı değil (Settings → Secrets → Actions).")
    H = {"Authorization": "Bearer " + tok}; O = {"Authorization": "OAuth " + tok}; k = f"{GRAPH}/{SURUM}"
    son = cagir("GET", f"{k}/{uid}/media", headers=H, params={"fields": "id,caption", "limit": 30}).get("data", [])
    for m in son:                      # daha önce çıkmışsa ikinci kez paylaşma
        if (m.get("caption") or "").split("\n")[0].strip() == aciklama.split("\n")[0].strip(): print("Zaten yayında:", m["id"]); return m["id"]
    c = cagir("POST", f"{k}/{uid}/media", headers=H, data={"media_type": "REELS", "upload_type": "resumable", "caption": aciklama, "share_to_feed": "true", "thumb_offset": "1800"})
    with open(yol, "rb") as f:
        cagir("POST", c["uri"], headers={**O, "offset": "0", "file_size": str(os.path.getsize(yol))}, data=f)
    for _ in range(60):
        d = cagir("GET", f"{k}/{c['id']}", headers=H, params={"fields": "status_code,status"})
        if d["status_code"] == "FINISHED": break
        if d["status_code"] in ("ERROR", "EXPIRED"): raise RuntimeError(f"Instagram videoyu işleyemedi: {d}")
        time.sleep(float(os.environ.get("BEKLE", 10)))
    else: raise RuntimeError("Instagram videoyu 10 dakikada işlemedi")
    return cagir("POST", f"{k}/{uid}/media_publish", headers=H, data={"creation_id": c["id"]})["id"]
def main():
    a = argparse.ArgumentParser(); a.add_argument("--bolum"); a.add_argument("--yayinla", action="store_true"); a.add_argument("--kontrol", action="store_true"); a = a.parse_args()
    bs = oku("bolumler.json"); kontrol(bs)
    if a.kontrol: print(len(bs), "bölüm geçerli"); return
    durum = oku(DURUM, {"yayinlanan": []}); gun = bugun()
    if a.yayinla and not a.bolum and any(y["gun"] == str(gun) for y in durum["yayinlanan"]): print("Bugün zaten yayınlandı."); return
    if a.bolum:
        b = next((b for b in bs if b["id"] == a.bolum), None) or sys.exit("Böyle bir bölüm yok: " + a.bolum)
    else: b = sec(bs, durum, gun)
    import video
    yol = video.uret(b); open("cikti/aciklama.txt", "w", encoding="utf-8").write(metin(b))
    if not a.yayinla: print("Deneme: video hazır, Instagram'a gönderilmedi."); return
    mid = yukle(yol, metin(b)); durum["yayinlanan"].append({"id": b["id"], "gun": str(gun), "media_id": mid})
    json.dump(durum, open(DURUM, "w", encoding="utf-8"), ensure_ascii=False, indent=1); print("Yayınlandı:", b["id"], mid)
if __name__ == "__main__": main()
