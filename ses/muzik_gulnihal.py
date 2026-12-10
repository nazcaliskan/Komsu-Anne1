"""“Yine Bir Gülnihal” (Dede Efendi, ö. 1846; eser kamuya mal olmuştur) ana temasının üç özgün düzenlemesi.
Nota kaynağı: SymbTr veri kümesindeki eser notası (rast, semâî). Çalım ve düzenleme tamamen bu kodundur; hiçbir kayıt kullanılmaz.
  vals : canlı ukulele valsi (3/4)        pop : 4/4'e uyarlanmış, senkoplu, el çırpmalı        ninni : yavaş, müzik kutusu gibi
Tema, kapanış anında (g0) "gülnihal" hecesinin karar sesine (Sol) varacak şekilde yerleştirilir."""
import numpy as np
from scipy.signal import lfilter, butter, fftconvolve
from muzik_reel import tel, marimba, bas, siklat, calkala, tok, SR

AKOR = {"G": (43, [62, 67, 71, 74]), "D": (38, [62, 66, 69, 74]), "D7": (38, [60, 66, 69, 74]), "C": (36, [60, 64, 67, 72])}
# tema: ölçü başına (vuruş, nota, uzunluk); 3/4. "Yi-ne | bir | gül-ni- | hal"
CUMLE = [[(0, 67, 2), (2, 71, 1)], [(0, 69, 3)], [(0, 62, 1), (1, 64, 1), (2, 66, 1)], [(0, 67, 2)]]
CUMLE4 = [[(0, 67, 2), (2, 71, 1)], [(0, 69, 3)], [(0, 69, 1), (1, 71, 1), (2, 72, 1)], [(0, 71, 2)]]
ARMONI = ["G", "D", "D7", "G"]
POP = {0: 0, 1: 1.25, 2: 1.5}                                     # 3/4 vuruşunun iki vuruşluk birimdeki yeri (ilk iki ölçü tipi)

def uret(sure, g0, sr=SR, stil="vals", tohum=11):
    rng = np.random.default_rng(tohum)
    hedef = {"vals": 180 / 168, "pop": 1.0, "ninni": 1.65}[stil]
    n = 7 if stil == "ninni" else max(3, int(round(g0 / hedef))); u = g0 / n; giris = (n - 3) % 4
    vb = {"vals": 3, "pop": 2, "ninni": 3}[stil]; v = u / vb     # birimdeki vuruş sayısı, vuruş süresi
    N = int(sure * sr); L = np.zeros(N + sr * 5, np.float32); R = np.zeros_like(L)
    def koy(x, t, kaz=1.0, pan=0.0):
        i = int(max(t, 0) * sr); x = x[:len(L) - i]; q = (pan + 1) * np.pi / 4
        L[i:i + len(x)] += x * kaz * np.cos(q); R[i:i + len(x)] += x * kaz * np.sin(q)
    def tingirti(ak, t, guc, yon=1, uz=1.2):
        for k, m in enumerate(AKOR[ak][1][::yon]): koy(tel(m, uz, rng, 0.35 + 0.4 * guc), t + 0.013 * k + rng.uniform(0, 0.004), 0.16 * guc * rng.uniform(0.85, 1.1), -0.35 + 0.1 * k)
    def cirp(t, kaz=0.40):
        for q in range(2): koy(siklat(rng), t + 0.011 * q + rng.uniform(-0.003, 0.003), kaz, 0.15 - 0.3 * q)
    def ses(m, t, kaz=0.30, uz=1.6):
        if stil == "ninni": koy(marimba(m + 12, 2.2, 0.8), t, kaz * 0.75, 0.2); koy(marimba(m + 24, 1.0, 0.4), t + 0.004, kaz * 0.22, 0.4)
        else: koy(marimba(m + 12, uz, rng.uniform(0.88, 1.0)), t, kaz, 0.25); koy(marimba(m, uz, 0.6), t, kaz * 0.45, 0.1); koy(marimba(m + 24, 0.8, 0.5), t, kaz * 0.2, 0.4)
    def yer(b, tip):                                               # tema vuruşu -> birim içi vuruş
        if stil != "pop": return b
        return {0: [0, 0, 1.25], 1: [0, 0, 0], 2: [0, 0.75, 1.5], 3: [0, 0, 0]}[tip][int(b)]
    def zemin(ak, t0, dolu=True):
        bn = AKOR[ak][0] + 12
        if stil == "vals":
            koy(bas(bn, 0.9), t0, 0.40); koy(tok(), t0, 0.34)
            for b, g, y in [(1, 0.8, 1), (1.5, 0.35, -1), (2, 0.8, 1), (2.5, 0.4, -1)]: tingirti(ak, t0 + b * v + rng.uniform(-0.004, 0.004), g, y)
            if dolu:
                for b in (1, 2): cirp(t0 + b * v, 0.30)
            for b in np.arange(0, 3, 0.5): koy(calkala(rng), t0 + b * v, 0.09 if b % 1 == 0 else 0.05, -0.5)
        elif stil == "pop":
            koy(bas(bn, 0.5), t0, 0.40); koy(bas(bn + 12, 0.4), t0 + 1.5 * v, 0.24); koy(tok(), t0, 0.38); koy(tok(), t0 + 1.5 * v, 0.2)
            for b, g, y in [(0, 1.0, 1), (0.5, 0.4, -1), (1, 0.8, 1), (1.5, 0.6, -1)]: tingirti(ak, t0 + b * v + rng.uniform(-0.004, 0.004), g, y)
            if dolu: cirp(t0 + v)
            for b in np.arange(0, 2, 0.25): koy(calkala(rng), t0 + b * v, 0.10 if b % 1 == 0.5 else 0.05, -0.5)
        else:
            koy(bas(bn, 2.0), t0, 0.30)
            for k, m in enumerate(AKOR[ak][1] + AKOR[ak][1][2:0:-1]): koy(tel(m, 1.8, rng, 0.2), t0 + k * v / 2 + rng.uniform(-0.006, 0.006), 0.13 * (1.0 if k == 0 else 0.7), -0.3 + 0.1 * (k % 4))
    for o in range(n):
        t0 = o * u
        if o < giris: zemin("G", t0, dolu=False); continue
        k = o - giris; tip = k % 4; C = CUMLE4 if (k // 4) % 4 == 3 else CUMLE
        zemin(ARMONI[tip], t0, dolu=k >= 1)
        for b, m, uz in C[tip]: ses(m, t0 + yer(b, tip) * v + rng.uniform(-0.005, 0.005))
        if tip == 1 and stil != "ninni":                            # uzun "bir" hecesinde küçük bir cevap
            for b, m in [(1, 74), (2, 78)] if stil == "vals" else [(1, 74), (1.5, 78)]: koy(marimba(m + 12, 0.7, 0.5), t0 + b * v, 0.10, 0.45)
    if stil != "ninni":                                             # kapanışa tırmanış
        for i, b in enumerate(np.linspace(vb - 1.5, vb - 0.25, 6)): cirp((n - 1) * u + b * v, 0.20 + 0.05 * i)
    # ---- kapanış: karar sesi logoya denk gelir; ezgi yukarı açılır, "hadi gel" der
    if stil == "ninni":
        zemin("G", g0); ses(67, g0, 0.30)
        for b, m in [(1, 71), (2, 74)]: ses(m, g0 + b * v, 0.24)
        for k, m in enumerate([55, 62, 67, 71, 74]): koy(tel(m, 3.5, rng, 0.25), g0 + u + 0.06 * k, 0.14, -0.3 + 0.12 * k)
        koy(bas(55, 3.0), g0 + u, 0.30); ses(79, g0 + u, 0.22)
    else:
        mel = {"vals": [[(0, 67), (1, 71), (2, 74)], [(0, 72), (1, 76), (2, 72)], [(0, 74), (1, 78), (2, 81)]],
               "pop": [[(0, 67), (.5, 71), (1, 74), (1.5, 79)], [(0, 76), (.5, 72), (1, 76), (1.5, 79)], [(0, 78), (1, 81)]]}[stil]
        for i, ak in enumerate(["G", "C", "D"]):
            t0 = g0 + i * u
            if stil == "pop" and i == 2:
                for b, a2 in [(0, "C"), (1, "D")]: tingirti(a2, t0 + b * v, 0.9, 1, 1.0); koy(bas(AKOR[a2][0] + 12, 0.5), t0 + b * v, 0.38); koy(tok(), t0 + b * v, 0.36); cirp(t0 + (b + 0.5) * v)
            else: zemin("G" if stil == "pop" and i == 1 else ak, t0)
            for b, m in mel[i]: ses(m, t0 + b * v, 0.24, 2.2)
        tf = g0 + 3 * u
        tingirti("G", tf, 1.0, 1, 3.5); tingirti("G", tf + 0.02, 0.8, -1, 3.5); koy(bas(43, 2.5), tf, 0.42); koy(bas(55, 2.5), tf, 0.30); koy(tok(), tf, 0.42)
        for q in range(3): koy(siklat(rng), tf + 0.011 * q, 0.45, -0.3 + 0.3 * q)
        for m in (67, 71, 74, 79): ses(m, tf, 0.14, 2.6)
    y = np.stack([L, R], 1)
    k = int(1.1 * sr); ir = (rng.normal(0, 1, (k, 2)) * np.exp(-np.arange(k) / sr * 5.5)[:, None]).astype(np.float32); ir[:int(0.012 * sr)] = 0
    b, a = butter(1, 4200, fs=sr); ir = lfilter(b, a, ir, axis=0)
    y = y + (0.03 if stil == "ninni" else 0.022) * np.stack([fftconvolve(y[:, c], ir[:, c])[:len(y)] for c in range(2)], 1)
    b, a = butter(1, 70, btype="high", fs=sr); y = lfilter(b, a, y, axis=0); y = np.tanh(y * 1.4) / 1.4
    return (y[:N] / max(np.abs(y).max(), 1e-6) * 0.5).astype(np.float32)

if __name__ == "__main__":
    import soundfile as sf, sys
    sf.write(sys.argv[2], uret(16.0, 11.5, stil=sys.argv[1]), SR, subtype="PCM_24")
