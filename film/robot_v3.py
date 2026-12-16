"""“Robota sorma” v3: aynı marka görünümü, daha canlı kurgu (kelime kelime vuran başlıklar, gerçekçi telefon,
akan sohbet, hızlı kaydırmalı geçişler, hafif kamera hareketi). Resmî logo kendi renkleriyle, yalnızca ölçeklenir.
Ses: mevcut annea_sor_robot.mp4 (vuruşlar 2,35 · 3,4 · 7,0 · 10,3). Kullanım: python3 film/robot_v3.py [--kare t,..]"""
import math, os, subprocess, sys
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from functools import lru_cache
from PIL import ImageFont
from sizde_nasil import SERIF, OUTFIT, KOK
NUNITO = f"{KOK}/assets/fonts/Nunito[wght].ttf"            # uygulamanın yazı tipi
@lru_cache(maxsize=None)
def font(yol, boyut, agirlik=500):
    f = ImageFont.truetype(yol, int(boyut))
    if yol == OUTFIT: f.set_variation_by_axes([agirlik])
    return f
from puset_pudra import yazi, koy, yum, asma

W, H, FPS, SURE, G0 = 1080, 1920, 60, 14.33, 10.3
# Annea marka renkleri (yalnızca bunlar): nane #62AE98, pembe #FD999C, krem #F8F2EA, pudra #FAD7D6, kahve #524740
KREM, MINT, PEMBE, PUDRA, KAHVE = (0xF8, 0xF2, 0xEA), (0x62, 0xAE, 0x98), (0xFD, 0x99, 0x9C), (0xFA, 0xD7, 0xD6), (0x52, 0x47, 0x40)
_k = lambda f: tuple(round(KAHVE[i] * f + KREM[i] * (1 - f)) for i in range(3))   # kahvenin kreme açılan tonu
ADACAYI, BUTON, SEFTALI = MINT, KAHVE, KREM
Z1, Z2, Z3 = PUDRA, MINT, KREM                              # vuruş zeminleri
ACIK, SOLUK, GRI, CIZGI = KREM, _k(0.78), _k(0.5), _k(0.14)
MINT_A, GOVDE = MINT, KAHVE
S = "/tmp/claude-0/s/699535789069/scratchpad"

def resmi(ad, yuk):
    im = Image.open(f"{KOK}/assets/marka/png/{ad}.png").convert("RGBA"); a = np.asarray(im).astype(np.float32)
    t = np.clip((a[..., 0] - a[..., 1] + 32) / 152, 0, 1)[..., None]          # 0: adaçayı, 1: mercan
    rgb = np.array(MINT, np.float32) * (1 - t) + np.array(PEMBE, np.float32) * t
    im = Image.fromarray(np.concatenate([rgb, a[..., 3:]], 2).astype(np.uint8), "RGBA")
    return im.resize((round(im.width * yuk / im.height), yuk), Image.LANCZOS)
LOGO, LOGO_B, IKON_K = resmi("yatay", 58), resmi("yatay", 150), resmi("ikon", 54)

_Y = {}
def Y(m, b, renk=KAHVE, serif=False, ag=400, **kw):
    k = (m, b, renk, serif, ag, tuple(kw.items()))
    if k not in _Y: _Y[k] = yazi(m, font(SERIF, b) if serif else font(OUTFIT, b, ag), renk, **kw)
    return _Y[k]

def kutu(k, x0, y0, x1, y1, r, renk, a=1.0, golge=0.0, cerceve=None, cw=3):
    if a <= 0.004 or x1 <= x0 or y1 <= y0: return
    x0, y0, x1, y1 = map(int, (x0, y0, x1, y1)); pad = 50 if golge else 4
    p = Image.new("RGBA", (x1 - x0 + 2 * pad, y1 - y0 + 2 * pad), (0, 0, 0, 0))
    if golge:
        g = Image.new("RGBA", p.size, (0, 0, 0, 0))
        ImageDraw.Draw(g).rounded_rectangle((pad, pad + 16, pad + x1 - x0, pad + y1 - y0 + 16), radius=r, fill=KAHVE + (int(80 * golge * a),))
        p.alpha_composite(g.filter(ImageFilter.GaussianBlur(20)))
    ImageDraw.Draw(p).rounded_rectangle((pad, pad, pad + x1 - x0, pad + y1 - y0), radius=r, fill=tuple(renk) + (int(255 * a),),
                                        outline=(tuple(cerceve) + (int(255 * a),)) if cerceve else None, width=cw if cerceve else 0)
    k.alpha_composite(p, (x0 - pad, y0 - pad))

def kalp(k, cx, cy, r, renk, a):
    if a <= 0.01: return
    P = [(cx + r * 16 * math.sin(q) ** 3 / 16, cy - r * (13 * math.cos(q) - 5 * math.cos(2 * q) - 2 * math.cos(3 * q) - math.cos(4 * q)) / 16) for q in np.linspace(0, 2 * math.pi, 48)]
    x0, y0 = int(cx - 1.2 * r), int(cy - 1.2 * r); p = Image.new("RGBA", (int(2.4 * r) + 2, int(2.4 * r) + 2), (0, 0, 0, 0))
    ImageDraw.Draw(p).polygon([(x - x0, y - y0) for x, y in P], fill=tuple(renk) + (int(255 * a),)); k.alpha_composite(p, (x0, y0))

# ------------------------------------------------ kelime kelime vuran başlık (isteğe bağlı fosforlu kalem)
def vuran(k, t, satirlar, t0, cy, b, vurgu=None, mrenk=PEMBE, ara=0.09, hizala="orta", x_sol=90):
    """satirlar: [[kelime,...],...]; vurgu: vurgulanacak kelime (fosforlu kalem arkadan süpürür)."""
    f = font(SERIF, b); d = ImageDraw.Draw(Image.new("RGBA", (4, 4))); bosluk = d.textlength(" ", font=f)
    n = 0; lh = b * 1.08; y_ilk = cy - (len(satirlar) - 1) * lh / 2
    for si, sat in enumerate(satirlar):
        gen = sum(d.textlength(w, font=f) for w in sat) + bosluk * (len(sat) - 1)
        x = (W - gen) / 2 if hizala == "orta" else x_sol; y = y_ilk + si * lh
        for w in sat:
            u = (t - t0 - ara * n) / 0.32; n += 1; ww = d.textlength(w, font=f)
            if u > 0:
                if vurgu and w.strip(",.") == vurgu:
                    um = yum((u - 0.6) / 0.9)
                    if um > 0: kutu(k, x - 10, y - b * 0.18, x - 10 + (ww + 20) * um, y + b * 0.42, 10, mrenk, 1.0)
                L = Y(w, b, serif=True); s = 1.0 + 0.35 * (1 - asma(min(u, 1))); a = yum(u * 1.4)
                if abs(s - 1) > 0.003:
                    im = L[0].resize((max(1, int(L[0].width * s)), max(1, int(L[0].height * s))), Image.BICUBIC)
                    koy(k, im, x + ww / 2 - im.width / 2 + 2 * (s - 1), y - im.height / 2 + 6, a)
                else: koy(k, L[0], x - 2, y - L[0].height / 2 + 6, a)
            x += ww + bosluk

def etiket_hap(k, metin, cx, cy, u, renk=ACIK, yr=KAHVE, b=34, rot=0):
    if u <= 0: return
    L = Y(metin, b, yr, ag=600); o = asma(min(u, 1)); a = yum(u * 2)
    p = Image.new("RGBA", (L[1] + 120, int(b * 2.4) + 60), (0, 0, 0, 0)); w, h = L[1] + 64, int(b * 1.9)
    kutu(p, 30, 22, 30 + w, 22 + h, h // 2, renk, 1.0, golge=0.5); p.alpha_composite(L[0], (62, 22 + (h - L[2]) // 2 + 3))
    s = 0.6 + 0.4 * o; p = p.resize((max(1, int(p.width * s)), max(1, int(p.height * s))), Image.BICUBIC)
    if rot: p = p.rotate(rot, expand=True, resample=Image.BICUBIC)
    koy(k, p, cx - p.width / 2, cy - p.height / 2, a)

# ------------------------------------------------ telefon
TW, TH, TR = 640, 1300, 92            # gövde
SW, SH = TW - 36, TH - 36
def telefon(ekran, saat="23:40"):
    """ekran: SWxSH RGBA; gövde + çentik + durum çubuğu + cam parlaması."""
    g = Image.new("RGBA", (TW + 120, TH + 120), (0, 0, 0, 0)); gol = Image.new("RGBA", g.size, (0, 0, 0, 0))
    ImageDraw.Draw(gol).rounded_rectangle((60, 90, 60 + TW, 90 + TH), radius=TR, fill=KAHVE + (90,)); g.alpha_composite(gol.filter(ImageFilter.GaussianBlur(28)))
    d = ImageDraw.Draw(g); d.rounded_rectangle((60, 60, 60 + TW, 60 + TH), radius=TR, fill=GOVDE + (255,))
    d.rounded_rectangle((63, 63, 57 + TW, 57 + TH), radius=TR - 3, outline=_k(0.6) + (255,), width=2)
    m = Image.new("L", (SW, SH), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, SW - 1, SH - 1), radius=TR - 18, fill=255)
    sc = ekran.copy(); sd = ImageDraw.Draw(sc)
    sd.rounded_rectangle((SW / 2 - 92, 22, SW / 2 + 92, 74), radius=26, fill=KAHVE + (255,))
    st = Y(saat, 28, KAHVE, ag=600); sc.alpha_composite(st[0], (58, 30))
    for i in range(4): sd.rounded_rectangle((SW - 150 + i * 12, 52 - 6 - i * 5, SW - 143 + i * 12, 52), radius=2, fill=KAHVE + (255,))
    sd.rounded_rectangle((SW - 92, 34, SW - 50, 54), radius=6, outline=KAHVE + (255,), width=2); sd.rounded_rectangle((SW - 88, 38, SW - 62, 50), radius=3, fill=KAHVE + (255,))
    g.paste(sc, (78, 78), m)
    par = Image.new("RGBA", g.size, (0, 0, 0, 0)); ImageDraw.Draw(par).polygon([(78, 78), (78 + SW * 0.55, 78), (78, 78 + SH * 0.38)], fill=KREM + (22,)); g.alpha_composite(par)
    return g

def balon(sc, metin, y, sag, renk, yr=KAHVE, b=30, en=400, a=1.0, dy=0):
    B = yazi(metin, font(OUTFIT, b, 500), yr, en=en, satir=1.3); w, h = B[1] + 44, B[2] + 26
    x = SW - 30 - w if sag else 30
    kutu(sc, x, y + dy, x + w, y + h + dy, 26, renk, a); koy(sc, B[0], x + 20, y + 15 + dy, a); return h

# ---- ekran 1: asistan, akan genel liste
MADDE = ["Konum", "Ücret", "Kadro", "Hijyen", "Güvenlik", "Beslenme", "Eğitim programı", "Fiziki koşullar", "Oyun alanı", "Servis", "Veli iletişimi", "Sağlık hizmeti"]
def ekran1(t):
    sc = Image.new("RGBA", (SW, SH), ACIK + (255,)); d = ImageDraw.Draw(sc)
    gri = 1 - 0.6 * yum((t - 2.35) / 0.4)
    y = 96; kutu(sc, 30, y, 92, y + 62, 18, KAHVE)
    for dx in (18, 42): kutu(sc, 30 + dx - 5, y + 24, 30 + dx + 5, y + 36, 5, ACIK)
    koy(sc, Y("Asistan", 32, KAHVE, ag=600)[0], 110, y + 2); koy(sc, Y("Yapay zekâ sohbeti", 22, GRI)[0], 110, y + 40)
    d.line((30, y + 92, SW - 30, y + 92), fill=CIZGI + (255,), width=2)
    sk = 0                                                   # liste aktıkça yukarı kayma
    uq = yum((t - 0.55) / 0.3)
    akis = Image.new("RGBA", (SW, 2400), (0, 0, 0, 0))
    h1 = balon(akis, "Kreş seçerken neye bakmalıyım?", 20, True, PEMBE, a=uq, dy=20 * (1 - uq)) if uq > 0 else 60
    yy = 20 + h1 + 24
    if t > 0.95:
        if t < 1.15:
            for i in range(3):
                o = 0.5 + 0.5 * math.sin(t * 10 - i); kutu(akis, 50 + i * 26, yy + 30 - 5 * o, 66 + i * 26, yy + 46 - 5 * o, 8, GRI)
        else:
            B = yazi("Kreş seçerken dikkat edilmesi gereken genel maddeler şunlardır:", font(OUTFIT, 28, 400), SOLUK, en=480, satir=1.3)
            koy(akis, B[0], 40, yy); yy += B[2] + 10
            n = min(len(MADDE), int((t - 1.2) / 0.095) + 1)
            for i in range(n):
                koy(akis, Y(f"{i + 1}.  {MADDE[i]}", 30, SOLUK)[0], 40, yy); yy += 46
            koy(akis, Y("…", 30, SOLUK)[0], 40, yy)
            sk = max(0, yy + 60 - (SH - 200))
    gor = akis.crop((0, int(sk), SW, int(sk) + SH - 200)); sc.alpha_composite(gor, (0, 200))
    if gri < 0.999:
        g = sc.convert("L").convert("RGBA"); sc = Image.blend(g, sc, gri)
    return sc

# ---- ekran 2: Annea, Reyhan'ın cevabı
def ekran2(t):
    sc = Image.new("RGBA", (SW, SH), ACIK + (255,)); d = ImageDraw.Draw(sc); y = 96
    kutu(sc, 30, y, 94, y + 64, 32, PUDRA); R = Y("R", 36, KAHVE, serif=True); koy(sc, R[0], 62 - R[1] / 2, y + 32 - R[2] / 2 + 3)
    koy(sc, Y("Reyhan", 32, KAHVE, ag=600)[0], 112, y + 2); koy(sc, Y("2 sokak ötede · kızı 4 yaşında", 22, SOLUK)[0], 112, y + 40)
    d.line((30, y + 92, SW - 30, y + 92), fill=CIZGI + (255,), width=2)
    koy(sc, Y("Beşiktaş · 0–6 yaş", 22, GRI, ag=500)[0], SW / 2 - Y("Beşiktaş · 0–6 yaş", 22, GRI, ag=500)[1] / 2, 216)
    y = 270
    u = yum((t - 3.85) / 0.3)
    if u > 0: y += balon(sc, "Yarın kreş kapalı, bilen var mı?", y, True, PEMBE, a=u, dy=16 * (1 - u)) + 18
    if 4.2 < t < 4.6:
        for i in range(3):
            o = 0.5 + 0.5 * math.sin(t * 10 - i); kutu(sc, 50 + i * 26, y + 26 - 5 * o, 66 + i * 26, y + 42 - 5 * o, 8, GRI)
    u = yum((t - 4.6) / 0.3)
    if u > 0: y += balon(sc, "Bizim kreşin yarın açık günü var.", y, False, MINT_A, a=u, dy=16 * (1 - u)) + 12
    u = yum((t - 5.05) / 0.3)
    if u > 0: y += balon(sc, "Birlikte gidelim mi? Seni de tanıştırırım.", y, False, MINT_A, a=u, dy=16 * (1 - u)) + 18
    u = yum((t - 5.75) / 0.3)
    if u > 0:
        h = balon(sc, "Harika! 10'da kapıdayım.", y, True, PEMBE, a=u, dy=16 * (1 - u))
        for i, (dx, sp) in enumerate([(-40, 1.0), (10, 1.25), (55, 0.85), (-5, 1.1)]):      # süzülen kalpler
            v = (t - 5.95 - 0.12 * i) / 0.9
            if 0 < v < 1: kalp(sc, SW - 120 + dx, y - 10 - 260 * v * sp, 16 + 6 * (i % 2), PEMBE, (1 - v) * yum(v * 4))
    # alt yazma çubuğu
    kutu(sc, 30, SH - 150, SW - 30, SH - 84, 33, PUDRA); koy(sc, Y("Mesaj yaz…", 26, GRI)[0], 60, SH - 134)
    return sc

# ------------------------------------------------ sahneler
def ust(k, t, bg):
    kutu(k, 70, 128, 70 + LOGO.width + 44, 128 + 82, 41, ACIK, 1.0, golge=0.25); koy(k, LOGO, 92, 140)
    E = Y("SOR", 26, KAHVE, ag=700, aralik=6); kutu(k, W - 70 - E[1] - 52, 142, W - 70, 196, 27, ACIK, 1.0, golge=0.25); koy(k, E[0], W - 70 - E[1] - 26, 152)

def kamera(k, t, t0, t1):                                   # yavaş yakınlaşma ve hafif salınım
    u = (t - t0) / (t1 - t0); s = 1.0 + 0.035 * u
    im = k.resize((int(W * s), int(H * s)), Image.BICUBIC)
    ox = (im.width - W) / 2 + 6 * math.sin(t * 0.9); oy = (im.height - H) / 2 + 5 * math.sin(t * 0.7 + 1)
    return im.crop((int(ox), int(oy), int(ox) + W, int(oy) + H))

def sahne1(t):
    k = Image.new("RGBA", (W, H), Z1 + (255,))
    vuran(k, t, [["Kreşi"], ["robota", "sordun."]], 0.05, 420, 128, vurgu="robota")
    ut = asma((t - 0.3) / 0.6); ph = telefon(ekran1(t)); y = 640 + 500 * (1 - ut)
    koy(k, ph, W / 2 - ph.width / 2, y, yum((t - 0.3) / 0.3))
    if t > 1.3:
        n = min(12, int((t - 1.2) / 0.095) + 1); etiket_hap(k, f"{n} genel madde", 870, 900, (t - 1.35) / 0.35, ACIK, b=30, rot=4)
    etiket_hap(k, "Hiçbiri senin mahallen değil.", W / 2, 1290, (t - 2.35) / 0.35, BUTON, ACIK, b=40, rot=-3)
    return kamera(k, t, 0, 3.4)

def sahne2(t):
    k = Image.new("RGBA", (W, H), MINT + (255,))
    vuran(k, t, [["Bir", "de"], ["Reyhan'a", "sor."]], 3.45, 420, 128, vurgu="Reyhan'a", mrenk=PEMBE)
    ut = asma((t - 3.6) / 0.6); ph = telefon(ekran2(t), "23:42"); y = 640 + 500 * (1 - ut)
    koy(k, ph, W / 2 - ph.width / 2, y, yum((t - 3.6) / 0.3))
    etiket_hap(k, "2 sokak ötede", 205, 980, (t - 4.75) / 0.35, ACIK, b=30, rot=-4)
    etiket_hap(k, "Deneyimle cevap", 870, 1160, (t - 5.2) / 0.35, PUDRA, b=30, rot=4)
    return kamera(k, t, 3.4, 7.0)

def sahne3(t):
    k = Image.new("RGBA", (W, H), Z3 + (255,))
    vuran(k, t, [["Deneyen", "anne,"], ["bir", "sokak", "ötede."]], 7.05, 640, 118, vurgu="sokak", mrenk=PEMBE, ara=0.07)
    u = yum((t - 8.15) / 0.4)
    if u > 0:
        L = Y("Robota değil, komşuna sor.", 50, KAHVE, ag=600); koy(k, L[0], (W - L[1]) / 2, 870 + 20 * (1 - u), u)
    uc = (t - 8.9) / 0.45
    if uc > 0:
        L = Y("Yakında · annea.app", 42, ACIK, ag=600); o = asma(min(uc, 1)); a = yum(uc * 1.6)
        hw, hh = (L[1] / 2 + 60) * (0.8 + 0.2 * o), 58 * (0.8 + 0.2 * o)
        pv = ((t - 9.3) % 1.1) / 1.1 if t > 9.3 else -1                    # nabız halkası
        if pv >= 0: kutu(k, W / 2 - hw - 26 * pv, 1100 - hh - 26 * pv, W / 2 + hw + 26 * pv, 1100 + hh + 26 * pv, int(hh + 26 * pv), PEMBE, 0.5 * (1 - pv))
        kutu(k, W / 2 - hw, 1100 - hh, W / 2 + hw, 1100 + hh, int(hh), BUTON, a, golge=0.6); koy(k, L[0], (W - L[1]) / 2, 1100 - L[2] / 2 + 3, a)
    for i, (x, y, r, t0) in enumerate([(170, 420, 26, 7.5), (900, 470, 20, 7.7), (140, 1000, 18, 8.0), (930, 960, 28, 7.9)]):
        v = asma((t - t0) / 0.5)
        if v > 0: kalp(k, x, y + 6 * math.sin(t * 2 + i), r * v, PEMBE if i % 2 == 0 else MINT, yum((t - t0) / 0.3))
    return kamera(k, t, 7.0, 10.3)

SLOGAN = Y("Annelik, birlikte daha kolay.", 58, serif=True); DIP = Y("Anneden anneye, elden ele, gönülden gönüle.", 30, SOLUK)
def kapanis(t):
    k = Image.new("RGBA", (W, H), KREM + (255,)); u = t - G0
    koy(k, LOGO_B, (W - LOGO_B.width) / 2, 700 + 24 * (1 - asma((u - 0.15) / 0.6)), yum((u - 0.15) / 0.4))
    koy(k, SLOGAN[0], (W - SLOGAN[1]) / 2, 930 + 16 * (1 - yum((u - 0.55) / 0.5)), yum((u - 0.55) / 0.45))
    uc = (u - 1.25) / 0.45
    if uc > 0:
        L = Y("Yakında · annea.app", 40, ACIK, ag=600); o = asma(min(uc, 1)); a = yum(uc * 1.6); hw, hh = (L[1] / 2 + 56) * (0.85 + 0.15 * o), 54 * (0.85 + 0.15 * o)
        kutu(k, W / 2 - hw, 1160 - hh, W / 2 + hw, 1160 + hh, int(hh), BUTON, a, golge=0.6); koy(k, L[0], (W - L[1]) / 2, 1160 - L[2] / 2 + 3, a)
    koy(k, DIP[0], (W - DIP[1]) / 2, 1440, yum((u - 1.9) / 0.5))
    return k

def bulanik_x(im, r):
    if r < 1: return im
    a = np.asarray(im).astype(np.float32); c = np.cumsum(np.pad(a, ((0, 0), (r + 1, r), (0, 0)), mode="edge"), axis=1)
    return Image.fromarray(((c[:, 2 * r + 1:] - c[:, :-2 * r - 1]) / (2 * r + 1)).clip(0, 255).astype(np.uint8))

def gecis(A, B, u):                                          # hızlı kaydırma + yatay hareket bulanıklığı
    e = u * u * (3 - 2 * u); hiz = math.sin(math.pi * u)
    k = Image.new("RGB", (W, H)); dx = int(W * e)
    k.paste(A.convert("RGB"), (-dx, 0)); k.paste(B.convert("RGB"), (W - dx, 0))
    return bulanik_x(k, int(40 * hiz))

def kare(t):
    for (ts, A, Bf) in ((3.4, sahne1, sahne2), (7.0, sahne2, sahne3)):
        if ts - 0.17 <= t < ts + 0.17:
            k = gecis(A(min(t, ts - 0.01)), Bf(max(t, ts)), (t - ts + 0.17) / 0.34); d = Image.new("RGBA", (W, H)); d.paste(k); ust(d, t, None); return d.convert("RGB")
    if t >= G0 + 0.3: return kapanis(t).convert("RGB")
    k = sahne1(t) if t < 3.4 else sahne2(t) if t < 7.0 else sahne3(t)
    ust(k, t, None)
    if t > G0: return Image.blend(k.convert("RGB"), kapanis(t).convert("RGB"), yum((t - G0) / 0.3))
    return k.convert("RGB")

def _kare(n): return kare(n / FPS).tobytes()

if __name__ == "__main__":
    if "--kare" in sys.argv:
        T = [float(x) for x in sys.argv[sys.argv.index("--kare") + 1].split(",")]
        s = Image.new("RGB", (360 * len(T), 640))
        for i, t in enumerate(T): s.paste(kare(t).resize((360, 640), Image.LANCZOS), (360 * i, 0))
        s.save(f"{S}/robot_v3.jpg", quality=90); sys.exit()
    eski, cikti = f"{KOK}/cikti/reels/annea_sor_robot.mp4", f"{KOK}/cikti/reels/annea_sor_robot_v3.mp4"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", eski,
                          "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-profile:v", "high", "-pix_fmt", "yuv420p", "-crf", "16", "-preset", "medium",
                          "-c:a", "copy", "-shortest", "-movflags", "+faststart", cikti], stdin=subprocess.PIPE)
    with Pool(os.cpu_count()) as pool:
        for b in pool.imap(_kare, range(round(SURE * FPS)), chunksize=6): p.stdin.write(b)
    p.stdin.close(); p.wait()
    kare(2.9).save(cikti.replace(".mp4", "_kapak.jpg"), quality=92)
