"""the little mechanic: vector parts -> PNG through headless Chrome/Edge"""
import math, os, sys, subprocess, tempfile, shutil, base64
HERE = os.path.dirname(os.path.abspath(__file__)); B = os.path.join(HERE, "build"); CH = None
INK, OR, OR2, SKIN, SK2, CAP, CAP2, GLV, WH, RED, BLK = "#1b1630", "#ff8a1f", "#e06408", "#e2a071", "#c97f52", "#16a3a0", "#0d7a7c", "#ffd23a", "#ffffff", "#d8263c", "#2f303b"
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import kit; from PIL import ImageFont
BRAND = kit.settings()["logo_text"]
def mark(x, y, h, c=WH, st=""):
    """the creator's text on his shirt and screwdriver; nothing when logo_text is empty"""
    if not BRAND: return ""
    f = ImageFont.truetype(kit.FONT, 100); k = min(h * 1.38, 2.5 * h / f.getlength(BRAND) * 100); sw = f'stroke-width="{k * .2}"'; st = st.replace('stroke-width="42"', sw); return f'<text x="{x}" y="{y + k * .36}" font-family="Segoe UI Black" font-weight="900" font-size="{k}" fill="{c}" text-anchor="middle" {st}>{BRAND}</text>'
def P(d, f, w=9, s=INK, ex=""): return f'<path d="{d}" fill="{f}" stroke="{s}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round" {ex}/>'
def E(x, y, rx, ry, f, w=9, s=INK, ex=""): return f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{f}" stroke="{s}" stroke-width="{w}" {ex}/>'
DEFS = f'''<defs><linearGradient id="gB" x1="0" x2="1"><stop offset="0" stop-color="#ffa742"/><stop offset=".55" stop-color="{OR}"/><stop offset="1" stop-color="{OR2}"/></linearGradient>
<linearGradient id="gK" x1="0" x2="1"><stop offset="0" stop-color="#565866"/><stop offset=".4" stop-color="#2c2d37"/><stop offset="1" stop-color="#17171e"/></linearGradient>
<radialGradient id="gH" cx=".36" cy=".34" r=".8"><stop offset="0" stop-color="#f2ba8c"/><stop offset=".6" stop-color="{SKIN}"/><stop offset="1" stop-color="{SK2}"/></radialGradient>
<linearGradient id="gC" x1="0" x2="1"><stop offset="0" stop-color="#2cc6bf"/><stop offset=".6" stop-color="{CAP}"/><stop offset="1" stop-color="{CAP2}"/></linearGradient>
<linearGradient id="gG" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#ffe680"/><stop offset="1" stop-color="#f5b21a"/></linearGradient>
<linearGradient id="gM" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset=".45" stop-color="#aeb9cc"/><stop offset="1" stop-color="#6b7690"/></linearGradient>
<linearGradient id="gR" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#ff6b5e"/><stop offset=".5" stop-color="{RED}"/><stop offset="1" stop-color="#8e1030"/></linearGradient>
<radialGradient id="gF" cx=".2" cy=".5" r=".9"><stop offset="0" stop-color="#ffffff"/><stop offset=".35" stop-color="#8fe9ff"/><stop offset="1" stop-color="#2a7bff" stop-opacity="0"/></radialGradient></defs>'''
def tube(x0, y0, x1, y1, bend, w, c, c2=None):
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2; L = math.hypot(x1 - x0, y1 - y0) + 1e-6; nx, ny = -(y1 - y0) / L, (x1 - x0) / L; d = f"M{x0},{y0} Q{mx + nx * bend},{my + ny * bend} {x1},{y1}"
    return f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="{w + 17}" stroke-linecap="round"/><path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round"/>' + (f'<path d="{d}" fill="none" stroke="#fff" stroke-opacity=".28" stroke-width="{w * .28}" stroke-linecap="round" transform="translate({-w * .16},{-w * .18})"/>' if c2 else "")
def hand(x, y, a, big, pose="fist"):
    """big = oversized yellow work glove; pose point = index finger out"""
    r = 47 if big else 25; f = "url(#gG)" if big else "url(#gH)"; g = f'<g transform="translate({x},{y}) rotate({a})">'
    if big: g += P(f"M{-r * 1.15},{-r * .58} L{-r * .55},{-r * .50} L{-r * .55},{r * .50} L{-r * 1.15},{r * .58} Z", RED, 8)
    if pose == "point": g += P(f"M{r * .30},{-r * .36} L{r * 1.66},{-r * .40} Q{r * 2.06},{-r * .12} {r * 1.66},{r * .16} L{r * .30},{r * .22} Z", f, 8)
    g += E(0, 0, r * .92, r * .82, f, 8)
    if pose == "open": g += "".join(P(f"M{r * .5 * math.cos(q)},{r * .5 * math.sin(q)} L{r * 1.5 * math.cos(q)},{r * 1.5 * math.sin(q)}", "none", r * .62 + 14) + P(f"M{r * .5 * math.cos(q)},{r * .5 * math.sin(q)} L{r * 1.5 * math.cos(q)},{r * 1.5 * math.sin(q)}", "none", r * .62, GLV if big else SKIN) for q in (-.95, -.32, .32, .95)) + E(0, 0, r * .84, r * .74, f, 0)
    else: g += P(f"M{r * .42},{r * .02} q{r * .28},{r * .10} {r * .08},{r * .32}", "none", 5) + P(f"M{r * .10},{r * .20} q{r * .28},{r * .10} {r * .06},{r * .34}", "none", 5)
    return g + "</g>"
def eye(x, y, r, px=0, py=0, pr=.42, lid=0):
    s = E(x, y, r, r * 1.14, WH, 8) + f'<circle cx="{x + px * r}" cy="{y + py * r}" r="{r * pr}" fill="{INK}"/><circle cx="{x + px * r - r * .16}" cy="{y + py * r - r * .20}" r="{r * .15}" fill="#fff"/>'
    if lid: s += f'<clipPath id="l{int(x)}{int(y)}{int(lid * 100)}"><rect x="{x - r * 1.3}" y="{y - r * 1.4}" width="{r * 2.6}" height="{r * 2.5 * lid}"/></clipPath><g clip-path="url(#l{int(x)}{int(y)}{int(lid * 100)})">' + E(x, y, r, r * 1.14, SKIN, 8) + "</g>" + P(f"M{x - r},{y - r * 1.4 + r * 2.5 * lid} L{x + r},{y - r * 1.4 + r * 2.5 * lid}", "none", 8)
    return s
def spiral(x, y, r): return E(x, y, r, r * 1.1, WH, 8) + P("M" + " L".join(f"{x + r * .82 * k / 46 * math.cos(k * .42):.1f},{y + r * .82 * k / 46 * math.sin(k * .42):.1f}" for k in range(47)), "none", 6)
MO, BL = 1.0, 0.0          # mouth opening (lip sync) and blink, set per frame
def mouth(y, g): return f'<g transform="translate(0,{y}) scale({.86 + .14 * MO},{MO}) translate(0,{-y})">{g}</g>'
def face(m, dx=0):
    """drawn around the head centre (0,0); dx shifts the features toward where he looks"""
    X = 44; s = f'<g transform="translate({dx},20) scale(.95)">'; brow = lambda x, y, a, w=54: f'<g transform="translate({x},{y}) rotate({a})">' + P(f"M{-w / 2},4 Q0,-10 {w / 2},4", "none", 15) + "</g>"
    if m == "tuwa": s += eye(-X, -14, 33, .26, 0) + eye(X, -14, 33, .26, 0) + brow(-X, -66, -8) + brow(X, -66, 8) + mouth(38, P("M-46,38 Q4,52 54,34 Q48,92 4,92 Q-40,90 -46,38 Z", "#7a1024", 8) + P("M-38,42 Q4,55 47,39 L43,54 Q4,66 -34,55 Z", WH, 0) + P("M-18,82 Q4,64 28,80 Q8,92 -18,82 Z", "#ff6f7d", 0))
    elif m == "yabang": s += eye(-X, -14, 33, .26, .1, .42, .42) + eye(X, -14, 33, .26, .05) + brow(-X, -50, 14) + brow(X, -74, -14) + (P("M-34,56 Q14,74 52,40", "none", 10) if MO < .5 else mouth(50, P("M-30,52 Q14,64 50,38 Q44,84 10,84 Q-20,82 -30,52 Z", "#7a1024", 8))) + P("M44,34 q14,2 16,16", "none", 8)
    elif m == "sigaw": s += eye(-X, -22, 41, 0, .02, .20) + eye(X, -22, 41, 0, .02, .20) + brow(-X, -88, -20) + brow(X, -88, 20) + mouth(44, E(2, 62, 42, 46, "#7a1024", 9) + P("M-30,40 Q2,28 34,40 L30,50 Q2,42 -26,50 Z", WH, 0) + E(4, 90, 24, 14, "#ff6f7d", 0))
    elif m == "hilo": s += spiral(-X, -14, 36) + spiral(X, -14, 36) + brow(-X, -70, -16) + brow(X, -70, 16) + P("M-42,58 q14,-20 28,0 t28,0 t28,0", "none", 10)
    elif m == "pikit": s += P(f"M{-X - 28},-36 L{-X + 22},-14 L{-X - 28},8", "none", 12) + P(f"M{X + 28},-36 L{X - 22},-14 L{X + 28},8", "none", 12) + brow(-X, -64, 18) + brow(X, -64, -18) + P("M-42,44 Q4,34 50,44 L46,78 Q4,86 -38,78 Z", WH, 9) + P("M-40,61 L48,61 M-14,40 L-13,82 M16,39 L16,83", "none", 5)
    elif m == "seryoso": s += eye(-X, -10, 32, .22, .05, .42, .26) + eye(X, -10, 32, .22, .05, .42, .26) + brow(-X, -48, 20) + brow(X, -48, -20) + P("M-30,62 Q4,46 38,62", "none", 11)
    if BL > .5 and m in ("tuwa", "yabang", "seryoso"): s = f'<g transform="translate({dx},20) scale(.95)">' + "".join(E(q, -14, 38, 42, SKIN, 0) + P(f"M{q - 32},-10 Q{q},10 {q + 32},-10", "none", 11) + brow(q, -62, 0) for q in (-X, X)) + s[s.index(">") + 1:].split(brow(X, -66, 8))[-1] if m == "tuwa" else s
    s += P("M-2,14 q18,4 8,20 q-10,8 -18,0", "none", 7)
    return s + "</g>"
def head(m, dx=0, tilt=0, soot=False):
    s = f'<g transform="rotate({tilt})">' + E(-128, 6, 26, 32, "url(#gH)", 9) + E(126, 6, 24, 30, "url(#gH)", 9)
    s += P("M96,-92 Q188,-108 214,-60 Q206,-34 104,-44 Z", "url(#gC)", 9)                       # brim points back
    s += P("M0,-132 C88,-132 132,-66 132,8 C132,86 76,132 0,132 C-76,132 -132,86 -132,8 C-132,-66 -88,-132 0,-132 Z", "url(#gH)", 10)
    s += E(-82 + dx * .4, 46, 21, 13, "#f0745a", 0, INK, 'opacity=".42"') + E(90 + dx * .4, 46, 19, 13, "#f0745a", 0, INK, 'opacity=".42"')
    s += P("M-134,-34 C-138,-124 -76,-172 0,-172 C78,-172 140,-124 134,-32 C104,-66 66,-86 44,-90 L-44,-90 C-66,-86 -104,-66 -134,-34 Z", "url(#gC)", 10)
    s += P("M-46,-90 Q0,-146 46,-90 Z", "#2a1a1c", 8) + P("M-50,-88 Q0,-78 50,-88", "none", 21) + P("M-50,-88 Q0,-78 50,-88", "none", 8, "#2cc6bf")
    s += E(0, -172, 13, 9, GLV, 7) + P("M-92,-122 Q-64,-150 -28,-156", "none", 9, "#9ff0ea")
    s += face(m, dx)
    if soot: s += "".join(E(x, y, a, b, "#2b2430", 0, INK, f'opacity="{o}" transform="rotate({r} {x} {y})"') for x, y, a, b, r, o in ((-84, 44, 38, 22, -20, .55), (70, 76, 34, 18, 14, .5), (-20, -46, 30, 14, 6, .38), (96, -20, 22, 26, 0, .45), (-60, -120, 40, 18, -26, .5), (60, -134, 32, 14, 20, .5))) + "".join(P(f"M{x},{-184} q-20,-26 0,-48 q18,-22 0,-44", "none", 13, "#e8edf6", 'opacity=".9"') for x in (-46, 6, 56))
    return s + "</g>"
def driver(l=1.0, on=1, fl=1.0):
    """his ride: a giant screwdriver, handle behind, tip in front, thrust from the handle"""
    s = ""
    if on: s += f'<ellipse cx="{-250 - 72 * fl}" cy="0" rx="{96 * fl}" ry="30" fill="url(#gF)" transform="rotate(180 {-250 - 72 * fl} 0)" opacity=".95"/><ellipse cx="-286" cy="0" rx="42" ry="15" fill="#fff" opacity=".9"/>'
    s += P("M-70,-19 L186,-19 L186,19 L-70,19 Z", "url(#gM)", 10) + P("M184,-19 L214,-29 L268,-20 L268,20 L214,29 L184,19 Z", "url(#gM)", 10) + P("M268,-20 L286,-9 L286,9 L268,20 Z", "#dfe6f2", 8)
    s += P("M-236,-44 Q-262,-40 -262,0 Q-262,40 -236,44 L-108,46 Q-92,44 -84,30 L-66,26 L-66,-26 L-84,-30 Q-92,-44 -108,-46 Z", "url(#gR)", 11) + "".join(P(f"M-234,{y} L-112,{y}", "none", 8, "#7d0c2a") for y in (-17, 5, 27)) + P("M-232,-32 L-114,-34", "none", 7, "#ffb3a8") + P("M-66,-27 L-52,-27 L-52,27 L-66,27 Z", GLV, 9) + mark(60, 1, 22, INK)
    return s
def char(m="tuwa", aL=(-150, -330), aR=(190, -330), bL=30, bR=-30, hL=("fist", 200), hR=("point", -20), lean=0, tilt=0, dx=10, legs=((-52, 0), (52, 0)), soot=False, tool=True):
    s = ""
    for (x, y), sx in zip(legs, (-34, 36)): s += tube(sx, -118, x, y - 24, -8 if sx < 0 else 8, 34, OR2) + P(f"M{x - 30},{y} Q{x - 34},{y - 44} {x + 2},{y - 44} Q{x + 22},{y - 42} {x + 30},{y - 26} Q{x + 56},{y - 22} {x + 56},{y} Z", "#5a3524", 9) + P(f"M{x - 32},{y} L{x + 58},{y}", "none", 12)
    s += f'<g transform="rotate({lean} 0 -110)">' + tube(-78, -262, *aL, bL, 34, BLK, 1)
    if hL[0] != "none": s += (f'<g transform="translate({aL[0]},{aL[1]}) rotate({hL[1]})">' + wrench() + "</g>" if tool else "") + hand(*aL, hL[1], False, hL[0])
    s += P("M0,-306 C70,-306 104,-258 104,-190 C104,-122 66,-92 0,-92 C-66,-92 -104,-122 -104,-190 C-104,-258 -70,-306 0,-306 Z", "url(#gB)", 10)
    s += P("M0,-306 C70,-306 104,-258 104,-190 Q104,-168 101,-150 Q0,-122 -100,-150 Q-104,-168 -104,-190 C-104,-258 -70,-306 0,-306 Z", "url(#gK)", 10) + P("M-86,-206 Q-84,-250 -58,-276", "none", 8, "#8b8d9e")
    s += P("M-100,-164 Q0,-136 101,-164 L97,-136 Q0,-106 -95,-136 Z", "#4a2b22", 8) + P("M-20,-146 L20,-146 L20,-120 L-20,-120 Z", GLV, 7) + P("M-44,-303 Q0,-262 44,-303 Q30,-318 0,-318 Q-30,-318 -44,-303 Z", WH, 8)
    s += P("M52,-160 L92,-170 L88,-126 L54,-118 Z", "#6b4030", 7) + P("M62,-164 L58,-196 M78,-168 L80,-202", "none", 13) + P("M62,-164 L58,-194 M78,-168 L80,-200", "none", 5, "#cfd8e6")
    s += mark(-15, -212, 49, WH, f'stroke="{INK}" stroke-width="42" paint-order="stroke" stroke-linejoin="round"')
    s += f'<g transform="translate(0,-420) rotate({tilt})">' + head(m, dx, 0, soot) + "</g>" + tube(80, -258, *aR, bR, 34, BLK, 1) + hand(*aR, hR[1], True, hR[0])
    if soot: s += E(-50, -176, 30, 16, "#2b2430", 0, INK, 'opacity=".45"') + E(58, -260, 26, 14, "#2b2430", 0, INK, 'opacity=".45"')
    return s + "</g>"
def wrench(): return P("M-10,-13 L92,-13 Q104,-40 134,-36 L118,-14 L130,8 L152,4 Q148,36 116,34 Q100,30 92,13 L-10,13 Z", "url(#gM)", 8) + P("M4,-4 L86,-4", "none", 5, "#fff")
def svg(w, h, body, bg=None): return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{DEFS}' + (bg or "") + body + "</svg>"
def png(s, w, h, out):
    d = tempfile.mkdtemp(); p = os.path.join(d, "a.html"); open(p, "w", encoding="utf-8").write(f'<html><body style="margin:0;background:transparent;overflow:hidden">{s}</body></html>'); out = os.path.abspath(out)
    subprocess.run([kit.browser(), "--headless=new", "--disable-gpu", "--hide-scrollbars", "--allow-file-access-from-files", f"--user-data-dir={d}/u", "--default-background-color=00000000", f"--window-size={w},{h}", f"--screenshot={out}", "file:///" + p.replace("\\", "/")], check=True, capture_output=True, timeout=60); shutil.rmtree(d, ignore_errors=True); return out
G = lambda x, y, k, b, r=0: f'<g transform="translate({x},{y}) rotate({r}) scale({k})">{b}</g>'
def T(x, y, s, t, c=WH, a="middle"): return f'<text x="{x}" y="{y}" font-family="Segoe UI Black" font-weight="900" font-size="{s}" fill="{c}" text-anchor="{a}" stroke="{INK}" stroke-width="{s * .16}" paint-order="stroke" stroke-linejoin="round">{t}</text>'
RIDE = lambda **k: G(0, 30, 1, driver()) + char(**k)
