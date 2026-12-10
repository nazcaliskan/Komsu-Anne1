"""Seslendirmedeki uzun duraklamaları kısaltır (konuşmaya dokunmaz), kelime anlarını buna göre kaydırır.
python3 ses/vo_sikistir.py gece_27 [azami_durak=0.42]  ->  ses/vo_r2/gece_27s.wav + .json"""
import sys, os, json, subprocess, numpy as np, soundfile as sf
KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def sikistir(ad, azami=0.42, sr=48000):
    yol = f"{KOK}/ses/vo_r2/{ad}"
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", yol + ".mp3", "-f", "f32le", "-ac", "1", "-ar", str(sr), "-"], capture_output=True, check=True).stdout, np.float32).copy()
    d = json.load(open(yol + ".json")); n = int(0.01 * sr)
    e = np.sqrt(np.convolve(x ** 2, np.ones(n) / n, "same")); ses = e > 0.035 * e.max()
    idx = np.flatnonzero(ses); kes = []                       # (başlangıç, bitiş) atılacak örnek aralıkları
    onceki = idx[0]
    for i in idx[1:]:
        if i - onceki > azami * sr:
            kes.append((onceki + int(azami / 2 * sr), i - int(azami / 2 * sr)))
        onceki = i
    bas = max(0, idx[0] - int(0.03 * sr)); son = min(len(x), idx[-1] + int(0.25 * sr))
    parca = []; p = bas; f = int(0.008 * sr)
    for a, b in kes:
        q = x[p:a].copy(); q[-f:] *= np.linspace(1, 0, f); parca.append(q); p = b; x[b:b + f] *= np.linspace(0, 1, f)
    parca.append(x[p:son]); y = np.concatenate(parca)
    def kay(t):
        s = t * sr; return round((s - bas - sum(min(b, max(s, a)) - a for a, b in kes if s > a)) / sr, 3)
    kel = [(w, max(0.0, kay(b)), kay(e2)) for w, b, e2 in d["kelimeler"]]
    sf.write(yol + "s.wav", y, sr, subtype="PCM_24")
    json.dump(dict(d, kelimeler=kel, sure=round(len(y) / sr, 3)), open(yol + "s.json", "w"), ensure_ascii=False)
    print(ad, f"{len(x) / sr:.2f} -> {len(y) / sr:.2f} sn, {len(kes)} durak kısaldı", flush=True)
if __name__ == "__main__":
    sikistir(sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 0.42)
