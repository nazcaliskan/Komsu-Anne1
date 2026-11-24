"""İçerik takvimi sayfasını üretir: docs/icerik-takvimi.html (küçük kapak görselleri gömülü)."""
import base64, json, os, datetime, cv2
KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = f"{KOK}/cikti/sosyal"

def kapak(yol, en=300):
    im = cv2.imread(yol)
    if im is None:
        return ""
    h, w = im.shape[:2]
    im = cv2.resize(im, (en, int(h * en / w)), interpolation=cv2.INTER_AREA)
    return "data:image/jpeg;base64," + base64.b64encode(cv2.imencode(".jpg", im, [cv2.IMWRITE_JPEG_QUALITY, 80])[1]).decode()

# görseller: anahtar -> (ad, dosya, biçim, süre)
GORSEL = {
    "film": ("Ana film", "annea_dikey.mp4", "9:16 · 34 sn", "film"),
    "yatay": ("Ana film (yatay)", "annea_yatay.mp4", "16:9 · 34 sn", "yatay"),
    "sor": ("Kesit: Sor", "klip_sor.mp4", "9:16 · 5 sn", "klip_sor"),
    "katil": ("Kesit: Tek dokunuş", "klip_katil.mp4", "9:16 · 3 sn", "klip_katil"),
    "sokak": ("Kesit: Bir puset, dört bebek", "klip_sokak.mp4", "9:16 · 3 sn", "klip_sokak"),
    "takas": ("Kesit: Takas", "klip_takas.mp4", "9:16 · 5 sn", "klip_takas"),
    "etkinlik": ("Kesit: Etkinlik", "klip_etkinlik.mp4", "9:16 · 5 sn", "klip_etkinlik"),
    "oneri": ("Kesit: Öneri ve güven", "klip_oneri.mp4", "9:16 · 6 sn", "klip_oneri"),
    "slogan": ("Kesit: Slogan ve logo", "klip_slogan.mp4", "9:16 · 9 sn", "klip_slogan"),
    "k1": ("Kart: Bir Sokak Ötede", "kart_1_bir_sokak_otede.mp4", "4:5 · 5 sn", "kart_1_bir_sokak_otede"),
    "k2": ("Kart: Takas Salısı", "kart_2_takas_salisi.mp4", "4:5 · 5 sn", "kart_2_takas_salisi"),
    "k3": ("Kart: Deneyen Söylesin", "kart_3_deneyen_soylesin.mp4", "4:5 · 5 sn", "kart_3_deneyen_soylesin"),
    "k4": ("Kart: Bizim Mahalle", "kart_4_bizim_mahalle.mp4", "4:5 · 5 sn", "kart_4_bizim_mahalle"),
    "k5": ("Kart: Hafta Sonu Parkta", "kart_5_hafta_sonu_parkta.mp4", "4:5 · 5 sn", "kart_5_hafta_sonu_parkta"),
    "k6": ("Kart: Arkadaşını Bulsun", "kart_6_arkadasini_bulsun.mp4", "4:5 · 5 sn", "kart_6_arkadasini_bulsun"),
    "k7": ("Kart: İçin Rahat Etsin", "kart_7_icin_rahat_etsin.mp4", "4:5 · 5 sn", "kart_7_icin_rahat_etsin"),
}
SERI = [  # (anahtar, ad, gün, ne, renk)
    ("sokak", "Bir Sokak Ötede", "Pazartesi", "Bir annenin sorusu ve mahalleden gelen cevaplar.", "pembe"),
    ("takas", "Takas Salısı", "Salı", "Küçülen eşyalar elden ele; takas hikâyeleri ve ilanlar.", "nil"),
    ("oner", "Deneyen Söylesin", "Çarşamba", "Kreş, doktor, ürün: annelerin birbirine önerileri.", "pembe"),
    ("mahalle", "Bizim Mahalle", "Perşembe", "Markanın duygusu: mahalle kültürü, dayanışma, slogan.", "nil"),
    ("park", "Hafta Sonu Parkta", "Cuma", "Hafta sonu buluşmaları ve etkinlik çağrıları.", "pembe"),
    ("arkadas", "Arkadaşını Bulsun", "Cumartesi", "Çocukların sosyalleşmesi; buluşmalardan kareler.", "nil"),
    ("guven", "İçin Rahat Etsin", "Pazar", "Güvenlik: doğrulama, denetim, güvenli buluşma ipuçları.", "pembe"),
]
E = "#Annea #mahalle #annelik"
# (seri, başlık, biçim, görsel anahtarı ya da None, senden gereken ya da "", metin)
HAFTA = [
 ("Tanışma", "Annea'yı ve yedi seriyi tanıt. Her gün bir seri ilk kez görünür.", [
  ("mahalle", "Lansman: ana film", "Reels + sabitlenmiş gönderi", "film", "", f"Bizim mahallemiz vardı; onun Annea'sı var.\n\nSor, paylaş, takas et, buluş. Mahallendeki annelerle tanışmak için annea.app\n\n{E} #bizimmahalle"),
  ("takas", "Seri açılışı: Takas Salısı", "Gönderi (hareketli kart) + anket hikâyesi", "k2", "Hikâye anketi: \"Dolabında küçülen ne var?\"", f"Küçülen tulum dolapta durmasın; bir sokak ötede bir bebeği sarsın.\n\nHer salı Takas Salısı: küçülenleri elden ele dolaştırıyoruz. Senin dolabında ne bekliyor?\n\n{E} #takas #eldenele"),
  ("oner", "Seri açılışı: Deneyen Söylesin", "Gönderi (hareketli kart) + soru çıkartması", "k3", "Hikâyede soru çıkartması: \"Kimseye söylemediğin bir öneri?\"", f"Kreş mi, doktor mu, pişik kremi mi? Deneyen söylesin.\n\nHer çarşamba annelerin birbirine önerileri burada. Yorumlara senin \"iyi ki denemişim\" dediğin şeyi yaz.\n\n{E} #deneyensöylesin"),
  ("mahalle", "Seri açılışı: Bizim Mahalle", "Gönderi (hareketli kart)", "k4", "", f"Eskiden kapıyı çalıp bir tutam tuz isterdik. Çocuğa bir göz atılır, küçülen kazak komşunun bebeğine geçerdi.\n\nO mahalle kaybolmadı; yer değiştirdi.\n\n{E} #bizimmahalle"),
  ("park", "Seri açılışı: Hafta Sonu Parkta", "Reels (film kesiti)", "etkinlik", "", f"Parkta kahve, oyun, atölye kurulsun; çocuğun da arkadaşını bulsun.\n\nBu hafta sonu için etkinliğini Annea'da kur, mahalle gelsin.\n\n{E} #haftasonuparkta #annebuluşması"),
  ("arkadas", "Seri açılışı: Arkadaşını Bulsun", "Gönderi (hareketli kart)", "k6", "", f"Bebeğin sosyal büyüsün.\n\nİlk arkadaşlıklar parkta, oyun halısında, yan yana duran iki çift küçük ayakkabıda başlar.\n\n{E} #arkadaşınıbulsun"),
  ("guven", "Seri açılışı: İçin Rahat Etsin", "Kaydırmalı gönderi (3 kare)", "k7", "Kareler için bilgi: doğrulama nasıl yapılıyor, içerik nasıl denetleniyor, şikâyet nasıl işliyor.", f"Doğrulanmış anneler, için rahat etsin.\n\nAnnea'da kimlerle konuştuğunu bil: doğrulama, içerik denetimi ve şikâyet nasıl çalışıyor, kaydır.\n\n{E} #güvenlitopluluk"),
 ]),
 ("Sor ve öner", "Soru sorma ve öneri alma alışkanlığını kur.", [
  ("sokak", "Aklına takılan her şey", "Reels (film kesiti)", "sor", "", f"Aklına takılan her şey bir sokak ötede cevabını bulur.\n\nGece üçte aklına gelen soruyu yaz; sabaha deneyimli anneler yanıtlamış olsun.\n\n{E} #birsokakötede"),
  ("takas", "Elden ele", "Reels (film kesiti)", "takas", "", f"Bir çanta, bir kurdele, bir sokak.\n\nTakas Salısı'nda bu hafta: bebek tulumları. İlanını aç, yeni sahibini bulsun.\n\n{E} #takas #eldenele"),
  ("oner", "Kreşi, doktoru deneyen söylesin", "Reels (film kesiti)", "oneri", "", f"Kreşi, doktoru deneyen söylesin; doğrulanmış anneler, için rahat etsin.\n\nBu hafta soruyoruz: çocuk doktoru seçerken neye bakıyorsun?\n\n{E} #deneyensöylesin"),
  ("mahalle", "Eskiden / Şimdi", "Kaydırmalı gönderi (4 kare)", None, "Üretilecek: dört eşleşme (ör. \"Kapıyı çalardık / Soruyu yazıyoruz\"). Metinleri onayla, kareleri üreteyim.", f"Eskiden kapıyı çalardık, şimdi soruyu yazıyoruz. Eskiden kazak komşuya geçerdi, şimdi takasa.\n\nDeğişen yalnızca yolu.\n\n{E} #bizimmahalle"),
  ("park", "Bu hafta sonu neredeyiz?", "Gönderi (hareketli kart) + geri sayım hikâyesi", "k5", "Gerçek bir etkinlik: gün, saat, semt.", f"Parkta kahve, oyun, atölye. Etkinliğini kur.\n\nBu hafta sonu mahallende ne var? Yorumlara semtini yaz, yakındaki buluşmayı gösterelim.\n\n{E} #haftasonuparkta"),
  ("arkadas", "Buluşmadan kareler", "Hikâye serisi (3–5 kare)", None, "Buluşmadan izinli kareler; yüz göstermeden (eller, oyuncaklar, ayakkabılar).", "Hikâye metni: \"Bugün parkta altı bebek, altı anne, iki termos kahve.\""),
  ("guven", "Güvenli buluşmanın 3 kuralı", "Kaydırmalı gönderi (4 kare)", None, "Üretilecek: üç kural metni (ör. kalabalık yerde buluş, uygulama içinden yazış, şüpheliyi bildir).", f"İlk buluşmada için rahat olsun diye üç küçük kural.\n\nKaydet, lazım olur.\n\n{E} #güvenlitopluluk"),
 ]),
 ("Takas", "Takası öne çıkar: eşyanın yolculuğu ve gerçek hikâyeler.", [
  ("sokak", "Bebeğim gece uyumuyor…", "Gönderi (hareketli kart)", "k1", "Yorumlardan seçilecek gerçek bir soru (izinli).", f"\"Bebeğim gece uyumuyor…\"\n\nCevabı bir sokak ötede. Bu hafta en çok sorulan: uyku. Senin işe yarayan yöntemin ne?\n\n{E} #birsokakötede"),
  ("takas", "Bir puset, dört bebek", "Reels (film kesiti)", "sokak", "", f"Bir puset, dört bebek.\n\nİyi bir puset bir çocukla bitmez; sokaktan sokağa, bebekten bebeğe gezer.\n\n{E} #takas #birpusetdörtbebek"),
  ("oner", "Kreş seçerken", "Anket hikâyesi + soru çıkartması", None, "Hikâye: \"Kreş seçerken ilk baktığın şey?\" (anket seçenekleri).", "Hikâye metni: \"Kreş seçerken ilk neye bakıyorsun?\""),
  ("mahalle", "Onun Annea'sı var", "Reels (film kesiti)", "slogan", "", f"Bebeğin sosyal büyüsün. Bizim mahallemiz vardı; onun Annea'sı var.\n\n{E} #bizimmahalle"),
  ("park", "Etkinlik duyurusu", "Gönderi + geri sayım hikâyesi", None, "Gerçek etkinlik bilgisi; görseli etkinlik kartı şablonuyla üreteyim.", f"Bu cumartesi buluşuyoruz. Yer ve saat Annea'da; \"Katılıyorum\" de, sayıyı bilelim.\n\n{E} #haftasonuparkta"),
  ("arkadas", "İlk arkadaş", "Gönderi (tek kare)", None, "Bir annenin izinli cümlesi: çocuğunun buluşmada edindiği ilk arkadaş.", f"\"İlk kez başka bir bebeğe oyuncağını uzattı.\"\n\nİlk arkadaşlıklar böyle başlıyor.\n\n{E} #arkadaşınıbulsun"),
  ("guven", "Takasta güven", "Kaydırmalı gönderi (3 kare)", None, "Üretilecek: takas kuralları (ör. Annea takasta taraf değildir; ödeme istenmez; şüpheliyi bildir).", f"Takas elden ele, güvenle.\n\nTakasta dikkat edilecek üç şey, kaydır.\n\n{E} #takas #güvenlitopluluk"),
 ]),
 ("Buluş ve büyü", "Gruba katılmaya ve etkinlik kurmaya çağır; ayı özetle.", [
  ("sokak", "Tek dokunuş ve mahallen yanında", "Reels (film kesiti)", "katil", "", f"Tek dokunuş ve mahallen yanında.\n\nSemtindeki akran grubunu bul: aynı aylarda bebeği olan anneler tek yerde.\n\n{E} #birsokakötede"),
  ("takas", "Bir takas hikâyesi", "Gönderi (hareketli kart) + hikâye", "k2", "Gerçek ve izinli bir takas hikâyesi (iki cümle).", f"Bu ay elden ele geçenler: tulumlar, bir puset, bir kutu ahşap blok.\n\nSıradaki senin dolabından çıksın.\n\n{E} #takas #eldenele"),
  ("oner", "Ayın önerilenleri", "Kaydırmalı gönderi", None, "Gerçek veriden: ayın en çok önerilen üç başlığı. Uydurma liste paylaşma.", f"Bu ay mahallede en çok önerilenler.\n\nSenin listende ne var?\n\n{E} #deneyensöylesin"),
  ("mahalle", "Bizim mahallemiz vardı", "Gönderi (hareketli kart)", "k4", "", f"Bizim mahallemiz vardı; onun Annea'sı var.\n\nBu ay mahalleye katılan herkese hoş geldin.\n\n{E} #bizimmahalle"),
  ("park", "Kendi etkinliğini kur", "Reels (film kesiti)", "etkinlik", "", f"Etkinlik kurmak üç adım: yer, saat, davet.\n\nBu hafta sonu ilk buluşmanı sen başlat.\n\n{E} #haftasonuparkta"),
  ("arkadas", "Ana film (yatay)", "YouTube / web sitesi", "yatay", "", "YouTube açıklaması: \"Annea: annelerin buluşma noktası. Sor, paylaş, takas et, buluş. annea.app\""),
  ("guven", "Ayın özeti", "Kaydırmalı gönderi + ana film yeniden", "film", "Gerçek sayılar: katılan anne, takas, etkinlik. Sayı yoksa bu gönderiyi atla.", f"Bir ayda mahalle büyüdü.\n\nGelecek ay aynı seriler, yeni hikâyelerle sürüyor.\n\n{E} #bizimmahalle"),
 ]),
]

kapaklar = {a: kapak(f"{S}/{v[3]}.jpg") for a, v in GORSEL.items()}
bas = datetime.date(2026, 11, 30)
AY = ["", "Oca", "Şub", "Mar", "Nis", "May", "Haz", "Tem", "Ağu", "Eyl", "Eki", "Kas", "Ara"]
GUN = ["Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar"]
veri = {"seri": SERI, "gorsel": {a: {"ad": v[0], "dosya": v[1], "bicim": v[2], "kapak": kapaklar[a]} for a, v in GORSEL.items()}, "hafta": []}
for h, (ad, amac, gunler) in enumerate(HAFTA):
    L = []
    for g, (seri, baslik, bicim, gorsel, gereken, metin) in enumerate(gunler):
        d = bas + datetime.timedelta(days=h * 7 + g)
        L.append({"tarih": f"{d.day} {AY[d.month]}", "gun": GUN[g], "seri": seri, "baslik": baslik, "bicim": bicim, "gorsel": gorsel, "gereken": gereken, "metin": metin})
    veri["hafta"].append({"ad": ad, "amac": amac, "gunler": L})
sablon = open(f"{KOK}/docs/takvim_sablon.html", encoding="utf8").read()
open(f"{KOK}/docs/icerik-takvimi.html", "w", encoding="utf8").write(sablon.replace("/*VERI*/", json.dumps(veri, ensure_ascii=False)))
print("yazıldı", os.path.getsize(f"{KOK}/docs/icerik-takvimi.html") // 1024, "KB")
