"""HD sürüm seslendirmesi: ElevenLabs, Ezgi, tüm metin tek istekte, karakter zaman damgalı.
Anahtar ortamın ağ vekili tarafından eklenir; burada tutulmaz."""
import sys, json, base64, urllib.request, os
SATIRLAR = ["Gece üçte aklına takılanı sor.", "Mahallendeki anneler cevaplasın.", "Tek dokunuşla grubuna katıl.",
            "Küçülen tulum, bir sokak ötedeki bebeğe.", "Cumartesi parkta kahve var.",
            "Kreşi, doktoru, kremi anneler önersin.", "Bebeğin sosyal büyüsün.",
            "Bizim mahallemiz vardı; onun Annea'sı var.", "Annea. Annelik, birlikte daha kolay."]
EZGI = "XjxV2uE0ZjxxzwMtx4Zx"
EDA = "mBUB5zYuPwfVE6DTcEjf"      # Eda Atlas - Smooth, Clear and Balanced (seçilen ses)
KLASOR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "vo_hd")
# v3 için ton yönergeleri: köşeli etiketler okunmaz, tonu yönlendirir (daha pozitif, gülümseyen anlatım).
ETIKET = ["[cheerful, smiling]", "[warm, upbeat]", "[bright, inviting]", "[happy, tender]", "[cheerful, excited]",
          "[friendly, upbeat]", "[joyful, smiling]", "[warm, proud, smiling]", "[happy, bright]"]
def uret(seed, v3=False, ses=EDA, ad="eda"):
    metin = ' <break time="0.6s" /> '.join(SATIRLAR)
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{ses}/with-timestamps?output_format=mp3_44100_192"
    body = {"text": metin, "model_id": "eleven_multilingual_v2", "language_code": "tr", "seed": seed,
            "voice_settings": {"stability": 0.4, "similarity_boost": 0.8, "style": 0.35, "use_speaker_boost": True, "speed": 1.0}}
    if v3:
        body.update(text="\n\n".join(f"{e} {x}" for e, x in zip(ETIKET, SATIRLAR)), model_id="eleven_v3",
                    voice_settings={"stability": 0.5, "similarity_boost": 0.8})
    req = urllib.request.Request(url, json.dumps(body).encode(), {"Content-Type": "application/json", "xi-api-key": "proxy-injected"})
    try:
        d = json.load(urllib.request.urlopen(req, timeout=180))
    except urllib.error.HTTPError as e:
        print(seed, "HATA", e.code, e.read()[:400].decode("utf8", "replace")); return
    open(f"{KLASOR}/{ad}_{seed}.mp3", "wb").write(base64.b64decode(d["audio_base64"]))
    json.dump(d["alignment"], open(f"{KLASOR}/{ad}_{seed}.json", "w"), ensure_ascii=False)
    print(seed, "tamam", round(d["alignment"]["character_end_times_seconds"][-1], 2), "sn")
if __name__ == "__main__":
    uret(int(sys.argv[1]), len(sys.argv) > 2 and sys.argv[2] == "v3")
