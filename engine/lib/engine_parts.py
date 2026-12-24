"""blender -b engine.blend -P anim.py -- [--times 1.2,3.4 --out dir] [--scale 100] [--anchors] [--mul 2] [--rev] ; studio shots, pure function of t"""
import bpy, math, os, sys, json, random
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as w2c
HERE = EPDIR; O = bpy.data.objects; S = bpy.context.scene; pi = math.pi
A = sys.argv[sys.argv.index("--") + 1:]; g = lambda k, d: A[A.index(k) + 1] if k in A else d
FPS = 30; TOTAL = json.load(open(os.path.join(HERE, "build", "timeline.json"), encoding="utf-8"))["frames"]
CR, L, TILT = .5, 1.75, math.radians(18); P = 1.3; XS4 = [(-1.5 + i) * P for i in range(4)]; OFF4 = [0, 180, 540, 360]
FALL = {"F_": [o for o in O if o.name.startswith("F_")]}
ACC = ("pul_", "belt", "mark", "comp_", "hose", "alt", "tcover"); BP = list(S["beltpath"]); BP = [Vector(BP[k:k + 3]) for k in range(0, len(BP), 3)]
BL = [0]
for a_, b_ in zip(BP, BP[1:] + BP[:1]): BL.append(BL[-1] + (Vector(a_[:2]) - Vector(b_[:2])).length)
cl = lambda x: max(0., min(1., x))
def sm(t, a, b): x = cl((t - a) / (b - a)); return x * x * x * (x * (6 * x - 15) + 10)
def back(t, a, b): x = cl((t - a) / (b - a)); c = 1.4; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2 if x > 0 else 0
def interp(t, k):
    if t <= k[0][0]: return k[0][1]
    for (a, x), (b, y) in zip(k, k[1:]):
        if t <= b: return x + (y - x) * (t - a) / (b - a)
    return k[-1][1]
# ---- crank angle (deg; 360 = combustion TDC of cylinder 1)
TH_F = [(0, 0)]
for a_, b_, v0_, v1_ in ((0, 9.05, 0, 0), (9.05, 12.1, 260, 200), (12.1, 14.25, 62, 62), (14.25, 26.05, 200, 200), (26.05, 29.0, 150, 150), (29.0, 48, 240, 240)):
    for i_ in range(8): TH_F.append((a_ + (b_ - a_) * (i_ + 1) / 8, TH_F[-1][1] + (b_ - a_) / 8 * (v0_ + (v1_ - v0_) * (i_ + .5) / 8)))
def lift(phase, pk): d = (phase / 2 - pk / 2 + 180) % 360 - 180; return .13 * math.cos(pi * d / 120) ** 2 if abs(d) < 60 else 0
def lerp3(a, b, k): return tuple(x + (y - x) * k for x, y in zip(a, b))
def gas(ph):
    if ph < 180: return (.03, .25, .95), .42, 0
    if ph < 350: k = (ph - 180) / 170; return lerp3((.03, .25, .95), (.35, .12, 1.0), k), .42 + .38 * k, 0
    if ph < 540: k = (ph - 350) / 190; f = math.exp(-max(0, ph - 360) / 45); return lerp3((.85, .16, .01), (2.6, .85, .07), f), .95 - .45 * k, f
    k = (ph - 540) / 180; return (.16, .12, .10), .55 - .15 * k, 0

EXP = dict(cover=7.9, cam=6.9, valve=6.0, plug=6.0, head=4.6, barrel=3.9, piston=1.9, rod=.7, crank=0, case=-2.9)
def engine(p, th, xs, offs, e=0., mode="full", ek=1.0, show=None, per=None):
    """per: dict part->explode amount override"""
    E = lambda n: EXP[n] * ek * (per.get(n, e) if per else e)
    for o in FALL[p + "_"]:
        n = o.name[2:]; vis = not n.startswith("cut_" if mode == "full" else "full_")
        if mode == "none" and (n.startswith("cut_") or n.startswith("full_")): vis = False
        if mode == "cut" and n == "crankR": vis = False
        if show and vis: vis = any(n.startswith(q) for q in show)
        o.hide_render = not vis
    for k in ("cover", "head", "barrel", "case", "caseL", "caseR", "intake", "exhaust", "pipes"):
        for m in ("full_", "cut_"):
            o = O.get(f"{p}_{m}{k}")
            if not o: continue
            o.location = (0, 0, E("case" if "case" in k else "head" if k in ("intake", "exhaust", "pipes") else k)); ee = per.get("head", e) if per else e
            if k == "caseR": o.location.x = 1.0 * ee
            if k == "caseL": o.location.x = -1.0 * ee
            if k == "intake": o.location.y = 1.1 * ee
            if k == "exhaust": o.location.y = -1.1 * ee
    a = math.radians(th); O[f"{p}_crank"].rotation_euler.x = -a; O[f"{p}_crank"].location.z = E("crank")
    if p == "S": O["S_crankR"].rotation_euler.x = -a; O["S_crankR"].location.z = E("crank")
    for n, s in (("camI", 1), ("camE", -1)): o = O[f"{p}_{n}"]; o.rotation_euler.x = -a / 2; o.location.z = 2.87 + 1.12 * math.cos(TILT) + E("cam")
    for i, (x, of) in enumerate(zip(xs, offs)):
        ph = (th - of) % 720; b = math.radians(th - of); py, pz = CR * math.sin(b), CR * math.cos(b); wz = pz + math.sqrt(L * L - py * py)
        O[f"{p}_piston{i}"].location = (x, 0, wz + E("piston")); r = O[f"{p}_rod{i}"]; r.location = (x, py, pz + E("rod")); r.rotation_euler.x = math.asin(py / L)
        O[f"{p}_plug{i}"].location = (x, 0, E("plug") + (.9 * ek * (per.get("plug", e) if per else e)))
        for n, s, pk in (("I", 1, 90), ("E", -1, 630)):
            lf = lift(ph, pk); O[f"{p}_vax{n}{i}"].location.z = 2.87 + E("valve"); O[f"{p}_v{n}{i}"].location.z = -lf; O[f"{p}_s{n}{i}"].scale.z = .38 - lf
        col, al, f = gas(ph); crown = wz + .42; G = O[f"{p}_gas{i}"]; D = O[f"{p}_dome{i}"]; LT = O[f"{p}_fire{i}"]
        ge = per.get("head", e) if per else e
        hide = G.hide_render or ge > .02 or mode != "cut"; G.hide_render = D.hide_render = hide; LT.hide_render = hide
        G.location = (x, 0, crown); G.scale.z = max(.01, 2.735 - crown); G.color = D.color = (*col, al); LT.data.energy = 160 * f; LT.location.y = -.1

from bisect import bisect_right
PUL = dict(crank=(0, 0, .56), pump=(.05, 1.62, .40), alt=(-1.55, 1.42, .30), comp=(-1.72, -.12, .46)); BX = 2.98
def acc(th, e=0., comp="full", hide=(), only=None, hoses=True, clutch=1., cx=0., split=0.):
    """belt drive. e = explode amount (parts slide out along +x), comp full|cut, split = compressor internals slid apart"""
    for o in FALL["F_"]:
        n = o.name[2:]
        if n.startswith(ACC): o.hide_render = (n == "comp_full" and comp != "full") or (comp == "full" and n.startswith(("comp_cut", "comp_swash", "comp_pis"))) or any(n.startswith(h) for h in hide) or (only is not None and not any(n.startswith(h) for h in only)) or (n.startswith("hose") and not hoses)
    a = math.radians(th); O["F_tcover"].location = (.55 * e, 0, 0); O["F_alt"].location = (1.92 + 1.0 * e, PUL["alt"][0], PUL["alt"][1])
    for k, (y, z, r) in PUL.items(): o = O[f"F_pul_{k}"]; o.location = (BX + (1.7 + .25 * (k == "crank")) * e + (cx + 1.1 * split if k == "comp" else 0), y, z); o.rotation_euler.x = -a * .56 / r
    ar = -a * .56 / PUL["comp"][2] * clutch; cy, cz = PUL["comp"][:2]; x0 = BX + 1.2 * e + cx
    O["F_comp_clutch"].location = (x0 + .16 + 1.75 * split, cy, cz); O["F_comp_clutch"].rotation_euler.x = ar
    for n in ("comp_full", "comp_cut", "hoseC", "hoseH"): O["F_" + n].location = (x0, cy, cz)
    O["F_comp_swash"].location = (x0 - .59 + .45 * split, cy, cz); O["F_comp_swash"].rotation_euler.x = ar
    for i in range(5):
        f = 2 * pi * i / 5 - pi / 2 - .3; o = O[f"F_comp_pis{i}"]; o.location = (x0 - .80 - .235 * math.tan(math.radians(20)) * math.cos(f - ar + pi / 2) - .55 * split, cy + .235 * math.cos(f), cz + .235 * math.sin(f))
    O["F_belt"].location.x = BX + 2.4 * e; s0 = a * .58; T = BL[-1]
    for k in range(22):
        s = (-s0 + k * T / 22) % T; q = min(bisect_right(BL, s) - 1, len(BP) - 1); o = O[f"F_mark{k}"]; o.location = (BX + 2.4 * e, BP[q][0], BP[q][1]); o.rotation_euler.x = BP[q][2] - pi / 2

PATH = json.load(open(os.path.join(LIB, "paths.json"))); TP = Vector(S["turpos"]); TK = S["turk"]; EXN = PATH["ex"]; AIRP = PATH["air"]; NCO = PATH["ncomp"]
def arclen(P_):
    L_ = [0]
    for a, b in zip(P_, P_[1:]): L_.append(L_[-1] + max(1e-4, math.dist(a[:3], b[:3])))
    return L_
EXL = [arclen(p) for p in EXN]; AIL = arclen(AIRP); RN = [[random.Random(k * 7 + j).uniform(-1, 1) for j in range(3)] for k in range(160)]
def at(P_, L_, s):
    i = min(max(0, bisect_right(L_, s) - 1), len(P_) - 2); f = (s - L_[i]) / (L_[i + 1] - L_[i]); return [a + (b - a) * f for a, b in zip(P_[i], P_[i + 1])]
ORG, YEL, RDD, BLU, CYA, PRP = (2.2, .55, .06), (2.4, 1.3, .15), (1.0, .10, .03), (.08, .42, 1.6), (.25, 1.1, 1.9), (.75, .28, 1.4)
def dots(kind, n, t, v, s0=0., s1=1., size=.055):
    """steady stream of n dots along the exhaust (E) or air (A) route between fractions s0..s1 of its length"""
    for k in range(150):
        o = O[f"dot{kind}{k}"]; o.hide_render = k >= n
        if k >= n: continue
        P_, L_ = (EXN[k % 4], EXL[k % 4]) if kind == "E" else (AIRP, AIL); T = L_[-1]; a, b = s0 * T, s1 * T; s = a + (t * v + k * (b - a) / n + RN[k][2] * .1) % (b - a); x, y, z, j = at(P_, L_, s); r = j * .8
        o.location = (x + (RN[k][2] * r if j > .3 and kind == "A" and s < AIL[NCO] else RN[k][2] * r * .8), y + RN[k][0] * r, z + RN[k][1] * r); e = min(1, (s - a) / .25, (b - s) / .25); o.scale = (max(.002, size * (.75 + .4 * abs(RN[k][0])) * e),) * 3
        if kind == "E": q = s / T; c = lerp3(YEL, ORG, cl(q * 3)) if q < .45 else lerp3(ORG, RDD, cl((q - .45) * 2.2))
        else: q = s; i = AIL[NCO]; c = BLU if q < i else PRP if x < 3.9 and y < 0 else CYA
        o.color = (*c, 1)
def nodots():
    for k in range(150): O[f"dotE{k}"].hide_render = O[f"dotA{k}"].hide_render = True
SPIN = [(0, 0), (40.7, 0), (42.65, 2300), (90, 2300)]
def turbo(t, on=1, cut=1, pipes=1, dx=0., heat=.3, k=1.):
    for o in FALL["F_"]:
        n = o.name[2:]
        if not n.startswith("t_"): continue
        h = not on
        if n in ("t_hotC", "t_coldC", "t_midC"): h = h or not cut
        elif n in ("t_hotF", "t_coldF", "t_midF"): h = h or bool(cut)
        elif n != "t_rot": h = h or not pipes
        o.hide_render = h
        if n in ("t_rot", "t_hotC", "t_coldC", "t_midC", "t_hotF", "t_coldF", "t_midF"): o.location = TP + Vector((dx, 0, 0)); o.scale = (TK * k,) * 3
    O["F_t_rot"].rotation_euler.x = math.radians(interp(t, SPIN))
    for m, a in (("iron", .16), ("hotw", .42)): next(q for q in bpy.data.materials[m].node_tree.nodes if q.type == "BSDF_PRINCIPLED").inputs["Emission Strength"].default_value = a * heat
def fill(t, th, na, nf):
    """air (blue) and fuel (gold) dots inside the four cylinders, visible until they burn"""
    for i, x in enumerate(XS4):
        ph = (th - OFF4[i]) % 720; b = math.radians(th - OFF4[i]); wz = CR * math.cos(b) + math.sqrt(L * L - (CR * math.sin(b)) ** 2); cr = wz + .46; live = ph < 352
        for kd, n, col, sz in (("A", na, CYA, .042), ("E", nf, YEL, .034)):
            for j in range(37):
                o = O[f"dot{kd}{i * 37 + j}"]; o.hide_render = not (live and j < n)
                if o.hide_render: continue
                r = RN[(i * 37 + j * 3) % 160]; w = .5 + .5 * math.sin(t * (3 + 2 * r[0]) + j); u = .06 + .88 * abs((r[1] + .15 * math.sin(t * 6 + j)) % 1); o.location = (x + .40 * r[0] * (.8 + .2 * w), .05 + .30 * abs(r[2]), cr + u * max(.05, 2.70 - cr)); g_ = cl(ph / 60); o.scale = (sz * (.3 + .7 * g_),) * 3; o.color = (*col, 1)
X_ = TP.x; Z_ = TP.z; Y_ = TP.y
TEMP = [(0, 0), (10.45, 0), (10.95, -1), (14.25, -1), (16.4, -.85), (18.85, -.8), (24.55, -.8), (26.05, -.62), (27.65, -.8), (29.0, -.7), (31.25, -.25), (35.25, -.25), (36.05, .8), (46, .8), (60, .8)]
def nd(m): return next(q for q in bpy.data.materials[m].node_tree.nodes if q.type == "BSDF_PRINCIPLED").inputs
TB = {m: tuple(nd(m)["Base Color"].default_value)[:3] for m in ("alu", "liner", "steel", "crank", "piston", "rod", "case")}
def temp(k):
    """paint the metal: -1 icy blue, 0 natural, +1 warm orange"""
    c = (.10, .34, .98) if k < 0 else (1., .30, .06); q = abs(k)
    for m, b in TB.items(): i = nd(m); i["Base Color"].default_value = (*lerp3(b, tuple(x * (.95 if m != "case" else .4) for x in c), (.62 if m in ("alu", "liner", "piston") else .42) * q), 1); i["Emission Color"].default_value = (*c, 1); i["Emission Strength"].default_value = (.10 if k < 0 else .16) * q * (m != "case")
OILT = []
for c_ in range(10):                                                               # sump -> pump -> up between the cylinders -> along both camshafts -> back
    x = (-2 + c_ // 2) * P; x = max(-2.58, min(2.58, x)); s_ = -1 if c_ % 2 else 1; x2 = max(-2.5, min(2.5, x + s_ * .62)); OILT.append([(x + s_ * .30, -.10, -.88), (x + s_ * .1, -.14, -.55), (x, -.16, 0), (x, -.16, 1.0), (x, -.16, 2.0), (x, -.16, 3.0), (x + s_ * .05, -.18, 3.75), (x2, -.20, 3.98)])
OILL = [arclen(p) for p in OILT]
def oilflow(t, n=130, v=1.7, front=1.):
    for k in range(150):
        o = O[f"dotE{k}"]; p, l = OILT[k % 10], OILL[k % 10]; s = (t * v + (k // 10) * l[-1] / (n / 10)) % l[-1]; o.hide_render = k >= n or s > front * l[-1]
        if o.hide_render: continue
        x, y, z = at(p, l, s); e = min(1, s / .2, (l[-1] - s) / .2 + .3, (front * l[-1] - s) / .15 + .25); o.location = (x + RN[k][0] * .035, y, z + RN[k][1] * .03); o.scale = (.062 * e,) * 3; o.color = (.55, .26, .004, 1)
def turboil(t, n=60):
    """oil feed drops through the bearing housing of the turbo"""
    for k in range(150):
        o = O[f"dotE{k}"]; o.hide_render = k >= n
        if k >= n: continue
        u = (t * .75 + k / n) % 1; z = Z_ + 1.35 - 2.7 * u; j = .05 + .10 * max(0, 1 - abs(z - Z_) / .3); o.location = (X_ + RN[k][0] * j * (2.2 if abs(z - Z_) < .25 else 1), Y_ - .22 + RN[k][1] * .03, z + RN[k][2] * .03); o.scale = (.045 * min(1, u * 8, (1 - u) * 8),) * 3; o.color = (.55, .26, .004, 1)
def spray(t, th, n=26):
    """fuel fan from each injector tip while the piston goes down"""
    for i, x in enumerate(XS4):
        ph = (th - OFF4[i]) % 720; on = cl((ph - 15) / 25) * cl((235 - ph) / 30); b = math.radians(th - OFF4[i]); cr = CR * math.cos(b) + math.sqrt(L * L - (CR * math.sin(b)) ** 2) + .46
        for j in range(n):
            o = O[f"dotE{i * 37 + j}"]; o.hide_render = on < .02
            if on < .02: continue
            r = RN[(i * 41 + j) % 160]; u = (t * 2.6 + j / n) % 1; z = 2.76 - u * max(.1, 2.70 - cr); o.location = (x - .34 + u * (.42 + .34 * r[0]), -.10 - .06 * u, z); o.scale = (.034 * on * min(1, u * 9, (1 - u) * 6),) * 3; o.color = (.60, .33, .006, 1)
def carbo(t, ch, thr):
    """ch = choke opening 0..1, thr = throttle opening; air falls through, fuel is sucked out of the nozzle"""
    for n in ("K_choke", "K_thr"): O[n].rotation_euler.y = math.radians(8 + 80 * (ch if n == "K_choke" else thr))
    na = int(26 + 90 * ch)
    for k in range(150):
        o = O[f"dotA{k}"]; o.hide_render = k >= na
        if k < na:
            u = (t * (.55 + .35 * ch) + k / na) % 1; z = 3.75 - 3.95 * u; w = interp(3.75 - z, [(0, .75), (.5, .5), (1.2, .36), (2.4, .22), (3.0, .33), (3.95, .36)]); sq = 1 if ch > .5 else .9; x = w * RN[k][0]
            if ch < .6 and abs(z - 2.55) < .35: x = math.copysign(.40, RN[k][0])                    # squeezing past the shut plate
            if abs(z - .42) < .3: x = math.copysign(max(abs(x), .16), x or 1)
            o.location = (x, -.05 + .1 * RN[k][1], z - .95); o.scale = (.05 * min(1, u * 8, (1 - u) * 8),) * 3; o.color = (.25, 1.1, 1.9, 1)
        o = O[f"dotE{k}"]; m = int(60 - 25 * ch); o.hide_render = k >= m
        if k < m: u = (t * .8 + k / m) % 1; z = 1.40 - 1.6 * u; x = RN[k][0] * (.05 + .30 * u); x = x if abs(z - .42) > .25 else math.copysign(max(abs(x), .16), x or 1); o.location = (x, -.10, z - .95); o.scale = (.045 * min(1, u * 10, (1 - u) * 8),) * 3; o.color = (.60, .33, .006, 1)

# ============================================================ ep 14
R = math.radians
AIRC, GRN, AMB = (.05, .42, 1.15), (.06, .85, .12), (1.15, .46, .015)
MOV = [o for o in O if o.type not in ("EMPTY", "CAMERA", "LIGHT")]; LGT = [o for o in O if o.type == "LIGHT" and ("fire" in o.name)]
VIO = [O["Vio"], *O["Vio"].children_recursive]; VS = {O[n].name for n in O["Vio"]["solid"] if n in O}; VG = [o for o in VIO if o.type not in ("EMPTY",) and o.name not in VS]
FMAP = [n for m in bpy.data.materials if m.use_nodes for n in m.node_tree.nodes if n.name == "FlameMap"]
S2, LR, PIN = 2.0, 2.9, .62; ZC = S2 - PIN - LR - 1.0; RD = [[random.Random(i * 13 + j).random() for j in range(5)] for i in range(150)]
def cam(c0, c1, t, t0, t1, amp=.3, kick=0):
    x = cl((t - t0) / (t1 - t0)); k = x * .5 + .5 * x * x * (3 - 2 * x); v = [a + (b - a) * k for a, b in zip(c0, c1)]; a, e = R(v[3]), R(v[4]); tg = Vector(v[:3]); p = tg + Vector((math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e))) * v[5]; h = .003 * v[5] * amp
    p += Vector((math.sin(t * 5.1), math.sin(t * 4.3 + 1), math.sin(t * 6.1 + 2))) * h + Vector((math.sin(t * 71), math.sin(t * 83), math.sin(t * 97))) * .012 * v[5] * kick; c = O["Cam"]; c.location = p; c.rotation_euler = (tg - p).to_track_quat("-Z", "Y").to_euler(); c.data.lens = 50; c.data.clip_end = 200
    O["LightRig"].rotation_euler.z = a + pi / 2
def ring(t, a, d=.18): return math.exp(-(t - a) / d) if t > a else 0
def vis(root, *hide):
    for o in O[root].children_recursive:
        if o.type not in ("EMPTY", "LIGHT"): o.hide_render = any(o.name.startswith(root + "_" + h) for h in hide)
def crown(ph): a = R(ph); return ZC + math.cos(a) + math.sqrt(LR * LR - math.sin(a) ** 2) + PIN
CROWN = {}
def cyl(p, ph, col=(.03, .25, .95), al=.4, fire=0, loc=(0, 0, 0), hide=()):
    """big cylinder at cam phase ph (0 intake, 180 squeeze, 360 power, 540 exhaust)"""
    vis(p, *hide); O[p].location = loc; a = R(ph); q = ph % 720; zc = crown(ph); zh = S[p + "_zh"]; CROWN[p] = zc
    O[p + "_pis"].location = (0, 0, zc); pz = zc - PIN; r = O[p + "_rod"]; r.location = (0, 0, pz); r.rotation_euler.y = -math.asin(math.sin(a) / LR); O[p + "_crk"].rotation_euler.y = a
    for n, pk in (("I", 95), ("E", 625)): d = abs(q - pk); lf = .20 * math.cos(pi * min(d, 95) / 190) ** 2; O[f"{p}_v{n}"].location.z = -min(lf, max(0, zh - zc - .05)); 
    g_ = O[p + "_gas"]; g_.location = (0, 0, zc + .002); g_.scale.z = max(.01, zh - zc - .004); g_.color = (*col, al); g_.hide_render = al < .02; O[p + "_fire"].data.energy = 420 * fire; O[p + "_fire"].location.z = zh - .15; O[p + "_fire"].hide_render = False
def fill(p, t, prog, n, col, kind="A", off=0, drift=1, size=.05, sel=1.):
    """n dots; they come in through the left port while prog goes 0..1, then swarm inside the chamber"""
    L_ = O[p].location; zc, zh = CROWN[p], S[p + "_zh"]; C_ = col if not callable(col) else None
    for j in range(n):
        o = O[f"dot{kind}{off + j}"]; r = RD[(j * 7 + off + (31 if kind == "E" else 0)) % 150]; q = cl((prog * 1.25 - j / n) / .25)
        if q <= 0: continue
        ang = 2 * pi * r[0] + .25 * math.sin(t * 3 + j); rr = .88 * math.sqrt(r[1]); x, y = rr * math.cos(ang), -.12 - .75 * abs(rr * math.sin(ang)); u = .06 + .88 * abs((r[2] + .13 * math.sin(t * (4 + 3 * r[3]) * drift + j)) % 1); z = zc + .03 + u * max(.02, zh - zc - .06); P1 = Vector((x, y, z))
        if q < 1: P0 = Vector((-2.4, -.05, zh + .68)); P2 = Vector((-.85, -.08, zh + .62)); P3 = Vector((-.52 + .25 * (r[4] - .5), -.10, zh + .05)); v = q * 3; P1 = P0.lerp(P2, v) if v < 1 else P2.lerp(P3, v - 1) if v < 2 else P3.lerp(P1, v - 2)
        o.hide_render = False; o.location = L_ + P1; s = size * (.7 + .5 * r[3]) * min(1, .35 + (zh - zc) * 1.6); o.scale = (s,) * 3; o.color = (*(C_ or col(j)), 1)
def spray(p, t, k, col, n=90, reach=.92, off=0, drop=.16, size=.034):
    """fan of droplets from the injector tip"""
    L_ = O[p].location; zh, zc = S[p + "_zh"], CROWN[p]
    for j in range(n):
        o = O[f"dotE{off + j}"]; r = RD[(j * 11 + 5) % 150]; u = (t * 2.6 + j / n) % 1
        if u > k * 1.05 or k < .02: continue
        a = -pi / 2 + (int(r[0] * 7) - 3) * .50 + .10 * (r[1] - .5); d = .05 + reach * u; o.hide_render = False; o.location = L_ + Vector((d * math.cos(a), d * math.sin(a) * .55 - .10, max(zc + .025, zh - .05 - drop * u - .03 * r[2]))); o.scale = (size * (1.25 - .6 * u),) * 3; o.color = (*col, 1)
def sparks(t, t0, at, n=40, col=(2.6, 1.5, .3), sp=2.2, off=100, size=.03):
    for j in range(min(n, 150 - off)):
        o = O[f"dotE{off + j}"]; r = RD[(j * 5 + 3) % 150]; u = (t - t0) * (1.4 + r[1]) 
        if not 0 < u < 1: continue
        a = 2 * pi * r[0]; o.hide_render = False; o.location = Vector(at) + Vector((math.cos(a) * sp * u * r[2], -.2 - .5 * u * r[3], math.sin(a) * sp * u * r[2] - .5 * u * u)); o.scale = (size * (1 - u),) * 3; o.color = (*col, 1)
def hotc(k): return lerp3((.03, .25, .95), (.62, .16, .04), cl(k * 1.4)) if k < .7 else lerp3((.62, .16, .04), (.84, .10, .02), (k - .7) / .3)
def flame(u): f = math.exp(-u / .35); return lerp3((.85, .16, .01), (2.6, .85, .07), f), .95 - .40 * min(1, u), f
def pump(t, col, film, fuel=.6, sp=3.2, scr=False, jam=0):
    """injection pump; col = fuel colour, film = thickness of the oily layer 0..1"""
    vis("IP", *(() if scr else ("scr",))); a = t * sp; lf = .60 * max(0, math.cos(a)) ** 3; z = .70 + lf + jam; O["IP_pl"].location = (0, 0, z); O["IP_cam"].rotation_euler.y = -a if 0 else a; s = O["IP_spr"]; s.location = (0, 0, z - 3.98); s.scale.z = max(.05, -1.25 - (z - 3.98))
    f = O["IP_film"]; f.location = (0, 0, -1.22); f.scale.z = z - .02 + 1.22; f.color = (*col, film); f.hide_render = film < .02; q = O["IP_fuel"]; q.location = (0, 0, z + .005); q.scale.z = max(.01, 1.54 - z); q.color = (*col, fuel)
    pr = max(0, math.sin(-(a % (2 * pi)) if 0 else 0)); n = 60
    for j in range(n):                                                                  # fuel comes in from the left, leaves through the steel line
        o = O[f"dotA{j}"]; r = RD[j]; 
        if j < 24: u = (t * .9 + j / 24) % 1; P1 = Vector((-2.6 + 2.35 * u, -.10, .95 + .06 * (r[0] - .5))); s_ = min(1, (1 - u) * 6)
        else:
            u = (t * .8 + j / 36) % 1; w = u * 7; Q = [Vector(v) for v in ((0, -.16, 1.7), (0, -.18, 2.6), (0, -.14, 3.1), (.12, -.08, 3.44), (.38, -.04, 3.72), (.80, 0, 3.91), (1.3, .04, 4.0), (3.2, .06, 4.0))]; i = min(6, int(w)); P1 = Q[i].lerp(Q[i + 1], w - i); s_ = min(1, u * 8)
        o.hide_render = False; o.location = P1; o.scale = (.055 * s_,) * 3; o.color = (*col, 1)
SH = [("gvio", 16.4, 17.9), ("halog", 17.9, 20.2), ("pigag", 20.2, 22.1), ("sindi", 22.1, 23.9), ("boom", 23.9, 25.35), ("djeep", 26.2, 28.15), ("noplug", 28.15, 30.4), ("dair", 30.4, 32.05), ("pigad", 32.05, 33.85), ("initd", 33.85, 36.5), ("deg", 36.5, 38.4), ("spray", 40.0, 41.35), ("siklab", 41.35, 43.6),
      ("gasin", 43.6, 45.3), ("hirap", 45.3, 48.0), ("tiyempo", 48.0, 50.45), ("langis", 53.5, 55.85), ("pumpa", 55.85, 57.95), ("manipis", 57.95, 60.0), ("bakal", 60.0, 61.5)]
def which(t): return next((s[0] for s in SH if s[1] <= t < s[2]), None)
def pose(t):
    nm, t0, t1 = next(s for s in SH if s[1] <= t < s[2]); u = t - t0; C = lambda a, b, amp=.3, kick=0: cam(a, b, t, t0, t1, amp, kick)
    for o in MOV: o.hide_render = True
    for o in LGT: o.hide_render = True; o.data.energy = 0
    for n in FMAP: n.inputs["Location"].default_value = (0, 0, -t * 2.2)
    for p in ("CG", "CD", "IP", "F"): O[p].location = (0, 0, 0)
    ZG, ZD = S["CG_zh"], S["CD_zh"]; mix = lambda j: GRN if j % 3 == 0 else AIRC
    if nm == "gvio":
        for o in VG: o.hide_render = False
        O["disc0"].hide_render = O["discg0"].hide_render = False; O["Vio"].location = (0, 0, 0)
        for q in ("0L", "0R", "1L", "1R"): O[f"VioW{q}"].rotation_euler.y = 7 * u
        k = back(t, 16.65, 17.0); O["Vio_eng"].scale = (1 + .22 * k + .02 * math.sin(t * 40),) * 3; C((.4, 0, .6, -46, 18, 9.4), (1.35, -.1, .62, -34, 15, 4.8))
    elif nm == "halog": ph = 8 + 172 * sm(t, 18.0, 20.1); cyl("CG", ph, (.03, .25, .95), .22); fill("CG", t, sm(t, 17.95, 19.95), 120, mix); C((-.35, 0, 1.0, -104, 7, 14.4), (-.1, 0, 1.35, -90, 5, 11.6))
    elif nm == "pigag": ph = 180 + 176 * sm(t, 20.3, 21.55); k = cl((ph - 180) / 176); cyl("CG", ph, lerp3((.03, .25, .95), (.35, .12, .80), k), .24 + .3 * k); fill("CG", t, 1, 120, mix); C((0, 0, .9, -82, 5, 12.2), (0, 0, 1.6, -92, 6, 7.6))
    elif nm == "sindi":
        cyl("CG", 356, (.35, .12, .80), .5); fill("CG", t, 1, 120, mix, size=.045); z = ZG - .10
        if t > 23.05:
            for j in range(26):
                o = O[f"dotE{120 + j}"]; r = RD[j + 60]; w = (t * 9 + r[0]) % 1; o.hide_render = False; o.location = (.09 * (r[1] - .5) * (1 + 2 * w), -.14 - .05 * r[2], z + .07 * (r[3] - .5) * (1 + 2 * w)); o.scale = (.020 * (1.3 - w),) * 3; o.color = (.9, 1.5, 3.0, 1)
            O["CG_fire"].data.color = (.45, .65, 1); O["CG_fire"].data.energy = 120 * (.6 + .4 * math.sin(t * 60)); O["CG_fire"].hide_render = False
        C((0, 0, ZG + .55, -76, 9, 6.6), (0, 0, ZG + .02, -92, 7, 3.0), .3)
    elif nm == "boom":
        O["CG_fire"].data.color = (1, .45, .12); b = t - 24.06; ph = 358 if b < 0 else 360 + 180 * (1 - (1 - cl(b / .62)) ** 1.7) if b < .62 else 540 + (b - .62) * 520; q = ph % 720
        if b < 0: cyl("CG", ph, (.35, .12, .80), .5); fill("CG", t, 1, 120, mix, size=.045)
        elif q < 540 and q >= 360: c, a, f = flame((q - 360) / 90); cyl("CG", ph, c, a, f)
        else: cyl("CG", ph, (.16, .12, .10), .35) if q >= 540 else cyl("CG", ph, (.03, .25, .95), .25)
        if b > 0: sparks(t, 24.06, (0, -.3, ZG - .1), 48, sp=3.0, size=.05)
        C((0, 0, 1.4, -90, 5, 8.0), (0, 0, .7, -84, 6, 11.6), .3, ring(t, 24.06, .2) if b > 0 else 0)
    elif nm == "djeep":
        th = 40 + u * 330; engine("F", th, XS4, OFF4, 0, "full"); acc(th, only=("tcover", "pul_crank", "pul_pump", "pul_alt", "belt", "mark", "alt"), hoses=False); turbo(t, 0); [setattr(o, "hide_render", True) for o in O if o.name.startswith(("F_inj", "F_oil", "K_"))]; O["F_full_exhaust"].hide_render = False; O["podium"].hide_render = O["podium_glow"].hide_render = False
        C((.3, 0, 1.9, -36, 15, 21.0), (.2, 0, 2.4, -58, 14, 15.6))
    elif nm == "noplug":
        cyl("CD", 330, (.03, .25, .95), .3, loc=(1.30, 0, 0), hide=("pt",)); O["CG_plug"].hide_render = False; q = back(t, 28.95, 29.25); O["CG"].location = (-1.55 - 2.5 * (1 - q), -.9, ZD - ZG - .75 + .06 * math.sin(t * 6)); C((.2, 0, ZD + .2, -88, 6, 14.6), (.25, 0, ZD + .2, -91, 5, 13.4))
    elif nm == "dair": ph = 8 + 172 * sm(t, 30.45, 31.4); cyl("CD", ph, (.03, .25, .95), .22); fill("CD", t, sm(t, 30.42, 31.35), 130, AIRC); C((-.35, 0, 1.0, -78, 7, 14.0), (-.1, 0, 1.25, -90, 5, 11.8))
    elif nm == "pigad":
        ph = 180 + 178 * sm(t, 32.15, 33.05); k = cl((ph - 180) / 178); cyl("CG", ph, lerp3((.03, .25, .95), (.35, .12, .80), k), .24 + .3 * k, loc=(-1.86, 0, 0), hide=("pt",)); fill("CG", t, 1, 100, mix, "E", 0, size=.045); cyl("CD", ph, hotc(k * .55), .24 + .4 * k, loc=(1.86, 0, 0), hide=("pt",)); fill("CD", t, 1, 110, AIRC, size=.045)
        C((0, 0, .6, -88, 5, 19.0), (0, 0, 1.0, -91, 5, 17.4))
    elif nm == "initd":
        ph = 190 + 160 * sm(t, 34.2, 35.75); k = cl((ph - 190) / 160); cyl("CD", ph, hotc(k), .25 + .55 * k, .10 * k * k); fill("CD", t * (1 + k), 1, 130, lerp3(AIRC, (1.6, .42, .03), k ** 1.6), drift=1 + 1.5 * k); C((0, 0, .8, -98, 6, 13.0), (0, 0, 1.6, -88, 5, 8.2))
    elif nm == "deg": cyl("CD", 344 + 3 * math.sin(t * 2), hotc(1), .85, .30 + .08 * math.sin(t * 14)); fill("CD", t * 2.4, 1, 130, (1.9, .55, .04), drift=2); C((0, 0, ZD - .1, -80, 8, 6.4), (0, 0, ZD - .15, -92, 7, 4.2), .5)
    elif nm == "spray": cyl("CD", 326, (.62, .10, .03), .30, .22); fill("CD", t * 2.4, 1, 22, (1.5, .30, .02), drift=2, size=.028); spray("CD", t, sm(t, 40.35, 40.7), (1.9, 1.25, .10), 150, size=.048); C((0, 0, ZD + .10, -74, 9, 5.4), (0, 0, ZD - .12, -90, 8, 3.7), .4)
    elif nm == "siklab":
        b = t - 42.60; ph = 328 + 26 * sm(t, 41.4, 42.5) if b < 0 else 356 + 184 * (1 - (1 - cl(b / .60)) ** 1.7) if b < .6 else 540 + (b - .6) * 420; q = ph % 720; O["CD_fire"].data.color = (1, .45, .12)
        if b < 0: k = sm(t, 42.0, 42.6); cyl("CD", ph, lerp3((.62, .10, .03), (1.5, .45, .04), k), .35 + .5 * k, .3 + .5 * k); spray("CD", t, 1, lerp3((1.9, 1.25, .10), (2.8, 1.8, .4), k), 130, drop=.10, size=.042)
        elif q >= 356 and q < 540: c, a, f = flame((q - 356) / 90); cyl("CD", ph, c, a, f * 1.2)
        else: cyl("CD", ph, (.16, .12, .10), .35)
        if b > 0: sparks(t, 42.6, (0, -.3, ZD - .1), 48, sp=3.2, size=.05)
        C((0, 0, ZD - .12, -90, 8, 3.8), (0, 0, .85, -86, 6, 10.8), .4, 1.2 * ring(t, 42.6, .2) if b > 0 else 0) if b < 0 else cam((0, 0, 1.3, -88, 6, 7.0), (0, 0, .7, -84, 6, 11.4), t, 42.55, 43.6, .4, 1.1 * ring(t, 42.6, .2))
    elif nm == "gasin": cyl("CD", 328, hotc(1), .60, .18); fill("CD", t * 2, 1, 40, (1.5, .40, .03), drift=2, size=.032); spray("CD", t, sm(t, 43.85, 44.25), GRN, 100); C((0, 0, ZD + .35, -100, 9, 6.6), (0, 0, ZD - .10, -90, 8, 4.2), .4)
    elif nm == "hirap":                                                              # nothing happens: green droplets just hang there
        ph = 328 + 28 * math.sin(max(0, u - .3) * 1.5) ** 2; f = max(0, math.sin(t * 7)) ** 8 * (t > 46.4); cyl("CD", ph, hotc(.72), .5 + .2 * f, .10 + .35 * f); fill("CD", t * .7, 1, 120, GRN, drift=.6, size=.05); fill("CD", t * 2, 1, 28, (1.3, .36, .03), "E", 0, 2, .03); C((0, 0, ZD - .05, -82, 7, 5.4), (0, 0, ZD - .2, -94, 7, 4.4), .5)
    elif nm == "tiyempo":                                                            # it fires late, early, twice: never on time
        ev = [(48.45, 300, 1), (48.95, 402, .7), (49.35, 322, 1), (49.82, 285, 1.25), (50.15, 420, .7)]; ph = 200 + (t - 48.0) * 330 + 16 * math.sin(t * 23); i = max([-1] + [n for n, e in enumerate(ev) if t >= e[0]]); jolt = sum(ring(t, e[0], .10) * e[2] for e in ev); L_ = .05 * jolt
        q = 180 + (ph % 360); cyl("CD", q, hotc(.6), .5, 0, loc=(L_ * math.sin(t * 90), 0, L_ * math.sin(t * 77)))
        if i >= 0 and t - ev[i][0] < .22: c, a, f = flame((t - ev[i][0]) / .16); cyl("CD", q, c, a, f, loc=(L_ * math.sin(t * 90), 0, L_ * math.sin(t * 77))); sparks(t, ev[i][0], (0, -.3, ZD - .3), 40, sp=2.6, size=.05)
        else: fill("CD", t * 2, 1, 110, GRN, drift=2)
        C((0, 0, 1.0, -96, 6, 10.6), (0, 0, 1.2, -84, 6, 9.2), .5, .9 * jolt)
    elif nm == "langis":
        for i, (col, sp, w0, al) in enumerate(((AMB, .95, .34, .62), (GRN, 2.3, .09, .28))):
            for o in O[f"PLT{i}"].children_recursive: o.hide_render = False
            v = max(0, t - 53.85) * sp; z = 2.0 - v if i == 0 else 2.0 - (v % 5.2); z = max(-2.1, z); d = O[f"PLT{i}_dr"]; d.location = (0, -.02, z); s = 1.35 if i == 0 else .62; d.scale = (s * (1 + .05 * math.sin(t * 6)), s, s * (1.15 if i == 0 else 1.5)); d.color = (*col, .96); d.hide_render = t < 53.7 or z <= -2.1
            st = O[f"PLT{i}_st"]; st.location = (0, .0, z); st.scale = (w0, 1, max(.01, 2.05 - z)); st.color = (*(lerp3(col, (1, 1, 1), .0)), al); st.hide_render = t < 53.85
        C((0, 0, .1, -98, 6, 14.2), (0, 0, .1, -88, 5, 12.6))
    elif nm == "pumpa": pump(t, AMB, .38, .80); C((-.2, 0, .1, -78, 7, 15.4), (0, 0, .55, -92, 6, 9.4))
    elif nm == "manipis": k = sm(t, 58.3, 59.5); pump(t, GRN, .34 * (1 - k) + .04, .55); C((0, 0, .5, -100, 7, 11.4), (0, 0, .35, -88, 6, 8.0))
    elif nm == "bakal":
        j = .018 * math.sin(t * 95); pump(t, GRN, .04, .5, 4.2, True, j); hitk = max(0, math.sin(t * 8.4)) ** 4; L_ = O["IP_pl"].location.z
        for n in range(3): sparks(t, 60.12 + .34 * n + (.0 if n < 2 else .1), ((-.36, .36, -.3)[n], -.35, .15), 16, sp=.95, off=100 + 16 * n, size=.06)
        C((.0, 0, .30, -80, 7, 7.0), (0, 0, .15, -94, 8, 4.6), .6, .35)
    return nm
