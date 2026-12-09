"""HD sürümün tek zaman çizelgesi (saniye). Ses ve görüntü aynı sabitleri kullanır.
Seslendirme anları kayıttan ölçülüp kilitlendi (vo_hd_kur.py -> cikti/ses/kilit_hd.json)."""
FPS = 60
SURE = 34.0
BPM = 100
VURUS = 60 / BPM
OLCU = 4 * VURUS
IZGARA = -0.2                     # ölçü başları: IZGARA + n*OLCU -> 2.2, 4.6, 7.0 ... 31.0

SAHNE = {"S1": 0.0, "S2": 2.0, "S3": 5.0, "S4": 7.0, "S5": 10.0, "S6": 14.0, "S7": 19.0, "S8": 25.0, "S9": 27.0, "S10": 31.0}

# Ses: Eda Atlas (eleven_multilingual_v2). Her bölüt: kayıt no, kayıttaki (baş, son) sn, filmdeki başlangıç sn,
# kelimeler (kayıttaki sn). Bölüt sınırları sessizlikten, kelimeler yazıya dökümden ölçüldü.
VO_SES = "eda"
VO = [
    (3, (0.09, 2.03), 0.90, [("Gece", 0.09), ("üçte", 0.44), ("aklına", 0.82), ("takılanı", 1.30), ("sor.", 1.74)]),
    (3, (3.27, 5.44), 3.00, [("Mahallendeki", 3.27), ("anneler", 4.12), ("cevaplasın.", 4.64)]),
    (3, (6.45, 8.33), 5.30, [("Tek", 6.45), ("dokunuşla", 6.74), ("grubuna", 7.40), ("katıl.", 7.92)]),
    (3, (9.55, 12.74), 10.20, [("Küçülen", 9.55), ("tulum,", 10.10), ("bir", 10.83), ("sokak", 11.14), ("ötedeki", 11.76), ("bebeğe.", 12.30)]),
    (3, (14.25, 15.86), 14.40, [("Cumartesi", 14.25), ("parkta", 14.88), ("kahve", 15.34), ("var.", 15.72)]),
    (3, (16.86, 20.01), 19.40, [("Kreşi,", 16.86), ("doktoru,", 17.71), ("kremi", 18.54), ("anneler", 19.04), ("önersin.", 19.46)]),
    (3, (21.15, 22.52), 25.20, [("Bebeğin", 21.15), ("sosyal", 21.60), ("büyüsün.", 22.08)]),
    (3, (23.66, 26.77), 27.20, [("Bizim", 23.66), ("mahallemiz", 23.98), ("vardı;", 24.68), ("onun", 25.43), ("Annea'sı", 25.84), ("var.", 26.54)]),
    (2, (27.30, 27.84), 31.05, [("Annea.", 27.30)]),
    (2, (28.43, 30.38), 31.70, [("Annelik,", 28.43), ("birlikte", 29.27), ("daha", 29.68), ("kolay.", 30.04)]),
]
