"""Studio Astre – kız karakter (kodla çizilir) + marka sahibinin çizimlerini sahneye yerleştirme."""
import math, os
import numpy as np, cv2
from PIL import Image, ImageDraw
import boya as B
from boya import paint, poly, spline, stroke, to_arr

SKIN, SKIN_D = '#F7D6C2', '#E3A996'
HAIR, HAIR_HI = '#4A2536', '#8C4A5E'
DRESS, DRESS_D = '#FBF0DF', '#D9C3C9'
SASH = '#DE9C1C'


_ONBELLEK = {}


def place(img, ad, cx, cy, size, rot=0, flip=False, halo=None):
    """Sahibinin çizimi: yalnızca taşınır, ölçeklenir, döndürülür."""
    if ad not in _ONBELLEK:
        _ONBELLEK[ad] = cv2.imread(os.path.join(B.KOK, 'assets', 'cizimler', ad + '.png'), cv2.IMREAD_UNCHANGED).astype(np.float32)[..., [2, 1, 0, 3]] / 255
    p = _ONBELLEK[ad]
    if flip: p = p[:, ::-1]
    s = size / max(p.shape[:2]); p = cv2.resize(p, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
    h, w = p.shape[:2]; d = int(math.hypot(h, w)) + 4
    pad = np.zeros((d, d, 4), np.float32); pad[(d - h) // 2:(d - h) // 2 + h, (d - w) // 2:(d - w) // 2 + w] = p
    if rot: pad = cv2.warpAffine(pad, cv2.getRotationMatrix2D((d / 2, d / 2), rot, 1), (d, d), flags=cv2.INTER_LINEAR)
    x0, y0 = int(cx - d / 2), int(cy - d / 2)
    full = np.zeros((B.H, B.W, 4), np.float32)
    xs, ys = max(x0, 0), max(y0, 0); xe, ye = min(x0 + d, B.W), min(y0 + d, B.H)
    if xe <= xs or ye <= ys: return
    full[ys:ye, xs:xe] = pad[ys - y0:ye - y0, xs - x0:xe - x0]
    a = full[..., 3]
    if halo: B.glow(img, a, halo, 22, .28)
    img[:] = img * (1 - a[..., None]) + full[..., :3] * a[..., None]


def girl(img, X, base, Ht, arm=-0.2, flip=1, look=0.0):
    """Zarif, uzun saçlı genç kadın. arm: uzanan kolun açısı (rad, 0 = yatay, + yukarı). flip: 1 sağa uzanır, -1 sola."""
    T = lambda x, y: (X + x * Ht * flip, base - y * Ht)
    S = lambda v: v * Ht
    wave = lambda pts, n=14: [tuple(q) for q in spline([T(*p) for p in pts], n)]
    # arkadaki saç
    back = wave([(-.05, .985), (-.10, .91), (-.13, .80), (-.105, .70), (-.15, .60), (-.12, .50), (-.165, .42), (-.13, .36),
                 (-.07, .42), (.0, .40), (.07, .43), (.12, .37), (.135, .46), (.105, .55), (.135, .64), (.10, .73), (.12, .83), (.09, .92), (.045, .985), (0, 1.0)])
    paint(img, poly(back, wobble=2), HAIR, tex=.16, ang=90, rim=.2)
    hi = B.blank_mask(); d = ImageDraw.Draw(hi)
    for xs in (-.105, -.075, .07, .098):
        pts = wave([(xs, .86), (xs - .018, .76), (xs + .014, .66), (xs - .02, .56), (xs + .01, .48), (xs - .01, .42)], 10)
        for (x, y) in B.dense(pts): d.ellipse([x - S(.004), y - S(.004), x + S(.004), y + S(.004)], fill=255)
    paint(img, to_arr(hi, wobble=1), HAIR_HI, alpha=.8)
    # etek
    hem = [(-.24, .05), (-.19, .02), (-.13, .04), (-.07, .015), (-.01, .035), (.05, .015), (.10, .035), (.15, .02)]
    skirt = wave([(-.045, .635), (-.075, .50), (-.15, .25)] + hem + [(.105, .26), (.065, .50), (.045, .635)], 10)
    paint(img, poly(skirt, wobble=2), DRESS, tex=.05, ang=70, rim=.3)
    fold = B.blank_mask(); d = ImageDraw.Draw(fold)
    for x0, x1 in ((-.03, -.15), (.0, -.05), (.03, .06)):
        pts = wave([(x0, .60), ((x0 + x1) / 2, .34), (x1, .06)], 10)
        for i, (x, y) in enumerate(B.dense(pts)): r = S(.002 + .006 * i / 400); d.ellipse([x - r, y - r, x + r, y + r], fill=255)
    paint(img, to_arr(fold, wobble=1.5, soft=2.5), DRESS_D, alpha=.55)
    # ayakkabı uçları
    for fx in (-.035, .04):
        paint(img, poly(wave([(fx - .02, .03), (fx, .012), (fx + .03 , .0), (fx + .02, .03)], 6), wobble=0), HAIR)
    # geride kalan kol (eteği tutar)
    paint(img, stroke(wave([(-.07, .78), (-.09, .68), (-.10, .59)]), S(.024), S(.017), wobble=1), SKIN, tex=.04, rim=.3)
    # gövde + boyun
    bod = wave([(-.07, .80), (-.052, .72), (-.045, .635), (.045, .635), (.052, .72), (.07, .80), (.04, .822), (0, .805), (-.04, .822)], 8)
    paint(img, poly(bod, wobble=1.5), DRESS, tex=.05, ang=70, rim=.3)
    paint(img, poly([T(-.02, .87), T(.02, .87), T(.028, .818), T(0, .80), T(-.028, .818)], wobble=1), SKIN, tex=.04)
    paint(img, poly([T(-.022, .85), T(.022, .85), T(.02, .835), T(-.02, .835)], wobble=1, soft=2), SKIN_D, alpha=.5)
    paint(img, poly(wave([(-.047, .655), (0, .647), (.047, .655), (.046, .63), (0, .622), (-.046, .63)], 6), wobble=1), SASH, tex=.1)
    # kabarık kollar
    for sx in (-1, 1):
        paint(img, B.ellipse(*T(sx * .07, .79), S(.027), S(.03), wobble=1.5), DRESS, tex=.05, rim=.4)
    # uzanan kol
    sh = np.array([.07, .78]); el = sh + .105 * np.array([math.cos(arm - .5), math.sin(arm - .5)]); hd = el + .10 * np.array([math.cos(arm + .15), math.sin(arm + .15)])
    paint(img, stroke(wave([tuple(sh), tuple(el), tuple(hd)]), S(.024), S(.016), wobble=1), SKIN, tex=.04, rim=.3)
    paint(img, B.ellipse(*T(*hd), S(.016), S(.013), wobble=.5), SKIN)
    paint(img, B.ellipse(*T(.07, .79), S(.027), S(.03), wobble=1.5), DRESS, tex=.05, rim=.4)
    # baş
    hx, hy = look * .012, .918
    paint(img, B.ellipse(*T(hx, hy), S(.056), S(.068), wobble=.8), SKIN, tex=.04, rim=.25)
    paint(img, poly(wave([(hx - .04, hy - .03), (hx, hy - .076), (hx + .04, hy - .03)], 8), wobble=.5), SKIN)   # çene
    for sx in (-1, 1):   # allık
        paint(img, B.ellipse(*T(hx + sx * .028, hy - .02), S(.014), S(.009), wobble=0, soft=S(.006)), '#F08FA0', alpha=.55)
    f = B.blank_mask(); d = ImageDraw.Draw(f); lw = max(2, int(S(.0045)))
    for sx in (-1, 1):   # kapalı gözler + kirpik, kaş
        ex, ey = hx + sx * .024 + look * .004, hy - .004
        pts = wave([(ex - .012, ey), (ex, ey - .008), (ex + .012, ey)], 8); d.line(pts, fill=255, width=lw)
        ox = ex + sx * .012 * flip * flip
        d.line([T(ex + sx * .012, ey), T(ex + sx * .019, ey + .006)], fill=255, width=lw)
        d.line(wave([(ex - .013, ey + .02), (ex, ey + .025), (ex + .013, ey + .021)], 6), fill=255, width=max(1, lw - 1))
    d.line(wave([(hx + look * .004, hy - .012), (hx + .004 + look * .004, hy - .026), (hx - .002, hy - .028)], 6), fill=255, width=max(1, lw - 1))
    paint(img, to_arr(f, wobble=0, soft=.6), '#3A1C28')
    paint(img, poly(wave([(hx - .011, hy - .042), (hx - .004, hy - .039), (hx, hy - .041), (hx + .004, hy - .039), (hx + .011, hy - .042), (hx, hy - .049)], 6), wobble=0, soft=.6), '#C8455F')
    # öndeki saç: ortadan ayrık
    for sx in (-1, 1):
        fr = wave([(hx, hy + .076), (hx + sx * .045, hy + .068), (hx + sx * .068, hy + .02), (hx + sx * .066, hy - .05), (hx + sx * .085, hy - .13),
                   (hx + sx * .058, hy - .09), (hx + sx * .05, hy - .01), (hx + sx * .034, hy + .038), (hx, hy + .05)], 8)
        paint(img, poly(fr, wobble=1), HAIR, tex=.16, ang=90)
    # saçta minik yıldızlar
    for sx, sy, r in ((-.05, .95, .012), (.058, .90, .009), (-.075, .80, .008)):
        s = B.star4(*T(hx + sx, sy), S(r), .2); B.glow(img, s, '#FFD27A', 5, .7); paint(img, s, '#FFF2C8')


if __name__ == '__main__':
    img = B.new(); img[:] = B.hexc('#5F4FA3')
    girl(img, 300, 1800, 1500, arm=.3); girl(img, 820, 1800, 800, arm=-.2, flip=-1)
    B.finish(img).save('/tmp/claude-0/s/988086118650/scratchpad/girl.png')
