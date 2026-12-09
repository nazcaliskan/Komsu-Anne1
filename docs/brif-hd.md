# Annea reklam filmi — HD yeniden üretim brifi (Aşama 2)

"Bizim mahallemiz vardı; onun Annea'sı var." · 34,0 sn · 60 fps · 2040 kare · tek kesintisiz plan
Ana format 1080×1920 (9:16) · ikinci kurulum 1920×1080 (16:9, yeniden dizilim)

Kare = saniye × 60. Tabloların ilk sütunu kare, ikincisi saniyedir.

## 0. Kaynak incelemesi

Mesajdaki 464×832 / 30 fps dosyanın yolu boş geldi ve depoda o dosya yok.
İnceleme depodaki son sürümden yapıldı: `ses/zaman.py` (33,9 sn zaman çizelgesi),
`cikti/kontak_dikey.png` (34 karelik döküm) ve `cikti/sosyal/klip_*.mp4`.

Eski sürümden aynen kalanlar: sahne sırası, ekran metinleri, kart içerikleri,
tek çizgi fikri, kapanış kartı.
Bu brifte değişenler (yeni isteğe göre):

| Konu | Eski sürüm | Bu sürüm |
|---|---|---|
| Süre | 33,9 sn | 34,0 sn |
| Sahne başları | 0 · 1,6 · 4,8 · 7,2 · 10,0 · 14,4 · 19,3 · 24,8 · 30,6 · 32,1 | 0 · 2 · 5 · 7 · 10 · 14 · 19 · 25 · 27 · 31 |
| Zemin | `#FBF6F1` | `#F8F2EA` |
| Çizgi / pembe | `#FF8FA3` | `#FD999C` |
| Yeşil | `#5CBF9E` | `#62AE98` |
| Metin | `#3B2F2A` | `#524740` |
| Arayüz yazısı | Nunito + Karla | Outfit |
| S4 durakları | 4 durak + araba | 3 durak (kalpli 1, 2, 3), araba yok |
| S5 | Kâğıt çanta, düz figürler | Kraft paket, kurdele, dokulu el ve kollar |
| Seslendirme | 13 satır, kafiyeli | 9 satır (aşağıda) |
| Görünüm | Düz vektör, yumuşak gölge | Malzeme, tek ışık, mercek (bölüm 2) |

## 1. Sabitler

| Öğe | Değer |
|---|---|
| Krem zemin | `#F8F2EA` |
| Mint | `#62AE98` |
| Bebek pembesi (çizgi) | `#FD999C` |
| Pudra | `#FAD7D6` |
| Metin kahve | `#524740` (mint ve pembe zemin üstündeki yazılar da kahve) |
| Başlık ve slogan | DM Serif Display (`assets/fonts/DMSerifDisplay-Regular.ttf`) |
| Uygulama ekranı, küçük metin | Outfit (`assets/fonts/Outfit[wght].ttf`, dosyadan yüklenir) |
| Logo | `assets/marka/*.svg`; yalnızca taşınır, ölçeklenir, soldurulur, maskelenir |

Türkçe karakter denetimi: ğ ü ş ı ö ç İ Ğ Ü Ş Ö Ç ve "…", "·", "&", "'" her iki
yazı tipinde render edilip gözle kontrol edilir (Aşama 4 öncesi).

Yasak kelimeler ("köy", "devret", "bekleme listesi") hiçbir metinde yok; kurulumda
tüm ekran metinleri üzerinde otomatik arama yapılır.

## 2. Gerçekçilik kuralları (her sahnede aynı kod)

- **Işık:** tek yumuşak gün ışığı, sol üstten (yaklaşık 35° yükseklik). Her nesne
  için iki gölge: zemine değdiği yerde dar ve koyu temas gölgesi, ışığın tersine
  uzayan ve uzaklaştıkça yumuşayan düşen gölge. Gölge rengi sıcak kahve, siyah değil.
- **Malzeme:** yükseklik haritasından aydınlatma. Kraft: lif gürültüsü + kıvrım
  izleri. Saten kurdele: uzunlamasına dar parlama bandı. Örme tulum: ilmek deseni.
  Ahşap: damar ve derz. Piknik örtüsü: dokuma + hafif kırışıklık. Fincan: seramik
  parlaması, kahve yüzeyinde gök yansıması. Kiremit: sıra sıra bindirme.
- **Telefon:** 19,5:9 gövde, yuvarlatılmış metal çerçeve ve kenar parlaması, cam
  üstünde çapraz hafif yansıma, gövde altında temas gölgesi. Ekranda gerçek
  metinler; gri yer tutucu çubuk yok.
- **Mercek:** derinlik katmanlarına göre alan derinliği (odak düzlemi sahne içinde
  kayar), mahallede minyatür etkisi (üst ve alt bantta bulanıklık), alt kare
  örneklemeli hareket bulanıklığı (8 alt kare), 0,3–0,5 px genlikli düşük frekanslı
  el titremesi, hafif köşe kararması, ince gren, sıcak ton eğrisi.
- **Hareket:** yaylı sönümleme. Paket yere değince %6 ezilir, 14 karede toparlanır;
  kartlar %4 aşar; kurdele uçları 3 salınımda söner. Kamera hiç durmaz (en yavaş
  anında bile ~%0,3/sn itme + kayma).
- **İnsan:** yüz yok. Kol = kumaş (örgü ya da pamuk dokusu, dirsekte kıvrım, manşet),
  el sade ama parmak ayrımlı ve gölgeli. Profil resimleri düz illüstrasyon.
- **Çizgi:** tek ortak fonksiyon `cizgi(tuval, yol, kalinlik, t)`; kalınlık, uç
  yuvarlaklığı, iç parlama, zemine düşen gölge ve hareket bulanıklığı hep aynı
  koddan. Film boyunca kopmaz; sahneden sahneye yalnız yolu ve kalınlığı değişir.

## 3. Müzik ızgarası

100 BPM: vuruş 36 kare, ölçü 144 kare. 7,0 ve 31,0 anları ölçü başına düşsün diye
ızgara 12 kare erken başlar (film, ilk ölçünün içinde, tuş çınlarken açılır).

Ölçü başları (sn): 2,2 · 4,6 · 7,0 · 9,4 · 11,8 · 14,2 · 16,6 · 19,0 · 21,4 ·
23,8 · 26,2 · 28,6 · 31,0 · 33,4

## 4. Sahne sahne

### S1 · Harita — kare 0–120 (0,0–2,0)
| Kare | Sn | Görüntü | Ses |
|---|---|---|---|
| 0 | 0,00 | Hareket başlamış: yukarıdan pastel mahalle haritası (kabartmalı ada blokları, park, ince sokak gölgeleri), kamera yavaş itiyor | Keçe tuş + pad (ilk kareden) |
| 15 | 0,25 | Pembe pin haritaya konar, hafif esner; altında temas gölgesi | Pin vuruşu |
| 15 / 33 / 51 | 0,25 / 0,55 / 0,85 | Üç halka sırayla yayılır | Halka başına yumuşak "pıt" |
| 72 | 1,20 | Çizgi pinin ucundan doğar, aşağı kıvrılır | İnce hışırtı |
| 96–120 | 1,60–2,00 | Harita geriye düşüp bulanır; telefon alttan girer (102'den) | Yükselme sesi |

### S2 · Sor — kare 120–300 (2,0–5,0)
| Kare | Sn | Görüntü | Ses |
|---|---|---|---|
| 102–144 | 1,70–2,40 | Telefon yükselir, 144'te küçük aşmayla oturur. Ekran: "Soru sor" | Oturma tıkı |
| 132 | 2,20 | — | VO: "Gece üçte aklına takılanı sor." (ölçü başı) |
| 132–150 | 2,20–2,50 | Çizgi ekrana girer, yazı alanının odak çizgisi olur | Küçük tık |
| 150–204 | 2,50–3,40 | "Bebeğim gece uyumuyor…" harf harf (22 karakter), imleç yanıp söner | Harf başına tık (22) |
| 216 | 3,60 | Kart 1 ekrandan öne kalkar: **Elif** "Bizde beyaz gürültü işe yaradı." | VO: "Mahallendeki anneler cevaplasın."; kayma |
| 234 | 3,90 | Kart 2: **Zeynep** "Akşam banyosu mucize oldu." | Kayma |
| 252 | 4,20 | Kart 3: **Merve** "Geçecek, yalnız değilsin." Odak kartlara kayar, telefon hafif bulanır | Kayma |
| 276–300 | 4,60–5,00 | Kartlar yana açılır; ekran içeriği grup sayfasına kayar (aynı telefon) | Yumuşak geçiş (ölçü başı) |

### S3 · Katıl — kare 300–420 (5,0–7,0)
| Kare | Sn | Görüntü | Ses |
|---|---|---|---|
| 300 | 5,00 | Grup sayfası: "Beşiktaş · 0–6 ay anneleri", "Akran grubu · 128 anne", üye profil resimleri, çerçeveli "Gruba katıl" düğmesi | — |
| 312 | 5,20 | Kamera düğmeye yaklaşmaya başlar | VO: "Tek dokunuşla grubuna katıl." |
| 336–366 | 5,60–6,10 | Çizgi düğmeye akar, soldan sağa doldurur | Yükselen dolma sesi |
| 372 | 6,20 | Dokunuş: halka, düğme hafif basılır | Tık + onay sesi |
| 378 | 6,30 | "Hoş geldin!" kartı aşmayla belirir | Kart sesi |
| 396–420 | 6,60–7,00 | Kamera ekranın içinden geçer (cam katmanı, ışık parlaması, sonra açılır) | Esinti |

### S4 · Mahalle — kare 420–600 (7,0–10,0)
| Kare | Sn | Görüntü | Ses |
|---|---|---|---|
| 420 | 7,00 | Maket mahalle: kiremit çatılar, hacimli ağaçlar, sokak gölgeleri, minyatür bulanıklığı. Kamera iner | Hafif vuruş girer (ölçü başı) |
| 456–564 | 7,60–9,40 | Çizgi sokaklardan evden eve rota çizer, köşeleri döner | Çizim sesi |
| 480 / 510 / 540 | 8,00 / 8,50 / 9,00 | Üç durakta kalpli sayı rozetleri: 1, 2, 3 (aşmayla) | Rozet başına tık |
| 564 | 9,40 | Rota mint pinde biter; halka | Pin sesi (ölçü başı) |
| 576–600 | 9,60–10,00 | Kamera pinin yanındaki kapıya alçalır, odak eşiğe kayar | Esinti kuyruğu |

### S5 · Elden ele — kare 600–840 (10,0–14,0) · gerçekçilik örneği
| Kare | Sn | Görüntü | Ses |
|---|---|---|---|
| 600 | 10,00 | Kapı eşiği: ahşap zemin, paspas, arkada bulanık kapı. Kraft paket yukarıdan iniyor | Kâğıt hışırtısı |
| 624 | 10,40 | — | VO: "Küçülen tulum, bir sokak ötedeki bebeğe." |
| 636 | 10,60 | Paket yere değer: ezilir, toparlanır; temas gölgesi koyulaşır | Yumuşak vuruş; müzikte küçük yükseliş |
| 654–690 | 10,90–11,50 | Çizgi paketi enine ve boyuna sarar | Kurdele sürtünmesi |
| 690–708 | 11,50–11,80 | Fiyonk bağlanır, 708'de sıkılaşır; uçları sallanır, satende parlama | Kurdele "fıt" (ölçü başı) |
| 714–762 | 11,90–12,70 | Soldan örgü kollu bir el paketi uzatır; sağdan pamuk kollu el karşılar | Kumaş hışırtısı |
| 762 | 12,70 | Paket el değiştirir, hafifçe çöker | Kâğıt sesi |
| 780–804 | 13,00–13,40 | Kapak aralanır; içinden çizgili (mint–krem) örme bebek tulumu görünür | Kâğıt açılması |
| 798 | 13,30 | Bildirim yukarıdan iner: "Annea · Çok yakıştı, teşekkürler!" | Bildirim sesi |
| 822–840 | 13,70–14,00 | Sahne geriye bulanır; kurdele çözülüp yeniden çizgi olur, yukarı çıkar | Yumuşak geçiş |

### S6 · Buluş — kare 840–1140 (14,0–19,0)
| Kare | Sn | Görüntü | Ses |
|---|---|---|---|
| 840 | 14,00 | Parkta yukarıdan: çim, pembe–krem kareli piknik örtüsü, iki kahve fincanı, oyuncaklar, bir çocuk resmi. Ağaç gölgeleri kıpırdar | Kuş ve uzak çocuk sesi (sahne boyunca, kısık) |
| 852–900 | 14,20–15,00 | Çizgi iki ağaç arasında gerilip flama ipi olur; flamalar sırayla açılır | İp gerilmesi + küçük "pıt"lar |
| 864 | 14,40 | — | VO: "Cumartesi parkta kahve var." |
| 894 | 14,90 | Etkinlik kartı alttan aşmayla yükselir: "CMT 10.30 · Parkta kahve & oyun · Beşiktaş · mahalle parkı · 8 anne katılıyor", çerçeveli "Katılıyorum" | Kart kayması |
| 996 | 16,60 | "Katılıyorum"a dokunulur; düğme dolar (996–1014) | Tık + onay (ölçü başı) |
| 1014 | 16,90 | Sayı 8 → 9; yeni profil resmi eklenir | Küçük çıt |
| 1032 | 17,20 | Örtüye yeni bir oyuncak konar (zıplar, oturur) | Yumuşak tok |
| 1050 | 17,50 | Bir çift örme patik konar | Yumuşak tok |
| 1116–1140 | 18,60–19,00 | Park bulanıp kreme açılır; flama ipi çözülüp çizgi olur | Yumuşak geçiş |

### S7 · Mahalleden öneri — kare 1140–1500 (19,0–25,0)
| Kare | Sn | Görüntü | Ses |
|---|---|---|---|
| 1140 | 19,00 | Krem zemin (kâğıt dokusu, yumuşak ışık geçişi). Çizgi yukarıdan inmeye başlar | (ölçü başı) |
| 1164 | 19,40 | — | VO: "Kreşi, doktoru, kremi anneler önersin." |
| 1176 | 19,60 | Kart 1 açılır: **Kreş** · 3 anne önerdi | Kayma |
| 1212 | 20,20 | Kart 2: **Çocuk doktoru** · 5 anne önerdi | Kayma |
| 1248 | 20,80 | Kart 3: **Pişik kremi** · 7 anne önerdi | Kayma |
| 1284–1344 | 21,40–22,40 | Çizgi yukarı kıvrılır, kalkan çizer; içinde onay işareti | Çizim sesi (ölçü başı) |
| 1344 / 1362 | 22,40 / 22,70 | "Doğrulanmış anneler" / "Güvenli, denetlenen topluluk" | Yumuşak tık |
| 1380 / 1392 / 1404 | 23,00 / 23,20 / 23,40 | Her kartın köşesine "Doğrulanmış anne" rozeti düşer | Rozet tıkı ×3 |
| 1470–1500 | 24,50–25,00 | Kartlar ve kalkan solar; çizgi sola toplanır | Yumuşak geçiş |

Kart açılış kareleri seslendirmedeki "Kreşi / doktoru / kremi" kelimelerine
kilitlenir (Aşama 3'te kesinleşir).

### S8 · Slogan 1 — kare 1500–1620 (25,0–27,0)
| Kare | Sn | Görüntü | Ses |
|---|---|---|---|
| 1512 | 25,20 | "Bebeğin **sosyal** büyüsün." kelime kelime oturur ("sosyal" pembe, DM Serif) | VO: "Bebeğin sosyal büyüsün." |
| 1572–1596 | 26,20–26,60 | Çizgi "büyüsün"ün altını çizer | Çizim sesi (ölçü başı) |
| 1608–1620 | 26,80–27,00 | Yazı solar; çizgi yukarı kalkar | — |

### S9 · Slogan 2 — kare 1620–1860 (27,0–31,0)
| Kare | Sn | Görüntü | Ses |
|---|---|---|---|
| 1620–1680 | 27,00–28,00 | Çizgi bir sıra küçük ev çizer (5 ev, çatı–duvar tek hat) | Çizim sesi |
| 1644 | 27,40 | "Bizim mahallemiz vardı;" kelime kelime | VO: "Bizim mahallemiz vardı; onun Annea'sı var." |
| 1716–1752 | 28,60–29,20 | Evler ortaya toplanır, iki pine dönüşür (pembe ve mint) | Toplanma sesi (ölçü başı) |
| ~1740–1812 | ~29,0–30,2 | "onun **Annea'sı** var." ("Annea'sı" mint; çizgi altını pembe çizer) | Kelime tıkları |
| 1836–1860 | 30,60–31,00 | Nefes: yazı solar, iki pin asılı kalır, kamera çok yavaş | Müzik susar, yalnız kuyruk |

Kelime kareleri kayıttan ölçülür; "onun" satırı sesin o kelimesine oturur.

### S10 · Kapanış — kare 1860–2040 (31,0–34,0)
| Kare | Sn | Görüntü | Ses |
|---|---|---|---|
| 1860 | 31,00 | Vuruş: iki pin birbirine yaslanır, kalp tamamlanır (resmî ikon), hafif esneme | Dolu sıcak Fa majör akoru (ölçü başı) |
| 1872–1896 | 31,20–31,60 | "Annea" yazısı (resmî yazı dosyası) soldan sağa maskeyle açılır | VO 31,40: "Annea. Annelik, birlikte daha kolay." |
| 1914 | 31,90 | "Annelik, birlikte daha kolay." | — |
| 1932 / 1941 / 1950 / 1959 | 32,20 / 32,35 / 32,50 / 32,65 | Etiketler sırayla: Sor · Paylaş · Takas et · Buluş | Etiket başına tık |
| 1974 | 32,90 | "Hemen katıl" düğmesi (pembe zemin, kahve yazı) | Yumuşak tık |
| 1986 | 33,10 | annea.app | — |
| 1986–2040 | 33,10–34,00 | Kart yaşar: ışık nefes alır, kamera hafif iter; son 12 karede ses kısılır | Akorun kuyruğu |

## 5. Seslendirme (Aşama 3'te kilitlendi)

ElevenLabs, ses: **Ezgi** ("Ezgi - Cute", Türkçe, `XjxV2uE0ZjxxzwMtx4Zx`).
Metnin tamamı tek istekte. İlk tur (`eleven_multilingual_v2`, kayıt 1–2) düz
bulundu; ikinci turda `eleven_v3` ve satır başı ton yönergeleriyle (neşeli,
gülümseyen, sıcak) 2 kayıt daha alındı (kayıt 3–4). Yazıya dökerek denetim:
kayıt 3'te iki kelime şüpheli ("sokak ötedeki", "büyüsün"), **kayıt 4 kelimesi
kelimesine doğru ve seçildi**.

Satırlar kayıttaki sessizliklerden kesilip aşağıdaki anlara oturtuldu; iz
−16,0 LUFS, tepe −2,5 dBFS. Dosyalar: `cikti/ses/hd_seslendirme.mp3` (filmdeki
yerleşim), `hd_ezgi_pozitif_ham.mp3` (ham kayıt 4), `kilit_hd.json` (kelime kareleri).

| # | Satır | Başlar | Biter | Kelime kareleri |
|---|---|---|---|---|
| 1 | "Gece üçte aklına takılanı sor." | 1,60 | 3,26 | Gece 96 · üçte 115 · aklına 136 · takılanı 159 · sor 183 |
| 2 | "Mahallendeki anneler cevaplasın." | 3,45 | 5,26 | Mahallendeki 207 · anneler 252 · cevaplasın 276 |
| 3 | "Tek dokunuşla grubuna katıl." | 5,40 | 6,92 | Tek 324 · dokunuşla 339 · grubuna 373 · katıl 398 |
| 4 | "Küçülen tulum, bir sokak ötedeki bebeğe." | 10,40 | 12,73 | Küçülen 624 · tulum 654 · bir 680 · sokak 695 · ötedeki 718 · bebeğe 740 |
| 5 | "Cumartesi parkta kahve var." | 14,40 | 16,05 | Cumartesi 864 · parkta 899 · kahve 928 · var 946 |
| 6 | "Kreşi, doktoru, kremi anneler önersin." | 19,40 | 22,21 | Kreşi 1164 · doktoru 1213 · kremi 1245 · anneler 1276 · önersin 1300 |
| 7 | "Bebeğin sosyal büyüsün." | 25,20 | 26,61 | Bebeğin 1512 · sosyal 1541 · büyüsün 1570 |
| 8 | "Bizim mahallemiz vardı; onun Annea'sı var." | 27,40 | 30,27 | Bizim 1644 · mahallemiz 1661 · vardı 1697 · onun 1743 · Annea'sı 1766 · var 1803 |
| 9a | "Annea." | 31,10 | 31,60 | Annea 1866 |
| 9b | "Annelik, birlikte daha kolay." | 31,75 | 33,46 | Annelik 1905 · birlikte 1948 · daha 1974 · kolay 1996 |

Kelime kareleri ±6 kare hassasiyetle ölçüldü (yazıya döküm); kart ve yazı
eşlemesi için yeterli.

Kayda göre taslaktan sapmalar (sahne sınırları değişmedi):

- Satır 1, 1,4 sn'ye sığmadı (1,66 sn). 2,2 yerine **1,60**'ta başlıyor: pin
  halkaları sönerken, telefon yükselirken.
- Satır 2 3,6 → **3,45**; satır 3 5,2 → **5,40**.
- 9. satır "Annea." (31,10, vuruşun hemen ardı) ve "Annelik, birlikte daha
  kolay." (31,75) olarak iki parça; 33,46'da bitiyor.

Sese kilitlenen ekran olayları (bölüm 4 tablolarındaki değerlerin yerini alır):

| Olay | Eski kare | Yeni kare | Bağlandığı kelime |
|---|---|---|---|
| S3 çizgi düğmeyi doldurur | 336–366 | 360–390 | "grubuna" 373 |
| S3 dokunuş | 372 | 398 | "katıl" |
| S3 "Hoş geldin!" | 378 | 404 | — |
| S3 ekranın içinden geçiş | 396–420 | 408–428 | — |
| S7 kart 1 / 2 / 3 | 1176 / 1212 / 1248 | 1164 / 1213 / 1245 | "Kreşi" / "doktoru" / "kremi" |
| S7 çizgi kalkana kıvrılır | 1284–1344 | 1300–1350 | "önersin" bitince |
| S8 "Bebeğin" / "sosyal" / "büyüsün." | — | 1512 / 1541 / 1570 | aynı kelimeler |
| S8 "büyüsün" altı çizilir | 1572–1596 | 1578–1602 | — |
| S9 "Bizim" / "mahallemiz" / "vardı;" | — | 1644 / 1661 / 1697 | aynı kelimeler |
| S9 evler iki pine toplanır | 1716–1752 | 1710–1743 | "onun"dan önce |
| S9 "onun" / "Annea'sı" / "var." | — | 1743 / 1766 / 1803 | aynı kelimeler |
| S9 "Annea'sı" altı çizilir | — | 1778–1802 | — |
| S10 "Annea" yazısı açılır | 1872–1896 | 1866–1890 | "Annea" |
| S10 "Annelik, birlikte daha kolay." | 1914 | 1905 | "Annelik" |
| S10 etiketler | 1932–1959 | 1950 / 1962 / 1974 / 1986 | — |
| S10 "Hemen katıl" / annea.app | 1974 / 1986 | 1998 / 2007 | — |

## 6. Müzik ve efekt

**Müzik** (kodla sentez): Fa majör, 100 BPM. 0,0'dan keçe tuşlar + yumuşak pad;
7,0'da hafif vuruş (fırça + yumuşak kick); 10,6'da (paket) küçük yükseliş;
30,6'da nefes; 31,0'da dolu Fa majör akoru, kapanışın altında çınlar. Ton
yetişkin ve sıcak: çan, ksilofon, ıslık yok.

**Efekt:** her tablo satırının sesi var. Harf tıkları ve rozet tıkları tek tek
yerleştirilir. Kaynak: ElevenLabs ses efekti üretimi (karar verildi).

**Miks:** seslendirme −16 LUFS; müzik her kelimenin en az 12 dB altında (yan
zincir); ana çıkış −14 LUFS / −1,25 dBTP. Ölçüm raporu teslimle birlikte gelir.

## 7. 16:9 yeniden dizilim (1920×1080)

Aynı zaman çizelgesi, ayrı kompozisyon; kırpma yok.

- **S1, S4:** harita ve mahalle yatayda genişler; pin sol üçte birde, rota soldan
  sağa akar, mint pin sağ üçte birde.
- **S2, S3:** telefon solda (kare yüksekliğinin ~%88'i); cevap kartları ve
  "Hoş geldin!" sağdaki boşluğa, derinlikte açılır.
- **S5:** paket ortada; eller iki yandan tam genişlikte girer; bildirim sağ üstte.
- **S6:** örtü solda, etkinlik kartı sağda; flama ipi tüm genişliği geçer.
- **S7:** üç kart yan yana; çizgi soldan sağa ilerler; kalkan ve başlık üstte ortada.
- **S8, S9:** sloganlar tek satır, ortada; ev sırası 7 eve çıkar.
- **S10:** logo ve slogan solda, etiketler + düğme + adres sağda.

## 8. Teslim listesi

1. `annea_9x16.mp4` (1080×1920, 60 fps, H.264 + AAC) ve `annea_16x9.mp4` (1920×1080)
2. Ayrı ses kanalları: seslendirme, müzik, efekt, ana miks (48 kHz WAV)
3. Dört kısa kesit (9:16): soru sor (S1–S3), elden ele (S4–S5), buluşma (S6),
   mahalleden öneri (S7), her biri kapanış kartıyla
4. Kare dökümü (her iki format) ve ses ölçüm raporu

## 9. Onay bekleyen noktalar

1. **Logo rengi.** Depodaki resmî SVG mercan `#E8705A` ve adaçayı `#5F7F6A`.
   Film paleti pembe `#FD999C` ve mint `#62AE98`. Eski sürümde logo pembe–mint
   görünüyordu, yani rengi değiştirilmişti; yeni kural bunu yasaklıyor. Pembe–mint
   resmî bir logo dosyası varsa o kullanılmalı; yoksa logo kendi renginde kalır ve
   S10'da pembe çizgi logoya soldurma + maskeyle geçer.
2. **Seslendirme metni.** Eski sürümün metni 13 satır ve kafiyeliydi ("Aklına
   takılan her şey… bir sokak ötede cevabını bulur…"). Bu brif, yeni sahne
   saniyelerine göre yazılmış 9 satırlık taslağı esas alıyor.
3. **Efekt kaynağı.** Karar verildi: efektler ElevenLabs'ten.
4. **Eski film dosyası.** 464×832 dosya ulaşmadı; referans depodaki 33,9 sn sürüm.
