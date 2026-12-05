"""Studio Astre – elle boyanmış görünümlü 2.5D çizim araçları (numpy / Pillow / OpenCV)."""
import math, os
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
KOK = os.path.dirname(os.path.abspath(__file__))
rng = np.random.default_rng(7)


def hexc(h):
    h = h.lstrip('#')
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255.0


def _noise(scale, seed):
    r = np.random.default_rng(seed)
    small = r.random((H // scale + 2, W // scale + 2)).astype(np.float32)
    return cv2.resize(small, (W, H), interpolation=cv2.INTER_CUBIC) - 0.5


def _streak(angle, seed, length=60):
    r = np.random.default_rng(seed)
    n = r.random((H + 400, W + 400)).astype(np.float32)
    n = cv2.blur(n, (length, 2))
    M = cv2.getRotationMatrix2D(((W + 400) / 2, (H + 400) / 2), angle, 1)
    n = cv2.warpAffine(n, M, (W + 400, H + 400), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    n = n[200:200 + H, 200:200 + W]
    return (n - n.mean()) / (n.std() + 1e-6)


GRAIN = _noise(1, 1)
BLOTCH = _noise(90, 2) * 2
STREAKS = {a: _streak(a, 10 + i) for i, a in enumerate((0, 25, 70, 90, -30))}
DX = [_noise(26, 20 + i) for i in range(3)]
DY = [_noise(26, 30 + i) for i in range(3)]
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)


def new():
    return np.zeros((H, W, 3), np.float32)


def blank_mask():
    return Image.new('L', (W, H), 0)


def to_arr(m, wobble=5.0, soft=0.9, k=0):
    """PIL maskesi → 0..1 dizi; yalnızca dolu bölgede işlem yapar (hız)."""
    out = np.zeros((H, W), np.float32)
    bb = m.getbbox()
    if bb is None:
        return out
    p = int(8 + wobble * 2.2 + soft * 3)
    x0, y0, x1, y1 = max(bb[0] - p, 0), max(bb[1] - p, 0), min(bb[2] + p, W), min(bb[3] + p, H)
    a = np.asarray(m.crop((x0, y0, x1, y1)), np.float32) / 255.0
    if wobble:
        a = cv2.remap(a, XX[y0:y1, x0:x1] - x0 + DX[k % 3][y0:y1, x0:x1] * wobble * 2, YY[y0:y1, x0:x1] - y0 + DY[k % 3][y0:y1, x0:x1] * wobble * 2,
                      cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    if soft:
        a = cv2.GaussianBlur(a, (0, 0), soft)
    out[y0:y1, x0:x1] = a
    return out


def paint(img, a, color, tex=0.10, ang=25, blotch=0.07, grain=0.035, alpha=1.0, rim=0.0):
    """a: 0..1 maske. Renk, fırça izi + leke + grenle boyanır (yalnızca maskenin kapladığı bölgede)."""
    x, y, w, h = cv2.boundingRect((a > 0.004).astype(np.uint8))
    if w == 0:
        return
    sl = (slice(y, y + h), slice(x, x + w)); a = a[sl]
    c = hexc(color) if isinstance(color, str) else np.asarray(color, np.float32)
    mod = 1 + tex * 0.5 * STREAKS[ang][sl] + blotch * BLOTCH[sl] + grain * GRAIN[sl] * 2
    if rim:
        inner = cv2.GaussianBlur(a, (0, 0), 14)
        mod = mod * (1 - rim * (1 - inner) * a)
    col = np.clip(c[None, None, :] * mod[..., None], 0, 1)
    aa = (a * alpha)[..., None]
    img[sl] = img[sl] * (1 - aa) + col * aa


def poly(pts, **kw):
    m = blank_mask()
    ImageDraw.Draw(m).polygon([tuple(p) for p in pts], fill=255)
    return to_arr(m, **kw)


def ellipse(cx, cy, rx, ry, rot=0, **kw):
    t = np.linspace(0, 2 * math.pi, 60)
    x, y = rx * np.cos(t), ry * np.sin(t)
    c, s = math.cos(rot), math.sin(rot)
    return poly(np.stack([cx + x * c - y * s, cy + x * s + y * c], 1), **kw)


def spline(pts, n=24):
    """Catmull-Rom eğrisi."""
    p = np.asarray(pts, np.float32)
    p = np.vstack([p[0], p, p[-1]])
    out = []
    for i in range(1, len(p) - 2):
        for t in np.linspace(0, 1, n, endpoint=False):
            t2, t3 = t * t, t * t * t
            out.append(0.5 * ((2 * p[i]) + (-p[i - 1] + p[i + 1]) * t +
                              (2 * p[i - 1] - 5 * p[i] + 4 * p[i + 1] - p[i + 2]) * t2 +
                              (-p[i - 1] + 3 * p[i] - 3 * p[i + 1] + p[i + 2]) * t3))
    out.append(p[-2])
    return np.array(out)


def dense(pts, step=2.0):
    """Noktaları eşit ve sık aralıkla yeniden örnekler (boncuklanmayı önler)."""
    p = np.asarray(pts, np.float32)
    seg = np.linalg.norm(np.diff(p, axis=0), axis=1)
    s = np.concatenate([[0], np.cumsum(seg)])
    if s[-1] < step: return [tuple(q) for q in p]
    t = np.arange(0, s[-1], step)
    return list(zip(np.interp(t, s, p[:, 0]), np.interp(t, s, p[:, 1])))


def stroke(pts, w0, w1=None, **kw):
    """Kalınlığı w0→w1 değişen fırça çizgisi."""
    w1 = w0 if w1 is None else w1
    m = blank_mask(); d = ImageDraw.Draw(m)
    pts = dense(pts); n = len(pts)
    for i, (x, y) in enumerate(pts):
        r = (w0 + (w1 - w0) * i / max(1, n - 1)) / 2
        d.ellipse([x - r, y - r, x + r, y + r], fill=255)
    return to_arr(m, **kw)


def dashed(pts, w, on=26, off=18, phase=0):
    """Eğri boyunca kesik çizgi maskesi (dikiş / rota)."""
    pts = np.asarray(pts, np.float32)
    seg = np.linalg.norm(np.diff(pts, axis=0), axis=1)
    s = np.concatenate([[0], np.cumsum(seg)])
    m = blank_mask(); d = ImageDraw.Draw(m)
    for i in range(len(pts) - 1):
        if ((s[i] + phase) % (on + off)) < on:
            d.line([tuple(pts[i]), tuple(pts[i + 1])], fill=255, width=int(w))
    return to_arr(m, wobble=1.5, soft=0.8)


def glow(img, a, color, radius=18, strength=0.7):
    c = hexc(color)
    g = cv2.GaussianBlur(a, (0, 0), radius) * strength + cv2.GaussianBlur(a, (0, 0), radius * 3) * strength * 0.6
    img[:] = np.clip(img + g[..., None] * c[None, None, :], 0, 1)


def star4(cx, cy, r, rot=0.0, thin=0.22):
    pts = []
    for i in range(8):
        rr = r if i % 2 == 0 else r * thin
        a = rot + i * math.pi / 4
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return poly(pts, wobble=0, soft=0.7)


def font(name, size):
    return ImageFont.truetype(os.path.join(KOK, 'assets', 'fonts', name), size)


def text_mask(txt, f, cx, cy, rot=0):
    m = blank_mask(); d = ImageDraw.Draw(m)
    l, t, r, b = d.textbbox((0, 0), txt, font=f)
    d.text((cx - (l + r) / 2, cy - (t + b) / 2), txt, font=f, fill=255)
    if rot:
        m = m.rotate(rot, resample=Image.BICUBIC, center=(cx, cy))
    return to_arr(m, wobble=0.6, soft=0.5)


def vgrad(stops):
    """[(y, hex)] dikey geçiş."""
    ys = np.array([s[0] for s in stops], np.float32)
    cs = np.stack([hexc(s[1]) for s in stops])
    out = np.stack([np.interp(np.arange(H), ys, cs[:, i]) for i in range(3)], 1)
    return np.repeat(out[:, None, :], W, 1).astype(np.float32)


def finish(img, vignette=0.22):
    d = np.sqrt(((XX - W / 2) / (W * 0.75)) ** 2 + ((YY - H / 2) / (H * 0.75)) ** 2)
    out = img * (1 - vignette * np.clip(d - 0.35, 0, 1) ** 1.5)[..., None]
    out = out * (1 + 0.05 * GRAIN[..., None] * 2)          # kâğıt greni
    return Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8))


def logo_layer(size):
    """Resmî logoyu ekran görüntüsünden ayıklar (yalnızca ölçeklenir)."""
    im = Image.open(os.path.join(KOK, 'assets', 'logo_ekran.jpg')).convert('L').crop((150, 600, 800, 1250))
    a = 1 - np.asarray(im, np.float32) / 255.0
    yy, xx = np.mgrid[0:650, 0:650]
    a[(xx - 325) ** 2 + (yy - 325) ** 2 > 292 ** 2] = 0     # daire dışı
    a[(xx - 548) ** 2 + (yy - 572) ** 2 < 52 ** 2] = 0      # düzenle düğmesi
    a = np.clip((a - 0.25) / 0.5, 0, 1)
    return cv2.resize(a, (size, size), interpolation=cv2.INTER_AREA)
