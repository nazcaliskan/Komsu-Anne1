"""Günlük reels paketi: seri.py kalıplarıyla (kart, sohbet, test), 30 fps, 14,33 sn, annea_canli_gun ile aynı müzik ve kapanış.
Kullanım: python3 film/gunluk.py [ad ...] [--kare t1,..]   Çıktı: cikti/reels/gunluk/<TARIH>/annea_<TARIH>_<ad>.mp4 + _kapak.jpg"""
import os, subprocess, sys
from multiprocessing import Pool
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import canli_yeni as CY
import seri as SR

TARIH = os.environ.get("ANNEA_TARIH", "20261216")
FPS30, SURE = 30, 14.33
CIKTI = f"{CY.KOK}/cikti/reels/gunluk/{TARIH}"

GUN = {
 # ---------------- test (yorum getirir) · 12:30
 "uyudu": dict(kalip="test", etiket="SEN HANGİSİN", kanca=[["Bebek", "uyudu."], ["İlk", "ne", "yaparsın?"]], kanca_v="İlk",
   orta=[["Sıra", "nihayet"], ["sende."]], orta_v="sende.",
   secenek=[("Bulaşık", "Uyku\nbekleyebilir."), ("Sıcak duş", "Beş dakikalık\nlüks."), ("Telefonda\nkaydırmak", "Sadece bir\ndakika."), ("Ben de\nuyurum", "En akıllıcası.")]),
 "cikis": dict(kalip="test", etiket="SEN HANGİSİN", kanca=[["Evden", "çıkmak"], ["ne", "kadar", "sürüyor?"]], kanca_v="sürüyor?",
   orta=[["Her", "gün"], ["ayrı", "macera."]], orta_v="macera.",
   secenek=[("On dakika", "Efsane\nbir gün."), ("Yarım saat", "Çanta\nhazırsa."), ("Bir saat", "Ayakkabı\nkayıp."), ("Çıkamadık", "Yarın yine\ndeneriz.")]),
 "aksam": dict(kalip="test", etiket="SEN HANGİSİN", kanca=[["Akşam", "yemeği"], ["ne", "olacak?"]], kanca_v="ne",
   orta=[["Bugün", "hangisi"], ["oldun?"]], orta_v="oldun?",
   secenek=[("Planlı\nanne", "Menü pazartesi\nhazır."), ("Dolapta\nne varsa", "Yaratıcı\nmutfak."), ("Makarna", "Her zaman\nkurtarır."), ("Çocuk ne\nyerse", "O ne yerse\no.")]),
 # ---------------- sor (telefonda soru) · 20:00
 "tasindim": dict(kalip="sohbet", etiket="SOR", saat="11:20", kanca=[["Yeni", "mi"], ["taşındın?"]], kanca_v="taşındın?",
   soru="Yeni taşındık. Yakında oyun grubu var mı?", orta=[["Mahalle", "seni"], ["bekliyormuş."]], orta_v="bekliyormuş.",
   cevap=[("Elif", "Salı sabahları parkta toplanıyoruz, gel."), ("Zeynep", "Hoş geldin! Hangi sokaktasın?"), ("Merve", "Kahveye bekleriz, çocuklar da tanışsın.")],
   son=[["İlk", "tanıdığın"], ["bir", "sokak", "ötede."]], son_v="tanıdığın", alt="Annea'da mahallendeki annelere sor."),
 "sifircevap": dict(kalip="sohbet", etiket="SOR", saat="17:45", kanca=[["Grupta", "40", "mesaj,"], ["sıfır", "cevap."]], kanca_v="sıfır",
   soru="Çocuk kuaförü önerisi olan var mı?", orta=[["Burada", "soru"], ["kaybolmuyor."]], orta_v="kaybolmuyor.",
   cevap=[("Derya", "Çarşıdaki salon çok sabırlı, biz oraya gidiyoruz."), ("Selin", "Biz evde kesiyoruz, taktik vereyim mi?"), ("Ayşe", "Yarın birlikte gidelim, ben de götüreceğim.")],
   son=[["Sorduğun", "yerde"], ["cevap", "var."]], son_v="cevap", alt="Annea'da mahallendeki annelere sor."),
 "kafe": dict(kalip="sohbet", etiket="SOR", saat="10:05", kanca=[["Çocukla"], ["hangi", "kafe?"]], kanca_v="kafe?",
   soru="Yakında oyun köşesi olan kafe var mı?", orta=[["Deneyen", "anneler"], ["söylüyor."]], orta_v="söylüyor.",
   cevap=[("Selin", "Sahildekinin bahçesi geniş, biz hep oradayız."), ("Derya", "Pazar 11'de buluşalım mı?"), ("Ayşe", "Mama sandalyesi de var, rahat.")],
   son=[["Mahalleyi"], ["anneler", "bilir."]], son_v="anneler", alt="Annea'da mahallendeki annelere sor."),
 # ---------------- hizmet · 20:00
 "bakici": dict(kalip="sohbet", etiket="BAKICI", saat="16:30", cip="Bakıcı önerisi", kanca=[["Cuma", "akşamı"], ["iki", "saat", "sizin", "olsa?"]], kanca_v="sizin",
   soru="Cuma 19–21 arası güvendiğiniz bir bakıcı var mı?", orta=[["Komşun"], ["önersin."]], orta_v="önersin.",
   cevap=[("Elif", "Bizim bakıcımız cuma boş, numarasını atayım."), ("Zeynep", "Bizde de bakıyor, çok güveniyoruz.")],
   son=[["Annea'da"], ["bakıcı", "talep", "et."]], son_v="talep", alt="Mahallenden öneriyle bakıcı bul."),
 "pedagog": dict(kalip="sohbet", etiket="PEDAGOG", saat="21:10", cip="Uzman desteği", kanca=[["Her", "şeye"], ["“hayır”", "mı", "diyor?"]], kanca_v="“hayır”",
   soru="İki yaşında, her şeye hayır diyor. Siz ne yaptınız?", orta=[["Uzmana", "sormak"], ["evden", "mümkün."]], orta_v="evden",
   cevap=[("Derya", "Biz de aynı dönemdeyiz, yalnız değilsin."), ("Selin", "Pedagogla konuşmak bize iyi geldi.")],
   son=[["Annea'da"], ["pedagogla"], ["online", "görüş."]], son_v="online", alt="Evden çıkmadan uzmanla konuş."),
 # ---------------- buluşma · 12:30
 "yuruyus": dict(kalip="kart", etiket="BULUŞ", kanca=[["Pusetle"], ["yalnız", "mı"], ["yürüyorsun?"]], kanca_v="yalnız",
   k1=["Aynı tur,\nher sabah.", "Kulaklık bile\nsıkıldı."], k2=["Yanında biri\nolsa?", "Sohbet ederek\nyürüsek."],
   son=[["Sabah", "yürüyüşü"], ["birlikte", "güzel."]], son_v="birlikte", alt="Annea'da mahallendeki annelerle buluş."),
 # ---------------- duygusal / tanıdık an · 12:30
 "halini": dict(kalip="kart", etiket="SEN NASILSIN", kanca=[["Bugün", "kimse"], ["halini", "sordu", "mu?"]], kanca_v="halini",
   k1=["Herkes bebeği\nsordu.", "Peki sen\nnasılsın?"], k2=["Yorgunsun,\nbiliyoruz.", "Ama yalnız\ndeğilsin."],
   son=[["Halini", "soran"], ["bir", "komşun", "var."]], son_v="komşun", alt="Mahallendeki anneler Annea'da."),
}
SAAT = {"uyudu": "12:30", "cikis": "12:30", "aksam": "12:30", "yuruyus": "12:30", "halini": "12:30",
        "tasindim": "20:00", "sifircevap": "20:00", "kafe": "20:00", "bakici": "20:00", "pedagog": "20:00"}
ACIKLAMA = {
 "uyudu": "Bebek uyudu. İlk ne yaparsın?\nBulaşık mı, duş mu, telefon mu?\nSeninki hangisi? Yorumlara yaz.",
 "cikis": "Evden çıkmak sende ne kadar sürüyor?\nAyakkabı hep son anda kayboluyor.\nSeninki hangisi? Yorumlara yaz.",
 "aksam": "Akşam yemeği yine soru işareti mi?\nBugün hangi annesin?\nSeninki hangisi? Yorumlara yaz.",
 "tasindim": "Yeni bir mahalle, kimseyi tanımıyorsun.\nOysa bir sokak ötede tanışacağın anneler var.",
 "sifircevap": "Sorunu yazdın, cevap gelmedi.\nAnnea'da mahallendeki annelere sor.",
 "kafe": "Çocukla oturulacak bir kafe mi arıyorsun?\nDeneyen anneler mahallende.",
 "bakici": "Cuma akşamı iki saat sizin olsa?\nKomşunun güvendiği bakıcıyı Annea'da bul.",
 "pedagog": "Her şeye hayır mı diyor?\nAnnea'da pedagogla evden online görüşebileceksin.",
 "yuruyus": "Pusetle her sabah aynı tur.\nYanında biri olsa daha güzel olmaz mı?",
 "halini": "Herkes bebeği sordu. Peki sen nasılsın?\nHalini soran bir komşun olsun.",
}
SON_SATIR = "Takip et, açılınca ilk sen bil. Yakında.\n\n#Annea #AnneaAnneler #AnnelikBirlikteDahaKolay"

for ad, d in GUN.items():
    d.setdefault("muzik", "pop")
    SR.KONU[ad] = d
    CY.SAHNE[ad] = ((lambda t, v, d=d: SR.KALIP[d["kalip"]](t, v, d)), d["etiket"]); CY.KAPAK_T[ad] = 2.9

def _kare(n): return CY.kare(CY._AD, n / FPS30).tobytes()

if __name__ == "__main__":
    adlar = [a for a in sys.argv[1:] if a in GUN] or list(GUN)
    if "--kare" in sys.argv:
        T = [float(x) for x in sys.argv[sys.argv.index("--kare") + 1].split(",")]
        for ad in adlar:
            s = Image.new("RGB", (240 * len(T), 427))
            for i, t in enumerate(T): s.paste(CY.kare(ad, t).resize((240, 427), Image.LANCZOS), (240 * i, 0))
            s.save(f"{CY.S}/gunluk_{ad}.jpg", quality=86)
        sys.exit()
    os.makedirs(CIKTI, exist_ok=True)
    for ad in adlar:
        yol, lufs, _ = SR.ses(ad); CY._AD = ad; cikti = f"{CIKTI}/annea_{TARIH}_{ad}.mp4"; print(ad, lufs, flush=True)
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{CY.W}x{CY.H}", "-r", str(FPS30), "-i", "-", "-i", yol,
                              "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-profile:v", "high", "-pix_fmt", "yuv420p", "-crf", "17", "-preset", "medium",
                              "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", cikti], stdin=subprocess.PIPE)
        with Pool(os.cpu_count()) as pool:
            for b in pool.imap(_kare, range(round(SURE * FPS30)), chunksize=4): p.stdin.write(b)
        p.stdin.close(); p.wait(); CY.kare(ad, CY.KAPAK_T[ad]).save(cikti.replace(".mp4", "_kapak.jpg"), quality=92)
        with open(cikti.replace(".mp4", "_aciklama.txt"), "w") as f: f.write(ACIKLAMA[ad] + "\n" + SON_SATIR + "\n")
