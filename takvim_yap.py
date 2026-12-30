"""takvim.json (sıra) + bolumler.json (metin) -> yayin.json. Zapier'deki Instagram ve TikTok otomasyonları yayin.json dosyasını doğrudan okur. Her gün 18.00 (aksam) ve 12.00 (ogle)."""
import datetime as D, json, yayinla
t = json.load(open("takvim.json")); B = {b["id"]: b for b in json.load(open("bolumler.json"))}; y = {}
for bas, liste, s in (("baslangic", "aksam", "18:00"), ("ogle_baslangic", "ogle", "12:00")):
    for n, i in enumerate(t[liste]):                          # null: o gün o saatte paylaşım olmaz
        if i: y[f"{D.date.fromisoformat(t[bas]) + D.timedelta(n)} {s}"] = {"id": i, "caption": yayinla.metin(B[i])}
for k, i in t["ozel"].items():                                # tarihi sabit bölümler: başka güne taşınmaz
    assert k not in y, k; y[k] = {"id": i, "caption": yayinla.metin(B[i])}
for k, v in json.load(open("yayin.json")).items():             # başka serilerin kayıtları (ör. 07.00 "yemek-...") korunur
    if v["id"] not in B: assert k not in y, k; y[k] = v
y = dict(sorted(y.items()))
json.dump(y, open("yayin.json", "w"), ensure_ascii=False, indent=1)
if __name__ == "__main__":
    for k, v in y.items(): print("Pzt Sal Çar Per Cum Cmt Paz".split()[D.date.fromisoformat(k[:10]).weekday()], k, v["id"])
