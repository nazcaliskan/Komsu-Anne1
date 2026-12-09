"""Seçilen kayıttan satırları keser, zaman çizelgesine oturtur, -16 LUFS'a getirir.
Çıktı: cikti/ses/hd_seslendirme.wav + kilit_hd.json (her kelimenin film içi saniyesi ve karesi)."""
import json, subprocess, os, numpy as np, soundfile as sf, pyloudnorm as pyln
import zaman_hd as Z
from vo_hd_uret import KLASOR
from vo_hd_olc import coz
SR = 48000
KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def oku(seed):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{KLASOR}/ezgi_{seed}.mp3", "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).copy()
ses = {s: oku(s) for s in (1, 2)}; hiz = {s: coz(s) for s in (1, 2)}
iz = np.zeros(int(Z.SURE * SR), np.float32); kilit = []
for no, kayit, aralik, bas in Z.VO:
    kel = hiz[kayit][no]["kelimeler"]
    if aralik: kel = kel[aralik[0]:aralik[1]]
    t0, t1 = kel[0][1] - 0.05, kel[-1][2] + 0.22
    a = ses[kayit][max(0, int(t0 * SR)):int(t1 * SR)].copy()
    n0, n1 = int(0.02 * SR), int(0.15 * SR)
    a[:n0] *= np.linspace(0, 1, n0); a[-n1:] *= np.linspace(1, 0, n1) ** 2
    i = int((bas - 0.05) * SR); a = a[:len(iz) - i]; iz[i:i + len(a)] += a
    kilit.append({"metin": " ".join(k for k, _, _ in kel), "kayit": kayit, "bas": bas, "son": round(bas + kel[-1][2] - kel[0][1], 3),
                  "kelimeler": [{"k": k, "bas": round(bas + b - kel[0][1], 3), "kare": int(round((bas + b - kel[0][1]) * Z.FPS))} for k, b, _ in kel]})
lufs = pyln.Meter(SR).integrated_loudness(iz)
iz *= 10 ** ((-16 - lufs) / 20)
from scipy.ndimage import maximum_filter1d, uniform_filter1d      # önden bakışlı sınırlayıcı: tepe -1.5 dBFS
zarf = maximum_filter1d(np.abs(iz), int(0.006 * SR)); kazanc = uniform_filter1d(np.minimum(1, 0.84 / np.maximum(zarf, 1e-9)), int(0.003 * SR))
iz = (iz * kazanc).astype(np.float32)
print("ölçülen", round(lufs, 2), "->", round(pyln.Meter(SR).integrated_loudness(iz), 2), "LUFS; tepe", round(20 * np.log10(np.abs(iz).max()), 2), "dBFS")
os.makedirs(f"{KOK}/cikti/ses", exist_ok=True)
sf.write(f"{KOK}/cikti/ses/hd_seslendirme.wav", iz, SR, subtype="PCM_24")
json.dump(kilit, open(f"{KOK}/cikti/ses/kilit_hd.json", "w"), ensure_ascii=False, indent=1)
for x in kilit: print(f"{x['bas']:6.2f}-{x['son']:6.2f}  {x['metin']}   " + " ".join(f"{k['k']}:{k['kare']}" for k in x["kelimeler"]))
