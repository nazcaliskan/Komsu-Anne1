"""Studio Astre – SADE yön: kâğıt, ince kalem çizgisi, suluboya ürün rengi.
Çıktılar: sade_stil.png, sade_karakterler.png, sade_yazi.mp4 (el yazısı yazılarak gelir)."""
import math, os, subprocess, sys
import numpy as np, cv2
from PIL import Image, ImageDraw
from skimage.morphology import skeletonize
import boya as B
from boya import W, H, paint, poly, spline, to_arr, hexc
from storyboard import cover, bil
from karakter import place

CIKTI = os.path.join(B.KOK, 'cikti')
KAGIT, MUREKKEP, TURKUAZ = '#FBF8F1', '#22222A', '#17A6A6'
PAL = {  # ürün rengi ↔ karakter: (ana, koyu, açık, nokta koyu, nokta açık, dikiş)
    'sari': ('#E2A320', '#BE7E10', '#F4C75C', '#A56608', '#FFE6A0', '#7A4A08'),
    'mor': ('#5B4DB3', '#40358C', '#8478D6', '#352B78', '#A99FEA', '#231B57'),
    'mavi': ('#3FA9D6', '#2482B0', '#7CCBEA', '#1C6E98', '#B5E4F6', '#0F4A69'),
    'yesil': ('#3F9B6B', '#2B7A50', '#7CC79B', '#236443', '#B4E3C6', '#12422A'),
    'pembe': ('#E77FA8', '#C75A86', '#F4AFC9', '#B04A75', '#FBD3E2', '#7A2A4C'),
    'kirmizi': ('#C9485A', '#A12F42', '#E27C88', '#8C2436', '#F3AAB2', '#5E1422'),
}


def paper():
    img = B.new(); img[:] = hexc(KAGIT)[None, None] * (1 + .012 * B.BLOTCH + .006 * B.STREAKS[25])[..., None]
    return img


# ───────────── ince kalem: yazıyı iskeletine indir, yazılış sırasına diz ─────────────
def pen_text(txt, fnt, size, cx, cy):
    """El yazısını 0.5 kalem inceliğinde tek çizgiye indirir. Dönen: sıra haritası (H×W, yazılış sırası; yoksa inf), nokta listesi."""
    f = B.font(fnt, size); tmp = ImageDraw.Draw(B.blank_mask())
    l, t, r, b = tmp.textbbox((0, 0), txt, font=f); x0, y0 = cx - (l + r) / 2, cy - (t + b) / 2
    order = np.full((H, W), np.inf, np.float32); pts_all = []; k = 0
    for i, ch in enumerate(txt):
        if ch == ' ': k += 18; continue          # kelime arası: kalem kalkar
        m = B.blank_mask(); ImageDraw.Draw(m).text((x0 + tmp.textlength(txt[:i], font=f), y0), ch, font=f, fill=255)
        sk = skeletonize(np.asarray(m) > 110); ys, xs = np.where(sk)
        if not len(xs): continue
        P = np.stack([xs, ys], 1).astype(np.float32); left = np.ones(len(P), bool)
        cur = int(np.argmin(P[:, 0] + P[:, 1] * .3))
        while True:                               # en yakın komşuya ilerle; uzak sıçrama = kalem kalkışı
            left[cur] = False; order[int(P[cur, 1]), int(P[cur, 0])] = k; pts_all.append((P[cur, 0], P[cur, 1], k)); k += 1
            if not left.any(): break
            d = np.where(left, ((P - P[cur]) ** 2).sum(1), 1e9); nx = int(np.argmin(d))
            if d[nx] > 36: k += 6
            cur = nx
    return order, pts_all, k


def pen_mask(order, upto, width=3.2):
    m = (order <= upto).astype(np.uint8) * 255
    m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)))
    return cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), width / 3.2)


def pen_line(img, pts, color=MUREKKEP, w=3, dash=None, alpha=.9):
    m = B.blank_mask(); d = ImageDraw.Draw(m); pts = B.dense(pts, 3)
    if dash:
        for i in range(0, len(pts) - 1):
            if (i * 3) % (dash[0] + dash[1]) < dash[0]: d.line([pts[i], pts[i + 1]], fill=255, width=w)
    else:
        d.line(pts, fill=255, width=w, joint='curve')
    paint(img, to_arr(m, wobble=1.2, soft=.6), color, tex=0, blotch=0, alpha=alpha)


def pen_star(img, cx, cy, r, color=MUREKKEP, rot=.2):
    pts = [(cx + (r if i % 2 == 0 else r * .28) * math.cos(rot + i * math.pi / 4), cy + (r if i % 2 == 0 else r * .28) * math.sin(rot + i * math.pi / 4)) for i in range(9)]
    pen_line(img, pts, color, 3)


def pencil(img, x, y, ang=-1.05, L=300):
    """Yazan kurşun kalem (ucu x,y'de)."""
    c, s = math.cos(ang), math.sin(ang); R = lambda a, b: (x + a * c - b * s, y + a * s + b * c)
    paint(img, poly([R(46, -15), R(L, -15), R(L, 15), R(46, 15)], wobble=0, soft=.8), '#E2A320', tex=.05)
    paint(img, poly([R(46, -5), R(L, -5), R(L, 5), R(46, 5)], wobble=0, soft=.8), '#F4C75C', tex=.03)
    paint(img, poly([R(0, 0), R(46, -15), R(46, 15)], wobble=0, soft=.8), '#F0D6B4', tex=.03)
    paint(img, poly([R(0, 0), R(14, -4.6), R(14, 4.6)], wobble=0, soft=.6), MUREKKEP)
    paint(img, poly([R(L, -15), R(L + 26, -15), R(L + 26, 15), R(L, 15)], wobble=0, soft=.8), '#C9C5CC')
    paint(img, poly([R(L + 26, -14), R(L + 56, -14), R(L + 56, 14), R(L + 26, 14)], wobble=1, soft=1), '#E8A0A8')


def wc_cover(img, cx, cy, h, tilt, ad):
    """Suluboya hissinde kılıf + ince mürekkep kontur."""
    front, _ = cover(img, cx, cy, h, tilt=tilt, pal=PAL[ad], shadow=('#8C8794', .28))
    pen_line(img, [front[0], front[1], front[2], front[3], front[0]], MUREKKEP, 3, alpha=.75)
    return front


def doodles(img):
    # kesik çizgili rota + kâğıt uçak (ince kalem)
    p = spline([(600, 330), (700, 230), (820, 200), (900, 215)], 24)
    pen_line(img, [tuple(q) for q in p], MUREKKEP, 3, dash=(16, 14), alpha=.7)
    x, y = 925, 200; pen_line(img, [(x, y + 22), (x + 92, y - 26), (x + 40, y + 44), (x + 30, y + 14), (x, y + 22)], MUREKKEP, 3)
    pen_line(img, [(x + 30, y + 14), (x + 92, y - 26)], MUREKKEP, 3)
    for sx, sy, r, c in [(560, 240, 20, TURKUAZ), (90, 300, 13, MUREKKEP), (985, 1190, 14, MUREKKEP), (110, 560, 9, MUREKKEP), (80, 1150, 10, TURKUAZ)]:
        pen_star(img, sx, sy, r, c)


def base_scene():
    from kiz import kiz3
    img = paper(); doodles(img)
    wc_cover(img, 770, 900, 520, .06, 'sari')
    place(img, 'sari', 800, 520, 300, rot=8)          # sarı ürünün sarı karakteri kılıfın üstünde
    kiz3(img, 290, 1260, 1080, 'sari')
    return img


def stil():
    img = base_scene()
    o1, _, k1 = pen_text('Studio Astre', 'LaBelleAurore.ttf', 150, 540, 1420)
    paint(img, pen_mask(o1, k1), TURKUAZ, tex=0, blotch=0)
    o2, _, k2 = pen_text('coming soon', 'LaBelleAurore.ttf', 78, 540, 1580)
    paint(img, pen_mask(o2, k2, 2.6), MUREKKEP, tex=0, blotch=0, alpha=.8)
    B.finish(img, vignette=0).save(os.path.join(CIKTI, 'sade_stil.png'))


def karakterler():
    """Fikir: her ürün renginin kendi karakteri."""
    img = paper()
    for (ad, sz, dx, dy, rot), (cx, cy) in zip([('sari', 250, 120, -200, 8), ('mor', 300, 150, -40, 0), ('mavi', 260, 130, -200, -8), ('kirmizi', 240, 125, -190, -20)],
                                                [(290, 520), (790, 520), (290, 1180), (790, 1180)]):
        wc_cover(img, cx - 30, cy, 400, -.06, ad); place(img, ad, cx + dx, cy + dy, sz, rot=rot)
    o, _, k = pen_text('one for every colour', 'LaBelleAurore.ttf', 84, 540, 1590)
    paint(img, pen_mask(o, k, 2.6), TURKUAZ, tex=0, blotch=0)
    for sx, sy, r, c in [(540, 850, 16, MUREKKEP), (120, 860, 10, TURKUAZ), (960, 850, 11, TURKUAZ), (540, 220, 13, MUREKKEP)]: pen_star(img, sx, sy, r, c)
    B.finish(img, vignette=0).save(os.path.join(CIKTI, 'sade_karakterler.png'))


def yazi_video(fps=30):
    """Hareket denemesi: 'Studio Astre' biri yazıyormuş gibi gelir, ardından 'coming soon'."""
    bg = base_scene()
    o1, p1, k1 = pen_text('Studio Astre', 'LaBelleAurore.ttf', 150, 540, 1420)
    o2, p2, k2 = pen_text('coming soon', 'LaBelleAurore.ttf', 78, 540, 1580)
    T1, T2, HOLD = (.5, 3.3), (3.7, 5.2), 6.4
    out = os.path.join(CIKTI, 'sade_yazi.mp4')
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(fps), '-i', '-',
                           '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '17', out], stdin=subprocess.PIPE)
    for n in range(int(HOLD * fps)):
        t = n / fps; img = bg.copy(); tip = None
        for (o, p, k, (a, b), col, wd, al) in ((o1, p1, k1, T1, TURKUAZ, 3.2, 1), (o2, p2, k2, T2, MUREKKEP, 2.6, .8)):
            u = np.clip((t - a) / (b - a), 0, 1)
            if u <= 0: continue
            kk = u * k; paint(img, pen_mask(o, kk, wd), col, tex=0, blotch=0, alpha=al)
            if u < 1:
                done = [q for q in p if q[2] <= kk]
                if done: tip = done[-1][:2]
        if tip is None and t < T1[0]:                 # kalem kâğıda yaklaşır
            e = 1 - (1 - t / T1[0]) ** 3; tip = (p1[0][0] + 260 * (1 - e), p1[0][1] - 200 * (1 - e))
        if tip is None and T1[1] <= t < T2[0]:        # kelimeler arası geçiş
            e = (t - T1[1]) / (T2[0] - T1[1]); e = e * e * (3 - 2 * e); a_, b_ = p1[-1], p2[0]
            tip = (a_[0] + (b_[0] - a_[0]) * e, a_[1] + (b_[1] - a_[1]) * e - 60 * math.sin(math.pi * e))
        if tip is None and t >= T2[1]:                # kalem çekilir
            e = min(1, (t - T2[1]) / .6) ** 2; tip = (p2[-1][0] + 500 * e, p2[-1][1] + 500 * e)
        if tip is not None: pencil(img, tip[0], tip[1] - 2, ang=-1.05 + .05 * math.sin(t * 9))
        ff.stdin.write(np.asarray(B.finish(img, vignette=0)).tobytes())
    ff.stdin.close(); ff.wait(); print(out)


if __name__ == '__main__':
    os.makedirs(CIKTI, exist_ok=True)
    for a in (sys.argv[1:] or ['stil', 'karakterler', 'video']):
        {'stil': stil, 'karakterler': karakterler, 'video': yazi_video}[a]()
