# Tarih Reels

> Günlük yayını Zapier yapar; aşağıdaki Meta anahtarı kurulumu yalnızca yedek yoldur. Seslendirilmiş videolar `videolar` dalındadır. 07.00'deki "Bugün Ne Yesek" videoları (31 Aralık 2026 - 31 Mart 2027) `yemek` dalındadır.

Her gün 18.47'de (Türkiye) bir tarih videosu üretir ve Instagram'da Reels olarak paylaşır. GitHub Actions üzerinde çalışır.

## Kurulum

1. **Instagram:** Hesabı profesyonel (işletme/içerik üretici) yapın ve bir Facebook Sayfasına bağlayın.
2. **GitHub:** Özel (private) bir depo açın, bu dosyaların tamamını yükleyin (`.github` klasörü dahil).
3. **Deneme:** Actions → Günlük Reels → Run workflow. "Yayınla" kapalı kalsın. Video, çalışmanın altındaki `video` dosyasında çıkar.
4. **Meta erişimi:** developers.facebook.com'da "Business" türünde bir uygulama açın. business.facebook.com → Ayarlar → Sistem kullanıcıları bölümünde bir sistem kullanıcısı oluşturun; uygulamayı, Sayfayı ve Instagram hesabını ona atayın. Şu izinlerle anahtar (token) üretin: `instagram_basic`, `instagram_content_publish`, `pages_show_list`, `pages_read_engagement`, `business_management`. Süre seçeneği çıkarsa "süresiz" seçin.
5. **Hesap numarası:** Graph API Explorer'da `me/accounts?fields=name,instagram_business_account` sorgusundaki `instagram_business_account.id` değeri.
6. **Gizli bilgiler:** Depoda Settings → Secrets and variables → Actions → Secrets: `IG_TOKEN` ve `IG_USER_ID`. Anahtarı başka hiçbir yere yazmayın.
7. **İlk paylaşım:** Run workflow ile "Yayınla"yı açıp bir kez elle deneyin.
8. **Otomatiği açma:** Aynı sayfada Variables: `YAYIN_ACIK` = `true`. Durdurmak için silin.

## Günlük kullanım

- **Yeni bölüm:** `bolumler.json` sonuna ekleyin. `*yıldız*` arası renkli çıkar. `tarih` (AA-GG) verilen bölüm yıldönümünde öne geçer; yıldönümüne 45 günden az kaldıysa o güne saklanır.
- **Saat:** `.github/workflows/gunluk.yml` içindeki `cron` (UTC, Türkiye saatinden 3 saat geri). GitHub yoğunlukta gecikebilir.
- **Altyazı:** Okunan metinden otomatik üretilir (`altyazi.py`), konuşmayla eşleşir.
- **Seslendirme:** Actions → Seslendirilmiş videolar. Ses: EMA Lightning (Apache-2.0, gerçek kişiye ait olmayan sentetik ses). Okunan metin, sahnelerdeki `ses` alanıdır.
- **Bölüm bitince** çalışma hata verir, aynı video tekrar paylaşılmaz.
- **Sahneler:** kasaba, cephe, ordu, surlar, gemiler, karadan, zirhli, cami, bozkir, yazit, harita, tablet, sutunlar, meclis, galata, harfler, sandik. **Paletler:** gece, safak, deniz, bozkir, kizil.

Müzik kodla üretilir. Yazı tipleri (Anton, Bitter) SIL Open Font License ile gelir.

## Ortak kapak ("Tarihten Notlar")
`bolumler.json` içinde `"kapak": {"seri", "no", "baslik", "tarih"}` alanı olan bölümler, videonun ilk 0,8 saniyesinde ortak kapakla açılır (Instagram ve TikTok ilk kareyi kapak yapar). `no` yoksa rozet "ÖZEL GÜN" olur. Önizleme: `python kapak.py BOLUM_ID` → `cikti/kapak_BOLUM_ID.jpg`

## Ortak kapak (bütün bölümler)
`kapaklar.json` kapak bilgisini tutar (`bolumler.json` içindeki `kapak` alanı önceliklidir). Kapaksız hazır videolara `kapakla.yml` iş akışı ilk 0,8 saniyelik kapağı ekler; "Tarihten Notlar" yazısı yalnızca kapakta görünür. Yeni bölümlerde `video.py` kapağı kendisi ekler.
