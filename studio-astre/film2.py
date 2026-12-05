"""Studio Astre – "Coming soon" teaser, RENKLİ BOYALI sürüm (12 sn, 1080×1920, 60 fps).
Renkli masalsı çayır; farklı renklerde, aynı deriden kılıflar uçurtma gibi süzülür; farklı giyinmiş kızlar iplerini tutar.
Kullanım: python3 film2.py onizleme t1 t2 … | kareler [başlangıç] | video"""
import math, os, subprocess, sys
import numpy as np, cv2
from multiprocessing import Pool
from PIL import Image, ImageDraw
import boya as B
from boya import W, H, paint, poly, hexc, spline, to_arr
import sade
from sade import pen_line, pen_text, pen_mask, pencil, PAL, MUREKKEP, TURKUAZ
from storyboard import cover, flora, Batch, FG_A
from karakter import place
from kiz import kiz3

FPS, SURE, HZ = 60, 12.0, 1150
KARE = '/tmp/claude-0/s/988086118650/scratchpad/kare2'
ss = lambda u: (lambda x: x * x * (3 - 2 * x))(min(1.0, max(0.0, u)))
seg = lambda t, a, b: min(1.0, max(0.0, (t - a) / (b - a)))
def back(u, s=1.7): u = min(1.0, max(0.0, u)) - 1; return u * u * ((s + 1) * u + s) + 1
Z = dict(kamera=(0, 4.6), yuru=(2.2, 4.6), kol=(4.8, 5.4), sari=(5.2, 8.4), etiket=(7.4, 8.2), yazi1=(8.3, 10.3), yazi2=(10.5, 11.3),
         kirp=((3.1, 3.22), (5.7, 5.82), (7.0, 7.12), (9.5, 9.62), (11.3, 11.42)))


# ───────── renkli dünya (bir kez boyanır) ─────────
def dunya():
    img = B.new(); r = np.random.default_rng(3)
    g = B.vgrad([(0, '#43B3C4'), (HZ * .4, '#8FD6CB'), (HZ * .72, '#FFE0B5'), (HZ, '#FFA9B4'), (H, '#FFA9B4')])
    img[:] = g * (1 + .05 * B.STREAKS[0] + .06 * B.BLOTCH)[..., None]
    for cx, cy, w, col, al in [(230, 250, 330, '#FFF6E6', .85), (880, 420, 280, '#FFF6E6', .8), (560, 700, 380, '#FFD3D8', .7), (80, 880, 260, '#FFE9D2', .75), (1010, 930, 300, '#FFC4CF', .7)]:
        m = B.blank_mask(); d = ImageDraw.Draw(m)
        for k in range(7):
            ox = (k - 3) * w / 6; rr = w * (.20 - .022 * abs(k - 3)) * r.uniform(.8, 1.2)
            d.ellipse([cx + ox - rr * 1.5, cy - rr * .7, cx + ox + rr * 1.5, cy + rr * .5], fill=255)
        d.rectangle([cx - w * .62, cy + 4, cx + w * .62, cy + 22], fill=255)
        paint(img, to_arr(m, wobble=8, soft=5), col, alpha=al, ang=0, tex=.1)
    p = spline([(-40, HZ - 70), (200, HZ - 170), (430, HZ - 80), (650, HZ - 140), (870, HZ - 210), (1120, HZ - 90)])     # uzak tepe
    paint(img, poly(list(p) + [(W + 40, H), (-40, H)]), '#F47F8E', ang=25, tex=.14)
    b = Batch()                                                                                                          # rengârenk ağaçlar
    for x, y, s, c in [(70, HZ - 120, 95, ('#1F7A6C', '#2FA58C', '#7FD3B4')), (250, HZ - 185, 72, ('#D8527E', '#F083A5', '#FBC0D0')), (860, HZ - 230, 112, ('#2B6FA8', '#4C9AD0', '#A5D4EE')),
                       (1030, HZ - 150, 92, ('#E08A2C', '#F4B24E', '#FBD98E')), (640, HZ - 150, 62, ('#7A4FB8', '#A07CDB', '#CDB6F0')), (455, HZ - 105, 56, ('#1F7A6C', '#2FA58C', '#7FD3B4'))]:
        for k in range(6):
            ox, oy = r.uniform(-s * .6, s * .6), r.uniform(-s * .5, s * .3); rr = s * r.uniform(.55, .8); b.d(c[0]).ellipse([x + ox - rr, y + oy - rr, x + ox + rr, y + oy + rr], fill=255)
        for k in range(5):
            ox, oy = r.uniform(-s * .6, s * .3), r.uniform(-s * .7, 0); rr = s * r.uniform(.25, .42); b.d(c[1]).ellipse([x + ox - rr, y + oy - rr, x + ox + rr, y + oy + rr], fill=255)
        for k in range(4):
            ox, oy = r.uniform(-s * .6, s * .1), r.uniform(-s * .8, -s * .2); rr = s * r.uniform(.12, .2); b.d(c[2]).ellipse([x + ox - rr, y + oy - rr, x + ox + rr, y + oy + rr], fill=255)
    b.flush(img, ang=70, tex=.16)
    p = spline([(-40, HZ + 30), (260, HZ - 10), (560, HZ + 20), (820, HZ - 15), (1120, HZ + 25)])                         # çayır
    mead = poly(list(p) + [(W + 40, H), (-40, H)])
    paint(img, mead, '#7CC46A', ang=70, tex=.16)
    paint(img, mead * np.clip((B.YY - HZ - 60) / (H - HZ - 60), 0, 1) ** .8, '#1F7F6A', ang=70, tex=.16, alpha=.9)
    paint(img, mead * np.clip(1 - (B.YY - HZ) / 220, 0, 1), '#E4EE8A', ang=70, alpha=.5)
    b = Batch()
    for _ in range(520):
        x = r.uniform(0, W); y = HZ + 30 + (H - HZ) * r.uniform(0, 1) ** 1.3; s = 10 + (y - HZ) * .045; lean = r.uniform(-.35, .35)
        b.d(r.choice(['#B6DC78', '#2C8E6C', '#176655', '#DDEB8C'], p=[.3, .3, .25, .15])).line([(x, y), (x + s * lean, y - s)], fill=255, width=max(2, int(s * .16)))
    for _ in range(70):                                                                                                  # kır çiçekleri
        x = r.uniform(0, W); y = HZ + 60 + (H - HZ) * r.uniform(0, 1) ** 1.2; q = 4 + (y - HZ) * .012
        b.d(r.choice(['#FFF3D6', '#FF9FBE', '#FFD45C', '#B79CF0'])).ellipse([x - q, y - q, x + q, y + q], fill=255)
    b.flush(img, tex=.05)
    flora(img, HZ, [('wing', 150, HZ + 150, 190, '#FF8FB3', .06), ('bell', 960, HZ + 190, 230, '#FFD86B', -.2), ('shroom', 820, HZ + 150, 140, '#E0527C', .02), ('curl', 330, HZ + 170, 170, '#FFC2D4', -.1)])
    return img

BG = dunya()
_fg = BG.copy(); flora(_fg, HZ, [(k, x, y, h, c, l) for k, x, y, h, c, l in FG_A if x < 240 or x > 860], .62)
FGM = cv2.GaussianBlur(np.clip(np.abs(_fg - BG).sum(2) * 10, 0, 1), (0, 0), 1.0); FG = _fg


# ───────── kılıflar: aynı deri, farklı renk → hareketli parça ─────────
def kilif_parca(ad, h=300):
    key = np.array([1, 0, 1], np.float32); c = np.zeros((H, W, 3), np.float32) + key
    front, _ = cover(c, 540, 960, h, tilt=0, pal=PAL[ad], shadow=('#000000', 0))
    pen_line(c, [front[0], front[1], front[2], front[3], front[0]], MUREKKEP, 3, alpha=.7)
    a = np.clip(np.abs(c - key).sum(2) * 12, 0, 1); a = cv2.GaussianBlur(cv2.erode(a, np.ones((3, 3), np.uint8)), (0, 0), .8)
    w = int(h * .7); y0, y1, x0, x1 = 960 - h // 2 - 14, 960 + h // 2 + 14, 540 - w // 2 - 20, 540 + w // 2 + 16
    return np.dstack([c, a])[y0:y1, x0:x1]

def bas(img, sp, cx, cy, olcek=1.0, rot=0.0):
    """Parçayı (RGBA) döndürüp ölçekleyerek sahneye basar."""
    h, w = sp.shape[:2]; d = int(math.hypot(h, w) * olcek) + 6
    M = cv2.getRotationMatrix2D((w / 2, h / 2), rot, olcek); M[0, 2] += d / 2 - w / 2; M[1, 2] += d / 2 - h / 2
    p = cv2.warpAffine(sp, M, (d, d), flags=cv2.INTER_LINEAR)
    x0, y0 = int(round(cx - d / 2)), int(round(cy - d / 2)); xs, ys, xe, ye = max(x0, 0), max(y0, 0), min(x0 + d, W), min(y0 + d, H)
    if xe <= xs or ye <= ys: return
    q = p[ys - y0:ye - y0, xs - x0:xe - x0]; a = q[..., 3:]
    img[ys:ye, xs:xe] = img[ys:ye, xs:xe] * (1 - a) + q[..., :3] * a

PARCA = {ad: kilif_parca(ad) for ad in ('sari', 'mor', 'mavi', 'kirmizi', 'yesil')}
# uçurtmalar: (renk, x, y, ölçek, eğim°, faz, hangi kız tutar)
UCURTMA = [('sari', 250, 300, 1.0, -12, 0.0, 0), ('mor', 560, 190, .82, 8, 1.3, 0), ('mavi', 850, 330, .95, 14, 2.4, 2),
           ('kirmizi', 420, 560, .78, -6, 3.5, 1), ('yesil', 760, 640, .7, 10, 4.6, 2)]
KUYRUK = {'sari': '#FF8FB3', 'mor': '#FFD45C', 'mavi': '#FFF3D6', 'kirmizi': '#7FD3B4', 'yesil': '#FF9F8A'}
O1, P1, K1 = pen_text('Studio Astre', 'LaBelleAurore.ttf', 112, 490, 1730)
O2, P2, K2 = pen_text('coming soon', 'LaBelleAurore.ttf', 62, 490, 1836)


def ucurtma_yeri(i, t):
    ad, x, y, s, rot, ph, _ = UCURTMA[i]
    return (x + 26 * math.sin(.9 * t + ph) + 10 * math.sin(2.3 * t + ph * 2), y + 20 * math.sin(.7 * t + ph * 1.7) - 14 * ss(t / 3), rot + 7 * math.sin(1.1 * t + ph))


def kalem_ucu(t):
    a, b = Z['yazi1']; c, d = Z['yazi2']
    if a - .5 <= t < a: e = 1 - (1 - seg(t, a - .5, a)) ** 3; return (P1[0][0] + 420 * (1 - e), P1[0][1] + 300 * (1 - e))
    if a <= t < b: kk = seg(t, a, b) * K1; pp = [q for q in P1 if q[2] <= kk]; return pp[-1][:2] if pp else P1[0][:2]
    if b <= t < c: e = ss(seg(t, b, c)); p, q = P1[-1], P2[0]; return (p[0] + (q[0] - p[0]) * e, p[1] + (q[1] - p[1]) * e - 50 * math.sin(math.pi * e))
    if c <= t < d: kk = seg(t, c, d) * K2; pp = [q for q in P2 if q[2] <= kk]; return pp[-1][:2] if pp else P2[0][:2]
    if d <= t < d + .6: e = seg(t, d, d + .6) ** 2; return (P2[-1][0] + 520 * e, P2[-1][1] + 420 * e)
    return None


def kare(t):
    img = BG.copy(); kirp = lambda dt=0: any(p <= t - dt < q for p, q in Z['kirp'])
    # sahibinin sarı yıldız karakteri gökyüzünden süzülerek geçer
    us = seg(t, *Z['sari'])
    if 0 < us < 1: place(img, 'sari', -180 + 1450 * us, 800 - 260 * math.sin(math.pi * us) + 14 * math.sin(t * 5), 210, rot=18 - 30 * us + 6 * math.sin(t * 3))
    # kızlar: üçü de farklı giyinir; ikisi ip tutar, biri elinde kılıfla yürüyerek gelir
    eller = {}
    eller[2] = kiz3(img, 915, 1440 - 2 * math.sin(t * 2.6 + 1), 520, flip=-1, elbise=('#2E3A6B', '#1E2548', None), sac_renk='#E3B66A', kilif=None,
                    kol=.92 + .06 * math.sin(t * 1.7 + 2), sac=-.12 + .1 * math.sin(t * 1.2 + 1), kirp=kirp(.35))
    a, b = Z['yuru']; u = seg(t, a, b); ph = 2 * math.pi * 1.5 * (t - a); g = 1 - ss(seg(t, b - .35, b + .05)); dur = t - b
    if t > a:
        sac = -.5 * ((1 - u) ** .7 if u < 1 else 0) - .08 * g + (.3 * math.exp(-dur * 2.6) * math.sin(dur * 7) if dur > 0 else 0) + .06 * math.sin(t * 1.4)
        kiz3(img, -150 + 760 * (1 - (1 - u) ** 1.6), 1530 - 7 * abs(math.sin(ph)) * g - 2 * math.sin(t * 2.8) * (1 - g), 700, elbise=('#2FA7A0', '#1F6E6A', None), sac_renk='#C7663A',
             kilif='pembe', yuru=ph, genlik=g, kol=back(seg(t, *Z['kol']), 2.0) + (.03 * math.sin(t * 2.2) if t > Z['kol'][1] else 0), sac=sac, kirp=kirp())
    eller[0] = kiz3(img, 215, 1650 - 3 * math.sin(t * 2.4), 900, elbise=('#FBF0DF', '#3A2A26', None), sac_renk='#2B2028', kilif=None,
                    kol=.9 + .08 * math.sin(t * 1.5), sac=.14 + .12 * math.sin(t * 1.3), kirp=kirp(.15))
    # uçurtma kılıflar: ip, kuyruk, kılıf
    for i, (ad, _, _, s, _, ph0, kim) in enumerate(UCURTMA):
        x, y, rot = ucurtma_yeri(i, t); c_, s_ = math.cos(math.radians(-rot)), math.sin(math.radians(-rot))
        bx, by = x - math.sin(math.radians(-rot)) * 150 * s, y + math.cos(math.radians(-rot)) * 150 * s                        # kılıfın alt ortası
        if kim in eller and eller[kim]:
            hx, hy = eller[kim]; mid = ((bx + hx) / 2 + 40 * math.sin(t * .8 + ph0), (by + hy) / 2 + 60)
            pen_line(img, [tuple(q) for q in spline([(bx, by), mid, (hx, hy)], 16)], '#FFFDF6', 2, alpha=.9)
        tail = [(bx + 22 * s * math.sin(k * .55 - 3.2 * t + ph0) * (k / 14) ** .6 + k * 3 * math.sin(.9 * t + ph0), by + k * 13 * s) for k in range(15)]
        paint(img, B.stroke(tail, 9 * s, 3 * s, wobble=.5), KUYRUK[ad], tex=.05)
        bas(img, PARCA[ad], x, y, s, rot)
    img[:] = img * (1 - FGM[..., None]) + FG * FGM[..., None]                                                               # öndeki çiçekler
    # bavul etiketi yükselir; kalem turkuaz yazar
    ue = seg(t, *Z['etiket'])
    if ue > 0:
        dy = 420 * (1 - back(ue, 1.4)); tag = [(110, 1640 + dy), (900, 1630 + dy), (985, 1700 + dy), (985, 1800 + dy), (900, 1885 + dy), (110, 1895 + dy)]
        paint(img, poly([(x + 8, y + 12) for x, y in tag], wobble=1.5, soft=10), '#0E4A40', alpha=.35)
        paint(img, poly(tag, wobble=1.5), '#FBF6EA', tex=.02, blotch=.03); pen_line(img, tag + [tag[0]], MUREKKEP, 2, alpha=.5)
        paint(img, B.ellipse(925, 1763 + dy, 17, 17, wobble=0), '#1F7F6A'); pen_line(img, [(925 + 17 * math.cos(q), 1763 + dy + 17 * math.sin(q)) for q in np.linspace(0, 6.3, 24)], MUREKKEP, 2, alpha=.6)
        pen_line(img, [tuple(q) for q in spline([(925, 1763 + dy), (1010, 1700 + dy), (1100, 1730 + dy)], 12)], '#FFFDF6', 3)
    u1, u2 = seg(t, *Z['yazi1']), seg(t, *Z['yazi2'])
    if u1 > 0: paint(img, pen_mask(O1, u1 * K1), TURKUAZ, tex=0, blotch=0)
    if u2 > 0: paint(img, pen_mask(O2, u2 * K2, 2.6), MUREKKEP, tex=0, blotch=0, alpha=.8)
    tip = kalem_ucu(t)
    if tip is not None: pencil(img, tip[0], tip[1] - 2, ang=-1.05 + .05 * math.sin(t * 9))
    # kamera: gökyüzündeki kılıflardan başlar, yavaşça açılır
    e = ss(seg(t, *Z['kamera'])); z = 1.55 - .55 * e + .012 * math.sin(t * .5); cx, cy = 540, 625 + 335 * e
    img = cv2.warpAffine(img, np.float32([[z, 0, 540 - z * cx], [0, z, 960 - z * cy]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    return B.finish(img, vignette=.12)


def _yaz(n):
    kare(n / FPS).save(os.path.join(KARE, f'{n:05d}.jpg'), quality=95, subsampling=0); return n


if __name__ == '__main__':
    kip = sys.argv[1]
    if kip == 'onizleme':
        ims = [kare(float(x)).resize((360, 640)) for x in sys.argv[2:]]
        sh = Image.new('RGB', (360 * len(ims), 640)); [sh.paste(im, (360 * i, 0)) for i, im in enumerate(ims)]
        sh.save('/tmp/claude-0/s/988086118650/scratchpad/onizleme.jpg', quality=88)
    elif kip == 'kareler':
        os.makedirs(KARE, exist_ok=True)
        with Pool(4) as p:
            for n in p.imap_unordered(_yaz, range(int(sys.argv[2]) if len(sys.argv) > 2 else 0, int(SURE * FPS)), chunksize=8):
                if n % 120 == 0: print(n, flush=True)
    elif kip == 'video':
        out = os.path.join(sade.CIKTI, 'studio_astre_coming_soon_v2.mp4')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', os.path.join(KARE, '%05d.jpg'), '-i', os.path.join(B.KOK, 'ses', 'miks2.wav'),
                        '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '16', '-preset', 'slow', '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', out], check=True)
        print(out)
