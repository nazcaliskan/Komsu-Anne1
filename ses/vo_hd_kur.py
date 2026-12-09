"""Seçilen kayıttan bölütleri keser, zaman çizelgesine oturtur, -16 LUFS'a getirir.
Çıktı: cikti/ses/hd_seslendirme.wav + kilit_hd.json (her kelimenin film içi saniyesi ve karesi)."""
import json, subprocess, os, numpy as np, soundfile as sf, pyloudnorm as pyln
from scipy.ndimage import maximum_filter1d, uniform_filter1d
import zaman_hd as Z
SR = 48000
BURASI = os.path.dirname(os.path.abspath(__file__)); KOK = os.path.dirname(BURASI)
def oku(no):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{BURASI}/vo_hd/{Z.VO_SES}_{no}.mp3", "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32)
kayit = {no: oku(no) for no in {v[0] for v in Z.VO}}
iz = np.zeros(int(Z.SURE * SR), np.float32); kilit = []
for no, (b, s), film, kel in Z.VO:
    ses = kayit[no]
    on, arka = min(0.04, b), 0.18
    a = ses[int((b - on) * SR):int((s + arka) * SR)].copy()
    n0, n1 = int(0.02 * SR), int(0.14 * SR)
    a[:n0] *= np.linspace(0, 1, n0); a[-n1:] *= np.linspace(1, 0, n1) ** 2
    i = int((film - on) * SR); a = a[:len(iz) - i]; iz[i:i + len(a)] += a
    kilit.append({"metin": " ".join(k for k, _ in kel), "bas": film, "son": round(film + s - b, 2),
                  "kelimeler": [{"k": k, "bas": round(film + t - b, 2), "kare": int(round((film + t - b) * Z.FPS))} for k, t in kel]})
lufs = pyln.Meter(SR).integrated_loudness(iz); iz *= 10 ** ((-16 - lufs) / 20)
zarf = maximum_filter1d(np.abs(iz), int(0.006 * SR))          # önden bakışlı sınırlayıcı: tepe -1.5 dBFS
iz = (iz * uniform_filter1d(np.minimum(1, 0.84 / np.maximum(zarf, 1e-9)), int(0.003 * SR))).astype(np.float32)
sf.write(f"{KOK}/cikti/ses/hd_seslendirme.wav", iz, SR, subtype="PCM_24")
json.dump(kilit, open(f"{KOK}/cikti/ses/kilit_hd.json", "w"), ensure_ascii=False, indent=1)
print(round(pyln.Meter(SR).integrated_loudness(iz), 2), "LUFS; tepe", round(20 * np.log10(np.abs(iz).max()), 2), "dBFS")
for x in kilit: print(f"{x['bas']:6.2f}-{x['son']:6.2f}  " + " · ".join(f"{k['k'].strip('.,;')} {k['kare']}" for k in x["kelimeler"]))
