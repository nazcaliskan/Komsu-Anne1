"""Kısa reels serisi: "Mahallene sor". 1080x1920, 60 fps, ~8,5 sn.
Filmin kendi sahneleriyle kurulur (pin -> soru sayfası -> üç cevap kartı -> logo ve kapanış); yalnız metinler konuya göre değişir.
Aynı çekirdek: aynı palet, yazı tipleri, telefon, tek çizgi (ortak.cizgi), aynı müzik ve efektler, aynı ses (Lily).

Kullanım:
  python3 film/reels.py                 # tüm reels'ler -> cikti/reels/
  python3 film/reels.py bakici          # yalnız biri
  python3 film/reels.py bakici --kare 0.9,3.2,4.9,7.6   # denetim kareleri
"""
import json, os, subprocess, sys, time, base64, urllib.request
import multiprocessing as mp
import numpy as np, cv2

BURASI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BURASI)
import ortak as O
from ortak import Z

FPS = 60
TUT = 4.40            # film zamanı burada yavaşlar: kartlar oturmuş, okunur
GECIS = (5.35, 5.65)  # kapanışa yumuşak karışım
KAPANIS_TF = 30.72    # kapanışın film zamanı (çizgi logo noktasında toplanmış)
SURE = GECIS[0] + (Z.SURE - KAPANIS_TF)
LILY = "pFZP5JQG7iQjIQuC4Bku"

# ad: (başlık satırları, yazılan soru, etiketler (ilki seçili), üç cevap [(ad, cevap, avatar)], kart etiketi, seslendirme [giriş, orta])
REELS = {
    "bakici": (["Cumartesi akşamı", "bakıcı mı lazım?"], "Cumartesi için bakıcı?",
               ["Bakıcı", "Temizlik", "Usta", "Kurs"],
               [("Elif", "Bizim bakıcımız harika, yazıyorum.", "a"), ("Zeynep", "Komşumun kızı bakıyor, çok iyi.", "b"), ("Merve", "Üç yıldır aynı ablayla çalışıyoruz.", "d")],
               "önerdi", ["Bakıcı mı lazım?", "Mahallene sor; deneyen anneler önersin."]),
    "temizlik": (["Ev işine", "yardım mı lazım?"], "Temizliğe gelen var mı?",
                 ["Temizlik", "Bakıcı", "Usta", "Kurs"],
                 [("Ayşe", "Salıları bize gelen abla çok titiz.", "c"), ("Elif", "Bizimkinin perşembesi boş.", "a"), ("Selin", "İki yıldır memnunuz, yazıyorum.", "e")],
                 "önerdi", ["Ev işine yardım mı lazım?", "Mahallene sor; güvendiğini anneler söylesin."]),
    "eczane": (["Gece ateşi çıktı,", "eczane nerede?"], "Nöbetçi eczane nerede?",
               ["Sağlık", "Uyku", "Beslenme", "Gelişim"],
               [("Merve", "Köşedeki bu gece nöbetçi.", "d"), ("Zeynep", "Ateş ölçer lazımsa bizde var.", "b"), ("Elif", "Geçmiş olsun, uyanığım, yaz.", "a")],
               "2 sokak ötede", ["Gece ateşi mi çıktı?", "Mahallene sor; bir sokak öteden cevap gelsin."]),
    "odunc": (["İki günlüğüne", "park yatağı mı lazım?"], "Park yatağı ödünç var mı?",
              ["Ödünç", "Takas", "Hediye", "Satılık"],
              [("Selin", "Bizde var, akşam bırakırım.", "e"), ("Ayşe", "Çarşafı da var, al götür.", "c"), ("Merve", "Biz de pusetle takas ederiz.", "d")],
              "1 sokak ötede", ["İki günlüğüne park yatağı mı lazım?", "Satın alma; mahallene sor."]),
    "kres": (["Kreş arıyorsun,", "hangisi iyi?"], "Yakında iyi kreş var mı?",
             ["Kreş", "Okul", "Kurs", "Doktor"],
             [("Zeynep", "Bizimki iki yıldır gidiyor, mutlu.", "b"), ("Elif", "Bahçesi geniş, öğretmenleri ilgili.", "a"), ("Ayşe", "Gel, pazartesi beraber gezelim.", "c")],
             "önerdi", ["Kreş mi arıyorsun?", "Mahallene sor; çocuğu giden anne anlatsın."]),
    "oyun": (["Bugün parkta", "oyun arkadaşı var mı?"], "Bugün parka gelen var mı?",
             ["Buluşma", "Oyun", "Atölye", "Gezi"],
             [("Merve", "Dörtte kum havuzundayız.", "d"), ("Selin", "Biz de geliyoruz, top bende.", "e"), ("Elif", "Kahveler benden, termos hazır.", "a")],
             "katılıyor", ["Bugün parkta oyun arkadaşı var mı?", "Mahallene sor; bebeğin sosyal büyüsün."]),
    "usta": (["Musluk damlatıyor,", "usta mı lazım?"], "Güvenilir tesisatçı var mı?",
             ["Usta", "Temizlik", "Bakıcı", "Nakliye"],
             [("Ayşe", "Bizim usta aynı gün geldi.", "c"), ("Zeynep", "Fiyatı uygun, işi temiz.", "b"), ("Selin", "Numarasını yazıyorum hemen.", "e")],
             "önerdi", ["Usta mı lazım?", "Mahallene sor; işini gören anne söylesin."]),
    "ekgida": (["Ek gıdaya", "neyle başlasam?"], "Ek gıdaya neyle başladınız?",
               ["Beslenme", "Uyku", "Sağlık", "Gelişim"],
               [("Elif", "Biz avokadoyla başladık, sevdi.", "a"), ("Merve", "Yoğurdu evde mayalıyorum, tarif?", "d"), ("Zeynep", "Acele etme, her bebek farklı.", "b")],
               "2 sokak ötede", ["Ek gıdaya neyle başlasam?", "Mahallene sor; deneyen anneler anlatsın."]),
    "yenianne": (["Eve yeni geldiniz,", "elin mi dolu?"], "İlk hafta için öneriniz?",
                  ["Lohusalık", "Uyku", "Beslenme", "Sağlık"],
                  [("Ayşe", "Kapına çorba bırakıyorum.", "c"), ("Selin", "Uyu sen, alışverişi ben yaparım.", "e"), ("Merve", "Geçecek, yalnız değilsin.", "d")],
                  "1 sokak ötede", ["Eve yeni mi geldiniz?", "Mahallen yanında; anneler el versin."]),
    "dogumgunu": (["Bir yaş pastası,", "nereden alsam?"], "Bir yaş pastası önerisi?",
                  ["Kutlama", "Buluşma", "Atölye", "Gezi"],
                  [("Zeynep", "Fırındaki abla çok güzel yapıyor.", "b"), ("Elif", "Süsleri bizde, ödünç vereyim.", "a"), ("Selin", "Fotoğrafları ben çekerim.", "e")],
                  "önerdi", ["Bir yaş pastası mı lazım?", "Mahallene sor; kutlamayı birlikte kurun."]),
}


# ------------------------------------------------------------------ görüntü
_S = {}


def _hazirla(ad):
    cv2.setNumThreads(1)
    baslik, soru, etiketler, cevaplar, kart_etiket, _ = REELS[ad]
    import sahne_telefon as tel, sahne_pin as pin, sahne_son as son, kur
    Z.YAZI = soru
    tel.CEVAP = cevaplar; tel.ETIKET = kart_etiket
    tel.SAYFA = dict(tel.SAYFA, etiketler=etiketler, liste="Mahallendeki annelerden", bos="Mahallene sor…")
    assert O.yazi_olcu(soru, "nunito", 44, 700)[0] < 590, (ad, soru)
    _S.update(ad=ad, tel=tel, pin=pin, son=son, kur=kur, K=O.DIKEY, baslik=baslik)


def _film_zamani(t):
    return t if t <= TUT else TUT + 0.09 * (1 - np.exp(-(t - TUT) / 0.8))


def kare(i):
    t = i / FPS; K = _S["K"]; tel, pin, son = _S["tel"], _S["pin"], _S["son"]
    tuval = None
    if t < GECIS[1]:
        tf = _film_zamani(t)
        tuval = O.zemin(t, K)
        if pin.ARALIK[0] <= tf < pin.ARALIK[1]: tuval = pin.ciz(tf, K, tuval)
        if tel.ARALIK[0] <= tf < tel.ARALIK[1]: tuval = tel.ciz(tf, K, tuval)
        # başlık: harita üstünde, sessiz izleyene konuyu söyler; telefon yükselirken çekilir
        a = O.cik(O.ara(t, 0.10, 0.50)) * (1 - O.yumusak(O.ara(t, 1.50, 1.95)))
        if a > 0.004:
            B = _S["baslik"]; boyut = 88; adim = 108
            en = max(O.yazi_olcu(m, "serif", boyut)[0] for m in B)
            y0 = 400 - 18 * (1 - O.cik(O.ara(t, 0.10, 0.55))) - 30 * O.yumusak(O.ara(t, 1.50, 1.95))
            O.golge(tuval, K.W / 2 - en / 2 - 56, y0 - 104, K.W / 2 + en / 2 + 56, y0 + adim * (len(B) - 1) + 52, 46, bulanik=26, alfa=0.14 * a, dy=12)
            O.kutu(tuval, K.W / 2 - en / 2 - 56, y0 - 104, K.W / 2 + en / 2 + 56, y0 + adim * (len(B) - 1) + 52, 46, O.BEYAZ, 0.94 * a)
            for n, m in enumerate(B):
                O.yaz(tuval, m, K.W / 2, y0 + adim * n, "serif", boyut, O.YAVRUAGZI_KOYU if n == len(B) - 1 else O.METIN, alfa=a, hiza="orta")
        if t > TUT - 0.2:                                   # kartlar okunurken kamera durmaz: çok yavaş itme
            s = 1 + 0.022 * O.yumusak(O.ara(t, TUT - 0.2, GECIS[1]))
            M = cv2.getRotationMatrix2D((K.W / 2, K.H * 0.56), 0, s)
            tuval = cv2.warpAffine(tuval, M, (K.W, K.H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    if t >= GECIS[0]:
        b = son.ciz(KAPANIS_TF + (t - GECIS[0]), K, O.zemin(t, K))
        tuval = b if tuval is None else O.karistir(tuval, b, O.yumusak(O.ara(t, *GECIS)))
    return O.gren(_S["kur"].son_isleme(tuval), i)


def _is(i): return kare(i).tobytes()


# ------------------------------------------------------------------ ses
def _vo_uret(ad, tohum):
    giris, orta = REELS[ad][5]
    metin = f"[warmly, smiling] {giris} [friendly, inviting] {orta} [softly] Annea."
    body = {"text": metin, "model_id": "eleven_v3", "language_code": "tr", "seed": tohum, "voice_settings": {"stability": 0.5, "similarity_boost": 0.75}}
    req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{LILY}/with-timestamps?output_format=mp3_44100_192",
                                 json.dumps(body).encode(), {"Content-Type": "application/json", "xi-api-key": "proxy-injected"})
    d = json.load(urllib.request.urlopen(req, timeout=180))
    yol = f"{O.KOK}/ses/vo_reels/{ad}_{tohum}.mp3"; os.makedirs(os.path.dirname(yol), exist_ok=True)
    open(yol, "wb").write(base64.b64decode(d["audio_base64"]))
    return yol


def _bolutler(x, sr, esik=0.03, bosluk=0.22):
    n = int(0.01 * sr); e = np.sqrt(np.convolve(x ** 2, np.ones(n) / n, "same")); idx = np.flatnonzero(e > esik * e.max()); out = []; s = p = idx[0]
    for i in idx[1:]:
        if i - p > bosluk * sr: out.append((s, p)); s = i
        p = i
    out.append((s, p)); return out


def ses_kur(ad, vo_yol):
    """Filmin müzik ve efekt izlerinden aynı kurguyu keser, seslendirmeyi oturtur. -14 LUFS, tepe -1,5 dBFS."""
    import soundfile as sf, pyloudnorm as pyln
    from scipy.ndimage import maximum_filter1d, uniform_filter1d
    mz, sr = sf.read(f"{O.KOK}/cikti/ses/muzik.wav", dtype="float32"); fx, _ = sf.read(f"{O.KOK}/cikti/ses/efekt.wav", dtype="float32")
    N = int(SURE * sr); t = np.arange(N) / sr
    def kes(iz, t0): i = int(t0 * sr); p = iz[i:i + N]; return np.pad(p, ((0, N - len(p)), (0, 0)))
    w = np.clip((t - (GECIS[0] - 0.25)) / 0.35, 0, 1)[:, None]                     # filmin başından kapanışına karışım
    son0 = KAPANIS_TF - GECIS[0]
    muzik = kes(mz, 0) * np.cos(w * np.pi / 2) + kes(mz, son0) * np.sin(w * np.pi / 2)
    efekt = kes(fx, 0) * (1 - np.clip((t - 4.42) / 0.08, 0, 1))[:, None] + kes(fx, son0) * (t >= GECIS[0] - 0.05)[:, None]
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", vo_yol, "-f", "f32le", "-ac", "1", "-ar", str(sr), "-"], capture_output=True, check=True)
    x = np.frombuffer(r.stdout, np.float32); B = _bolutler(x, sr)
    if len(B) < 3: raise ValueError(f"{ad}: seslendirme {len(B)} bölüt (3 bekleniyordu)")
    giris = (B[0][0], B[0][1]); annea = B[-1]; orta = (B[1][0], B[-2][1])
    vo = np.zeros(N, np.float32); yer = []; onceki = 0.0
    for (a, b), hedef in ((giris, 0.30), (orta, 2.55), (annea, GECIS[0] + (Z.YAZI_ACILIS - KAPANIS_TF))):
        hedef = max(hedef, onceki + 0.18)
        p = x[max(0, a - int(0.04 * sr)):b + int(0.2 * sr)].copy(); f = int(0.02 * sr); g = int(0.12 * sr)
        p[:f] *= np.linspace(0, 1, f); p[-g:] *= np.linspace(1, 0, g)
        i = int((hedef - 0.04) * sr); p = p[:N - i]; vo[i:i + len(p)] += p
        yer.append((round(hedef, 2), round(hedef + (b - a) / sr, 2))); onceki = hedef + (b - a) / sr
    olcer = pyln.Meter(sr)
    konusma = np.concatenate([x[a:b] for a, b in (giris, orta, annea)])
    vo *= 10 ** ((-16 - olcer.integrated_loudness(konusma)) / 20)
    zarf = uniform_filter1d(maximum_filter1d(np.abs(vo), int(0.25 * sr)), int(0.2 * sr))
    kis = (1 - 0.72 * np.clip(zarf / 0.05, 0, 1))[:, None]                          # seslendirme altında müzik ~11 dB iner
    miks = np.stack([vo, vo], 1) + muzik * kis + efekt * 0.65 * (0.6 + 0.4 * kis)
    f = int(0.25 * sr); miks[-f:] *= (np.linspace(1, 0, f) ** 1.5)[:, None]
    for _ in range(3):
        miks *= 10 ** ((-14 - olcer.integrated_loudness(miks)) / 20)
        tepe = maximum_filter1d(np.abs(miks).max(1), int(0.006 * sr))
        miks *= uniform_filter1d(np.minimum(1, 0.84 / np.maximum(tepe, 1e-9)), int(0.003 * sr))[:, None]
    yol = f"{O.KOK}/cikti/reels/_{ad}.wav"; sf.write(yol, miks, sr, subtype="PCM_24")
    return yol, yer, round(olcer.integrated_loudness(miks), 1), round(20 * np.log10(np.abs(miks).max()), 1)


def uret(ad, ses_yol):
    klasor = f"{O.KOK}/cikti/reels"; son_ad = f"{klasor}/annea_reel_{ad}.mp4"; cikti = f"{klasor}/_gecici_{ad}.mp4"; K = O.DIKEY; n = int(round(SURE * FPS))
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{K.W}x{K.H}", "-r", str(FPS), "-i", "-", "-i", ses_yol,
                           "-c:v", "libx264", "-preset", "slow", "-crf", "21", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
                           "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", "-shortest", cikti], stdin=subprocess.PIPE)
    t0 = time.time()
    with mp.Pool(mp.cpu_count(), initializer=_hazirla, initargs=(ad,)) as h:
        for i, veri in enumerate(h.imap(_is, range(n), chunksize=4)):
            ff.stdin.write(veri)
            if i == int(4.9 * FPS):
                cv2.imwrite(f"{klasor}/annea_reel_{ad}.jpg", cv2.cvtColor(np.frombuffer(veri, np.uint8).reshape(K.H, K.W, 3), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92])
    ff.stdin.close(); ff.wait(); os.replace(cikti, son_ad); cikti = son_ad; print(f"{cikti}  {n} kare, {time.time() - t0:.0f} sn", flush=True)


if __name__ == "__main__":
    arg = [a for a in sys.argv[1:] if a in REELS]
    adlar = arg or list(REELS)
    os.makedirs(f"{O.KOK}/cikti/reels", exist_ok=True)
    if "--kare" in sys.argv:
        ts = [float(x) for x in sys.argv[sys.argv.index("--kare") + 1].split(",")]
        for ad in adlar:
            _hazirla(ad)
            for t in ts: cv2.imwrite(f"/tmp/claude-0/s/699535789069/scratchpad/reel_{ad}_{t:.2f}.png", cv2.cvtColor(kare(int(t * FPS)), cv2.COLOR_RGB2BGR))
        sys.exit()
    for ad in adlar:
        vo = sorted(__import__("glob").glob(f"{O.KOK}/ses/vo_reels/{ad}_*.mp3"))
        vo_yol = vo[-1] if vo else _vo_uret(ad, 1)
        ses_yol, yer, lufs, tepe = ses_kur(ad, vo_yol)
        print(ad, "ses:", yer, lufs, "LUFS", tepe, "dBFS", flush=True)
        if "--ses" not in sys.argv: uret(ad, ses_yol)
