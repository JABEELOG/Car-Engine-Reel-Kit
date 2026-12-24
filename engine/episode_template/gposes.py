"""the little mechanic's acting, one PNG per 1/30 s -> build/gp"""
import json, math, os, sys, wave, numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); K_ = os.path.dirname(os.path.dirname(H)); K_ = K_ if os.path.exists(os.path.join(K_, "engine", "kit.py")) else os.path.dirname(K_); sys.path[:0] = [os.path.join(K_, "engine"), os.path.join(K_, "engine", "lib")]; os.chdir(H)
import mechanic as D
from mechanic import *
from gt import *
CW, CH, K, FX, FY = 960, 1000, .9, 520, 880; w_ = wave.open("build/voice.wav"); SR = w_.getframerate(); V = np.frombuffer(w_.readframes(w_.getnframes()), np.int16).astype(np.float32).reshape(-1, w_.getnchannels())[:, 0] / 32768
FS = sorted({int(a * 30 + 1e-6) + j for a, b in RG for j in range(int((b - a) * 30) + 2)}); amp = {f: float(np.sqrt((V[max(0, int((f / 30 - .02) * SR)):int((f / 30 + .035) * SR)] ** 2).mean())) for f in FS}; p85 = np.percentile([a for a in amp.values() if a > .01], 85); amp = {f: min(1, a / p85) for f, a in amp.items()}
BEEP = json.load(open("build/beeps.json")); O_ = "open"; from keys import *
KEYS.sort(key=lambda k: k[0]); Q0 = dict(m="tuwa", aL=(-176, -350), aR=(214, -372), bL=30, bR=-30, hL=(FI, -100), hR=(FI, -34), lean=3, tilt=-3, dx=10, legs=((-66, 12), (40, 12)), ride=1, soot=0, tool=1)
def at(t):
    p = dict(Q0)
    for a, k in KEYS:
        if t < a: break
        x = back(t, a, a + .24, 1.9)
        for n, v in k.items():
            o = p[n]
            if n in ("lean", "tilt", "dx"): p[n] = o + (v - o) * x
            elif n in ("aL", "aR"): p[n] = tuple(i + (j - i) * x for i, j in zip(o, v))
            elif n == "legs": p[n] = tuple(tuple(i + (j - i) * x for i, j in zip(q, w)) for q, w in zip(o, v))
            else: p[n] = v
    S = math.sin; w = S(t * 7.5); p["aL"] = (p["aL"][0] + 4 * w, p["aL"][1] + 6 * S(t * 6)); p["aR"] = (p["aR"][0] + 3 * S(t * 8), p["aR"][1] + 5 * w); p["tilt"] += 1.6 * S(t * 5)
    on = lambda L: any(a < t < b for a, b in L)
    if on(SHAKE): p["aL"] = (p["aL"][0] + 7 * S(t * 70), p["aL"][1]); p["aR"] = (p["aR"][0] + 7 * S(t * 77), p["aR"][1]); p["tilt"] += 2.5 * S(t * 64)
    if on(WOB): p["tilt"] += 9 * S(t * 6.5); p["lean"] += 5 * S(t * 6.5 + .7)
    if on(FAN): p["aR"] = (p["aR"][0] + 34 * S(t * 26), p["aR"][1] + 10 * S(t * 26)); p["hR"] = (O_, -70 + 25 * S(t * 26))
    if on(WAG): p["aR"] = (p["aR"][0] + 10 * S(t * 16), p["aR"][1])
    if on(RUN): q = t * 15; p["legs"] = ((-7 + 84 * S(q), -58 * max(0, math.cos(q))), (-7 - 84 * S(q), -58 * max(0, -math.cos(q)))); p["aL"] = (-170, -250 + 70 * S(q)); p["aR"] = (170, -250 - 70 * S(q)); p["tilt"] += 3 * S(q)
    return p
def one(f):
    t = f / 30; p = at(t); a = amp.get(f, 0); bp = any(x - .02 <= t <= y for x, y in BEEP); D.MO = .14 + .95 * a if p["m"] in ("tuwa", "yabang", "seryoso") else (.45 + .75 * max(a, bp * (.7 + .3 * math.sin(t * 50))) if p["m"] == "sigaw" else 1 + .12 * math.sin(t * 40))
    D.BL = 1 if any(b <= t < b + .1 for b in BLK) else 0; r = p.pop("ride"); s = char(**p); D.MO, D.BL = 1, 0
    return (G(0, 30, 1, driver(fl=.85 + .25 * math.sin(t * 47) + (.5 if any(x <= t < y for x, y in FLM) else 0))) if r else "") + s
if __name__ == "__main__":
    fs = [int(float(x) * 30 + 1e-6) for x in sys.argv[1].split(",")] if len(sys.argv) > 1 else FS; os.makedirs("build/gp", exist_ok=True); W, Hh = int(CW * K), int(CH * K)
    def sheet(g):
        i0, body = g; p = png(svg(W * 3, Hh * 3, body), W * 3, Hh * 3, os.path.abspath(f"build/gp/_s{i0}.png")); im = Image.open(p)
        for j, f in enumerate(fs[i0:i0 + 9]): x, y = j % 3 * W, j // 3 * Hh; im.crop((x, y, x + W, y + Hh)).save(f"build/gp/{f:04d}.png")
        im.close(); os.remove(p)
    jobs = [(i, "".join(f'<svg x="{j % 3 * W}" y="{j // 3 * Hh}" width="{W}" height="{Hh}" viewBox="0 0 {CW} {CH}">{G(FX, FY, 1, one(f))}</svg>' for j, f in enumerate(fs[i:i + 9]))) for i in range(0, len(fs), 9)]
    list(ThreadPoolExecutor(4).map(sheet, jobs)); print("poses", len(fs), "of", len(FS))
