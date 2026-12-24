"""Cover in the "dark header + question + red burst" layout. Words come from COVER in beats.py. Art: cover_art.jpg/.png in this folder, else a picture from the video (python make.py cover 35.5)"""
import math, glob, sys, subprocess; import beats
from PIL import Image, ImageDraw, ImageFont, ImageFilter
C = beats.COVER; W, H, HB = 1080, 1920, 770; F = r"C:\Windows\Fonts\seguibl.ttf"; YE, WH, RED, NAVY = (255, 208, 30), (255, 255, 255), (226, 24, 28), (13, 22, 46); a = glob.glob("cover_art.*")
if (not a or len(sys.argv) > 1) and not __import__("os").path.exists("build/final60.mp4"): sys.exit("finish the video first, or put your own picture here as cover_art.jpg")
if not a or len(sys.argv) > 1: subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", sys.argv[1] if len(sys.argv) > 1 else str(C.get("at", 1)), "-i", "build/final60.mp4", "-frames:v", "1", "build/_c.png"], check=True); a = ["build/_c.png"]
art = Image.open(a[0]).convert("RGB"); k = max(W / art.width, H / art.height); art = art.resize((round(art.width * k), round(art.height * k)), Image.LANCZOS); x0 = (art.width - W) // 2; art = art.crop((x0, 0, x0 + W, H)); q = Image.new("RGB", (W, H)); q.paste(art, (0, C.get("down", 105))); art = q
im = Image.new("RGB", (W, H), NAVY); im.paste(art.crop((0, HB, W, H)), (0, HB)); d = ImageDraw.Draw(im); [d.line((x, 0, x, HB), fill=(25, 38, 72), width=2) for x in range(0, W, 54)]; [d.line((0, y, W, y), fill=(25, 38, 72), width=2) for y in range(14, HB, 54)]
fd = Image.new("L", (1, H)); [fd.putpixel((0, y), int(255 * max(0, 1 - (y - HB) / 130) ** 1.5) if y >= HB else 0) for y in range(H)]; im.paste(NAVY, (0, 0), fd.resize((W, H))); d = ImageDraw.Draw(im)
def line(t, y, size, col, tr=0):
    f = ImageFont.truetype(F, size)
    while f.getlength(t) + tr * (len(t) - 1) > 960: size -= 2; f = ImageFont.truetype(F, size)
    x = (W - f.getlength(t) - tr * (len(t) - 1)) / 2
    for c in t if tr else [t]: d.text((x, y), c, font=f, fill=col, anchor="lm", stroke_width=0 if tr else 2, stroke_fill=col); x += f.getlength(c) + tr
line(C["top"], 196, 58, YE, 10); line(C["line1"], 325, 132, WH); line(C["line2"], 463, 132, WH); line(C["punch"], 632, 190, YE)
if C.get("burst"):
    S = 2; L = Image.new("RGBA", (700 * S, 520 * S)); b = ImageDraw.Draw(L); cx, cy = 350 * S, 260 * S
    for rx, ry, k, col in ((302, 212, .80, (12, 10, 16)), (288, 199, .80, WH), (270, 183, .80, RED)): b.polygon([(cx + rx * S * (1 if i % 2 == 0 else k) * (1.07 if i % 4 == 0 else 1) * math.cos(math.pi * i / 18), cy + ry * S * (1 if i % 2 == 0 else k) * (1.07 if i % 4 == 0 else 1) * math.sin(math.pi * i / 18)) for i in range(36)], fill=col)
    z = 118
    while ImageFont.truetype(F, z * S).getlength(C["burst"]) > 440 * S: z -= 4
    b.text((cx, 258 * S), C["burst"], font=ImageFont.truetype(F, z * S), fill=YE, anchor="mm", stroke_width=8 * S, stroke_fill=(20, 8, 10)); L = L.resize((440, 327), Image.LANCZOS).rotate(9, Image.BICUBIC); im.paste(L, tuple(C.get("burst_at", (650, 835))), L)
im.save("build/cover.jpg", quality=95, subsampling=0); print("cover -> build/cover.jpg")
