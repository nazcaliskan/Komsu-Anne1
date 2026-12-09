"""Kayıtların satır/kelime zamanlarını hizalamadan çıkarır; ses dosyasında sessizlikle doğrular."""
import json, sys, re, subprocess, numpy as np
from vo_hd_uret import SATIRLAR, KLASOR
def coz(seed):
    a = json.load(open(f"{KLASOR}/ezgi_{seed}.json"))
    ch, b, s = a["characters"], a["character_start_times_seconds"], a["character_end_times_seconds"]
    metin = "".join(ch); out = []; ara = 0
    for sat in SATIRLAR:
        i = metin.index(sat, ara); ara = i + len(sat)
        kel = [(m.group(), b[i + m.start()], s[i + m.end() - 1]) for m in re.finditer(r"[^\s.,;]+", sat)]
        out.append({"metin": sat, "bas": kel[0][1], "son": kel[-1][2], "kelimeler": kel})
    return out
if __name__ == "__main__":
    for seed in sys.argv[1:]:
        print("kayıt", seed)
        for x in coz(seed):
            print(f"  {x['bas']:6.2f}-{x['son']:6.2f} ({x['son']-x['bas']:.2f}) {x['metin']}")
            print("        " + "  ".join(f"{k}@{b-x['bas']:.2f}" for k, b, _ in x["kelimeler"]))
