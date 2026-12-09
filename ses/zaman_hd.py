"""HD sürümün tek zaman çizelgesi (saniye). Ses ve görüntü aynı sabitleri kullanır.
Seslendirme anları kayıttan ölçülüp kilitlendi (vo_hd_kur.py -> cikti/ses/kilit_hd.json)."""
FPS = 60
SURE = 34.0
BPM = 100
VURUS = 60 / BPM
OLCU = 4 * VURUS
IZGARA = -0.2                     # ölçü başları: IZGARA + n*OLCU -> 2.2, 4.6, 7.0 ... 31.0

SAHNE = {"S1": 0.0, "S2": 2.0, "S3": 5.0, "S4": 7.0, "S5": 10.0, "S6": 14.0, "S7": 19.0, "S8": 25.0, "S9": 27.0, "S10": 31.0}

# Seçilen kayıt: ezgi_4 (eleven_v3, pozitif ton yönergeli). Her bölüt: kayıttaki (baş, son) sn,
# filmdeki başlangıç sn, kelimeler (kayıttaki sn). Bölüt sınırları sessizlikten, kelimeler yazıya dökümden ölçüldü.
VO_KAYIT = 4
VO = [
    ((0.05, 1.71), 1.60, [("Gece", 0.05), ("üçte", 0.36), ("aklına", 0.72), ("takılanı", 1.10), ("sor.", 1.50)]),
    ((2.65, 4.46), 3.45, [("Mahallendeki", 2.65), ("anneler", 3.40), ("cevaplasın.", 3.80)]),
    ((5.55, 7.07), 5.40, [("Tek", 5.55), ("dokunuşla", 5.80), ("grubuna", 6.36), ("katıl.", 6.78)]),
    ((8.22, 10.55), 10.40, [("Küçülen", 8.22), ("tulum,", 8.72), ("bir", 9.16), ("sokak", 9.40), ("ötedeki", 9.78), ("bebeğe.", 10.16)]),
    ((11.69, 13.34), 14.40, [("Cumartesi", 11.69), ("parkta", 12.28), ("kahve", 12.76), ("var.", 13.06)]),
    ((14.13, 16.94), 19.40, [("Kreşi,", 14.13), ("doktoru,", 14.94), ("kremi", 15.48), ("anneler", 16.00), ("önersin.", 16.40)]),
    ((17.58, 18.99), 25.20, [("Bebeğin", 17.58), ("sosyal", 18.06), ("büyüsün.", 18.54)]),
    ((19.59, 22.46), 27.40, [("Bizim", 19.59), ("mahallemiz", 19.88), ("vardı;", 20.48), ("onun", 21.24), ("Annea'sı", 21.62), ("var.", 22.24)]),
    ((23.14, 23.64), 31.10, [("Annea.", 23.14)]),
    ((24.25, 25.96), 31.75, [("Annelik,", 24.25), ("birlikte", 24.96), ("daha", 25.40), ("kolay.", 25.76)]),
]
