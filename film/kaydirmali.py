"""Kaydırmalı gönderi (1080x1350, 4:5): “Doğumdan sonra en çok neyi özledin?” — yedi kare PNG ve bir kontrol görseli.
Görünüm “Sizde nasıl?” serisiyle aynı: krem zemin, kahverengi yazı, tek vurgu pembe; son karede resmî logo.
Kullanım: python3 film/kaydirmali.py   → cikti/post/ozledigin-0N.png"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sizde_nasil import KOK, KREM, KAHVE, PEMBE, GRI, BEYAZ, SERIF, OUTFIT, ETIKET, font, satirla, logo

W, H, S = 1080, 1350, 2
CIKTI = f"{KOK}/cikti/post"; EN = 860
KARELER = [("kapak", "Doğumdan sonra en çok neyi özledin?", None),
           ("madde", "Sıcak bi kahve içmeyi.", "fincan"),
           ("madde", "Beş dakika kesintisiz duş almayı.", "dus"),
           ("madde", "Bir cümleyi sonuna kadar bitirmeyi.", "balon"),
           ("madde", "Biriyle oturup dertleşmeyi.", "iki_fincan"),
           ("soz", "Hiçbiri lüks değil. Sadece yanında biri lazım.", None),
           ("son", "Sizde ne vardı? Yoruma yazın.", None)]

def _k(*v): return tuple(x * S for x in v)

def fincan(d, cx, cy, b=1.0, buhar=True):
    r = 120 * b
    d.ellipse(_k(cx - r * 1.5, cy + r * 0.55, cx + r * 1.5, cy + r * 0.95), fill=BEYAZ, outline=KAHVE, width=6 * S)             # tabak
    d.arc(_k(cx + r * 0.7, cy - r * 0.35, cx + r * 1.45, cy + r * 0.4), 270, 90, fill=KAHVE, width=int(14 * b) * S)               # kulp
    d.pieslice(_k(cx - r, cy - r * 1.1, cx + r, cy + r * 0.9), 0, 180, fill=PEMBE, outline=KAHVE, width=6 * S)                    # gövde
    d.ellipse(_k(cx - r, cy - r * 0.32, cx + r, cy + r * 0.12), fill=KAHVE)                                                       # kahve yüzeyi
    if buhar:
        for k in (-1, 0, 1):
            x = cx + k * r * 0.45; P = [(x + 14 * b * np.sin(q * 3.0 + k), cy - r * 0.55 - q * r * 0.9) for q in np.linspace(0, 1, 24)]
            d.line([_k(*p) for p in P], fill=KAHVE, width=int(7 * b) * S, joint="curve")

def dus(d, cx, cy):
    d.line(_k(cx - 170, cy + 170, cx - 170, cy - 150), fill=KAHVE, width=14 * S)
    d.arc(_k(cx - 170, cy - 230, cx + 10, cy - 70), 180, 300, fill=KAHVE, width=14 * S)
    d.pieslice(_k(cx - 110, cy - 190, cx + 130, cy + 10), 180, 360, fill=PEMBE, outline=KAHVE, width=6 * S)
    for i, x in enumerate(range(-70, 100, 40)):
        for j in range(3):
            y = cy - 50 + 62 * j + (18 if i % 2 else 0)
            d.rounded_rectangle(_k(cx + x - 5, y, cx + x + 5, y + 32), 5 * S, fill=KAHVE)

def balon(d, cx, cy):
    d.rounded_rectangle(_k(cx - 220, cy - 130, cx + 220, cy + 90), 70 * S, fill=PEMBE, outline=KAHVE, width=6 * S)
    d.polygon(_k(cx - 120, cy + 84, cx - 150, cy + 160, cx - 50, cy + 86), fill=PEMBE, outline=KAHVE, width=6 * S)
    d.rectangle(_k(cx - 116, cy + 70, cx - 54, cy + 86), fill=PEMBE)
    for k in (-1, 0, 1): d.ellipse(_k(cx + k * 90 - 20, cy - 40, cx + k * 90 + 20, cy), fill=KAHVE)

def iki_fincan(d, cx, cy):
    fincan(d, cx - 170, cy, 0.8); fincan(d, cx + 170, cy, 0.8)

CIZIM = {"fincan": lambda d, x, y: fincan(d, x, y), "dus": dus, "balon": balon, "iki_fincan": iki_fincan}

def blok(d, metin, boyut, ust_y=None, merkez_y=None, yol=SERIF, vurgu=None):
    """Ortalı yazı bloğu çizer; (yükseklik, en geniş satır) döner. S ölçeğinde çizilir."""
    f = font(yol, boyut * S, 500); P = satirla(metin, f, EN * S); sy, pa = boyut * 1.22, boyut * 0.6
    h = sum(len(p) for p in P) * sy + (len(P) - 1) * pa; y = ust_y if ust_y is not None else merkez_y - h / 2; enb = 0
    for p in P:
        for s in p:
            g = f.getlength(s) / S; enb = max(enb, g)
            d.text(_k(W / 2, y + sy / 2), s, font=f, fill=KAHVE, anchor="mm")
            if vurgu and vurgu in s:
                x0 = W / 2 - g / 2 + f.getlength(s[:s.index(vurgu)]) / S; x1 = x0 + f.getlength(vurgu) / S
                d.rounded_rectangle(_k(x0, y + sy * 0.93, x1, y + sy * 0.93 + 10), 5 * S, fill=PEMBE)
            y += sy
        y += pa
    return h, enb

def etiket(d, y, yazi=ETIKET):
    f = font(OUTFIT, 38 * S, 600); g = f.getlength(yazi) / S
    d.rounded_rectangle(_k(W / 2 - g / 2 - 32, y, W / 2 + g / 2 + 32, y + 72), 36 * S, fill=PEMBE)
    d.text(_k(W / 2, y + 34), yazi, font=f, fill=KAHVE, anchor="mm")

def kare(i, tur, metin, cizim):
    b = Image.new("RGB", (W * S, H * S), KREM); d = ImageDraw.Draw(b); en = 0
    if tur != "son": etiket(d, 110)
    if tur == "kapak":
        _, en = blok(d, metin, 92, merkez_y=620)
        fincan(d, W / 2, 1010, 0.62, buhar=False)
        d.text(_k(W / 2, 1210), "kaydır  →", font=font(OUTFIT, 40 * S, 500), fill=KAHVE, anchor="mm")
    elif tur == "madde":
        d.text(_k(W / 2, 285), f"{i}", font=font(SERIF, 96 * S), fill=PEMBE, anchor="mm")
        CIZIM[cizim](d, W / 2, 600)
        _, en = blok(d, metin, 92, merkez_y=1010)
    elif tur == "soz":
        _, en = blok(d, metin, 100, merkez_y=690, vurgu="biri lazım")
    else:
        h, en = blok(d, metin, 84, ust_y=250, yol=OUTFIT, vurgu="Yoruma yazın")
        d.line(_k(W / 2 - 90, 590, W / 2 + 90, 590), fill=GRI, width=4 * S)
        d.text(_k(W / 2, 960), "Annelik, birlikte daha kolay.", font=font(SERIF, 62 * S), fill=KAHVE, anchor="mm")
        d.text(_k(W / 2, 1060), "Yakında  ·  annea.app", font=font(OUTFIT, 42 * S, 500), fill=KAHVE, anchor="mm")
    im = b.resize((W, H), Image.LANCZOS)
    if tur == "son":
        lg = logo(140); im.paste(lg, ((W - lg.width) // 2, 720), lg)
    return im, en

if __name__ == "__main__":
    os.makedirs(CIKTI, exist_ok=True); hepsi = []
    for i, (tur, metin, cizim) in enumerate(KARELER):
        im, en = kare(i, tur, metin, cizim); im.save(f"{CIKTI}/ozledigin-{i + 1:02d}.png"); hepsi.append(im)
        print(i + 1, tur, "en geniş satır:", round(en), "| sınır", EN); assert en <= EN
    Image.fromarray(np.vstack([np.hstack([np.asarray(k.resize((432, 540), Image.LANCZOS)) for k in hepsi[:4]]),
                               np.hstack([np.asarray(k.resize((432, 540), Image.LANCZOS)) for k in hepsi[4:]] + [np.full((540, 432, 3), 255, np.uint8)])])).save(f"{CIKTI}/ozledigin-kontrol.png")
