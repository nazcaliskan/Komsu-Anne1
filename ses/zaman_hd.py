"""HD sürümün tek zaman çizelgesi (saniye). Ses ve görüntü aynı sabitleri kullanır.
Seslendirme anları kayıttan ölçülüp kilitlendi (vo_hd_kur.py -> cikti/ses/kilit_hd.json)."""
FPS = 60
SURE = 34.0
BPM = 100
VURUS = 60 / BPM
OLCU = 4 * VURUS
IZGARA = -0.2                     # ölçü başları: IZGARA + n*OLCU -> 2.2, 4.6, 7.0 ... 31.0

SAHNE = {"S1": 0.0, "S2": 2.0, "S3": 5.0, "S4": 7.0, "S5": 10.0, "S6": 14.0, "S7": 19.0, "S8": 25.0, "S9": 27.0, "S10": 31.0}

# (satır no, kayıt, kelime aralığı, başlangıç sn). Son satır iki parçaya bölünür.
VO = [
    (0, 1, None, 1.60),     # Gece üçte aklına takılanı sor.
    (1, 1, None, 3.50),     # Mahallendeki anneler cevaplasın.
    (2, 1, None, 5.35),     # Tek dokunuşla grubuna katıl.
    (3, 1, None, 10.40),    # Küçülen tulum, bir sokak ötedeki bebeğe.
    (4, 1, None, 14.40),    # Cumartesi parkta kahve var.
    (5, 1, None, 19.40),    # Kreşi, doktoru, kremi anneler önersin.
    (6, 1, None, 25.20),    # Bebeğin sosyal büyüsün.
    (7, 1, None, 27.40),    # Bizim mahallemiz vardı; onun Annea'sı var.
    (8, 2, (0, 1), 31.10),  # Annea.
    (8, 2, (1, 5), 31.75),  # Annelik, birlikte daha kolay.
]
