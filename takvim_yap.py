"""takvim.json (sıra) + bolumler.json (metin) -> yayin.json. Zapier'deki Instagram ve TikTok otomasyonları yayin.json dosyasını doğrudan okur. Hafta içi 18.00, hafta sonu 12.30 ve 18.00."""
import datetime as D, json, yayinla
t = json.load(open("takvim.json")); B = {b["id"]: b for b in json.load(open("bolumler.json"))}
g = D.date.fromisoformat(t["baslangic"]); y = {}; sira = list(t["sira"])
while sira:
    for s in (("12:30", "18:00") if g.weekday() >= 5 else ("18:00",)):
        if sira:
            i = sira.pop(0)                                   # null: henüz üretilmemiş bölüm için ayrılan boş yer, o saatte paylaşım olmaz
            if i: y[f"{g} {s}"] = {"id": i, "caption": yayinla.metin(B[i])}
    g += D.timedelta(1)
json.dump(y, open("yayin.json", "w"), ensure_ascii=False, indent=1)
if __name__ == "__main__":
    for k, v in y.items(): print("Pzt Sal Çar Per Cum Cmt Paz".split()[D.date.fromisoformat(k[:10]).weekday()], k, v["id"])
