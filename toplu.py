"""Sıradaki bölümleri seslendirip videolar/ klasörüne koyar; sesi metne geri çevirip rapor yazar."""
import difflib, json, os, re, shutil, subprocess, sys
import ses, video
from faster_whisper import WhisperModel
from scipy.signal import resample_poly
SADE = lambda s: re.sub(r"[^a-zçğıöşü ]", "", s.replace("I", "ı").replace("İ", "i").lower().replace("â", "a"))
bs = {b["id"]: b for b in json.load(open("bolumler.json", encoding="utf-8"))}; ids = sys.argv[1:] or [i for i in bs if i != "fetih-1453"]
w = WhisperModel("small", device="cpu", compute_type="int8"); os.makedirs("videolar", exist_ok=True); r = []
for i in ids:
    for n, s in enumerate(bs[i]["sahneler"]):          # her cümle gerçekten okunuyor mu?
        x = ses.seslendir(s["ses"], "/tmp/k.wav")
        if x is None: sys.exit(f"Ses üretilemedi: {i} {n}")
        d = " ".join(q.text for q in w.transcribe(resample_poly(x, 160, 441).astype("float32"), language="tr")[0]).strip()
        r.append(f"{difflib.SequenceMatcher(None, SADE(s['ses']), SADE(d)).ratio():.2f} {i}/{n} {len(x)/ses.SR:.1f}sn | {s['ses']} | {d}")
    shutil.copy(video.uret(bs[i]), f"videolar/{i}.mp4")
open("videolar/rapor.txt", "w", encoding="utf-8").write("\n".join(r) + "\n"); print("\n".join(r))
