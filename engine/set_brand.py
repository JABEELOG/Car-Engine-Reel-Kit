"""python engine/set_brand.py "LOGO TEXT" [--page "Page Name"]   or   python engine/set_brand.py none   (plain, no logo)
Prints the text (best 2-8 letters) on every shirt, engine part and sign, then makes config/brand_preview.jpg."""
import os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import kit
from PIL import Image, ImageDraw, ImageFont
a = sys.argv[1:]; page = None
if "--page" in a: i = a.index("--page"); page = a[i + 1]; del a[i:i + 2]
if not a: sys.exit(__doc__)
tx = " ".join(a).strip(); tx = "" if tx.lower() == "none" else tx.upper(); s = kit.settings(); s["logo_text"] = tx
if page is not None: s["page_name"] = page
kit.save_settings(s); W, H = 926, 423; im = Image.new("RGBA", (W, H), (255, 255, 255, 0))
if tx:
    k = 400; f = ImageFont.truetype(os.path.join(kit.FONTS, "ariblk.ttf"), k); b = f.getbbox(tx); k = int(k * min((W - 40) / (b[2] - b[0]), (H - 90) / (b[3] - b[1]))); ImageDraw.Draw(im).text((W / 2, H / 2), tx, font=ImageFont.truetype(os.path.join(kit.FONTS, "ariblk.ttf"), k), fill=(255, 255, 255, 255), anchor="mm")
im.save(os.path.join(kit.CONFIG, "brand_logo.png")); print("logo text:", tx or "(none, everything stays plain)")
EX = os.path.join(kit.ENGINE, "episode_template"); T = os.path.join(kit.CONFIG, "_pv"); B = kit.blender() or sys.exit("Blender not found: run install\\install_tools.ps1 first"); os.makedirs(T, exist_ok=True)
env = dict(os.environ, PYTHONUTF8="1"); r1 = subprocess.run([sys.executable, "gposes.py", "36.6"], cwd=EX, env=env, capture_output=True, text=True)
for bl, sc, t in (("street", "street.py", "6.6"), ("engine", "studio.py", "36.6")):
    r = subprocess.run([B, "-b", os.path.join(kit.ENGINE, "scenes", bl + ".blend"), "-P", os.path.join(EX, sc), "--", "--times", t, "--scale", "50", "--out", T], cwd=EX, capture_output=True, text=True)
    if "DONE" not in r.stdout: print(r1.stderr[-600:], r.stdout[-1500:], r.stderr[-1500:]); sys.exit("preview FAILED")
P = [Image.open(os.path.join(T, n)).convert("RGB") for n in ("006.60.png", "036.60.png")]; S = Image.new("RGB", (P[0].width * 2, P[0].height)); [S.paste(p, (i * p.width, 0)) for i, p in enumerate(P)]; out = os.path.join(kit.CONFIG, "brand_preview.jpg"); S.save(out, quality=90)
__import__("shutil").rmtree(T); print("preview ->", out)
