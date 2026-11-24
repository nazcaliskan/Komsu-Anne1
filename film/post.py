"""Haftalık seri kartları: 1080x1350 (4:5) hareketli gönderiler, 5 sn, 30 fps.
Filmle aynı çekirdek: aynı palet, aynı yazı tipleri, aynı çizgi (ortak.cizgi).
Kullanım: python3 film/post.py            # tüm seriler -> cikti/sosyal/kart_*.mp4 (+ .jpg kapak)"""
import os, subprocess, sys
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ortak as O
from kur import son_isleme

W, H, FPS, SURE = 1080, 1350, 30, 5.0
K = O.Kadraj(W, H)

# (dosya adı, seri etiketi, satırlar [(metin, renk)], alt yazı, zemin tonu)
SERI = [
    ("1_bir_sokak_otede", "BİR SOKAK ÖTEDE", [("Bebeğim gece", O.METIN), ("uyumuyor…", O.METIN), ("Cevabı bir sokak ötede.", O.YAVRUAGZI_KOYU)], "Sor; deneyimli anneler yanıtlasın.", O.YAVRUAGZI_ACIK),
    ("2_takas_salisi", "TAKAS SALISI", [("Küçülen tulum", O.METIN), ("dolapta durmasın;", O.METIN), ("bir bebeği sarsın.", O.NIL_KOYU)], "Elden ele, bir sokak öteye.", O.NIL_ACIK),
    ("3_deneyen_soylesin", "DENEYEN SÖYLESİN", [("Kreş mi,", O.METIN), ("doktor mu?", O.METIN), ("Deneyen söylesin.", O.YAVRUAGZI_KOYU)], "Annelerin önerileri tek yerde.", O.YAVRUAGZI_ACIK),
    ("4_bizim_mahalle", "BİZİM MAHALLE", [("Bizim mahallemiz", O.METIN), ("vardı;", O.METIN), ("onun Annea'sı var.", O.NIL_KOYU)], "Mahalle, yeniden.", O.NIL_ACIK),
    ("5_hafta_sonu_parkta", "HAFTA SONU PARKTA", [("Parkta kahve,", O.METIN), ("oyun, atölye.", O.METIN), ("Etkinliğini kur.", O.YAVRUAGZI_KOYU)], "Buluşmalar bir dokunuş uzakta.", O.YAVRUAGZI_ACIK),
    ("6_arkadasini_bulsun", "ARKADAŞINI BULSUN", [("Bebeğin", O.METIN), ("sosyal büyüsün.", O.NIL_KOYU)], "Çocuklar arkadaş bulsun, sen de.", O.NIL_ACIK),
    ("7_icin_rahat_etsin", "İÇİN RAHAT ETSİN", [("Doğrulanmış", O.METIN), ("anneler,", O.METIN), ("için rahat etsin.", O.YAVRUAGZI_KOYU)], "Güvenli, denetlenen topluluk.", O.YAVRUAGZI_ACIK),
]


def kare(i, s):
    ad, etiket, satirlar, alt, ton = s
    t = i / FPS
    tuval = O.zemin(t, K)
    # seri tonunda yumuşak ışık lekesi (zemin nefes alır)
    leke = np.zeros((H // 8, W // 8), np.float32)
    cv2.circle(leke, (int(W / 8 * (0.5 + 0.08 * np.sin(t * 0.7))), int(H / 8 * 0.42)), W // 14, 1.0, -1)
    leke = cv2.resize(cv2.GaussianBlur(leke, (0, 0), 22), (W, H))
    tuval = (tuval + (np.array(ton, np.float32) - tuval) * leke[..., None] * 0.85).astype(np.uint8)
    kay = 1.0 + 0.025 * O.yumusak(O.ara(t, 0, SURE))                 # çok yavaş itme
    boyut = 104 if max(len(m) for m, _ in satirlar) <= 17 else (92 if max(len(m) for m, _ in satirlar) <= 20 else 80)
    adim = boyut * 1.22
    y0 = 560 - adim * (len(satirlar) - 1) / 2
    # seri etiketi
    a = O.cik(O.ara(t, 0.10, 0.55))
    w = O.yazi_olcu(etiket, "karla", 34, 800, 4)[0]
    ey = 250 - 16 * (1 - a)
    O.kutu(tuval, W / 2 - w / 2 - 34, ey - 46, W / 2 + w / 2 + 34, ey + 22, 34, O.BEYAZ, 0.9 * a)
    O.yaz(tuval, etiket, W / 2, ey, "karla", 34, O.METIN2, 800, a, "orta", aralik=4)
    # satırlar
    for n, (m, r) in enumerate(satirlar):
        a = O.cik(O.ara(t, 0.45 + 0.32 * n, 0.95 + 0.32 * n))
        O.yaz(tuval, m, W / 2, y0 + adim * n + 26 * (1 - a), "serif", boyut, r, alfa=a, hiza="orta", olcek=kay)
    son_y = y0 + adim * (len(satirlar) - 1)
    sw = O.yazi_olcu(satirlar[-1][0], "serif", boyut)[0] * kay
    # alt yazı
    a = O.cik(O.ara(t, 1.9, 2.4))
    O.yaz(tuval, alt, W / 2, son_y + 150, "karla", 44, O.METIN2, 500, a, "orta")
    # çizgi: soldan gelir (yazının üstünden geçmez), son satırın altını çizer, aşağı kıvrılıp logonun pinine iner
    lx, ly = W / 2 - 330 * 0.9, 1130
    P = np.concatenate([O.bezier((-60, son_y + 210), (30, son_y + 150), (W / 2 - sw / 2 - 150, son_y + 44), (W / 2 - sw / 2 - 10, son_y + 38), 40),
                        np.array([(W / 2 - sw / 2 - 10, son_y + 38), (W / 2 + sw / 2 + 10, son_y + 38)], np.float32),
                        O.bezier((W / 2 + sw / 2 + 10, son_y + 38), (W * 0.99, son_y + 60), (W * 0.9, 1010), (lx + 40, ly - 30), 40)])
    def yol(u):
        bas = O.yumusak(O.ara(u, 0.9, 2.3)) * 0.70 + O.yumusak(O.ara(u, 2.7, 3.5)) * 0.30
        kuy = O.yumusak(O.ara(u, 1.5, 2.3)) * 0.33 + O.yumusak(O.ara(u, 2.9, 3.6)) * 0.67
        return O.yol_parca(P, min(kuy, bas - 0.002), bas)
    if 0.9 < t < 3.62:
        O.cizgi(tuval, O.alt_zaman(yol, t, 4), 12, alfa=1 - O.ara(t, 3.5, 3.62))
    # logo (resmî biçim, yeni palet): çizgi indiği yerde açılır
    a = O.cik(O.ara(t, 3.4, 3.9))
    if a > 0:
        O.yapistir(tuval, O.marka("yatay", 130), W / 2, ly, alfa=a, olcek=0.92 + 0.08 * O.geri(O.ara(t, 3.4, 4.0)))
        O.yaz(tuval, "annea.app", W / 2, ly + 118, "karla", 36, O.METIN3, 600, a * O.ara(t, 3.8, 4.2), "orta")
    return O.gren(son_isleme(tuval), i)


def uret(s, klasor):
    ad = s[0]
    cikti = f"{klasor}/kart_{ad}.mp4"
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-ss", "7.2", "-t", str(SURE), "-i", f"{O.KOK}/cikti/ses/muzik.wav", "-af", f"afade=t=in:d=0.15,afade=t=out:st={SURE - 0.6}:d=0.6,volume=1.6",
                           "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", cikti], stdin=subprocess.PIPE)
    n = int(SURE * FPS)
    for i in range(n):
        k = kare(i, s)
        ff.stdin.write(k.tobytes())
        if i == n - 1:
            cv2.imwrite(f"{klasor}/kart_{ad}.jpg", cv2.cvtColor(k, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92])
    ff.stdin.close(); ff.wait()
    print(cikti)


if __name__ == "__main__":
    klasor = f"{O.KOK}/cikti/sosyal"
    os.makedirs(klasor, exist_ok=True)
    for s in SERI:
        if len(sys.argv) < 2 or sys.argv[1] in s[0]:
            uret(s, klasor)
