"""Tagalog labels / counters / gauge + word captions + watermark, drawn per frame in PIL over the render, plus whip blur at cuts."""
import json, os, math, re
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); B = os.path.join(HERE, "build")
AN = json.load(open(os.path.join(B, "anchors.json"))); CUTS = AN["cuts"]; FR = AN["f"]
WORDS = json.load(open(os.path.join(B, "words.json"), encoding="utf-8"))
W, H = 1080, 1920; Y = (255, 205, 40); WH = (255, 255, 255); NAVY = (6, 16, 32); BLUE = (70, 160, 255); OR = (255, 130, 40); RED = (255, 70, 55); GR = (90, 230, 140); PUR = (165, 120, 255); GY = (190, 175, 165)
_f = {}
def F(s, k="b"):
    if (s, k) not in _f: _f[(s, k)] = ImageFont.truetype(r"C:\Windows\Fonts" + "\\" + {"b": "seguibl.ttf", "s": "segoeuib.ttf"}[k], s)
    return _f[(s, k)]
cl = lambda x: max(0., min(1., x))
def ease(t, a, d=.25): x = cl((t - a) / d); return 1 - (1 - x) ** 3
def pop(t, a, d=.3): x = cl((t - a) / d); c = 2.2; return 0 if t < a else 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def vis(t, a, b, o=.15): return ease(t, a, .18) * (1 - cl((t - b + o) / o)) if a <= t < b else 0
def anc(t, k):
    x = t * 30; i = min(int(x), len(FR) - 1); j = min(i + 1, len(FR) - 1); a = FR[i].get(k); b = FR[j].get(k)
    if not a: return None
    if not b or FR[i]["s"] != FR[j]["s"]: return a
    f = x - i; return (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)
class Lay:
    def __init__(s): s.im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); s.d = ImageDraw.Draw(s.im)
    def text(s, xy, tx, size, col=WH, a=1., anchor="mm", k="b", st=None):
        if a <= .01: return
        if anchor == "mm" and k == "b" and len(tx) > 5: lim = 2 * min(xy[0], W - xy[0]) - 90; w_ = F(100).getlength(tx) * size / 100; size = size * min(1, lim / w_)
        s.d.text(xy, tx, font=F(max(8, int(size)), k), fill=(*col, int(255 * a)), anchor=anchor, stroke_width=int(size * .09) if st is None else st, stroke_fill=(*NAVY, int(255 * a)))
    def pill(s, box, r, fill, a=1., line=None, w=4): s.d.rounded_rectangle(box, r, fill=(*fill, int(225 * a)), outline=(*line, int(255 * a)) if line else None, width=w)
    def label(s, t, t0, t1, key, tx, side=1, dy=0, col=Y, size=62, lx=None):
        a = vis(t, t0, t1); p = anc(t, key)
        if not a or not p: return
        k = ease(t, t0, .3); f = F(size); tw = f.getlength(tx); ex = lx if lx is not None else (W - 60 - tw if side > 0 else 60 + tw); ey = p[1] + dy
        ex = max(60, min(W - 60 - tw, ex)) if side > 0 else max(60 + tw, min(W - 60, ex)); qx, qy = p[0] + (ex - side * 14 - p[0]) * k, p[1] + (ey - p[1]) * k; A = int(255 * a)
        s.d.line((p[0], p[1], qx, qy), fill=(*NAVY, A), width=13); s.d.line((p[0], p[1], qx, qy), fill=(*col, A), width=6)
        r = 13 * pop(t, t0); s.d.ellipse((p[0] - r - 4, p[1] - r - 4, p[0] + r + 4, p[1] + r + 4), fill=(*NAVY, A)); s.d.ellipse((p[0] - r, p[1] - r, p[0] + r, p[1] + r), fill=(*col, A))
        b = (ex - 22, ey - size * .72, ex + tw + 22, ey + size * .72) if side > 0 else (ex - tw - 22, ey - size * .72, ex + 22, ey + size * .72); s.pill(b, 22, NAVY, a * cl(k * 1.4), col, 5)
        s.d.text(((b[0] + b[2]) / 2, ey - 2), tx, font=f, fill=(*WH, int(A * k)), anchor="mm")
    def badge(s, p, n, col=Y, r=32, a=1.):
        if not p or a <= .01 or r < 2: return
        x, y = p; A = int(255 * a); s.d.ellipse((x - r - 5, y - r - 5, x + r + 5, y + r + 5), fill=(*NAVY, A)); s.d.ellipse((x - r, y - r, x + r, y + r), fill=(*col, A)); s.d.text((x, y - 2), str(n), font=F(int(r * 1.35)), fill=(*NAVY, A), anchor="mm")
    def arrow(s, x, y, L, col, a=1.):
        A = int(255 * a); g = 1 if L > 0 else -1
        for c, w, e in ((NAVY, 34, 9), (col, 18, 0)):
            s.d.line((x, y, x, y + L - g * 20), fill=(*c, A), width=w); s.d.polygon([(x - 34 - e, y + L - g * 30 - g * e * .5), (x + 34 + e, y + L - g * 30 - g * e * .5), (x, y + L + g * (24 + e * 1.4))], fill=(*c, A))
from bisect import bisect_right
from gt import *
TOP = 215; WHIP = [1.28, 5.88, 8.50, 11.90, 15.72, 48.0, 67.0, 71.38, 80.35, 84.68, 86.68, 90.68, 95.88]
def head(l, t, a, b, tx, col=Y, size=84, y=TOP, x=W / 2): v = vis(t, a, b); l.text((x, y), tx, size * (.7 + .3 * pop(t, a)) if v else 1, col, v)
import beats; MASK = beats.MASK
for w_ in WORDS: w_["w"] = MASK.get(w_["w"], w_["w"])
assert sum("*" in w_["w"] for w_ in WORDS) == len(json.load(open(os.path.join(B, "beeps.json")))), "a beeped word is missing in MASK (beats.py)"
STOPS = (("TAMBUTSO", T_DV), ("MUFFLER", T_MU), ("CATALYTIC", T_TG), ("VALVE", T_CY + .1), ("MAKINA", T_BM)); XS = [120 + 210 * i for i in range(5)]
def route(l, t):
    """little map: where he is between the tail pipe and the engine; the converter stop is missing"""
    a = vis(t, T_DV + .1, T_GN); y = 118; A = int(255 * a)
    if a <= .01: return
    ts = [s[1] for s in STOPS]; i = max(0, bisect_right(ts, t) - 1); x = XS[-1] if i >= 4 else XS[i] + (XS[i + 1] - XS[i]) * sm3(t, max(ts[i], ts[i + 1] - .75), ts[i + 1])
    l.d.rounded_rectangle((XS[0] - 14, y - 14, XS[-1] + 14, y + 14), 14, fill=(*NAVY, int(230 * a))); l.d.rounded_rectangle((XS[0], y - 6, XS[-1], y + 6), 6, fill=(120, 150, 175, A)); l.d.rounded_rectangle((XS[0], y - 6, max(XS[0] + 12, x), y + 6), 6, fill=(*Y, A))
    for (n, q), sx in zip(STOPS, XS):
        on = t >= q; c = (RED if n == "CATALYTIC" else Y) if on else (120, 150, 175); r = 15 + 7 * max(0, pop(t, q) - ease(t, q + .3, .3) * .6) if on else 13; l.d.ellipse((sx - r - 5, y - r - 5, sx + r + 5, y + r + 5), fill=(*NAVY, A)); l.d.ellipse((sx - r, y - r, sx + r, y + r), fill=(*c, A)); l.d.text((sx, y + 50), n, font=F(29), fill=(*(c if on else WH), A), anchor="mm", stroke_width=4, stroke_fill=(*NAVY, A))
        if on and n == "CATALYTIC":
            for w_, c_ in ((13, NAVY), (7, WH)): l.d.line((sx - 13, y - 13, sx + 13, y + 13), fill=(*c_, A), width=w_); l.d.line((sx - 13, y + 13, sx + 13, y - 13), fill=(*c_, A), width=w_)
    l.d.ellipse((x - 24, y - 24, x + 24, y + 24), fill=(*NAVY, A)); l.d.ellipse((x - 18, y - 18, x + 18, y + 18), fill=(*OR, A))
def two(l, t, a, b, t1, t2, c1=WH, c2=Y, s1=84, s2=112, a2=None, y=330): head(l, t, a, b, t1, c1, s1, y); head(l, t, a2 or a + .1, b, t2, c2, s2, y + int((s1 + s2) * .60))
def chem(l, t, a, b, x, y, f, nm, col):
    v = vis(t, a, b)
    if v <= .01: return
    k = .7 + .3 * pop(t, a); l.text((x, y), f, 62 * k, col, v); [l.text((x, y + 58 + 40 * i), q, 34 * k, WH, v, st=5) for i, q in enumerate(nm.split("|"))]
def stamp(l, t, a0, b0, tx, y, col=RED, size=150):
    if not a0 < t < b0: return
    k = min(1, pop(t, a0, .22)); a = vis(t, a0, b0); w_ = F(size).getlength(tx); s_ = Image.new("RGBA", (W, 420), (0, 0, 0, 0)); q = ImageDraw.Draw(s_); z = 1.6 - .6 * k; A = int(255 * a)
    q.rounded_rectangle((W / 2 - w_ / 2 - 46, 90, W / 2 + w_ / 2 + 46, 320), 30, fill=(255, 250, 240, int(240 * a)), outline=(*col, A), width=14); q.text((W / 2, 200), tx, font=F(size), fill=(*col, A), anchor="mm"); s_ = s_.rotate(7, Image.BICUBIC)
    if z > 1.01: s_ = s_.resize((int(W * z), int(420 * z)), Image.BICUBIC)
    l.im.alpha_composite(s_, (max(0, int((W - s_.width) / 2)), int(y - s_.height / 2)), (max(0, int((s_.width - W) / 2)), 0))
def draw(t):
    l = Lay(); h = lambda *a, **k: head(l, t, *a, **k)
    two(l, t, .05, 1.26, "BINENTA ANG", "CATALYTIC!", WH, Y, 92, 132, .16, 400); h(2.18, 4.08, "CATALYTIC CONVERTER", Y, 88, 260); h(3.18, 4.08, "ng Vios niya!", WH, 64, 360); h(4.22, 5.84, "\u20b15,000", GR, 180, 560); h(5.10, 5.84, "CASH!", WH, 88, 692)
    h(5.98, 7.22, "\u201cTUBO LANG 'YAN!\u201d", WH, 92, 575); h(7.30, 8.46, "\u201cDAGDAG LAKAS PA!\u201d", Y, 92, 575); h(9.65, 11.86, "MAY PANGALAN PA...", WH, 84, 260); h(10.62, 11.86, "PARA HINDI MANAKAW", Y, 88, 375)
    h(11.98, 13.96, "KINABUKASAN...", WH, 84, 250); h(13.12, 13.96, "ANG BAHO!", Y, 136, 390); two(l, t, 14.16, 15.68, "UMILAW ANG", "CHECK ENGINE!", WH, OR, 84, 112, 14.6, 260); h(18.90, 19.92, "SA USOK!", Y, 140, 330)
    h(20.62, T_DV, "PASOK TAYO SA LOOB!", Y, 92, 240); route(l, t)
    h(T_MU, 27.80, "MUFFLER", Y, 112, 330); h(25.33, 26.72, "tagabawas ng ingay", WH, 58, 430); h(26.76, 27.80, "AYOS PA \u2714" if 0 else "AYOS PA!", GR, 76, 440)
    h(29.10, T_BR, "CATALYTIC CONVER...", WH, 84, 330); h(T_TG + .34, 31.98, "NASAAN NA?!", RED, 122, 340); two(l, t, T_TU, T_GO, "TUBO", "NA LANG!", WH, Y, 100, 120, None, 290)
    h(T_CY + .04, T_VA + .32, "EXHAUST VALVE", Y, 104, 330); h(T_BM, T_BM + .62, "BOOM!", OR, 190, 340); two(l, t, 35.90, 37.36, "DITO GALING", "ANG USOK!", WH, Y, 84, 112, None, 270); two(l, t, 37.46, T_GN - .03, "MAY KASAMANG", "LASON!", WH, RED, 84, 140, 38.10, 265)
    two(l, t, T_GN + .28, T_HC, "GANITO DAPAT", "ANG CATALYTIC", WH, GR, 84, 104, None, 300); two(l, t, T_HC + .08, T_HD - .02, "PARANG BAHAY", "NG PUKYUTAN", WH, Y, 84, 104, None, 215); two(l, t, T_HD + .03, T_MT - .02, "LIBO-LIBONG", "BUTAS!", WH, Y, 92, 150, 42.58, 260)
    h(T_MT + .12, T_PT - .05, "MANIPIS NA BALOT", Y, 96, 300)
    for a, x, y, f, n in ((T_PT, 216, 643, "Pt", "PLATINUM"), (T_PD, 540, 547, "Pd", "PALLADIUM"), (T_RH, 864, 643, "Rh", "RHODIUM")):
        v = vis(t, a + .06, 47.98); v and (l.text((x, y + int(19 * math.sin(t * 3 + (x - 216) / 324 * 2))), f, 92, NAVY, v, st=1), l.text((x, y + 172), n, 46, WH, v))
    h(T_MM, 47.98, "MAMAHALING METAL!", Y, 100, 300); h(48.10, 50.08, "KAYA MAY BUMIBILI!", Y, 96, 440)
    b = T_OU - .02; h(T_GS + .10, b, "PUMAPASOK", OR, 112, 330); chem(l, t, T_CO + .06, b, 216, 764, "CO", "carbon|monoxide", OR); chem(l, t, T_HX + .06, b, 540, 764, "HC", "gasolinang|hindi nasunog", OR); chem(l, t, T_NX + .06, b, 864, 764, "NOx", "nitrogen|oxides", OR)
    b = T_HB - .02; h(55.94, b, "PAGLABAS", GR, 112, 330); h(56.93, b, "karamihan:", WH, 56, 430); chem(l, t, T_N2 + .08, b, 216, 764, "N\u2082", "nitrogen", GR); chem(l, t, T_WA + .08, b, 540, 764, "H\u2082O", "singaw ng|tubig", GR); chem(l, t, T_C2 + .08, b, 864, 764, "CO\u2082", "carbon|dioxide", GR)
    h(T_HB + .12, T_LS + .25, "MAY CATALYTIC", GR, 84, 500); h(T_HB + .22, T_LS + .25, "TINANGGAL", RED, 84, 1085, x=690); two(l, t, 62.98, T_AM - .02, "DIRETSO ANG LASON", "SA LABAS!", WH, RED, 84, 124, 63.36, 250)
    h(64.36, 66.98, "CARBON MONOXIDE", WH, 84, 190); h(65.10, 66.98, "WALANG AMOY!", RED, 116, 300)
    two(l, t, 67.14, 69.36, "KAHIT MAY", "CATALYTIC KA...", WH, Y, 84, 104, 67.52, 210); two(l, t, 69.46, 71.34, "HUWAG SA", "SARADONG GARAHE!", RED, WH, 130, 98, 70.12, 200)
    two(l, t, 71.50, 72.70, "BAKIT UMILAW", "ANG CHECK ENGINE?", WH, OR, 84, 96, None, 260); h(T_SE + .20, T_BT - .04, "SENSOR", Y, 112, 400, x=300); h(73.36, T_BT - .04, "sa likod ng catalytic", WH, 46, 490, x=300); h(T_BT + .06, T_NO - .03, "BANTAY SIYA!", Y, 88, 430, x=310)
    h(T_SG, T_CH - .04, "SUMBONG SA COMPUTER!", Y, 92, 160); h(T_CH + .06, 80.32, "CHISMOSO!", OR, 150, 180)
    h(80.48, 81.70, "DAGDAG LAKAS?", WH, 112, 330); h(81.80, 82.88, "SA STOCK NA VIOS", WH, 96, 280); h(82.95, 84.64, "HUWAG UMASA!", RED, 124, 330)
    stamp(l, t, 85.20, 86.66, "BAGSAK!", 420); h(85.64, 86.66, "sa emission test", WH, 60, 620); h(86.98, 89.38, "BUMILI NG KAPALIT", WH, 92, 170); h(88.64, 89.38, "SURPLUS!", Y, 124, 292); h(95.06, 95.86, "SA KANYA PALA!", RED, 116, 440)
    h(96.0, 97.18, "SABI NI MISIS:", WH, 92, 470); h(99.56, 102.1, "BINENTA MO LANG!", Y, 112, 470); caption(l, t); return l.im
def sm3(t, a, b): x = cl((t - a) / (b - a)); return x * x * (3 - 2 * x)
# ---- captions: phrase chunks, active word yellow
def chunks():
    out, cur = [], []
    for i, w in enumerate(WORDS):
        if cur and cur[-1]["beat"] != w["beat"]: out.append(cur); cur = []
        cur.append(w); tx = " ".join(x["w"] for x in cur)
        if re.search(r'[,.?!:]"?$', w["w"]) or len(tx) >= 17: out.append(cur); cur = []
    if cur: out.append(cur)
    i = 1
    while i < len(out):                                    # no orphan tail words
        if len(out[i]) == 1 and out[i][0]["beat"] == out[i - 1][0]["beat"] and not re.search(r'[,.?!:]"?$', out[i - 1][-1]["w"]) and len(" ".join(x["w"] for x in out[i - 1] + out[i])) < 26: out[i - 1] += out.pop(i)
        else: i += 1
    return out
CH = chunks(); ST = [c[0]["s"] for c in CH]
def caption(l, t):
    i = bisect_right(ST, t) - 1
    if i < 0: return
    c = CH[i]; end = min(c[-1]["e"] + .35, ST[i + 1] if i + 1 < len(CH) else 99)
    if t > end: return      # labels / stroke titles carry the words there
    size = 78; f = F(size); lines = [c]
    if f.getlength(" ".join(x["w"] for x in c)) > 960: m = min(range(1, len(c)), key=lambda k: abs(sum(len(x["w"]) for x in c[:k]) - sum(len(x["w"]) for x in c[k:]))); lines = [c[:m], c[m:]]
    k = .85 + .15 * pop(t, ST[i], .16); f = F(int(size * k)); sp = f.getlength(" "); y = 1500 - (len(lines) - 1) * 48
    for ln in lines:
        x = W / 2 - (sum(f.getlength(w["w"]) for w in ln) + sp * (len(ln) - 1)) / 2
        for w in ln: on = w["s"] <= t < w["e"] + .04; l.d.text((x, y), w["w"], font=f, fill=(*(Y if on else WH), 255), anchor="lm", stroke_width=9, stroke_fill=(*NAVY, 255)); x += f.getlength(w["w"]) + sp
        y += 96
def blur_x(im, L):
    a = np.asarray(im, np.float32); acc = np.zeros_like(a); n = 13
    for i in range(n): acc += np.roll(a, int(L * (i / (n - 1) - .5)), axis=1)
    return Image.fromarray((acc / n).astype(np.uint8))
def frame(t, src):
    im = Image.open(src).convert("RGB")
    for i, c in enumerate(WHIP):
        k = 1 - (t - c) / .15 if c <= t < c + .15 else 1 - (c - t) / .1 if c - .1 < t < c else 0
        if k > .05: im = blur_x(im, 420 * k * k)
    im.paste(o := draw(t), (0, 0), o); return im
