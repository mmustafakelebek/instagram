"""Telifsiz müzik (sentezlenir) + isteğe bağlı Türkçe seslendirme."""
import os, wave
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
_ema = None
OKUNUS = {"Diyarbakır": "Diyar Bakır"}   # yalnızca sesi etkiler, altyazı bölümdeki yazımı kullanır
def seslendir(metin, yol):
    """SES=ema ise metni EMA Lightning (Apache-2.0, sentetik ses) ile okur; değilse None döner."""
    global _ema
    if os.environ.get("SES") != "ema": return None
    if _ema is None:
        from ema_lightning import EMA
        _ema = EMA()
    for a, b in OKUNUS.items(): metin = metin.replace(a, b)
    k = _ema.say(metin, seed=7, speed=1.0); x = np.asarray(k.audio, float).ravel()
    x = resample_poly(x, 147, 160) if k.sample_rate == 48000 else resample_poly(x, SR, k.sample_rate)
    v = np.where(np.abs(x) > .012 * np.abs(x).max())[0]; x = x[max(0, v[0] - 1500): v[-1] + 3000]   # baş/son sessizliği kırp
    n = 400; x[:n] *= np.linspace(0, 1, n); x[-n:] *= np.linspace(1, 0, n)
    with wave.open(yol, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x / np.abs(x).max() * 29000).astype(np.int16).tobytes())
    return x
def karistir(sureler, okumalar, yol, tohum):
    m = muzik(sureler, tohum); s = np.zeros(len(m)); z = 0
    for sure, o in zip(sureler, okumalar):
        if o is not None: ekle(s, o, z + .15, 1 / max(.05, np.abs(o).max()) * .8)
        z += sure
    if s.any():
        zarf = alcak(np.abs(s), 4); m = m / np.abs(m).max() * .6 * (1 - .65 * np.clip(zarf * 9, 0, 1)) + s
    m = np.tanh(1.25 * m / np.abs(m).max()) * .82
    with wave.open(yol, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m * 32767).astype(np.int16).tobytes())
