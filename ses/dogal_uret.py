"""Doğal ortam ve hareket sesleri (ElevenLabs ses efekti üretimi). Sentez tık/çan yerine kullanılır."""
import json, urllib.request, sys, os
KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SES = {
    "gece_ortam": ("Quiet summer night outside an apartment window at 3 am: soft crickets, very distant single dog bark, faint night air, calm, no music, no voices", 12),
    "saat": ("Soft bedside clock ticking in a quiet bedroom at night, close and gentle", 6),
    "mesaj": ("Single soft thumb tap on a phone screen sending a message, tiny muted pop, natural, close mic", 1),
    "klavye": ("Thumbs typing quickly on a phone touchscreen, soft muted taps, no keyboard clicks sound effects", 2),
    "park": ("Sunny morning in a small neighbourhood park: birdsong, light breeze in trees, distant happy toddlers playing, no music", 12),
    "fincan": ("A ceramic coffee cup gently set down on a saucer, single soft clink", 1),
    "kahkaha": ("A small group of women laughing warmly together outdoors, genuine and soft, short", 3),
    "kalem": ("Pen ticking a checkbox on paper, single short felt-tip check mark stroke", 1),
    "kagit": ("A sheet of notebook paper slid onto a wooden table, soft", 1),
    "kumas": ("Soft cotton baby clothes being folded and handed over, gentle fabric rustle", 2),
    "ev_ortam": ("Calm quiet living room in the daytime, soft room tone, faint birds outside the window, no music, no voices", 12),
    "kapi": ("Gentle friendly knock on a wooden apartment door, two soft knocks", 1),
}
def uret(ad):
    istem, sure = SES[ad]
    body = {"text": istem, "duration_seconds": sure, "prompt_influence": 0.5}
    req = urllib.request.Request("https://api.elevenlabs.io/v1/sound-generation?output_format=mp3_44100_192", json.dumps(body).encode(), {"Content-Type": "application/json", "xi-api-key": "proxy-injected"})
    try: open(f"{KOK}/ses/dogal/{ad}.mp3", "wb").write(urllib.request.urlopen(req, timeout=240).read()); print(ad, "tamam", flush=True)
    except urllib.error.HTTPError as e: print(ad, "HATA", e.code, e.read()[:300]); raise SystemExit(1)
if __name__ == "__main__":
    for ad in (sys.argv[1:] or SES): uret(ad)
