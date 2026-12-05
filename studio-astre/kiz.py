"""Studio Astre – whimsical kız: iri baş, yıldızlı iri gözler, çil, allık; ince mürekkep kontur + suluboya dolgu."""
import math
import numpy as np
from PIL import ImageDraw
import boya as B
from boya import paint, poly, spline, to_arr
import sade
from sade import pen_line, MUREKKEP, PAL

TEN, SAC, SAC_HI = '#F6D2B8', '#3A2A26', '#5A4038'


def star5(cx, cy, r, rot=-math.pi / 2):
    return [(cx + (r if i % 2 == 0 else r * .42) * math.cos(rot + i * math.pi / 5), cy + (r if i % 2 == 0 else r * .42) * math.sin(rot + i * math.pi / 5)) for i in range(10)]


def kiz(img, X, base, Ht, renk='sari', bak=0.0, kilif=True):
    """X: orta, base: ayak hizası, Ht: boy. renk: elbise = ürün rengi. bak: bakış (-1 sol … 1 sağ)."""
    pal = PAL[renk]
    T = lambda x, y: (X + x * Ht, base - y * Ht); S = lambda v: v * Ht
    C = lambda pts, n=12: [tuple(q) for q in spline([T(*p) for p in pts], n)]
    lw = max(2, int(round(S(.0032))))
    ink = lambda pts, a=.85, w=None: pen_line(img, pts, MUREKKEP, w or lw, alpha=a)
    hy, k = .745, .80                                  # baş merkezi, baş ölçeği
    Hd = lambda x, y: (x * k, hy + y * k)              # başa göre koordinat
    CH = lambda pts, n=12: C([Hd(*p) for p in pts], n)
    circ = lambda cx, cy, rx, ry, a0=0, a1=6.3, n=40: [(T(*Hd(cx, cy))[0] + S(rx * k) * math.cos(a), T(*Hd(cx, cy))[1] - S(ry * k) * math.sin(a)) for a in np.linspace(a0, a1, n)]
    # arkadaki saç: uzun, dalgalı, bele kadar
    hair = CH([(0, .29), (-.2, .255), (-.305, .08), (-.31, -.12), (-.27, -.30), (-.31, -.44), (-.26, -.58), (-.30, -.70), (-.20, -.66),
               (-.13, -.52), (0, -.40), (.13, -.52), (.20, -.66), (.30, -.70), (.26, -.58), (.31, -.44), (.27, -.30), (.31, -.12), (.305, .08), (.2, .255), (0, .29)])
    paint(img, poly(hair, wobble=2), SAC, tex=.10, ang=90, blotch=.1, rim=.15)
    # bacaklar: ince uzun + sivri pabuç
    for sx in (-1, 1):
        x = sx * .034
        leg = [T(x - .011, .26), T(x + .011, .26), T(x + .008, .025), T(x - .008, .025)]
        paint(img, poly(leg, wobble=1), TEN, tex=.03); ink(leg + [leg[0]], .65)
        shoe = [T(x - sx * .013, .032), T(x - sx * .014, .004), T(x + sx * .05, .0), T(x + sx * .012, .034)]
        paint(img, poly(shoe, wobble=.8), pal[1], tex=.04); ink(shoe + [shoe[0]], .8)
    # kollar
    for sx in (-1, 1):
        arm = C([(sx * .055, .50), (sx * .092, .42), (sx * (.05 if kilif else .1), .345)], 10)
        paint(img, B.stroke(arm, S(.017), S(.013), wobble=1), TEN, tex=.03)
    # elbise: ürün rengi, askılı
    dress = C([(-.052, .52), (-.062, .44), (-.115, .255), (-.06, .24), (0, .25), (.06, .24), (.115, .255), (.062, .44), (.052, .52), (0, .50)], 8)
    paint(img, poly(dress + [dress[0]], wobble=2), pal[0], tex=.03, blotch=.16, rim=.3)
    paint(img, poly(C([(-.105, .29), (-.06, .243), (0, .253), (.06, .243), (.113, .258), (.10, .30), (0, .285)], 8), wobble=2, soft=3), pal[1], alpha=.4)
    ink(dress + [dress[0]], .8)
    for sx in (-1, 1): ink([T(sx * .045, .515), T(sx * .035, .56)], .8)
    if kilif:                                          # elinde minik pasaport kılıfı
        q = [T(-.045, .42), T(.04, .432), T(.05, .335), T(-.038, .322)]
        paint(img, poly(q, wobble=1), PAL['sari'][2] if renk == 'sari' else PAL['sari'][0], tex=.04); ink(q + [q[0]], .85)
        for sx in (-1, 1):
            cx_, cy_ = T(sx * .048, .372); paint(img, B.ellipse(cx_, cy_, S(.014), S(.012), wobble=.5), TEN)
            ink([(cx_ + S(.014) * math.cos(a), cy_ + S(.012) * math.sin(a)) for a in np.linspace(0, 6.3, 20)], .65)
    # boyun
    paint(img, poly([T(-.017, .575), T(.017, .575), T(.02, .51), T(-.02, .51)], wobble=1), TEN, tex=.03)
    # yüz: geniş alın, sivrice çene
    face = CH([(0, .24), (-.17, .205), (-.262, .04), (-.25, -.10), (-.15, -.21), (0, -.262), (.15, -.21), (.25, -.10), (.262, .04), (.17, .205), (0, .24)])
    paint(img, poly(face, wobble=1.5), TEN, tex=.03, blotch=.05, rim=.14); ink(face, .75)
    for sx in (-1, 1):                                 # allık
        paint(img, B.ellipse(*T(*Hd(sx * .165, -.12)), S(.058 * k), S(.032 * k), wobble=0, soft=S(.02)), '#EC8580', alpha=.62)
    r = np.random.default_rng(8); fm = B.blank_mask(); d = ImageDraw.Draw(fm)   # çil
    for _ in range(30):
        px, py = T(*Hd(r.normal(0, .1), -.085 + r.normal(0, .026))); q = S(r.uniform(.0018, .0034))
        d.ellipse([px - q, py - q, px + q, py + q], fill=255)
    paint(img, to_arr(fm, wobble=0, soft=.5), '#8A5A44', alpha=.7)
    # gözler: iri, koyu, yarı kapalı kapak + uzun kirpik, içinde minik yıldız
    for sx in (-1, 1):
        ex, ey, rx, ry = sx * .135, -.045, .074, .07
        paint(img, B.ellipse(*T(*Hd(ex, ey)), S(rx * k), S(ry * k), wobble=.5), '#FFFEFA')
        ix, iy = ex + bak * .012, ey - .012
        paint(img, B.ellipse(*T(*Hd(ix, iy)), S(.058 * k), S(.058 * k), wobble=.5), '#2A1B19', tex=.04)
        paint(img, poly(star5(*T(*Hd(ix + .014, iy - .012)), S(.02 * k)), wobble=0, soft=.6), '#F3DC6E')
        paint(img, B.ellipse(*T(*Hd(ix - .022, iy + .004)), S(.007 * k), S(.007 * k), wobble=0), '#FFFEFA')
        a0, a1 = (.22, math.pi - .36) if sx > 0 else (.36, math.pi - .22)        # kapak: gözün üst kısmı
        lid = circ(ex, ey, rx * 1.03, ry * 1.04, a0, a1, 30)
        paint(img, poly(lid, wobble=0, soft=.7), '#EDBFA6')
        ink(circ(ex, ey, rx, ry, a1, a0 + 6.283, 30), .8)                     # alt çizgi ince
        ink([lid[0], lid[-1]], .95, lw + 2)                                   # kirpik dibi: kalın
        out = lid[0] if sx > 0 else lid[-1]                                   # dış köşe
        for j, (dx, dy) in enumerate(((.05, .012), (.047, .034), (.036, .054))):
            ink(C([(0, 0)], 1) if False else [out, (out[0] + sx * S(dx * k), out[1] - S(dy * k))], .9, lw + (1 if j == 0 else 0))
        ink(circ(ex, ey, rx * 1.03, ry * 1.04, a0 + .15, a1 - .15, 24), .55)   # kapak kıvrımı
        ink(CH([(ex - sx * .05, ey + .112), (ex + sx * .01, ey + .13), (ex + sx * .07, ey + .118)], 8), .75)   # kaş
    # burun + dudak
    nx, ny = T(*Hd(0, -.118)); paint(img, B.ellipse(nx, ny, S(.014 * k), S(.011 * k), wobble=0, soft=1.5), '#EFA08E', alpha=.8)
    ink([(nx + S(.016 * k) * math.cos(a), ny + S(.012 * k) * math.sin(a)) for a in np.linspace(.5, 2.7, 14)], .7)
    lip = CH([(-.028, -.178), (-.012, -.166), (0, -.172), (.012, -.166), (.028, -.178), (.012, -.198), (-.012, -.198), (-.028, -.178)], 6)
    paint(img, poly(lip, wobble=0, soft=.7), '#C4424F'); ink(CH([(-.03, -.179), (0, -.183), (.03, -.179)], 6), .6)
    # kâkül: seyrek, hafif düzensiz
    bang = CH([(-.262, .03), (-.19, .195), (0, .25), (.19, .195), (.262, .03)], 10)
    zig = [(.262, .03), (.225, .10), (.19, .045), (.13, .16), (.075, .085), (.02, .185), (-.03, .10), (-.10, .17), (-.155, .06), (-.215, .115), (-.262, .03)]
    paint(img, poly(bang + [T(*Hd(*p)) for p in zig], wobble=1.2), SAC, tex=.10, ang=90, blotch=.1)
    tk = star5(*T(*Hd(.215, .19)), S(.034 * k), rot=-1.2); paint(img, poly(tk, wobble=0, soft=.7), '#F4C75C' if renk == 'sari' else pal[2]); ink(tk + [tk[0]], .8)


if __name__ == '__main__':
    import os
    img = sade.paper()
    kiz(img, 540, 1500, 1250, 'sari')
    for i, c in enumerate(('mor', 'mavi', 'kirmizi')): kiz(img, 220 + i * 320, 1860, 300, c, bak=(-1, 0, 1)[i])
    B.finish(img, vignette=0).save(os.path.join(sade.CIKTI, 'sade_kiz.png'))
