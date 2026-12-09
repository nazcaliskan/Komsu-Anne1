"""Render sürücüsü. Örnekler:
  python3 hd/kur.py --sahne s5 --kareler 10.3,11.0,12.7        # tek kareler (PNG)
  python3 hd/kur.py --sahne s5 --cikti cikti/hd_s5_ornek.mp4   # sahnenin tamamı, 60 fps, seslendirmeyle
"""
import argparse, os, subprocess, sys, time
import multiprocessing as mp
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ortak as O

_mod = {}
def _kare(a):
    ad, t, bicim, alt = a
    if ad not in _mod: _mod[ad] = __import__(ad)
    return _mod[ad].kare(t, bicim, alt)

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--sahne", default="s5"); ap.add_argument("--bicim", default="dikey")
    ap.add_argument("--kareler"); ap.add_argument("--klasor", default="/tmp/claude-0/s/699535789069/scratchpad/kare")
    ap.add_argument("--cikti"); ap.add_argument("--bas", type=float); ap.add_argument("--son", type=float)
    ap.add_argument("--altkare", type=int, default=3); ap.add_argument("--is", type=int, default=4, dest="isci")
    a = ap.parse_args()
    m = __import__(a.sahne); bas = a.bas if a.bas is not None else m.ARALIK[0]; son = a.son if a.son is not None else m.ARALIK[1]
    if a.kareler:
        os.makedirs(a.klasor, exist_ok=True)
        ts = [float(x) for x in a.kareler.split(",")]
        with mp.Pool(min(a.isci, len(ts))) as p:
            for t, k in zip(ts, p.map(_kare, [(a.sahne, t, a.bicim, a.altkare) for t in ts])):
                cv2.imwrite(f"{a.klasor}/{a.sahne}_{a.bicim}_{t:05.2f}.png", k[..., ::-1])
        sys.exit()
    n0, n1 = int(round(bas * O.Z.FPS)), int(round(son * O.Z.FPS))
    W, H = (1080, 1920) if a.bicim == "dikey" else (1920, 1080)
    ses = f"{O.KOK}/cikti/ses/hd_seslendirme.wav"
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(O.Z.FPS), "-i", "-",
           "-ss", str(bas), "-t", str(son - bas), "-i", ses, "-c:v", "libx264", "-preset", "slow", "-crf", "15", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", a.cikti]
    ff = subprocess.Popen(cmd, stdin=subprocess.PIPE); t0 = time.time()
    with mp.Pool(a.isci) as p:
        for i, k in enumerate(p.imap(_kare, [(a.sahne, n / O.Z.FPS, a.bicim, a.altkare) for n in range(n0, n1)], chunksize=2)):
            ff.stdin.write(k.tobytes())
            if i % 30 == 0: print(f"{i}/{n1 - n0} kare, {time.time() - t0:.0f} sn", flush=True)
    ff.stdin.close(); ff.wait(); print("bitti", a.cikti, f"{time.time() - t0:.0f} sn")
