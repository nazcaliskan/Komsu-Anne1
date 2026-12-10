"""Yeni reels seslendirmeleri: Eda Atlas, tek nefeste, kesilmeden. Cümle başları hizalamadan alınır."""
import json, base64, urllib.request, sys, os, re
KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SES = "mBUB5zYuPwfVE6DTcEjf"   # Eda Atlas (kullanıcının seçtiği ses); beğenilen kayıttaki ayarlar
METIN = {
    "gece": "Saat gece üç. Bebek uyumuyor… ben de. Mahalleye yazdım: uyanık olan var mı? Üç anne cevap verdi. Meğer sokağın yarısı ayaktaymış.",
    "liste": "Bu hafta bakıcı lazım, temizlik lazım, bir de doğum günü pastası. Eskiden üçü için üç gün arardım. Bu sefer mahalleye tek mesaj attım. Akşama liste bitmişti.",
    "bakici": "Bakıcıyı internetten bulmadım. İki sokak öteden buldum. Elif söyledi; kızına iki yıldır o bakıyor. Tanımadığım birinin beş yıldızı mı, komşumun sözü mü? Ben komşuma güvenirim.",
    "tulum": "Bu tulum üç bebek büyüttü. Önce Defne giydi, sonra Can. Şimdi sıra bizde. Küçülünce de bir sokak öteye gidecek. Bizim mahallede hiçbir şey dolapta beklemiyor.",
    "kahve": "Doğumdan sonra en çok neyi özledim, biliyor musun? Biriyle oturup sıcak kahve içmeyi. Cumartesi parkta dokuz anneydik. Kahve yine soğudu… ama bu sefer gülmekten.",
    "soz": "Annelik tek kişilik bir iş değil. Hiç olmadı. Soracak biri, emanet edecek biri, kahve içecek biri lazım. Bizim mahallemiz vardı. Onun Annea'sı var.",
    "imza": "Annea. Annelik, birlikte daha kolay.",
}
def uret(ad, tohum):
    body = {"text": METIN[ad], "model_id": "eleven_multilingual_v2", "seed": tohum, "language_code": "tr", "voice_settings": {"stability": 0.4, "similarity_boost": 0.8, "style": 0.35, "use_speaker_boost": True, "speed": 1.0}}
    req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{SES}/with-timestamps?output_format=mp3_44100_192", json.dumps(body).encode(), {"Content-Type": "application/json", "xi-api-key": "proxy-injected"})
    d = json.load(urllib.request.urlopen(req, timeout=180)); a = d["alignment"]
    open(f"{KOK}/ses/vo_r2/{ad}_{tohum}.mp3", "wb").write(base64.b64decode(d["audio_base64"]))
    # kelime zamanları
    kel = []; bas = None; s = ""
    for ch, t0, t1 in zip(a["characters"], a["character_start_times_seconds"], a["character_end_times_seconds"]):
        if ch.isspace():
            if s: kel.append((s, round(bas, 3), round(son, 3))); s = ""; bas = None
        else:
            if bas is None: bas = t0
            s += ch; son = t1
    if s: kel.append((s, round(bas, 3), round(son, 3)))
    json.dump({"metin": METIN[ad], "kelimeler": kel, "sure": a["character_end_times_seconds"][-1]}, open(f"{KOK}/ses/vo_r2/{ad}_{tohum}.json", "w"), ensure_ascii=False)
    print(ad, tohum, round(a["character_end_times_seconds"][-1], 2), flush=True)
if __name__ == "__main__":
    for ad in (sys.argv[2:] or METIN): uret(ad, int(sys.argv[1]))
