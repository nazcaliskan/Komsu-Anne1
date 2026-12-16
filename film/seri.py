"""Veriyle beslenen reels kalıpları (canli_yeni kurgusu, logo renkleri): kart, sohbet, test.
Yeni bir reels = KONU sözlüğüne bir satır. Kullanım: python3 film/seri.py [ad ...] [--kare t1,..]"""
import math, os, subprocess, sys
from multiprocessing import Pool
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import canli_yeni as CY
import robot_v3 as R
from canli_yeni import (W, H, FPS, KREM, MINT, PEMBE, PUDRA, KAHVE, ACIK, SOLUK, GRI, CIZGI, MINT_A, KOK, S, SW, SH,
                        Y, kutu, kalp, vuran, etiket_hap, balon, zemin, tel, not_kart, cta, alt_satir, kalpler, yazi, koy, yum, asma, font, OUTFIT)

def son_vurus(t, d):
    k = zemin(R.Z3); vuran(k, t, d["son"], 7.05, 600, 112, vurgu=d.get("son_v"), ara=0.07)
    alt_satir(k, t, 8.1, d["alt"], 880); cta(k, t, 8.9, 1090); kalpler(k, t, 7.0); return k

# ------------------------------------------------ kart: ilk vuruşta 2, ikincide 3 kart
def t_kart(t, v, d):
    if v == 0:
        k = zemin(R.Z1); vuran(k, t, d["kanca"], 0.05, 430, 124, vurgu=d.get("kanca_v"))
        not_kart(k, d["k1"][0], W / 2, 960, (t - 0.9) / 0.5, -3); not_kart(k, d["k1"][1], W / 2 + 40, 1230, (t - 1.9) / 0.5, 4, PEMBE); return k
    if v == 1:
        k = zemin(R.Z2)
        for i, m in enumerate(d["k2"]):
            not_kart(k, m, W / 2 + (-30, 40, -10)[i], 520 + 330 * i, (t - 3.55 - 0.85 * i) / 0.5, (-4, 3, -2)[i], (ACIK, PUDRA, ACIK)[i])
        return k
    return son_vurus(t, d)

# ------------------------------------------------ sohbet: soru mahalleye gider, komşular cevaplar
def sohbet_ekran(tt, d):
    sc = Image.new("RGBA", (SW, SH), ACIK + (255,)); koy(sc, Y("Beşiktaş · 0–6 yaş", 30, KAHVE, ag=600)[0], 40, 100)
    koy(sc, Y("Mahalle grubu", 22, GRI)[0], 40, 142); ImageDraw.Draw(sc).line((30, 186, SW - 30, 186), fill=CIZGI + (255,), width=2)
    y = 220; u = yum((tt - 1.0) / 0.3)
    if u > 0: y += balon(sc, d["soru"], y, True, PEMBE, a=u, dy=16 * (1 - u)) + 22
    if 1.6 < tt < 3.9:
        for i in range(3):
            o = 0.5 + 0.5 * math.sin(tt * 10 - i); kutu(sc, 50 + i * 26, y + 26 - 5 * o, 66 + i * 26, y + 42 - 5 * o, 8, GRI)
    for i, (ad, m) in enumerate(d["cevap"]):
        u = yum((tt - 3.9 - 0.7 * i) / 0.3)
        if u <= 0: continue
        koy(sc, Y(ad, 22, SOLUK, ag=600)[0], 34, y + 16 * (1 - u), u); y += 32
        y += balon(sc, m, y, False, MINT_A, a=u, dy=16 * (1 - u)) + 18
    for i, (dx, sp) in enumerate([(-40, 1.0), (10, 1.25), (55, 0.85), (-5, 1.1)]):
        vv = (tt - 6.0 - 0.12 * i) / 0.9
        if 0 < vv < 1: kalp(sc, SW - 120 + dx, y - 10 - 260 * vv * sp, 16 + 6 * (i % 2), PEMBE, (1 - vv) * yum(vv * 4))
    kutu(sc, 30, SH - 150, SW - 30, SH - 84, 33, PUDRA); koy(sc, Y("Mesaj yaz…", 26, GRI)[0], 60, SH - 134)
    return sc

def t_sohbet(t, v, d):
    if v == 2: return son_vurus(t, d)
    k = zemin(R.Z1 if v == 0 else R.Z2)
    if v == 0: vuran(k, t, d["kanca"], 0.05, 420, 124, vurgu=d.get("kanca_v"))
    else: vuran(k, t, d["orta"], 3.45, 420, 124, vurgu=d.get("orta_v"), mrenk=PEMBE)
    tel(k, sohbet_ekran(t, d), t, 0.3, d.get("saat", "10:15"), 660)
    if v == 1: etiket_hap(k, d.get("cip", "Komşudan cevap"), 860, 630, (t - 4.2) / 0.35, ACIK, b=30, rot=4)
    return k

# ------------------------------------------------ test: dört seçenek, yorumda harf
def t_test(t, v, d):
    if v == 2:
        k = zemin(R.Z3); vuran(k, t, [["Hangisi", "sensin?"]], 7.05, 560, 124, vurgu="sensin?", ara=0.08)
        alt_satir(k, t, 7.8, "Yorumda harfini yaz.", 720, 52)
        for i, h in enumerate("ABCD"):
            u = asma(min(max((t - 8.1 - 0.1 * i) / 0.4, 0), 1))
            if u > 0:
                cx = 255 + 190 * i; kutu(k, cx - 70 * u, 900 - 70 * u, cx + 70 * u, 900 + 70 * u, int(70 * u), ACIK, 1, golge=0.5)
                L = Y(h, 60, KAHVE, serif=True); koy(k, L[0], cx - L[1] / 2, 900 - L[2] / 2 + 4, yum((t - 8.2 - 0.1 * i) / 0.2))
        cta(k, t, 9.0, 1140); return k
    k = zemin(R.Z1 if v == 0 else R.Z2)
    if v == 0: vuran(k, t, d["kanca"], 0.05, 420, 124, vurgu=d.get("kanca_v"))
    else: vuran(k, t, d["orta"], 3.45, 420, 116, vurgu=d.get("orta_v"), mrenk=PEMBE)
    for i, (ad, ac) in enumerate(d["secenek"]):
        h = "ABCD"[i]; cx, cy = (300, 780) if i == 0 else (780, 780) if i == 1 else (300, 1210) if i == 2 else (780, 1210)
        u = (t - (0.8 if v == 0 else 3.6) - 0.18 * i) / 0.4
        if u <= 0: continue
        o = asma(min(u, 1)); w, hh = 205 * o, 190 * o; a = yum(u * 2)
        kutu(k, cx - w, cy - hh, cx + w, cy + hh, 36, ACIK, a, golge=0.8)
        kutu(k, cx - w + 34, cy - hh + 34, cx - w + 110, cy - hh + 110, 38, PEMBE if i % 2 == 0 else PUDRA, a)
        L = Y(h, 46, KAHVE, serif=True); koy(k, L[0], cx - w + 72 - L[1] / 2, cy - hh + 72 - L[2] / 2 + 4, a)
        A = yazi(ad, font(CY.SERIF, 40), KAHVE, en=330, satir=1.05); koy(k, A[0], cx - w + 36, cy - hh + 132, a)
        if v == 1:
            B = yazi(ac, font(OUTFIT, 28, 500), SOLUK, en=330, satir=1.25); koy(k, B[0], cx - w + 38, cy - hh + 140 + A[2], yum((t - 4.2 - 0.18 * i) / 0.4))
    return k

KALIP = {"kart": t_kart, "sohbet": t_sohbet, "test": t_test}
KONU = {
 "sozluk": dict(kalip="kart", etiket="ANNE SÖZLÜĞÜ", muzik="pop", kanca=[["Anne"], ["sözlüğü."]], kanca_v="sözlüğü.",
   k1=["“Birazdan”\n= Kim bilir.", "“Sessiz”\n= Şüpheli."], k2=["“Hemen geliyorum”\n= 20 dakika.", "“Dışarı çıkalım”\n= 45 dakika hazırlık.", "“Uyudu”\n= Fısıltı modu."],
   son=[["Bu", "dili", "konuşan"], ["komşuların", "var."]], son_v="komşuların", alt="Mahallendeki anneler Annea'da."),
 "canta": dict(kalip="kart", etiket="ANNE ÇANTASI", muzik="vals", kanca=[["Anne", "çantasında"], ["neler", "var?"]], kanca_v="neler",
   k1=["Yedek çorap.\nTek.", "Yarım bisküvi."], k2=["Üç paket\nıslak mendil.", "Bir oyuncak araba.", "Kimin olduğu\nbelirsiz bir toka."],
   son=[["Eksik", "bir", "şey", "mi?"], ["Komşun", "var."]], son_v="Komşun", alt="Annea'da ödünç iste, paylaş."),
 "park": dict(kalip="kart", etiket="PARK SOHBETİ", muzik="vals", kanca=[["Parkta", "en", "çok"], ["duyduğun", "cümle?"]], kanca_v="cümle?",
   k1=["“Kaç yaşında?”", "“Bizimki de aynı!”"], k2=["“Hangi kreşe\ngidiyor?”", "“Sırayla kayalım.”", "“Yine gelin,\nbekleriz.”"],
   son=[["Park", "sohbeti"], ["Annea'da", "sürer."]], son_v="Annea'da", alt="Mahallendeki anneler bir arada."),
 "ilkler": dict(kalip="kart", etiket="İLK KEZLER", muzik="ninni", kanca=[["Annelikte"], ["ilk", "kezler."]], kanca_v="ilk",
   k1=["İlk kez\n“anne” dediği an.", "İlk kreş sabahı."], k2=["İlk arkadaşı.", "İlk doğum günü\npastası.", "Parktan dönmek\nistemediği ilk gün."],
   son=[["Her", "ilkte"], ["yanında", "biri", "olsun."]], son_v="yanında", alt="Mahallendeki anneler Annea'da."),
 "yagmur": dict(kalip="sohbet", etiket="SOR", muzik="pop", saat="10:40", kanca=[["Yağmur", "yağıyor,"], ["park", "yok."]], kanca_v="yok.",
   soru="Yağmurlu günde çocukla nereye gidilir?", orta=[["Komşular"], ["cevapladı."]], orta_v="cevapladı.",
   cevap=[("Elif", "Kütüphanede 14.00'te masal saati var."), ("Zeynep", "Bize gelin, legolar hazır!"), ("Merve", "Kapalı oyun alanına birlikte gidelim mi?")],
   son=[["Yağmurlu", "günde", "de"], ["mahallen", "yanında."]], son_v="mahallen", alt="Sor; komşun cevaplasın."),
 "dogumgunu": dict(kalip="sohbet", etiket="SOR", muzik="pop", saat="21:05", kanca=[["Doğum", "günü"], ["partisi", "mi?"]], kanca_v="partisi",
   soru="Cumartesi parti var. Süs ve kostüm kimde var?", orta=[["Mahalle"], ["hemen", "koştu."]], orta_v="koştu.",
   cevap=[("Selin", "Balon pompası bizde, getireyim."), ("Derya", "Kostüm sandığımız dolu!"), ("Ayşe", "Masa örtüsü ve tabaklar benden.")],
   son=[["Kutlamayı"], ["mahalle", "kurar."]], son_v="mahalle", alt="Annea'da ödünç iste, paylaş."),
 "kres": dict(kalip="sohbet", etiket="SOR", muzik="vals", saat="08:55", kanca=[["İlk", "kreş", "sabahı"], ["zor", "geçti?"]], kanca_v="zor",
   soru="Bugün kreşte ilk günüydü, kapıda ağladı. Ben de.", orta=[["Yalnız"], ["değilsin."]], orta_v="değilsin.",
   cevap=[("Elif", "Bizimki de ilk hafta ağladı, şimdi koşarak giriyor."), ("Zeynep", "Öğleden sonra parkta buluşalım mı?"), ("Merve", "Kahve bende, gel konuşalım.")],
   son=[["Zor", "sabahlarda"], ["yanında", "biri", "var."]], son_v="yanında", alt="Mahallendeki anneler Annea'da."),
 "odunc": dict(kalip="sohbet", etiket="ÖDÜNÇ", muzik="pop", saat="18:20", kanca=[["Bir", "haftalık"], ["mama", "sandalyesi?"]], kanca_v="mama",
   soru="Misafirimiz geliyor. Bir haftalığına mama sandalyesi olan var mı?", orta=[["Satın", "alma,"], ["komşuna", "sor."]], orta_v="komşuna",
   cevap=[("Derya", "Bizimki boşta, akşam bırakırım."), ("Selin", "Park yatağı da lazımsa söyle."), ("Ayşe", "Bizde de var, yedek olsun.")],
   son=[["Komşundan"], ["ödünç", "al."]], son_v="ödünç", alt="Kullan, teşekkür et, geri ver."),
 "kahve": dict(kalip="test", etiket="SEN HANGİSİN", muzik="pop", kanca=[["Kahven"], ["nasıl", "içiliyor?"]], kanca_v="nasıl",
   orta=[["Hepimiz", "bir"], ["yerden", "tanıdık."]], orta_v="tanıdık.",
   secenek=[("Sıcak", "Efsane. Duyduk\nama görmedik."), ("Ilık", "Gerçekçi\nhedef."), ("Soğuk", "Klasik."), ("Mikrodalgada\nunutuldu", "Yarın bulunur.")]),
 "superguc": dict(kalip="test", etiket="SEN HANGİSİN", muzik="pop", kanca=[["Anne", "süper"], ["gücün", "hangisi?"]], kanca_v="gücün",
   orta=[["Hepsi", "gerçek,"], ["hepsi", "sende."]], orta_v="sende.",
   secenek=[("Tek elle\nher şey", "Diğer elde\nbebek var."), ("3 dakikada\nhazırlık", "Rekor\nsende."), ("Uykuda\nbile duymak", "En ufak\nses yeter."), ("Kayıp çorabı\nbulmak", "Koltuğun\naltında.")]),
}
for ad, d in KONU.items():
    CY.SAHNE[ad] = ((lambda t, v, d=d: KALIP[d["kalip"]](t, v, d)), d["etiket"]); CY.KAPAK_T[ad] = 2.9

def ses(ad):
    import reels2 as RS
    d = KONU[ad]; RS.ELLE[ad] = (10.3, {}); RS.MUZIK_STIL[ad] = d["muzik"]
    RS.ORTAM[ad] = lambda w: [("ev_ortam", 0.0, 0.6)]
    ef = {"kart": [0.9, 1.9, 3.55, 4.4, 5.25], "sohbet": [1.0, 3.9, 4.6, 5.3], "test": [0.8, 0.98, 1.16, 1.34, 8.1, 8.2, 8.3, 8.4]}[d["kalip"]]
    RS.EFEKT[ad] = lambda w: [(x, "dokunus", 0.55, 0) for x in ef] + [(3.4, "kumas", 0.5, 0), (7.0, "kumas", 0.5, 0)]
    return RS.ses_kur(ad)

if __name__ == "__main__":
    adlar = [a for a in sys.argv[1:] if a in KONU] or list(KONU)
    if "--kare" in sys.argv:
        T = [float(x) for x in sys.argv[sys.argv.index("--kare") + 1].split(",")]
        for ad in adlar:
            s = Image.new("RGB", (240 * len(T), 427))
            for i, t in enumerate(T): s.paste(CY.kare(ad, t).resize((240, 427), Image.LANCZOS), (240 * i, 0))
            s.save(f"{S}/seri_{ad}.jpg", quality=86)
        sys.exit()
    for ad in adlar:
        yol, lufs, _ = ses(ad); CY._AD = ad; cikti = f"{KOK}/cikti/reels/annea_seri_{ad}.mp4"; print(ad, lufs, flush=True)
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", yol,
                              "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-profile:v", "high", "-pix_fmt", "yuv420p", "-crf", "16", "-preset", "medium",
                              "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", cikti], stdin=subprocess.PIPE)
        with Pool(os.cpu_count()) as pool:
            for b in pool.imap(CY._kare, range(round(14.33 * FPS)), chunksize=6): p.stdin.write(b)
        p.stdin.close(); p.wait(); CY.kare(ad, 2.9).save(cikti.replace(".mp4", "_kapak.jpg"), quality=92)
