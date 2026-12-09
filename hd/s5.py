"""S5 · Elden ele (10,0–14,0): kapı eşiği, kraft paket, çizgi kurdele olur, el değiştirir, tulum görünür, bildirim.
Yukarıdan bakış. Tüm parçalar açılışta bir kez pişirilir; kare başına yalnız yerleştirme, gölge ve çizgi çizilir."""
import functools
import numpy as np, cv2
import ortak as O
from ortak import f32, ara, yumusak, cik, gir, kar, yay

ARALIK = (10.0, 14.0)
PAY = 120                                    # kamera hareketi için tuval payı
# ---- sahne içi zamanlar (sn)
DUS_BAS, DEGME = 10.05, 10.60
SAR_BAS, SAR_YATAY, SAR_SON = 10.90, 11.25, 11.50
FIYONK = 11.52
EL1_GIR, IT_BAS, DEVIR, CEK_SON = 11.90, 12.35, 12.72, 13.05
COZ_BAS, COZ_SON = 12.95, 13.18
AC_BAS, AC_SON = 13.10, 13.50
BILDIRIM = 13.45
GECIS = 13.70

PW, PH = 520, 380                            # paket (ekranda)
A, B = PW / 2, PH / 2
UC = 46                                      # iki uçtaki sabit kıvrım payı
SERIT = 38.0                                 # kurdele eni


class Yerlesim:
    def __init__(s, bicim):
        s.bicim = bicim
        s.W, s.H = (1080, 1920) if bicim == "dikey" else (1920, 1080)
        s.TW, s.TH = s.W + 2 * PAY, s.H + 2 * PAY
        s.cx = s.TW / 2
        if bicim == "dikey":
            s.esik = PAY + 330                    # eşiğin üst kenarı
            s.paket = np.array([s.cx - 40, PAY + 1150], f32)
            s.paspas = (s.cx, PAY + 1165, 800, 560)
            s.bildirim = (s.W / 2, 150, 1.0)
        else:
            s.esik = PAY + 150
            s.paket = np.array([s.cx - 60, PAY + 640], f32)
            s.paspas = (s.cx, PAY + 655, 820, 540)
            s.bildirim = (s.W - 500, 120, 0.9)
        s.it = np.array([120, -70], f32); s.cek = np.array([55, -40], f32)


# ------------------------------------------------------------------ zemin
def _ahsap(K, rng):
    TH, TW = K.TH, K.TW
    damar = O.lif(TH, TW, 181, 3, yatay=False, ince=0.9) * 0.6 + O.lif(TH, TW, 301, 23, yatay=False, ince=3.5) * 0.8
    dalga = O.gurultu(TH, TW, 240, 4, 3)
    alb = np.zeros((TH, TW, 3), f32); yuk = np.ones((TH, TW), f32)
    gen = 172; x = -int(rng.integers(0, gen))
    while x < TW:
        a, b = max(0, x), min(TW, x + gen)
        ton = np.array([0.735, 0.585, 0.435], f32) * (0.91 + 0.17 * rng.random()) * np.array([1, 1 + 0.012 * rng.standard_normal(), 1 + 0.02 * rng.standard_normal()], f32)
        kay = int(rng.integers(0, TH))
        d = np.roll(damar[:, a:b], kay, 0); dl = np.roll(dalga[:, a:b], kay, 0)
        alb[:, a:b] = ton * (1 + 0.05 * d + 0.12 * (dl - 0.5))[..., None]
        alb[kay:, a:b] *= 0.955 + 0.09 * rng.random()                 # ek yerinin öbür yanı: başka tahta
        yuk[:, max(0, x - 2):x + 2] = 0
        yuk[kay:kay + 3, a:b] = 0
        alb[kay:kay + 3, a:b] *= 0.55; alb[:, max(0, x - 1):x + 2] *= 0.55
        if rng.random() < 0.35:                                   # budak
            bx, by = int(rng.integers(a + 30, max(a + 31, b - 30))), int(rng.integers(0, TH))
            yy, xx = np.mgrid[0:TH, a:b]; r = np.sqrt(((xx - bx) / 15.0) ** 2 + ((yy - by) / 26.0) ** 2)
            alb[:, a:b] *= (1 - 0.40 * np.exp(-r ** 2 * 1.6) + 0.07 * np.cos(r * 5) * np.exp(-r * 0.7))[..., None]
        x += gen
    yuk = cv2.GaussianBlur(yuk, (0, 0), 1.3) * 5
    return O.aydinlat(alb, yuk, spek=0.03, parlak=10, guc=1.0)


def _zemin(K):
    rng = np.random.default_rng(5); TH, TW = K.TH, K.TW; E = K.esik
    z = _ahsap(K, rng)
    yy, xx = np.mgrid[0:TH, 0:TW].astype(f32)
    # duvar + kapı (eşiğin üstü; uzakta, bulanık kalacak)
    siva = O.gurultu(TH, TW, 5, 8, 2)
    duvar = np.array([0.955, 0.865, 0.835], f32) * (0.97 + 0.06 * siva)[..., None]
    kx0, kx1 = K.cx - 350, K.cx + 350
    tahta = np.cos((xx - kx0) / 116.0 * 2 * np.pi)
    kapi = np.array([0.34, 0.625, 0.545], f32) * (1 + 0.035 * O.lif(TH, TW, 121, 9, yatay=False))[..., None]
    kapi = O.aydinlat(kapi, (np.clip(tahta * 4 + 3.6, 0, 1) * 4).astype(f32), guc=1.0)
    ust = duvar.copy()
    ust[(yy > E - 78)] *= np.array([1.03, 1.03, 1.03], f32)                       # süpürgelik
    ust[np.abs(yy - (E - 80)) < 2.5] *= 0.80
    kasa = (xx > kx0 - 44) & (xx < kx1 + 44)
    ust[kasa] = np.array([0.975, 0.955, 0.925], f32)
    ic = (xx > kx0) & (xx < kx1)
    ust[ic] = kapi[ic]
    ust[ic & (yy > E - 150) & (yy < E - 26)] = np.array([0.80, 0.66, 0.42], f32) * (1 + 0.05 * O.lif(TH, TW, 61, 10))[ic & (yy > E - 150) & (yy < E - 26)][..., None]   # pirinç tekmelik
    ust[ic & (yy > E - 14)] *= 0.25                                                  # kapı altı aralığı
    ust *= (0.72 + 0.28 * np.clip((E - yy) / 260, 0, 1))[..., None]                 # zemine yakın koyulaşma
    ustm = (yy < E)
    z[ustm] = ust[ustm]
    # eşik taşı
    tas = np.array([0.86, 0.82, 0.77], f32) * (0.95 + 0.10 * O.gurultu(TH, TW, 30, 12, 4))[..., None]
    em = (yy >= E) & (yy < E + 84) & (xx > kx0 - 70) & (xx < kx1 + 70)
    z[em] = tas[em]
    z[(yy >= E + 84) & (yy < E + 96) & (xx > kx0 - 70) & (xx < kx1 + 70)] *= 0.62
    z[(yy >= E) & (yy < E + 5) & (xx > kx0 - 70) & (xx < kx1 + 70)] *= 1.08
    golge_esik = np.exp(-np.clip(yy - (E + 96), 0, None) / 46) * (yy >= E + 96) * ((xx > kx0 - 90) & (xx < kx1 + 110))
    z *= (1 - 0.30 * cv2.GaussianBlur(golge_esik.astype(f32), (0, 0), 8))[..., None] * 1 + 0
    # paspas (hindistancevizi lifi)
    px, py, pw, ph = K.paspas
    pm = O.yuvarlak(TH, TW, px - pw / 2, py - ph / 2, px + pw / 2, py + ph / 2, 26)
    O._golge_maske(z, pm, 0, 0, 7, 9, 7, 0.55); O._golge_maske(z, pm, 0, 0, 2, 3, 2.5, 0.45)
    rr = np.random.default_rng(6).standard_normal((TH, TW)).astype(f32)
    kil = cv2.GaussianBlur(rr, (0, 0), 1.1); kil /= kil.std()
    iri = O.gurultu(TH, TW, 70, 14, 3)
    palb = np.array([0.725, 0.60, 0.44], f32) * (1 + 0.13 * kil + 0.16 * (iri - 0.5))[..., None]
    kenar = O.yuvarlak(TH, TW, px - pw / 2 + 36, py - ph / 2 + 36, px + pw / 2 - 36, py + ph / 2 - 36, 14) - O.yuvarlak(TH, TW, px - pw / 2 + 66, py - ph / 2 + 66, px + pw / 2 - 66, py + ph / 2 - 66, 8)
    palb = palb * (1 - kenar[..., None]) + (np.array([0.93, 0.60, 0.60], f32) * (1 + 0.12 * kil)[..., None]) * kenar[..., None]
    pl = O.aydinlat(palb, kil * 1.5 + O.sisir(pm, 7), guc=1.0, ambiyans=0.62)
    z = z * (1 - pm[..., None]) + pl * pm[..., None]
    # gün ışığı havuzu: sol üstten gelen yumuşak aydınlık
    isik = 0.90 + 0.20 * np.exp(-(((xx - TW * 0.30) / (TW * 0.75)) ** 2 + ((yy - TH * 0.42) / (TH * 0.55)) ** 2))
    z *= isik[..., None]
    # alan derinliği: odak paket düzleminde; kapı/duvar uzak, alt kenar yakın
    b1 = cv2.GaussianBlur(z, (0, 0), 3.2); b2 = cv2.GaussianBlur(z, (0, 0), 8.5)
    uzak = np.clip((E + 230 - yy) / 330, 0, 1)[..., None]; yakin = np.clip((yy - (TH - 420)) / 380, 0, 1)[..., None] * 0.8
    k = np.clip(uzak + yakin, 0, 1)
    z = np.where(k < 0.5, z * (1 - 2 * k) + b1 * (2 * k), b1 * (2 - 2 * k) + b2 * (2 * k - 1))
    return np.ascontiguousarray(np.clip(z, 0, 1), f32)


def _yaprak(K):
    """Pencereden düşen yaprak gölgesi: yavaşça kıpırdar, sahne hiç durağan kalmaz."""
    h, w = K.TH + 200, K.TW + 200
    g = O.gurultu(h, w, 150, 21, 3); m = cv2.GaussianBlur((g > 0.56).astype(f32), (0, 0), 16)
    yy, xx = np.mgrid[0:h, 0:w].astype(f32)
    bolge = np.clip(1.25 - (xx / w * 1.5 + yy / h * 0.75), 0, 1) ** 1.2
    return (m * bolge).astype(f32)


# ------------------------------------------------------------------ paket
def _paket_parcalari():
    p = 40; h, w = PH + 2 * p, PW + 2 * p
    m = O.yuvarlak(h, w, p, p, p + PW, p + PH, 24)
    yy, xx = np.mgrid[0:h, 0:w].astype(f32); x = xx - w / 2; y = yy - h / 2
    rng = np.random.default_rng(31)
    yuk = O.sisir(m, 78) * 0.62 + 7 * (O.gurultu(h, w, 130, 32, 3) - 0.5)
    for _ in range(5):                                                   # kıvrım izleri
        ac = rng.uniform(0, np.pi); c0, s0 = np.cos(ac), np.sin(ac)
        d = (x - rng.uniform(-A, A)) * c0 + (y - rng.uniform(-B, B)) * s0
        boy = np.exp(-(((x * s0 - y * c0) - rng.uniform(-80, 80)) / rng.uniform(70, 170)) ** 2)
        yuk += rng.choice([-1, 1]) * rng.uniform(2.0, 3.6) * np.exp(-(d / 4.5) ** 2) * boy
    yuk -= 2.6 * np.exp(-(y / 1.8) ** 2) * (np.abs(x) < A - UC)          # iki kanadın birleştiği dikiş
    yuk += 1.6 * np.clip(-y / 6, -1, 1) * np.exp(-(y / 9) ** 2) * (np.abs(x) < A - UC)
    for sx in (-1, 1):                                                   # uç katları
        yuk -= 2.4 * np.exp(-((x - sx * (A - UC)) / 1.8) ** 2)
        yuk -= 1.6 * np.exp(-(((np.abs(y) - (B - 6)) - (sx * x - (A - UC)) * 1.9) / 2.0) ** 2) * (sx * x > A - UC)
    l1 = O.lif(h, w, 71, 33, True, 0.7); l2 = O.lif(h, w, 41, 34, False, 0.7); iri = O.gurultu(h, w, 90, 35, 3)
    nokta = cv2.blur((rng.random((h, w)) > 0.9965).astype(f32), (9, 1)) + cv2.blur((rng.random((h, w)) > 0.9975).astype(f32), (1, 7))
    alb = np.array([0.795, 0.635, 0.455], f32) * (1 + 0.026 * l1 + 0.012 * l2 + 0.13 * (iri - 0.5) + 0.05 * (O.gurultu(h, w, 14, 36, 2) - 0.5) - 1.1 * nokta)[..., None]
    kapali = O.aydinlat(alb, yuk.astype(f32), spek=0.035, parlak=9, guc=1.15)
    ic_alb = np.array([0.86, 0.72, 0.55], f32) * (1 + 0.02 * l2 + 0.012 * l1 + 0.10 * (iri - 0.5))[..., None]
    kan = (np.abs(x) < A - UC) & (np.abs(y) < B)
    alt = kapali.copy(); govde_ic = ic_alb * 0.70
    golgeic = np.clip(1 - np.minimum(A - UC - np.abs(x), B - np.abs(y)) / 46, 0, 1) ** 1.5          # iç kenar karartısı
    govde_ic = govde_ic * (1 - 0.45 * golgeic)[..., None]
    alt[kan] = govde_ic[kan]
    x0, x1 = int(w / 2 - (A - UC)), int(w / 2 + (A - UC)); ym = h // 2
    kanat = {"ust": kapali[p:ym, x0:x1].copy(), "alt": kapali[ym:p + PH, x0:x1].copy(),
             "ic": O.aydinlat(ic_alb, (yuk * 0.25).astype(f32))[p:ym, x0:x1].copy()}
    return {"p": p, "m": m, "kapali": O.Sprite(kapali * m[..., None], m), "alt": alt, "kanat": kanat, "x0": x0, "x1": x1}


def _tulum():
    """Katlanmış, çizgili örme bebek tulumu (mint–krem)."""
    h, w = 330, 440; yy, xx = np.mgrid[0:h, 0:w].astype(f32); x = xx - w / 2; y = yy - h / 2
    govde = O.yuvarlak(h, w, w / 2 - 150, 46, w / 2 + 150, h - 22, 46)
    kol = np.zeros((h, w), np.uint8)
    for sx in (-1, 1):
        cv2.line(kol, (int(w / 2 + sx * 118), 96), (int(w / 2 + sx * 186), 150), 255, 84, cv2.LINE_AA)
    kol = kol.astype(f32) / 255
    m = np.maximum(govde, kol)
    yaka = np.sqrt((x / 62) ** 2 + ((y + 122) / 34) ** 2)
    m = m * np.clip((yaka - 0.82) * 12, 0, 1)                                   # yaka oyuğu
    egri = y + 7 * np.cos(x / 95) + 0.10 * np.abs(x)
    cizgili = (np.floor(egri / 23) % 2 == 0)
    alb = np.where(cizgili[..., None], O.MINT * 1.02, np.array([0.975, 0.955, 0.915], f32)).astype(f32)
    rib = (yaka < 1.22) | ((kol > 0.5) & (np.abs(x) > 168) & (govde < 0.5) & (y > 12 - 0.0 * x))
    alb[rib] = O.MINT * 0.90
    sut = x / 5.2; v = np.abs((sut % 1) - 0.5); ilmek = np.cos(2 * np.pi * (y / 6.5 + v * 1.1))
    oluk = np.cos(2 * np.pi * sut)
    alb *= (1 + 0.05 * ilmek - 0.035 * (oluk > 0.75))[..., None]
    yuk = np.maximum(O.sisir(govde * (yaka > 0.82), 46), O.sisir(kol, 30) * 0.9) + 1.1 * ilmek + 0.8 * oluk
    yuk += 5 * (O.gurultu(h, w, 70, 41, 2) - 0.5)
    yuk += 3.0 * np.exp(-((y - 60) / 3.0) ** 2) * (np.abs(x) < 150)             # kat yeri
    pat = (np.abs(x) < 15) & (y > -96) & (y < 20)
    alb[pat] *= 0.95; yuk += 1.8 * (np.abs(x) < 15) * (y > -96) * (y < 20)
    lit = O.aydinlat(alb, yuk.astype(f32), guc=1.0, ambiyans=0.60)
    for by in (-78, -40, -2):                                                    # çıtçıtlar
        r = np.sqrt(x ** 2 + (y - by) ** 2)
        c = np.clip(8.2 - r, 0, 1)
        dug = np.array([0.93, 0.91, 0.87], f32) * (0.82 + 0.30 * np.clip(1 - np.hypot(x + 2.5, y - by + 3) / 7, 0, 1))[..., None]
        lit = lit * (1 - c[..., None]) + dug * c[..., None]
    return O.Sprite(lit * m[..., None], m)


# ------------------------------------------------------------------ kollar
def _kol(tur, aci, ten, kumas, tohum):
    """Kol + el (üstten, elin sırtı görünür). Önce düz üretilir, sonra döndürülüp TEK ışıkla aydınlatılır."""
    L, Hk = 1180, 420; Wk = L + 190; yy, xx = np.mgrid[0:Hk, 0:Wk].astype(f32); dy = yy - Hk / 2
    rng = np.random.default_rng(tohum)
    n1 = cv2.resize(rng.random((1, 16), dtype=f32), (Wk, 1), interpolation=cv2.INTER_CUBIC)[0]
    hw = (112 - 24 * np.clip((xx - (L - 760)) / 520, 0, 1)) + 9 * (n1[None, :] - 0.5)
    bilek = L - 205
    kolm = ((np.abs(dy) < hw) & (xx < bilek)).astype(f32)
    manset = O.yuvarlak(Hk, Wk, bilek - 70, Hk / 2 - 92, bilek + 8, Hk / 2 + 92, 16)
    alb = np.zeros((Hk, Wk, 3), f32); yuk = np.zeros((Hk, Wk), f32)
    sil = np.sqrt(np.clip(1 - (dy / hw) ** 2, 0, 1)) * hw * 0.50
    kiv = np.zeros_like(yuk)
    for xk, gen, amp in ((bilek - 110, 16, 6.5), (bilek - 205, 20, 7.5), (bilek - 330, 26, 6.0), (bilek - 520, 34, 7.0), (bilek - 700, 40, 5.0)):
        faz = rng.uniform(0, 6.28); egim = rng.uniform(-0.25, 0.25)
        kiv += amp * np.exp(-(((xx - xk) - 30 * np.sin(dy / 70 + faz) - egim * dy) / gen) ** 2) * (0.55 + 0.45 * np.cos(dy / hw * 1.6 + faz))
    if tur == "orgu":
        sut = dy / 25.0; v = np.abs((sut % 1) - 0.5); ilmek = np.cos(2 * np.pi * (xx / 19.0 + v * 1.15)); oluk = np.clip(np.cos(2 * np.pi * sut), 0, 1) ** 6
        k_alb = kumas * (1 + 0.055 * ilmek - 0.10 * oluk + 0.05 * (O.gurultu(Hk, Wk, 60, tohum + 1, 2) - 0.5))[..., None]
        k_yuk = sil + kiv + 2.6 * ilmek - 3.4 * oluk
        fitil = np.cos(2 * np.pi * dy / 13.0)
        m_alb = kumas * 0.97 * (1 + 0.06 * fitil)[..., None]; m_yuk = O.sisir(manset, 18) * 0.9 + 14 + 2.6 * fitil
    else:
        doku = cv2.GaussianBlur(rng.standard_normal((Hk, Wk)).astype(f32), (0, 0), 0.8)
        cap = np.zeros_like(yuk)
        for _ in range(7):
            ac = rng.uniform(0.5, 2.6); c0, s0 = np.cos(ac), np.sin(ac); ox = rng.uniform(bilek - 800, bilek - 60); oy = rng.uniform(-70, 70)
            d = (xx - ox) * c0 + (dy - oy) * s0; boy = np.exp(-(((xx - ox) * s0 - (dy - oy) * c0) / rng.uniform(60, 130)) ** 2)
            cap += rng.uniform(3.0, 6.0) * np.exp(-(d / rng.uniform(7, 14)) ** 2) * boy
        k_alb = kumas * (1 + 0.035 * doku + 0.03 * (O.gurultu(Hk, Wk, 80, tohum + 1, 2) - 0.5))[..., None]
        k_yuk = sil + kiv * 0.8 + cap + 0.5 * doku
        m_alb = kumas * 0.985 * (1 + 0.03 * doku)[..., None]; m_yuk = O.sisir(manset, 12) + 13 + 0.5 * doku
        dikis = (np.abs(xx - (bilek - 58)) < 1.6) | (np.abs(xx - (bilek - 2)) < 1.6)
        m_alb[dikis & (((dy / 7) % 1) < 0.62)] *= 0.90
        rb = np.hypot(xx - (bilek - 30), dy - 58)
        dm = np.clip(11 - rb, 0, 1); m_alb = m_alb * (1 - dm[..., None]) + np.array([0.97, 0.95, 0.92], f32) * dm[..., None]; m_yuk += 3.5 * np.clip(1 - rb / 11, 0, 1) ** 0.5
        m_alb[(rb < 3.2)] *= 0.72
    alb = k_alb * kolm[..., None]; yuk = k_yuk * kolm; a = kolm.copy()
    # el: avuç sırtı + dört parmak (başparmak paketin altında)
    avuc = O.yuvarlak(Hk, Wk, bilek - 30, Hk / 2 - 78, L - 62, Hk / 2 + 78, 46)
    e_yuk = O.sisir(avuc, 60) * 0.40; e_m = avuc.copy()
    e_alb = np.broadcast_to(ten, (Hk, Wk, 3)).copy() * (1 + 0.035 * (O.gurultu(Hk, Wk, 45, tohum + 2, 3) - 0.5))[..., None]
    boylar = (118, 138, 130, 100)
    for i, y0 in enumerate((-55, -18.5, 18.5, 55)):
        pm = np.zeros((Hk, Wk), np.uint8); x0 = L - 86; x1 = x0 + boylar[i]; ya, yb = Hk / 2 + y0, Hk / 2 + y0 * 1.16
        xm, ym_ = (x0 + x1) / 2, (ya + yb) / 2
        cv2.line(pm, (int(x0), int(ya)), (int(xm), int(ym_)), 255, 35, cv2.LINE_AA)
        cv2.line(pm, (int(xm), int(ym_)), (int(x1 - 2), int(yb)), 255, 31, cv2.LINE_AA)
        cv2.line(pm, (int(x1 - 8), int(yb)), (int(x1), int(yb)), 255, 27, cv2.LINE_AA)
        pm = cv2.GaussianBlur(pm.astype(f32) / 255, (0, 0), 1.0)
        e_yuk = np.maximum(e_yuk, O.sisir(pm, 19) * 0.62 + 7 * pm); e_m = np.maximum(e_m, pm)
        for bo in (0.02, 0.50):                                                  # eklem çizgileri
            ex = x0 + boylar[i] * bo + 14; ey = ya + (yb - ya) * bo
            e_alb *= (1 - 0.06 * np.exp(-((xx - ex) / 2.6) ** 2 - ((yy - ey) / 13) ** 2))[..., None]
            e_yuk += 1.3 * np.exp(-((xx - ex + 9) / 7) ** 2 - ((yy - ey) / 13) ** 2)
        tr = np.sqrt(((xx - (x1 - 6)) / 14.5) ** 2 + ((yy - yb) / 11.5) ** 2)       # tırnak
        tm = np.clip((1 - tr) * 6, 0, 1)
        e_alb = e_alb * (1 - tm[..., None]) + (ten * np.array([1.04, 0.93, 0.92], f32) + 0.045) * tm[..., None]
        e_yuk += 1.4 * tm
    alb = alb * (1 - e_m[..., None]) + e_alb * e_m[..., None]; yuk = np.where(e_m > 0.5, e_yuk + 6, yuk); a = np.maximum(a, e_m)
    alb = alb * (1 - manset[..., None]) + m_alb * manset[..., None]; yuk = np.where(manset > 0.5, m_yuk + 10, yuk); a = np.maximum(a, manset)
    spek = np.where(e_m > 0.5, 0.05, 0.0).astype(f32) * (1 - manset)
    # döndür, sonra aydınlat
    ax, ay = L - 40, Hk / 2
    c, s = np.cos(np.radians(aci)), np.sin(np.radians(aci)); R = np.array([[c, -s], [s, c]])
    kose = (R @ (np.array([[0, 0], [Wk, 0], [Wk, Hk], [0, Hk]], np.float64) - (ax, ay)).T).T
    mn = kose.min(0); boyut = np.ceil(kose.max(0) - mn).astype(int) + 2
    M = np.hstack([R, (-R @ np.array([ax, ay]) - mn + 1)[:, None]])
    w_ = lambda im: cv2.warpAffine(im, M, tuple(boyut), flags=cv2.INTER_LINEAR)
    alb, yuk, a, spek = w_(alb), w_(yuk.astype(f32)), w_(a), w_(spek)
    lit = O.aydinlat(alb, yuk, guc=1.0, ambiyans=0.58)
    gx = cv2.Sobel(yuk, cv2.CV_32F, 1, 0, ksize=3) / 8; gy = cv2.Sobel(yuk, cv2.CV_32F, 0, 1, ksize=3) / 8
    nh = np.clip((-gx * O._H[0] - gy * O._H[1] + O._H[2]) / np.sqrt(gx * gx + gy * gy + 1), 0, 1) ** 22
    lit = np.clip(lit + (spek * nh * 2.0)[..., None], 0, 1)
    return O.Sprite(lit * a[..., None], a, -mn[0] + 1, -mn[1] + 1)


# ------------------------------------------------------------------ bildirim kartı
def _bildirim():
    w, h, p = 980, 196, 30
    m = O.yuvarlak(h + 2 * p, w + 2 * p, p, p, p + w, p + h, 50)
    rgb = np.broadcast_to(np.array([0.992, 0.985, 0.975], f32), m.shape + (3,)).copy() * m[..., None]; a = m * 0.96; rgb *= 0.96
    ik = np.asarray(O.Image.open(f"{O.KOK}/assets/marka/png/ikon.png").convert("RGBA").resize((74, 74), O.Image.LANCZOS), f32) / 255   # resmî ikon: yalnız ölçeklendi
    kutu = O.yuvarlak(110, 110, 4, 4, 106, 106, 26)
    O.bas(rgb, a, O.Sprite(kutu[..., None] * O.KREM * 0.985, kutu), p + 34 + 55, p + h / 2)
    O.bas(rgb, a, O.Sprite(ik[..., :3] * ik[..., 3:], ik[..., 3]), p + 34 + 55, p + h / 2 + 1)
    tx = p + 34 + 110 + 28
    s = O.yazi("Annea", 34, O.KAHVE, agirlik=650); O.bas(rgb, a, s, tx + s.cx * 0 + 0, p + 78 - 0)
    s2 = O.yazi("şimdi", 28, O.KAHVE * 1.0 + 0.30, agirlik=400); O.bas(rgb, a, s2, p + w - 40 - O.yazi_gen("şimdi", 28, agirlik=400), p + 76)
    s3 = O.yazi("Çok yakıştı, teşekkürler!", 44, O.KAHVE, agirlik=500); O.bas(rgb, a, s3, tx, p + 142)
    return O.Sprite(rgb, a)


# ------------------------------------------------------------------ pişirme (süreç başına bir kez)
@functools.lru_cache(maxsize=2)
def hazirla(bicim):
    K = Yerlesim(bicim)
    return {"K": K, "zemin": _zemin(K), "yaprak": _yaprak(K), "paket": _paket_parcalari(), "tulum": _tulum(),
            "veren": _kol("orgu", -13, np.array([0.925, 0.735, 0.615], f32), np.array([0.955, 0.905, 0.835], f32), 51),
            "alan": _kol("pamuk", 166, np.array([0.875, 0.665, 0.545], f32), np.array([0.80, 0.885, 0.87], f32), 61),
            "bildirim": _bildirim()}


# ------------------------------------------------------------------ paket: açılma hâli
def _paket_sprite(D, acik, tulum_olcek):
    P = D["paket"]
    if acik <= 0: return P["kapali"]
    p = P["p"]; ek = int(B) + 10                               # dışa yatan kanatlar için üst/alt pay
    h, w = PH + 2 * p + 2 * ek, PW + 2 * p
    rgb = np.zeros((h, w, 3), f32); a = np.zeros((h, w), f32)
    rgb[ek:ek + PH + 2 * p] = P["alt"] * P["m"][..., None]; a[ek:ek + PH + 2 * p] = P["m"]
    O.bas(rgb, a, _olcekli(D["tulum"], tulum_olcek), w / 2, h / 2 + 4)
    th = acik * 128.0; c = np.cos(np.radians(th)); sn = np.sin(np.radians(th)); kh = int(B)
    x0, x1 = P["x0"], P["x1"]; ust_y, alt_y = ek + p, ek + p + PH
    for ad, isik in (("ust", 1 + 0.10 * sn), ("alt", 1 - 0.14 * sn)):
        yeni = max(1, int(round(abs(c) * kh)))
        if c >= 0: img = P["kanat"][ad] * isik
        else: img = P["kanat"]["ic"][::-1] * (1.05 if ad == "ust" else 0.86)
        img = cv2.resize(img, (x1 - x0, yeni), interpolation=cv2.INTER_AREA)
        if ad == "ust": ya = ust_y if c >= 0 else ust_y - yeni
        else: ya = alt_y - yeni if c >= 0 else alt_y; img = img if c >= 0 else img[::-1]
        if c >= 0 and sn > 0.02:                                # kalkan kanadın içeriğe düşürdüğü gölge
            g = np.zeros((h, w), f32); g[ya:ya + yeni, x0:x1] = 1
            ic = np.zeros((h, w), f32); ic[ust_y:alt_y, x0:x1] = 1
            gb = cv2.GaussianBlur(np.roll(np.roll(g, int(22 * sn), 0), int(16 * sn), 1), (0, 0), 3 + 9 * sn) * ic
            rgb *= 1 - (0.42 * sn * gb)[..., None] * (1 - O.GOLGE_RENK)
        rgb[ya:ya + yeni, x0:x1] = np.clip(img, 0, 1); a[ya:ya + yeni, x0:x1] = 1
    return O.Sprite(rgb, a)


def _olcekli(s, k):
    if abs(k - 1) < 1e-3: return s
    w, h = max(2, int(s.w * k)), max(2, int(s.h * k))
    return O.Sprite(cv2.resize(s.rgb, (w, h), interpolation=cv2.INTER_AREA), cv2.resize(s.a, (w, h), interpolation=cv2.INTER_AREA))


# ------------------------------------------------------------------ fiyonk (çizginin dolgu hâli)
def _fiyonk(tuval, p2w, g, salinim, yuk):
    if g <= 0.02: return
    for yon in (-1, 1):                                          # sarkan uçlar
        ac = np.radians(90 + yon * (34 + salinim * yon * 1.0 + salinim * 0.6)); u = np.linspace(0, 1, 12)[:, None]
        d = np.array([np.cos(ac), np.sin(ac)]); n = np.array([-d[1], d[0]])
        yol = u * d * 168 * g + n * (np.sin(u * 2.6) * 20 * yon + salinim * 0.9 * u ** 2 * 10) * g
        O.cizgi(tuval, p2w(yol), np.linspace(SERIT * 0.86, SERIT * 0.72, 12) * min(1, g + 0.25), yuk=yuk + 2, saten=1.0)
    u = np.linspace(0, 1, 40)
    for yon in (-1, 1):                                          # iki halka
        ac = np.radians(-90 + yon * 62 + salinim * 0.25 * yon); d = np.array([np.cos(ac), np.sin(ac)]); n = np.array([-d[1], d[0]])
        boy = (1 - np.cos(2 * np.pi * u)) / 2
        hal = (boy[:, None] * d * 142 + (np.sin(2 * np.pi * u) * (0.55 + 0.45 * boy))[:, None] * n * 52) * g
        O.dolgu(tuval, [p2w(hal)], kenar=5 * g + 2, yuk=yuk + 7, saten=1.0)
        ic = (boy[:, None] * d * 84 + (np.sin(2 * np.pi * u) * (0.5 + 0.5 * boy))[:, None] * n * 15) * g + d * 34 * g
        O.dolgu(tuval, [p2w(ic)], kenar=7 * g + 1, yuk=0, saten=0.4, renk=O.PEMBE * 0.86, golge_guc=0)
    t = np.linspace(0, 2 * np.pi, 20, endpoint=False)
    dug = np.stack([np.cos(t) * 25 * (1 + 0.12 * np.cos(2 * t)), np.sin(t) * 23], 1) * g
    O.dolgu(tuval, [p2w(dug)], kenar=10 * g + 2, yuk=yuk + 9, saten=1.0)


# ------------------------------------------------------------------ sahne
def sahne(t, bicim="dikey"):
    """t anındaki tuvali (float, PAY'lı) ve kamera/mercek bilgisini döndürür."""
    D = hazirla(bicim); K = D["K"]
    tuval = D["zemin"].copy()

    # ---- paket hareketi
    it = yumusak(ara(t, IT_BAS, DEVIR)); cek = yumusak(ara(t, DEVIR, CEK_SON))
    C = K.paket + K.it * it + K.cek * cek
    dus = ara(t, DUS_BAS, DEGME); yuksek = 620 * (1 - gir(dus, 2)) if t < DEGME else 0.0      # düşüş: kameraya yakın, bulanık
    ez = 0.0
    if t >= DEGME: ez = 0.065 * np.exp(-9.0 * (t - DEGME)) * np.cos(2 * np.pi * 3.6 * (t - DEGME))
    if t >= DEVIR: ez += 0.022 * np.exp(-9.0 * (t - DEVIR)) * np.cos(2 * np.pi * 3.2 * (t - DEVIR))
    olc = (1 + yuksek / 1500) * np.array([1 + ez, 1 + ez * 0.8])
    aci = 4.0 * (1 - dus) ** 1.5 * (t < DEGME) + 2.6 * it - 1.4 * cek
    if t < DUS_BAS: yuksek = None
    acik = yumusak(ara(t, AC_BAS, AC_SON)) * (0.94 + 0.06 * yay(ara(t, AC_BAS, AC_SON + 0.3)))
    tul = 0.90 + 0.10 * yay(ara(t, AC_BAS + 0.08, AC_SON + 0.35), 4.5, 1.6)
    ca, sa = np.cos(np.radians(aci)), np.sin(np.radians(aci)); R = np.array([[ca, -sa], [sa, ca]], f32)
    p2w = lambda q: (np.asarray(q, f32) * olc) @ R.T + C

    # ---- çizgi: sahneye yukarıdan girer (S4'ten), bekler, paketi sarar
    c0 = K.paket
    giris = O.egri([(c0[0] + 250, -40), (c0[0] + 265, K.esik + 60), (c0[0] + 40, c0[1] - B - 330), (c0[0] - A - 150, c0[1] - B - 40), (c0[0] - A - 120, c0[1] - 40), (c0[0] - A - 20, c0[1])], 12)
    s_giris = O.uzunluk(giris)
    yatay_l = np.stack([np.linspace(-A + 5, A - 5, 30), np.zeros(30)], 1).astype(f32)
    dikey_l = np.stack([np.zeros(24), np.linspace(-B + 5, B - 5, 24)], 1).astype(f32)
    bagli = yumusak(ara(t, SAR_SON, 11.78)); coz = yumusak(ara(t, COZ_BAS, COZ_SON))
    serit = kar(O.CIZGI_KALINLIK, SERIT, bagli * (1 - coz))
    sat = bagli * (1 - coz)

    def cizgiyi_ciz():
        if t < COZ_BAS:
            bas_s = s_giris - 190 + 26 * np.sin(1.9 * t) if t < SAR_BAS else kar(s_giris - 190, s_giris + PW - 10, yumusak(ara(t, SAR_BAS, SAR_YATAY)))
            tam = np.vstack([giris, p2w(yatay_l) if t >= DEGME else yatay_l + c0])
            kuyruk = kar(0, s_giris + 4, yumusak(ara(t, 11.42, 11.76)))
            yol = O.kes(tam, kuyruk, bas_s)
            if len(yol) > 1:
                if t < SAR_BAS + 0.2:                               # beklerken hafif dalgalanır
                    w = (1 - ara(t, SAR_BAS - 0.3, SAR_BAS + 0.2)) * np.clip((yol[:, 1] - 80) / 600, 0, 1)
                    yol = yol + np.stack([9 * np.sin(2.1 * t + yol[:, 1] / 150) * w, np.zeros(len(yol))], 1)
                ustunde = (np.abs(yol[:, 0] - C[0]) < A * olc[0]) & (np.abs(yol[:, 1] - C[1]) < 30) & (t >= SAR_BAS)
                O.cizgi(tuval, yol, np.where(ustunde, serit, O.CIZGI_KALINLIK), yuk=np.where(t < SAR_BAS, 26, 3).item(), saten=sat)
            dk = yumusak(ara(t, SAR_YATAY - 0.03, SAR_SON))
            if dk > 0:
                O.cizgi(tuval, p2w(O.kes(dikey_l, 0, dk * (PH - 10))), serit, yuk=3, saten=sat)
        else:
            # çözülme: dikey şerit ortaya toplanır; yatay şerit yeniden çizgi olup havalanır
            if coz < 1:
                O.cizgi(tuval, p2w(dikey_l * (1 - coz)), serit, yuk=3, saten=sat, alfa=1.0)
            u = np.linspace(-1, 1, 40); kalk = yumusak(ara(t, COZ_BAS + 0.05, 13.45)); cik_ = gir(ara(t, GECIS, 14.0), 2.2)
            yer = np.stack([u * (A - 5), np.zeros(40)], 1)
            hava = np.stack([u * A * 0.92 + 30 * np.sin(1.6 * t + u * 2.2), -B - 235 - 70 * np.cos(u * 1.45) + 16 * np.sin(2.3 * t + u * 3)], 1)
            yol = p2w(yer) * (1 - kalk) + (hava + C) * kalk
            if cik_ > 0:                                           # sahneden yukarı çıkar (S6'ya)
                hedef = np.stack([c0[0] + 120 + 70 * np.sin(u * 2.4), kar(K.esik + 250, -260, (u + 1) / 2) - 900 * cik_], 1)
                yol = yol * (1 - yumusak(cik_)) + hedef * yumusak(cik_)
            O.cizgi(tuval, yol, serit, yuk=3 + 34 * kalk, saten=sat)

    # ---- çizim sırası
    if yuksek is not None:
        if yuksek > 1:                                              # düşen paket: gölgesi uzakta ve yumuşak
            cizgiyi_ciz()
            ps = D["paket"]["kapali"]
            O.golge(tuval, ps, C[0], C[1], tuple(olc * (1 - yuksek / 4000)), aci, yuk=yuksek * 0.42 + 26, guc=1.0)
            O.yerlestir(tuval, ps, C[0] - yuksek * 0.07, C[1] - yuksek * 0.10, tuple(olc), aci, bulanik=yuksek / 62)
        else:
            ps = _paket_sprite(D, acik, tul)
            O.golge(tuval, ps, C[0], C[1], tuple(olc), aci, yuk=26, guc=1.05)
            O.yerlestir(tuval, ps, C[0], C[1], tuple(olc), aci)
            cizgiyi_ciz()
            g = yay(ara(t, FIYONK, FIYONK + 0.55), 5.0, 1.9) * (1 - coz)
            sal = sum(gen * np.exp(-3.4 * (t - t0)) * np.sin(2 * np.pi * 2.3 * (t - t0)) for t0, gen in ((FIYONK + 0.1, 26), (IT_BAS + 0.05, 15), (DEVIR, 20)) if t > t0)
            _fiyonk(tuval, p2w, g, sal, 4)
    else:
        cizgiyi_ciz()

    # ---- eller
    g1 = cik(ara(t, EL1_GIR, IT_BAS + 0.03), 3); b1 = gir(ara(t, DEVIR + 0.06, 13.35), 2)
    if 0 < g1 and b1 < 1:
        q = p2w((-A + 34, 36)) + (1 - g1) * np.array([-820, 190]) + b1 * np.array([-900, 150])
        ek = 7 * (1 - g1) - 5 * b1
        O.golge(tuval, D["veren"], q[0], q[1], 1.0, ek, yuk=30 + 30 * (1 - g1) + 30 * b1)
        O.yerlestir(tuval, D["veren"], q[0], q[1], 1.0, ek)
    g2 = cik(ara(t, 12.20, DEVIR), 3)
    if g2 > 0:
        geri = yumusak(ara(t, AC_BAS - 0.08, AC_BAS + 0.12))
        q = p2w((A - 34, -30)) + (1 - g2) * np.array([820, -240]) + geri * np.array([20, -5])
        ek = -7 * (1 - g2)
        O.golge(tuval, D["alan"], q[0], q[1], 1.0, ek, yuk=30 + 34 * (1 - g2))
        O.yerlestir(tuval, D["alan"], q[0], q[1], 1.0, ek)

    # ---- yaprak gölgesi (her şeyin üstüne düşer, yavaşça kıpırdar)
    yx, yy_ = int(100 + 16 * np.sin(0.9 * t) + 7 * np.sin(2.1 * t + 1)), int(100 + 10 * np.sin(0.7 * t + 2) + 5 * np.sin(1.7 * t))
    tuval *= 1 - 0.17 * D["yaprak"][yy_:yy_ + K.TH, yx:yx + K.TW][..., None] * (1 - O.GOLGE_RENK)
    return tuval


def kare(t, bicim="dikey", altkare=3):
    """Tam kare (uint8): alt kare ortalamasıyla hareket bulanıklığı, kamera, bildirim, mercek."""
    D = hazirla(bicim); K = D["K"]; top = None
    for j in range(altkare):
        tj = t + (j / altkare - 0.5 + 0.5 / altkare) * 0.5 / O.Z.FPS            # 180° obtüratör
        tuval = sahne(tj, bicim)
        gir_ = 1 - cik(ara(tj, 10.0, 10.55), 3)                                  # sahneye iniş (S4'ten)
        it = yumusak(ara(tj, IT_BAS, CEK_SON))
        dx, dy, da = O.sarsinti(tj)
        olc = 1.015 + 0.012 * (tj - 10.0) + 0.16 * gir_
        cx = K.TW / 2 + 22 * it + dx - 10 * np.sin(0.35 * (tj - 10)); cy = K.TH / 2 - 14 * it + dy + 60 * gir_ - 6 * (tj - 10)
        k = O.kamera(tuval, cx, cy, olc, da + 0.9 * gir_, K.W, K.H)
        # bildirim (ekran üstü katman): yukarıdan yaylanarak iner
        bt = tj - BILDIRIM
        if bt > 0:
            bx, by, bo = K.bildirim; iner = yay(bt / 0.55, 5.0, 1.15)
            y = by - 330 * (1 - iner); alfa = min(1.0, bt / 0.12)
            O.golge(k, D["bildirim"], bx, y, bo, 0, yuk=26, guc=0.8 * alfa)
            O.yerlestir(k, D["bildirim"], bx, y, bo, 0, alfa=alfa)
        top = k if top is None else top + k
    k = top / altkare
    bul = 11 * (1 - cik(ara(t, 10.0, 10.45), 2)) + 16 * gir(ara(t, GECIS, 14.0), 1.6)
    return O.mercek(k, int(round(t * O.Z.FPS)), bul)
