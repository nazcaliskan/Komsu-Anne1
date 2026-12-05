"""Studio Astre – "Coming soon" teaser: stil karesi + storyboard (durağan kareler)."""
import math, os, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import boya as B
from karakter import girl, place
from boya import W, H, paint, poly, ellipse, spline, stroke, to_arr, hexc

CIKTI = os.path.join(B.KOK, 'cikti')
EL = 'LaBelleAurore.ttf'
GOLD, GOLD_HI = '#FFD56B', '#FFF6D8'
MUSTARD, MUSTARD_D, MUSTARD_HI = '#DE9C1C', '#B9770E', '#F3C255'


class Batch:
    """Aynı renkteki şekilleri tek maskede toplar."""
    def __init__(self): self.m = {}; self.order = []
    def d(self, color):
        if color not in self.m:
            self.m[color] = B.blank_mask(); self.order.append(color)
        return ImageDraw.Draw(self.m[color])
    def flush(self, img, **kw):
        for i, c in enumerate(self.order):
            paint(img, to_arr(self.m[c], wobble=3, k=i), c, **kw)


def lobe(base, ang, L, wd, n=18):
    """Logodaki kanatlara göz kırpan damla biçimli yaprak."""
    bx, by = base; ca, sa = math.cos(ang), math.sin(ang)
    L_, R_ = [], []
    for t in np.linspace(0, 1, n):
        a = L * t; h = wd * math.sin(math.pi * t ** 0.75) ** 0.9
        L_.append((bx + a * ca - h * sa, by + a * sa + h * ca))
        R_.append((bx + a * ca + h * sa, by + a * sa - h * ca))
    return L_ + R_[::-1]


def brush_line(d, pts, w0, w1):
    pts = B.dense(pts); n = len(pts)
    for i, (x, y) in enumerate(pts):
        r = (w0 + (w1 - w0) * i / max(1, n - 1)) / 2
        d.ellipse([x - r, y - r, x + r, y + r], fill=255)


def spiral(cx, cy, r0, turns, start, direction=1, n=90):
    out = []
    for t in np.linspace(0, 1, n):
        a = start + direction * turns * 2 * math.pi * t
        r = r0 * (1 - t) ** 1.15
        out.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return out


# ───────────────────────── dünya ─────────────────────────
def sky(img, hz):
    g = B.vgrad([(0, '#272660'), (hz * 0.42, '#5F4FA3'), (hz * 0.78, '#D484B4'), (hz, '#F8C7A2'), (H, '#F8C7A2')])
    img[:] = g * (1 + 0.05 * B.STREAKS[0] + 0.07 * B.BLOTCH)[..., None]
    r = np.random.default_rng(3)
    # yıldızlar
    m = B.blank_mask(); d = ImageDraw.Draw(m)
    for _ in range(90):
        x, y = r.uniform(0, W), r.uniform(0, hz * 0.6); s = r.uniform(1.2, 3.2)
        d.ellipse([x - s, y - s, x + s, y + s], fill=255)
    a = to_arr(m, wobble=0, soft=0.6)
    paint(img, a, '#FFF3D0', alpha=0.85); B.glow(img, a, '#FFE9B0', 5, 0.5)
    for x, y, s in [(140, 210, 16), (930, 330, 12), (760, 120, 9), (330, 470, 8), (980, 640, 7)]:
        if y < hz * 0.7:
            a = B.star4(x, y, s); paint(img, a, '#FFF3D0'); B.glow(img, a, '#FFE9B0', 8, 0.6)
    # bulutlar
    for cx, cy, w, col, al in [(250, hz * 0.52, 300, '#8C6FBE', .55), (860, hz * 0.4, 240, '#7E66B8', .5),
                               (640, hz * 0.68, 360, '#E8A2C4', .6), (90, hz * 0.8, 260, '#F3B9C0', .6),
                               (1010, hz * 0.84, 280, '#F3B9C0', .55)]:
        m = B.blank_mask(); d = ImageDraw.Draw(m)
        for k in range(7):
            ox = (k - 3) * w / 6; rr = w * (0.20 - 0.022 * abs(k - 3)) * r.uniform(.8, 1.2)
            d.ellipse([cx + ox - rr * 1.5, cy - rr * .55, cx + ox + rr * 1.5, cy + rr * .45], fill=255)
        d.rectangle([cx - w * .62, cy + 4, cx + w * .62, cy + 18], fill=255)
        paint(img, to_arr(m, wobble=8, soft=6), col, alpha=al, ang=0, tex=.14)


def hills(img, hz):
    r = np.random.default_rng(5)
    # uzak tepe
    p = spline([(-40, hz - 60), (180, hz - 150), (420, hz - 70), (640, hz - 120), (860, hz - 190), (1120, hz - 80)])
    paint(img, poly(list(p) + [(W + 40, H), (-40, H)]), '#2F5A6B', ang=25, tex=.14)
    # ağaçlar: yuvarlak, katmanlı
    b = Batch()
    trees = [(70, hz - 110, 95), (250, hz - 170, 70), (860, hz - 215, 110), (1030, hz - 140, 90), (640, hz - 140, 60), (455, hz - 95, 55)]
    for x, y, s in trees:
        for k in range(6):
            ox, oy = r.uniform(-s * .6, s * .6), r.uniform(-s * .5, s * .3); rr = s * r.uniform(.55, .8)
            b.d('#1E4B4A').ellipse([x + ox - rr, y + oy - rr, x + ox + rr, y + oy + rr], fill=255)
        for k in range(5):
            ox, oy = r.uniform(-s * .6, s * .3), r.uniform(-s * .7, s * .0); rr = s * r.uniform(.25, .42)
            b.d('#2F7058').ellipse([x + ox - rr, y + oy - rr, x + ox + rr, y + oy + rr], fill=255)
        for k in range(4):
            ox, oy = r.uniform(-s * .6, s * .1), r.uniform(-s * .8, -s * .2); rr = s * r.uniform(.12, .2)
            b.d('#62A26A').ellipse([x + ox - rr, y + oy - rr, x + ox + rr, y + oy + rr], fill=255)
    b.flush(img, ang=70, tex=.16)
    # çayır
    p = spline([(-40, hz + 30), (260, hz - 10), (560, hz + 20), (820, hz - 15), (1120, hz + 25)])
    mead = poly(list(p) + [(W + 40, H), (-40, H)])
    paint(img, mead, '#74AB5C', ang=70, tex=.16)
    ramp = np.clip((B.YY - hz - 60) / (H - hz - 60 + 1e-3), 0, 1) ** 0.8
    paint(img, mead * ramp, '#1F5B4C', ang=70, tex=.16, alpha=.92)
    paint(img, mead * np.clip(1 - (B.YY - hz) / 220, 0, 1), '#C9DB7A', ang=70, alpha=.45)
    # ot darbeleri
    b = Batch()
    for _ in range(520):
        x = r.uniform(0, W); y = hz + 30 + (H - hz) * r.uniform(0, 1) ** 1.3; s = 10 + (y - hz) * 0.045
        col = r.choice(['#9CC86A', '#2B6E52', '#184A40', '#B9D676'], p=[.3, .3, .25, .15])
        lean = r.uniform(-.35, .35)
        b.d(col).line([(x, y), (x + s * lean, y - s)], fill=255, width=max(2, int(s * .16)))
    b.flush(img, tex=.05)


def flora(img, hz, items, scale=1.0):
    """items: (tür, x, taban_y, boy, renk, eğim)"""
    stems, heads, dots = Batch(), Batch(), Batch()
    for kind, x, by, h, col, lean in items:
        h *= scale; top = (x + lean * h, by - h)
        st = spline([(x, by), (x + lean * h * .15, by - h * .4), (x + lean * h * .7, by - h * .8), top], 16)
        if kind == 'wing':        # logo kanadı biçimli taç yapraklar
            brush_line(stems.d('#14463C'), st, h * .028 + 5, h * .012 + 3)
            for k, a in enumerate((-2.25, -1.85, -1.3, -0.9)):
                heads.d(col).polygon(lobe(top, a + lean * .6, h * .34, h * .075), fill=255)
            rr = h * .035; dots.d('#FFE9A8').ellipse([top[0] - rr, top[1] - rr, top[0] + rr, top[1] + rr], fill=255)
        elif kind == 'bell':      # sarkan çan çiçekleri
            st = spline([(x, by), (x + lean * h * .1, by - h * .6), (x + lean * h * .5, by - h), (x + lean * h * 1.1, by - h * .92)], 16)
            brush_line(stems.d('#14463C'), st, h * .024 + 4, 3)
            for k, sc in ((.55, 1.0), (.75, .85), (.97, .7)):
                px, py = st[int(k * (len(st) - 1))]; s_ = h * .2 * sc
                brush_line(stems.d('#14463C'), [(px, py), (px + 4, py + s_ * .25)], 4, 3)
                heads.d(col).polygon(lobe((px + 4, py + s_ * 1.25), -math.pi / 2, s_, s_ * .36), fill=255)
                dots.d('#FFE9A8').ellipse([px - 1, py + s_ * 1.2, px + 9, py + s_ * 1.2 + 10], fill=255)
        elif kind == 'curl':      # eğrelti kıvrımı
            cx, cy = top[0] + lean * h * .25, top[1]; r0 = h * .16; dr = 1 if lean >= 0 else -1
            sp = spiral(cx, cy, r0, 1.6, math.pi if dr > 0 else 0, dr)
            path = list(st[:-2]) + sp
            brush_line(stems.d(col), path, h * .03 + 5, 3)
        elif kind == 'shroom':    # ince uzun mantar
            brush_line(stems.d('#F4E3C6'), st, h * .05 + 4, h * .03 + 3)
            cw = h * .30
            heads.d(col).pieslice([top[0] - cw, top[1] - cw * .85, top[0] + cw, top[1] + cw * .85], 180, 360, fill=255)
            heads.d(col).ellipse([top[0] - cw, top[1] - cw * .16, top[0] + cw, top[1] + cw * .16], fill=255)
            for ox, oy, s in [(-.5, -.35, .1), (.1, -.55, .13), (.55, -.25, .08), (-.1, -.2, .07)]:
                dots.d('#FFF1DC').ellipse([top[0] + (ox - s) * cw, top[1] + (oy - s * .8) * cw, top[0] + (ox + s) * cw, top[1] + (oy + s * .8) * cw], fill=255)
    stems.flush(img, tex=.08); heads.flush(img, tex=.16, ang=70, rim=.35); dots.flush(img, tex=.04)


# ───────────────────────── kahraman: kılıf ─────────────────────────
def bil(q, u, v):
    q = np.asarray(q, np.float32)
    return tuple((1 - u) * (1 - v) * q[0] + u * (1 - v) * q[1] + u * v * q[2] + (1 - u) * v * q[3])


def cover(img, cx, cy, h, open_=0.0, tilt=-0.05, glow=True, pal=None, shadow=('#0E3A35', .55)):
    """Hardal rengi, devekuşu desenli deri pasaport kılıfı. open_: 0 kapalı … 1 kapı gibi açık."""
    pal = pal or (MUSTARD, MUSTARD_D, MUSTARD_HI, '#A05F06', '#FFE39A', '#7A4A08')
    w = h * 0.70
    c, s = math.cos(tilt), math.sin(tilt)
    def P(x, y): return (cx + x * c - y * s, cy + x * s + y * c)
    back = [P(-w / 2, -h / 2), P(w / 2, -h / 2), P(w / 2, h / 2), P(-w / 2, h / 2)]
    a = open_ * 1.25
    fw = w * math.cos(a); grow = 1 + 0.16 * math.sin(a)
    front = [P(-w / 2, -h / 2), P(-w / 2 + fw, -h / 2 * grow - 18 * math.sin(a)),
             P(-w / 2 + fw, h / 2 * grow + 6 * math.sin(a)), P(-w / 2, h / 2)]
    # yerdeki gölge
    paint(img, ellipse(cx + 20, cy + h / 2 + 6, w * .62, h * .045, soft=14), shadow[0], alpha=shadow[1])
    if open_ > 0.02:
        ins = [bil(back, .03, .025), bil(back, .985, .025), bil(back, .985, .975), bil(back, .03, .975)]
        paint(img, poly(back, wobble=2), pal[1], tex=.1)
        am = poly(ins, wobble=1.5)
        night = B.vgrad([(cy - h / 2, '#1B1B55'), (cy + h * .1, '#5A3F9A'), (cy + h / 2, '#F1A7B8')])
        img[:] = img * (1 - am[..., None]) + night * (1 + .06 * B.BLOTCH)[..., None] * am[..., None]
        r = np.random.default_rng(11); m = B.blank_mask(); d = ImageDraw.Draw(m)
        for _ in range(36):
            x, y = bil(ins, r.uniform(.05, .95), r.uniform(.04, .75)); q = r.uniform(1.5, 3.5)
            d.ellipse([x - q, y - q, x + q, y + q], fill=255)
        st = to_arr(m, wobble=0, soft=.6) * am
        paint(img, st, '#FFF3D0'); B.glow(img, st, '#FFE9B0', 5, .6)
        mx, my = bil(ins, .66, .26); moon = np.clip(ellipse(mx, my, h * .07, h * .07, wobble=0) - ellipse(mx + h * .035, my - h * .015, h * .062, h * .062, wobble=0), 0, 1)
        paint(img, moon, '#FFF0C2'); B.glow(img, moon, '#FFE9B0', 14, .8)
        if glow: B.glow(img, am, '#FFC98A', 40, .22)
    fm = poly(front, wobble=2)
    paint(img, fm, pal[0], tex=.13, ang=25, blotch=.10, rim=.25)
    # ışık: sol üstten parlak, sağ alta koyu
    u = ((B.XX - cx) * c + (B.YY - cy) * s) / w; v = (-(B.XX - cx) * s + (B.YY - cy) * c) / h
    paint(img, fm * np.clip(.35 - u - v * .8, 0, 1), pal[2], alpha=.75, ang=25)
    paint(img, fm * np.clip(u * .7 + v * .9 - .15, 0, 1), pal[1], alpha=.7, ang=25)
    # devekuşu kabartma noktaları
    dk, hi = B.blank_mask(), B.blank_mask(); d1, d2 = ImageDraw.Draw(dk), ImageDraw.Draw(hi)
    r = np.random.default_rng(4); rows, cols = 8, 5
    for j in range(rows):
        for i in range(cols):
            uu = (i + .5 + (.5 if j % 2 else 0)) / (cols + .5) + r.uniform(-.02, .02); vv = (j + .7) / (rows + .4) + r.uniform(-.012, .012)
            if not (.08 < uu < .92): continue
            x, y = bil(front, uu, vv); rx = h * .026 * math.cos(a) ** .6 * r.uniform(.8, 1.15); ry = h * .02 * r.uniform(.8, 1.15)
            d1.ellipse([x - rx, y - ry, x + rx, y + ry], fill=120, outline=255, width=max(3, int(h * .006)))
            d2.arc([x - rx - 2, y - ry - 2, x + rx + 2, y + ry + 2], 190, 300, fill=255, width=max(2, int(h * .004)))
    paint(img, to_arr(dk, wobble=1, soft=1.1) * fm, pal[3], alpha=.85)
    paint(img, to_arr(hi, wobble=1, soft=1.0) * fm, pal[4], alpha=.9)
    # dikiş
    ring = [bil(front, uu, vv) for uu, vv in [(.045, .03), (.955, .03), (.955, .97), (.045, .97), (.045, .03)]]
    pts = []
    for p0, p1 in zip(ring[:-1], ring[1:]):
        pts += [tuple(np.array(p0) + (np.array(p1) - np.array(p0)) * t) for t in np.linspace(0, 1, 60, endpoint=False)]
    paint(img, B.dashed(pts, max(2, h * .006), on=h * .018, off=h * .014) * fm, pal[5], alpha=.9)
    # sırt
    sp = [P(-w / 2 - h * .012, -h / 2 + 4), P(-w / 2 + h * .014, -h / 2), P(-w / 2 + h * .014, h / 2), P(-w / 2 - h * .012, h / 2 - 4)]
    paint(img, poly(sp, wobble=1.5), pal[1], tex=.1)
    return front, back


# ───────────────────────── ışık ipliği ─────────────────────────
def thread(img, pts, w=7, sparkle=True, head=True, seed=0):
    a = stroke(pts, w * .55, w, wobble=1.2, soft=.8)
    B.glow(img, a, '#FFB84A', 14, .55)
    paint(img, a, GOLD, tex=.03); paint(img, stroke(pts, w * .2, w * .4, wobble=1.2, soft=.6), GOLD_HI)
    r = np.random.default_rng(seed)
    if sparkle:
        for i in r.choice(len(pts), size=min(12, len(pts)), replace=False):
            x, y = pts[i]; s = B.star4(x + r.uniform(-34, 34), y + r.uniform(-34, 34), r.uniform(5, 13), r.uniform(0, 1))
            paint(img, s, GOLD_HI); B.glow(img, s, '#FFD27A', 6, .6)
    if head:
        x, y = pts[-1]; s = B.star4(x, y, 34, .2); B.glow(img, s, '#FFC870', 22, 1.0); paint(img, s, GOLD_HI)


def write(img, txt, size, cx, cy, color, rot=0, fnt=EL, glow=None):
    a = B.text_mask(txt, B.font(fnt, size), cx, cy, rot)
    if glow: B.glow(img, a, glow, 10, .5)
    paint(img, a, color, tex=.04, blotch=.03)


FG_A = [('curl', 70, 1930, 620, '#E889A8', .12), ('wing', 190, 1940, 520, '#F2C4D8', -.05), ('shroom', 960, 1935, 430, '#D8587E', .04),
        ('bell', 690, 1945, 470, '#C9A6F0', .2), ('curl', 1030, 1930, 760, '#7FC9B4', -.14), ('wing', 320, 1950, 300, '#B994EC', .1),
        ('shroom', 110, 1945, 260, '#E7A2C0', -.03), ('wing', 520, 1955, 300, '#FFE3B8', -.1)]
MID_A = [('wing', 150, 0, 210, '#EBA5C6', .06), ('bell', 930, 0, 250, '#F3D9A6', -.2), ('shroom', 820, 0, 150, '#C95A86', .02),
         ('curl', 250, 0, 190, '#F0B7CE', -.1), ('wing', 1000, 0, 170, '#B58DE8', -.05)]


def world(hz, fg=True, mid=True):
    img = B.new(); sky(img, hz); hills(img, hz)
    if mid:
        flora(img, hz, [(k, x, hz + 150 + 40 * (i % 3), h, c, l) for i, (k, x, _, h, c, l) in enumerate(MID_A)])
    return img


# ───────────────────────── kareler ─────────────────────────
def f1():   # yıldız: iplik gökten süzülür
    hz = 1380; img = world(hz)
    p = spline([(820, -40), (700, 220), (380, 420), (300, 700), (560, 900), (690, 1120), (560, 1400)], 30)
    thread(img, [tuple(q) for q in p], 8)
    place(img, 'sari', 330, 560, 250, rot=20, halo='#FFD27A')
    girl(img, 300, 1560, 360, arm=1.0)
    flora(img, hz, FG_A, .8)
    return img


def f2():   # dikiş: iplik havada bir dikdörtgen diker
    hz = 1080; img = world(hz)
    cx, cy, h = 540, 1010, 660; w = h * .7; t = -.05
    c, s = math.cos(t), math.sin(t)
    P = lambda x, y: (cx + x * c - y * s, cy + x * s + y * c)
    ring = [P(-w / 2, h / 2), P(-w / 2, -h / 2), P(w / 2, -h / 2), P(w / 2, h / 2), P(-w / 2 + w * .35, h / 2)]
    pts = []
    for p0, p1 in zip(ring[:-1], ring[1:]):
        pts += [tuple(np.array(p0) + (np.array(p1) - np.array(p0)) * q) for q in np.linspace(0, 1, 80, endpoint=False)]
    paint(img, poly([P(-w / 2, -h / 2), P(w / 2, -h / 2), P(w / 2, h / 2), P(-w / 2, h / 2)], wobble=2), MUSTARD_HI, alpha=.16)
    a = B.dashed(pts, 9, on=30, off=20); B.glow(img, a, '#FFB84A', 12, .7); paint(img, a, GOLD_HI)
    lead = spline([(900, 250), (700, 420), (430, 380), (240, 640), (200, 1100), (240, 1380), P(-w / 2 + w * .35, h / 2)][::-1][:3][::-1], 20)
    tail = spline([(760, 60), (840, 420), (600, 520)], 20)
    x, y = pts[-1]; sm = B.star4(x, y, 40, .2); B.glow(img, sm, '#FFC870', 24, 1.0); paint(img, sm, GOLD_HI)
    place(img, 'kirmizi', 880, 420, 210, rot=-25, halo='#FF9DB0')
    girl(img, 170, 1430, 500, arm=.25)
    flora(img, hz, FG_A)
    return img


def f3(open_=.0):   # STİL KARESİ: dikiş dolar, kılıf belirir
    hz = 1080; img = world(hz)
    cover(img, 540, 1010, 660, open_=open_)
    p = spiral(540, 1010, 470, .9, -2.4, 1, 110)
    p = [(540 + (x - 540) * 1.0, 1010 + (y - 1010) * 1.15) for x, y in p][:70]
    thread(img, p[::-1], 7, seed=2)
    place(img, 'mavi', 870, 400, 250, rot=-8, halo='#9EDCFF')
    place(img, 'mor', 900, 1250, 230)
    girl(img, 170, 1430, 500, arm=.1)
    flora(img, hz, FG_A)
    return img


def f4():   # kılıf kapı gibi aralanır; iplik uçuş rotası olur
    hz = 1250; img = world(hz)
    front, back = cover(img, 520, 1260, 520, open_=.62)
    p = spline([(690, 1180), (860, 980), (760, 760), (420, 700), (240, 520), (420, 300), (760, 330)], 30)
    a = B.dashed(p, 8, on=30, off=22); B.glow(img, a, '#FFB84A', 12, .7); paint(img, a, GOLD_HI)
    # kâğıt uçak
    x, y = p[-1]; ang = -.15; c, s = math.cos(ang), math.sin(ang)
    R = lambda px, py: (x + 30 + px * c - py * s, y + px * s + py * c)
    paint(img, poly([R(70, 0), R(-50, -38), R(-28, 0)], wobble=0), '#FFF6E6')
    paint(img, poly([R(70, 0), R(-50, 34), R(-28, 0)], wobble=0), '#E9D3C6')
    paint(img, poly([R(-28, 0), R(-40, 30), R(-8, 6)], wobble=0), '#C9A9B5')
    place(img, 'kirmizi', 230, 880, 190, rot=-20, halo='#FF9DB0')
    girl(img, 800, 1600, 400, arm=.15, flip=-1)
    flora(img, hz, FG_A, .85)
    return img


def f5():   # rota kıvrılıp damgaya kapanır: "coming soon"
    hz = 1560; img = world(hz, mid=False)
    cx, cy, R = 540, 760, 330
    ring = [(cx + R * math.cos(t), cy + R * math.sin(t)) for t in np.linspace(-1.2, 2 * math.pi - 1.2, 200)]
    a = stroke(ring, 9, wobble=2.5); B.glow(img, a, '#FFB84A', 16, .6); paint(img, a, GOLD)
    ring2 = [(cx + (R - 34) * math.cos(t), cy + (R - 34) * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 240)]
    a = B.dashed(ring2, 5, on=16, off=14); paint(img, a, GOLD_HI)
    write(img, 'coming', 170, cx - 20, cy - 70, GOLD_HI, rot=7, glow='#FFB84A')
    write(img, 'soon', 190, cx + 40, cy + 95, GOLD_HI, rot=7, glow='#FFB84A')
    for x, y, s in [(cx - 215, cy + 150, 20), (cx + 225, cy - 150, 24), (cx + 250, cy + 60, 11), (cx - 240, cy - 110, 12)]:
        sm = B.star4(x, y, s, .2); B.glow(img, sm, '#FFC870', 10, .8); paint(img, sm, GOLD_HI)
    tail = spline([(cx + R * math.cos(-1.2), cy + R * math.sin(-1.2)), (760, 360), (900, 200), (1100, 120)], 20)
    a = B.dashed(tail, 8, on=30, off=22); B.glow(img, a, '#FFB84A', 12, .6); paint(img, a, GOLD_HI)
    place(img, 'sari', 190, 330, 210, rot=15, halo='#FFD27A')
    place(img, 'mavi', 900, 1210, 210, rot=-8, halo='#9EDCFF')
    flora(img, hz, FG_A, .6)
    return img


def f6():   # logo + kapanış kartı
    img = B.new()
    g = B.vgrad([(0, '#FBF3E6'), (H, '#F6E6D8')])
    img[:] = g * (1 + .008 * B.STREAKS[25] + .03 * B.BLOTCH)[..., None]
    # kenarlarda dünyadan bir tutam
    flora(img, 0, [('curl', 60, 1960, 520, '#E889A8', .14), ('wing', 180, 1960, 330, '#C9A6F0', -.05), ('curl', 1030, 1960, 600, '#7FC9B4', -.14),
                   ('shroom', 930, 1960, 300, '#D8587E', .03), ('wing', 820, 1965, 240, '#F2B7CC', .1), ('bell', 300, 1965, 380, '#DE9C1C', .18)], .9)
    place(img, 'mor', 540, 1730, 210)
    place(img, 'sari', 125, 930, 170, rot=15)
    place(img, 'mavi', 960, 500, 170, rot=-8)
    size = 640; lg = B.logo_layer(size); y0, x0 = 430, (W - size) // 2
    full = np.zeros((H, W), np.float32); full[y0:y0 + size, x0:x0 + size] = lg
    img[:] = img * (1 - full[..., None]) + hexc('#141414')[None, None] * full[..., None]
    write(img, 'Studio Astre', 150, W / 2, 1180, '#1B1B1B')
    write(img, 'coming soon', 96, W / 2, 1390, '#B9770E')
    for x, y, s in [(250, 1385, 13), (835, 1385, 13)]:
        paint(img, B.star4(x, y, s, .2), '#DE9C1C')
    write(img, '@studioastre', 54, W / 2, 1530, '#6B5A70')
    p = spline([(120, 330), (330, 250), (520, 330), (760, 260), (960, 330)], 20)
    a = B.dashed(p, 5, on=20, off=16); paint(img, a, '#DE9C1C', alpha=.9)
    sm = B.star4(960, 330, 22, .2); paint(img, sm, '#DE9C1C')
    return img


KARELER = [('S1 · 0.0–1.6 · Star', f1), ('S2 · 1.6–4.0 · Stitch', f2), ('S3 · 4.0–6.4 · Cover', f3),
           ('S4 · 6.4–8.0 · Route', f4), ('S5 · 8.0–8.7 · Stamp', f5), ('S6 · 8.7–11.2 · Logo + end card', f6)]

if __name__ == '__main__':
    only = sys.argv[1:]
    os.makedirs(CIKTI, exist_ok=True)
    frames = []
    for i, (lab, fn) in enumerate(KARELER, 1):
        path = os.path.join(CIKTI, f'kare_{i}.png')
        if only and str(i) not in only and os.path.exists(path):
            frames.append(Image.open(path)); continue
        im = B.finish(fn(), vignette=.0 if i == 6 else .22); im.save(path); frames.append(im); print('ok', i, flush=True)
    frames[2].save(os.path.join(CIKTI, 'stil_karesi.png'))
    tw, th, pad, top = 540, 960, 36, 84
    sheet = Image.new('RGB', (pad + 3 * (tw + pad), pad + 2 * (th + top)), '#F7EEE2'); d = ImageDraw.Draw(sheet)
    f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 26)
    for i, ((lab, _), im) in enumerate(zip(KARELER, frames)):
        x = pad + (i % 3) * (tw + pad); y = pad + (i // 3) * (th + top)
        d.text((x, y), lab, font=f, fill='#3A2E3F'); sheet.paste(im.resize((tw, th), Image.LANCZOS), (x, y + 44))
    sheet.save(os.path.join(CIKTI, 'storyboard.jpg'), quality=90)
