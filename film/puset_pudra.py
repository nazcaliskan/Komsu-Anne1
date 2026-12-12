"""“Bir puset, dört bebek.” reels'i, pudra–kahve–pembe renklerle (1080x1920, 60 fps). Yalnızca görüntü üretir;
ses reels2'nin "puset" planından gelir (aynı süre, aynı kapanış anı).
Kullanım: python3 film/puset_pudra.py cikti.mp4 [--kare t1,t2,...]"""
import math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sizde_nasil import font, SERIF, OUTFIT, KOK

W, H, FPS = 1080, 1920, 60
SURE, G0 = 14.23, 10.2                                   # reels2.plan("puset") ile aynı
PUDRA, KAHVE, PEMBE, ACIK, SOLUK = (250, 215, 214), (0x52, 0x47, 0x40), (0xFD, 0x99, 0x9C), (255, 249, 245), (140, 112, 108)
AN = [1.45, 2.9, 4.2, 5.6]                               # adların belirdiği anlar (ilk üçü kumaş sesiyle aynı)
ADLAR = ["Ece", "Deniz", "Mira", "senin bebeğin"]

yum = lambda x: (lambda v: v * v * (3 - 2 * v))(min(max(x, 0.0), 1.0))
def asma(x):                                             # hafif aşmalı yerleşme
    x = min(max(x, 0.0), 1.0); c = 1.70158; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2

def logo(yuk):
    """Resmî logo; yalnızca ölçeklenir ve gönderilen görseldeki gibi kahve–pembe renklenir."""
    im = Image.open(f"{KOK}/assets/marka/png/yatay.png").convert("RGBA"); a = np.asarray(im).astype(np.float32)
    t = np.clip((a[..., 0] - a[..., 1] + 32) / 152, 0, 1)[..., None]
    rgb = np.array(KAHVE, np.float32) * (1 - t) + np.array(PEMBE, np.float32) * t
    im = Image.fromarray(np.concatenate([rgb, a[..., 3:]], 2).astype(np.uint8), "RGBA")
    return im.resize((round(im.width * yuk / im.height), yuk), Image.LANCZOS)

def kalp(d, cx, cy, r, renk):
    P = [(cx + r * 16 * math.sin(q) ** 3 / 17, cy - r * (13 * math.cos(q) - 5 * math.cos(2 * q) - 2 * math.cos(3 * q) - math.cos(4 * q)) / 17) for q in np.linspace(0, 2 * math.pi, 80)]
    d.polygon(P, fill=renk)

def puset_hare(k=3):
    """Gönderideki puset: kahve gövde, pembe kalp ve teker göbekleri. 700x560 birimlik kutu, k kat büyük çizilip küçültülür."""
    im = Image.new("RGBA", (700 * k, 560 * k), (0, 0, 0, 0)); d = ImageDraw.Draw(im); u = lambda *v: tuple(x * k for x in v)
    d.rounded_rectangle(u(40, 30, 420, 300), radius=150 * k, fill=KAHVE, corners=(True, False, False, False))
    d.rectangle(u(150, 30, 420, 300), fill=KAHVE); d.rectangle(u(40, 160, 420, 300), fill=KAHVE)
    d.rounded_rectangle(u(18, 228, 486, 302), radius=37 * k, fill=KAHVE)
    d.line([u(462, 252), u(612, 122), u(730, 122)][:2] + [u(690, 122)], fill=KAHVE, width=24 * k, joint="curve")
    d.ellipse(u(678, 110, 702, 134), fill=KAHVE)
    for x in (130, 396):
        d.ellipse(u(x - 52, 318, x + 52, 422), fill=KAHVE); d.ellipse(u(x - 19, 351, x + 19, 389), fill=PEMBE)
    return im.resize((700, 560), Image.LANCZOS)

def yazi(metin, f, renk, en=None, aralik=0, satir=1.25):
    """Metni saydam katmana yazar (isteğe göre sarar); (katman, genişlik, yükseklik)."""
    d = ImageDraw.Draw(Image.new("RGBA", (4, 4)))
    olc = lambda s: d.textlength(s, font=f) + aralik * max(len(s) - 1, 0)
    satirlar = []
    for par in metin.split("\n"):
        s = ""
        for kel in par.split(" "):
            if en and s and olc(s + " " + kel) > en: satirlar.append(s); s = kel
            else: s = (s + " " + kel).strip()
        satirlar.append(s)
    asc, desc = f.getmetrics(); sh = round((asc + desc) * satir); gen = math.ceil(max(olc(s) for s in satirlar)) + 8
    im = Image.new("RGBA", (gen, sh * len(satirlar) + 12), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i, s in enumerate(satirlar):
        if aralik:
            x = 2
            for h in s: d.text((x, i * sh), h, font=f, fill=renk); x += d.textlength(h, font=f) + aralik
        else: d.text((2, i * sh), s, font=f, fill=renk)
    return im, gen, im.height

def koy(kare, katman, x, y, a=1.0):
    if a <= 0.004: return
    if a < 0.996:
        katman = katman.copy(); katman.putalpha(katman.getchannel("A").point(lambda v: int(v * a)))
    kare.alpha_composite(katman, (round(x), round(y)))

# ---- bir kez hazırlananlar
LOGO_UST, LOGO_SON = logo(84), logo(170)
ETIKET = yazi("ELDEN ELE", font(OUTFIT, 30, 600), SOLUK, aralik=7)
PUSET = puset_hare()
B1, B2 = yazi("Bir puset,", font(SERIF, 138), KAHVE), yazi("dört bebek.", font(SERIF, 138), KAHVE)
ALT1 = yazi("Üçü senin mahallende büyüdü.", font(OUTFIT, 46, 400), KAHVE)
ALT2 = yazi("Dördüncüsü için komisyon yok, kargo yok, komşu var.", font(OUTFIT, 46, 400), KAHVE, en=900)
FAD = font(OUTFIT, 44, 600); AD = [yazi(a, FAD, KAHVE) for a in ADLAR]
SLOGAN = yazi("Annelik, birlikte daha kolay.", font(SERIF, 62), KAHVE)
DUGME = yazi("Yakında · annea.app", font(OUTFIT, 46, 600), ACIK)
DIP = yazi("Anneden anneye, elden ele, gönülden gönüle.", font(OUTFIT, 32, 400), SOLUK)
AD_Y = 1040
def ad_x():
    x = 90; X = []
    for i, (_, g, _) in enumerate(AD):
        if i == 3: x += 26
        X.append(x); x += g + (86 if i < 3 else 0)
    return X
ADX = ad_x()

def sahne(t):
    k = Image.new("RGBA", (W, H), PUDRA + (255,)); d = ImageDraw.Draw(k)
    koy(k, LOGO_UST, 90, 215, yum(t / 0.4)); koy(k, ETIKET[0], W - 90 - ETIKET[1], 243, yum((t - 0.15) / 0.4))
    # puset: soldan yuvarlanarak gelir; her el değiştirmede küçük bir sıçrama
    gir = asma(min(t / 1.1, 1.0)) if t < 1.1 else 1.0
    px = -760 + (190 + 760) * gir; py = 395.0; py0 = py
    zip_ = 0.0; nabiz = 0.0
    for a in AN:
        q = (t - a + 0.12) / 0.5
        if 0 < q < 1: zip_ = max(zip_, math.sin(math.pi * q)); nabiz = max(nabiz, math.sin(math.pi * q))
    py -= 34 * zip_; py += 5 * math.sin(t * 2.3)
    # yer gölgesi
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse((px + 60, py0 + 448, px + 560, py0 + 476), fill=(150, 96, 92, int(70 * (1 - 0.45 * zip_))))
    k.alpha_composite(g)
    hare = PUSET if abs(zip_) < 0.02 else PUSET.rotate(-3.2 * zip_, resample=Image.BICUBIC, center=(260, 370))
    koy(k, hare, px, py)
    d = ImageDraw.Draw(k); kalp(d, px + 258, py + 152, 46 * (1 + 0.22 * nabiz), PEMBE)
    # adlar: Ece → Deniz → Mira → senin bebeğin
    for i, (im, gen, yuk) in enumerate(AD):
        a = yum((t - AN[i]) / 0.35); kay = 22 * (1 - asma((t - AN[i]) / 0.45))
        if a <= 0: continue
        if i == 3:
            o = asma((t - AN[i]) / 0.45); cx, cy = ADX[i] + gen / 2, AD_Y + 27; hw, hh = (gen / 2 + 30) * o, 37 * o
            p = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(p).rounded_rectangle((cx - hw, cy - hh, cx + hw, cy + hh), radius=hh, fill=PEMBE + (int(255 * a),)); k.alpha_composite(p)
            koy(k, im, ADX[i], AD_Y, a)
        else: koy(k, im, ADX[i], AD_Y + kay, a)
        if i > 0:                                        # önceki addan gelen ok
            x1 = ADX[i] - (26 if i == 3 else 0) - 22; x0 = x1 - 42; y = AD_Y + 29; u = yum((t - AN[i] + 0.25) / 0.35)
            if u > 0:
                p = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(p); xe = x0 + (x1 - x0) * u; c = SOLUK + (int(255 * u),)
                dd.line([(x0, y), (xe, y)], fill=c, width=5); dd.line([(xe - 13, y - 12), (xe, y), (xe - 13, y + 12)], fill=c, width=5, joint="curve"); k.alpha_composite(p)
    # başlık ve alt metin
    for im, y, t0 in ((B1[0], 1150, 0.30), (B2[0], 1296, 0.60)):
        koy(k, im, 84, y + 30 * (1 - yum((t - t0) / 0.5)), yum((t - t0) / 0.45))
    koy(k, ALT1[0], 88, 1490 + 20 * (1 - yum((t - 6.8) / 0.45)), yum((t - 6.8) / 0.4))
    koy(k, ALT2[0], 88, 1556 + 20 * (1 - yum((t - 7.6) / 0.45)), yum((t - 7.6) / 0.4))
    return k

def kapanis(t):
    """Kapanış kartı: logo, slogan, “Yakında · annea.app” düğmesi."""
    k = Image.new("RGBA", (W, H), PUDRA + (255,)); u = t - G0
    koy(k, LOGO_SON, (W - LOGO_SON.width) / 2, 720 + 26 * (1 - asma((u - 0.2) / 0.6)), yum((u - 0.2) / 0.4))
    koy(k, SLOGAN[0], (W - SLOGAN[1]) / 2, 950 + 18 * (1 - yum((u - 0.55) / 0.5)), yum((u - 0.55) / 0.45))
    a = yum((u - 1.3) / 0.4); o = asma((u - 1.3) / 0.5)
    if a > 0:
        hw, hh = (DUGME[1] / 2 + 62) * o, 60 * o; p = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(p).rounded_rectangle((W / 2 - hw, 1180 - hh, W / 2 + hw, 1180 + hh), radius=hh, fill=KAHVE + (int(255 * a),)); k.alpha_composite(p)
        koy(k, DUGME[0], (W - DUGME[1]) / 2, 1180 - 33, a)
    koy(k, DIP[0], (W - DIP[1]) / 2, 1560, yum((u - 1.9) / 0.5))
    return k

def kare(t):
    if t < G0: return sahne(t).convert("RGB")
    if t < G0 + 0.3: return Image.blend(sahne(t).convert("RGB"), kapanis(t).convert("RGB"), yum((t - G0) / 0.3))
    return kapanis(t).convert("RGB")

if __name__ == "__main__":
    cikti = sys.argv[1]
    if "--kare" in sys.argv:
        T = [float(x) for x in sys.argv[sys.argv.index("--kare") + 1].split(",")]
        s = Image.new("RGB", (360 * len(T), 640))
        for i, t in enumerate(T): s.paste(kare(t).resize((360, 640), Image.LANCZOS), (360 * i, 0))
        s.save(cikti, quality=90); sys.exit()
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-an",
                          "-c:v", "libx264", "-profile:v", "high", "-pix_fmt", "yuv420p", "-crf", "16", "-preset", "medium", "-movflags", "+faststart", cikti], stdin=subprocess.PIPE)
    for n in range(round(SURE * FPS)): p.stdin.write(kare(n / FPS).tobytes())
    p.stdin.close(); p.wait()
