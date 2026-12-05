"""Studio Astre teaser sesi: efektler kodla sentezlenir, seslendirme (ElevenLabs) üstüne oturur. Müzik yok."""
import os, subprocess, sys
import numpy as np
from scipy import signal
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SR, SURE = 48000, 12.0
D = os.path.dirname(os.path.abspath(__file__)); rng = np.random.default_rng(5)
Z = dict(yildiz=(.25, 1.1), cerceve=(1.35, 3.0), boya=(2.8, 3.7), sari=3.6, yuru=(4.0, 6.2), kol=6.4, zipla=6.95, rota=(6.9, 8.6), mavi=7.3, yazi1=(8.3, 10.3), yazi2=(10.5, 11.3))
VO = [('vo1.mp3', .45), ('vo2.mp3', 8.75), ('vo3.mp3', 10.6)]

tt = lambda dur: np.arange(int(dur * SR)) / SR
def suz(x, f, tur='low', q=2): return signal.sosfilt(signal.butter(q, f, tur, fs=SR, output='sos'), x)
def koy(buf, x, t, g=1.0, pan=0.0):
    i = int(t * SR); x = x[:len(buf) - i]; a = (pan + 1) * np.pi / 4
    buf[i:i + len(x), 0] += x * np.cos(a) * g; buf[i:i + len(x), 1] += x * np.sin(a) * g

def karalama(dur, hiz=7.0):
    """Kâğıtta kalem: bant geçiren gürültü, vuruş vuruş."""
    n = int(dur * SR); x = suz(rng.standard_normal(n), [1800, 7500], 'band'); env = np.zeros(n); t = 0.0
    while t < dur:
        L = rng.uniform(.06, .16); i = int(t * SR); m = min(int(L * SR), n - i)
        if m > 10: env[i:i + m] = np.sin(np.linspace(0, np.pi, m)) ** .6 * rng.uniform(.5, 1)
        t += L + rng.uniform(.0, .05)
    return x * suz(env, 60) * np.minimum(1, np.minimum(np.arange(n), n - np.arange(n)) / (.03 * SR))

def can(f, dur=1.6, vel=.5):
    t = tt(dur); return sum(g * np.sin(2 * np.pi * f * k * t) * np.exp(-t * d) for k, g, d in [(1, 1, 3), (2.76, .3, 6), (5.4, .12, 10)]) * vel
def pop(f=420, vel=.6):
    t = tt(.14); return np.sin(2 * np.pi * np.cumsum(f * (1 + 1.6 * np.exp(-t * 45))) / SR) * np.exp(-t * 28) * vel
def his(dur, f0, f1, vel=1.0):
    n = int(dur * SR); x = rng.standard_normal(n); f = np.geomspace(f0, f1, n); out = np.zeros(n); zi = None
    for i in range(0, n, 256):
        sos = signal.butter(1, [f[i] / 1.4, min(f[i] * 1.4, SR * .45)], 'band', fs=SR, output='sos')
        if zi is None: zi = np.zeros((sos.shape[0], 2))
        out[i:i + 256], zi = signal.sosfilt(sos, x[i:i + 256], zi=zi)
    return out * np.sin(np.linspace(0, np.pi, n)) ** 1.5 * vel
def adim(vel=.25):
    t = tt(.06); return (suz(rng.standard_normal(len(t)), [900, 2600], 'band') * np.exp(-t * 90) + .5 * np.sin(2 * np.pi * 180 * t) * np.exp(-t * 70)) * vel

buf = np.zeros((int(SURE * SR), 2))
if len(sys.argv) > 1 and sys.argv[1] == 'v2':                    # renkli sürüm: rüzgâr, uçurtmalar, adımlar, etiket, kalem
    CIKIS = 'miks2.wav'
    koy(buf, suz(his(5.0, 250, 900, .10), 1500), 0, 1, -.2); koy(buf, suz(his(6.0, 300, 700, .06), 1200), 5.5, 1, .2)       # hafif rüzgâr
    for k, t0 in enumerate((.3, 1.1, 1.9, 3.0, 5.9, 7.0)): koy(buf, his(.45, 500, 1800, .07), t0, 1, (-.5, .4, 0, .5, -.3, .3)[k])   # uçurtma hışırtısı
    for f, dt in ((1568, 0), (2093, .09), (2637, .18)): koy(buf, can(f, 1.6, .14), .15 + dt, 1, 0)
    for k in range(7): koy(buf, adim(.2 * (1 - .07 * k)), 2.2 + .17 + k * (1 / 3), 1, -.6 + .1 * k)
    for f, dt in ((1318, 0), (1976, .1)): koy(buf, can(f, 1.2, .12), 5.0 + dt, 1, 0)
    koy(buf, his(1.4, 900, 2600, .08), 5.6, 1, -.3)                                                                        # sarı karakter geçer
    koy(buf, his(.5, 300, 1200, .12), 7.4, 1, 0); koy(buf, pop(300, .4), 7.95, 1, 0)                                       # etiket
    for (a_, b_), g in (((8.3, 10.3), .22), ((10.5, 11.3), .18)): koy(buf, karalama(b_ - a_), a_, g, 0)
    for f, dt in ((1568, 0), (2093, .1), (3136, .2)): koy(buf, can(f, 2.0, .13), 11.3 + dt, 1, 0)
else:
    CIKIS = 'miks.wav'
    for (a, b), pan, g in ((Z['yildiz'], 0, .22), (Z['cerceve'], .25, .2), (Z['yazi1'], 0, .22), (Z['yazi2'], 0, .18)): koy(buf, karalama(b - a), a, g, pan)
    for f, dt in ((1568, 0), (2093, .09), (2637, .18)): koy(buf, can(f, 1.6, .16), Z['yildiz'][1] + dt, 1, 0)             # yıldız tamamlanır
    koy(buf, his(.95, 350, 2200, .16), Z['boya'][0], 1, .25)                                                              # suluboya
    koy(buf, pop(430, .5), Z['sari'], 1, .3); koy(buf, pop(560, .35), Z['zipla'], 1, .3); koy(buf, pop(360, .35), Z['mavi'] + .7, 1, .5)
    for k in range(7): koy(buf, adim(.22 * (1 - .08 * k)), Z['yuru'][0] + .17 + k * (1 / 3), 1, -.6 + .06 * k)             # topuk sesleri
    for f, dt in ((1318, 0), (1976, .1)): koy(buf, can(f, 1.2, .12), Z['kol'] + .3 + dt, 1, -.4)                           # kılıfı gösterir
    koy(buf, his(1.5, 900, 3200, .13), Z['rota'][0] + .1, 1, .5)                                                           # kâğıt uçak
    for f, dt in ((1568, 0), (2093, .1), (3136, .2)): koy(buf, can(f, 2.0, .13), Z['yazi2'][1] + dt, 1, 0)                 # kapanış ışıltısı
buf = suz(buf.T, 90, 'high').T
def oku(p):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout
    x = np.frombuffer(raw, np.float32).astype(np.float64); return x / (np.sqrt(np.mean(x[np.abs(x) > .01] ** 2)) + 1e-9) * .16
for f, t in VO:
    x = oku(os.path.join(D, f)); koy(buf, x, t, 1, 0); print(f, round(t, 2), round(t + len(x) / SR, 2))
buf /= max(1.0, np.abs(buf).max() / .9)
import wave
with wave.open(os.path.join(D, 'ham.wav'), 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((buf * 32767).astype(np.int16).tobytes())
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(D, 'ham.wav'), '-af', 'loudnorm=I=-14:TP=-1.25:LRA=11', '-ar', '48000', os.path.join(D, CIKIS)], check=True)
os.remove(os.path.join(D, 'ham.wav'))
