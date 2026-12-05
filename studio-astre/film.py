"""Studio Astre – "Coming soon" teaser (12 sn, 1080×1920, 60 fps). Tek plan: kalem çizer, karakterler hareket eder, kalem yazar.
Kullanım: python3 film.py kareler | onizleme t1 t2 … | video"""
import math, os, subprocess, sys
import numpy as np, cv2
from multiprocessing import Pool
import boya as B
from boya import W, H, paint, hexc, spline
import sade
from sade import pen_line, pen_star, pen_text, pen_mask, pencil, wc_cover, MUREKKEP, TURKUAZ
from karakter import place
from kiz import kiz3

FPS, SURE = 60, 12.0
KARE = '/tmp/claude-0/s/988086118650/scratchpad/kare'
ss = lambda u: (lambda x: x * x * (3 - 2 * x))(min(1.0, max(0.0, u)))
seg = lambda t, a, b: min(1.0, max(0.0, (t - a) / (b - a)))
def back(u, s=1.7): u = min(1.0, max(0.0, u)) - 1; return u * u * ((s + 1) * u + s) + 1

# ───────── zaman çizelgesi (sn) ─────────
Z = dict(yildiz=(.25, 1.1), cerceve=(1.35, 3.0), boya=(2.8, 3.7), sari=(3.6, 4.3), yuru=(4.0, 6.2), kol=(6.4, 6.9), zipla=6.95,
         rota=(6.9, 7.8), ucak_cik=(7.8, 8.6), mavi=(7.3, 8.5), yazi1=(8.3, 10.3), yazi2=(10.5, 11.3), kirp=((7.1, 7.22), (9.45, 9.57), (11.2, 11.32)))

# ───────── bir kez hazırlananlar ─────────
PAPER = sade.paper()
_cv = PAPER.copy(); FRONT = wc_cover(_cv, 770, 900, 520, .06, 'sari'); COVER = _cv
CM = cv2.GaussianBlur(np.clip(np.abs(COVER - PAPER).sum(2) * 8, 0, 1), (0, 0), 1.2)
_d = np.sqrt((B.XX - 770) ** 2 + (B.YY - 900) ** 2) - 70 * B.BLOTCH - 30 * B.DX[0] * 2
CERCEVE = B.dense([FRONT[0], FRONT[1], FRONT[2], FRONT[3], FRONT[0]], 3)
def _star(cx, cy, r, rot=.2): return [(cx + (r if i % 2 == 0 else r * .28) * math.cos(rot + i * math.pi / 4), cy + (r if i % 2 == 0 else r * .28) * math.sin(rot + i * math.pi / 4)) for i in range(9)]
YILDIZ = B.dense(_star(540, 250, 50), 3)
ROTA = B.dense([tuple(q) for q in spline([(610, 330), (700, 235), (820, 200), (900, 215), (1010, 150), (1230, 60)], 24)], 3)
ROTA_SON = int(len(ROTA) * .58)                                   # kesik çizginin bittiği yer; uçak devam eder
O1, P1, K1 = pen_text('Studio Astre', 'LaBelleAurore.ttf', 150, 540, 1420)
O2, P2, K2 = pen_text('coming soon', 'LaBelleAurore.ttf', 78, 540, 1580)
MINIK = [(1.5, 90, 300, 13, MUREKKEP), (2.4, 985, 1190, 14, MUREKKEP), (3.2, 110, 560, 9, MUREKKEP), (5.0, 80, 1150, 10, TURKUAZ), (5.8, 930, 420, 9, TURKUAZ)]


def ucak(img, x, y, ang):
    c, s = math.cos(ang), math.sin(ang); R = lambda a, b: (x + a * c - b * s, y + a * s + b * c)
    pen_line(img, [R(-46, -6), R(50, 0), R(-30, 34), R(-22, 8), R(-46, -6)], MUREKKEP, 3); pen_line(img, [R(-22, 8), R(50, 0)], MUREKKEP, 3)


def kalem_ucu(t):
    """Kalemin ucu nerede? (yoksa None)"""
    a, b = Z['yildiz']
    if t < a: e = 1 - (1 - t / a) ** 3; return (YILDIZ[0][0] + 320 * (1 - e), YILDIZ[0][1] - 260 * (1 - e))
    if t < b: return YILDIZ[min(len(YILDIZ) - 1, int(seg(t, a, b) * len(YILDIZ)))]
    c, d = Z['cerceve']
    if t < c: e = ss(seg(t, b, c)); p, q = YILDIZ[-1], CERCEVE[0]; return (p[0] + (q[0] - p[0]) * e, p[1] + (q[1] - p[1]) * e - 50 * math.sin(math.pi * e))
    if t < d: return CERCEVE[min(len(CERCEVE) - 1, int(ss(seg(t, c, d)) * len(CERCEVE)))]
    if t < d + .6: e = seg(t, d, d + .6) ** 2; return (CERCEVE[-1][0] + 700 * e, CERCEVE[-1][1] - 500 * e)
    a, b = Z['yazi1']; c, d = Z['yazi2']
    if a - .5 <= t < a: e = 1 - (1 - seg(t, a - .5, a)) ** 3; return (P1[0][0] + 420 * (1 - e), P1[0][1] + 360 * (1 - e))
    if a <= t < b: kk = seg(t, a, b) * K1; pp = [q for q in P1 if q[2] <= kk]; return pp[-1][:2] if pp else P1[0][:2]
    if b <= t < c: e = ss(seg(t, b, c)); p, q = P1[-1], P2[0]; return (p[0] + (q[0] - p[0]) * e, p[1] + (q[1] - p[1]) * e - 60 * math.sin(math.pi * e))
    if c <= t < d: kk = seg(t, c, d) * K2; pp = [q for q in P2 if q[2] <= kk]; return pp[-1][:2] if pp else P2[0][:2]
    if d <= t < d + .6: e = seg(t, d, d + .6) ** 2; return (P2[-1][0] + 520 * e, P2[-1][1] + 520 * e)
    return None


def kare(t):
    img = PAPER.copy()
    # 1 · kalem bir yıldız çizer; sonra yıldız hafifçe göz kırpar
    u = seg(t, *Z['yildiz'])
    if 0 < u < 1: pen_line(img, YILDIZ[:max(2, int(u * len(YILDIZ)))], TURKUAZ, 4)
    elif u >= 1:
        k = 1 + .07 * math.sin(2 * math.pi * .8 * (t - Z['yildiz'][1])) + .25 * math.exp(-(t - Z['yildiz'][1]) * 6)
        pen_line(img, _star(540, 250, 50 * k, .2 + .06 * math.sin(t * 1.3)), TURKUAZ, 4)
    for t0, x, y, r, c in MINIK:                                   # minik yıldızlar belirir
        if t > t0: pen_star(img, x, y, r * back(seg(t, t0, t0 + .35), 3) * (1 + .08 * math.sin(t * 2 + x)), c, rot=.2 + .1 * math.sin(t * 1.1 + y))
    # 2 · kılıfın çerçevesi çizilir, suluboya içine yayılır
    u = ss(seg(t, *Z['cerceve'])); ub = seg(t, *Z['boya'])
    if u > 0 and ub < 1: pen_line(img, CERCEVE[:max(2, int(u * len(CERCEVE)))], MUREKKEP, 3, alpha=.75)
    # 3 · sarı karakter kılıfın arkasından çıkar, üstünde sallanır
    us = seg(t, *Z['sari'])
    if us > 0:
        e = back(us, 2.2); idle = t - Z['sari'][1]
        hop = 46 * math.sin(math.pi * seg(t, Z['zipla'], Z['zipla'] + .45))
        place(img, 'sari', 790 + 10 * e, 790 - 270 * e - 6 * math.sin(2 * math.pi * .7 * idle) - hop, 300, rot=-14 + 22 * e + (5 * math.sin(2 * math.pi * .55 * idle) if us >= 1 else 0))
    if ub > 0:
        m = np.clip((ub ** .8 * 760 - _d) / 50, 0, 1) * CM
        img[:] = img * (1 - m[..., None]) + COVER * m[..., None]
    # 4 · rota + kâğıt uçak
    ur = seg(t, *Z['rota']); uc = seg(t, *Z['ucak_cik'])
    if ur > 0:
        n = max(2, int(ss(ur) * ROTA_SON))
        pen_line(img, ROTA[:n], MUREKKEP, 3, dash=(16, 14), alpha=.7)
        i = min(len(ROTA) - 2, n + int(uc ** 1.5 * (len(ROTA) - ROTA_SON)))
        (x0, y0), (x1, y1) = ROTA[max(0, i - 6)], ROTA[i]
        ucak(img, x1 + 30, y1 - 6 + 4 * math.sin(t * 9), math.atan2(y1 - y0, x1 - x0) + .08 * math.sin(t * 7))
    # 5 · mavi karakter süzülerek gelir
    um = seg(t, *Z['mavi'])
    if um > 0:
        e = 1 - (1 - um) ** 3; idle = t - Z['mavi'][0]
        place(img, 'mavi', 1230 - 300 * e, 1300 + 10 * math.sin(2 * math.pi * .45 * idle), 150, rot=-8 + 7 * math.sin(2 * math.pi * .4 * idle) - 30 * (1 - e))
    # 6 · kız yürüyerek girer, durur, kılıfı gösterir, göz kırpar
    a, b = Z['yuru']
    if t > a:
        u = seg(t, a, b); x = -170 + 460 * (1 - (1 - u) ** 1.7); ph = 2 * math.pi * 1.5 * (t - a)
        g = 1 - ss(seg(t, b - .35, b + .05)); hiz = (1 - u) ** .7 if u < 1 else 0
        dur = t - b
        sac = -.55 * hiz - .08 * g + (.3 * math.exp(-dur * 2.6) * math.sin(dur * 7) if dur > 0 else 0) + .05 * math.sin(t * 1.4)
        kol = back(seg(t, *Z['kol']), 2.0) + (.03 * math.sin(t * 2.2) if t > Z['kol'][1] else 0)
        bob = 9 * abs(math.sin(ph)) * g + 2.5 * math.sin(2 * math.pi * .45 * t) * (1 - g)
        kiz3(img, x, 1260 - bob, 1080, 'sari', yuru=ph, genlik=g, kol=kol, sac=sac, kirp=any(p <= t < q for p, q in Z['kirp']))
    # 7 · kalem yazar: Studio Astre, ardından coming soon
    u1, u2 = seg(t, *Z['yazi1']), seg(t, *Z['yazi2'])
    if u1 > 0: paint(img, pen_mask(O1, u1 * K1), TURKUAZ, tex=0, blotch=0)
    if u2 > 0: paint(img, pen_mask(O2, u2 * K2, 2.6), MUREKKEP, tex=0, blotch=0, alpha=.8)
    tip = kalem_ucu(t)
    if tip is not None: pencil(img, tip[0], tip[1] - 2, ang=-1.05 + .05 * math.sin(t * 9))
    # kamera: çok yavaş yaklaşma
    z = 1 + .03 * ss(t / SURE)
    img = cv2.warpAffine(img, np.float32([[z, 0, (1 - z) * 540], [0, z, (1 - z) * 900]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return B.finish(img, vignette=0)


def _yaz(n):
    kare(n / FPS).save(os.path.join(KARE, f'{n:05d}.jpg'), quality=95, subsampling=0); return n


if __name__ == '__main__':
    kip = sys.argv[1]
    if kip == 'onizleme':
        ts = [float(x) for x in sys.argv[2:]]; ims = [kare(t).resize((360, 640)) for t in ts]
        from PIL import Image
        sh = Image.new('RGB', (360 * len(ims), 640)); [sh.paste(im, (360 * i, 0)) for i, im in enumerate(ims)]
        sh.save('/tmp/claude-0/s/988086118650/scratchpad/onizleme.jpg', quality=88)
    elif kip == 'kareler':
        os.makedirs(KARE, exist_ok=True)
        with Pool(4) as p:
            for n in p.imap_unordered(_yaz, range(int(sys.argv[2]) if len(sys.argv) > 2 else 0, int(SURE * FPS)), chunksize=8):
                if n % 120 == 0: print(n, flush=True)
    elif kip == 'video':
        out = os.path.join(sade.CIKTI, 'studio_astre_coming_soon.mp4')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', os.path.join(KARE, '%05d.jpg'), '-i', os.path.join(B.KOK, 'ses', 'miks.wav'),
                        '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '16', '-preset', 'slow', '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', out], check=True)
        print(out)
