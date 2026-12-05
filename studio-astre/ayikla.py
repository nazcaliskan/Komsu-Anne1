"""Marka sahibinin çizimlerini kâğıttan ayıklar → şeffaf PNG (çizime dokunulmaz)."""
import os, sys, numpy as np, cv2
K = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(K, 'assets', 'cizimler')
# ad: (x0, y0, x1, y1) 0..1 oranlı kırpma
KIRP = {'mor': (.30, .28, .73, .80), 'sari': (.12, .18, .67, .73), 'mavi': (.15, .23, .83, .72), 'kirmizi': (.25, .17, .70, .71)}
for ad, (a, b, c, d) in KIRP.items():
    im = cv2.imread(os.path.join(D, ad + '.jpg')); h, w = im.shape[:2]
    im = im[int(b * h):int(d * h), int(a * w):int(c * w)].astype(np.float32)
    raw = cv2.cvtColor(im.astype(np.uint8), cv2.COLOR_BGR2HSV).astype(np.float32)
    pre = ((raw[..., 1] > 70) | (raw[..., 2] < 110)).astype(np.uint8)
    out_ = 1 - cv2.dilate(pre, np.ones((25, 25), np.uint8)).astype(np.float32)      # yalnızca kâğıt pikselleri
    paper = cv2.GaussianBlur(im * out_[..., None], (0, 0), 90) / (cv2.GaussianBlur(out_, (0, 0), 90)[..., None] + 1e-4)
    n = np.clip(im / np.maximum(paper, 1) * .98, 0, 1)                               # ışık + beyaz dengesi
    hsv = cv2.cvtColor((n * 255).astype(np.uint8), cv2.COLOR_BGR2HSV).astype(np.float32)
    sat, val = hsv[..., 1] / 255, hsv[..., 2] / 255
    m = ((sat > .22) | (val < .62)).astype(np.uint8) * 255
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    cnts, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    cnts = sorted(cnts, key=cv2.contourArea, reverse=True)
    big = cnts[0]; bx, by, bw, bh = cv2.boundingRect(big)
    keep = [k for k in cnts if cv2.contourArea(k) > 60 and cv2.pointPolygonTest(big, tuple(map(float, k[0][0])), True) > -45 and cv2.contourArea(k) > .003 * cv2.contourArea(big)]
    f = np.zeros_like(m); cv2.drawContours(f, keep, -1, 255, -1)
    f = cv2.morphologyEx(f, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    al = cv2.GaussianBlur(f, (0, 0), 1.2).astype(np.float32) / 255
    ys, xs = np.where(f > 0); y0, y1, x0, x1 = ys.min() - 6, ys.max() + 6, xs.min() - 6, xs.max() + 6
    y0, x0 = max(y0, 0), max(x0, 0)
    out = np.dstack([n * 255, al * 255]).astype(np.uint8)[y0:y1, x0:x1]
    cv2.imwrite(os.path.join(D, ad + '.png'), out); print(ad, out.shape)
# kontrol föyü
tiles = []
for ad in KIRP:
    p = cv2.imread(os.path.join(D, ad + '.png'), cv2.IMREAD_UNCHANGED).astype(np.float32); s = 420 / max(p.shape[:2])
    p = cv2.resize(p, None, fx=s, fy=s, interpolation=cv2.INTER_AREA); t = np.full((440, 440, 3), (120, 60, 90), np.float32)
    y, x = (440 - p.shape[0]) // 2, (440 - p.shape[1]) // 2; a = p[..., 3:] / 255
    t[y:y + p.shape[0], x:x + p.shape[1]] = t[y:y + p.shape[0], x:x + p.shape[1]] * (1 - a) + p[..., :3] * a; tiles.append(t)
cv2.imwrite(sys.argv[1], np.hstack(tiles).astype(np.uint8))
