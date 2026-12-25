"""Telifsiz müzik (sentezlenir) + isteğe bağlı Türkçe seslendirme (Piper)."""
import os, subprocess, sys, wave
import numpy as np
from scipy.signal import lfilter, butter, sosfilt, resample_poly
SR = 44100
def alcak(x, f): return sosfilt(butter(2, f, "low", fs=SR, output="sos"), x)
def davul(guc=1.):
    t = np.arange(int(SR * .9)) / SR; f = 48 + 70 * np.exp(-t * 28)
    return guc * (np.sin(2*np.pi*np.cumsum(f)/SR) * np.exp(-t*5.5) + .25*alcak(np.random.default_rng(1).normal(size=t.size), 1800)*np.exp(-t*45))
def tel(f, sure=1.8):
    n = int(SR / f - .5); x = np.zeros(int(SR * sure)); x[:n] = np.random.default_rng(int(f)).uniform(-1, 1, n)
    x[:n] -= x[:n].mean(); a = np.zeros(n + 2); a[0] = 1; a[n] = a[n+1] = -.4975
    return alcak(lfilter([1], a, x), 4200)
def ekle(m, x, t, g):
    i = int(t * SR); x = x[:max(0, len(m) - i)]; m[i:i+len(x)] += g * x
def muzik(sureler, tohum=0):
    top = sum(sureler); m = np.zeros(int(top * SR) + 1); t = np.arange(len(m)) / SR
    kok = 73.42 * 2 ** (tohum % 4 / 12)                       # re civarı
    for k, g in ((1, .5), (1.5, .22), (2, .22), (3, .07)):
        m += .16 * g * (np.sin(2*np.pi*kok*k*t) + np.sin(2*np.pi*kok*k*1.003*t)) * (.75 + .25*np.sin(2*np.pi*.11*k*t))
    hicaz = [0, 1, 4, 5, 7, 8, 10, 12]; r = np.random.default_rng(tohum); b = 60 / 96; j = 3; i = 0
    while i * b < top - .3:
        z = i * b; yog = .5 + .5 * z / top
        ekle(m, davul(), z, (.42 if i % 4 == 0 else .2 if i % 4 == 2 else 0) * yog); 
        if i % 4 == 3: ekle(m, davul(), z + b/2, .22 * yog)
        for h in (0, .5):
            if r.random() < .72:
                j = int(np.clip(j + r.integers(-2, 3), 0, 7)); ekle(m, tel(kok * 4 * 2 ** (hicaz[j] / 12)), z + h*b, .17)
        i += 1
    z = 0
    for s in sureler: ekle(m, davul(1.3), z, .6); z += s
    ekle(m, tel(kok * 4, 1.8), top - 1.3, .3)
    m *= np.clip(t / .03, 0, 1) * np.clip((top - t) / .6, 0, 1); return m
def seslendir(metin, yol):
    """PIPER_MODEL tanımlıysa metni okur; sorun olursa None döner ve video müzikle devam eder."""
    model = os.environ.get("PIPER_MODEL")
    if not model: return None
    try:
        subprocess.run([sys.executable, "-m", "piper", "-m", model, "-f", yol, "--", metin], check=True, timeout=120)
        with wave.open(yol) as w: fs = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float) / 32768
        return resample_poly(x, SR, fs) if fs != SR else x
    except Exception as h:
        print("::warning::Seslendirme yapılamadı, müzikle devam:", h); return None
def karistir(sureler, okumalar, yol, tohum):
    m = muzik(sureler, tohum); s = np.zeros(len(m)); z = 0
    for sure, o in zip(sureler, okumalar):
        if o is not None: ekle(s, o, z + .15, 1 / max(.05, np.abs(o).max()) * .8)
        z += sure
    if s.any():
        zarf = alcak(np.abs(s), 4); m = m / np.abs(m).max() * .6 * (1 - .65 * np.clip(zarf * 9, 0, 1)) + s
    m = np.tanh(1.25 * m / np.abs(m).max()) * .82
    with wave.open(yol, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m * 32767).astype(np.int16).tobytes())
