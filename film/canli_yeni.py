"""Yeni konseptler, “Robota sorma v3” kurgusuyla: anlar, gun, hangisi, nasil, haftasonu.
Üç vuruş (0–3,4 krem · 3,4–7,0 mint · 7,0–10,3 pudra) + kapanış. Ses reels2.ses_kur ile her reels için ayrı kurulur.
Kullanım: python3 film/canli_yeni.py [ad ...] [--kare t1,t2,...]"""
import math, os, subprocess, sys
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import robot_v3 as R
from robot_v3 import (W, H, FPS, G0, KREM, MINT, PEMBE, PUDRA, KAHVE, ACIK, SOLUK, GRI, CIZGI, MINT_A, KOK, S,
                      Y, kutu, kalp, vuran, etiket_hap, telefon, balon, kamera, kapanis, gecis, LOGO, SW, SH)
from puset_pudra import yazi, koy, yum, asma
from robot_v3 import font, OUTFIT, SERIF

def ust(k, etiket):
    kutu(k, 70, 128, 70 + LOGO.width + 44, 210, 41, ACIK, 1.0, golge=0.25); koy(k, LOGO, 92, 140)
    E = Y(etiket, 26, KAHVE, ag=700, aralik=6); kutu(k, W - 70 - E[1] - 52, 142, W - 70, 196, 27, ACIK, 1.0, golge=0.25); koy(k, E[0], W - 70 - E[1] - 26, 152)

def not_kart(k, metin, cx, cy, u, rot=0, renk=ACIK, b=46, en=700, alt=None):
    """Hafif dönük, gölgeli kâğıt kart; alttan gelip yerleşir."""
    if u <= 0: return
    L = yazi(metin, font(SERIF, b), KAHVE, en=en, satir=1.12); A = Y(alt, 28, SOLUK, ag=500) if alt else None
    w = max(L[1], A[1] if A else 0) + 110; h = L[2] + (A[2] + 14 if A else 0) + 90
    p = Image.new("RGBA", (w + 120, h + 120), (0, 0, 0, 0)); kutu(p, 60, 50, 60 + w, 50 + h, 30, renk, 1.0, golge=0.9)
    p.alpha_composite(L[0], (60 + 55, 50 + 45))
    if A: p.alpha_composite(A[0], (60 + 57, 50 + 45 + L[2] + 10))
    o = asma(min(u, 1)); s = 0.82 + 0.18 * o
    p = p.resize((int(p.width * s), int(p.height * s)), Image.BICUBIC).rotate(rot * o, expand=True, resample=Image.BICUBIC)
    koy(k, p, cx - p.width / 2, cy - p.height / 2 + 120 * (1 - o), yum(u * 2.2))

def cta(k, t, t0, cy=1120, metin="Yakında · annea.app"):
    uc = (t - t0) / 0.45
    if uc <= 0: return
    L = Y(metin, 42, ACIK, ag=600); o = asma(min(uc, 1)); a = yum(uc * 1.6); hw, hh = (L[1] / 2 + 60) * (0.8 + 0.2 * o), 58 * (0.8 + 0.2 * o)
    pv = ((t - t0 - 0.4) % 1.1) / 1.1 if t > t0 + 0.4 else -1
    if pv >= 0: kutu(k, W / 2 - hw - 26 * pv, cy - hh - 26 * pv, W / 2 + hw + 26 * pv, cy + hh + 26 * pv, int(hh + 26 * pv), PEMBE, 0.5 * (1 - pv))
    kutu(k, W / 2 - hw, cy - hh, W / 2 + hw, cy + hh, int(hh), R.BUTON, a, golge=0.6); koy(k, L[0], (W - L[1]) / 2, cy - L[2] / 2 + 3, a)

def alt_satir(k, t, t0, metin, cy, b=48):
    u = yum((t - t0) / 0.4)
    if u > 0: L = Y(metin, b, KAHVE, ag=600); koy(k, L[0], (W - L[1]) / 2, cy - L[2] / 2 + 20 * (1 - u), u)

def kalpler(k, t, t0):
    for i, (x, y, r, d) in enumerate([(170, 420, 26, 0.5), (900, 470, 20, 0.7), (140, 1000, 18, 1.0), (930, 960, 28, 0.9)]):
        v = asma((t - t0 - d) / 0.5)
        if v > 0: kalp(k, x, y + 6 * math.sin(t * 2 + i), r * v, PEMBE if i % 2 == 0 else ACIK, yum((t - t0 - d) / 0.3))

def zemin(r): return Image.new("RGBA", (W, H), r + (255,))
def tel(k, ekran, t, t0, saat="09:30", y0=640):
    ut = asma((t - t0) / 0.6); ph = telefon(ekran, saat); koy(k, ph, W / 2 - ph.width / 2, y0 + 500 * (1 - ut), yum((t - t0) / 0.3))

# =========================================================== 1) Bunu sadece anneler anlar
def anlar(t, v):
    if v == 0:
        k = zemin(KREM); vuran(k, t, [["Bunu", "sadece"], ["anneler", "anlar."]], 0.05, 430, 128, vurgu="anneler")
        not_kart(k, "Uyudu.\nKimse nefes almasın.", W / 2, 960, (t - 0.9) / 0.5, -3)
        not_kart(k, "Kahve üçüncü kez\nısıtıldı.", W / 2 + 40, 1230, (t - 1.9) / 0.5, 4, PUDRA)
        return k
    if v == 1:
        k = zemin(MINT)
        for i, (m, r, rot) in enumerate([("“5 dakika” demek,\n40 dakika demek.", ACIK, -4), ("Ev sessizse\nbir şey oluyor.", PUDRA, 3),
                                         ("Tek çorap. Diğeri?\nKimse bilmiyor.", ACIK, -2)]):
            not_kart(k, m, W / 2 + (-30, 40, -10)[i], 520 + 330 * i, (t - 3.55 - 0.85 * i) / 0.5, rot, r)
        return k
    k = zemin(PUDRA); vuran(k, t, [["Seni", "anlayan"], ["biri", "hep", "var."]], 7.05, 600, 118, vurgu="anlayan", ara=0.07)
    alt_satir(k, t, 8.1, "Mahallendeki anneler Annea'da.", 870); cta(k, t, 8.9, 1080); kalpler(k, t, 7.0); return k

# =========================================================== 2) Bir günde kaç soru
SORULAR = [("07:10", "Kahvaltıya ne versem?"), ("09:30", "Bu parkta salıncak boş mu?"), ("13:00", "Öğle uykusu kaçtı, ne yapsam?"),
           ("16:45", "Cumartesi bakıcı bulunur mu?"), ("20:30", "Kreşin servisi var mı?")]
def gun(t, v):
    if v == 0:
        k = zemin(KREM); vuran(k, t, [["Bugün", "aklından"], ["kaç", "soru", "geçti?"]], 0.05, 420, 112, vurgu="soru")
        for i, (s_, q) in enumerate(SORULAR):
            u = yum((t - 0.8 - 0.45 * i) / 0.35)
            if u <= 0: continue
            y = 700 + 150 * i; x = 120 + 30 * (1 - u)
            kutu(k, 96, y + 10, 104, y + 150, 4, CIZGI, u)
            kutu(k, 82, y + 18, 118, y + 54, 18, PEMBE, u)
            koy(k, Y(s_, 30, SOLUK, ag=600)[0], x + 30, y + 14, u)
            koy(k, Y(q, 42, KAHVE, ag=500)[0], x + 30, y + 58, u)
        n = sum(1 for i in range(5) if t > 0.8 + 0.45 * i); etiket_hap(k, f"{n} soru", 890, 640, (t - 0.9) / 0.35, PUDRA, b=34, rot=4)
        return k
    if v == 1:
        k = zemin(MINT); vuran(k, t, [["Hepsini", "tek"], ["yere", "sor."]], 3.45, 420, 128, vurgu="tek", mrenk=PEMBE)
        def ek(tt):
            sc = Image.new("RGBA", (SW, SH), ACIK + (255,)); koy(sc, Y("Beşiktaş · 0–6 yaş", 30, KAHVE, ag=600)[0], 40, 100)
            koy(sc, Y("Mahalle akışı", 22, GRI)[0], 40, 142); ImageDraw.Draw(sc).line((30, 186, SW - 30, 186), fill=CIZGI + (255,), width=2)
            y = 210
            for i, (s_, q) in enumerate(SORULAR[1:]):
                u = yum((tt - 3.8 - 0.35 * i) / 0.3)
                if u <= 0: continue
                kutu(sc, 26, y, SW - 26, y + 170, 24, (246, 241, 235), u)
                koy(sc, Y(q, 28, KAHVE, ag=500)[0], 50, y + 24, u); koy(sc, Y(s_, 22, GRI)[0], 50, y + 68, u)
                c = min(3, max(0, int((tt - 4.4 - 0.35 * i) / 0.25) + 1)) if tt > 4.4 + 0.35 * i else 0
                if c: kutu(sc, 50, y + 108, 230, y + 150, 21, MINT_A, u); koy(sc, Y(f"{c} komşu cevap", 22, KAHVE, ag=600)[0], 66, y + 116, u)
                y += 190
            return sc
        tel(k, ek(t), t, 3.6, "20:31"); return k
    k = zemin(PUDRA); vuran(k, t, [["Günün", "her", "saati,"], ["mahallen", "yanında."]], 7.05, 600, 112, vurgu="mahallen", ara=0.07)
    alt_satir(k, t, 8.1, "Sor; deneyen anne cevaplasın.", 870); cta(k, t, 8.9, 1080); kalpler(k, t, 7.0); return k

# =========================================================== 3) Sen hangi annesin?
TIP = [("A", "Gece kuşu", "Gece 3'te bile\ncevap veren var."), ("B", "Liste annesi", "Bakıcı, temizlik:\ntek düğme."),
       ("C", "Park müdavimi", "Cumartesi\nbuluşması hazır."), ("D", "Soru makinesi", "Deneyen anne\nbir sokak ötede.")]
def hangisi(t, v):
    if v == 2:
        k = zemin(PUDRA); vuran(k, t, [["Hangisi", "sensin?"]], 7.05, 560, 124, vurgu="sensin?", ara=0.08)
        alt_satir(k, t, 7.8, "Yorumda harfini yaz.", 720, 52)
        for i, (h, ad, _) in enumerate(TIP):
            u = asma(min(max((t - 8.1 - 0.1 * i) / 0.4, 0), 1))
            if u > 0:
                cx = 255 + 190 * i; kutu(k, cx - 70 * u, 900 - 70 * u, cx + 70 * u, 900 + 70 * u, int(70 * u), ACIK, 1, golge=0.5)
                L = Y(h, 60, KAHVE, serif=True); koy(k, L[0], cx - L[1] / 2, 900 - L[2] / 2 + 4, yum((t - 8.2 - 0.1 * i) / 0.2))
        cta(k, t, 9.0, 1140); return k
    k = zemin(KREM if v == 0 else MINT)
    if v == 0: vuran(k, t, [["Sen", "hangi"], ["annesin?"]], 0.05, 420, 132, vurgu="annesin?")
    else: vuran(k, t, [["Annea'da", "hepsine"], ["yer", "var."]], 3.45, 420, 116, vurgu="hepsine", mrenk=PEMBE)
    for i, (h, ad, ac) in enumerate(TIP):
        cx, cy = (300, 780) if i == 0 else (780, 780) if i == 1 else (300, 1210) if i == 2 else (780, 1210)
        u = (t - (0.8 if v == 0 else 3.6) - 0.18 * i) / 0.4
        if u <= 0: continue
        o = asma(min(u, 1)); w, hh = 205 * o, 190 * o
        kutu(k, cx - w, cy - hh, cx + w, cy + hh, 36, ACIK, yum(u * 2), golge=0.8)
        kutu(k, cx - w + 34, cy - hh + 34, cx - w + 110, cy - hh + 110, 38, PEMBE if i % 2 == 0 else PUDRA, yum(u * 2))
        L = Y(h, 46, KAHVE, serif=True); koy(k, L[0], cx - w + 72 - L[1] / 2, cy - hh + 72 - L[2] / 2 + 4, yum(u * 2))
        koy(k, Y(ad, 44, KAHVE, serif=True)[0], cx - w + 36, cy - hh + 140, yum(u * 2))
        if v == 1:
            B = yazi(ac, font(OUTFIT, 30, 500), SOLUK, satir=1.25); koy(k, B[0], cx - w + 38, cy - hh + 215, yum((t - 4.2 - 0.18 * i) / 0.4))
    return k

# =========================================================== 4) 3 adımda Annea
def nasil(t, v):
    if v == 2:
        k = zemin(PUDRA); vuran(k, t, [["Sana", "uygun", "grup,"], ["hazır."]], 7.05, 560, 120, vurgu="hazır.", ara=0.07)
        u = yum((t - 7.8) / 0.45)
        if u > 0:
            y = 760 + 40 * (1 - u); kutu(k, 120, y, 960, y + 220, 36, ACIK, u, golge=0.8)
            kutu(k, 160, y + 50, 280, y + 170, 60, R.ADACAYI, u); koy(k, R.IKON_K, 220 - R.IKON_K.width / 2, y + 110 - R.IKON_K.height / 2, u)
            koy(k, Y("Beşiktaş · 2–4 yaş", 44, KAHVE, serif=True)[0], 310, y + 52, u); koy(k, Y("Uyku · Kreş · Park buluşması", 30, SOLUK)[0], 312, y + 118, u)
        alt_satir(k, t, 8.5, "Takip et, açılışı kaçırma.", 1060, 46); cta(k, t, 9.1, 1200); return k
    if v == 0:
        k = zemin(KREM); vuran(k, t, [["Annea'yı"], ["3", "adımda", "tanı."]], 0.05, 420, 124, vurgu="3")
        etiket_hap(k, "1 · Mahalleni seç", W / 2, 600, (t - 0.7) / 0.35, PUDRA, b=36)
        def ek(tt):
            sc = Image.new("RGBA", (SW, SH), (233, 240, 232, 255)); d = ImageDraw.Draw(sc)
            for i in range(-2, 9): d.line((i * 90, 0, i * 90 + 300, SH), fill=(255, 255, 255, 255), width=16)
            for i in range(0, 14): d.line((0, i * 110, SW, i * 110 - 160), fill=(255, 255, 255, 255), width=12)
            u = asma(min(max((tt - 1.4) / 0.45, 0), 1))
            if u > 0:
                cx, cy = SW / 2, 520; kutu(sc, cx - 46 * u, cy - 110 * u, cx + 46 * u, cy - 18 * u, int(46 * u), PEMBE, 1)
                kutu(sc, cx - 14, cy - 78, cx + 14, cy - 50, 14, ACIK, u)
                for r in (1, 2):
                    pv = ((tt - 1.6 - 0.3 * r) % 1.2) / 1.2
                    if tt > 1.6: kutu(sc, cx - 60 * pv * r, cy - 10 * pv * r, cx + 60 * pv * r, cy + 10 * pv * r, int(10 * pv * r) + 1, PEMBE, 0.4 * (1 - pv))
            ub = yum((tt - 1.9) / 0.3)
            if ub > 0: kutu(sc, 40, SH - 330, SW - 40, SH - 230, 50, R.BUTON, ub); L = Y("Beşiktaş'ı seç", 32, ACIK, ag=600); koy(sc, L[0], SW / 2 - L[1] / 2, SH - 300, ub)
            return sc
        tel(k, ek(t), t, 0.8, "09:30", 700); return k
    k = zemin(MINT); vuran(k, t, [["Çocuğunun"], ["yaşını", "ekle."]], 3.45, 420, 124, vurgu="yaşını", mrenk=PEMBE)
    etiket_hap(k, "2 · Yaş  ·  3 · Sor, talep et, buluş", W / 2, 600, (t - 3.9) / 0.35, ACIK, b=32)
    def ek(tt):
        sc = Image.new("RGBA", (SW, SH), ACIK + (255,)); koy(sc, Y("Çocuğun kaç yaşında?", 32, KAHVE, ag=600)[0], 40, 110)
        x0, x1, y = 60, SW - 60, 260; kutu(sc, x0, y - 6, x1, y + 6, 6, CIZGI)
        f = yum((tt - 3.9) / 0.9) * 0.5; xk = x0 + (x1 - x0) * f; kutu(sc, x0, y - 6, xk, y + 6, 6, PEMBE)
        kutu(sc, xk - 26, y - 26, xk + 26, y + 26, 26, ACIK, 1, cerceve=PEMBE, cw=6)
        for i in range(7): L = Y(str(i), 24, GRI); koy(sc, L[0], x0 + (x1 - x0) * i / 6 - L[1] / 2, y + 40)
        L = Y(f"{round(f * 6)} yaş", 40, KAHVE, serif=True); koy(sc, L[0], SW / 2 - L[1] / 2, 360)
        for i, (m, r) in enumerate([("Sor", PEMBE), ("Bakıcı talep et", MINT_A), ("Temizlikçi talep et", MINT_A), ("Buluşmaya katıl", PUDRA)]):
            u = yum((tt - 5.1 - 0.2 * i) / 0.3)
            if u > 0: kutu(sc, 40, 470 + 112 * i + 20 * (1 - u), SW - 40, 560 + 112 * i + 20 * (1 - u), 45, r, u); L = Y(m, 30, KAHVE, ag=600); koy(sc, L[0], SW / 2 - L[1] / 2, 496 + 112 * i + 20 * (1 - u), u)
        return sc
    tel(k, ek(t), t, 3.6, "09:31", 700); return k

# =========================================================== 5) Hafta sonu planı
ETK = [("CMT 10.30", "Parkta kahve & oyun", "Mahalle parkı"), ("CMT 14.00", "Masal saati", "Mahalle kütüphanesi"), ("PZR 20.30", "Pedagogla online soru-cevap", "Evden katıl")]
def haftasonu(t, v):
    if v == 0:
        k = zemin(KREM); vuran(k, t, [["Hafta", "sonu"], ["planın", "yok", "mu?"]], 0.05, 420, 124, vurgu="planın")
        u = yum((t - 0.8) / 0.4)
        for i, g in enumerate(["Cumartesi", "Pazar"]):
            y = 740 + 300 * i + 30 * (1 - u); kutu(k, 120, y, 960, y + 240, 34, ACIK, u, golge=0.7)
            koy(k, Y(g, 44, KAHVE, serif=True)[0], 160, y + 34, u)
            yb = yum((t - 1.5 - 0.3 * i) / 0.4); koy(k, Y("Boş", 34, GRI)[0], 162, y + 110, u * yb)
            for j in range(3): kutu(k, 300 + 150 * j, y + 130, 420 + 150 * j, y + 144, 7, CIZGI, u * yb)
        return k
    if v == 1:
        k = zemin(MINT); vuran(k, t, [["Mahallende"], ["neler", "var?"]], 3.45, 420, 124, vurgu="neler", mrenk=PEMBE)
        for i in range(2, -1, -1):
            ts = 4.05 + 0.85 * i; gun_, ad, yer = ETK[i]
            u_in = yum((t - 3.6 - 0.1 * i) / 0.4); sw = yum((t - ts - 0.5) / 0.35)
            if u_in <= 0: continue
            x = W / 2 + 900 * sw; rot = 14 * sw - 2 * (i - 1); y = 960 + 24 * i
            p = Image.new("RGBA", (900, 560), (0, 0, 0, 0)); kutu(p, 50, 40, 850, 500, 40, ACIK, 1, golge=0.8)
            kutu(p, 100, 90, 100 + Y(gun_, 32, KAHVE, ag=700)[1] + 48, 150, 30, PUDRA); koy(p, Y(gun_, 32, KAHVE, ag=700)[0], 124, 100)
            T_ = yazi(ad, font(SERIF, 54), KAHVE, en=680, satir=1.1); koy(p, T_[0], 100, 180); koy(p, Y(yer, 30, SOLUK)[0], 102, 190 + T_[2])
            ub = yum((t - ts) / 0.25); kutu(p, 100, 400, 100 + 300 * (0.6 + 0.4 * ub), 460, 30, PEMBE if ub > 0.5 else MINT_A)
            L = Y("Katılıyorum", 28, KAHVE, ag=600); koy(p, L[0], 100 + 150 * (0.6 + 0.4 * ub) - L[1] / 2, 414)
            p = p.rotate(-rot, expand=True, resample=Image.BICUBIC); koy(k, p, x - p.width / 2, y - p.height / 2, u_in)
        return k
    k = zemin(PUDRA); vuran(k, t, [["Hafta", "sonu"], ["dolu", "dolu."]], 7.05, 600, 124, vurgu="dolu.", ara=0.08)
    for i, (gun_, ad, _) in enumerate(ETK):
        u = yum((t - 7.8 - 0.15 * i) / 0.35)
        if u > 0:
            L = Y(f"{gun_} · {ad}", 34, KAHVE, ag=500); y = 820 + 76 * i
            R.kutu(k, W / 2 - L[1] / 2 - 70, y, W / 2 + L[1] / 2 + 30, y + 60, 30, ACIK, u)
            kutu(k, W / 2 - L[1] / 2 - 50, y + 18, W / 2 - L[1] / 2 - 26, y + 42, 12, R.ADACAYI, u); koy(k, L[0], W / 2 - L[1] / 2 - 6, y + 10, u)
    cta(k, t, 8.9, 1150); kalpler(k, t, 7.0); return k

SAHNE = {"anlar": (anlar, "SADECE ANNELER"), "gun": (gun, "SOR"), "hangisi": (hangisi, "SEN HANGİSİN"), "nasil": (nasil, "NASIL ÇALIŞIR"), "haftasonu": (haftasonu, "BULUŞ")}
KAPAK_T = {"anlar": 2.9, "gun": 2.9, "hangisi": 2.6, "nasil": 2.6, "haftasonu": 2.9}

def vurus(ad, t, v):
    k = SAHNE[ad][0](t, v); return kamera(k, t, (0, 3.4, 7.0)[v], (3.4, 7.0, 10.3)[v])

def kare(ad, t):
    for i, ts in ((0, 3.4), (1, 7.0)):
        if ts - 0.17 <= t < ts + 0.17:
            g = gecis(vurus(ad, min(t, ts - 0.01), i), vurus(ad, max(t, ts), i + 1), (t - ts + 0.17) / 0.34)
            d = Image.new("RGBA", (W, H)); d.paste(g); ust(d, SAHNE[ad][1]); return d.convert("RGB")
    if t >= G0 + 0.3: return kapanis(t).convert("RGB")
    k = vurus(ad, t, 0 if t < 3.4 else 1 if t < 7.0 else 2); ust(k, SAHNE[ad][1])
    if t > G0: return Image.blend(k.convert("RGB"), kapanis(t).convert("RGB"), yum((t - G0) / 0.3))
    return k.convert("RGB")

# ---- ses: reels2 planına bu reels'leri ekle (pop/vals müzik, ev ortamı, vuruşlarda kumaş, kartlarda dokunuş)
EF = {"anlar": [0.9, 1.9, 3.55, 4.4, 5.25], "gun": [0.8, 1.25, 1.7, 2.15, 2.6, 3.8, 4.15, 4.5], "hangisi": [0.8, 0.98, 1.16, 1.34, 8.1, 8.2, 8.3, 8.4],
      "nasil": [1.4, 1.9, 5.1, 5.3, 5.5, 5.7], "haftasonu": [4.05, 4.9, 5.75]}
def ses(ad):
    import reels2 as RS
    RS.ELLE[ad] = (10.3, {}); RS.MUZIK_STIL[ad] = "vals" if ad in ("anlar", "haftasonu") else "pop"
    RS.ORTAM[ad] = (lambda w: [("park", 0.0, 0.5)]) if ad == "haftasonu" else (lambda w: [("ev_ortam", 0.0, 0.6)])
    RS.EFEKT[ad] = lambda w, a=ad: [(x, "dokunus", 0.55, 0) for x in EF[a]] + [(3.4, "kumas", 0.5, 0), (7.0, "kumas", 0.5, 0)]
    return RS.ses_kur(ad)

_AD = None
def _kare(n): return kare(_AD, n / FPS).tobytes()

if __name__ == "__main__":
    adlar = [a for a in sys.argv[1:] if a in SAHNE] or list(SAHNE)
    if "--kare" in sys.argv:
        T = [float(x) for x in sys.argv[sys.argv.index("--kare") + 1].split(",")]
        for ad in adlar:
            s = Image.new("RGB", (300 * len(T), 533))
            for i, t in enumerate(T): s.paste(kare(ad, t).resize((300, 533), Image.LANCZOS), (300 * i, 0))
            s.save(f"{S}/canli_{ad}.jpg", quality=88)
        sys.exit()
    for ad in adlar:
        ses_yol, lufs, tepe = ses(ad); _AD = ad; cikti = f"{KOK}/cikti/reels/annea_canli_{ad}.mp4"; print(ad, lufs, flush=True)
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", ses_yol,
                              "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-profile:v", "high", "-pix_fmt", "yuv420p", "-crf", "16", "-preset", "medium",
                              "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", cikti], stdin=subprocess.PIPE)
        with Pool(os.cpu_count()) as pool:
            for b in pool.imap(_kare, range(round(14.33 * FPS)), chunksize=6): p.stdin.write(b)
        p.stdin.close(); p.wait(); kare(ad, KAPAK_T[ad]).save(cikti.replace(".mp4", "_kapak.jpg"), quality=92)
