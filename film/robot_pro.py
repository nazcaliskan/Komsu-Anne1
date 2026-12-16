"""“Robota sorma. Reyhan'a sor.” reels'inin profesyonel sürümü (1080x1920, 60 fps, 14,33 sn).
Krem zemin üstünde renkli paneller; resmî logo kendi renkleriyle (mercan + adaçayı), yalnızca ölçeklenir.
Ses, mevcut annea_sor_robot.mp4'ten alınır (aynı vuruş anları: 2,35 · 3,4 · 7,0 · 10,3).
Kullanım: python3 film/robot_pro.py [--kare t1,t2,...]"""
import math, os, subprocess, sys
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sizde_nasil import font, SERIF, OUTFIT, KOK
from puset_pudra import yazi, koy, yum, asma

W, H, FPS, SURE, G0 = 1080, 1920, 60, 14.33, 10.3
KREM, MINT, PEMBE, PUDRA, KAHVE = (0xF8, 0xF2, 0xEA), (0x62, 0xAE, 0x98), (0xFD, 0x99, 0x9C), (0xFA, 0xD7, 0xD6), (0x52, 0x47, 0x40)
ACIK, SOLUK, GRI = (255, 252, 248), (140, 126, 118), (168, 160, 154)
MINT_A = (224, 241, 235)
S = "/tmp/claude-0/s/699535789069/scratchpad"

def resmi(ad, yuk):                                  # resmî PNG, yalnızca ölçek
    im = Image.open(f"{KOK}/assets/marka/png/{ad}.png").convert("RGBA")
    return im.resize((round(im.width * yuk / im.height), yuk), Image.LANCZOS)
LOGO, LOGO_B, IKON = resmi("yatay", 64), resmi("yatay", 150), resmi("ikon", 120)

_Y = {}
def Y(m, b, renk=KAHVE, serif=False, ag=400, **kw):
    k = (m, b, renk, serif, ag, tuple(kw.items()))
    if k not in _Y: _Y[k] = yazi(m, font(SERIF, b) if serif else font(OUTFIT, b, ag), renk, **kw)
    return _Y[k]

def kutu(k, x0, y0, x1, y1, r, renk, a=1.0, golge=0.0, cerceve=None):
    if a <= 0.004: return
    x0, y0, x1, y1 = map(int, (x0, y0, x1, y1)); pad = 60
    p = Image.new("RGBA", (x1 - x0 + 2 * pad, y1 - y0 + 2 * pad), (0, 0, 0, 0))
    if golge:
        g = Image.new("RGBA", p.size, (0, 0, 0, 0))
        ImageDraw.Draw(g).rounded_rectangle((pad, pad + 18, pad + x1 - x0, pad + y1 - y0 + 18), radius=r, fill=(82, 60, 50, int(70 * golge * a)))
        p.alpha_composite(g.filter(ImageFilter.GaussianBlur(22)))
    ImageDraw.Draw(p).rounded_rectangle((pad, pad, pad + x1 - x0, pad + y1 - y0), radius=r, fill=tuple(renk) + (int(255 * a),),
                                        outline=(tuple(cerceve) + (int(255 * a),)) if cerceve else None, width=3 if cerceve else 0)
    k.alpha_composite(p, (x0 - pad, y0 - pad))

def panel(k, renk, u):                                 # alttan yükselen, üst köşeleri yuvarlak panel
    if u <= 0: return
    y = 300 + (H - 300) * (1 - u)
    p = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(p).rounded_rectangle((0, y, W, H + 80), radius=64, fill=tuple(renk) + (255,))
    k.alpha_composite(p)

def ortala(k, katman, cy, a=1.0, dy=0.0):
    koy(k, katman[0], (W - katman[1]) / 2, cy - katman[2] / 2 + dy, a)

def baslik(k, t, satirlar, t0, cy=505, b=148):
    n = len(satirlar)
    for i, s in enumerate(satirlar):
        u = yum((t - t0 - 0.08 * i) / 0.45); L = Y(s, b, serif=True)
        ortala(k, L, cy + (i - (n - 1) / 2) * b * 1.02, u, 30 * (1 - u))

def daktilo(metin, u):
    n = int(len(metin) * min(max(u, 0), 1)); return metin[:n]

def noktalar(k, x, y, t, a):
    for i in range(3):
        o = 0.5 + 0.5 * math.sin(t * 9 - i * 0.9)
        kutu(k, x + i * 30 - 9, y - 9 - 6 * o, x + i * 30 + 9, y + 9 - 6 * o, 9, SOLUK, a * (0.5 + 0.5 * o))

def robot_ikon(k, x, y, a):
    kutu(k, x, y, x + 64, y + 64, 18, KAHVE, a)
    for dx in (20, 44): kutu(k, x + dx - 6, y + 26, x + dx + 6, y + 38, 6, ACIK, a)
    kutu(k, x + 29, y - 14, x + 35, y + 2, 3, KAHVE, a); kutu(k, x + 24, y - 22, x + 40, y - 8, 8, KAHVE, a)

def dugme_hap(k, metin, cy, u, renk=KAHVE, yrenk=ACIK, b=40):
    if u <= 0: return
    L = Y(metin, b, yrenk, ag=600); o = asma(u); a = yum(u * 1.6)
    hw, hh = (L[1] / 2 + 56) * (0.85 + 0.15 * o), 52 * (0.85 + 0.15 * o)
    kutu(k, W / 2 - hw, cy - hh, W / 2 + hw, cy + hh, int(hh), renk, a, golge=0.6)
    ortala(k, L, cy, a)

# ---------------------------------------------------------------- vuruşlar
SORU = "Kreş seçerken neye bakmalıyım?"
BOT = "Kreş seçerken dikkat edilmesi gereken genel maddeler şunlardır:\n1. Konum   2. Fiyat   3. Kadro\n4. Fiziki koşullar   5. Eğitim programı…"
MESAJ = "Bizim kreşin yarın açık günü var. Birlikte gidelim, sana da gösteririm."

def vurus1(k, t, cik):
    a = 1 - yum(cik); dy = -60 * yum(cik)
    baslik(k, t, ["Robota", "sorma."], 0.05)
    x0, x1, y0 = 90, 990, 760 + dy
    ua = yum((t - 0.35) / 0.4)
    kutu(k, x0, y0 + 40 * (1 - ua), x1, y0 + 580 + 40 * (1 - ua), 40, ACIK, a * ua, golge=1.0)
    if ua <= 0: return
    yy = y0 + 40 * (1 - ua)
    sol = 1 - 0.55 * yum((t - 2.35) / 0.35)           # “genel cevap” anında kart soluyor
    robot_ikon(k, x0 + 44, yy + 46, a * ua * sol); koy(k, Y("Asistan", 34, KAHVE, ag=600)[0], x0 + 128, yy + 52, a * ua * sol)
    koy(k, Y("Yapay zekâ sohbeti", 26, GRI)[0], x0 + 128, yy + 92, a * ua * sol)
    kutu(k, x0 + 40, yy + 150, x1 - 40, yy + 152, 1, (236, 228, 220), a * ua)
    # soru balonu (sağda, pembe)
    us = yum((t - 0.6) / 0.35); L = Y(SORU, 36, KAHVE, ag=500)
    if us > 0:
        bx1 = x1 - 40; bx0 = bx1 - L[1] - 56
        kutu(k, bx0, yy + 188 + 20 * (1 - us), bx1, yy + 188 + 84 + 20 * (1 - us), 30, PEMBE, a * us * sol)
        koy(k, L[0], bx0 + 28, yy + 202 + 20 * (1 - us), a * us * sol)
    # bot cevabı: daktilo, gri
    if t > 1.0:
        uy = (t - 1.0) / 0.95
        if uy < 0.06: noktalar(k, x0 + 80, yy + 340, t, a * sol)
        else:
            m = daktilo(BOT, uy); B = yazi(m, font(OUTFIT, 34, 400), SOLUK, en=740, satir=1.35)
            kutu(k, x0 + 40, yy + 300, x0 + 40 + 800, yy + 300 + max(B[2], 80) + 36, 28, (244, 239, 233), a * sol)
            koy(k, B[0], x0 + 70, yy + 318, a * sol)
    # damga
    ud = (t - 2.35) / 0.4
    if ud > 0:
        o = asma(ud); D = Y("Herkese aynı cevap.", 46, KAHVE, ag=600)
        st = Image.new("RGBA", (D[1] + 90, 118), (0, 0, 0, 0)); d = ImageDraw.Draw(st)
        d.rounded_rectangle((3, 3, st.width - 4, st.height - 4), radius=56, fill=ACIK + (255,), outline=KAHVE + (255,), width=5)
        st.alpha_composite(D[0], (45, (118 - D[2]) // 2 + 4))
        sc = 1.25 - 0.25 * o; st = st.resize((int(st.width * sc), int(st.height * sc)), Image.LANCZOS).rotate(-5, expand=True, resample=Image.BICUBIC)
        koy(k, st, W / 2 - st.width / 2, yy + 470 - st.height / 2, a * yum(ud * 2.2))

def vurus2(k, t, cik):
    a = 1 - yum(cik); dy = -60 * yum(cik)
    baslik(k, t, ["Reyhan'a", "sor."], 3.55)
    x0, x1, y0 = 90, 990, 760 + dy; ua = yum((t - 3.75) / 0.45)
    if ua <= 0: return
    yy = y0 + 50 * (1 - ua); kutu(k, x0, yy, x1, yy + 590, 40, ACIK, a * ua, golge=1.0)
    kutu(k, x0 + 44, yy + 44, x0 + 156, yy + 156, 56, PUDRA, a * ua)
    R = Y("R", 64, KAHVE, serif=True); koy(k, R[0], x0 + 100 - R[1] / 2, yy + 100 - R[2] / 2 + 4, a * ua)
    koy(k, Y("Reyhan", 50, KAHVE, serif=True)[0], x0 + 186, yy + 46, a * ua)
    koy(k, Y("Komşun · 2 sokak ötede · kızı 4 yaşında", 28, SOLUK)[0], x0 + 188, yy + 116, a * ua)
    kutu(k, x0 + 40, yy + 196, x1 - 40, yy + 198, 1, (236, 228, 220), a * ua)
    if 4.05 < t < 4.6: noktalar(k, x0 + 80, yy + 280, t, a * yum((t - 4.05) / 0.15))
    um = yum((t - 4.6) / 0.35)
    if um > 0:
        M = yazi(MESAJ, font(OUTFIT, 40, 500), KAHVE, en=700, satir=1.32)
        kutu(k, x0 + 40, yy + 240 + 24 * (1 - um), x0 + 40 + M[1] + 64, yy + 240 + M[2] + 52 + 24 * (1 - um), 32, MINT_A, a * um)
        koy(k, M[0], x0 + 72, yy + 266 + 24 * (1 - um), a * um)
    uc = (t - 5.5) / 0.4
    if uc > 0:
        C = Y("Deneyimle cevap", 30, KAHVE, ag=600); o = asma(uc)
        cx0 = x0 + 40; kutu(k, cx0, yy + 500, cx0 + (C[1] + 96) * (0.8 + 0.2 * o), yy + 556, 28, MINT_A, a * yum(uc * 2))
        kalp_ciz(k, cx0 + 36, yy + 528, 13, PEMBE, a * yum(uc * 2)); koy(k, C[0], cx0 + 64, yy + 510, a * yum(uc * 2))

def kalp_ciz(k, cx, cy, r, renk, a):
    if a <= 0: return
    P = [(cx + r * 16 * math.sin(q) ** 3 / 16, cy - r * (13 * math.cos(q) - 5 * math.cos(2 * q) - 2 * math.cos(3 * q) - math.cos(4 * q)) / 16) for q in np.linspace(0, 2 * math.pi, 60)]
    p = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(p).polygon(P, fill=tuple(renk) + (int(255 * a),)); k.alpha_composite(p)

def ev(k, cx, yer, s, renk, a):
    p = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(p); f = tuple(renk) + (int(255 * a),)
    d.rounded_rectangle((cx - s, yer - 1.1 * s, cx + s, yer), radius=int(s * 0.12), fill=f)
    d.polygon([(cx - 1.25 * s, yer - 1.05 * s), (cx, yer - 2.0 * s), (cx + 1.25 * s, yer - 1.05 * s)], fill=f)
    d.rounded_rectangle((cx - 0.28 * s, yer - 0.62 * s, cx + 0.28 * s, yer), radius=int(s * 0.1), fill=KREM + (int(255 * a),))
    k.alpha_composite(p)

def vurus3(k, t, cik):
    a = 1 - yum(cik)
    for i, s in enumerate(["Deneyen anne,", "bir sokak ötede."]):
        u = yum((t - 7.15 - 0.08 * i) / 0.45); L = Y(s, 104, serif=True)
        ortala(k, L, 470 + i * 112, a * u, 30 * (1 - u))
    L2 = Y("bir sokak ötede.", 104, serif=True); uc = yum((t - 7.7) / 0.5)
    if uc > 0: kutu(k, W / 2 - L2[1] / 2, 640, W / 2 - L2[1] / 2 + L2[1] * uc, 652, 6, PEMBE, a)
    # mini mahalle: iki ev, aralarında kesik pembe yol
    ua = yum((t - 7.9) / 0.45)
    if ua > 0:
        kutu(k, 90, 820, 990, 1200, 40, ACIK, a * ua, golge=0.8)
        yer = 1080; kutu(k, 150, yer, 930, yer + 8, 4, (236, 226, 216), a * ua)
        ev(k, 260, yer, 70, MINT, a * ua); ev(k, 820, yer, 70, PEMBE, a * ua)
        koy(k, Y("Sen", 30, SOLUK, ag=600)[0], 236, yer + 26, a * ua); koy(k, Y("Reyhan", 30, SOLUK, ag=600)[0], 774, yer + 26, a * ua)
        uy = yum((t - 8.2) / 0.8); x_s, x_e = 350, 730; n = 15
        for i in range(n):
            f = i / (n - 1)
            if f > uy: break
            x = x_s + (x_e - x_s) * f; y = yer - 100 - 60 * math.sin(math.pi * f)
            kutu(k, x - 9, y - 9, x + 9, y + 9, 9, PEMBE, a * ua)
        up = (t - 8.9) / 0.4
        if up > 0:
            C = Y("2 sokak", 32, KAHVE, ag=600); o = asma(up)
            kutu(k, 540 - (C[1] / 2 + 34) * o, 842, 540 + (C[1] / 2 + 34) * o, 902, 30, PUDRA, a * yum(up * 2))
            ortala(k, C, 872, a * yum(up * 2))
    dugme_hap(k, "Yakında · annea.app", 1330, (t - 9.15) / 0.45)

SLOGAN = Y("Annelik, birlikte daha kolay.", 58, serif=True)
DIP = Y("Anneden anneye, elden ele, gönülden gönüle.", 30, SOLUK)

def kapanis(t):
    k = Image.new("RGBA", (W, H), KREM + (255,)); u = t - G0
    koy(k, LOGO_B, (W - LOGO_B.width) / 2, 700 + 24 * (1 - asma((u - 0.15) / 0.6)), yum((u - 0.15) / 0.4))
    ortala(k, SLOGAN, 960, yum((u - 0.55) / 0.45), 16 * (1 - yum((u - 0.55) / 0.5)))
    dugme_hap(k, "Yakında · annea.app", 1160, (u - 1.25) / 0.45)
    ortala(k, DIP, 1450, yum((u - 1.9) / 0.5))
    return k

def kare(t):
    if t >= G0 + 0.35: return kapanis(t).convert("RGB")
    k = Image.new("RGBA", (W, H), KREM + (255,))
    panel(k, MINT, yum((t - 3.4) / 0.55)); panel(k, PUDRA, yum((t - 7.0) / 0.55))
    if t < 3.75: vurus1(k, t, (t - 3.3) / 0.35)
    elif t < 7.35: vurus2(k, t, (t - 6.9) / 0.35)
    else: vurus3(k, t, 0)
    koy(k, LOGO, 80, 140, yum(t / 0.4))
    E = Y("SOR", 28, KAHVE, ag=700, aralik=6); ua = yum((t - 0.15) / 0.4)
    kutu(k, W - 80 - E[1] - 52, 146, W - 80, 200, 27, ACIK, ua, cerceve=(222, 210, 200)); koy(k, E[0], W - 80 - E[1] - 26, 156, ua)
    if t > G0:                                         # kapanışa yumuşak geçiş
        return Image.blend(k.convert("RGB"), kapanis(t).convert("RGB"), yum((t - G0) / 0.35))
    return k.convert("RGB")

def _kare(n): return kare(n / FPS).tobytes()

if __name__ == "__main__":
    if "--kare" in sys.argv:
        T = [float(x) for x in sys.argv[sys.argv.index("--kare") + 1].split(",")]
        s = Image.new("RGB", (360 * len(T), 640))
        for i, t in enumerate(T): s.paste(kare(t).resize((360, 640), Image.LANCZOS), (360 * i, 0))
        s.save(f"{S}/robot_pro.jpg", quality=90); sys.exit()
    eski, cikti = f"{KOK}/cikti/reels/annea_sor_robot.mp4", f"{KOK}/cikti/reels/annea_sor_robot_pro.mp4"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", eski,
                          "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-profile:v", "high", "-pix_fmt", "yuv420p", "-crf", "16", "-preset", "medium",
                          "-c:a", "copy", "-shortest", "-movflags", "+faststart", cikti], stdin=subprocess.PIPE)
    with Pool(os.cpu_count()) as pool:
        for b in pool.imap(_kare, range(round(SURE * FPS)), chunksize=8): p.stdin.write(b)
    p.stdin.close(); p.wait()
    kare(1.2).save(cikti.replace(".mp4", ".jpg"), quality=92)
