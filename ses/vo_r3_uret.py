"""Reels seslendirmesi, ifadeli sürüm: Eda Atlas + eleven_v3, duygu yönergeleriyle, tek nefeste.
Kelime anları kayıttan (Whisper) ölçülür; kelime sayısı metinle tutmazsa kayıt reddedilir."""
import json, urllib.request, sys, os, subprocess, re, numpy as np
KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EDA, AHU = "mBUB5zYuPwfVE6DTcEjf", "xyqF3vGMQlPk3e7yA4DI"
sys.path.insert(0, f"{KOK}/ses"); from vo_r2_uret import METIN
YON = {
    "gece": "[whispering softly, exhausted but amused, 3 am] Saat gece üç. Bebek uyumuyor… [tired little laugh] ben de. [hopeful] Mahalleye yazdım: uyanık olan var mı? [delighted, touched] Üç anne cevap verdi. [laughing warmly] Meğer sokağın yarısı ayaktaymış.",
    "liste": "[overwhelmed, half laughing] Bu hafta bakıcı lazım, temizlik lazım, bir de doğum günü pastası. [exasperated sigh] Eskiden üçü için üç gün arardım. [excited, bright] Bu sefer mahalleye tek mesaj attım. [joyful, relieved laugh] Akşama liste bitmişti.",
    "bakici": "[confiding, heartfelt] Bakıcıyı internetten bulmadım. [smiling warmly] İki sokak öteden buldum. [relieved, tender] Elif söyledi; kızına iki yıldır o bakıyor. [wondering aloud] Tanımadığım birinin beş yıldızı mı, komşumun sözü mü? [deeply sure, warm] Ben komşuma güvenirim.",
    "tulum": "[fond, nostalgic smile] Bu tulum üç bebek büyüttü. [playful, delighted] Önce Defne giydi, sonra Can. [excited, happy] Şimdi sıra bizde. [tender] Küçülünce de bir sokak öteye gidecek. [proud, glowing] Bizim mahallede hiçbir şey dolapta beklemiyor.",
    "kahve": "[intimate, smiling, to a close friend] Doğumdan sonra en çok neyi özledim, biliyor musun? [longing sigh] Biriyle oturup sıcak kahve içmeyi. [lighting up, joyful] Cumartesi parkta dokuz anneydik. Kahve yine soğudu… [bursting into warm laughter] ama bu sefer gülmekten.",
    "soz": "[quiet, heartfelt, sincere] Annelik tek kişilik bir iş değil. [softly, with feeling] Hiç olmadı. [warm, yearning] Soracak biri, emanet edecek biri, kahve içecek biri lazım. [nostalgic, tender] Bizim mahallemiz vardı. [hopeful, smiling through emotion] Onun Annea'sı var.",
    "imza": "[cheerful, warm, smiling] Annea. Annelik, birlikte daha kolay.",
}
_M = None
def kelimeler(yol):
    global _M
    from faster_whisper import WhisperModel
    _M = _M or WhisperModel("medium", device="cpu", compute_type="int8")
    a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", yol, "-f", "f32le", "-ac", "1", "-ar", "16000", "-"], capture_output=True).stdout, np.float32)
    seg, _ = _M.transcribe(a, language="tr", beam_size=5, word_timestamps=True)
    k = []
    for s in seg:
        for w in s.words:
            m = w.word.strip()
            if m.startswith("'") and k: k[-1] = (k[-1][0] + m, k[-1][1], round(w.end, 3))     # "Bakıcı 'yı" tek kelime
            else: k.append((m, round(w.start, 3), round(w.end, 3)))
    return k, len(a) / 16000
def uret(ad, tohum):
    body = {"text": YON[ad], "model_id": "eleven_v3", "language_code": "tr", "seed": tohum, "voice_settings": {"stability": 0.0 if ad != "imza" else 0.5, "similarity_boost": 0.8}}
    req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{AHU if ad == 'imza' else EDA}?output_format=mp3_44100_192", json.dumps(body).encode(), {"Content-Type": "application/json", "xi-api-key": "proxy-injected"})
    yol = f"{KOK}/ses/vo_r2/{ad}_{tohum}.mp3"; open(yol, "wb").write(urllib.request.urlopen(req, timeout=240).read())
    kel, sure = kelimeler(yol); hedef = METIN[ad].split()
    tamam = len(kel) == len(hedef)
    json.dump({"metin": METIN[ad], "kelimeler": kel, "sure": kel[-1][2] if kel else sure, "tamam": tamam}, open(yol[:-3] + "json", "w"), ensure_ascii=False)
    print(ad, tohum, "OK " if tamam else f"KELİME SAYISI {len(kel)}/{len(hedef)}", round(sure, 2), "|", " ".join(k[0] for k in kel), flush=True)
if __name__ == "__main__":
    for ad in sys.argv[2:]: uret(ad, int(sys.argv[1]))
