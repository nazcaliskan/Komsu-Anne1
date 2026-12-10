"""Reels müziği: özgün, sıcak, akılda kalan kısa bir melodi (Fa majör).
Ukulele tınılı tıngırtı (tel modeli), marimba melodi, yumuşak bas, parmak şıklatma ve çalkalayıcı.
Tempo, kapanış anı (g0) tam ölçü başına gelecek şekilde 104 BPM çevresinde ayarlanır."""
import numpy as np
from scipy.signal import lfilter, butter, fftconvolve

SR = 48000
def hz(m): return 440.0 * 2 ** ((m - 69) / 12)

def tel(m, sure, rng, parlak=0.5, sr=SR):
    """Karplus-Strong: çekilen naylon tel."""
    n = int(sure * sr); N = int(round(sr / hz(m)))
    x = np.zeros(n, np.float32); u = rng.uniform(-1, 1, N).astype(np.float32)
    b, a = butter(1, 1800 + 5000 * parlak, fs=sr); x[:N] = lfilter(b, a, u)
    g = 0.996 ** (hz(m) / 220) ; a2 = np.zeros(N + 2); a2[0] = 1; a2[N] = -0.5 * g; a2[N + 1] = -0.5 * g
    y = lfilter([1.0], a2, x).astype(np.float32)
    return y * np.minimum(1, np.arange(n) / (0.002 * sr))

def marimba(m, sure, hiz=1.0, sr=SR):
    n = int(sure * sr); t = np.arange(n) / sr; f = hz(m)
    y = np.sin(2 * np.pi * f * t) * np.exp(-t * 5.5) + 0.32 * np.sin(2 * np.pi * 4 * f * t) * np.exp(-t * 16) + 0.10 * np.sin(2 * np.pi * 9.2 * f * t) * np.exp(-t * 40)
    y += 0.25 * np.sin(2 * np.pi * f * t + 0.6 * np.sin(2 * np.pi * 5 * t)) * np.exp(-t * 2.2)        # sıcak gövde
    return (y * hiz * np.minimum(1, t / 0.003)).astype(np.float32)

def bas(m, sure, sr=SR):
    n = int(sure * sr); t = np.arange(n) / sr; f = hz(m)
    return ((np.sin(2 * np.pi * f * t) + 0.25 * np.sin(4 * np.pi * f * t)) * np.exp(-t * 2.6) * np.minimum(1, t / 0.012)).astype(np.float32)

def siklat(rng, sr=SR):
    n = int(0.12 * sr); t = np.arange(n) / sr; b, a = butter(2, [1400, 3600], btype="band", fs=sr)
    return (lfilter(b, a, rng.normal(0, 1, n)) * np.exp(-t * 55)).astype(np.float32)

def calkala(rng, sr=SR):
    n = int(0.07 * sr); t = np.arange(n) / sr; b, a = butter(2, 5200, btype="high", fs=sr)
    return (lfilter(b, a, rng.normal(0, 1, n)) * np.exp(-t * 60) * np.minimum(1, t / 0.006)).astype(np.float32)

def tok(sr=SR):
    n = int(0.22 * sr); t = np.arange(n) / sr
    return (np.sin(2 * np.pi * (52 * t + 60 * (1 - np.exp(-t * 30)) / 30)) * np.exp(-t * 16)).astype(np.float32)

# akor: (bas notası, ukulele dizilimi)
AKOR = {"F": (41, [60, 65, 69, 72]), "C": (36, [60, 64, 67, 72]), "Dm": (38, [62, 65, 69, 74]), "Bb": (34, [58, 62, 65, 70])}
DIZI = ["F", "C", "Dm", "Bb", "F", "C", "Bb", "C"]
# melodi: ölçü başına (vuruş, nota, uzunluk)
MEL_SAKIN = [[(0, 69, .5), (.5, 72, 1), (1.5, 69, .5), (2, 65, 1), (3, 67, 1)],
       [(0, 67, .5), (.5, 72, 1), (1.5, 67, .5), (2, 64, 1), (3, 67, 1)],
       [(0, 65, .5), (.5, 69, 1), (1.5, 65, .5), (2, 62, 1), (3, 65, 1)],
       [(0, 74, 1), (1, 72, 1), (2, 69, .5), (2.5, 67, .5), (3, 65, 1)],
       [(0, 69, .5), (.5, 72, 1), (1.5, 69, .5), (2, 65, 1), (3, 67, 1)],
       [(0, 67, .5), (.5, 72, 1), (1.5, 76, .5), (2, 72, 1), (3, 67, 1)],
       [(0, 74, 1), (1, 70, .5), (1.5, 74, .5), (2, 77, 1.5), (3.5, 74, .5)],
       [(0, 72, 1), (1, 74, 1), (2, 76, 1), (3, 67, 1)]]
GIRIS_SAKIN = [(0, 72, 1), (1, 74, 1), (2, 76, 1), (3, 72, .5), (3.5, 76, .5)]     # kapanışa bağlayan ölçü (Do akoru)
VURUS = [(0, 1.0, 1), (0.5, 0.35, -1), (1, 0.8, 1), (1.5, 0.55, -1), (2, 0.5, 1), (2.5, 0.7, -1), (3, 0.85, 1), (3.5, 0.6, -1)]   # tıngırtı: (vuruş, güç, yön)
# canlı sürüm: daha hareketli melodi (sekizlikler, senkop)
MEL = [[(0, 69, .5), (.5, 72, .5), (1, 72, .5), (1.5, 69, .5), (2, 65, .5), (2.5, 67, .5), (3, 69, .5), (3.5, 67, .5)],
       [(0, 67, .5), (.5, 72, .5), (1, 72, .5), (1.5, 67, .5), (2, 64, .5), (2.5, 67, .5), (3, 72, 1)],
       [(0, 65, .5), (.5, 69, .5), (1, 69, .5), (1.5, 65, .5), (2, 62, .5), (2.5, 65, .5), (3, 69, .5), (3.5, 72, .5)],
       [(0, 74, .5), (.5, 74, .5), (1, 72, .5), (1.5, 70, 1), (2.5, 69, .5), (3, 67, .5), (3.5, 65, .5)],
       [(0, 69, .5), (.5, 72, .5), (1, 77, 1), (2, 76, .5), (2.5, 72, .5), (3, 69, .5), (3.5, 72, .5)],
       [(0, 67, .5), (.5, 72, .5), (1, 76, 1), (2, 74, .5), (2.5, 72, .5), (3, 67, 1)],
       [(0, 74, .5), (.5, 70, .5), (1, 74, .5), (1.5, 77, 1), (2.5, 74, .5), (3, 70, .5), (3.5, 74, .5)],
       [(0, 72, .5), (.5, 72, .5), (1, 74, .5), (1.5, 76, 1), (2.5, 79, .5), (3, 76, .5), (3.5, 72, .5)]]
GIRIS = [(0, 72, .5), (.5, 72, .5), (1, 74, .5), (1.5, 76, 1), (2.5, 72, .5), (3, 74, .5), (3.5, 76, .5)]

def uret(sure, g0, sr=SR, tohum=7, sakin=False):
    rng = np.random.default_rng(tohum)
    olcu_n = max(2, int(round(g0 / (240 / (86 if sakin else 122))))); olcu = g0 / olcu_n; v = olcu / 4
    N = int(sure * sr); L = np.zeros(N + sr * 4, np.float32); R = np.zeros_like(L)
    def koy(x, t, kaz=1.0, pan=0.0):
        i = int(max(t, 0) * sr); x = x[:len(L) - i]; q = (pan + 1) * np.pi / 4
        L[i:i + len(x)] += x * kaz * np.cos(q); R[i:i + len(x)] += x * kaz * np.sin(q)
    def tingirti(ak, t, guc, yon, uz=1.3):
        notlar = AKOR[ak][1][::yon]
        for k, m in enumerate(notlar): koy(tel(m, uz, rng, 0.35 + 0.4 * guc), t + 0.013 * k + rng.uniform(0, 0.004), 0.16 * guc * rng.uniform(0.85, 1.1), -0.35 + 0.1 * k)
    if sakin:                                                       # gece sürümü: ninni gibi, vurmalısız
        for o in range(olcu_n):
            t0 = o * olcu; son = o == olcu_n - 1
            ak = "C" if son else DIZI[o % 8]; mel = GIRIS_SAKIN if son else MEL_SAKIN[o % 8]
            for k, m in enumerate(AKOR[ak][1] + AKOR[ak][1][2:0:-1] + AKOR[ak][1][:2]):       # sekizlik arpej
                koy(tel(m, 1.6, rng, 0.2), t0 + k * v / 2 + rng.uniform(-0.006, 0.006), 0.13 * (1.0 if k % 4 == 0 else 0.7), -0.3 + 0.08 * (k % 4))
            koy(bas(AKOR[ak][0] + 12, 1.8), t0, 0.30)
            for b, m, uz in mel: koy(marimba(m, 1.8, rng.uniform(0.8, 0.95)), t0 + b * v + rng.uniform(-0.008, 0.008), 0.24, 0.25)
        for k, m in enumerate([53, 60, 65, 69, 72]): koy(tel(m, 3.5, rng, 0.25), g0 + 0.05 * k, 0.16, -0.3 + 0.12 * k)
        koy(bas(53, 3.0), g0, 0.32)
        for b, m in [(0, 69), (1, 72), (2, 77)]: koy(marimba(m, 2.8), g0 + b * v, 0.26, 0.25)
        for k, m in enumerate([65, 69, 72, 77]): koy(tel(m, 3.5, rng, 0.25), g0 + 3 * v + 0.06 * k, 0.13, -0.2 + 0.12 * k)
        koy(marimba(81, 2.5, 0.6), g0 + 3 * v, 0.14, 0.3)
    else:
        for o in range(olcu_n):
            t0 = o * olcu; son = o == olcu_n - 1
            ak = "C" if son else DIZI[o % 8]; mel = GIRIS if son else MEL[o % 8]
            for b, guc, yon in VURUS: tingirti(ak, t0 + b * v + rng.uniform(-0.005, 0.005), guc, yon)
            for b, okt, kz in [(0, 12, 0.36), (1.5, 24, 0.22), (2, 12, 0.30), (3, 19, 0.24), (3.5, 24, 0.20)]: koy(bas(AKOR[ak][0] + okt, 0.5), t0 + b * v, kz)
            for b, m, uz in mel:
                koy(marimba(m, 1.4, rng.uniform(0.85, 1.0)), t0 + b * v + rng.uniform(-0.006, 0.006), 0.30, 0.25)
                koy(marimba(m + 12, 0.8, 0.5), t0 + b * v, 0.07, 0.4)
            for b in (1, 3) + ((3.5,) if o % 2 else ()):                    # el çırpma: iki katman
                for k in range(2): koy(siklat(rng), t0 + b * v + 0.011 * k + rng.uniform(-0.004, 0.004), 0.40, 0.15 - 0.3 * k)
            for b in (0, 2, 2.5): koy(tok(), t0 + b * v, 0.36 if b != 2.5 else 0.22)
            for b in np.arange(0, 4, 0.25): koy(calkala(rng), t0 + b * v + rng.uniform(-0.003, 0.003), 0.10 if b % 1 == 0.5 else (0.06 if b % 0.5 == 0 else 0.035), -0.5)
        # kapanışa tırmanış: son ölçünün ikinci yarısında hızlanan el çırpma
        tb = (olcu_n - 1) * olcu
        for k, b in enumerate([2, 2.5, 3, 3.25, 3.5, 3.75]):
            for q in range(2): koy(siklat(rng), tb + b * v + 0.011 * q, 0.22 + 0.06 * k, 0.15 - 0.3 * q)
        # kapanış: "hadi gel" diyen iki ölçülük imza. Ritim sürer, ezgi yukarı açılır, son vuruş "Hemen katıl" düğmesine denk gelir
        def zil(m, t, kaz=0.2):
            koy(marimba(m, 2.6), t, kaz * 1.5, 0.25); koy(marimba(m + 12, 1.6, 0.6), t, kaz * 0.5, 0.4)
        for b, guc, yon in VURUS: tingirti("F", g0 + b * v, guc, yon)
        for b, okt, kz in [(0, 12, 0.40), (1.5, 24, 0.24), (2, 12, 0.32), (3, 19, 0.26), (3.5, 24, 0.22)]: koy(bas(41 + okt, 0.5), g0 + b * v, kz)
        for b in (0, 2, 2.5): koy(tok(), g0 + b * v, 0.38)
        for b in (1, 3, 3.5):
            for q in range(2): koy(siklat(rng), g0 + b * v + 0.011 * q, 0.42, 0.15 - 0.3 * q)
        for b in np.arange(0, 4, 0.25): koy(calkala(rng), g0 + b * v, 0.09 if b % 1 == 0.5 else 0.05, -0.5)
        for b, m in [(0, 72), (.5, 77), (1, 81), (1.5, 84), (2.5, 81), (3, 84), (3.5, 86)]: zil(m, g0 + b * v)
        t2 = g0 + 4 * v                                                 # ikinci ölçü: Si bemol, Do, FA!
        for b, ak, bn in [(0, "Bb", 46), (1, "C", 48)]:
            tingirti(ak, t2 + b * v, 0.9, 1, 1.0); koy(bas(bn, 0.5), t2 + b * v, 0.36); koy(tok(), t2 + b * v, 0.36)
            for q in range(2): koy(siklat(rng), t2 + (b + 0.5) * v + 0.011 * q, 0.40, 0.15 - 0.3 * q)
        for b, m in [(0, 86), (.5, 82), (1, 84), (1.5, 88)]: zil(m, t2 + b * v)
        tf = t2 + 2 * v                                                 # son vuruş
        tingirti("F", tf, 1.0, 1, 3.5); tingirti("F", tf + 0.02, 0.8, -1, 3.5); koy(bas(41, 2.5), tf, 0.42); koy(bas(53, 2.5), tf, 0.30); koy(tok(), tf, 0.42)
        for q in range(3): koy(siklat(rng), tf + 0.011 * q, 0.45, -0.3 + 0.3 * q)
        for m in (77, 81, 84, 89): zil(m, tf, 0.16)
    y = np.stack([L, R], 1)
    n = int(1.1 * sr); ir = (rng.normal(0, 1, (n, 2)) * np.exp(-np.arange(n) / sr * 5.5)[:, None]).astype(np.float32); ir[:int(0.012 * sr)] = 0
    b, a = butter(1, 4200, fs=sr); ir = lfilter(b, a, ir, axis=0)
    yank = np.stack([fftconvolve(y[:, k], ir[:, k])[:len(y)] for k in range(2)], 1)
    y = y + 0.022 * yank
    b, a = butter(1, 70, btype="high", fs=sr); y = lfilter(b, a, y, axis=0)
    y = np.tanh(y * 1.4) / 1.4
    return (y[:N] / max(np.abs(y).max(), 1e-6) * 0.5).astype(np.float32)

if __name__ == "__main__":
    import soundfile as sf, sys
    y = uret(16.0, 11.5, sakin="sakin" in sys.argv); sf.write(sys.argv[1], y, SR, subtype="PCM_24")
