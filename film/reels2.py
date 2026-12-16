"""Annea reels, ikinci seri: her reels ayrı bir fikir, ayrı bir görsel dil.
Seslendirme bir annenin ağzından, tek nefeste (ses/vo_r2); sahne olayları kelime anlarına bağlı.
  gece   : 03:07, gece sohbeti; cevap geldikçe sokaktaki pencereler yanar
  liste  : haftanın listesi; tek mesajla üç iş birden çözülür
  bakici : yabancının beş yıldızı mı, komşunun sözü mü
  tulum  : bir tulum evden eve geçer
  kahve  : tek fincandan dokuz fincana
  soz    : yalnızca yazı; "Annelik tek kişilik bir iş değil."
Kullanım: python3 film/reels2.py [ad...] [--kare t1,t2] [--ses]"""
import sys, os, json, subprocess, time, multiprocessing as mp
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ortak as O
sys.path.insert(0, f"{O.KOK}/ses")
import zaman as Z

import os
FPS = 60
VO0 = 0.40                    # seslendirmenin ilk sesi
KAPANIS_TF = 30.72            # filmin kapanışı bu andan alınır
SECIM = {"gece": 41, "liste": 42, "bakici": 36, "tulum": 32, "kahve": 41, "soz": 41}   # Eda Atlas, ifadeli model; duraklar kısaltılmış (…s)
IMZA = f"{O.KOK}/ses/vo_r2/imza_60s.wav"
YENI_MUZIK = True
MUZIK_STIL = {"gece": "ninni", "gece2": "ninni", "soz": "ninni", "eczane": "ninni", "ilkhafta": "vals",                       # sakin reels'ler
              "tanidik": "pop", "p06": "pop", "pfark": "pop", "sinternet": "pop", "sbahar": "pop", "stuba": "pop", "sfulya": "pop", "skubra": "pop", "skomsu": "pop", "srobot": "pop", "silan": "pop", "stemiz": "pop", "sgrup": "pop", "pilk3": "pop", "ptakas": "pop", "ekran": "pop", "grup": "pop", "liste": "pop", "liste2": "pop"}   # kalanlar: vals
KOYU, PEMBE, MINT, MINT_K, GRI = O.YAVRUAGZI_KOYU, O.YAVRUAGZI, O.NIL, O.NIL_KOYU, (150, 136, 126)


def plan(ad):
    if ad in ELLE:                                           # seslendirme yok: olay anları elle
        sure, an = ELLE[ad]; w = [an.get(i, 99.0) for i in range(30)]; g0 = round(sure * FPS) / FPS
        return dict(ad=ad, w=w, gecis=(g0, g0 + 0.30), sure=g0 + (Z.SURE - KAPANIS_TF) + 0.85)
    d = json.load(open(f"{O.KOK}/ses/vo_r2/{ad}_{SECIM[ad]}s.json"))
    w = [VO0 + k[1] for k in d["kelimeler"]]
    g0 = round((VO0 + d["sure"] + 0.45) * FPS) / FPS
    return dict(ad=ad, w=w, gecis=(g0, g0 + 0.30), sure=g0 + (Z.SURE - KAPANIS_TF) + 0.85)


# ------------------------------------------------------------------ küçük yardımcılar
def gir(t, t0, d=0.32): return O.cik(O.ara(t, t0, t0 + d))
def zip_(t, t0, d=0.46):
    x = O.ara(t, t0, t0 + d); return O.geri(x) if x < 1 else 1.0
def cik(t, t0, d=0.2): return 1.0 if t0 is None else 1 - O.yumusak(O.ara(t, t0 - 0.16, t0 - 0.16 + d))


def yazG(tv, metin, x, y, t, t0, ad="serif", boyut=90, renk=O.METIN, hiza="sol", agirlik=700, son=None, kay=28):
    a = gir(t, t0) * cik(t, son)
    if a > 0.004:
        O.yaz(tv, metin, x, y + kay * (1 - zip_(t, t0)), ad, boyut, tuple(renk), agirlik, alfa=a, hiza=hiza)
    return a


def kart(tv, x0, y0, x1, y1, r=40, renk=O.BEYAZ, a=1.0, g=0.15):
    if a < 0.01: return
    O.golge(tv, x0, y0, x1, y1, r, bulanik=26, alfa=g * a, dy=12)
    O.kutu(tv, x0, y0, x1, y1, r, renk, a)


def balon(tv, satirlar, x, y, a, sag=False, renk=O.BEYAZ, ad=None, tip=None, boyut=42):
    """Mesaj balonu. sag: x sağ kenar; değilse x sol kenar (avatar varsa balon 104 px içeride). Dönüş: yükseklik."""
    en = max(O.yazi_olcu(s, "nunito", boyut, 600)[0] for s in satirlar)
    h = 46 + len(satirlar) * (boyut + 14) + (40 if ad else 0); w = en + 72
    if a < 0.01: return h
    x0 = x - w if sag else x + (104 if tip else 0)
    kart(tv, x0, y, x0 + w, y + h, 38, renk, a, 0.13)
    if tip: O.yapistir(tv, O.avatar(88, tip), x + 44, y + h - 44, a)
    yy = y + 24
    if ad: O.yaz(tv, ad, x0 + 36, yy + 28, "nunito", 30, MINT_K, 800, a); yy += 40
    for i, s in enumerate(satirlar): O.yaz(tv, s, x0 + 36, yy + boyut - 4 + i * (boyut + 14), "nunito", boyut, O.METIN, 600, a)
    return h


def ev(tv, cx, gy, w, h, govde, cati, a=1.0, pencere=None, kapi=None, cati_h=None):
    """Sade ev: gövde, üçgen çatı, kapı, pencere. pencere: (renk, alfa, ışıma)."""
    ch = cati_h or w * 0.42
    O.kutu(tv, cx - w / 2, gy - h, cx + w / 2, gy, 10, govde, a)
    O.cokgen(tv, np.array([(cx - w / 2 - w * 0.08, gy - h + 8), (cx, gy - h - ch), (cx + w / 2 + w * 0.08, gy - h + 8)], np.float32), cati, a)
    if kapi is not None: O.kutu(tv, cx - w * 0.36, gy - h * 0.52, cx - w * 0.10, gy, 8, kapi, a)
    if pencere is not None:
        renk, pa, isima = pencere; x0, y0, x1, y1 = cx + w * 0.06, gy - h * 0.70, cx + w * 0.36, gy - h * 0.34
        if isima > 0.01: O.cokgen(tv, np.array([(x0 - 26, y0 - 26), (x1 + 26, y0 - 26), (x1 + 26, y1 + 26), (x0 - 26, y1 + 26)], np.float32), (255, 205, 110), 0.55 * isima * a, bulanik=22)
        O.kutu(tv, x0, y0, x1, y1, 6, renk, pa * a)


def yildiz(cx, cy, r):
    a = np.linspace(-np.pi / 2, 1.5 * np.pi, 10, endpoint=False); rr = np.where(np.arange(10) % 2 == 0, r, r * 0.46)
    return np.stack([cx + rr * np.cos(a), cy + rr * np.sin(a)], 1)


def alt_cizgi(tv, x0, x1, y, u, kal=10):
    if u > 0.01:
        n = 24; xs = np.linspace(x0, x0 + (x1 - x0) * u, n); P = np.stack([xs, y + 5 * np.sin(np.linspace(0, np.pi, n) * 1.0)], 1)
        O.cizgi(tv, P, kal, 1.0, PEMBE, 0.6)


def ortali(tv, parcalar, cx, y, t, t0, ad="serif", boyut=90, son=None):
    """Aynı satırda farklı renkli parçalar: [(metin, renk), ...], bütünü ortalı."""
    ws = [O.yazi_olcu(m, ad, boyut, 700)[0] for m, _ in parcalar]; x = cx - sum(ws) / 2; kons = []
    for (m, r), w in zip(parcalar, ws):
        yazG(tv, m, x, y, t, t0, ad, boyut, r, son=son); kons.append((x, x + w)); x += w
    return kons


# ------------------------------------------------------------------ 1. gece
_GECE = {}
def _gece_zemin(K):
    if "z" not in _GECE:
        y = np.linspace(0, 1, K.H, dtype=np.float32)[:, None, None]
        z = np.array([30, 27, 50], np.float32) * (1 - y) + np.array([70, 50, 74], np.float32) * y
        _GECE["z"] = np.broadcast_to(z, (K.H, K.W, 3)).astype(np.uint8).copy()
        r = np.random.default_rng(3); _GECE["y"] = [(r.uniform(40, 1040), r.uniform(120, 1380), r.uniform(1.6, 3.4), r.uniform(0, 6.28)) for _ in range(34)]
    return _GECE["z"].copy()

GECE_EV = [(110, 190, 170, 0), (300, 170, 215, 1), (490, 200, 180, 2), (680, 180, 225, 3), (860, 190, 190, 4), (1030, 170, 170, 5)]   # cx, w, h, sıra
GECE_CEVAP = [("Elif", "Ben! Kızım da ayakta.", "a"), ("Zeynep", "Buradayım, çay demledim.", "b"), ("Merve", "Biz de. Geçecek, az kaldı.", "d")]

GECE_V = {
    "gece": dict(gun="Salı gecesi", saat="03:07", a1="Bebek uyumuyor…", a2="ben de.", b1="Meğer sokağın yarısı", b2="ayaktaymış.", soru="Uyanık olan var mı?", cevap=GECE_CEVAP),
    "gece2": dict(gun="Perşembe gecesi", saat="04:12", a1="Diş çıkarıyor…", a2="uyku yok.", b1="Gece dörtte bile", b2="cevap veren var.", soru="Diş için ne yaptınız?",
                  cevap=[("Selin", "Soğuk diş kaşıyıcı işe yaradı.", "e"), ("Ayşe", "Bizde de bu hafta. Dayan!", "c"), ("Elif", "Kucakta yürümek mucize.", "a")]),
}

def s_gece(t, w, K, v="gece"):
    V = GECE_V[v]; tv = _gece_zemin(K); AY = (248, 240, 226)
    for x, y, r, f in _GECE["y"]: O.daire(tv, x, y, r, AY, 0.28 + 0.24 * np.sin(t * 1.7 + f))
    O.daire(tv, 850, 310, 62, AY, 0.95); O.daire(tv, 878, 292, 54, (34, 30, 54), 1.0)
    O.yaz(tv, V["gun"], 540, 330, "nunito", 40, AY, 600, 0.55 * gir(t, 0.0, 0.3) + 0.0, "orta")
    O.yaz(tv, V["saat"], 540, 590, "serif", 260, AY, alfa=1.0, hiza="orta")
    s1 = w[17] - 0.12
    yazG(tv, V["a1"], 540, 690, t, w[3], "nunito", 50, AY, "orta", 600, son=s1)
    yazG(tv, V["a2"], 540, 760, t, w[5], "nunito", 50, (255, 190, 200), "orta", 700, son=s1)
    yazG(tv, V["b1"], 540, 690, t, w[17], "serif", 66, AY, "orta")
    yazG(tv, V["b2"], 540, 772, t, w[19], "serif", 66, (255, 190, 200), "orta")
    # benim mesajım: harf harf yazılır
    soru = V["soru"]; n = int(round(len(soru) * O.ara(t, w[9] - 0.05, w[12] + 0.25)))
    a = gir(t, w[7]); 
    if a > 0.01: balon(tv, [soru[:n] if n else "…"], 1000, 850 + 30 * (1 - zip_(t, w[7])), a, sag=True, renk=PEMBE, boyut=46)
    yanan = {2: 0.0}
    for i, (ad, m, tip) in enumerate(V["cevap"]):
        t0 = w[13] + 0.22 * i; a = gir(t, t0)
        if a > 0.01: balon(tv, [m], 80, 985 + 146 * i + 34 * (1 - zip_(t, t0)), a, ad=ad, tip=tip)
        yanan[[0, 4, 1][i]] = t0 + 0.05
    yanan[5] = w[18]; 
    for cx, ew, eh, n in GECE_EV:
        isik = gir(t, yanan[n], 0.25) if n in yanan else 0.0
        if n == 2: isik = 1.0
        isik *= 0.86 + 0.14 * np.sin(t * 5.3 + n)
        pr = tuple(int(v) for v in O.kar(np.array([52, 44, 66.0]), np.array([255, 216, 130.0]), min(1, isik * 1.2)))
        ev(tv, cx, 1760, ew, eh, (86, 68, 96), (112, 88, 120), 1.0, (pr, 1.0, isik), kapi=(64, 50, 76))
    O.kutu(tv, -10, 1758, K.W + 10, K.H + 10, 2, (46, 38, 60), 1.0)
    return tv


# ------------------------------------------------------------------ 2. liste
LISTE = [("Bakıcı · cumartesi akşamı", "Elif önerdi · 2 sokak ötede", "a"), ("Ev temizliği", "Zeynep'in güvendiği biri", "b"), ("Doğum günü pastası", "Selin yapıyor, komşu fiyatına", "e")]

LISTE_V = {
    "liste": dict(madde=LISTE, eski="Eskiden: 3 iş için 3 gün arardım.", balon=["Bakıcı, temizlik, pasta…", "Bildiğiniz var mı?"]),
    "liste2": dict(madde=[("Kreş araştırması", "Zeynep'in oğlu orada, anlatıyor", "b"), ("Çocuk doktoru", "Elif'in üç yıldır gittiği doktor", "a"), ("Parkta oyun arkadaşı", "Selin'ler cumartesi orada", "e")],
                   eski="Eskiden: forum forum gezerdim.", balon=["Kreş, doktor, oyun arkadaşı…", "Bildiğiniz var mı?"]),
}

def s_liste(t, w, K, v="liste"):
    V = LISTE_V[v]; tv = O.zemin(t, K); y0 = 300 + 60 * (1 - O.cik(O.ara(t, -0.2, 0.35)))
    kart(tv, 100, y0, 980, y0 + 800, 44)
    O.yaz(tv, "Bu hafta", 164, y0 + 136, "serif", 96, O.METIN)
    O.yaz(tv, "3 iş", 916, y0 + 130, "nunito", 40, GRI, 700, 1.0, "sag")
    O.kutu(tv, 164, y0 + 176, 916, y0 + 180, 2, O.CIZGI_GRI)
    tC = w[22] + 0.45
    for i, (m, alt, tip) in enumerate(V["madde"]):
        ti = [w[2], w[4], w[8]][i]; a = gir(t, ti); y = y0 + 300 + 186 * i
        if a < 0.01: continue
        tc = tC + 0.32 * i; c = zip_(t, tc, 0.4) if t >= tc else 0.0
        O.daire(tv, 204, y - 18, 30, O.CIZGI_GRI, a, kalinlik=5)
        if c > 0:
            O.daire(tv, 204, y - 18, 32 * c, MINT, 1.0)
            O.cizgi_ince(tv, [(190, y - 17), (200, y - 6), (220, y - 30)], O.BEYAZ, 7, min(1, c))
        O.yaz(tv, m, 262 + 24 * (1 - zip_(t, ti)), y, "nunito", 50, O.METIN, 700, a)
        if c > 0:
            O.yaz(tv, alt, 262, y + 56, "nunito", 34, MINT_K, 700, gir(t, tc + 0.08))
            O.yapistir(tv, O.avatar(84, tip), 900, y + 10, min(1, c), olcek=c)
    yazG(tv, V["eski"], 540, 1220, t, w[11], "nunito", 46, GRI, "orta", 600, son=w[17] - 0.1)
    a = gir(t, w[19])
    if a > 0.01: balon(tv, V["balon"], 980, 1150 + 34 * (1 - zip_(t, w[19])), a, sag=True, renk=PEMBE, boyut=44)
    k = ortali(tv, [("Akşama liste ", O.METIN), ("bitti.", KOYU)], 540, 1470, t, w[24], boyut=92)
    alt_cizgi(tv, k[1][0], k[1][1], 1496, O.cik(O.ara(t, w[25], w[25] + 0.45)))
    return tv


# ------------------------------------------------------------------ 3. bakıcı: komşunun sözü
ARAMA = ["kullanıcı_4821", "anonim_anne", "m***e k."]

def s_bakici(t, w, K):
    tv = O.zemin(t, K); cx = 540
    H = [(0.0, w[3] - 0.1, [("Bakıcıyı internetten", O.METIN, 0.0), ("bulmadım.", KOYU, w[2])]),
         (w[3], w[14] - 0.1, [("İki sokak öteden", O.METIN, w[3]), ("buldum.", MINT_K, w[6])]),
         (w[14], w[22] - 0.1, [("Yabancının beş yıldızı mı,", GRI, w[14]), ("komşunun sözü mü?", O.METIN, w[19])]),
         (w[22], None, [("Ben komşuma", O.METIN, w[22]), ("güvenirim.", KOYU, w[24])])]
    for bas, son, sat in H:
        for i, (m, r, t0) in enumerate(sat):
            if t0 == 0.0: O.yaz(tv, m, cx, 380, "serif", 84, r, alfa=cik(t, son), hiza="orta")
            else: yazG(tv, m, cx, 380 + 104 * i, t, t0, "serif", 84, r, "orta", son=son)
    gw = O.yazi_olcu("güvenirim.", "serif", 84)[0]
    alt_cizgi(tv, cx - gw / 2, cx + gw / 2, 512, O.cik(O.ara(t, w[24] + 0.2, w[24] + 0.65)))
    # arama kartı: yabancılar
    a = cik(t, w[2] + 0.30, 0.35)
    if a > 0.01:
        dx = 16 * np.sin((t - w[2]) * 34) * np.exp(-(t - w[2]) * 7) if t > w[2] else 0.0; dy = 70 * (1 - a)
        x0, y0 = 130 + dx, 610 + dy
        kart(tv, x0, y0, x0 + 820, y0 + 600, 40, O.BEYAZ, a)
        O.kutu(tv, x0 + 40, y0 + 40, x0 + 780, y0 + 124, 42, (244, 238, 232), a)
        O.daire(tv, x0 + 92, y0 + 80, 15, GRI, a, kalinlik=5); O.cizgi_ince(tv, [(x0 + 103, y0 + 91), (x0 + 114, y0 + 102)], GRI, 5, a)
        O.yaz(tv, "bakıcı", x0 + 134, y0 + 96, "nunito", 42, O.METIN, 600, a)
        for i, ad in enumerate(ARAMA):
            y = y0 + 220 + 136 * i
            O.daire(tv, x0 + 92, y, 40, (226, 220, 214), a)
            O.yaz(tv, ad, x0 + 156, y - 6, "nunito", 40, GRI, 700, a)
            for s in range(5): O.cokgen(tv, yildiz(x0 + 170 + 40 * s, y + 34, 16), (226, 196, 130), a)
            if i < 2: O.kutu(tv, x0 + 40, y + 66, x0 + 780, y + 68, 1, O.CIZGI_GRI, a)
    # harita şeridi: iki sokak
    a = gir(t, w[3])
    if a > 0.01:
        y0 = 600 + 40 * (1 - zip_(t, w[3]))
        kart(tv, 90, y0, 990, y0 + 300, 40, (229, 243, 236), a)
        for yy in (y0 + 96, y0 + 204): O.kutu(tv, 90, yy, 990, yy + 22, 2, O.BEYAZ, 0.9 * a)
        for xx in (300, 540, 780): O.kutu(tv, xx, y0, xx + 22, y0 + 300, 2, O.BEYAZ, 0.9 * a)
        for bx, by, r in [(160, 30, MINT), (420, 138, (253, 241, 216)), (640, 30, (253, 227, 216)), (880, 240, MINT), (410, 240, (238, 232, 250)), (150, 240, (253, 241, 216))]:
            O.kutu(tv, bx, y0 + by, bx + 90, y0 + by + 46, 10, r, 0.55 * a)
        P = np.array([(230, y0 + 216), (311, y0 + 216), (311, y0 + 108), (551, y0 + 108), (791, y0 + 108), (850, y0 + 108)], np.float32)
        u = O.yumusak(O.ara(t, w[3] + 0.25, w[6]))
        if u > 0.01: O.cizgi(tv, O.yol_parca(P, 0, u), 10, a, PEMBE, 0.7)
        O.pin(tv, 230, y0 + 216, 96 * zip_(t, w[3] + 0.1), PEMBE, a, delik=O.BEYAZ)
        p = zip_(t, w[6] - 0.1)
        if t > w[6] - 0.1: O.pin(tv, 850, y0 + 108, 96 * p, MINT, a, delik=O.BEYAZ)
        c = gir(t, w[4])
        if c > 0.01:
            kart(tv, 440, y0 + 26, 660, y0 + 90, 32, O.BEYAZ, c * a, 0.12); O.yaz(tv, "2 sokak", 550, y0 + 72, "nunito", 36, O.METIN, 800, c * a, "orta")
    # öneri kartı: komşunun sözü
    a = gir(t, w[7])
    if a > 0.01:
        y0 = 960 + 46 * (1 - zip_(t, w[7])); vur = np.exp(-max(0, t - w[19]) * 2.2) if t > w[19] else 0.0
        kart(tv, 90, y0, 990, y0 + 450, 44, O.BEYAZ, a)
        if t > w[19]: O.cizgi_ince(tv, O._yd_noktalar(90, y0, 990, y0 + 450, 44), PEMBE, 6, a * (0.45 + 0.55 * vur), kapali=True)
        O.yapistir(tv, O.avatar(124, "a"), 196, y0 + 110, a)
        O.yaz(tv, "Elif", 286, y0 + 100, "nunito", 52, O.METIN, 800, a)
        O.kutu(tv, 284, y0 + 118, 584, y0 + 168, 25, O.NIL_ACIK, a); O.yaz(tv, "Doğrulanmış anne", 434, y0 + 154, "nunito", 30, MINT_K, 800, a, "orta")
        yazG(tv, "“Kızıma iki yıldır", 150, y0 + 270, t, w[9], "serif", 66)
        yazG(tv, "o bakıyor.”", 150, y0 + 348, t, w[11], "serif", 66)
        yazG(tv, "Önerdiği bakıcı · 2 sokak ötede", 150, y0 + 412, t, w[13], "nunito", 34, GRI, agirlik=700)
    return tv


# ------------------------------------------------------------------ 4. tulum
_TUL = {}
def _tulum(n=420):
    if n not in _TUL:
        S = 3; u = n * S / 100; k = np.zeros((n * S, n * S, 4), np.uint8)
        P = np.array([(40, 12), (50, 18), (60, 12), (72, 14), (94, 30), (86, 44), (70, 36), (70, 62), (78, 92), (58, 96), (52, 72), (48, 72), (42, 96), (22, 92), (30, 62), (30, 36), (14, 44), (6, 30), (28, 14)], np.float32) * u
        O.cokgen(k, P, (252, 245, 236)); mk = k[..., 3].astype(np.float32) / 255
        for y in range(20, 100, 12): O.kutu(k, 0, y * u, 100 * u, (y + 5.4) * u, 1, MINT)
        O.cizgi_ince(k, [(40 * u, 12 * u), (50 * u, 18 * u), (60 * u, 12 * u)], PEMBE, 2.6 * u)
        for x in (46, 50, 54): O.daire(k, x * u, 74 * u, 1.3 * u, PEMBE)
        k = (k.astype(np.float32) * mk[..., None]).astype(np.uint8)
        _TUL[n] = (cv2.resize(k, (n, n), interpolation=cv2.INTER_AREA), P / u)
    return _TUL[n]

def _araba(n=420):
    if ("a", n) not in _TUL:
        S = 3; u = n * S / 100; k = np.zeros((n * S, n * S, 4), np.uint8); KOYUG = (96, 78, 70)
        O.cizgi_ince(k, [(30 * u, 66 * u), (34 * u, 86 * u)], KOYUG, 2.6 * u); O.cizgi_ince(k, [(68 * u, 66 * u), (70 * u, 86 * u)], KOYUG, 2.6 * u)
        O.cizgi_ince(k, [(30 * u, 66 * u), (70 * u, 86 * u)], KOYUG, 2.0 * u); O.cizgi_ince(k, [(68 * u, 66 * u), (34 * u, 86 * u)], KOYUG, 2.0 * u)
        a = np.linspace(0, np.pi, 40); sepet = np.stack([(50 + 32 * np.cos(a)) * u, (48 + 24 * np.sin(a)) * u], 1)
        O.cokgen(k, sepet, MINT)
        O.kutu(k, 18 * u, 45 * u, 82 * u, 51 * u, 3 * u, (252, 245, 236))
        a = np.linspace(np.pi, 1.62 * np.pi, 30); tente = np.concatenate([[(50 * u, 46 * u)], np.stack([(50 + 32 * np.cos(a)) * u, (46 + 32 * np.sin(a)) * u], 1)])
        O.cokgen(k, tente, PEMBE)
        for q in (1.2, 1.42): O.cizgi_ince(k, [(50 * u, 46 * u), ((50 + 32 * np.cos(q * np.pi)) * u, (46 + 32 * np.sin(q * np.pi)) * u)], (252, 245, 236), 1.4 * u)
        O.cizgi_ince(k, [(80 * u, 46 * u), (93 * u, 22 * u), (86 * u, 20 * u)], KOYUG, 2.8 * u)
        for x in (34, 70):
            O.daire(k, x * u, 88 * u, 9 * u, KOYUG); O.daire(k, x * u, 88 * u, 3.6 * u, (252, 245, 236))
        P = np.array([(18, 14), (52, 12), (94, 20), (84, 48), (80, 78), (80, 97), (24, 97), (20, 72), (16, 44)], np.float32)
        _TUL[("a", n)] = (cv2.resize(k, (n, n), interpolation=cv2.INTER_AREA), P)
    return _TUL[("a", n)]

TUL_V = {"tulum": dict(nesne=_tulum, b1="1 tulum,", b2="3 bebek.", s1="Bizim mahallede hiçbir şey", s2="dolapta beklemiyor."),
         "araba": dict(nesne=_araba, b1="1 bebek arabası,", b2="3 bebek.", s1="Bizim mahallede hiçbir şey", s2="balkonda beklemiyor."),
         "puset": dict(nesne=_araba, b1="Bu puset", b2="4 bebek büyüttü.", s1="Küçülen eşya beklemez,", s2="bir sokak öteye gider.", p=104, ev=["Defne", "Can", "Ela", "Sıra bizde"], biz=3)}

TUL_EV = [(230, 230, 210, (253, 227, 216), O.YAVRUAGZI, "Defne"), (540, 250, 240, (223, 244, 235), O.NIL, "Can"), (850, 230, 200, (253, 241, 216), O.BAL, "Biz"), (1190, 240, 230, (238, 232, 250), O.LAVANTA, "Sıradaki bebek")]

def s_tulum(t, w, K, v="tulum"):
    V = TUL_V[v]; tv = O.zemin(t, K); GY = 1270
    O.yaz(tv, V["b1"], 540, 400, "serif", 120 if v == "tulum" else 104, O.METIN, hiza="orta"); EVAD = V.get("ev")
    yazG(tv, V["b2"], 540, 530, t, w[2], "serif", V.get("p", 120), KOYU, "orta")
    ox = 300 * O.yumusak(O.ara(t, w[13], w[18] + 0.2))
    O.kutu(tv, -10, GY, K.W + 10, GY + 6, 2, (226, 212, 198))
    ust = lambda i: (TUL_EV[i][0], GY - TUL_EV[i][2] - TUL_EV[i][1] * 0.42 - 96)     # tulumun evin üstündeki yeri
    D = [w[5] - 0.05, w[8], w[10]]                                                   # iniş anları başlangıcı
    for i, (cx, ew, eh, gv, ct, ad) in enumerate(TUL_EV):
        x = cx - ox; ad = EVAD[i] if EVAD else ad
        ev(tv, x, GY, ew, eh, gv, ct, 1.0, ((255, 250, 240), 1.0, 0.0), kapi=tuple(int(v * 0.86) for v in ct))
        ti = D[i] + 0.45 if i < 3 else w[17]
        a = gir(t, ti)
        if a > 0.01:
            en = O.yazi_olcu(ad, "nunito", 38, 800)[0] + 56; yy = GY + 40 + 20 * (1 - zip_(t, ti))
            kart(tv, x - en / 2, yy, x + en / 2, yy + 68, 34, PEMBE if i == V.get("biz", 2) else O.BEYAZ, a, 0.12)
            O.yaz(tv, ad, x, yy + 48, "nunito", 38, O.METIN, 800, a, "orta")
    # çizginin yolu: evden eve kemerler
    yol = []
    for i in range(3):
        a, b = np.array(ust(i), np.float32), np.array(ust(i + 1), np.float32)
        yol.append(O.bezier(a, a + (60, -170), b + (-60, -170), b, 30))
    u = [O.yumusak(O.ara(t, D[1], D[1] + 0.5)), O.yumusak(O.ara(t, D[2], D[2] + 0.5)), O.yumusak(O.ara(t, w[15], w[18] + 0.2))]
    for i in range(3):
        if u[i] > 0.01: O.cizgi(tv, O.yol_parca(yol[i], 0, u[i]) - (ox, 0), 9, 1.0 if i < 2 else 0.9, PEMBE, 0.6)
    if u[2] > 0.98: O.pin(tv, ust(3)[0] - ox, ust(3)[1] + 30, 84 * zip_(t, w[18] + 0.15), MINT, delik=O.KREM)
    # tulum: ortada büyük başlar, evlere iner
    hare, P = V["nesne"]()
    p0 = np.array([540, 790.0]); s0 = 0.74
    a0 = O.yumusak(O.ara(t, D[0], D[0] + 0.5))
    pos = p0 + (np.array(ust(0)) - p0) * a0 + (0, -80 * np.sin(np.pi * a0)); s = s0 + (0.40 - s0) * a0
    for i in (0, 1):
        if u[i] > 0: pos = O.yol_nokta(yol[i], u[i]); s = 0.40 + 0.06 * np.sin(np.pi * u[i])
    pos = np.array(pos, np.float32) - (ox, 0)
    aci = 5 * np.sin(t * 2.1) + (10 * np.sin(np.pi * 2 * u[0]) if 0 < u[0] < 1 else 0) + (10 * np.sin(np.pi * 2 * u[1]) if 0 < u[1] < 1 else 0)
    G = (P - 50) * 4.2 * s + pos + (10, 16)
    O.cokgen(tv, G, (110, 70, 45), 0.20, bulanik=12)
    O.yapistir(tv, hare, pos[0], pos[1], 1.0, olcek=s, aci=aci)
    yazG(tv, V["s1"], 540, 1500, t, w[19], "serif", 72, O.METIN, "orta")
    yazG(tv, V["s2"], 540, 1590, t, w[23], "serif", 72, KOYU, "orta")
    return tv


# ------------------------------------------------------------------ 5. kahve
TABAK = [O.YAVRUAGZI_ACIK, O.NIL_ACIK, (253, 241, 216), (238, 232, 250), (253, 227, 216), O.NIL_ACIK, O.YAVRUAGZI_ACIK, (253, 241, 216), (226, 238, 247)]

def fincan(tv, cx, cy, r, tabak, aci, a=1.0, sicak=1.0):
    O.daire(tv, cx + r * 0.10, cy + r * 0.14, r * 1.02, (110, 70, 45), 0.16 * a)
    O.daire(tv, cx, cy, r, tabak, a); O.daire(tv, cx, cy, r * 0.80, O.BEYAZ, 0.55 * a, kalinlik=max(2, r * 0.03))
    c, s = np.cos(aci), np.sin(aci)
    O.cizgi_ince(tv, [(cx + c * r * 0.50, cy + s * r * 0.50), (cx + c * r * 0.86, cy + s * r * 0.86)], O.BEYAZ, r * 0.20, a)
    O.daire(tv, cx + r * 0.04, cy + r * 0.06, r * 0.62, (150, 120, 100), 0.25 * a)
    O.daire(tv, cx, cy, r * 0.60, O.BEYAZ, a)
    O.daire(tv, cx, cy, r * 0.50, (124, 82, 56), a)
    O.daire(tv, cx - r * 0.06, cy - r * 0.07, r * 0.40, (146, 100, 70), 0.55 * a)
    P = [(cx + r * 0.36 * np.cos(q), cy + r * 0.36 * np.sin(q)) for q in np.linspace(-2.6, -1.5, 12)]
    O.cizgi_ince(tv, P, (232, 206, 180), max(2, r * 0.045), 0.7 * a)

def buhar(tv, cx, cy, r, t, a):
    for k in range(3):
        f = (t * 0.45 + k / 3) % 1.0; n = 16; yy = np.linspace(0, -r * 1.5, n)
        x = cx + (k - 1) * r * 0.30 + r * 0.14 * np.sin(yy / (r * 0.28) + t * 2.2 + k * 2); y = cy - r * 0.15 + yy - r * 0.5 * f
        O.cizgi_ince(tv, np.stack([x, y], 1), O.BEYAZ, max(3, r * 0.06), a * 0.62 * np.sin(np.pi * f))

def s_kahve(t, w, K):
    tv = O.zemin(t, K); cx, cy = 540, 1090; s1, s2, s3 = w[8] - 0.12, w[13] - 0.12, w[17] - 0.12
    O.yaz(tv, "Doğumdan sonra", cx, 520, "serif", 104, O.METIN, alfa=cik(t, s1), hiza="orta")
    yazG(tv, "en çok neyi", cx, 650, t, w[2], "serif", 104, O.METIN, "orta", son=s1)
    yazG(tv, "özledim?", cx, 780, t, w[5], "serif", 104, KOYU, "orta", son=s1)
    yazG(tv, "Biriyle oturup", cx, 420, t, w[8], "serif", 92, O.METIN, "orta", son=s2)
    yazG(tv, "sıcak kahve içmeyi.", cx, 530, t, w[10], "serif", 92, KOYU, "orta", son=s2)
    yazG(tv, "Cumartesi parkta", cx, 420, t, w[13], "serif", 92, O.METIN, "orta", son=s3)
    yazG(tv, "dokuz anneydik.", cx, 530, t, w[15], "serif", 92, MINT_K, "orta", son=s3)
    yazG(tv, "Kahve yine soğudu…", cx, 420, t, w[17], "serif", 92, O.METIN, "orta")
    yazG(tv, "ama bu sefer gülmekten.", cx, 530, t, w[20], "serif", 86, KOYU, "orta")
    b = gir(t, w[13] - 0.1, 0.5)
    if b > 0.01:                                           # piknik örtüsü
        h = 410 * (0.94 + 0.06 * zip_(t, w[13] - 0.1))
        kart(tv, cx - h, cy - h, cx + h, cy + h, 46, (255, 240, 240), b, 0.18)
        for k in range(-3, 4, 2):
            O.kutu(tv, cx + k * h / 4 - h / 8, cy - h, cx + k * h / 4 + h / 8, cy + h, 2, PEMBE, 0.20 * b)
            O.kutu(tv, cx - h, cy + k * h / 4 - h / 8, cx + h, cy + k * h / 4 + h / 8, 2, PEMBE, 0.20 * b)
    a = gir(t, w[8])
    if a > 0.01:
        kuc = O.yumusak(O.ara(t, w[13], w[13] + 0.5)); r = (200 - 92 * kuc) * zip_(t, w[8], 0.5)
        gul = np.sin((t - w[20]) * 15) * np.exp(-(t - w[20]) * 1.6) if t > w[20] else 0.0
        for i in range(8):
            ti = w[14] + 0.13 * i; p = zip_(t, ti, 0.42) if t >= ti else 0.0
            if p <= 0.12: continue
            q = -np.pi / 2 + 2 * np.pi * (i + 0.5) / 8; g = np.sin((t - w[20]) * 15 + i * 1.3) * np.exp(-(t - w[20]) * 1.6) if t > w[20] else 0.0
            fincan(tv, cx + 292 * np.cos(q), cy + 292 * np.sin(q) - 14 * abs(g), 86 * p, TABAK[i + 1], q + 2.2 + 0.25 * g)
        fincan(tv, cx, cy - 16 * abs(gul), r, TABAK[0], 0.6 + 0.2 * gul, a)
        sic = cik(t, w[17], 0.9)
        if sic > 0.01 and r > 20: buhar(tv, cx, cy, r, t, a * sic)
    c = gir(t, w[13] + 0.2)
    if c > 0.01:
        kart(tv, 250, 1570, 830, 1650, 40, O.BEYAZ, c, 0.12); O.yaz(tv, "CMT 10.30 · Mahalle parkı", 540, 1624, "nunito", 38, O.METIN, 800, c, "orta")
    return tv


# ------------------------------------------------------------------ 6. söz
SOZ = [("Soracak biri,", "a"), ("emanet edecek biri,", "b"), ("kahve içecek biri", "e")]

def s_soz(t, w, K):
    tv = O.zemin(t, K); s1, s2 = w[8] - 0.12, w[17] - 0.12; x = 110
    O.yaz(tv, "Annelik", x, 620, "serif", 170, O.METIN, alfa=cik(t, s1))
    yazG(tv, "tek kişilik", x, 800, t, w[1], "serif", 150, O.METIN, son=s1)
    yazG(tv, "bir iş", x, 970, t, w[3], "serif", 150, O.METIN, son=s1)
    dx = O.yazi_olcu("bir iş ", "serif", 150)[0]; dw = O.yazi_olcu("değil.", "serif", 150)[0]
    yazG(tv, "değil.", x + dx, 970, t, w[5], "serif", 150, KOYU, son=s1)
    if t < s1 + 0.3: alt_cizgi(tv, x + dx, x + dx + dw, 1004, O.cik(O.ara(t, w[5] + 0.15, w[5] + 0.55)) * cik(t, s1), 12)
    yazG(tv, "Hiç olmadı.", x, 1130, t, w[6], "serif", 88, GRI, son=s1)
    for i, (m, tip) in enumerate(SOZ):
        ti = [w[8], w[10], w[13]][i]; y = 640 + 200 * i; a = gir(t, ti) * cik(t, s2)
        if a < 0.01: continue
        O.yapistir(tv, O.avatar(100, tip), x + 50, y - 28, a, olcek=zip_(t, ti))
        yazG(tv, m, x + 128, y, t, ti, "serif", 80, O.METIN, son=s2)
    yazG(tv, "lazım.", x, 1330, t, w[16], "serif", 170, KOYU, son=s2)
    # mahalle: küçük evler sırası
    renk = [((253, 227, 216), O.YAVRUAGZI), ((223, 244, 235), O.NIL), ((253, 241, 216), O.BAL), ((238, 232, 250), O.LAVANTA), ((253, 227, 216), O.NIL)]
    for i in range(5):
        ti = w[17] + 0.11 * i; p = zip_(t, ti, 0.42) if t >= ti else 0.0
        if p > 0: ev(tv, 220 + 160 * i, 900, 120 * p, (110 + 22 * (i % 2)) * p, renk[i][0], renk[i][1], min(1, p * 2), ((255, 250, 240), 1.0, 0.0))
    if t > w[17]: alt_cizgi(tv, 130, 950, 912, O.cik(O.ara(t, w[17], w[19])), 9)
    yazG(tv, "Bizim mahallemiz vardı.", 540, 1090, t, w[17], "serif", 88, O.METIN, "orta")
    k = ortali(tv, [("Onun ", O.METIN), ("Annea'sı", MINT_K), (" var.", O.METIN)], 540, 1260, t, w[20], boyut=112)
    alt_cizgi(tv, k[1][0], k[1][1], 1290, O.cik(O.ara(t, w[21] + 0.1, w[21] + 0.5)), 11)
    return tv


# ------------------------------------------------------------------ 7. talep: "Bakıcı talep et" düğmesi
TALEP_ONERI = [("Elif", "a", "Ayten Hanım'ı öneririm,", "iki yıldır bizde."), ("Zeynep", "b", "Kızımın bakıcısı", "cumartesi boş."), ("Selin", "e", "Yeğenim çocuk gelişimi", "okuyor, güvenirim.")]

def s_talep(t, w, K):
    tv = O.zemin(t, K); cx = 540; T1 = 4.25
    O.yaz(tv, "Cumartesi akşamı", cx, 380, "serif", 92, O.METIN, alfa=cik(t, T1), hiza="orta")
    yazG(tv, "bakıcı mı lazım?", cx, 488, t, 0.35, "serif", 92, KOYU, "orta", son=T1)
    yazG(tv, "12 dakikada", cx, 380, t, T1 + 0.1, "serif", 92, O.METIN, "orta")
    yazG(tv, "3 komşu önerisi.", cx, 488, t, T1 + 0.45, "serif", 92, MINT_K, "orta")
    a = cik(t, T1 + 0.1, 0.3)
    if a > 0.01:                                                   # talep formu
        y0 = 610 + 50 * (1 - O.cik(O.ara(t, -0.2, 0.4))) - 60 * (1 - a)
        kart(tv, 100, y0, 980, y0 + 780, 46, O.BEYAZ, a)
        O.yaz(tv, "Bakıcı talebi", 160, y0 + 96, "nunito", 50, O.METIN, 800, a)
        for i, (et, deger, t0) in enumerate([("Ne zaman", "Cumartesi · 19.00–23.00", 0.9), ("Kimin için", "Defne · 14 aylık", 1.6), ("Nerede", "Evimizde · Beşiktaş", 2.3)]):
            y = y0 + 190 + 150 * i
            O.yaz(tv, et, 160, y, "nunito", 32, GRI, 700, a)
            O.kutu(tv, 160, y + 22, 920, y + 102, 22, (248, 242, 236), a)
            d = gir(t, t0)
            if d > 0.01: O.yaz(tv, deger, 190 + 16 * (1 - zip_(t, t0)), y + 76, "nunito", 40, O.METIN, 700, a * d)
        TD = 3.45; bas = t >= TD; nb = 1 + 0.03 * np.sin(t * 6) * (0 if bas else 1) - 0.05 * np.exp(-max(0, t - TD) * 14) * bas
        bw, bh = 380 * nb, 52 * nb; by = y0 + 690
        renk = MINT if t > TD + 0.12 else PEMBE
        O.golge(tv, cx - bw, by - bh, cx + bw, by + bh, 52, bulanik=22, alfa=0.2 * a, dy=10, renk=(150, 70, 80))
        O.kutu(tv, cx - bw, by - bh, cx + bw, by + bh, 52, renk, a)
        O.yaz(tv, "Talebin mahallende" if t > TD + 0.12 else "Bakıcı talep et", cx, by + 16, "nunito", 46, O.METIN, 800, a, "orta")
        if bas:
            for k in range(2): O.halka(tv, cx, by, 60 + 420 * O.cik(O.ara(t, TD + 0.1 * k, TD + 0.7 + 0.1 * k)), 0.5 * (1 - O.ara(t, TD + 0.1 * k, TD + 0.7 + 0.1 * k)) * a, PEMBE, 6)
    for i, (ad, tip, s1, s2) in enumerate(TALEP_ONERI):             # komşu önerileri
        t0 = T1 + 0.5 + 0.38 * i; a = gir(t, t0)
        if a < 0.01: continue
        y0 = 620 + 250 * i + 44 * (1 - zip_(t, t0))
        kart(tv, 100, y0, 980, y0 + 220, 40, O.BEYAZ, a)
        O.yapistir(tv, O.avatar(110, tip), 186, y0 + 110, a)
        O.yaz(tv, ad, 270, y0 + 66, "nunito", 40, O.METIN, 800, a)
        en = O.yazi_olcu(ad, "nunito", 40, 800)[0]
        O.kutu(tv, 290 + en, y0 + 30, 290 + en + 264, y0 + 76, 23, O.NIL_ACIK, a); O.yaz(tv, "Doğrulanmış anne", 290 + en + 132, y0 + 64, "nunito", 27, MINT_K, 800, a, "orta")
        O.yaz(tv, s1, 270, y0 + 124, "nunito", 38, O.METIN, 600, a); O.yaz(tv, s2, 270, y0 + 172, "nunito", 38, O.METIN, 600, a)
        O.yaz(tv, "2 sokak", 940, y0 + 64, "nunito", 28, GRI, 700, a, "sag")
    yazG(tv, "Yabancı ilanı değil,", cx, 1470, t, 7.3, "serif", 80, O.METIN, "orta")
    k = O.yazi_olcu("komşu önerisi.", "serif", 80)[0]
    yazG(tv, "komşu önerisi.", cx, 1566, t, 7.8, "serif", 80, KOYU, "orta")
    alt_cizgi(tv, cx - k / 2, cx + k / 2, 1592, O.cik(O.ara(t, 8.1, 8.55)))
    return tv


# ------------------------------------------------------------------ 8. grup: sana göre grup
GURULTU = ["Satılık: az kullanılmış koltuk takımı", "Günaydın, hayırlı cumalar", "Bu mesajı 10 kişiye gönderin!!", "İndirim kodu isteyen yazsın", "Beni bu gruba kim ekledi?",
           "Kombi tamircisi bilen var mı?", "Kiralık 2+1 arayan var mı", "Hayırlı akşamlar", "Kampanya son gün!!!", "Günaydın"]

def s_grup(t, w, K):
    tv = O.zemin(t, K); cx = 540; T1 = 3.7
    O.yaz(tv, "248 okunmamış mesaj.", cx, 380, "serif", 88, O.METIN, alfa=cik(t, T1), hiza="orta")
    yazG(tv, "Hiçbiri seninle ilgili değil.", cx, 482, t, 1.9, "serif", 70, KOYU, "orta", son=T1)
    a = cik(t, T1, 0.35)
    if a > 0.01:                                                   # kalabalık, alakasız grup
        dx = -260 * (1 - a) ** 2
        kart(tv, 100 + dx, 580, 980 + dx, 1500, 44, (240, 236, 232), a, 0.12)
        O.kutu(tv, 100 + dx, 580, 980 + dx, 700, 44, (226, 221, 216), a)
        O.yaz(tv, "Anneler grubu", 150 + dx, 656, "nunito", 42, (110, 100, 94), 800, a)
        O.yaz(tv, "743 kişi", 950 + dx, 656, "nunito", 32, GRI, 700, a, "sag")
        n = (t - 0.25) / 0.30                                      # 0,30 sn'de bir yeni mesaj; liste yukarı kayar
        for i, m in enumerate(GURULTU):
            if n < i: break
            y = 1400 - (min(n, len(GURULTU) - 0.001) - i) * 104 - 20 * (1 - zip_(t, 0.25 + 0.30 * i, 0.3))
            if y < 720: continue
            g = min(1, (y - 700) / 60); sag = i % 3 == 2
            en = O.yazi_olcu(m, "nunito", 34, 600)[0] + 56
            x0 = (940 - en if sag else 140) + dx + 6 * np.sin(t * 9 + i)
            O.kutu(tv, x0, y - 62, x0 + en, y + 16, 26, (255, 255, 255) if not sag else (228, 224, 220), a * g)
            O.yaz(tv, m, x0 + 28, y - 10, "nunito", 34, (120, 110, 104), 600, a * g)
        say = int(min(248, 60 + 190 * O.ara(t, 0.2, 3.2)))
        O.daire(tv, 940 + dx, 592, 46 + 4 * np.sin(t * 12), (226, 84, 84), a); O.yaz(tv, str(say), 940 + dx, 606, "nunito", 36, O.BEYAZ, 800, a, "orta")
    yazG(tv, "Annea'da grubun", cx, 380, t, T1 + 0.15, "serif", 92, O.METIN, "orta")
    yazG(tv, "sana göre.", cx, 488, t, T1 + 0.5, "serif", 92, KOYU, "orta")
    x = 100
    for i, (m, r) in enumerate([("Beşiktaş", O.YAVRUAGZI_ACIK), ("0–6 ay", O.NIL_ACIK), ("Uyku", (253, 241, 216)), ("Emzirme", (238, 232, 250))]):   # eşleşme etiketleri
        t0 = T1 + 0.8 + 0.28 * i; a = gir(t, t0); en = O.yazi_olcu(m, "nunito", 40, 800)[0] + 64
        if a > 0.01:
            y = 610 + 24 * (1 - zip_(t, t0)); kart(tv, x, y, x + en, y + 84, 42, r, a, 0.10); O.yaz(tv, m, x + en / 2, y + 58, "nunito", 40, O.METIN, 800, a, "orta")
        x += en + 18
    T2 = T1 + 2.0; a = gir(t, T2)
    if a > 0.01:                                                   # doğru grup
        y0 = 750 + 46 * (1 - zip_(t, T2))
        kart(tv, 100, y0, 980, y0 + 700, 46, O.BEYAZ, a)
        O.yaz(tv, "Beşiktaş · 0–6 ay anneleri", 150, y0 + 90, "nunito", 46, O.METIN, 800, a)
        for k, tip in enumerate("abed"): O.yapistir(tv, O.avatar(72, tip), 186 + 54 * k, y0 + 164, a)
        O.yaz(tv, "128 anne · hepsi doğrulanmış", 420, y0 + 178, "nunito", 34, MINT_K, 700, a)
        O.kutu(tv, 150, y0 + 226, 930, y0 + 229, 1, O.CIZGI_GRI, a)
        for k, (ad, tip, m) in enumerate([("Elif", "a", "Gece uykusu için ne yaptınız?"), ("Zeynep", "b", "Yarın 10.30 parkta buluşuyoruz."), ("Selin", "e", "Emzirme yastığım boşta, isteyen?")]):
            t0 = T2 + 0.5 + 0.4 * k; b = gir(t, t0)
            if b > 0.01: balon(tv, [m], 140, y0 + 256 + 142 * k + 28 * (1 - zip_(t, t0)), a * b, ad=ad, tip=tip, renk=(250, 246, 242), boyut=38)
    yazG(tv, "Alakasız tek mesaj yok.", cx, 1560, t, T2 + 1.9, "serif", 78, O.METIN, "orta")
    return tv


# ------------------------------------------------------------------ 9. ekran: ekransız büyüsün
def _oyuncak(tv, tur, cx, cy, r, a=1.0, aci=0.0):
    O.daire(tv, cx + r * 0.10, cy + r * 0.16, r * 0.95, (110, 70, 45), 0.14 * a)
    if tur == "top":
        O.daire(tv, cx, cy, r, PEMBE, a)
        for q in (0.0, 2.1, 4.2):
            P = np.concatenate([[(cx, cy)], [(cx + r * np.cos(aci + q + u), cy + r * np.sin(aci + q + u)) for u in np.linspace(0, 0.9, 10)]])
            O.cokgen(tv, P.astype(np.float32), [O.BEYAZ, MINT, O.BAL][int(q)//2], a)
        O.daire(tv, cx, cy, r * 0.22, O.BEYAZ, a)
    elif tur in "ABC":
        renk = {"A": MINT, "B": O.BAL, "C": O.LAVANTA}[tur]
        O.kutu(tv, cx - r, cy - r, cx + r, cy + r, r * 0.24, renk, a); O.kutu(tv, cx - r * 0.72, cy - r * 0.72, cx + r * 0.72, cy + r * 0.72, r * 0.16, (255, 250, 240), 0.9 * a)
        O.yaz(tv, tur, cx, cy + r * 0.42, "serif", r * 1.2, renk, alfa=a, hiza="orta")
    elif tur == "ucurtma":
        P = np.array([(0, -1.2), (0.85, 0), (0, 1.0), (-0.85, 0)], np.float32) * r + (cx, cy)
        O.cokgen(tv, P, PEMBE, a); O.cokgen(tv, np.array([(0, -1.2), (0.85, 0), (0, 0)], np.float32) * r + (cx, cy), (255, 190, 200), a)
        yy = np.linspace(0, r * 1.6, 16); O.cizgi_ince(tv, np.stack([cx + r * 0.25 * np.sin(yy / (r * 0.3) + aci * 3), cy + r + yy], 1), MINT_K, max(3, r * 0.06), a)
    elif tur == "kova":
        P = np.array([(-0.8, -0.7), (0.8, -0.7), (0.58, 0.8), (-0.58, 0.8)], np.float32) * r + (cx, cy)
        O.cokgen(tv, P, O.BAL, a); O.kutu(tv, cx - r * 0.9, cy - r * 0.86, cx + r * 0.9, cy - r * 0.58, r * 0.12, (246, 200, 110), a)

OYUNCAK = [("top", -90, 1.25), ("A", -30, 0.9), ("ucurtma", 30, 1.1), ("kova", 90, 0.95), ("B", 150, 0.9), ("C", 210, 0.9)]

def s_ekran(t, w, K):
    tv = O.zemin(t, K); cx = 540; T1 = 3.9
    u = O.yumusak(O.ara(t, 1.2, 3.5)); dk = int(round(160 * (1 - u)))
    O.yaz(tv, "Bugünkü ekran süresi", cx, 330, "nunito", 44, GRI, 700, cik(t, T1), "orta")
    sure_y = f"{dk // 60} sa {dk % 60:02d} dk" if dk >= 60 else f"{dk} dk"
    O.yaz(tv, sure_y, cx, 500, "serif", 150, KOYU if dk > 0 else MINT_K, alfa=cik(t, T1), hiza="orta")
    a = cik(t, T1, 0.4)
    if a > 0.01:                                                   # tablet: süre düştükçe söner
        s_ = 1 - 0.18 * u; hw, hh = 330 * s_, 220 * s_; cy = 960 + 120 * (1 - a)
        O.golge(tv, cx - hw, cy - hh, cx + hw, cy + hh, 40, bulanik=30, alfa=0.25 * a, dy=16)
        O.kutu(tv, cx - hw, cy - hh, cx + hw, cy + hh, 40, (52, 46, 58), a)
        par = (1 - u) * (0.8 + 0.2 * np.sin(t * 9))
        ek = tuple(int(v) for v in O.kar(np.array([40, 36, 46.0]), np.array([120, 170, 230.0]), par))
        O.kutu(tv, cx - hw + 22, cy - hh + 22, cx + hw - 22, cy + hh - 22, 24, ek, a)
        O.cokgen(tv, np.array([(-34, -44), (46, 0), (-34, 44)], np.float32) * s_ + (cx, cy), O.BEYAZ, 0.9 * a * (1 - O.ara(u, 0.15, 0.5)))
        if u > 0.6: O.yaz(tv, "kapandı", cx, cy + 14, "nunito", 40, (150, 140, 150), 700, a * O.ara(u, 0.6, 1.0), "orta")
    yazG(tv, "Ekran kapanınca", cx, 400, t, T1 + 0.1, "serif", 96, O.METIN, "orta")
    yazG(tv, "mahalle açılıyor.", cx, 510, t, T1 + 0.55, "serif", 96, KOYU, "orta")
    b = gir(t, T1 + 0.3, 0.5)
    if b > 0.01:                                                   # çimen ve oyuncaklar
        cy = 1060; O.daire(tv, cx, cy, 400 * (0.9 + 0.1 * zip_(t, T1 + 0.3)), (214, 238, 222), b); O.daire(tv, cx, cy, 300, (200, 232, 212), 0.7 * b)
        for i, (tur, derece, boy) in enumerate(OYUNCAK):
            t0 = T1 + 0.9 + 0.16 * i; p = zip_(t, t0, 0.45) if t >= t0 else 0.0
            if p < 0.35: continue
            q = np.radians(derece); zp = 10 * abs(np.sin((t - t0) * 3 + i))
            _oyuncak(tv, tur, cx + 255 * np.cos(q), cy + 255 * np.sin(q) - zp, 74 * boy * p, 1.0, t * 0.8 + i)
        c = gir(t, T1 + 2.1)
        if c > 0.01:
            kart(tv, cx - 250, cy - 62, cx + 250, cy + 62, 44, O.BEYAZ, c, 0.14)
            O.yaz(tv, "Parkta oyun · 16.00", cx, cy - 4, "nunito", 40, O.METIN, 800, c, "orta"); O.yaz(tv, "6 çocuk geliyor", cx, cy + 40, "nunito", 32, MINT_K, 700, c, "orta")
    yazG(tv, "Çocuklar ekransız büyüsün.", cx, 1590, t, T1 + 3.0, "serif", 72, O.METIN, "orta")
    return tv


# ------------------------------------------------------------------ 10. tanıdık: adını bilen bir mahalle
SELAM = [(0.20, "Merhaba Defne!", "a", "sag"), (0.46, "Günaydın Defne!", "b", "solust"), (0.72, "Defne, parka mı?", "d", "ust"), (0.97, "Defne geldi!", "e", "alt")]

def s_tanidik(t, w, K):
    tv = O.zemin(t, K); cx = 540; T1 = 7.0; y0 = 640
    O.yaz(tv, "Çocuğunun adını", cx, 380, "serif", 92, O.METIN, alfa=cik(t, T1), hiza="orta")
    yazG(tv, "kaç komşu biliyor?", cx, 488, t, 0.4, "serif", 92, KOYU, "orta", son=T1)
    yazG(tv, "Annea'da mahalle", cx, 380, t, T1 + 0.1, "serif", 92, O.METIN, "orta")
    yazG(tv, "birbirini tanır.", cx, 488, t, T1 + 0.5, "serif", 92, MINT_K, "orta")
    kart(tv, 90, y0, 990, y0 + 720, 44, (229, 243, 236), 1.0)
    for yy in (150, 340, 530): O.kutu(tv, 90, y0 + yy, 990, y0 + yy + 22, 2, O.BEYAZ, 0.9)
    for xx in (300, 540, 780): O.kutu(tv, xx, y0, xx + 22, y0 + 720, 2, O.BEYAZ, 0.9)
    for bx, by, r in [(140, 40, MINT), (380, 220, (253, 241, 216)), (620, 40, (253, 227, 216)), (840, 420, MINT), (380, 420, (238, 232, 250)), (140, 610, (253, 241, 216)), (620, 610, (253, 227, 216)), (840, 220, (238, 232, 250))]:
        O.kutu(tv, bx, y0 + by, bx + 110, y0 + by + 70, 12, r, 0.5)
    P = np.array([(190, y0 + 541), (311, y0 + 541), (311, y0 + 351), (551, y0 + 351), (551, y0 + 161), (791, y0 + 161), (880, y0 + 161)], np.float32)
    u = O.ara(t, 0.9, 6.3); u = u * u * (3 - 2 * u) * 0.4 + u * 0.6
    O.pin(tv, 190, y0 + 541, 84, PEMBE, delik=O.BEYAZ); O.pin(tv, 880, y0 + 161, 84, MINT, delik=O.BEYAZ)
    O.yaz(tv, "Ev", 190, y0 + 596, "nunito", 30, O.METIN, 800, 1.0, "orta"); O.yaz(tv, "Park", 880, y0 + 62, "nunito", 30, O.METIN, 800, 1.0, "orta")
    if u > 0.005: O.cizgi(tv, O.yol_parca(P, 0, u), 10, 1.0, PEMBE, 0.7)
    say = 0
    for f, m, tip, yon in SELAM:
        t0 = 0.9 + 5.4 * f - 0.25
        if t < t0: continue
        say += 1; a = gir(t, t0); x, y = O.yol_nokta(P, f); en = O.yazi_olcu(m, "nunito", 34, 700)[0] + 112
        bx, by = {"sag": (x + 34, y - 40), "solust": (521 - en, y - 128), "ust": (x - en / 2, y - 128), "alt": (970 - en, y + 44)}[yon]
        bx = float(np.clip(bx, 110, 970 - en)); by += 16 * (1 - zip_(t, t0))
        kart(tv, bx, by, bx + en, by + 80, 40, O.BEYAZ, a, 0.14)
        O.yapistir(tv, O.avatar(64, tip), bx + 44, by + 40, a); O.yaz(tv, m, bx + 86, by + 52, "nunito", 34, O.METIN, 700, a)
    x, y = O.yol_nokta(P, u); zp = 6 * abs(np.sin(t * 9)) * (0 < u < 1)
    O.daire(tv, x + 4, y + 8, 22, (110, 70, 45), 0.2); O.daire(tv, x, y - zp, 22, O.BEYAZ); O.daire(tv, x, y - zp, 15, KOYU)
    son = t > T1 + 0.9; n = 12 if son else say
    kart(tv, 250, y0 + 760, 830, y0 + 850, 45, O.BEYAZ, 1.0, 0.12)
    O.yaz(tv, f"Defne'yi tanıyan komşu: {n}", cx, y0 + 820, "nunito", 40, MINT_K if son else O.METIN, 800, 1.0, "orta", olcek=1 + 0.10 * np.exp(-max(0, t - T1 - 0.9) * 6) * son)
    yazG(tv, "Adını bilen bir mahallede büyüsün.", cx, 1620, t, T1 + 1.3, "serif", 62, O.METIN, "orta")
    return tv


# ------------------------------------------------------------------ 11. talepweb: düğme web sayfasına taşır
_SARI, _SARI_Y = (253, 241, 216), (150, 105, 40)
TW_V = {
    "talepweb": dict(b1="Bakıcı mı lazım?", dugme="Bakıcı talep et", sayfa="Bakıcı talebi", b3="Başvuran bakıcılar,",
                     alan=[("Ne zaman", "Cumartesi · 19.00–23.00"), ("Kimin için", "Defne · 14 aylık"), ("Nerede", "Evimizde · Beşiktaş")],
                     sonuc=[("Ayşe Hanım", "d", "8 yıl deneyim · cumartesi uygun", "Talep sayfasından", _SARI, _SARI_Y), ("Elif", "a", "Ayten Hanım'ı öneririm, iki yıldır bizde.", "Komşu önerisi", O.NIL_ACIK, MINT_K)]),
    "temizlik": dict(b1="Ev temizliği mi lazım?", dugme="Temizlik talep et", sayfa="Temizlik talebi", b3="Başvuranlar,",
                     alan=[("Ne zaman", "Perşembe · 10.00–14.00"), ("Ne kadar", "3+1 · genel temizlik"), ("Nerede", "Beşiktaş")],
                     sonuc=[("Fatma Hanım", "c", "6 yıl deneyim · perşembe uygun", "Talep sayfasından", _SARI, _SARI_Y), ("Zeynep", "b", "Üç yıldır bize geliyor, çok memnunuz.", "Komşu önerisi", O.NIL_ACIK, MINT_K)]),
    "usta": dict(b1="Usta mı lazım?", dugme="Usta talep et", sayfa="Usta talebi", b3="Başvuran ustalar,",
                 alan=[("Ne işi", "Mutfak musluğu damlatıyor"), ("Ne zaman", "Bu hafta · akşam 6'dan sonra"), ("Nerede", "Beşiktaş")],
                 sonuc=[("Hasan Usta", "f", "Tesisat · 12 yıl · yarın akşam uygun", "Talep sayfasından", _SARI, _SARI_Y), ("Selin", "e", "Bizim kombiyi de o yaptı, eli temiz.", "Komşu önerisi", O.NIL_ACIK, MINT_K)]),
}

def _dugme(tv, cx, by, yazi, t, TD, a, sonra=None, en=380):
    bas = t >= TD; nb = 1 + 0.03 * np.sin(t * 6) * (0 if bas else 1) - 0.05 * np.exp(-max(0, t - TD) * 14) * bas
    bw, bh = en * nb, 52 * nb; oldu = sonra is not None and t > TD + 0.12
    O.golge(tv, cx - bw, by - bh, cx + bw, by + bh, 52, bulanik=22, alfa=0.2 * a, dy=10, renk=(150, 70, 80))
    O.kutu(tv, cx - bw, by - bh, cx + bw, by + bh, 52, MINT if oldu else PEMBE, a)
    O.yaz(tv, sonra if oldu else yazi, cx, by + 16, "nunito", 46, O.METIN, 800, a, "orta")
    if bas:
        for k in range(2): O.halka(tv, cx, by, 60 + 420 * O.cik(O.ara(t, TD + 0.1 * k, TD + 0.7 + 0.1 * k)), 0.5 * (1 - O.ara(t, TD + 0.1 * k, TD + 0.7 + 0.1 * k)) * a, PEMBE, 6)

def s_talepweb(t, w, K, v="talepweb"):
    V = TW_V[v]; tv = O.zemin(t, K); cx = 540; T1, T2 = 2.5, 6.3
    O.yaz(tv, V["b1"], cx, 380, "serif", 92 if len(V["b1"]) < 19 else 80, O.METIN, alfa=cik(t, T1), hiza="orta")
    yazG(tv, "Tek düğme yeter.", cx, 488, t, 0.35, "serif", 92, KOYU, "orta", son=T1)
    yazG(tv, "Düğme seni", cx, 380, t, T1 + 0.1, "serif", 92, O.METIN, "orta", son=T2)
    yazG(tv, "talep sayfasına taşır.", cx, 488, t, T1 + 0.45, "serif", 92, KOYU, "orta", son=T2)
    yazG(tv, V["b3"], cx, 380, t, T2 + 0.1, "serif", 92, O.METIN, "orta")
    yazG(tv, "üstüne komşu önerisi.", cx, 488, t, T2 + 0.5, "serif", 92, MINT_K, "orta")
    a = cik(t, T1 + 0.25, 0.3)
    if a > 0.01:                                                   # uygulama kartı
        y0 = 700 + 50 * (1 - O.cik(O.ara(t, -0.2, 0.4)))
        kart(tv, 100, y0, 980, y0 + 430, 46, O.BEYAZ, a)
        O.yaz(tv, "Mahallen", 160, y0 + 96, "nunito", 50, O.METIN, 800, a)
        O.yaz(tv, "Beşiktaş · 128 doğrulanmış anne", 160, y0 + 156, "nunito", 34, GRI, 700, a)
        _dugme(tv, cx, y0 + 310, V["dugme"], t, 1.7, a)
    b = gir(t, T1, 0.5) * cik(t, T2 + 0.1, 0.3)
    if b > 0.01:                                                   # tarayıcı penceresi
        y0 = 620 + 900 * (1 - O.cik(O.ara(t, T1, T1 + 0.55))) - 50 * (1 - cik(t, T2 + 0.1, 0.3))
        kart(tv, 70, y0, 1010, y0 + 940, 44, O.BEYAZ, b, 0.2)
        O.kutu(tv, 70, y0, 1010, y0 + 110, 44, (244, 236, 228), b); O.kutu(tv, 70, y0 + 66, 1010, y0 + 110, 0, (244, 236, 228), b)
        for k, r in enumerate([PEMBE, O.BAL, MINT]): O.daire(tv, 124 + 44 * k, y0 + 56, 13, r, b)
        O.kutu(tv, 270, y0 + 26, 950, y0 + 86, 30, O.BEYAZ, b)
        O.daire(tv, 306, y0 + 56, 9, MINT_K, b); O.yaz(tv, "annea.app", 330, y0 + 69, "nunito", 34, O.METIN, 700, b)
        O.yaz(tv, V["sayfa"], 130, y0 + 204, "nunito", 52, O.METIN, 800, b)
        for i, (et, deger) in enumerate(V["alan"]):
            t0 = T1 + 0.8 + 0.5 * i; y = y0 + 290 + 150 * i
            O.yaz(tv, et, 130, y, "nunito", 32, GRI, 700, b)
            O.kutu(tv, 130, y + 22, 950, y + 102, 22, (248, 242, 236), b)
            d = gir(t, t0)
            if d > 0.01: O.yaz(tv, deger, 160 + 16 * (1 - zip_(t, t0)), y + 76, "nunito", 40, O.METIN, 700, b * d)
        _dugme(tv, cx, y0 + 820, "Talebi gönder", t, T1 + 2.6, b, "Talebin alındı")
    for i, (ad, tip, satir, etiket, er, ey) in enumerate(V["sonuc"]):   # iki kaynak
        t0 = T2 + 0.6 + 0.6 * i; a = gir(t, t0)
        if a < 0.01: continue
        y0 = 640 + 330 * i + 44 * (1 - zip_(t, t0))
        kart(tv, 100, y0, 980, y0 + 290, 40, O.BEYAZ, a)
        en = O.yazi_olcu(etiket, "nunito", 30, 800)[0] + 56
        O.kutu(tv, 150, y0 + 36, 150 + en, y0 + 90, 27, er, a); O.yaz(tv, etiket, 150 + en / 2, y0 + 74, "nunito", 30, ey, 800, a, "orta")
        O.yapistir(tv, O.avatar(110, tip), 206, y0 + 190, a)
        O.yaz(tv, ad, 290, y0 + 170, "nunito", 44, O.METIN, 800, a)
        O.yaz(tv, satir, 290, y0 + 226, "nunito", 34, O.METIN, 600, a)
    yazG(tv, "Talep et,", cx, 1420, t, 8.1, "serif", 80, O.METIN, "orta")
    k = O.yazi_olcu("gerisi sana gelsin.", "serif", 80)[0]
    yazG(tv, "gerisi sana gelsin.", cx, 1516, t, 8.5, "serif", 80, KOYU, "orta")
    alt_cizgi(tv, cx - k / 2, cx + k / 2, 1542, O.cik(O.ara(t, 8.8, 9.25)))
    return tv


# ------------------------------------------------------------------ 12. ilkhafta: eve yeni gelen anneye mahalle sofrası
SOFRA = [("Pzt", "Elif", "a", "Mercimek çorbası"), ("Sal", "Zeynep", "b", "Ispanaklı börek"), ("Çar", "Selin", "e", "Fırın makarna"),
         ("Per", "Merve", "d", "Tavuk sote"), ("Cum", "Ayşe", "c", "Zeytinyağlı fasulye")]

def s_ilkhafta(t, w, K):
    tv = O.zemin(t, K); cx = 540; T1 = 6.6
    O.yaz(tv, "Eve yeni geldiniz.", cx, 330, "serif", 92, O.METIN, alfa=cik(t, T1), hiza="orta")
    yazG(tv, "Yemeği kim düşünecek?", cx, 438, t, 0.4, "serif", 84, KOYU, "orta", son=T1)
    yazG(tv, "İlk hafta", cx, 330, t, T1 + 0.1, "serif", 92, O.METIN, "orta")
    yazG(tv, "mahalle sofrayı kurar.", cx, 438, t, T1 + 0.5, "serif", 84, MINT_K, "orta")
    y0 = 560; kart(tv, 90, y0, 990, y0 + 890, 46, O.BEYAZ, 1.0)
    O.yaz(tv, "Hoş geldin haftası", 150, y0 + 92, "nunito", 50, O.METIN, 800)
    dolu = sum(t >= 1.5 + 0.85 * i for i in range(5))
    O.yaz(tv, f"{dolu}/5 gün dolu", 930, y0 + 90, "nunito", 34, MINT_K if dolu == 5 else GRI, 800, 1.0, "sag")
    for i, (gun, ad, tip, yemek) in enumerate(SOFRA):
        y = y0 + 140 + 146 * i; t0 = 1.5 + 0.85 * i; a = gir(t, t0)
        O.kutu(tv, 140, y, 940, y + 124, 30, tuple(int(v) for v in O.kar(np.array([248, 242, 236.0]), np.array(O.NIL_ACIK, float), a)), 1.0)
        O.daire(tv, 208, y + 62, 46, O.BEYAZ); O.yaz(tv, gun, 208, y + 76, "nunito", 34, O.METIN, 800, 1.0, "orta")
        if a < 0.01: O.yaz(tv, "boş", 290, y + 76, "nunito", 36, GRI, 600, 0.6); continue
        k = zip_(t, t0)
        O.yapistir(tv, O.avatar(int(84 * (0.6 + 0.4 * k)), tip), 316, y + 62, a)
        O.yaz(tv, yemek, 384, y + 56, "nunito", 40, O.METIN, 800, a); O.yaz(tv, f"{ad} getiriyor", 384, y + 100, "nunito", 30, MINT_K, 700, a)
        O.daire(tv, 884, y + 62, 26 * k, MINT, a); O.cizgi_ince(tv, np.array([(872, y + 62), (881, y + 72), (897, y + 52)], np.float32), O.BEYAZ, 6, a)
    yazG(tv, "Sen sadece bebeğine bak.", cx, 1560, t, T1 + 1.5, "serif", 76, O.METIN, "orta")
    return tv


# ------------------------------------------------------------------ 13. eczane: gece yarısı tek soru, iki dakikada cevap
def s_eczane(t, w, K):
    tv = _gece_zemin(K).copy(); cx = 540; T1 = 5.6
    O.yaz(tv, "Pazar gecesi", cx, 250, "nunito", 40, (200, 190, 215), 700, 1.0, "orta")
    O.yaz(tv, "23:40", cx, 420, "serif", 190, (255, 246, 232), alfa=1.0, hiza="orta")
    yazG(tv, "Ateş düşürücü bitti.", cx, 520, t, 0.5, "nunito", 50, (255, 246, 232), "orta", 600, son=T1)
    yazG(tv, "İki dakikada cevap.", cx, 520, t, T1 + 0.1, "serif", 66, (255, 214, 220), "orta")
    a = gir(t, 1.5)
    if a > 0.01: balon(tv, ["Nöbetçi eczane nerede?"], 960, 640 + 30 * (1 - zip_(t, 1.5)), a, sag=True, renk=PEMBE)
    for i, (ad, tip, m) in enumerate([("Zeynep", "b", ["Çarşıdaki açık, az önce oradaydım."]), ("Elif", "a", ["400 metre, köşedeki. Geçmiş olsun!"])]):
        t0 = 2.7 + 0.9 * i; a = gir(t, t0)
        if a > 0.01: balon(tv, m, 120, 800 + 150 * i + 30 * (1 - zip_(t, t0)), a, ad=ad, tip=tip, boyut=40)
    b = gir(t, 4.4, 0.4)
    if b > 0.01:                                                   # küçük harita kartı
        y0 = 1130 + 40 * (1 - zip_(t, 4.4)); kart(tv, 120, y0, 960, y0 + 330, 40, (240, 246, 242), b, 0.3)
        for yy in (110, 220): O.kutu(tv, 120, y0 + yy, 960, y0 + yy + 18, 2, O.BEYAZ, 0.9 * b)
        for xx in (330, 560, 780): O.kutu(tv, xx, y0, xx + 18, y0 + 330, 2, O.BEYAZ, 0.9 * b)
        P = np.array([(220, y0 + 229), (569, y0 + 229), (569, y0 + 119), (800, y0 + 119)], np.float32); u = O.yumusak(O.ara(t, 4.7, 5.9))
        O.pin(tv, 220, y0 + 229, 70, PEMBE, alfa=b, delik=O.BEYAZ)
        if u > 0.005: O.cizgi(tv, O.yol_parca(P, 0, u), 9, b, PEMBE, 0.7)
        if u > 0.95:
            O.daire(tv, 800, y0 + 119, 40 * zip_(t, 5.85), MINT, b); O.kutu(tv, 780, y0 + 111, 820, y0 + 127, 3, O.BEYAZ, b); O.kutu(tv, 792, y0 + 99, 808, y0 + 139, 3, O.BEYAZ, b)
            O.yaz(tv, "Nöbetçi eczane · 400 m", 930, y0 + 196, "nunito", 30, O.METIN, 800, b * gir(t, 5.9), "sag")
    yazG(tv, "Gece yarısı bile", cx, 1560, t, T1 + 1.3, "serif", 72, (255, 246, 232), "orta")
    yazG(tv, "mahallen uyanık.", cx, 1650, t, T1 + 1.7, "serif", 72, (255, 214, 220), "orta")
    return tv


SAHNE = {"gece": s_gece, "liste": s_liste, "bakici": s_bakici, "tulum": s_tulum, "kahve": s_kahve, "soz": s_soz,
         "araba": lambda t, w, K: s_tulum(t, w, K, "araba"), "puset": lambda t, w, K: s_tulum(t, w, K, "puset"), "gece2": lambda t, w, K: s_gece(t, w, K, "gece2"), "liste2": lambda t, w, K: s_liste(t, w, K, "liste2"),
         "talep": s_talep, "grup": s_grup, "ekran": s_ekran, "tanidik": s_tanidik, "talepweb": s_talepweb, "temizlik": lambda t, w, K: s_talepweb(t, w, K, "temizlik"), "usta": lambda t, w, K: s_talepweb(t, w, K, "usta"),
         "ilkhafta": s_ilkhafta, "eczane": s_eczane}
# Seslendirmesi henüz olmayan reels'ler: (gövde süresi, {kelime sırası: an}). Sahne fonksiyonları aynı sıraları kullanır.
ELLE = {
    "ptalep": (10.3, {}), "ptemizlik": (10.3, {}), "p06": (10.4, {}), "ppov": (10.3, {}), "pfark": (10.3, {}), "pilk3": (10.3, {}), "pguven": (10.3, {}), "ptakas": (10.3, {}), "pbulus": (10.3, {}), "sinternet": (10.3, {}), "srobot": (10.3, {}), "silan": (10.3, {}), "stemiz": (10.3, {}), "sgrup": (10.3, {}), "sbahar": (10.3, {}), "stuba": (10.3, {}), "sfulya": (10.3, {}), "skubra": (10.3, {}), "skomsu": (10.3, {}), "spelin": (10.3, {}), "sped1": (10.3, {}), "sped2": (10.3, {}), "sped3": (10.3, {}), "sped4": (10.3, {}),          # pudra görünümlü reels (film/pudra_reels.py)
    "puset": (10.2, {2: 0.5, 5: 1.5, 8: 2.9, 10: 4.2, 13: 5.6, 15: 5.8, 17: 6.8, 18: 7.0, 19: 7.6, 23: 8.3}),
    "araba": (10.2, {2: 0.5, 5: 1.5, 8: 2.9, 10: 4.2, 13: 5.6, 15: 5.8, 17: 6.8, 18: 7.0, 19: 7.6, 23: 8.3}),
    "gece2": (9.6, {3: 0.7, 5: 1.5, 7: 2.5, 9: 2.8, 12: 3.7, 13: 4.6, 17: 6.3, 18: 6.6, 19: 6.9}),
    "liste2": (9.8, {2: 0.5, 4: 1.1, 8: 1.7, 11: 2.6, 17: 4.2, 19: 4.3, 22: 5.3, 23: 7.0, 24: 7.3, 25: 7.6}),
    "talep": (10.0, {}), "grup": (10.2, {}), "ekran": (9.6, {}), "tanidik": (10.4, {}), "talepweb": (10.3, {}), "temizlik": (10.3, {}), "usta": (10.3, {}), "ilkhafta": (10.2, {}), "eczane": (9.6, {}),
}
# Doğal sesler (ses/dogal, ElevenLabs ses efekti): sentetik tık ve çan yok.
# ORTAM: (dosya, başlangıç, kazanç). EFEKT: (an, dosya, kazanç, pan)
ORTAM = {"sped1": lambda w: [("ev_ortam", 0.0, 0.6)], "sped2": lambda w: [("ev_ortam", 0.0, 0.6)], "sped3": lambda w: [("ev_ortam", 0.0, 0.6)], "sped4": lambda w: [("ev_ortam", 0.0, 0.6)],
         "sbahar": lambda w: [("ev_ortam", 0.0, 0.6)], "stuba": lambda w: [("ev_ortam", 0.0, 0.6)], "sfulya": lambda w: [("ev_ortam", 0.0, 0.6)], "skubra": lambda w: [("ev_ortam", 0.0, 0.6)], "skomsu": lambda w: [("ev_ortam", 0.0, 0.6)], "spelin": lambda w: [("park", 0.0, 0.6)],
         "sinternet": lambda w: [("ev_ortam", 0.0, 0.6)], "srobot": lambda w: [("ev_ortam", 0.0, 0.6)], "silan": lambda w: [("ev_ortam", 0.0, 0.6)], "stemiz": lambda w: [("ev_ortam", 0.0, 0.6)], "sgrup": lambda w: [("ev_ortam", 0.0, 0.6)],
         "ppov": lambda w: [("ev_ortam", 0.0, 0.7)], "pfark": lambda w: [("ev_ortam", 0.0, 0.6)], "pilk3": lambda w: [("ev_ortam", 0.0, 0.6)], "pguven": lambda w: [("ev_ortam", 0.0, 0.6)], "ptakas": lambda w: [("ev_ortam", 0.0, 0.6)], "pbulus": lambda w: [("park", 0.0, 0.9)],
         "ptalep": lambda w: [("ev_ortam", 0.0, 0.8)], "ptemizlik": lambda w: [("ev_ortam", 0.0, 0.8)], "p06": lambda w: [("ev_ortam", 0.0, 0.6), ("park", 5.4, 0.7)],
         "gece": lambda w: [("gece_ortam", 0.0, 1.0)], "liste": lambda w: [("ev_ortam", 0.0, 0.8)], "bakici": lambda w: [("ev_ortam", 0.0, 0.8)],
         "tulum": lambda w: [("ev_ortam", 0.0, 0.8)], "araba": lambda w: [("ev_ortam", 0.0, 0.8)], "puset": lambda w: [("ev_ortam", 0.0, 0.8)], "gece2": lambda w: [("gece_ortam", 0.0, 1.0)], "liste2": lambda w: [("ev_ortam", 0.0, 0.8)],
         "talep": lambda w: [("ev_ortam", 0.0, 0.8)], "ekran": lambda w: [("ev_ortam", 0.0, 0.6), ("park", 3.9, 1.0)], "tanidik": lambda w: [("park", 0.0, 0.8)], "talepweb": lambda w: [("ev_ortam", 0.0, 0.8)], "temizlik": lambda w: [("ev_ortam", 0.0, 0.8)], "usta": lambda w: [("ev_ortam", 0.0, 0.8)],
         "ilkhafta": lambda w: [("ev_ortam", 0.0, 0.8)], "eczane": lambda w: [("gece_ortam", 0.0, 1.0)], "grup": lambda w: [("ev_ortam", 0.0, 0.8)], "kahve": lambda w: [("ev_ortam", 0.0, 0.7), ("park", w[13] - 0.3, 1.0)], "soz": lambda w: [("ev_ortam", 0.0, 0.6)]}
EFEKT = {
    "sped1": lambda w: [(3.4, "kumas", 0.5, 0), (5.15, "dokunus", 0.7, 0), (7.0, "kumas", 0.5, 0)], "sped2": lambda w: [(2.35, "kalem", 0.5, 0), (3.4, "kumas", 0.5, 0), (7.0, "kumas", 0.5, 0)], "sped3": lambda w: [(3.4, "kumas", 0.5, 0), (5.15, "dokunus", 0.7, 0), (7.0, "kumas", 0.5, 0)], "sped4": lambda w: [(3.4, "kumas", 0.5, 0), (7.0, "kumas", 0.5, 0)],
    "sbahar": lambda w: [(2.35, "kalem", 0.5, 0), (3.4, "kumas", 0.5, 0), (7.0, "kumas", 0.5, 0)], "stuba": lambda w: [(2.35, "kalem", 0.5, 0), (3.4, "kumas", 0.5, 0), (7.0, "kumas", 0.5, 0)], "sfulya": lambda w: [(2.35, "kalem", 0.5, 0), (3.4, "kumas", 0.5, 0), (7.0, "kumas", 0.5, 0)], "skubra": lambda w: [(2.35, "kalem", 0.5, 0), (3.4, "kumas", 0.5, 0), (7.0, "kumas", 0.5, 0)], "skomsu": lambda w: [(2.35, "kalem", 0.5, 0), (3.4, "kumas", 0.5, 0), (7.0, "kumas", 0.5, 0)], "spelin": lambda w: [(3.4, "kumas", 0.5, 0), (5.1, "dokunus", 0.7, 0), (7.0, "kumas", 0.5, 0)],
    "sinternet": lambda w: [(2.35, "kalem", 0.5, 0), (3.4, "kumas", 0.5, 0), (7.0, "kumas", 0.5, 0)], "srobot": lambda w: [(2.35, "kalem", 0.5, 0), (3.4, "kumas", 0.5, 0), (7.0, "kumas", 0.5, 0)],
    "silan": lambda w: [(2.35, "kalem", 0.5, 0), (3.4, "kumas", 0.5, 0), (5.1, "dokunus", 0.7, 0), (7.0, "kumas", 0.5, 0)], "stemiz": lambda w: [(2.35, "kalem", 0.5, 0), (3.4, "kumas", 0.5, 0), (5.1, "dokunus", 0.7, 0), (7.0, "kumas", 0.5, 0)],
    "sgrup": lambda w: [(2.5, "kalem", 0.5, 0), (3.4, "kumas", 0.5, 0), (7.0, "kumas", 0.5, 0)],
    "ppov": lambda w: [(1.7, "dokunus", 0.5, 0.2), (3.0, "dokunus", 0.4, -0.2), (4.0, "dokunus", 0.4, -0.2), (5.0, "dokunus", 0.4, -0.2)],
    "pfark": lambda w: [(1.8 + 1.15 * i + 0.45, "kalem", 0.35, -0.3) for i in range(4)], "pilk3": lambda w: [], "pguven": lambda w: [(3.0, "dokunus", 0.7, 0)],
    "ptakas": lambda w: [(1.4 + 1.35 * i + 0.7, "kumas", 0.6, 0.2) for i in range(4)], "pbulus": lambda w: [(4.38, "dokunus", 0.7, 0)],
    "ptalep": lambda w: [(5.08, "dokunus", 0.7, 0)], "ptemizlik": lambda w: [(5.08, "dokunus", 0.7, 0)], "p06": lambda w: [],
    "gece": lambda w: [(w[9] + 0.16 * i, "dokunus", 0.35, 0.3) for i in range(5)] + [(w[13] + 0.22 * i, "dokunus", 0.5, -0.3) for i in range(3)],
    "liste": lambda w: [(w[19] + 0.05, "dokunus", 0.5, 0.3)] + [(w[22] + 0.45 + 0.32 * i, "kalem", 1.0, -0.2) for i in range(3)],
    "bakici": lambda w: [(w[7], "dokunus", 0.5, 0)],
    "tulum": lambda w: [(w[5] - 0.05, "kumas", 1.0, -0.3), (w[8], "kumas", 0.9, 0), (w[10], "kumas", 0.9, 0.3)],
    "kahve": lambda w: [(w[8] + 0.1, "fincan", 0.8, 0)] + [(w[14] + 0.13 * i, "fincan", 0.45, float(np.cos(i))) for i in (0, 3, 6)] + [(w[20] + 0.1, "kahkaha", 0.8, 0)],
    "soz": lambda w: [],
    "puset": lambda w: [(w[5] - 0.05, "kumas", 0.8, -0.3), (w[8], "kumas", 0.7, 0), (w[10], "kumas", 0.7, 0.3)],
    "araba": lambda w: [(w[5] - 0.05, "kumas", 0.8, -0.3), (w[8], "kumas", 0.7, 0), (w[10], "kumas", 0.7, 0.3)],
    "gece2": lambda w: [(w[9] + 0.16 * i, "dokunus", 0.35, 0.3) for i in range(5)] + [(w[13] + 0.22 * i, "dokunus", 0.5, -0.3) for i in range(3)],
    "liste2": lambda w: [(w[19] + 0.05, "dokunus", 0.5, 0.3)] + [(w[22] + 0.45 + 0.32 * i, "kalem", 1.0, -0.2) for i in range(3)],
    "talep": lambda w: [(0.9, "dokunus", 0.3, -0.2), (1.6, "dokunus", 0.3, -0.2), (2.3, "dokunus", 0.3, -0.2), (3.45, "dokunus", 0.7, 0)] + [(4.75 + 0.38 * i, "kalem", 0.6, 0) for i in range(3)],
    "ekran": lambda w: [(3.5, "dokunus", 0.6, 0), (6.5, "kahkaha", 0.5, 0)], "tanidik": lambda w: [(0.9 + 5.4 * f - 0.25, "dokunus", 0.4, 0) for f in (0.20, 0.46, 0.72, 0.97)],
    "talepweb": lambda w: [(1.7, "dokunus", 0.6, 0), (5.1, "dokunus", 0.6, 0)], "temizlik": lambda w: [(1.7, "dokunus", 0.6, 0), (5.1, "dokunus", 0.6, 0)],
    "usta": lambda w: [(1.7, "dokunus", 0.6, 0), (5.1, "dokunus", 0.6, 0)], "ilkhafta": lambda w: [(1.5 + 0.85 * i, "dokunus", 0.4, 0) for i in range(5)],
    "eczane": lambda w: [(1.5, "dokunus", 0.5, 0), (2.7, "dokunus", 0.4, 0), (3.6, "dokunus", 0.4, 0)],
    "grup": lambda w: [(0.25 + 0.30 * i, "dokunus", 0.3, float(np.sin(i * 2.1))) for i in range(10)] + [(6.2 + 0.4 * i, "dokunus", 0.4, -0.2) for i in range(3)],
}


# ------------------------------------------------------------------ kare
_S = {}
def _hazirla(ad):
    cv2.setNumThreads(1)
    import sahne_son as son, kur
    _S.update(plan(ad), son=son, kur=kur)


def kare(i):
    t = i / FPS; K = O.DIKEY; g = _S["gecis"]; tv = None
    if t < g[1]:
        tv = SAHNE[_S["ad"]](t, _S["w"], K)
        s = 1 + 0.030 * O.yumusak(O.ara(t, 0, g[1]))
        tv = cv2.warpAffine(tv, cv2.getRotationMatrix2D((K.W / 2 + 14 * np.sin(t * 0.5), K.H * 0.5), 0.25 * np.sin(t * 0.7), s), (K.W, K.H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    if t >= g[0]:
        b = _S["son"].ciz(min(KAPANIS_TF + (t - g[0]), Z.SURE - 0.02), K, O.zemin(t, K))
        tv = b if tv is None else O.karistir(tv, b, O.yumusak(O.ara(t, *g)))
    return O.gren(_S["kur"].son_isleme(tv), i)


def _is(i): return kare(i).tobytes()


# ------------------------------------------------------------------ ses
def ses_kur(ad):
    import soundfile as sf, pyloudnorm as pyln, sentez as SZ
    from scipy.ndimage import maximum_filter1d, uniform_filter1d
    P = plan(ad); g0 = P["gecis"][0]; SURE = P["sure"]
    mz, sr = sf.read(f"{O.KOK}/cikti/ses/muzik.wav", dtype="float32"); fx, _ = sf.read(f"{O.KOK}/cikti/ses/efekt.wav", dtype="float32")
    N = int(SURE * sr); t = np.arange(N) / sr
    def kes(iz, t0):
        i = int(t0 * sr); p = iz[max(i, 0):i + N]; return np.pad(p, ((0, N - len(p)), (0, 0)))
    ww = np.clip((t - (g0 - 0.25)) / 0.35, 0, 1)[:, None]; son0 = KAPANIS_TF - g0
    muzik = kes(mz, 0) * np.cos(ww * np.pi / 2) + np.roll(kes(mz, max(son0, 0)), int(max(-son0, 0) * sr), 0) * np.sin(ww * np.pi / 2)
    if YENI_MUZIK:                                              # özgün reels melodisi: kapanış ölçü başına denk gelir
        import muzik_reel as MR
        stil = os.environ.get("ANNEA_MUZIK", MUZIK_STIL.get(ad, "vals"))   # Yine Bir Gülnihal düzenlemesi; "kendi": kendi melodimiz
        if stil == "kendi": stil = ""
        if stil:
            import muzik_gulnihal as MG; yeni = MG.uret(SURE, g0, sr, stil)
        else: yeni = MR.uret(SURE, g0, sr, sakin=ad in ("gece", "gece2"))
        yeni = yeni; muzik = yeni * (np.sqrt((kes(mz, 0)[:int(g0 * sr)] ** 2).mean()) / np.sqrt((yeni[:int(g0 * sr)] ** 2).mean()))
    efekt = np.zeros((N, 2), np.float32)
    def dogal(ad, tepe):
        r = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{O.KOK}/ses/dogal/{ad}.mp3", "-f", "f32le", "-ac", "2", "-ar", str(sr), "-"], capture_output=True, check=True)
        x = np.frombuffer(r.stdout, np.float32).reshape(-1, 2).copy(); return x * (tepe / max(np.abs(x).max(), 1e-6))
    for ad_, t0, kaz in ORTAM[ad](P["w"]):                      # ortam: uçtan uca, yumuşak giriş; kapanışa kadar sürer
        x = dogal(ad_, 0.16 * kaz); i = int(max(t0, 0) * sr); n = min(N - i, int((g0 + 0.3 - t0) * sr))
        y = np.concatenate([x, x[::-1]] * 3)[:n].copy(); f = int(0.5 * sr); y[:f] *= np.linspace(0, 1, f)[:, None]; y[-f:] *= np.linspace(1, 0, f)[:, None]
        efekt[i:i + n] += y
    for an, ad_, kaz, pan in EFEKT[ad](P["w"]):
        x = dogal(ad_, 0.5 * kaz); q = (pan + 1) * np.pi / 4; x = x.mean(1)[:, None] * np.array([np.cos(q), np.sin(q)], np.float32) * 1.41
        i = int(an * sr); x = x[:N - i]; efekt[i:i + len(x)] += x
    def oku(yol):
        r = subprocess.run(["ffmpeg", "-v", "error", "-i", yol, "-f", "f32le", "-ac", "1", "-ar", str(sr), "-"], capture_output=True, check=True); return np.frombuffer(r.stdout, np.float32)
    olcer = pyln.Meter(sr); vo = np.zeros(N, np.float32)
    parcalar = ([(oku(f"{O.KOK}/ses/vo_r2/{ad}_{SECIM[ad]}s.wav"), VO0)] if ad in SECIM else []) + ([] if ad == "soz" else [(oku(IMZA), g0 + 0.45)])
    for x, an in parcalar:
        x = x * 10 ** ((-16 - olcer.integrated_loudness(np.pad(x, (0, max(0, int(0.5 * sr) - len(x)))))) / 20)
        i = int(an * sr); x = x[:N - i]; vo[i:i + len(x)] += x
    zarf = uniform_filter1d(maximum_filter1d(np.abs(vo), int(0.30 * sr)), int(0.25 * sr))
    kis = (1 - 0.74 * np.clip(zarf / 0.05, 0, 1))[:, None]
    miks = np.stack([vo, vo], 1) + muzik * kis * 0.8 + efekt
    f = int(0.3 * sr); miks[-f:] *= (np.linspace(1, 0, f) ** 1.5)[:, None]
    for _ in range(3):
        miks *= 10 ** ((-14 - olcer.integrated_loudness(miks)) / 20)
        tepe = maximum_filter1d(np.abs(miks).max(1), int(0.006 * sr))
        miks *= uniform_filter1d(np.minimum(1, 0.84 / np.maximum(tepe, 1e-9)), int(0.003 * sr))[:, None]
    yol = f"{O.KOK}/cikti/reels/_{ad}.wav"; sf.write(yol, miks, sr, subtype="PCM_24")
    return yol, round(olcer.integrated_loudness(miks), 1), round(20 * np.log10(np.abs(miks).max()), 1)


def uret(ad, ses_yol):
    P = plan(ad); klasor = f"{O.KOK}/cikti/reels"; son_ad = f"{klasor}/annea_reel2_{ad}.mp4"; gecici = f"{klasor}/_gecici_{ad}.mp4"; K = O.DIKEY; n = int(round(P["sure"] * FPS))
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{K.W}x{K.H}", "-r", str(FPS), "-i", "-", "-i", ses_yol,
                           "-c:v", "libx264", "-preset", "slow", "-crf", "21", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
                           "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", "-shortest", gecici], stdin=subprocess.PIPE)
    t0 = time.time(); kapak = int((P["gecis"][0] - 0.25) * FPS)
    with mp.Pool(mp.cpu_count(), initializer=_hazirla, initargs=(ad,)) as h:
        for i, veri in enumerate(h.imap(_is, range(n), chunksize=4)):
            ff.stdin.write(veri)
            if i == kapak: cv2.imwrite(f"{klasor}/annea_reel2_{ad}.jpg", cv2.cvtColor(np.frombuffer(veri, np.uint8).reshape(K.H, K.W, 3), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92])
    ff.stdin.close(); ff.wait(); os.replace(gecici, son_ad); print(f"{son_ad}  {n} kare, {P['sure']:.2f} sn, render {time.time() - t0:.0f} sn", flush=True)


if __name__ == "__main__":
    adlar = [a for a in sys.argv[1:] if a in SAHNE] or list(SAHNE)
    os.makedirs(f"{O.KOK}/cikti/reels", exist_ok=True)
    if "--kare" in sys.argv:
        ts = sys.argv[sys.argv.index("--kare") + 1]
        for ad in adlar:
            _hazirla(ad); P = plan(ad)
            tl = np.linspace(0.05, P["gecis"][0] - 0.05, 8) if ts == "oto" else [float(x) for x in ts.split(",")]
            ks = [cv2.resize(kare(int(t * FPS)), (405, 720), interpolation=cv2.INTER_AREA) for t in tl]
            cv2.imwrite(f"/tmp/claude-0/s/699535789069/scratchpad/r2_{ad}.jpg", cv2.cvtColor(np.vstack([np.hstack(ks[:4]), np.hstack(ks[4:])]) if len(ks) == 8 else np.hstack(ks), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 88])
        sys.exit()
    for ad in adlar:
        ses_yol, lufs, tepe = ses_kur(ad); print(ad, "ses:", lufs, "LUFS", tepe, "dBFS", flush=True)
        if "--ses" not in sys.argv: uret(ad, ses_yol)
