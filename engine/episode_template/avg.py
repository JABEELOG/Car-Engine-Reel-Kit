"""guide sub-frames fg/F_j.png -> motion-blurred frames/F.png + flashes. re-runnable: only frames whose parts are all there and newer"""
import os, sys, math, numpy as np
from concurrent.futures import ProcessPoolExecutor
from PIL import Image
from gt import *
H = os.path.dirname(os.path.abspath(__file__)); YY, XX = np.mgrid[0:1920, 0:1080].astype(np.float32); RAD = np.sqrt((XX - 540) ** 2 + (YY - 860) ** 2)
def one(f, d="fg", out="frames"):
    n = nsub(f); t = f / 60; ps = [f"{H}/{d}/{f:05d}_{j}.png" for j in range(n)]; o = f"{H}/{out}/{f:05d}.png"
    if not all(os.path.exists(p) and os.path.getsize(p) > 1000 for p in ps): return 0
    if os.path.exists(o) and os.path.getmtime(o) > max(map(os.path.getmtime, ps)): return 1
    a = np.mean([np.asarray(Image.open(p).convert("RGB"), np.float32) for p in ps], 0)
    for c, p in ((D1, .45), (D1X, .9)): q = t - c; fl = max(0, 1 - abs(q) / (.08 if q < 0 else .20)) * p; a += (np.array([185, 245, 255], np.float32) - a) * fl ** 1.3
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(o, compress_level=1); return 1
if __name__ == "__main__":
    with ProcessPoolExecutor(5) as ex: r = list(ex.map(one, FR, chunksize=16))
    print("averaged", sum(r), "of", len(FR))
