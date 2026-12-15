"""Pudra–kahve–pembe görünümlü reels'ler (1080x1920, 60 fps): “talep et” düğmeleri ve 0–6 yaş.
Görüntü burada, ses reels2.ses_kur ile (Yine Bir Gülnihal düzenlemesi, ev ortamı, dokunma sesi, kapanışta imza sesi).
Kullanım: python3 film/pudra_reels.py [ad ...] [--kare t1,t2,...]"""
import math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/ses")
import puset_pudra as P
from puset_pudra import W, H, FPS, PUDRA, KAHVE, PEMBE, ACIK, SOLUK, yum, asma, yazi, koy, font, SERIF, OUTFIT, KOK
KART = (255, 244, 240)

TALEP = {
    "ptalep": dict(etiket="BAKICI", b1="Bakıcı mı lazım?", dugme="Bakıcı talep et",
                   satir=[("Ne zaman", "Cumartesi 19.00–23.00"), ("Kimin için", "Defne, 3 yaş"), ("Nerede", "Beşiktaş")]),
    "ptemizlik": dict(etiket="TEMİZLİK", b1="Temizlikçi mi lazım?", dugme="Temizlikçi talep et",
                      satir=[("Ne zaman", "Salı sabah"), ("Ev", "2+1, iki çocuklu"), ("Nerede", "Beşiktaş")]),
}
YAS = [("0–1 yaş", "uyku, ek gıda"), ("2 yaş", "kreş arayışı"), ("4 yaş", "oyun arkadaşı"), ("6 yaş", "okula hazırlık")]
G0 = {"ptalep": 10.3, "ptemizlik": 10.3, "p06": 10.4, "ppov": 10.3, "pfark": 10.3, "pilk3": 10.3, "pguven": 10.3, "ptakas": 10.3, "pbulus": 10.3, "sinternet": 10.3, "srobot": 10.3, "silan": 10.3, "stemiz": 10.3, "sgrup": 10.3, "sbahar": 10.3, "stuba": 10.3, "sfulya": 10.3, "skubra": 10.3, "skomsu": 10.3, "spelin": 10.3, "sped1": 10.3, "sped2": 10.3, "sped3": 10.3, "sped4": 10.3}
_Y = {}
def Y(metin, boyut, renk=KAHVE, serif=False, agirlik=400, **kw):
    k = (metin, boyut, renk, serif, agirlik, tuple(kw.items()))
    if k not in _Y: _Y[k] = yazi(metin, font(SERIF, boyut) if serif else font(OUTFIT, boyut, agirlik), renk, **kw)
    return _Y[k]

def ust(k, t, etiket):
    koy(k, P.LOGO_UST, 90, 215, yum(t / 0.4)); e = Y(etiket, 30, SOLUK, agirlik=600, aralik=7); koy(k, e[0], W - 90 - e[1], 243, yum((t - 0.15) / 0.4))

def hap(k, cx, cy, hw, hh, renk, a=1.0):
    if a <= 0.004 or hw < 1 or hh < 1: return
    x0, y0 = int(cx - hw), int(cy - hh); p = Image.new("RGBA", (int(2 * hw) + 2, int(2 * hh) + 2), (0, 0, 0, 0))
    ImageDraw.Draw(p).rounded_rectangle((0, 0, int(2 * hw), int(2 * hh)), radius=min(hh, 64), fill=tuple(renk) + (int(255 * a),)); k.alpha_composite(p, (max(x0, 0), max(y0, 0)))

def gel(k, y_, x, y, t, t0, kay=22):
    koy(k, y_[0], x, y + kay * (1 - yum((t - t0) / 0.45)), yum((t - t0) / 0.4))

def s_talep(t, ad):
    V = TALEP[ad]; k = Image.new("RGBA", (W, H), PUDRA + (255,)); ust(k, t, V["etiket"])
    gel(k, Y(V["b1"], 112 if len(V["b1"]) < 18 else 96, serif=True), 84, 380, t, 0.30, 30)
    gel(k, Y("Tek düğme yeter.", 112 if len(V["b1"]) < 18 else 96, serif=True), 84, 500, t, 0.75, 30)
    a = yum((t - 1.2) / 0.4); hap(k, 540, 905 + 24 * (1 - asma((t - 1.2) / 0.5)), 450, 215, KART, a)
    for i, (et, deg) in enumerate(V["satir"]):
        t0 = 1.5 + 0.8 * i; y = 716 + 134 * i
        gel(k, Y(et, 30, SOLUK, agirlik=500), 140, y, t, t0, 14); gel(k, Y(deg, 46, agirlik=600), 138, y + 40, t, t0 + 0.08, 14)
        if i < 2 and t > t0:
            p = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(p).line([(140, y + 118), (940, y + 118)], fill=(236, 214, 210, int(255 * yum((t - t0) / 0.4))), width=3); k.alpha_composite(p)
    # düğme: belirir, 5.1'de dokunulur, pembeye döner
    a = yum((t - 3.9) / 0.35); o = asma((t - 3.9) / 0.5); bas = math.sin(math.pi * min(max((t - 5.0) / 0.3, 0), 1)); d = yum((t - 5.2) / 0.35); cy = 1265
    if a > 0:
        o *= 1 - 0.05 * bas; renk = tuple(int(KAHVE[i] + (PEMBE[i] - KAHVE[i]) * d) for i in range(3))
        hap(k, 540, cy, 450 * o, 68 * o, renk, a)
        m1 = Y(V["dugme"], 54, ACIK, agirlik=600); m2 = Y("Talebin alındı", 54, KAHVE, agirlik=600)
        koy(k, m1[0], 540 - m1[1] / 2, cy - 40, a * (1 - d)); koy(k, m2[0], 540 - m2[1] / 2 + 30, cy - 40, d)
        if d > 0.02:
            p = Image.new("RGBA", (W, H), (0, 0, 0, 0)); x0 = 540 - m2[1] / 2 - 34; u = yum((t - 5.3) / 0.35)
            N = [(x0, cy), (x0 + 16, cy + 16), (x0 + 46, cy - 18)]; n = 1 + u; pts = [N[0], N[1]] if u < 0.5 else N
            ImageDraw.Draw(p).line(pts, fill=KAHVE + (int(255 * d),), width=9, joint="curve"); k.alpha_composite(p)
        r = (t - 5.1) / 0.6
        if 0 < r < 1:
            p = Image.new("RGBA", (W, H), (0, 0, 0, 0)); rr = 40 + 160 * r; ImageDraw.Draw(p).ellipse((760 - rr, cy - rr, 760 + rr, cy + rr), outline=PEMBE + (int(230 * (1 - r)),), width=8); k.alpha_composite(p)
    gel(k, Y("Talebin mahallene ulaştı.", 48, agirlik=500), 88, 1400, t, 6.3); gel(k, Y("Gerisi sana gelsin.", 48), 88, 1468, t, 7.2)
    return k

def s_06(t, ad):
    k = Image.new("RGBA", (W, H), PUDRA + (255,)); ust(k, t, "0–6 YAŞ")
    gel(k, Y("0–6 yaş.", 150, serif=True), 84, 370, t, 0.30, 30); gel(k, Y("Her yaşın ihtiyacı başka.", 76, serif=True), 88, 550, t, 0.9, 24)
    for i, (yas, konu) in enumerate(YAS):
        t0 = 1.7 + 0.9 * i; y = 760 + 128 * i; a = yum((t - t0) / 0.35); o = asma((t - t0) / 0.45); e = Y(yas, 40, agirlik=600)
        hap(k, 90 + 140, y, 140 * o, 44 * o, PEMBE, a); koy(k, e[0], 230 - e[1] / 2, y - 30, a)
        gel(k, Y(konu, 46, agirlik=500), 410, y - 33, t, t0 + 0.12, 14)
    for i, m in enumerate(("Bakıcı talep et", "Temizlikçi talep et")):
        t0 = 5.6 + 0.5 * i; a = yum((t - t0) / 0.35); o = asma((t - t0) / 0.5); cy = 1330 + 150 * i; e = Y(m, 50, ACIK, agirlik=600)
        hap(k, 540, cy, 450 * o, 62 * o, KAHVE, a); koy(k, e[0], 540 - e[1] / 2, cy - 37, a)
    gel(k, Y("Hangi yaşta olursa olsun, mahallen yanında.", 44, agirlik=500, en=900), 88, 1590, t, 7.5)
    return k

# ------------------------------------------------------------------ özellik reels'leri: her biri ayrı taktik
def zemin(): return Image.new("RGBA", (W, H), PUDRA + (255,))

def kutu(k, x0, y0, x1, y1, r, renk, a=1.0, golge=True):
    if a <= 0.004: return
    x0, y0, x1, y1 = int(x0), int(y0), int(x1), int(y1)
    p = Image.new("RGBA", (x1 - x0 + 1, y1 - y0 + 15), (0, 0, 0, 0)); d = ImageDraw.Draw(p)
    if golge: d.rounded_rectangle((0, 12, x1 - x0, y1 - y0 + 12), radius=r, fill=(206, 160, 158, int(60 * a)))
    d.rounded_rectangle((0, 0, x1 - x0, y1 - y0), radius=r, fill=tuple(renk) + (int(255 * a),)); k.alpha_composite(p, (x0, y0))

def cizgi(k, pts, renk, kal, a=1.0):
    if a <= 0.004: return
    xs = [q[0] for q in pts]; ys = [q[1] for q in pts]; x0, y0 = int(min(xs) - kal), int(min(ys) - kal)
    p = Image.new("RGBA", (int(max(xs) - x0 + kal + 2), int(max(ys) - y0 + kal + 2)), (0, 0, 0, 0))
    ImageDraw.Draw(p).line([(q[0] - x0, q[1] - y0) for q in pts], fill=tuple(renk) + (int(255 * a),), width=int(kal), joint="curve"); k.alpha_composite(p, (max(x0, 0), max(y0, 0)))

def tik(k, x, y, s, renk, a=1.0, u=1.0):
    N = [(x, y), (x + 0.35 * s, y + 0.35 * s), (x + s, y - 0.4 * s)]
    if u <= 0: return
    if u < 0.4: pts = [N[0], (N[0][0] + (N[1][0] - N[0][0]) * u / 0.4, N[0][1] + (N[1][1] - N[0][1]) * u / 0.4)]
    else: v = (u - 0.4) / 0.6; pts = [N[0], N[1], (N[1][0] + (N[2][0] - N[1][0]) * v, N[1][1] + (N[2][1] - N[1][1]) * v)]
    cizgi(k, pts, renk, max(4, s * 0.16), a)

def daire(k, cx, cy, r, renk, a=1.0, harf=None, yrenk=KAHVE):
    if a <= 0.004 or r < 1: return
    p = Image.new("RGBA", (int(2 * r) + 2, int(2 * r) + 2), (0, 0, 0, 0)); ImageDraw.Draw(p).ellipse((0, 0, int(2 * r), int(2 * r)), fill=tuple(renk) + (int(255 * a),))
    k.alpha_composite(p, (int(cx - r), int(cy - r)))
    if harf: e = Y(harf, int(r * 1.05), yrenk, serif=True); koy(k, e[0], cx - e[1] / 2, cy - 0.74 * r * 1.05, a)

def sigdir(metin, boyut, en=900, **kw):
    while True:
        y_ = Y(metin, boyut, serif=True, **kw)
        if y_[1] <= en or boyut <= 44: return y_, boyut
        boyut -= 4

def baslik(k, t, kanca, son, t_son=7.4, b=(116, 96)):
    """Üstte kanca (ilk saniyede görünür); t_son'da yerini cevaba bırakır, cevabın ikinci satırının altı pembe çizilir."""
    s = 1 - yum((t - t_son) / 0.3); y = 380
    for i, m in enumerate(kanca):
        y_, bb = sigdir(m, b[i]); t0 = -0.15 + 0.45 * i
        if s > 0: koy(k, y_[0], 84, y + 26 * (1 - yum((t - t0) / 0.5)), yum((t - t0) / 0.3) * s)
        y += bb * 1.12
    if t > t_son:
        y = 380
        for i, m in enumerate(son):
            y_, bb = sigdir(m, b[i]); t0 = t_son + 0.25 + 0.35 * i; gel(k, y_, 84, y, t, t0, 30)
            if i == len(son) - 1:
                u = yum((t - t0 - 0.35) / 0.5)
                if u > 0: cizgi(k, [(88, y + bb * 1.08), (88 + (y_[1] - 12) * u, y + bb * 1.08)], PEMBE, 9)
            y += bb * 1.12

def balon(k, metin, x, y, sag, renk, a, ad=None, en=560, boyut=36):
    e = Y(metin, boyut, KAHVE, agirlik=500, en=en); n = Y(ad, 26, SOLUK, agirlik=700) if ad else None
    gen = max(e[1], n[1] if n else 0) + 52; yuk = e[2] - 12 + 34 + (36 if n else 0)
    x0 = x - gen if sag else x; dy = 18 * (1 - asma((a - 0) / 1)) if False else 0
    kutu(k, x0, y, x0 + gen, y + yuk, 30, renk, a, golge=False)
    if n: koy(k, n[0], x0 + 26, y + 14, a)
    koy(k, e[0], x0 + 26, y + 14 + (36 if n else 0), a); return yuk

def s_pov(t, ad):
    k = zemin(); ust(k, t, "SOR")
    baslik(k, t, ["POV: Saat 22.40.", "Yarın kreş kapalı."], ["Gece bile", "mahallen cevap verir."])
    a = yum((t - 1.0) / 0.4); dy = 30 * (1 - asma((t - 1.0) / 0.5)); kutu(k, 90, 760 + dy, 990, 1510 + dy, 44, KART, a)
    koy(k, Y("Beşiktaş · 0–6 yaş grubu", 30, SOLUK, agirlik=600)[0], 130, 792 + dy, a)
    if a > 0: cizgi(k, [(130, 846 + dy), (950, 846 + dy)], (240, 220, 216), 3, a)
    y = 872
    h = balon(k, "Yarın sabah 3 yaşındaki kızıma bakabilecek biri var mı?", 950, y + 16 * (1 - asma((t - 1.7) / 0.5)), True, PEMBE, yum((t - 1.7) / 0.35))
    y += h + 30
    for i, (isim, harf, mesaj) in enumerate([("Ayşe", "A", "Annem sabah gelebilir, ikisine bakar."), ("Selin", "S", "Aynı apartmandayız, bize bırak."), ("Derya", "D", "Oynasınlar, öğlen getiririm.")]):
        t0 = 3.0 + 1.0 * i; a = yum((t - t0) / 0.35); dy = 16 * (1 - asma((t - t0) / 0.5))
        daire(k, 162, y + 44 + dy, 32, (232, 180, 178), a, harf)
        y += balon(k, mesaj, 214, y + dy, False, (250, 228, 226), a, ad=isim, en=640) + 20
    return k

FARK = [("Herkes, her yerden", "Kendi mahallen"), ("Her yaştan sohbet", "Çocuğunun yaşı"), ("Tanımadığın biri", "Doğrulanmış anne"), ("Kaybolan soru", "Cevaplanan soru")]
def s_fark(t, ad):
    k = zemin(); ust(k, t, "FARK")
    baslik(k, t, ["Anne grubu mu,", "Annea mı?"], ["Aynı ihtiyaç,", "doğru yer."], b=(116, 116))
    a = yum((t - 1.0) / 0.35); koy(k, Y("Eskiden", 34, SOLUK, agirlik=600)[0], 110, 770, a)
    e = Y("Annea'da", 34, KAHVE, agirlik=700); hap(k, 600 + e[1] / 2 + 26, 795, (e[1] / 2 + 26) * asma((t - 1.2) / 0.5), 32, PEMBE, yum((t - 1.2) / 0.3)); koy(k, e[0], 626, 795 - 0.72 * 34, yum((t - 1.2) / 0.3))
    for i, (sol, sag) in enumerate(FARK):
        t0 = 1.8 + 1.15 * i; y = 890 + 150 * i
        es = Y(sol, 42, SOLUK, agirlik=500); gel(k, es, 110, y, t, t0, 16)
        u = yum((t - t0 - 0.45) / 0.35)
        if u > 0: cizgi(k, [(106, y + 34), (106 + (es[1] - 4) * u, y + 34)], SOLUK, 5)
        a = yum((t - t0 - 0.6) / 0.3); daire(k, 586, y + 31, 22 * asma((t - t0 - 0.6) / 0.45), PEMBE, a); tik(k, 575, y + 32, 22, KAHVE, a, yum((t - t0 - 0.7) / 0.3))
        gel(k, Y(sag, 42, KAHVE, agirlik=700), 626, y, t, t0 + 0.6, 16)
        if i < 3 and t > t0: cizgi(k, [(110, y + 112), (970, y + 112)], (238, 200, 198), 2, yum((t - t0) / 0.4))
    return k

ILK3 = [("Grubuna katıl", "Mahallen, çocuğunun yaşı."), ("Küçüleni takas et", "Tulum dolapta beklemesin."), ("Buluşmaya git", "Parkta kahve, çocuklara oyun.")]
def s_ilk3(t, ad):
    k = zemin(); ust(k, t, "AÇILINCA")
    baslik(k, t, ["Annea açılınca", "ilk yapacağın 3 şey."], ["Kaydet,", "açılınca hatırla."], b=(104, 84))
    for i, (bas, alt) in enumerate(ILK3):
        t0 = 1.3 + 1.6 * i; y = 760 + 210 * i; a = yum((t - t0) / 0.35); dx = 60 * (1 - asma((t - t0) / 0.55))
        kutu(k, 90 + dx, y, 990 + dx, y + 180, 40, KART, a)
        daire(k, 180 + dx, y + 90, 50 * asma((t - t0 - 0.1) / 0.5), PEMBE, a, str(i + 1))
        koy(k, Y(bas, 54, serif=True)[0], 262 + dx, y + 30, a); koy(k, Y(alt, 34, SOLUK, agirlik=500)[0], 264 + dx, y + 108, yum((t - t0 - 0.3) / 0.35))
    return k

_RZ = {}
def rozet():
    if "r" not in _RZ:
        e = Y("Doğrulanmış anne", 40, KAHVE, agirlik=700); w, h = e[1] + 130, 92
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); ImageDraw.Draw(im).rounded_rectangle((0, 0, w - 1, h - 1), radius=46, fill=PEMBE + (255,))
        im.alpha_composite(e[0], (90, int(h / 2 - 0.72 * 40))); t_ = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(t_)
        d.line([(36, 46), (50, 60), (74, 32)], fill=KAHVE + (255,), width=8, joint="curve"); im.alpha_composite(t_); _RZ["r"] = im
    return _RZ["r"]

def s_guven(t, ad):
    k = zemin(); ust(k, t, "GÜVEN")
    baslik(k, t, ["Çocuğunu kime", "emanet ediyorsun?"], ["Tanımadığın ilan değil,", "komşun."], b=(104, 104))
    a = yum((t - 1.2) / 0.4); dy = 30 * (1 - asma((t - 1.2) / 0.55)); kutu(k, 130, 770 + dy, 950, 1110 + dy, 44, KART, a)
    daire(k, 260, 900 + dy, 76, (232, 180, 178), a, "Ş")
    koy(k, Y("Şule", 66, serif=True)[0], 370, 830 + dy, a); koy(k, Y("Beşiktaş · 2 sokak öte", 34, SOLUK, agirlik=500)[0], 372, 922 + dy, a)
    koy(k, Y("İki çocuk annesi", 34, SOLUK, agirlik=500)[0], 372, 970 + dy, a)
    u = (t - 3.0) / 0.45
    if u > 0:
        r = rozet(); s = 1 + 0.6 * (1 - asma(u)); im = r.resize((int(r.width * s), int(r.height * s)), Image.LANCZOS)
        koy(k, im, 540 - im.width / 2, 1110 - im.height / 2, yum(u / 0.6))
    gel(k, Y("Annea'da herkes doğrulanmış anne.", 44, agirlik=600), 90, 1230, t, 4.4); gel(k, Y("Güvenli, denetlenen topluluk.", 44, SOLUK, agirlik=500), 90, 1300, t, 5.2)
    return k

def esya(tur, n=300):
    if tur in _RZ: return _RZ[tur]
    S = 3; im = Image.new("RGBA", (n * S, n * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); u = lambda *v: tuple(x * S * n / 100 for x in v)
    K = KAHVE + (255,); Pm = PEMBE + (255,)
    if tur == "tulum":
        d.rounded_rectangle(u(10, 16, 34, 34), radius=6 * S * n / 100, fill=Pm); d.rounded_rectangle(u(66, 16, 90, 34), radius=6 * S * n / 100, fill=Pm)
        d.rounded_rectangle(u(26, 10, 74, 92), radius=12 * S * n / 100, fill=Pm); d.polygon([u(46, 66), u(54, 66), u(54, 92), u(46, 92)], fill=(0, 0, 0, 0))
        for y in (30, 46, 62): d.line([u(28, y), u(72, y)], fill=K, width=int(3 * S * n / 100))
        d.ellipse(u(42, 6, 58, 16), fill=(0, 0, 0, 0))
    elif tur == "patik":
        for x in (8, 52):
            d.rounded_rectangle(u(x + 6, 20, x + 26, 60), radius=8 * S * n / 100, fill=Pm); d.ellipse(u(x, 50, x + 40, 82), fill=Pm); d.rounded_rectangle(u(x + 4, 18, x + 28, 30), radius=5 * S * n / 100, fill=K)
    elif tur == "kitap":
        d.rounded_rectangle(u(14, 14, 86, 86), radius=6 * S * n / 100, fill=Pm); d.rectangle(u(14, 14, 26, 86), fill=K)
        P.kalp(d, 58 * S * n / 100, 52 * S * n / 100, 16 * S * n / 100, K)
    else:
        d.ellipse(u(12, 12, 88, 88), fill=Pm); w_ = int(5 * S * n / 100)
        d.arc(u(12, -6, 88, 54), 25, 155, fill=K, width=w_); d.arc(u(12, 46, 88, 106), 205, 335, fill=K, width=w_); d.line([u(50, 12), u(50, 88)], fill=K, width=w_)
    _RZ[tur] = im.resize((n, n), Image.LANCZOS); return _RZ[tur]

def ev_ciz(k, cx, yer, a=1.0):
    p = Image.new("RGBA", (260, 260), (0, 0, 0, 0)); d = ImageDraw.Draw(p)
    d.polygon([(10, 110), (130, 10), (250, 110)], fill=KAHVE + (255,)); d.rectangle((40, 104, 220, 250), fill=KAHVE + (255,))
    d.rounded_rectangle((104, 160, 156, 250), radius=20, fill=PEMBE + (255,)); d.rectangle((60, 140, 90, 170), fill=KART + (255,)); d.rectangle((170, 140, 200, 170), fill=KART + (255,))
    koy(k, p, cx - 130, yer - 250, a)

TAKAS = [("tulum", "Tulum"), ("patik", "Patik"), ("kitap", "Masal kitabı"), ("top", "Top")]
def s_takas(t, ad):
    k = zemin(); ust(k, t, "TAKAS")
    baslik(k, t, ["Küçülen her şey", "bir sokak öteye."], ["Satma, kargolama.", "Takas et."], b=(104, 104))
    a = yum((t - 0.9) / 0.4); ev_ciz(k, 800, 1400, a)
    koy(k, Y("bir sokak öte", 32, SOLUK, agirlik=600)[0], 700, 1424, a)
    if a > 0:                                                      # kesik pembe yol
        for j in range(14):
            q0, q1 = j / 14, (j + 0.55) / 14
            f = lambda q: (300 + 500 * q, 1080 - 260 * math.sin(math.pi * q) + 80 * q)
            if q1 <= yum((t - 0.9) / 0.8): cizgi(k, [f(q0), f(q1)], PEMBE, 8, a)
    for i, (tur, isim) in enumerate(TAKAS):
        t0 = 1.4 + 1.35 * i; u = t - t0
        if u < 0 or u > 1.5: continue
        g = asma(u / 0.4); uc = yum((u - 0.7) / 0.7)
        x = 300 + 500 * uc; y = 1080 - 260 * math.sin(math.pi * uc) + 80 * uc; s = (0.2 + 0.8 * g) * (1 - 0.75 * uc)
        im = esya(tur); im = im.resize((max(int(im.width * s), 1), max(int(im.height * s), 1)), Image.LANCZOS)
        koy(k, im, x - im.width / 2, y - im.height / 2, 1 - yum((u - 1.3) / 0.2))
        e = Y(isim, 46, KAHVE, agirlik=700); koy(k, e[0], 300 - e[1] / 2, 1250, yum(u / 0.3) * (1 - yum((u - 0.75) / 0.25)))
    return k

def s_bulus(t, ad):
    k = zemin(); ust(k, t, "BULUŞ")
    baslik(k, t, ["Hafta sonu", "planın hazır."], ["Çocuklar oynasın,", "sen sıcak bi kahve iç."], b=(116, 96))
    a = yum((t - 1.0) / 0.4); dy = 30 * (1 - asma((t - 1.0) / 0.55)); kutu(k, 90, 760 + dy, 990, 1420 + dy, 44, KART, a)
    e = Y("CMT 10.30", 34, KAHVE, agirlik=700, aralik=2); hap(k, 130 + e[1] / 2 + 24, 822 + dy, e[1] / 2 + 24, 32, PEMBE, a); koy(k, e[0], 154, 822 + dy - 0.72 * 34, a)
    koy(k, Y("Parkta kahve & oyun", 64, serif=True)[0], 128, 880 + dy, a); koy(k, Y("Beşiktaş · mahalle parkı", 36, SOLUK, agirlik=500)[0], 132, 972 + dy, a)
    d = yum((t - 4.4) / 0.35); yeni = asma((t - 4.5) / 0.5)
    renkler = [(232, 180, 178), KAHVE, (240, 200, 196), PEMBE, (214, 160, 158), (232, 180, 178), KAHVE, (240, 200, 196)]
    for j, r_ in enumerate(renkler):
        daire(k, 160 + 52 * j, 1100 + dy, 36, KART, a); daire(k, 160 + 52 * j, 1100 + dy, 31, r_, a)
    if yeni > 0: daire(k, 160 + 52 * 8, 1100 + dy, 36 * yeni, KART, a); daire(k, 160 + 52 * 8, 1100 + dy, 31 * yeni, PEMBE, a, "S" if yeni > 0.6 else None)
    c1 = Y("8 anne katılıyor", 34, KAHVE, agirlik=600); c2 = Y("9 anne katılıyor", 34, KAHVE, agirlik=600)
    koy(k, c1[0], 640, 1076 + dy, a * (1 - d)); koy(k, c2[0], 640, 1076 + dy, d)
    ab = yum((t - 2.6) / 0.35); o = asma((t - 2.6) / 0.5); bas = math.sin(math.pi * min(max((t - 4.2) / 0.3, 0), 1)); o *= 1 - 0.05 * bas; cy = 1300 + dy
    renk = tuple(int(KAHVE[i] + (PEMBE[i] - KAHVE[i]) * d) for i in range(3)); hap(k, 540, cy, 400 * o, 64 * o, renk, ab)
    m1 = Y("Katılıyorum", 50, ACIK, agirlik=600); m2 = Y("Katılıyorsun", 50, KAHVE, agirlik=600)
    koy(k, m1[0], 540 - m1[1] / 2, cy - 36, ab * (1 - d)); koy(k, m2[0], 540 - m2[1] / 2 + 26, cy - 36, d); tik(k, 540 - m2[1] / 2 - 34, cy, 34, KAHVE, d, yum((t - 4.6) / 0.35))
    return k

# ------------------------------------------------------------------ "… sorma, … sor" serisi: renk bloklu üç vuruş
MINT, KREM, BEYAZ = (0x62, 0xAE, 0x98), (0xF8, 0xF2, 0xEA), (255, 252, 248)
SOR = {
    "sinternet": dict(etiket="SOR", renk=(KREM, MINT, PEMBE), b=(["İnternete", "sorma."], ["İrem'e", "sor."], ["Cevap", "mahallende."]),
                      v1=("arama", "Beşiktaş'ta iyi bir oyun grubu?", [("En iyi 10 oyun grubu (2019)", "liste sitesi · reklam"), ("Oyun grubu nedir? Tam rehber", "blog"), ("Bu soru daha önce soruldu", "forum · cevapsız")]),
                      v2=("kisi", "İrem", "İ", "2 sokak öte · oğlu 3 yaşında", "Salı günleri parkta toplanıyoruz, gel!")),
    "srobot": dict(etiket="SOR", renk=(KREM, PEMBE, MINT), b=(["Robota", "sorma."], ["Reyhan'a", "sor."], ["Deneyen anne,", "bir sokak ötede."]),
                   v1=("robot", "Kreş seçerken neye bakmalıyım?", "Kreş seçerken dikkat edilmesi gereken genel maddeler şunlardır: 1) Konum 2) Fiyat 3) Kadro 4) Fiziki koşullar 5)"),
                   v2=("kisi", "Reyhan", "R", "Aynı sokak · kızı 4 yaşında", "Bizim kreşin yarın açık günü var, birlikte gidelim.")),
    "silan": dict(etiket="BAKICI", renk=(KREM, MINT, PUDRA), b=(["Bakıcıyı", "ilandan seçme."], ["Komşuna", "sor."], ["Komşunun önerdiği bakıcı,", "bir sokak ötede."]),
                  v1=("ilan",), v2=("dugme", "Bakıcı talep et", ["Cumartesi akşam", "Beşiktaş", "3 yaş"])),
    "stemiz": dict(etiket="TEMİZLİK", renk=(KREM, PEMBE, MINT), b=(["Temizlikçi için", "on kişiyi arama."], ["Tek düğme", "yeter."], ["Talep et,", "gerisi sana gelsin."]),
                   v1=("cagri",), v2=("dugme", "Temizlikçi talep et", ["Salı sabah", "Beşiktaş", "2+1 ev"])),
    "sgrup": dict(etiket="GRUP", renk=(KREM, MINT, PEMBE), b=(["Kalabalık gruba", "sorma."], ["Mahallene", "sor."], ["Kendi mahallen,", "çocuğunun yaşı."]),
                  v1=("akis",), v2=("grup",)),
}
VURUS = [(-1.0, 3.4), (3.4, 7.0), (7.0, 99.0)]; GECIS = 0.38

def logo_boya(yol, yuk, ikinci):
    """Resmî logo; biçimi aynen, gönderideki gibi kahve + ikinci renk (pembe zeminde açık krem)."""
    im = Image.open(yol).convert("RGBA"); a = np.asarray(im).astype(np.float32)
    t = np.clip((a[..., 0] - a[..., 1] + 32) / 152, 0, 1)[..., None]
    rgb = np.array(KAHVE, np.float32) * (1 - t) + np.array(ikinci, np.float32) * t
    im = Image.fromarray(np.concatenate([rgb, a[..., 3:]], 2).astype(np.uint8), "RGBA"); return im.resize((round(im.width * yuk / im.height), yuk), Image.LANCZOS)
LOGO_P = logo_boya(f"{KOK}/assets/marka/png/yatay.png", 84, ACIK)
IKON = {"p": logo_boya(f"{KOK}/assets/marka/png/ikon.png", 300, PEMBE), "a": logo_boya(f"{KOK}/assets/marka/png/ikon.png", 300, ACIK)}

def bas(k, t, satirlar, t0, b=150):
    y = 380
    for i, m in enumerate(satirlar):
        y_, bb = sigdir(m, b); gel(k, y_, 84, y, t, t0 + 0.28 * i, 30); y += bb * 1.08
    return y

def carpi(k, t, t0, x0, y0, x1, y1):
    for (a, b_), d in zip((((x0, y0), (x1, y1)), ((x1, y0), (x0, y1))), (0, 0.18)):
        u = yum((t - t0 - d) / 0.3)
        if u > 0: cizgi(k, [a, (a[0] + (b_[0] - a[0]) * u, a[1] + (b_[1] - a[1]) * u)], (226, 92, 98), 18)

def yildiz(k, x, y, r, n, a=1.0):
    p = Image.new("RGBA", (int(r * 2 * 5.6), int(r * 2 + 2)), (0, 0, 0, 0)); d = ImageDraw.Draw(p)
    for j in range(5):
        cx = r + j * r * 2.3; P_ = [(cx + (r if q % 2 == 0 else r * 0.45) * math.sin(q * math.pi / 5), r - (r if q % 2 == 0 else r * 0.45) * math.cos(q * math.pi / 5)) for q in range(10)]
        d.polygon(P_, fill=(PEMBE if j < n else (236, 220, 214)) + (255,))
    koy(k, p, x, y, a)

def v_arama(k, t, t0, q, sonuc):
    a = yum((t - t0 - 0.1) / 0.3); kutu(k, 90, 780, 990, 880, 50, BEYAZ, a)
    daire(k, 154, 824, 20, KAHVE, a); daire(k, 154, 824, 13, BEYAZ, a)
    if a > 0: cizgi(k, [(168, 838), (182, 852)], KAHVE, 7, a)
    n = int(max(t - t0 - 0.2, 0) * 26); koy(k, Y(q[:n], 38, KAHVE, agirlik=500)[0], 206, 804, a)
    for j, (bas_, alt) in enumerate(sonuc):
        tt = t0 + 1.2 + 0.28 * j; y = 920 + 140 * j; aa = yum((tt - 0) * 0 + (t - tt) / 0.3)
        kutu(k, 90, y + 14 * (1 - asma((t - tt) / 0.45)), 990, y + 120, 30, BEYAZ, aa)
        koy(k, Y(bas_, 36, KAHVE, agirlik=600)[0], 126, y + 22, aa); koy(k, Y(alt, 28, SOLUK, agirlik=500)[0], 128, y + 72, aa)
    carpi(k, t, t0 + 2.35, 130, 930, 950, 1330)

def v_robot(k, t, t0, q, cevap):
    balon(k, q, 950, 790 + 16 * (1 - asma((t - t0 - 0.1) / 0.5)), True, PEMBE, yum((t - t0 - 0.1) / 0.3), boyut=38)
    a = yum((t - t0 - 0.6) / 0.3); kutu(k, 104, 960, 196, 1052, 22, KAHVE, a, golge=False)
    if a > 0: cizgi(k, [(150, 960), (150, 932)], KAHVE, 6, a); daire(k, 150, 930, 9, KAHVE, a); daire(k, 132, 1000, 9, PUDRA, a); daire(k, 168, 1000, 9, PUDRA, a)
    n = int(max(t - t0 - 0.8, 0) * 60); balon(k, cevap[:max(n, 1)], 220, 950, False, BEYAZ, a, ad="Asistan", en=640, boyut=34)
    carpi(k, t, t0 + 2.35, 130, 940, 950, 1330)

def v_ilan(k, t, t0):
    for j, (bas_, alt, n) in enumerate([("B. K. · Bakıcı", "Profil fotoğrafı yok", 5), ("S. T. · Deneyimli bakıcı", "Yorum: “İyi.”", 4), ("M. A. · Bakıcı", "Referans: yok", 5)]):
        tt = t0 + 0.3 + 0.35 * j; y = 790 + 175 * j; aa = yum((t - tt) / 0.3)
        kutu(k, 90, y + 14 * (1 - asma((t - tt) / 0.45)), 990, y + 150, 30, BEYAZ, aa)
        daire(k, 170, y + 75, 46, (236, 220, 214), aa, "?", SOLUK)
        koy(k, Y(bas_, 38, KAHVE, agirlik=600)[0], 244, y + 26, aa); koy(k, Y(alt, 30, SOLUK, agirlik=500)[0], 246, y + 82, aa); yildiz(k, 700, y + 36, 15, n, aa)
    carpi(k, t, t0 + 2.35, 130, 800, 950, 1320)

def v_cagri(k, t, t0):
    a = yum((t - t0 - 0.1) / 0.3); kutu(k, 90, 780, 990, 1360, 40, BEYAZ, a)
    koy(k, Y("Son aramalar", 34, KAHVE, agirlik=700)[0], 130, 806, a)
    for j, (isim, saat) in enumerate([("Temizlik · Ayşe H.", "09.12"), ("Temizlik · Gül", "09.20"), ("Temizlik ajansı", "09.31"), ("Temizlik · Fatma", "09.47"), ("Temizlik · Nur", "10.05")]):
        tt = t0 + 0.4 + 0.3 * j; y = 880 + 92 * j; aa = yum((t - tt) / 0.25)
        daire(k, 150, y + 30, 22, (250, 228, 226), aa); cizgi(k, [(140, y + 22), (160, y + 40)], (226, 92, 98), 5, aa); cizgi(k, [(160, y + 22), (140, y + 40)], (226, 92, 98), 5, aa)
        koy(k, Y(isim, 36, KAHVE, agirlik=600)[0], 192, y + 2, aa); koy(k, Y("Cevapsız · " + saat, 28, SOLUK, agirlik=500)[0], 194, y + 46, aa)
    carpi(k, t, t0 + 2.35, 130, 860, 950, 1330)

AKIS = ["Günaydın", "Hayırlı cumalar", "Satılık koltuk, az kullanılmış", "Kampanya linki burada", "Bu mesajı 10 kişiye gönder", "Günaydın", "Kayıp kedi aranıyor", "İyi akşamlar"]
def v_akis(k, t, t0):
    a = yum((t - t0 - 0.05) / 0.3); kutu(k, 90, 760, 990, 1380, 40, BEYAZ, a)
    koy(k, Y("Anne grubu · 742 kişi", 30, SOLUK, agirlik=600)[0], 130, 786, a)
    n = (t - t0 - 0.9) / 0.22; kay = 92 * max(n, 0)
    y = 1250 - kay
    if y > 830: balon(k, "Yakında iyi bir çocuk doktoru?", 950, y, True, PEMBE, a * min(1, (y - 830) / 60), boyut=34)
    for j, m in enumerate(AKIS):
        yy = 1250 - 92 * (n - j) + 92 if n > j else None
        if yy is None: continue
        yy = 1250 - 92 * (n - j - 1)
        if 830 < yy < 1300: balon(k, m, 130, yy, False, (243, 236, 230), a * min(1, (yy - 830) / 60, (1300 - yy) / 30), boyut=32)
    carpi(k, t, t0 + 2.5, 130, 880, 950, 1330)

def v_kisi(k, t, t0, isim, harf, meta, mesaj):
    a = yum((t - t0 - 0.15) / 0.3); dy = 26 * (1 - asma((t - t0 - 0.15) / 0.5)); kutu(k, 90, 780 + dy, 990, 1250 + dy, 44, BEYAZ, a)
    daire(k, 196, 890 + dy, 70, PEMBE, a, harf)
    koy(k, Y(isim, 66, serif=True)[0], 296, 824 + dy, a); koy(k, Y(meta, 32, SOLUK, agirlik=500)[0], 298, 916 + dy, a)
    e = Y("Doğrulanmış anne", 28, KAHVE, agirlik=700); hap(k, 298 + e[1] / 2 + 22, 990 + dy, (e[1] / 2 + 22) * asma((t - t0 - 0.5) / 0.45), 26, (214, 238, 230), yum((t - t0 - 0.5) / 0.3)); koy(k, e[0], 320, 990 + dy - 0.72 * 28, yum((t - t0 - 0.6) / 0.3))
    if 0.7 < t - t0 < 1.3:
        for j in range(3): daire(k, 160 + 34 * j, 1110 + dy - 8 * abs(math.sin((t * 6) + j)), 10, SOLUK, a)
    balon(k, mesaj, 130, 1080 + dy + 14 * (1 - asma((t - t0 - 1.3) / 0.45)), False, (214, 238, 230), yum((t - t0 - 1.3) / 0.3), en=700, boyut=40)

def v_dugme(k, t, t0, metin, cipler):
    a = yum((t - t0 - 0.15) / 0.3); kutu(k, 90, 790, 990, 1330, 44, BEYAZ, a)
    x = 130
    for j, c in enumerate(cipler):
        e = Y(c, 34, KAHVE, agirlik=600); aa = yum((t - t0 - 0.4 - 0.25 * j) / 0.3); hap(k, x + e[1] / 2 + 26, 880, (e[1] / 2 + 26) * asma((t - t0 - 0.4 - 0.25 * j) / 0.45), 38, PUDRA, aa); koy(k, e[0], x + 26, 880 - 0.72 * 34, aa); x += e[1] + 72
    ta = t0 + 1.7; d = yum((t - ta - 0.1) / 0.35); bas_ = math.sin(math.pi * min(max((t - ta + 0.15) / 0.3, 0), 1)); o = asma((t - t0 - 0.9) / 0.5) * (1 - 0.05 * bas_); cy = 1150
    renk = tuple(int(KAHVE[i] + (PEMBE[i] - KAHVE[i]) * d) for i in range(3)); hap(k, 540, cy, 400 * o, 80 * o, renk, yum((t - t0 - 0.9) / 0.3))
    m1 = Y(metin, 54, ACIK, agirlik=700); m2 = Y("Talebin alındı", 54, KAHVE, agirlik=700)
    koy(k, m1[0], 540 - m1[1] / 2, cy - 39, yum((t - t0 - 0.9) / 0.3) * (1 - d)); koy(k, m2[0], 540 - m2[1] / 2 + 28, cy - 39, d); tik(k, 540 - m2[1] / 2 - 34, cy, 36, KAHVE, d, yum((t - ta - 0.2) / 0.3))
    r = (t - ta) / 0.6
    if 0 < r < 1: rr = 40 + 200 * r; p = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(p).ellipse((760 - rr, cy - rr, 760 + rr, cy + rr), outline=BEYAZ + (int(230 * (1 - r)),), width=8); k.alpha_composite(p)

def v_grup(k, t, t0):
    a = yum((t - t0 - 0.15) / 0.3); kutu(k, 90, 780, 990, 1380, 44, BEYAZ, a)
    koy(k, Y("Beşiktaş · 0–6 yaş", 46, serif=True)[0], 130, 810, a)
    x = 130
    for j, c in enumerate(["Uyku", "Kreş", "Oyun", "Bakıcı"]):
        e = Y(c, 32, KAHVE, agirlik=600); aa = yum((t - t0 - 0.4 - 0.2 * j) / 0.3); hap(k, x + e[1] / 2 + 24, 912, (e[1] / 2 + 24) * asma((t - t0 - 0.4 - 0.2 * j) / 0.45), 34, (214, 238, 230) if j % 2 else PUDRA, aa); koy(k, e[0], x + 24, 912 - 0.72 * 32, aa); x += e[1] + 66
    balon(k, "Yakında iyi bir çocuk doktoru?", 950, 990, True, PEMBE, yum((t - t0 - 1.0) / 0.3), boyut=36)
    daire(k, 162, 1180, 32, (214, 238, 230), yum((t - t0 - 1.6) / 0.3), "Z")
    balon(k, "Bizimkini yazayım, iki sokak öte.", 214, 1136, False, (243, 236, 230), yum((t - t0 - 1.6) / 0.3), ad="Zeynep", boyut=36)

def vurus(t, ad, i):
    V = SOR[ad]; bg = V["renk"][i]; k = Image.new("RGBA", (W, H), bg + (255,))
    koy(k, LOGO_P if bg == PEMBE else P.LOGO_UST, 90, 215, yum(t / 0.4)); e = Y(V["etiket"], 30, KAHVE, agirlik=700, aralik=7); koy(k, e[0], W - 90 - e[1], 243, yum((t - 0.15) / 0.4))
    t0 = VURUS[i][0] if i else -0.25
    bas(k, t, V["b"][i], t0, 150 if i < 2 else 116)
    if i == 2:
        y_, _ = sigdir(V["b"][2][-1], 116); yy = 380 + 116 * 1.08 * 2 + 10; u = yum((t - t0 - 0.9) / 0.5)
        if u > 0: cizgi(k, [(88, yy), (88 + (y_[1] - 12) * u, yy)], KAHVE if V["renk"][2] != KAHVE else PEMBE, 10)
        e = Y("Yakında · annea.app", 46, ACIK, agirlik=700); aa = yum((t - t0 - 1.4) / 0.35); hap(k, 84 + e[1] / 2 + 40, 960, (e[1] / 2 + 40) * asma((t - t0 - 1.4) / 0.5), 62, KAHVE, aa); koy(k, e[0], 124, 960 - 0.72 * 46, aa)
        ik = IKON["a" if bg == PEMBE else "p"]; o = asma((t - t0 - 0.7) / 0.6)
        if o > 0.02:
            im = ik.resize((max(int(ik.width * o), 1), max(int(ik.height * o), 1)), Image.LANCZOS); koy(k, im, 540 - im.width / 2, 1300 - im.height / 2 + 6 * math.sin(t * 2.2), yum((t - t0 - 0.7) / 0.3))
        return k
    v = V["v1"] if i == 0 else V["v2"]; t0 = max(t0, 0)
    {"arama": lambda: v_arama(k, t, t0, v[1], v[2]), "robot": lambda: v_robot(k, t, t0, v[1], v[2]), "ilan": lambda: v_ilan(k, t, t0), "cagri": lambda: v_cagri(k, t, t0),
     "akis": lambda: v_akis(k, t, t0), "kisi": lambda: v_kisi(k, t, t0, *v[1:]), "dugme": lambda: v_dugme(k, t, t0, v[1], v[2]), "grup": lambda: v_grup(k, t, t0),
     "brosur": lambda: v_brosur(k, t, t0), "kargo": lambda: v_kargo(k, t, t0), "bank": lambda: v_bank(k, t, t0), "etkinlik": lambda: v_etkinlik(k, t, t0),
     "konular": lambda: v_konular(k, t, t0), "listex": lambda: v_listex(k, t, t0, v[1], v[2]), "randevu": lambda: v_randevu(k, t, t0), "goruntulu": lambda: v_goruntulu(k, t, t0)}[v[0]]()
    return k

def s_sor(t, ad):
    for i in (1, 2):
        s0 = VURUS[i][0]
        if s0 <= t < s0 + GECIS:                                   # alttan yukarı renk silmesi, kenarında ince çizgi
            u = yum((t - s0) / GECIS); A = vurus(t, ad, i - 1); B = vurus(t, ad, i); yb = int(H * (1 - u))
            m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).rectangle((0, yb, W, H), fill=255); A.paste(B, (0, 0), m)
            if 0 < yb < H: ImageDraw.Draw(A).rectangle((0, yb - 6, W, yb + 6), fill=KAHVE + (255,))
            return A
    i = 0 if t < VURUS[1][0] else (1 if t < VURUS[2][0] else 2)
    return vurus(t, ad, i)

SOR.update({
    "sbahar": dict(etiket="BAKICI", renk=(KREM, PEMBE, MINT), b=(["Bakıcıyı", "ilandan bulma."], ["Bahar'a", "sor."], ["Komşunun bakıcısı,", "senin de bakıcın."]),
                   v1=("ilan",), v2=("kisi", "Bahar", "B", "Karşı apartman · iki çocuk annesi", "Bizim bakıcımız cumartesi boş, numarasını atıyorum.")),
    "stuba": dict(etiket="TEMİZLİK", renk=(KREM, MINT, PEMBE), b=(["Temizlikçiyi", "tesadüfe bırakma."], ["Tuba'ya", "sor."], ["Ya da tek düğme:", "Temizlikçi talep et."]),
                  v1=("cagri",), v2=("kisi", "Tuba", "T", "Aynı site · kızı 5 yaşında", "Bizimki salıları geliyor, sana da yönlendireyim.")),
    "sfulya": dict(etiket="SOR", renk=(KREM, PUDRA, MINT), b=(["Foruma", "sorma."], ["Fulya'ya", "sor."], ["Eski cevap değil,", "bugünkü komşu."]),
                   v1=("arama", "Hangi kreşin bahçesi var?", [("Konu kilitlendi", "forum · 2013"), ("Cevap: Bilmiyorum, ben de arıyorum", "forum"), ("Bu konu taşındı", "forum · arşiv")]),
                   v2=("kisi", "Fulya", "F", "Aynı sokak · oğlu 2 yaşında", "Bizimkinin kocaman bahçesi var, yarın birlikte bakalım.")),
    "skubra": dict(etiket="KREŞ", renk=(KREM, MINT, PEMBE), b=(["Kreşi", "broşürden seçme."], ["Kübra'ya", "sor."], ["Kreşi en iyi", "çocuğu giden bilir."]),
                   v1=("brosur",), v2=("kisi", "Kübra", "K", "Bir sokak öte · oğlu o kreşte", "Oğlum iki yıldır orada. Gel, birlikte gezelim.")),
    "skomsu": dict(etiket="TAKAS", renk=(KREM, PEMBE, MINT), b=(["Kargoya", "verme."], ["Komşuna", "ver."], ["Küçülen tulum,", "bir sokak ötede."]),
                   v1=("kargo",), v2=("kisi", "Selin", "S", "Bir sokak öte · kızı 8 aylık", "Tulum çok yakıştı, teşekkürler! Sırada bizim patikler var.")),
    "spelin": dict(etiket="BULUŞ", renk=(KREM, MINT, PUDRA), b=(["Parkta yalnız", "oturma."], ["Pelin'le", "buluş."], ["Cumartesi 10.30,", "mahalle parkı."]),
                   v1=("bank",), v2=("etkinlik",)),
})

def v_brosur(k, t, t0):
    a = yum((t - t0 - 0.1) / 0.3); dy = 20 * (1 - asma((t - t0 - 0.1) / 0.5)); kutu(k, 170, 790 + dy, 910, 1330 + dy, 26, BEYAZ, a)
    kutu(k, 170, 790 + dy, 910, 980 + dy, 26, (214, 238, 230), a, golge=False)
    koy(k, Y("Kreş broşürü", 52, serif=True)[0], 214, 850 + dy, a)
    for j, m in enumerate(["En iyi eğitim", "Sınırlı kontenjan", "Hemen kayıt ol", "Erken kayıt indirimi"]):
        aa = yum((t - t0 - 0.5 - 0.25 * j) / 0.3); daire(k, 230, 1040 + 70 * j + dy, 10, PEMBE, aa); koy(k, Y(m, 38, KAHVE, agirlik=600)[0], 256, 1016 + 70 * j + dy, aa)
    carpi(k, t, t0 + 2.35, 200, 840, 880, 1300)

def v_kargo(k, t, t0):
    a = yum((t - t0 - 0.1) / 0.3); o = asma((t - t0 - 0.1) / 0.5); cx, cy = 540, 1040
    p = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(p); w, h = 300 * o, 230 * o
    if a > 0:
        d.polygon([(cx - w, cy - h * 0.4), (cx, cy - h), (cx + w, cy - h * 0.4), (cx, cy + h * 0.2)], fill=(214, 168, 120, int(255 * a)))
        d.polygon([(cx - w, cy - h * 0.4), (cx, cy + h * 0.2), (cx, cy + h), (cx - w, cy + h * 0.4)], fill=(190, 144, 98, int(255 * a)))
        d.polygon([(cx + w, cy - h * 0.4), (cx, cy + h * 0.2), (cx, cy + h), (cx + w, cy + h * 0.4)], fill=(170, 126, 84, int(255 * a)))
        d.line([(cx - w * 0.5, cy - h * 0.7), (cx + w * 0.5, cy - h * 0.1)], fill=(240, 220, 190, int(255 * a)), width=int(26 * o)); k.alpha_composite(p)
    for j, m in enumerate(["Kargo ücreti", "Paketle, bant bul", "3 gün yolda"]):
        aa = yum((t - t0 - 0.7 - 0.3 * j) / 0.3); e = Y(m, 34, KAHVE, agirlik=600); x = [150, 620, 380][j]; yy = [820, 860, 1300][j]
        hap(k, x + e[1] / 2 + 24, yy, (e[1] / 2 + 24) * asma((t - t0 - 0.7 - 0.3 * j) / 0.45), 36, BEYAZ, aa); koy(k, e[0], x + 24, yy - 0.72 * 34, aa)
    carpi(k, t, t0 + 2.35, 190, 820, 890, 1320)

def v_bank(k, t, t0):
    a = yum((t - t0 - 0.1) / 0.4)
    p = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(p); A = int(255 * a)
    d.ellipse((620, 760, 920, 1040), fill=MINT + (A,)); d.rectangle((755, 1000, 785, 1250), fill=KAHVE + (A,))
    for j in range(3): d.rounded_rectangle((170, 1080 + 36 * j, 640, 1104 + 36 * j), radius=10, fill=(190, 144, 98, A))
    d.rectangle((200, 1180, 222, 1290), fill=KAHVE + (A,)); d.rectangle((590, 1180, 612, 1290), fill=KAHVE + (A,)); d.rectangle((150, 1288, 930, 1300), fill=(214, 190, 180, A))
    k.alpha_composite(p)
    aa = yum((t - t0 - 0.9) / 0.4); kutu(k, 392, 1132, 440, 1180, 10, BEYAZ, aa, golge=False); kutu(k, 396, 1132, 436, 1144, 4, KAHVE, aa, golge=False)
    gel(k, Y("Kahve soğudu, sohbet yok.", 40, KAHVE, agirlik=600), 150, 1340, t, t0 + 1.3)

def v_etkinlik(k, t, t0):
    a = yum((t - t0 - 0.15) / 0.3); dy = 26 * (1 - asma((t - t0 - 0.15) / 0.5)); kutu(k, 90, 780 + dy, 990, 1360 + dy, 44, BEYAZ, a)
    e = Y("CMT 10.30", 34, KAHVE, agirlik=700, aralik=2); hap(k, 130 + e[1] / 2 + 24, 842 + dy, e[1] / 2 + 24, 32, PEMBE, a); koy(k, e[0], 154, 842 + dy - 0.72 * 34, a)
    koy(k, Y("Parkta kahve & oyun", 62, serif=True)[0], 128, 896 + dy, a); koy(k, Y("Düzenleyen: Pelin · mahalle parkı", 34, SOLUK, agirlik=500)[0], 132, 984 + dy, a)
    ta = t0 + 1.7; d = yum((t - ta - 0.1) / 0.35)
    for j, r_ in enumerate([PEMBE, (214, 238, 230), KAHVE, PUDRA, MINT, PEMBE]):
        daire(k, 160 + 52 * j, 1100 + dy, 36, BEYAZ, a); daire(k, 160 + 52 * j, 1100 + dy, 31, r_, a)
    yn = asma((t - ta - 0.1) / 0.5)
    if yn > 0: daire(k, 160 + 52 * 6, 1100 + dy, 36 * yn, BEYAZ, a); daire(k, 160 + 52 * 6, 1100 + dy, 31 * yn, PEMBE, a, "S" if yn > 0.6 else None)
    c1 = Y("6 anne katılıyor", 34, KAHVE, agirlik=600); c2 = Y("7 anne katılıyor", 34, KAHVE, agirlik=600); koy(k, c1[0], 580, 1076 + dy, a * (1 - d)); koy(k, c2[0], 580, 1076 + dy, d)
    bas_ = math.sin(math.pi * min(max((t - ta + 0.15) / 0.3, 0), 1)); o = asma((t - t0 - 0.9) / 0.5) * (1 - 0.05 * bas_); cy = 1250 + dy
    renk = tuple(int(KAHVE[q] + (PEMBE[q] - KAHVE[q]) * d) for q in range(3)); hap(k, 540, cy, 400 * o, 66 * o, renk, yum((t - t0 - 0.9) / 0.3))
    m1 = Y("Katılıyorum", 50, ACIK, agirlik=700); m2 = Y("Katılıyorsun", 50, KAHVE, agirlik=700)
    koy(k, m1[0], 540 - m1[1] / 2, cy - 36, yum((t - t0 - 0.9) / 0.3) * (1 - d)); koy(k, m2[0], 540 - m2[1] / 2 + 26, cy - 36, d); tik(k, 540 - m2[1] / 2 - 34, cy, 34, KAHVE, d, yum((t - ta - 0.2) / 0.3))

SOR.update({
    "sped1": dict(etiket="PEDAGOG", renk=(KREM, MINT, PEMBE), b=(["Çocuk uyudu,", "soruların uyumadı mı?"], ["Pedagogla", "online konuş."], ["Çocuk uyuyunca,", "pedagog bir tık ötede."]),
                  v1=("konular",), v2=("randevu",)),
    "sped2": dict(etiket="PEDAGOG", renk=(KREM, PEMBE, MINT), b=(["Evden çıkmadan,", "trafiğe girmeden."], ["Pedagog", "ekranında."], ["Uzmana danışmak", "bu kadar kolay."]),
                  v1=("listex", "Eskiden", [("Randevu", "haftalar sonra"), ("Yol", "trafik, otopark"), ("Çocuk", "kime bırakılacak?")]), v2=("goruntulu",)),
    "sped3": dict(etiket="PEDAGOG", renk=(KREM, PUDRA, MINT), b=(["İki yaş inadı?", "Kardeş kıskançlığı?"], ["Pedagoga", "danış."], ["0–6 yaş,", "her soruna bir uzman."]),
                  v1=("konular",), v2=("randevu",)),
    "sped4": dict(etiket="PEDAGOG", renk=(KREM, MINT, PEMBE), b=(["Deneyimi", "komşuna sor."], ["Uzmanlığı", "pedagoga sor."], ["Annea'da ikisi de", "bir tık ötede."]),
                  v1=("kisi", "Elif", "E", "Bir sokak öte · kızı 3 yaşında", "Bizde de oldu, ne işe yaradı anlatayım."), v2=("goruntulu",)),
})
KONU = ["Uyku düzeni", "İki yaş inadı", "Kardeş kıskançlığı", "Ekran süresi", "Tuvalet eğitimi", "Okula uyum", "Öfke anları", "Yemek seçme"]

def v_konular(k, t, t0):
    x, y = 90, 800
    for j, c in enumerate(KONU):
        e = Y(c, 40, KAHVE, agirlik=600); w_ = e[1] + 60
        if x + w_ > 990: x = 90; y += 112
        tt = t0 + 0.3 + 0.22 * j; aa = yum((t - tt) / 0.3); o = asma((t - tt) / 0.45)
        renk = [BEYAZ, PUDRA, (214, 238, 230)][j % 3]; cy = y + 40 + 4 * math.sin(t * 2 + j)
        hap(k, x + w_ / 2, cy, w_ / 2 * o, 42 * o, renk, aa); koy(k, e[0], x + 30, cy - 0.72 * 40, aa); x += w_ + 20

def v_listex(k, t, t0, bas_, satir):
    a = yum((t - t0 - 0.1) / 0.3); kutu(k, 90, 780, 990, 1250, 40, BEYAZ, a)
    koy(k, Y(bas_, 34, SOLUK, agirlik=700)[0], 130, 806, a)
    for j, (b1, b2) in enumerate(satir):
        tt = t0 + 0.5 + 0.35 * j; y = 880 + 120 * j; aa = yum((t - tt) / 0.3)
        daire(k, 152, y + 40, 26, (250, 228, 226), aa); cizgi(k, [(141, y + 29), (163, y + 51)], (226, 92, 98), 6, aa); cizgi(k, [(163, y + 29), (141, y + 51)], (226, 92, 98), 6, aa)
        koy(k, Y(b1, 40, KAHVE, agirlik=700)[0], 200, y + 6, aa); koy(k, Y(b2, 32, SOLUK, agirlik=500)[0], 202, y + 58, aa)
    carpi(k, t, t0 + 2.35, 140, 840, 940, 1220)

def v_randevu(k, t, t0):
    a = yum((t - t0 - 0.15) / 0.3); dy = 26 * (1 - asma((t - t0 - 0.15) / 0.5)); kutu(k, 90, 780 + dy, 990, 1380 + dy, 44, BEYAZ, a)
    daire(k, 186, 876 + dy, 56, MINT, a, "P")
    koy(k, Y("Pedagog", 56, serif=True)[0], 266, 826 + dy, a); koy(k, Y("Çocuk gelişimi · online · 30 dk", 32, SOLUK, agirlik=500)[0], 268, 900 + dy, a)
    x = 130; sec = yum((t - t0 - 1.0) / 0.3)
    for j, c in enumerate(["Salı 20.30", "Çar 21.00", "Per 20.00"]):
        e = Y(c, 36, KAHVE, agirlik=700); w_ = e[1] + 52; aa = yum((t - t0 - 0.45 - 0.18 * j) / 0.3)
        renk = tuple(int(PUDRA[q] + (PEMBE[q] - PUDRA[q]) * (sec if j == 0 else 0)) for q in range(3))
        hap(k, x + w_ / 2, 1030 + dy, w_ / 2 * asma((t - t0 - 0.45 - 0.18 * j) / 0.45), 44, renk, aa); koy(k, e[0], x + 26, 1030 + dy - 0.72 * 36, aa); x += w_ + 22
    ta = t0 + 1.75; d = yum((t - ta - 0.1) / 0.35); bas_ = math.sin(math.pi * min(max((t - ta + 0.15) / 0.3, 0), 1)); o = asma((t - t0 - 1.2) / 0.5) * (1 - 0.05 * bas_); cy = 1250 + dy
    renk = tuple(int(KAHVE[q] + (PEMBE[q] - KAHVE[q]) * d) for q in range(3)); hap(k, 540, cy, 400 * o, 70 * o, renk, yum((t - t0 - 1.2) / 0.3))
    m1 = Y("Randevu al", 52, ACIK, agirlik=700); m2 = Y("Randevun hazır", 52, KAHVE, agirlik=700)
    koy(k, m1[0], 540 - m1[1] / 2, cy - 37, yum((t - t0 - 1.2) / 0.3) * (1 - d)); koy(k, m2[0], 540 - m2[1] / 2 + 28, cy - 37, d); tik(k, 540 - m2[1] / 2 - 34, cy, 34, KAHVE, d, yum((t - ta - 0.2) / 0.3))

def v_goruntulu(k, t, t0):
    a = yum((t - t0 - 0.15) / 0.3); dy = 26 * (1 - asma((t - t0 - 0.15) / 0.5)); kutu(k, 140, 780 + dy, 940, 1390 + dy, 48, KAHVE, a)
    bag = yum((t - t0 - 0.9) / 0.4); nab = 1 + 0.05 * math.sin(t * 5) * (1 - bag)
    daire(k, 540, 1040 + dy, 120 * nab, MINT, a, "P", KAHVE)
    e = Y("Bağlanıyor…", 34, ACIK, agirlik=600); koy(k, e[0], 540 - e[1] / 2, 1190 + dy, a * (1 - bag))
    e = Y("Pedagog · görüşmede", 34, ACIK, agirlik=600); koy(k, e[0], 540 - e[1] / 2, 1190 + dy, bag)
    if bag > 0: daire(k, 540 - e[1] / 2 - 22, 1214 + dy, 9, (140, 220, 170), bag)
    kutu(k, 760, 810 + dy, 910, 990 + dy, 22, PEMBE, a, golge=False); koy(k, Y("Sen", 28, KAHVE, agirlik=700)[0], 790, 948 + dy, a)
    for j, r_ in enumerate([ACIK, ACIK, (226, 92, 98)]):
        daire(k, 440 + 100 * j, 1310 + dy, 34, r_, a)
    balon(k, "Merhaba! Bugün neyi konuşalım?", 190, 1430 + dy + 14 * (1 - asma((t - t0 - 1.5) / 0.45)), False, BEYAZ, yum((t - t0 - 1.5) / 0.3), ad="Pedagog", boyut=36)

def kapak_sor(ad):
    """Kapak (1080x1920): üst krem kanca, alt renkli cevap. Önemli her şey 4:5 kırpımın (y 285–1635) içinde."""
    V = SOR[ad]; ust_r, alt_r = V["renk"][0], V["renk"][1]; k = Image.new("RGBA", (W, H), ust_r + (255,))
    ImageDraw.Draw(k).rectangle((0, 960, W, H), fill=alt_r + (255,)); cizgi(k, [(0, 960), (W, 960)], KAHVE, 10)
    koy(k, P.LOGO_UST, 90, 330); e = Y(V["etiket"], 30, KAHVE, agirlik=700, aralik=7); koy(k, e[0], W - 90 - e[1], 358)
    y = 500
    for m in V["b"][0]:
        y_, bb = sigdir(m, 124); koy(k, y_[0], 84, y); y += bb * 1.06
    y = 1010
    for m in V["b"][1]:
        y_, bb = sigdir(m, 124); koy(k, y_[0], 84, y); y += bb * 1.06
    v = V["v2"]
    if v[0] == "dugme":
        e = Y(v[1], 56, ACIK, agirlik=700); hap(k, 540, 1420, e[1] / 2 + 70, 84, KAHVE); koy(k, e[0], 540 - e[1] / 2, 1420 - 0.72 * 56)
    elif v[0] == "kisi":
        kutu(k, 84, 1330, 996, 1530, 40, BEYAZ, golge=False); daire(k, 180, 1430, 62, PEMBE, 1.0, v[2])
        koy(k, Y(v[1], 54, serif=True)[0], 270, 1370); koy(k, Y(v[3], 30, SOLUK, agirlik=500)[0], 272, 1448)
    else:
        ik = IKON["a" if alt_r == PEMBE else "p"]; im = ik.resize((220, 220 * ik.height // ik.width), Image.LANCZOS); koy(k, im, 540 - im.width / 2, 1330)
    return k.convert("RGB")

SAHNE = {"ptalep": s_talep, "ptemizlik": s_talep, "p06": s_06, "ppov": s_pov, "pfark": s_fark, "pilk3": s_ilk3, "pguven": s_guven, "ptakas": s_takas, "pbulus": s_bulus, "sinternet": s_sor, "srobot": s_sor, "silan": s_sor, "stemiz": s_sor, "sgrup": s_sor, "sbahar": s_sor, "stuba": s_sor, "sfulya": s_sor, "skubra": s_sor, "skomsu": s_sor, "spelin": s_sor, "sped1": s_sor, "sped2": s_sor, "sped3": s_sor, "sped4": s_sor}

def kare(ad, t):
    g = G0[ad]; P.G0 = g
    if t < g: return SAHNE[ad](t, ad).convert("RGB")
    if t < g + 0.3: return Image.blend(SAHNE[ad](t, ad).convert("RGB"), P.kapanis(t).convert("RGB"), yum((t - g) / 0.3))
    return P.kapanis(t).convert("RGB")

if __name__ == "__main__":
    adlar = [a for a in sys.argv[1:] if a in SAHNE] or list(SAHNE); S = "/tmp/claude-0/s/699535789069/scratchpad"
    if "--kare" in sys.argv:
        T = [float(x) for x in sys.argv[sys.argv.index("--kare") + 1].split(",")]
        for ad in adlar:
            s = Image.new("RGB", (360 * len(T), 640))
            for i, t in enumerate(T): s.paste(kare(ad, t).resize((360, 640), Image.LANCZOS), (360 * i, 0))
            s.save(f"{S}/pudra_{ad}.jpg", quality=90)
        sys.exit()
    import reels2 as R
    for ad in adlar:
        ses_yol, lufs, tepe = R.ses_kur(ad); sure = R.plan(ad)["sure"]; print(ad, "ses:", lufs, "LUFS", round(sure, 2), "sn", flush=True)
        cikti = f"{KOK}/cikti/reels/" + (f"annea_sor_{ad[1:]}.mp4" if ad in SOR else f"annea_pudra_{ad[1:]}.mp4")
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", ses_yol, "-map", "0:v", "-map", "1:a",
                              "-c:v", "libx264", "-profile:v", "high", "-pix_fmt", "yuv420p", "-crf", "16", "-preset", "medium", "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", cikti], stdin=subprocess.PIPE)
        for n in range(round(sure * FPS)): p.stdin.write(kare(ad, n / FPS).tobytes())
        p.stdin.close(); p.wait(); kare(ad, G0[ad] - 0.6).save(cikti.replace(".mp4", ".jpg"), quality=92)
