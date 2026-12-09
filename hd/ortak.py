"""HD filmin ortak çizim çekirdeği: palet, doku, tek ışık, gölge, sprite, yazı, mercek ve TEK çizgi fonksiyonu.
Tüm sahneler buradaki cizgi() ile çizer; ışık yönü ve gölge rengi tek yerde tanımlıdır."""
import os, sys, functools
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, f"{KOK}/ses")
import zaman_hd as Z

f32 = np.float32


def hex3(h):
    return np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)], f32)


KREM, MINT, PEMBE, PUDRA, KAHVE = map(hex3, ("#F8F2EA", "#62AE98", "#FD999C", "#FAD7D6", "#524740"))
BEYAZ = np.ones(3, f32)
FONT = {"serif": f"{KOK}/assets/fonts/DMSerifDisplay-Regular.ttf", "outfit": f"{KOK}/assets/fonts/Outfit[wght].ttf"}

# ---- tek ışık: sol üstten yumuşak gün ışığı (ekran koordinatı, y aşağı)
ISIK = np.array([-0.46, -0.56, 0.69], f32); ISIK /= np.linalg.norm(ISIK)
_H = ISIK + np.array([0, 0, 1], f32); _H /= np.linalg.norm(_H)
GOLGE_YON = np.array([0.46, 0.56], f32) / 0.69        # birim yükseklik başına gölge kayması
GOLGE_RENK = np.array([0.40, 0.31, 0.29], f32)        # sıcak kahve gölge (siyah değil)


# ---- zaman yardımcıları
def ara(t, a, b): return float(min(1.0, max(0.0, (t - a) / (b - a))))
def yumusak(x): return x * x * (3 - 2 * x)
def cik(x, k=3): return 1 - (1 - x) ** k
def gir(x, k=2): return x ** k
def kar(a, b, x): return a + (b - a) * x
def yay(x, sonum=5.5, frek=2.1):
    """0'dan 1'e, küçük aşmayla oturan yay (x: 0..1+)."""
    return 1 - np.exp(-sonum * x) * np.cos(2 * np.pi * frek * x) if x > 0 else 0.0
def sarsinti(t, tohum=0.0):
    """Düşük frekanslı el titremesi: (dx, dy, açı)."""
    s = lambda f, p: np.sin(2 * np.pi * f * t + p + tohum)
    return (1.6 * s(0.31, 0) + 0.9 * s(0.83, 1.3) + 0.35 * s(2.3, 2.1),
            1.4 * s(0.27, 2.0) + 0.8 * s(0.71, 0.4) + 0.35 * s(2.6, 4.0),
            0.10 * s(0.19, 1.0) + 0.04 * s(0.9, 3.0))


# ---- doku
def gurultu(h, w, olcek, tohum=0, oktav=3):
    r = np.random.default_rng(tohum); out = np.zeros((h, w), f32); g = 1.0; top = 0
    for o in range(oktav):
        s = max(2, int(olcek / 2 ** o))
        k = r.random((h // s + 3, w // s + 3), dtype=f32)
        out += g * cv2.resize(k, (w, h), interpolation=cv2.INTER_CUBIC); top += g; g *= 0.5
    return out / top


def lif(h, w, uzun, tohum=0, yatay=True, ince=0.6):
    """Yönlü lif/damar gürültüsü, ortalaması ~0, std ~1."""
    r = np.random.default_rng(tohum).standard_normal((h, w)).astype(f32)
    k = (uzun | 1, 1) if yatay else (1, uzun | 1)
    r = cv2.GaussianBlur(cv2.blur(r, k), (0, 0), ince)
    return (r - r.mean()) / (r.std() + 1e-6)


def sisir(maske, r):
    """Maskeyi kenardan içe doğru kubbeleştirir (yükseklik haritası, px)."""
    d = cv2.distanceTransform((maske > 0.5).astype(np.uint8), cv2.DIST_L2, 5)
    x = np.clip(d / r, 0, 1)
    return (r * np.sqrt(1 - (1 - x) ** 2)).astype(f32)


def aydinlat(albedo, h, spek=0.0, parlak=28.0, ambiyans=0.56, guc=1.0):
    """Yükseklik haritasından aydınlatma. Düz yüzey = 1.0 çarpan."""
    gx = cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=3) / 8 * guc
    gy = cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=3) / 8 * guc
    nz = 1 / np.sqrt(gx * gx + gy * gy + 1)
    lam = np.clip((-gx * ISIK[0] - gy * ISIK[1] + ISIK[2]) * nz, 0, None) / ISIK[2]
    out = albedo * (ambiyans + (1 - ambiyans) * lam)[..., None]
    if spek:
        nh = np.clip((-gx * _H[0] - gy * _H[1] + _H[2]) * nz, 0, 1)
        out = out + (spek * nh ** parlak)[..., None]
    return out.astype(f32)


def yuvarlak(h, w, x0, y0, x1, y1, r, ss=3):
    """Yuvarlatılmış dikdörtgen maskesi (0..1)."""
    im = Image.new("L", (w * ss, h * ss), 0)
    ImageDraw.Draw(im).rounded_rectangle([x0 * ss, y0 * ss, x1 * ss, y1 * ss], r * ss, fill=255)
    return np.asarray(im.resize((w, h), Image.LANCZOS), f32) / 255


# ---- sprite
class Sprite:
    """rgb: önceden alfa ile çarpılmış (h,w,3); a: (h,w); cx,cy: bağlama noktası."""
    def __init__(self, rgb, a, cx=None, cy=None):
        self.rgb = np.ascontiguousarray(rgb, f32); self.a = np.ascontiguousarray(a, f32)
        self.h, self.w = self.a.shape
        self.cx = self.w / 2 if cx is None else cx; self.cy = self.h / 2 if cy is None else cy


def _matris(s, x, y, olcek, aci):
    sx, sy = (olcek, olcek) if np.isscalar(olcek) else olcek
    c, sn = np.cos(np.radians(aci)), np.sin(np.radians(aci))
    A = np.array([[c * sx, -sn * sy], [sn * sx, c * sy]], np.float64)
    return np.hstack([A, (np.array([x, y]) - A @ np.array([s.cx, s.cy]))[:, None]])


def _roi(M, w, h, W, H, pay=0):
    k = (M[:, :2] @ np.array([[0, 0], [w, 0], [w, h], [0, h]], np.float64).T + M[:, 2:3])
    x0, y0 = int(np.floor(k[0].min())) - pay, int(np.floor(k[1].min())) - pay
    x1, y1 = int(np.ceil(k[0].max())) + pay, int(np.ceil(k[1].max())) + pay
    x0, y0, x1, y1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
    return (x0, y0, x1, y1) if x1 > x0 and y1 > y0 else None


def yerlestir(tuval, s, x, y, olcek=1.0, aci=0.0, alfa=1.0, bulanik=0.0):
    M = _matris(s, x, y, olcek, aci)
    r = _roi(M, s.w, s.h, tuval.shape[1], tuval.shape[0], int(3 * bulanik) + 1)
    if r is None: return
    x0, y0, x1, y1 = r; M2 = M.copy(); M2[:, 2] -= (x0, y0)
    rgb = cv2.warpAffine(s.rgb, M2, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR)
    a = cv2.warpAffine(s.a, M2, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR)
    if bulanik > 0.3:
        rgb = cv2.GaussianBlur(rgb, (0, 0), bulanik); a = cv2.GaussianBlur(a, (0, 0), bulanik)
    if alfa != 1.0: rgb = rgb * alfa; a = a * alfa
    bol = tuval[y0:y1, x0:x1]; bol *= (1 - a)[..., None]; bol += rgb


def _golge_maske(tuval, a_roi, x0, y0, dx, dy, sig, guc):
    """a_roi: tuvalin (x0,y0) köşesine oturan alfa. Kaydırıp bulanıklaştırır, tuvali sıcak gölgeyle çarpar."""
    H, W = tuval.shape[:2]; p = int(3 * sig) + 2
    h, w = a_roi.shape
    X0, Y0 = int(np.floor(x0 + dx)) - p, int(np.floor(y0 + dy)) - p
    buf = cv2.copyMakeBorder(a_roi, p, p, p, p, cv2.BORDER_CONSTANT, value=0)
    if sig > 0.3:
        if sig > 6:        # büyük bulanıklık: küçültüp bulanıklaştır
            k = int(sig // 3); kk = (max(1, buf.shape[1] // k), max(1, buf.shape[0] // k))
            buf = cv2.resize(cv2.GaussianBlur(cv2.resize(buf, kk, interpolation=cv2.INTER_AREA), (0, 0), sig / k), (buf.shape[1], buf.shape[0]), interpolation=cv2.INTER_LINEAR)
        else:
            buf = cv2.GaussianBlur(buf, (0, 0), sig)
    xa, ya, xb, yb = max(0, X0), max(0, Y0), min(W, X0 + buf.shape[1]), min(H, Y0 + buf.shape[0])
    if xb <= xa or yb <= ya: return
    g = buf[ya - Y0:yb - Y0, xa - X0:xb - X0] * guc
    tuval[ya:yb, xa:xb] *= 1 - g[..., None] * (1 - GOLGE_RENK)


def golge(tuval, s, x, y, olcek=1.0, aci=0.0, yuk=10.0, guc=1.0):
    """Temas gölgesi (dar, koyu) + düşen gölge (ışığın tersine, yükseklikle yumuşar)."""
    M = _matris(s, x, y, olcek, aci)
    r = _roi(M, s.w, s.h, tuval.shape[1] + 400, tuval.shape[0] + 400)
    if r is None: return
    x0, y0, x1, y1 = r; M2 = M.copy(); M2[:, 2] -= (x0, y0)
    a = cv2.warpAffine(s.a, M2, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR)
    d = GOLGE_YON * yuk
    _golge_maske(tuval, a, x0, y0, d[0], d[1], 2.0 + yuk * 0.42, guc * 0.50 / (1 + yuk / 160))
    temas = max(0.0, 1 - yuk / 40)
    if temas > 0:
        _golge_maske(tuval, a, x0, y0, 1.5, 2.5, 3.0, guc * 0.42 * temas)


# ---- yazı
@functools.lru_cache(maxsize=256)
def _font(ad, boyut, agirlik):
    f = ImageFont.truetype(FONT[ad], int(round(boyut)))
    if ad == "outfit": f.set_variation_by_axes([agirlik])
    return f


def yazi(metin, boyut, renk=KAHVE, ad="outfit", agirlik=500, aralik=0):
    f = _font(ad, boyut, agirlik); l, t, r, b = f.getbbox(metin); p = 6
    w = int(r - l + aralik * len(metin)) + 2 * p; asc, desc = f.getmetrics(); h = asc + desc + 2 * p
    im = Image.new("L", (w, h), 0); d = ImageDraw.Draw(im)
    if aralik:
        x = p - l
        for ch in metin: d.text((x, p), ch, font=f, fill=255); x += f.getlength(ch) + aralik
    else:
        d.text((p - l, p), metin, font=f, fill=255)
    a = np.asarray(im, f32) / 255
    return Sprite(a[..., None] * np.asarray(renk, f32), a, 0, p + asc)      # bağlama: sol, taban çizgisi


def yazi_gen(metin, boyut, ad="outfit", agirlik=500): return _font(ad, boyut, agirlik).getlength(metin)


def bas(dst_rgb, dst_a, s, x, y):
    """Sprite'ı başka bir sprite tamponuna (rgb, a) tam piksel konumla basar."""
    x0, y0 = int(round(x - s.cx)), int(round(y - s.cy))
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(dst_a.shape[1], x0 + s.w), min(dst_a.shape[0], y0 + s.h)
    if xb <= xa or yb <= ya: return
    sr, sa = s.rgb[ya - y0:yb - y0, xa - x0:xb - x0], s.a[ya - y0:yb - y0, xa - x0:xb - x0]
    dst_rgb[ya:yb, xa:xb] = dst_rgb[ya:yb, xa:xb] * (1 - sa)[..., None] + sr
    dst_a[ya:yb, xa:xb] = dst_a[ya:yb, xa:xb] * (1 - sa) + sa


# ---- TEK ÇİZGİ: filmdeki pembe çizginin her hâli (çizgi, odak çizgisi, rota, kurdele, flama ipi, alt çizgi) buradan çıkar
CIZGI_KALINLIK = 11.0
_SS = 2
_SATEN_DOKU = None


def _boya(tuval, a, h, x0, y0, renk, yuk, saten, alfa, golge_guc):
    """Ortak boyama: gölge + hacim + (saten ise) parlama. a,h: tuvalin (x0,y0) köşesine oturan alfa ve yükseklik."""
    global _SATEN_DOKU
    if golge_guc > 0:
        d = GOLGE_YON * yuk
        _golge_maske(tuval, a * alfa, x0, y0, d[0], d[1], 1.2 + yuk * 0.40, golge_guc * 0.46 / (1 + yuk / 120))
    alb = np.broadcast_to(np.asarray(renk, f32), a.shape + (3,)).copy()
    if saten > 0:
        if _SATEN_DOKU is None: _SATEN_DOKU = lif(512, 512, 91, 7, ince=1.5)
        yy, xx = np.mgrid[y0:y0 + a.shape[0], x0:x0 + a.shape[1]]
        alb *= (1 + 0.018 * saten * _SATEN_DOKU[yy % 512, xx % 512])[..., None]
    rgb = aydinlat(alb, h, spek=0.10 + 0.16 * saten, parlak=kar(14, 6, saten), ambiyans=kar(0.60, 0.66, saten), guc=kar(1.0, 1.1, saten))
    rgb = np.clip(rgb, 0, 1.0); a = a * alfa
    bol = tuval[y0:y0 + a.shape[0], x0:x0 + a.shape[1]]
    bol *= (1 - a)[..., None]; bol += rgb * a[..., None]


def _tuval_roi(tuval, nokta, pay):
    H, W = tuval.shape[:2]
    x0, y0 = int(np.floor(nokta[:, 0].min() - pay)), int(np.floor(nokta[:, 1].min() - pay))
    x1, y1 = int(np.ceil(nokta[:, 0].max() + pay)), int(np.ceil(nokta[:, 1].max() + pay))
    x0, y0, x1, y1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
    return (x0, y0, x1, y1) if x1 - x0 > 1 and y1 - y0 > 1 else None


def cizgi(tuval, nokta, kalinlik=CIZGI_KALINLIK, yuk=3.0, saten=0.0, renk=PEMBE, alfa=1.0, golge_guc=1.0):
    """Filmin tek çizgisi. nokta: (N,2) tuval koordinatı; kalinlik: sayı ya da (N,) dizi.
    Yuvarlak uç, yarım boru hacmi, iç parlama, zemine düşen gölge hep buradan.
    saten=1 -> kurdele (yassı kesit, saten parlaması). Hareket bulanıklığı alt kare ortalamasıyla gelir (kur.py)."""
    nokta = np.asarray(nokta, f32)
    if len(nokta) < 2 or alfa <= 0: return
    kal = np.full(len(nokta), kalinlik, f32) if np.isscalar(kalinlik) else np.asarray(kalinlik, f32)
    r = _tuval_roi(tuval, nokta, kal.max() / 2 + 3)
    if r is None: return
    x0, y0, x1, y1 = r; w, h = (x1 - x0) * _SS, (y1 - y0) * _SS
    m = np.zeros((h, w), np.uint8); rl = np.zeros((h, w), f32)
    P = np.round((nokta - (x0, y0)) * _SS * 16).astype(np.int32)
    for i in range(len(P) - 1):
        k = 0.5 * (kal[i] + kal[i + 1]); th = max(1, int(round(k * _SS)))
        cv2.line(m, tuple(P[i]), tuple(P[i + 1]), 255, th, cv2.LINE_AA, 4)
        cv2.line(rl, tuple(P[i]), tuple(P[i + 1]), float(k / 2), th, cv2.LINE_8, 4)
    d = cv2.distanceTransform((m > 127).astype(np.uint8), cv2.DIST_L2, 3) / _SS
    rl = np.maximum(rl, 0.5); kenar = rl * kar(1.0, 0.24, saten)                # saten: kenarı yuvarlak, ortası yassı
    x = np.clip(d / kenar, 0, 1); yuks = kenar * np.sqrt(1 - (1 - x) ** 2)
    a = cv2.resize(m, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA).astype(f32) / 255
    yuks = cv2.resize(yuks.astype(f32), (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA)
    _boya(tuval, a, yuks, x0, y0, renk, yuk, saten, alfa, golge_guc)


def dolgu(tuval, cokgenler, kenar=8.0, yuk=3.0, saten=0.0, renk=PEMBE, alfa=1.0, golge_guc=1.0):
    """Çizginin dolgu hâli (fiyonk halkası, düğüm, pin gövdesi): aynı boyama çekirdeği."""
    hepsi = np.concatenate([np.asarray(c, f32) for c in cokgenler])
    r = _tuval_roi(tuval, hepsi, 3)
    if r is None: return
    x0, y0, x1, y1 = r; w, h = (x1 - x0) * _SS, (y1 - y0) * _SS
    m = np.zeros((h, w), np.uint8)
    for c in cokgenler:
        cv2.fillPoly(m, [np.round((np.asarray(c, f32) - (x0, y0)) * _SS * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
    d = cv2.distanceTransform((m > 127).astype(np.uint8), cv2.DIST_L2, 3) / _SS
    x = np.clip(d / kenar, 0, 1); yuks = kenar * np.sqrt(1 - (1 - x) ** 2)
    a = cv2.resize(m, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA).astype(f32) / 255
    yuks = cv2.resize(yuks.astype(f32), (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA)
    _boya(tuval, a, yuks, x0, y0, renk, yuk, saten, alfa, golge_guc)


def egri(kontrol, adim=14.0):
    """Catmull-Rom ile yumuşatılmış, eşit aralıklı yol."""
    P = np.asarray(kontrol, f32); P = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); out = []
    for i in range(1, len(P) - 2):
        n = max(2, int(np.linalg.norm(P[i + 1] - P[i]) / 6))
        for u in np.linspace(0, 1, n, endpoint=False):
            out.append(0.5 * ((2 * P[i]) + (-P[i - 1] + P[i + 1]) * u + (2 * P[i - 1] - 5 * P[i] + 4 * P[i + 1] - P[i + 2]) * u * u + (-P[i - 1] + 3 * P[i] - 3 * P[i + 1] + P[i + 2]) * u ** 3))
    out.append(P[-2]); return esit(np.array(out, f32), adim)


def esit(yol, adim=14.0):
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(yol, axis=0), axis=1))]
    s = np.linspace(0, d[-1], max(2, int(d[-1] / adim) + 1))
    return np.stack([np.interp(s, d, yol[:, 0]), np.interp(s, d, yol[:, 1])], 1).astype(f32)


def kes(yol, s0, s1):
    """Yolun [s0, s1] piksel aralığındaki parçası (uçlar ara değerle)."""
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(yol, axis=0), axis=1))]
    s0, s1 = max(0.0, s0), min(float(d[-1]), s1)
    if s1 - s0 < 0.5: return yol[:0]
    ic = (d > s0) & (d < s1); s = np.r_[s0, d[ic], s1]
    return np.stack([np.interp(s, d, yol[:, 0]), np.interp(s, d, yol[:, 1])], 1).astype(f32)


def uzunluk(yol): return float(np.linalg.norm(np.diff(yol, axis=0), axis=1).sum())


# ---- kamera ve mercek
def kamera(tuval, cx, cy, olcek, aci, W, H):
    M = cv2.getRotationMatrix2D((float(cx), float(cy)), float(aci), float(olcek))
    M[0, 2] += W / 2 - cx; M[1, 2] += H / 2 - cy
    return cv2.warpAffine(tuval, M, (W, H), flags=cv2.INTER_CUBIC if olcek > 1.001 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


@functools.lru_cache(maxsize=4)
def _mercek_sabit(W, H):
    yy, xx = np.mgrid[0:H, 0:W].astype(f32)
    r2 = ((xx - W / 2) / (W / 2)) ** 2 * 0.55 + ((yy - H / 2) / (H / 2)) ** 2 * 0.55
    vin = (1 - 0.20 * np.clip(r2, 0, 1.6) ** 1.3)[..., None].astype(f32)
    rng = np.random.default_rng(11)
    gren = [cv2.GaussianBlur(rng.standard_normal((H, W)).astype(f32), (0, 0), 0.75) for _ in range(6)]
    return vin, gren


def mercek(kare, kare_no, bulanik=0.0):
    """Son işlem: odak bulanıklığı, hafif ışıma, köşe kararması, sıcak ton eğrisi, ince gren. float -> uint8."""
    H, W = kare.shape[:2]; vin, gren = _mercek_sabit(W, H)
    if bulanik > 0.3: kare = cv2.GaussianBlur(kare, (0, 0), bulanik)
    kucuk = cv2.resize(kare, (W // 8, H // 8), interpolation=cv2.INTER_AREA)
    isima = cv2.resize(cv2.GaussianBlur(np.clip(kucuk - 0.72, 0, 1), (0, 0), 6), (W, H), interpolation=cv2.INTER_LINEAR)
    kare = kare + 0.55 * isima
    kare = kare * vin * np.array([1.018, 1.0, 0.972], f32)
    kare = np.clip(kare, 0, 1); kare = kare + 0.06 * kare * (1 - kare) * (2 * kare - 1) * 4 * 0.5      # yumuşak S eğrisi
    g = gren[kare_no % len(gren)]
    if kare_no // len(gren) % 2: g = g[::-1, ::-1]
    lum = kare.mean(2, keepdims=True)
    kare = kare + (0.026 * g)[..., None] * (0.35 + 0.65 * (1 - lum))
    return np.clip(kare * 255 + 0.5, 0, 255).astype(np.uint8)
