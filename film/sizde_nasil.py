"""“Sizde nasıl?” serisi: yalnızca yazı ve basit çizimle sessiz reels'ler (1080x1920, 30 fps, H.264) ve kapak görselleri.
Kullanım: python3 film/sizde_nasil.py            → üç mp4, üç kapak PNG, bir kontrol görseli (cikti/reels/)
Kurallar: krem zemin, kahverengi yazı, tek vurgu pembe; mint yalnızca kapanış kartında. İlk kare DM Serif Display, diğerleri Outfit.
Her satır tek kare (en çok 3 sn); son 2 sn kapanış kartı. Ses yok."""
import os, re, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CIKTI = f"{KOK}/cikti/reels"
W, H, FPS = 1080, 1920, 30
KREM, KAHVE, PEMBE, MINT, GRI = (0xF8, 0xF2, 0xEA), (0x52, 0x47, 0x40), (0xFD, 0x99, 0x9C), (0x62, 0xAE, 0x98), (0xE4, 0xDF, 0xD9)
BEYAZ = (255, 252, 248)
SERIF, OUTFIT = f"{KOK}/assets/fonts/DMSerifDisplay-Regular.ttf", f"{KOK}/assets/fonts/Outfit[wght].ttf"
ETIKET, SLOGAN, ADRES = "Sizde nasıl?", "Annelik, birlikte daha kolay.", "annea.app"
EN = 880                      # yazı bloğunun en fazla genişliği
KAPANIS = 2.0
VURGU = "Yoruma yazın"

REELS = [
    dict(ad="sizde-nasil-01-whatsapp", kare_sn=2.8, cizim="sohbet", kareler=[
        "Sorunu yazdın. Altına kırk tane günaydın geldi.",
        "Yukarı kaydırdın. Sorun hâlâ orada, cevapsız.",
        "Cevap ertesi gün geldi. Başka bir soruya.",
        "Soru sormak için kurulmamış bir yerde soru kayboluyor.",
        "Sizde nasıl? Yoruma yazın."]),
    dict(ad="sizde-nasil-02-asi-gunu", kare_sn=2.8, cizim="takvim", kareler=[
        "Aşı dün müydü, haftaya mı?",
        "Takvime yazmıştın. Hangi takvime, hatırlamıyorsun.",
        "Eşine sordun. O da sana soracaktı.",
        "Telefon bir gün önce haber verse rahat eder miydin?",
        "Sizin evde takvimi kim tutuyor? Yoruma yazın."]),
    dict(ad="sizde-nasil-03-ilk-hafta", kare_sn=3.0, cizim="kapi", kareler=[
        "Eve geldiğiniz ilk hafta.",
        "Herkes bir şey söyledi. Hepsi birbirinden farklıydı.",
        "Bir şey gerçekten iyi geldi. Onu kimse söylememişti.",
        "O neydi? Yoruma yazın, doğuma hazırlananlar okuyor."]),
]

def font(yol, boyut, agirlik=500):
    f = ImageFont.truetype(yol, int(boyut))
    if yol == OUTFIT: f.set_variation_by_axes([agirlik])
    return f

def satirla(metin, f, en=EN):
    """Cümleleri ayrı paragraf yapar, her paragrafı genişliğe göre böler. Dönüş: paragraf listesi (her biri satır listesi)."""
    out = []
    for cumle in re.findall(r"[^.?]+[.?]", metin):
        satir, satirlar = "", []
        for k in cumle.strip().split(" "):
            dene = (satir + " " + k).strip()
            if f.getlength(dene) <= en or not satir: satir = dene
            else: satirlar.append(satir); satir = k
        satirlar.append(satir)
        if len(satirlar) > 1 and len(satirlar[-1].split()) == 1:          # tek kelimelik son satırı dengele
            onceki = satirlar[-2].split()
            if len(onceki) > 2: satirlar[-2] = " ".join(onceki[:-1]); satirlar[-1] = onceki[-1] + " " + satirlar[-1]
        out.append(satirlar)
    return out

def yazi_katmani(metin, serif, vurgu=False, merkez_y=960, boyut=None, ust_y=None):
    """Saydam katmana ortalı yazı bloğu. Dönüş: (RGBA katman, en geniş satır, blok yüksekliği)."""
    boyut = boyut or (104 if serif else 84)
    while True:
        f = font(SERIF if serif else OUTFIT, boyut, 500); P = satirla(metin, f)
        if sum(len(p) for p in P) <= 6: break
        boyut -= 6
    sy, pa = boyut * 1.22, boyut * 0.62                                    # satır yüksekliği, paragraf arası
    toplam = sum(len(p) for p in P) * sy + (len(P) - 1) * pa
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); y = merkez_y - toplam / 2 if ust_y is None else ust_y; enb = 0
    for i, p in enumerate(P):
        for s in p:
            g = f.getlength(s); enb = max(enb, g)
            d.text((W / 2, y + sy / 2), s, font=f, fill=KAHVE + (255,), anchor="mm")
            if vurgu and VURGU in s:                                       # tek vurgu: "Yoruma yazın" altında pembe çizgi
                x0 = W / 2 - g / 2 + f.getlength(s[:s.index(VURGU)]); x1 = x0 + f.getlength(VURGU)
                d.rounded_rectangle((x0, y + sy * 0.93, x1, y + sy * 0.93 + 10), 5, fill=PEMBE + (255,))
            y += sy
        y += pa
    return im, enb, toplam

def etiket(d, y=300, olcek=1):
    f = font(OUTFIT, 40 * olcek, 600); g = f.getlength(ETIKET); px, h = 34 * olcek, 76 * olcek; cx = W * olcek / 2; y *= olcek
    d.rounded_rectangle((cx - g / 2 - px, y, cx + g / 2 + px, y + h), h / 2, fill=PEMBE)
    d.text((cx, y + h / 2 - 2 * olcek), ETIKET, font=f, fill=KAHVE, anchor="mm")

def taban():
    im = Image.new("RGB", (W, H), KREM); etiket(ImageDraw.Draw(im)); return im

def logo(yukseklik):
    """Resmî yatay logo; yalnızca ölçeklenir, renkler seri paletine eşlenir (yeşil→mint, mercan→pembe)."""
    im = np.asarray(Image.open(f"{KOK}/assets/marka/png/yatay.png").convert("RGBA")).copy()
    kirmizi = (im[..., 0].astype(int) - im[..., 1]) > 40
    im[..., :3] = np.where(kirmizi[..., None], np.array(PEMBE, np.uint8), np.array(MINT, np.uint8))
    im = Image.fromarray(im); return im.resize((round(im.width * yukseklik / im.height), yukseklik), Image.LANCZOS)

def kapanis_karti():
    im = Image.new("RGB", (W, H), KREM); d = ImageDraw.Draw(im); lg = logo(150)
    im.paste(lg, ((W - lg.width) // 2, 760), lg)
    d.text((W / 2, 1010), SLOGAN, font=font(SERIF, 64), fill=KAHVE, anchor="mm")
    d.text((W / 2, 1110), ADRES, font=font(OUTFIT, 44, 500), fill=KAHVE, anchor="mm")
    return im

# ------------------------------------------------------------------ kapak çizimleri (2x çizilir, küçültülür)
S = 2
def _k(*v): return tuple(x * S for x in v)

def ciz_sohbet(d, cx, cy):
    x0, y0, x1, y1 = cx - 300, cy - 380, cx + 300, cy + 380
    d.rounded_rectangle(_k(x0, y0, x1, y1), 44 * S, fill=BEYAZ, outline=KAHVE, width=6 * S)
    d.line(_k(x0 + 6, y0 + 96, x1 - 6, y0 + 96), fill=KAHVE, width=4 * S)
    d.ellipse(_k(x0 + 34, y0 + 26, x0 + 82, y0 + 74), fill=GRI); d.rounded_rectangle(_k(x0 + 100, y0 + 38, x0 + 300, y0 + 62), 12 * S, fill=GRI)
    d.rounded_rectangle(_k(x1 - 330, y0 + 132, x1 - 34, y0 + 232), 36 * S, fill=PEMBE)                # tek pembe soru balonu
    d.text(_k(x1 - 182, y0 + 180), "?", font=font(SERIF, 72 * S), fill=KAHVE, anchor="mm")
    f = font(OUTFIT, 34 * S, 500)
    for i, kay in enumerate([0, 46, 12, 70, 24, 54]):                                              # gri "günaydın" yığını
        y = y0 + 262 + 78 * i; g = 250
        d.rounded_rectangle(_k(x0 + 34 + kay, y, x0 + 34 + kay + g, y + 64), 30 * S, fill=GRI)
        d.text(_k(x0 + 34 + kay + g / 2, y + 30), "günaydın", font=f, fill=KAHVE, anchor="mm")

def ciz_takvim(d, cx, cy):
    x0, y0, x1, y1 = cx - 280, cy - 320, cx + 280, cy + 320
    d.rounded_rectangle(_k(x0, y0, x1, y1), 40 * S, fill=BEYAZ, outline=KAHVE, width=6 * S)
    d.rounded_rectangle(_k(x0, y0, x1, y0 + 130), 40 * S, fill=KAHVE); d.rectangle(_k(x0, y0 + 80, x1, y0 + 130), fill=KAHVE)
    for x in (cx - 150, cx + 150):
        d.rounded_rectangle(_k(x - 16, y0 - 44, x + 16, y0 + 52), 16 * S, fill=KREM, outline=KAHVE, width=6 * S)
    for i in range(1, 4): d.line(_k(x0 + 40, y1 - 40 - 0 * i, x1 - 40, y1 - 40), fill=GRI, width=4 * S)
    d.text(_k(cx, cy + 70), "?", font=font(SERIF, 380 * S), fill=PEMBE, anchor="mm")

def ciz_kapi(d, cx, cy):
    zy = cy + 330                                                                                   # eşik hizası
    d.rounded_rectangle(_k(cx - 230, cy - 380, cx + 150, zy), 10 * S, fill=BEYAZ, outline=KAHVE, width=8 * S)   # kasa ve içerisi
    d.polygon(_k(cx - 226, cy - 376, cx - 30, cy - 316, cx - 30, zy + 50, cx - 226, zy - 4), fill=KREM, outline=KAHVE, width=6 * S)   # açık kapı kanadı
    d.ellipse(_k(cx - 74, cy + 10, cx - 50, cy + 34), fill=KAHVE)
    d.line(_k(cx - 330, zy, cx + 330, zy), fill=KAHVE, width=8 * S)
    bx, by = cx + 60, zy - 8                                                                        # eşikte küçük bebek çantası
    d.arc(_k(bx - 62, by - 190, bx + 62, by - 60), 180, 360, fill=KAHVE, width=8 * S)
    d.rounded_rectangle(_k(bx - 100, by - 130, bx + 100, by), 26 * S, fill=PEMBE, outline=KAHVE, width=6 * S)
    d.rounded_rectangle(_k(bx - 44, by - 78, bx + 44, by - 26), 12 * S, fill=BEYAZ, outline=KAHVE, width=5 * S)

CIZIM = {"sohbet": ciz_sohbet, "takvim": ciz_takvim, "kapi": ciz_kapi}

def kapak(r):
    _, _, th = yazi_katmani(r["kareler"][0], True, boyut=92)
    ust = 960 - (76 + 64 + th + 50 + 760) / 2                      # etiket + başlık + çizim birlikte ortalanır (4:5 kırpımda da görünür)
    b = Image.new("RGB", (W * S, H * S), KREM); d = ImageDraw.Draw(b); etiket(d, ust, S)
    CIZIM[r["cizim"]](d, 540, ust + 76 + 64 + th + 50 + 380); im = b.resize((W, H), Image.LANCZOS)
    k, en, _ = yazi_katmani(r["kareler"][0], True, boyut=92, ust_y=ust + 76 + 64); im.paste(k, (0, 0), k)
    assert ust >= 286 and ust + 76 + 64 + th + 50 + 760 <= 1634, ust   # 4:5 kırpım: y 285–1635
    return im, en

# ------------------------------------------------------------------ video
def yumusak(x): x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)

def uret(r):
    T = taban(); son = kapanis_karti(); ks = r["kare_sn"]; n = len(r["kareler"])
    katman = [yazi_katmani(m, i == 0, vurgu=i == n - 1) for i, m in enumerate(r["kareler"])]
    sure = n * ks + KAPANIS; N = round(sure * FPS); yol = f"{CIKTI}/{r['ad']}.mp4"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-an",
                          "-c:v", "libx264", "-profile:v", "high", "-pix_fmt", "yuv420p", "-crf", "16", "-preset", "slow", "-movflags", "+faststart", yol], stdin=subprocess.PIPE)
    ornek = {}
    def kare(i):
        t = i / FPS
        if t >= n * ks:
            a = yumusak((t - n * ks) / 0.3); return Image.blend(T if a < 1 else son, son, a) if a < 1 else son
        k = int(t // ks); u = t - k * ks
        a = yumusak(u / 0.3) * (1 - yumusak((u - (ks - 0.2)) / 0.2)); kay = round(18 * (1 - yumusak(u / 0.4)))
        im = T.copy(); L = katman[k][0]
        if a < 1: L = L.copy(); L.putalpha(L.getchannel("A").point(lambda v: int(v * a)))
        im.paste(L, (0, kay), L); return im
    for i in range(N): p.stdin.write(kare(i).tobytes())
    p.stdin.close(); assert p.wait() == 0
    secim = sorted(range(n), key=lambda i: -katman[i][1])[:1]                # kontrol: ilk kare, en geniş kare, kapanış
    orta = secim[0] if secim[0] != 0 else sorted(range(1, n), key=lambda i: -katman[i][1])[0]
    return yol, sure, [kare(round((0 * ks + ks / 2) * FPS)), kare(round((orta * ks + ks / 2) * FPS)), kare(N - 5)], [round(k[1]) for k in katman]

if __name__ == "__main__":
    os.makedirs(CIKTI, exist_ok=True); satir = []
    for r in REELS:
        yol, sure, kareler, enler = uret(r); kp, ken = kapak(r); kp.save(f"{CIKTI}/{r['ad']}-kapak.png")
        print(r["ad"], f"{sure:.1f} sn", "satır genişlikleri:", enler, "kapak:", round(ken), "| sınır", EN, flush=True)
        assert max(enler + [ken]) <= EN
        satir.append(np.hstack([np.asarray(k.resize((540, 960), Image.LANCZOS)) for k in kareler + [kp]]))
    Image.fromarray(np.vstack(satir)).save(f"{CIKTI}/sizde-nasil-kontrol.png")
