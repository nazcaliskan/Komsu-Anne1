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
    _yuz(img, T, S, hy, k, renk, bak, lw)


def _yuz(img, T, S, hy, k, renk, bak, lw, eg=1.0):
    """Yüz: iri koyu gözler (içinde yıldız), yarı kapalı kapak, kirpik, çil, allık, dudak, kâkül, yıldız toka."""
    pal = PAL[renk]
    C = lambda pts, n=12: [tuple(q) for q in spline([T(*p) for p in pts], n)]
    ink = lambda pts, a=.85, w=None: pen_line(img, pts, MUREKKEP, w or lw, alpha=a)
    Hd = lambda x, y: (x * k, hy + y * k)
    CH = lambda pts, n=12: C([Hd(*p) for p in pts], n)
    circ = lambda cx, cy, rx, ry, a0=0, a1=6.3, n=40: [(T(*Hd(cx, cy))[0] + S(rx * k) * math.cos(a), T(*Hd(cx, cy))[1] - S(ry * k) * math.sin(a)) for a in np.linspace(a0, a1, n)]
    # yüz: geniş alın, sivrice çene
    face = CH([(0, .24), (-.17, .205), (-.262, .04), (-.25, -.10), (-.15, -.21), (0, -.262), (.15, -.21), (.25, -.10), (.262, .04), (.17, .205), (0, .24)])
    paint(img, poly(face, wobble=1.5), TEN, tex=.03, blotch=.05, rim=.14); ink(face, .75)
    for sx in (-1, 1):                                 # allık
        paint(img, B.ellipse(*T(*Hd(sx * .165, -.12)), S(.058 * k), S(.032 * k), wobble=0, soft=S(.02)), '#EC8580', alpha=.62)
    r = np.random.default_rng(8); fm = B.blank_mask(); d = ImageDraw.Draw(fm)   # çil
    for _ in range(30):
        px, py = T(*Hd(r.normal(0, .1), -.085 + r.normal(0, .026))); q = S(r.uniform(.0018, .0034)) * k / .8
        d.ellipse([px - q, py - q, px + q, py + q], fill=255)
    paint(img, to_arr(fm, wobble=0, soft=.5), '#8A5A44', alpha=.7)
    # gözler: iri, koyu, yarı kapalı kapak + uzun kirpik, içinde minik yıldız
    for sx in (-1, 1):
        ex, ey, rx, ry = sx * .135, -.045, .074 * eg, .07 * eg
        paint(img, B.ellipse(*T(*Hd(ex, ey)), S(rx * k), S(ry * k), wobble=.5), '#FFFEFA')
        ix, iy = ex + bak * .012, ey - .012
        paint(img, B.ellipse(*T(*Hd(ix, iy)), S(.058 * k * eg), S(.058 * k * eg), wobble=.5), '#2A1B19', tex=.04)
        paint(img, poly(star5(*T(*Hd(ix + .014, iy - .012)), S(.02 * k)), wobble=0, soft=.6), '#F3DC6E')
        paint(img, B.ellipse(*T(*Hd(ix - .022, iy + .004)), S(.007 * k), S(.007 * k), wobble=0), '#FFFEFA')
        a0, a1 = (.22, math.pi - .36) if sx > 0 else (.36, math.pi - .22)        # kapak: gözün üst kısmı
        lid = circ(ex, ey, rx * 1.03, ry * 1.04, a0, a1, 30)
        paint(img, poly(lid, wobble=0, soft=.7), '#F1C9B1')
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


def kiz2(img, X, base, Ht, renk='sari', bak=0.0, flip=1):
    """Moda illüstrasyonu oranlarında kız: ince uzun bacaklar, uzun dalgalı saç, ürün renginde trapez elbise; yüz whimsical."""
    pal = PAL[renk]
    T = lambda x, y: (X + x * Ht * flip, base - y * Ht); S = lambda v: v * Ht
    C = lambda pts, n=14: [tuple(q) for q in spline([T(*p) for p in pts], n)]
    lw = max(2, int(round(S(.0028))))
    ink = lambda pts, a=.85, w=None: pen_line(img, pts, MUREKKEP, w or lw, alpha=a)
    def limb(pts, w0, w1, col=TEN):                    # mürekkep konturlu ince uzuv
        p = C(pts); paint(img, B.stroke(p, S(w0) + 2 * lw, S(w1) + 2 * lw, wobble=.8), MUREKKEP, tex=0, blotch=0, alpha=.8)
        paint(img, B.stroke(p, S(w0), S(w1), wobble=.8), col, tex=.02)
    hy, k = .905, .30
    # arkadaki saç: bele kadar, dalgalı
    hair = C([(0, hy + .092), (-.062, hy + .078), (-.094, hy + .02), (-.10, hy - .06), (-.085, hy - .14), (-.115, hy - .22), (-.095, hy - .30), (-.125, hy - .38), (-.10, hy - .44),
              (-.06, hy - .40), (-.02, hy - .43), (.03, hy - .39), (.075, hy - .43), (.115, hy - .37), (.092, hy - .29), (.112, hy - .21), (.085, hy - .13), (.10, hy - .05), (.094, hy + .02), (.062, hy + .078), (0, hy + .092)])
    paint(img, poly(hair, wobble=2), SAC, tex=.10, ang=90, blotch=.1, rim=.15)
    # bacaklar: biri dik, diğeri hafif dışa
    limb([(-.028, .47), (-.05, .26), (-.082, .045)], .03, .014)
    limb([(.022, .47), (.016, .25), (.012, .04)], .03, .014)
    for (ax, ay, dx) in ((-.082, .045, -1), (.012, .04, 1)):          # sivri topuklu pabuç
        shoe = [T(ax - dx * .012, ay + .012), T(ax - dx * .016, ay - .03), T(ax - dx * .009, ay - .03), T(ax - dx * .003, ay - .012), T(ax + dx * .05, ay - .034), T(ax + dx * .012, ay + .006)]
        paint(img, poly(shoe, wobble=.6), pal[1], tex=.04); ink(shoe + [shoe[0]], .85)
    # geri kol: serbest, elinde kılıf
    limb([(-.058, .775), (-.092, .66), (-.105, .545)], .019, .013)
    q = [T(-.15, .555), T(-.085, .565), T(-.08, .47), T(-.145, .46)]
    paint(img, poly(q, wobble=1), PAL['sari'][2] if renk == 'sari' else pal[2], tex=.04); ink(q + [q[0]], .85)
    paint(img, B.ellipse(*T(-.105, .54), S(.012), S(.011), wobble=.4), TEN)
    # trapez elbise: ürün rengi + devekuşu noktaları
    dress = C([(-.056, .80), (-.064, .75), (-.058, .68), (-.075, .58), (-.112, .47), (-.06, .455), (0, .465), (.06, .455), (.108, .475), (.075, .58), (.058, .68), (.064, .75), (.056, .80), (.03, .815), (0, .79), (-.03, .815)], 8)
    dm = poly(dress + [dress[0]], wobble=1.5)
    paint(img, dm, pal[0], tex=.03, blotch=.16, rim=.3)
    paint(img, dm * np.clip((B.YY - T(0, .56)[1]) / S(.14), 0, 1), pal[1], alpha=.35)
    dots = B.blank_mask(); d = ImageDraw.Draw(dots); r = np.random.default_rng(3)
    for j in range(9):
        for i in range(7):
            px, py = T(-.115 + (i + (.5 if j % 2 else 0)) * .036 + r.uniform(-.005, .005), .47 + j * .038 + r.uniform(-.004, .004))
            d.ellipse([px - S(.006), py - S(.0045), px + S(.006), py + S(.0045)], fill=255)
    paint(img, to_arr(dots, wobble=.5, soft=.6) * dm, pal[3], alpha=.55)
    ink(dress + [dress[0]], .85)
    # öndeki kol: el belde
    limb([(.058, .775), (.125, .675), (.078, .60)], .019, .013)
    paint(img, B.ellipse(*T(.078, .60), S(.012), S(.011), wobble=.4), TEN)
    # boyun
    nk = [T(-.014, .845), T(.014, .845), T(.019, .802), T(0, .792), T(-.019, .802)]
    paint(img, poly(nk, wobble=.6), TEN, tex=.02); ink([nk[0], nk[4]], .6); ink([nk[1], nk[2]], .6)
    _yuz(img, T, S, hy, k, renk, bak * flip, lw, eg=.86)


def kiz3(img, X, base, Ht, renk='sari', flip=1, yuru=None, kol=1.0, sac=0.0, kirp=False, genlik=1.0, elbise=None, sac_renk=None, kilif='ayni'):
    """Doğal yüzlü, ince uzun moda illüstrasyonu kızı (karikatür değil): ince kontur + suluboya."""
    pal = PAL[renk]
    ep = elbise or (pal[0], pal[1], pal[3])          # (ana, koyu, desen rengi ya da None)
    kp = PAL[renk if kilif == 'ayni' else kilif] if kilif else None
    T = lambda x, y: (X + x * Ht * flip, base - y * Ht); S = lambda v: v * Ht
    C = lambda pts, n=14: [tuple(q) for q in spline([T(*p) for p in pts], n)]
    lw = max(2, int(round(S(.0024))))
    ink = lambda pts, a=.85, w=None: pen_line(img, pts, MUREKKEP, w or lw, alpha=a)
    def limb(pts, w0, w1, col=TEN):
        p = C(pts); paint(img, B.stroke(p, S(w0) + 2 * lw, S(w1) + 2 * lw, wobble=.8), MUREKKEP, tex=0, blotch=0, alpha=.75)
        paint(img, B.stroke(p, S(w0), S(w1), wobble=.8), col, tex=.02)
    hx, hy = .012, .918
    SACR = sac_renk or '#6B4630'                   # sıcak kestane
    # arkadaki saç: bele kadar, bir yana savrulan dalgalar
    sw = lambda p: (p[0] + sac * max(0.0, hy - .04 - p[1]) * .3, p[1])          # saç savrulması
    CS = lambda pts, n=14: C([sw(p) for p in pts], n)
    hair = CS([(hx, hy + .074), (hx - .05, hy + .06), (hx - .066, hy), (hx - .06, hy - .07), (hx - .085, hy - .15), (hx - .07, hy - .23), (hx - .105, hy - .31), (hx - .09, hy - .385), (hx - .13, hy - .43),
              (hx - .07, hy - .41), (hx - .03, hy - .36), (hx + .0, hy - .25), (hx + .03, hy - .33), (hx + .075, hy - .36), (hx + .06, hy - .28), (hx + .08, hy - .2), (hx + .058, hy - .12), (hx + .068, hy - .04), (hx + .062, hy + .02), (hx + .045, hy + .062), (hx, hy + .074)])
    paint(img, poly(hair, wobble=2), SACR, tex=.12, ang=90, blotch=.12, rim=.2)
    for xs in (-.062, -.04, .045):                      # saç telleri
        ink(CS([(hx + xs, hy - .05), (hx + xs - .018, hy - .15), (hx + xs - .004, hy - .24), (hx + xs - .03, hy - .34)], 10), .35)
    # bacaklar: dururken biri parmak ucunda; yürürken makas adım
    def pabuc(ax, ay, dx=1):
        sh = [T(ax - dx * .012, ay + .01), T(ax - dx * .016, ay - .034), T(ax - dx * .009, ay - .034), T(ax - dx * .004, ay - .01), T(ax + dx * .053, ay - .036), T(ax + dx * .012, ay + .008)]
        paint(img, poly(sh, wobble=.5), ep[1]); ink(sh + [sh[0]], .8)
    if yuru is None:
        limb([(-.03, .47), (-.052, .27), (-.10, .07)], .027, .012)
        sh = [T(-.092, .085), T(-.108, .078), T(-.118, .02), T(-.108, .018), T(-.1, .045)]
        paint(img, poly(sh, wobble=.5), ep[1]); ink(sh + [sh[0]], .8)
        limb([(.016, .47), (.004, .26), (-.008, .04)], .029, .013); pabuc(-.008, .04)
    else:
        for i in sorted((0, 1), key=lambda i: math.cos(yuru + i * math.pi)):       # arkadaki bacak önce
            ph = yuru + i * math.pi; sx_ = .06 * math.sin(ph) * genlik; up = .035 * max(0.0, math.cos(ph)) * genlik
            hip = (-.012 + i * .024, .47)
            limb([hip, (hip[0] + sx_ * .55 + .012 * max(0.0, math.cos(ph)), .26 + up * .6), (hip[0] + sx_, .04 + up)], .028, .013); pabuc(hip[0] + sx_, .04 + up)
    # serbest kol
    limb([(-.05, .79), (-.075, .68), (-.07, .57)], .017, .011)
    ch = C([(-.052, .80), (-.02, .818), (.02, .818), (.052, .80), (.045, .75), (-.045, .75)], 6)      # göğüs üstü + omuzlar
    paint(img, poly(ch, wobble=.8), TEN, tex=.02); ink(C([(-.052, .80), (-.02, .818)], 4), .6); ink(C([(.02, .818), (.052, .80)], 4), .6)
    # elbise: askılı, eteği bir yana uçuşan
    dress = C([(-.048, .805), (-.05, .74), (-.04, .665), (-.058, .59), (-.115, .475), (-.085, .445), (-.045, .462), (-.005, .44), (.035, .458), (.075, .44), (.085, .47), (.062, .59), (.046, .665), (.056, .74), (.05, .805), (.02, .775), (-.02, .775)], 8)
    dm = poly(dress + [dress[0]], wobble=1.5)
    paint(img, dm, ep[0], tex=.02, blotch=.2, rim=.25)
    paint(img, dm * np.clip((B.YY - T(0, .57)[1]) / S(.13), 0, 1), ep[1], alpha=.3)
    dots = B.blank_mask(); d = ImageDraw.Draw(dots); r = np.random.default_rng(3)
    for j in range(10):
        for i in range(7):
            px, py = T(-.115 + (i + (.5 if j % 2 else 0)) * .034 + r.uniform(-.004, .004), .455 + j * .036 + r.uniform(-.004, .004))
            d.ellipse([px - S(.0048), py - S(.0036), px + S(.0048), py + S(.0036)], fill=255)
    if ep[2]: paint(img, to_arr(dots, wobble=.5, soft=.6) * dm, ep[2], alpha=.5)
    ink(dress + [dress[0]], .8)
    for a_, b_ in (((-.02, .60), (-.07, .47)), ((.01, .60), (.0, .455)), ((.035, .60), (.06, .455))):     # etek kıvrımları
        ink(C([a_, ((a_[0] + b_[0]) / 2 - .006, (a_[1] + b_[1]) / 2), b_], 8), .3)
    for sx in (-1, 1): ink([T(sx * .046, .80), T(sx * .03 + hx * .3, .845)], .7)       # askılar
    # boyun + omuzlar
    nk = [T(hx - .013, .87), T(hx + .013, .87), T(.02, .815), T(0, .80), T(-.02, .815)]
    paint(img, poly(nk, wobble=.6), TEN, tex=.02); ink([nk[0], nk[4]], .6); ink([nk[1], nk[2]], .6)
    # kılıfı tutan kol: kol 0 = aşağıda, 1 = yüzünün yanında gösterir
    L = lambda p, q: (p[0] + (q[0] - p[0]) * kol, p[1] + (q[1] - p[1]) * kol)
    el, hd = L((.088, .69), (.105, .70)), L((.092, .585), (.118, .80))
    limb([(.05, .79), el, hd], .017, .011)
    if kp:
        q = [T(hd[0] + o[0], hd[1] + o[1]) for o in (L(a_, b_) for a_, b_ in zip([(-.03, .0), (.042, .006), (.047, -.098), (-.025, -.104)], [(-.036, .095), (.039, .08), (.051, -.02), (-.024, -.005)]))]
        qm = poly(q, wobble=.8); paint(img, qm, kp[0], tex=.04, blotch=.1)
        kd = B.blank_mask(); d = ImageDraw.Draw(kd); qa = np.asarray(q, np.float32)
        for j in range(5):
            for i in range(4):
                u, v = (i + .6 + (.4 if j % 2 else 0)) / 4.6, (j + .7) / 5.4
                px, py = (1 - u) * (1 - v) * qa[0] + u * (1 - v) * qa[1] + u * v * qa[2] + (1 - u) * v * qa[3]
                d.ellipse([px - S(.004), py - S(.003), px + S(.004), py + S(.003)], fill=255)
        paint(img, to_arr(kd, wobble=.3, soft=.5) * qm, kp[3], alpha=.6); ink(q + [q[0]], .85)
    hp = T(hd[0] + .003, hd[1] + .005); paint(img, B.ellipse(*hp, S(.011), S(.01), wobble=.4), TEN)
    ink([(hp[0] + S(.011) * math.cos(a), hp[1] + S(.01) * math.sin(a)) for a in np.linspace(0, 6.3, 16)], .6)
    # yüz: doğal oranlar
    F = lambda x, y: (hx + x, hy + y)
    face = C([F(0, .06), F(-.032, .05), F(-.046, .008), F(-.04, -.03), F(-.02, -.056), F(0, -.066), F(.02, -.056), F(.04, -.03), F(.046, .008), F(.032, .05), F(0, .06)])
    paint(img, poly(face, wobble=.8), TEN, tex=.02, blotch=.04, rim=.1); ink(face, .7)
    for sx in (-1, 1):
        paint(img, B.ellipse(*T(*F(sx * .027, -.022)), S(.012), S(.007), wobble=0, soft=S(.005)), '#EC8580', alpha=.5)
        ex, ey = sx * .02, -.002
        if not kirp: paint(img, B.ellipse(*T(*F(ex + .001, ey - .002)), S(.0058), S(.0062), wobble=0, soft=.6), '#2A1B19')   # göz
        ink(C([F(ex - .011, ey - .001), F(ex, ey + (-.006 if kirp else .006)), F(ex + .011, ey + .001)], 8), .95, lw + 1)                       # üst kapak
        ink([T(*F(ex + sx * .011, ey + .001)), T(*F(ex + sx * .017, ey + .007))], .9)                                       # kirpik ucu
        ink(C([F(ex - .012, ey + .018), F(ex + sx * .002, ey + .023), F(ex + .012, ey + .019)], 8), .6)                    # kaş
    ink(C([F(.001, -.014), F(.004, -.028), F(-.002, -.03)], 6), .55)                                                       # burun
    lip = C([F(-.011, -.043), F(-.004, -.039), F(0, -.041), F(.004, -.039), F(.011, -.043), F(0, -.05), F(-.011, -.043)], 6)
    paint(img, poly(lip, wobble=0, soft=.6), '#C4505A')
    # öndeki saç: yandan ayrık, yüzü çerçeveler
    top = C([F(-.012, .078), F(-.045, .062), F(-.058, .0), F(-.05, -.06), F(-.062, -.10), F(-.04, -.05), F(-.038, .01), F(-.02, .045), F(.01, .058),
             F(.036, .03), F(.045, -.02), F(.062, -.08), F(.056, .0), F(.046, .058), F(.015, .08)], 8)
    paint(img, poly(top + [top[0]], wobble=1), SACR, tex=.12, ang=90, blotch=.12)
    ink(C([F(.008, .06), F(.03, .035), F(.042, -.01)], 8), .3); ink(C([F(-.015, .05), F(-.036, .02), F(-.04, -.03)], 8), .3)
    tk = star5(*T(*F(.045, .045)), S(.011), rot=-1.2); paint(img, poly(tk, wobble=0, soft=.6), '#FFF3C4'); ink(tk + [tk[0]], .7)
    return hp


if __name__ == '__main__':
    import os
    img = sade.paper()
    kiz3(img, 330, 1620, 1450, 'sari')
    for i, c in enumerate(('mor', 'mavi', 'kirmizi')): kiz3(img, 760 + (i % 2) * 190, 760 + i * 500 - (i % 2) * 40, 620, c, flip=(1, -1, 1)[i])
    B.finish(img, vignette=0).save(os.path.join(sade.CIKTI, 'sade_kiz.png'))
