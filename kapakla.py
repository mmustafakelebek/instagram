"""Hazır videoların başına ortak kapağı (ilk 0,8 sn) ekler. Görüntü yeniden sıkıştırılmaz, seslendirme değişmez.
Kullanım: python kapakla.py PARCA/TOPLAM [BOLUM_ID...]  → videolar/ID.mp4"""
import json, os, subprocess, sys, urllib.request
import kapak
ADRES = "https://raw.githubusercontent.com/mmustafakelebek/instagram/videolar/videolar/%s.mp4"; FPS = 30; N = round(kapak.SURE * FPS)
def ff(*a, **k): return subprocess.run(["ffmpeg", "-v", "error", "-y", *a], check=True, **k)
def bilgi(y): return subprocess.run(["ffmpeg", "-hide_banner", "-i", y], capture_output=True, text=True).stderr
def sps(y): return ff("-i", y, "-map", "0:v", "-c", "copy", "-bsf:v", "h264_mp4toannexb,filter_units=pass_types=7-8", "-frames:v", "1", "-f", "h264", "-", capture_output=True).stdout
def kare(y): return sum(not x.startswith("#") for x in ff("-i", y, "-map", "0:v", "-c", "copy", "-f", "framecrc", "-", capture_output=True, text=True).stdout.splitlines())
def ekle(b):
    i = b["id"]; eski, kv, son = f"is/{i}.mp4", f"is/{i}_k.mp4", f"videolar/{i}.mp4"
    urllib.request.urlretrieve(ADRES % i, eski)
    if "tarihten-notlar-kapak" in bilgi(eski): return print(i, "zaten kapaklı")
    kod = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-maxrate", "12M", "-bufsize", "24M", "-g", "60", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709"]
    ff("-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", str(FPS), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", *kod, kv, input=kapak.ciz(b).tobytes() * N)
    ses = ["-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-metadata", "comment=tarihten-notlar-kapak", "-movflags", "+faststart", son]; ms = round(kapak.SURE * 1000)
    ayni = sps(eski) == sps(kv)
    if ayni:
        open("is/liste.txt", "w").write(f"file '{i}_k.mp4'\nfile '{i}.mp4'\n")
        ff("-f", "concat", "-safe", "0", "-i", "is/liste.txt", "-i", eski, "-filter_complex", f"[1:a]adelay={ms}:all=1[a]", "-map", "0:v", "-map", "[a]", "-c:v", "copy", *ses)
    else:                        # kodlama ayarı farklı eski dosyalar: yüksek kalitede yeniden kodlanır
        ff("-i", kv, "-i", eski, "-filter_complex", f"[0:v][1:v]concat=n=2:v=1:a=0[v];[1:a]adelay={ms}:all=1[a]", "-map", "[v]", "-map", "[a]", *["18" if x == "20" else x for x in kod], *ses)
    a, c = kare(eski), kare(son); assert c == a + N, (i, a, c)
    print(i, "kopya" if ayni else "yeniden kodlandı", c, "kare", os.path.getsize(son) >> 10, "KB", flush=True); os.remove(eski); os.remove(kv)
if __name__ == "__main__":
    p, t = map(int, sys.argv[1].split("/")); B = {b["id"]: b for b in json.load(open("bolumler.json", encoding="utf-8"))}
    ids = sys.argv[2:] or list(json.load(open("kapaklar.json", encoding="utf-8")))
    os.makedirs("is", exist_ok=True); os.makedirs("videolar", exist_ok=True)
    for i in ids[p::t]: ekle(B[i])
