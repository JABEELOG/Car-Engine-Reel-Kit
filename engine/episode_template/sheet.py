"""python sheet.py <folder> <out.jpg> : numbered contact sheet with the titles drawn on"""
import glob, os, sys, overlay as o
from PIL import Image, ImageDraw
f = sorted(glob.glob(os.path.join(sys.argv[1], "*.png"))); c = min(6, len(f)); W = 324; H = 576; S = Image.new("RGB", (c * W, -(-len(f) // c) * H))
for i, x in enumerate(f): t = float(os.path.basename(x)[:-4]); m = Image.open(x).convert("RGB").resize((1080, 1920)); l = o.draw(t); m.paste(l, (0, 0), l); m = m.resize((W, H)); ImageDraw.Draw(m).text((6, 6), f"{t:.2f}s", fill=(255, 60, 60)); S.paste(m, (i % c * W, i // c * H))
S.save(sys.argv[2], quality=90); print("sheet ->", sys.argv[2], len(f), "pictures")
