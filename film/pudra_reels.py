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
G0 = {"ptalep": 10.3, "ptemizlik": 10.3, "p06": 10.4}
_Y = {}
def Y(metin, boyut, renk=KAHVE, serif=False, agirlik=400, **kw):
    k = (metin, boyut, renk, serif, agirlik, tuple(kw.items()))
    if k not in _Y: _Y[k] = yazi(metin, font(SERIF, boyut) if serif else font(OUTFIT, boyut, agirlik), renk, **kw)
    return _Y[k]

def ust(k, t, etiket):
    koy(k, P.LOGO_UST, 90, 215, yum(t / 0.4)); e = Y(etiket, 30, SOLUK, agirlik=600, aralik=7); koy(k, e[0], W - 90 - e[1], 243, yum((t - 0.15) / 0.4))

def hap(k, cx, cy, hw, hh, renk, a=1.0):
    if a <= 0.004 or hw < 1 or hh < 1: return
    p = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(p).rounded_rectangle((cx - hw, cy - hh, cx + hw, cy + hh), radius=min(hh, 64), fill=tuple(renk) + (int(255 * a),)); k.alpha_composite(p)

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

SAHNE = {"ptalep": s_talep, "ptemizlik": s_talep, "p06": s_06}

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
        cikti = f"{KOK}/cikti/reels/annea_pudra_{ad[1:]}.mp4"
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", ses_yol, "-map", "0:v", "-map", "1:a",
                              "-c:v", "libx264", "-profile:v", "high", "-pix_fmt", "yuv420p", "-crf", "16", "-preset", "medium", "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", cikti], stdin=subprocess.PIPE)
        for n in range(round(sure * FPS)): p.stdin.write(kare(ad, n / FPS).tobytes())
        p.stdin.close(); p.wait(); kare(ad, G0[ad] - 0.6).save(cikti.replace(".mp4", ".jpg"), quality=92)
