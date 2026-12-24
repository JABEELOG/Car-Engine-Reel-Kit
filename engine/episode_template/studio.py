"""the 3D studio scenes of this video (worked example: where did the catalytic converter go?). blender -b engine.blend -P studio.py -- --times 25,30"""
import bpy, os, sys
EPDIR = os.path.dirname(os.path.abspath(sys.argv[sys.argv.index("-P") + 1])); KIT = os.path.dirname(os.path.dirname(EPDIR)); KIT = KIT if os.path.exists(os.path.join(KIT, "engine", "kit.py")) else os.path.dirname(KIT); LIB = os.path.join(KIT, "engine", "lib"); sys.path[:0] = [EPDIR, LIB]
import brand3d; brand3d.apply(KIT)
lib = lambda n: exec(compile(open(os.path.join(LIB, n), encoding="utf-8").read(), n, "exec"), globals())
lib("studio_base.py")
CAT = [o for o in CUT if o.name.startswith(("ex_cat", "ex_hc", "ex_hb"))]; REST = [o for o in CUT if o not in CAT]
# ---------------------------------------------------------------- plain pipe where the converter should be, with rough welds
WELD = mat("exweld", (.20, .15, .12), .0, .75, .5); GHO = mat("exgho", (1., .06, .03), 3.2, .5, 0)
def welds(z): return [half("ex_w", L_((x - .07, 0, z), (x, 0, z), (x + .07, 0, z)), lambda i: (.52, .57, .52)[i], .44, WELD) for x in (7.0, 12.2)]
PLN = [half("ex_pl", lin(7.0, 12.2), PR, PI_)] + welds(ZA)
gp = [V((x, -.12, ZA + s * r_)) for s, L in ((1, zip((7.0, 7.45, 7.7, 11.5, 11.75, 12.2), (.62, 1.0, 1.2, 1.2, 1.0, .62))),) for x, r_ in L]; gp2 = [V((p.x, p.y, 2 * ZA - p.z)) for p in gp]
GH = [new(tube_mesh("gho", [a.lerp(b, .08), a.lerp(b, .5), a.lerp(b, .92)], .035, GHO, 10)) for q in (gp, gp2) for a_, b_ in zip(q, q[1:]) for n_ in [max(1, round((b_ - a_).length / .5))] for a, b in [(a_.lerp(b_, i / n_), a_.lerp(b_, (i + 1) / n_)) for i in range(n_)]]
# ---------------------------------------------------------------- side by side: second lane under the first
ZB = ZA - 3.15; LA = [half("cm_a", lin(2.0, 7.0), PR, PI_)]; LB = [half("cm_b", lin(2.0, 16.6, ZB), PR, PI_)] + welds(ZB)
# ---------------------------------------------------------------- honeycomb, face on
CER = mat("excer", (.86, .70, .46), .26, .65, .0); GLW = mat("exglow", (1., .62, .22), 2.0, .5, 0)
def web(nm, pitch, R_, depth, m, wall=.10, y0=0., skin=0.):
    """hexagonal cells as a real web with tunnels; skin > 0 makes only a thin lining inside every cell"""
    vs, fs = [], []; ro = pitch / math.sqrt(3); q = int(R_ / pitch) + 2; cs = []
    hexa = lambda c, r_: [(c[0] + r_ * math.cos(pi / 6 + pi / 3 * k), c[1] + r_ * math.sin(pi / 6 + pi / 3 * k)) for k in range(6)]
    for i in range(-q, q + 1):
        for j in range(-q, q + 1):
            c = (pitch * (i + j * .5), pitch * math.sqrt(3) / 2 * j)
            if math.hypot(*c) > R_ - ro * .9: continue
            cs.append(c); b = len(vs); A_, B_ = (hexa(c, ro), hexa(c, ro * (1 - wall))) if not skin else (hexa(c, ro * (1 - wall)), hexa(c, ro * (1 - wall - skin)))
            for h_, y in ((A_, y0), (B_, y0 + .02 * pitch), (B_, y0 + depth)): vs += [(x, y, z) for x, z in h_]
            for k in range(6): l_ = (k + 1) % 6; fs += [(b + k, b + l_, b + 6 + l_, b + 6 + k), (b + 6 + k, b + 6 + l_, b + 12 + l_, b + 12 + k)]
    me = bpy.data.meshes.new(nm); me.from_pydata(vs, [], fs); me.materials.append(m); o = bpy.data.objects.new(nm, me); S.collection.objects.link(o); return new(o), cs
def disc(nm, y, r_, m, seg=64):
    me = bpy.data.meshes.new(nm); me.from_pydata([(r_ * math.cos(2 * pi * k / seg), y, r_ * math.sin(2 * pi * k / seg)) for k in range(seg)], [], [tuple(range(seg))]); me.materials.append(m); o = bpy.data.objects.new(nm, me); S.collection.objects.link(o); return new(o)
HCo, HCc = web("hc", .235, 2.06, 1.6, CER, .13); HCs = new(tube_mesh("hcs", L_((0, 0, -.12), (0, 0, -.05), (0, 0, 1.7)), lambda i: (2.12, 2.16, 2.16)[i], SM, 96)); HCi = new(tube_mesh("hci", L_((0, 0, -.12), (0, 0, 1.7)), 2.05, SM, 96)); HCr = new(tube_mesh("hcr", L_((0, 0, -.12), (0, 0, -.12001)), lambda i: (2.16, 2.05)[i], SM, 96)); HCg = disc("hcg", 1.62, 2.05, GLW)
for o in (HCs, HCi, HCr): o.data.transform(__import__("mathutils").Matrix.Rotation(-pi / 2, 4, "X"))
HC = [HCo, HCs, HCi, HCr, HCg]; [setattr(o, "location", (0, 90, 0)) for o in HC]
# ---------------------------------------------------------------- one cell up close: lining + three metals
COA = mat("excoa", (.95, .90, .80), .28, .16, 1.0); MCo, MCc = web("mc", 2.5, 6.6, 4.2, CER, .10); MCl, _ = web("ml", 2.5, 6.6, 4.1, COA, .10, .03, .045); MCg = disc("mcg", 4.3, 7.4, mat("exglow2", (1., .50, .16), .45, .5, 0)); MC = [MCo, MCl, MCg]; [setattr(o, "location", (0, 130, 0)) for o in MC]
def rock(nm, col, seed, em=.30):
    b = _bm.new(); _bm.ops.create_icosphere(b, subdivisions=2, radius=1.0); rr = __import__("random").Random(seed)
    for v in b.verts: v.co *= .80 + .36 * rr.random()
    me = bpy.data.meshes.new(nm); b.to_mesh(me); b.free(); me.materials.append(mat(nm, col, em, .22, .6)); o = bpy.data.objects.new(nm, me); S.collection.objects.link(o); return new(o)
ROCK = [rock("Pt", (.88, .87, .84), 3), rock("Pd", (.55, .66, .86), 5), rock("Rh", (.96, .74, .66), 8)]
# ---------------------------------------------------------------- molecules (ball models)
MC_, MO_, MH_, MN_ = mat("mC", (.05, .05, .06), .02, .35, 0), mat("mO", (.95, .06, .04), .18, .35, 0), mat("mH", (.95, .95, .95), .18, .35, 0), mat("mN", (.08, .22, .98), .22, .35, 0)
FORM = dict(CO=((MC_, -.15, 0, .19), (MO_, .15, 0, .18)), HC=((MC_, -.24, 0, .17), (MC_, 0, .09, .17), (MC_, .24, 0, .17), (MH_, -.40, .10, .10), (MH_, -.30, -.17, .10), (MH_, -.06, .27, .10), (MH_, .10, .26, .10), (MH_, .40, .10, .10), (MH_, .30, -.17, .10)), NO=((MN_, -.15, 0, .19), (MO_, .15, 0, .18)), N2=((MN_, -.14, 0, .18), (MN_, .14, 0, .18)), WA=((MO_, 0, .05, .20), (MH_, -.18, -.10, .12), (MH_, .18, -.10, .12)), C2=((MO_, -.28, 0, .17), (MC_, 0, 0, .19), (MO_, .28, 0, .17)))
MOL = {}
for k_, F_ in FORM.items():
    b = _bm.new(); ms = []
    for m, x, z, r_ in F_:
        if m not in ms: ms.append(m)
        n0 = len(b.faces); _bm.ops.create_uvsphere(b, u_segments=20, v_segments=12, radius=r_, matrix=__import__("mathutils").Matrix.Translation((x, 0, z))); b.faces.ensure_lookup_table()
        for f_ in b.faces[n0:]: f_.material_index = ms.index(m); f_.smooth = True
    me = bpy.data.meshes.new("mol" + k_); b.to_mesh(me); b.free(); [me.materials.append(m) for m in ms]; MOL[k_] = []
    for i in range(9): o = bpy.data.objects.new(f"mol{k_}{i}", me); S.collection.objects.link(o); MOL[k_].append(new(o))
def mol(k_, i, p, s, t, ph=0.):
    o = MOL[k_][i]; o.hide_render = s < .02; o.location = p; o.scale = (s,) * 3; o.rotation_euler = (.35 * math.sin(t * 1.7 + ph), .5 * math.sin(t * 1.3 + ph * 2), .5 * math.sin(t * 1.9 + ph))
HS = dict(CO=.62, HC=.45, NO=.62, N2=.64, WA=.66, C2=.46); DIRTY, CLEAN = ("CO", "HC", "NO"), ("N2", "WA", "C2")
def stream(t, kinds, x0, x1, n=6, i0=0, z=None, sp=.16, s=.62, k=1., wide=.5, path=None):
    for a, kd in enumerate(kinds):
        for i in range(n):
            r_ = RD[a * 11 + i + 3]; v = (t * sp * (.85 + .3 * r_[1]) + (i + a / 3) / n) % 1; x = x0 + (x1 - x0) * v; p = path(x) if path else V((x, 0, ZA if z is None else z)); mol(kd, i0 + i, p + V((0, -.25 - .1 * r_[3], (r_[2] - .5) * wide + .05 * math.sin(t * 3 + i))), s * k * min(1, v * 7, (1 - v) * 7), t, i * 1.7 + a)
# ---------------------------------------------------------------- the rear sensor (it has eyes), its wire and the computer
def solid(nm, prof, m, seg=28, loc=(0, 0, 0)):
    """turned part along z: (z, radius) pairs"""
    o = tube_mesh(nm, [V((0, 0, z)) for z, _ in prof], lambda i: prof[i][1], m, seg); [setattr(p, "use_smooth", seg > 8) for p in o.data.polygons]; o.data.set_sharp_from_angle(angle=R(35)); o.location = loc; return new(o)
XS = 13.75; ZT = ZA + PR; BRS, BKR, ALU, EYW = mat("sbrs", (.80, .55, .18), .04, .3, .8), mat("sbk", (.05, .05, .06), .02, .5, 0), mat("salu", (.70, .73, .78), .04, .38, .7), mat("seye", (1, 1, 1), .55, .4, 0)
SN = [solid("sn1", [(-.62, .0), (-.62, .10), (-.58, .13), (0, .13)], BRS), solid("sn2", [(-.02, .0), (-.02, .33), (.26, .33), (.26, 0)], BRS, 6), solid("sn3", [(.26, .0), (.26, .27), (.98, .27), (1.06, .22), (1.06, 0)], ALU, 40), solid("sn4", [(1.06, .0), (1.06, .17), (1.36, .14), (1.36, 0)], BKR)]
for o in SN: o.location = (XS, 0, ZT)
EYE = [new(o) for o in (tube_mesh("eyw", L_((0, 0, 0), (0, 0, .001)), .1, EYW),)][:0]
def ballo(nm, r_, m):
    b = _bm.new(); _bm.ops.create_uvsphere(b, u_segments=24, v_segments=14, radius=r_); me = bpy.data.meshes.new(nm); b.to_mesh(me); b.free(); me.shade_smooth(); me.materials.append(m); o = bpy.data.objects.new(nm, me); S.collection.objects.link(o); return new(o)
EYE = [ballo("eyL", .135, EYW), ballo("eyR", .135, EYW), ballo("puL", .066, BKR), ballo("puR", .066, BKR), ballo("mou", .11, mat("smou", (.35, .02, .03), .05, .5, 0))]
EC0 = V((XS - .05, .30, 3.15)); WPTS = bez(L_((XS, 0, ZT + 1.34), (XS, 0, ZT + 1.9), (XS + .55, .05, ZT + 2.0), (XS + .75, .1, ZT + 2.3), (XS + .2, .15, EC0.z - .75), (XS - .05, .2, EC0.z - .60)), 12); WIR = [new(tube_mesh("wir", WPTS, .055, mat("swir", (.75, .10, .06), .10, .5, 0), 16))]
ECU = [box("ecb", -.95, .95, -.22, .22, -.62, .62, ALU)] + [box("ecf", -.82 + .205 * i, -.76 + .205 * i, -.30, -.2, -.52, -.06, ALU) for i in range(9)] + [box("ecc", -.34, .34, -.16, .16, -.80, -.60, BKR)]
LMP = mat("sled", (1, .30, .02), 0., .4, 0); LED_ = ballo("ecl", .10, LMP); ECU.append(LED_); LED_.data.transform(__import__("mathutils").Matrix.Translation((.72, -.24, .36)))
f_ = bpy.data.curves.new("ect", "FONT"); f_.body = "COMPUTER"; f_.size = .25; f_.align_x = f_.align_y = "CENTER"; f_.font = bpy.data.fonts.load(r"C:\Windows\Fonts\ariblk.ttf", check_existing=True); f_.extrude = .006; f_.materials.append(BKR); o = bpy.data.objects.new("ect", f_); S.collection.objects.link(o); o.rotation_euler = (pi / 2, 0, 0); ECT = new(o)
EKS = brand3d.badge("ECU_ks", .52); new(EKS); ECB = [o.location.copy() for o in ECU]
# ---------------------------------------------------------------- ride path (this car has no converter)
XK = [(T_CT, 28.6), (T_MU, 21.4), (T_MU + .35, 21.0), (25.95, 19.2), (26.5, 18.9), (26.95, 18.0), (27.5, 16.9), (T_FL + .02, 16.4), (T_FL + .42, 14.5), (29.20, 13.5), (29.72, 12.5), (T_BR - .05, 10.35), (T_BR + .16, 10.05), (31.2, 10.0), (T_TU, 9.55), (T_GO, 9.3), (T_GO + .28, 7.6), (T_GO + .46, 6.3), (T_CY + .02, 2.5)]
bx = lambda t: kx(t, XK)
BRN, BLU = (.20, .09, .04), (.35, .75, 1.3)
def flow(t, k=1., cat=True, z0=ZA, straight=False, x0=2.2, x1=29.8, n=300, off=0, spd=.115, sz=1.):
    """hot gas through the pipe: brown; with a converter it leaves clean and blue"""
    for j in range(n):
        r_ = RD[(j * 7 + j // 150) % 150]; x = x0 + (x1 - x0) * ((j / n + .3 * r_[0] + t * spd * (.9 + .2 * r_[1])) % 1); p = V((x, 0, z0)) if straight else onroute(x); R_ = .34; brick = cat and (7.75 < x < 8.75 or 10.45 < x < 11.45)
        if cat and 7.75 < x < 11.45: R_ = .95; p = V((x, 0, z0))
        if not straight and 15.8 < x < 22.2: R_ = .40 if abs(x - 18) < .6 or abs(x - 20) < .6 else .75
        jig = 0 if brick else .10 if x > 7 and x < 16 else .06 if x < 7 else .10 * max(0, 1 - (x - 16) / 6); z = (r_[2] - .5) * 2 * R_ * .9
        if brick: z = (round(z / .165 - .5) + .5) * .165
        up = not straight and x < 5.2; dirty = not cat or x < 7.75; c = BRN if dirty else lerp3(BRN, BLU, gt.cl((x - 7.75) / 3.6)); q = off + j; dot("A" if q < 150 else "E", q % 150, p + V((z * .9 if up and x > 3.6 else 0, -.05 - .10 * r_[3], (0 if up and x > 3.9 else z) + jig * math.sin(t * 47 + j * 2.3))), (.062 if dirty else .046) * (.6 + .7 * r_[4]) * k * sz, c)
def rideph(t):
    if t < T_VA: return 545 + 33 * (t - T_CY) / (T_VA - T_CY)
    if t < T_BM: u = (t - T_VA) / (T_BM - T_VA); return 578 + 507 * u ** 1.6
    return 1085 + 172 * (1 - math.exp(-(t - T_BM) / .26)) + 88 * s2(t, 35.55, 37.2) + 14 * gt.cl((t - 37.0) / 2)
def pose(t):
    nm, t0, t1 = next((s for s in SH if s[1] <= t < s[2]), SH[-1]); u = t - t0; k = u / (t1 - t0)
    for o in MOV: o.hide_render = True
    for o in LGT: o.hide_render = True; o.data.energy = 0
    for n in FMAP: n.inputs["Location"].default_value = (0, 0, -t * 2.2)
    for p in ("CG", "CD", "IP", "F"): O[p].location = (0, 0, 0)
    hide(TG.o + TD.o + BL_ + NEW); O["Vio"].scale = (1, 1, 1); O["Vio"].rotation_euler = (0, 0, 0); BOY.hide_render = True; CL.energy = 0; O["CG_fire"].data.color = (1, .45, .12)
    [setattr(O[r_], "hide_render", True) for q_ in ("RD", "CP", "HB", "HN", "TW", "WB") if q_ in O for r_ in [o.name for o in O[q_].children_recursive]]
    for o in CUT + PLN: o.location = (0, 0, 0)
    if nm == "kotse":
        hide(VG, False); hide([o for o in VG if o.name.startswith(("Vio_pi", "Vio_hv", "Vio_tnk", "Vio_cnd", "Vio_fl"))]); O["disc0"].hide_render = O["discg0"].hide_render = False
        for q in ("0L", "0R", "1L", "1R"): O[f"VioW{q}"].rotation_euler.y = 0
        O["Vio_eng"].scale = O["Vio_cmp"].scale = (1,) * 3; hide(CARX[:1] + [CARTIP], False); n = len(CR)
        for j in range(70):
            v = (j / 70 * .30 + (t - 21.7) * .62); r_ = RD[j]
            if not 0 < v < 1: continue
            p = CR[int(v * (n - 1))]; dot("E", j, p + V((0, .06 * (r_[0] - .5), .07 + .05 * r_[1])), .022 * (.5 + r_[2]) * min(1, v * 8, (1 - v) * 8), (2.4, .75, .10))
        for j in range(34):                                                              # dirty puffs out of the tail pipe
            r_ = RD[j + 30]; v = (t * 1.1 + r_[0]) % 1; dot("A", 100 + j, (-2.48 - .85 * v, .50 + .26 * (r_[1] - .5) * v, .20 + .34 * v * (.4 + r_[2])), .075 * v ** .5 * (1 - v) ** .5 * (.8 + r_[3]) * (1 - s2(t, T_DV + .05, T_DV + .30)), (.36, .27, .18))
        x = gt.cl((t - T_DV) / (T_IN - T_DV)); w = s2(x, 0, 1); tip = V((-2.46, .50, .20)); c = K(t, [(T_0, (-.2, 0, .62, 62, 20, 12.5, 50, 6)), (T_0 + .62, (-.55, .1, .56, 104, 15, 7.4, 50, -1)), (21.9, (-.9, .2, .52, 122, 13, 6.3, 50, 0)), (T_DV, (-1.5, .35, .42, 140, 13, 4.7, 50, 1))]); a, e = R(c[3]), R(c[4]); tg = V(c[:3]); p = tg + V((math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e))) * c[5]
        p1 = tip + V((-.10, 0, 0)); pm = V((-4.0, .95, .45)); w2 = w ** 1.5; p = p * (1 - w2) ** 2 + pm * 2 * w2 * (1 - w2) + p1 * w2 * w2; look(p, tg.lerp(tip + V((.35, 0, 0)), s2(x, 0, .55)), 50 - 22 * w2, c[7] - 28 * math.sin(pi * x), 0, t)
        if t < T_DV: e_, rl = swoop(t, T_0 + .02, (.27, .545, .30)); d = 2.1; ant = s2(t, T_DV - .28, T_DV); boy(scr(e_[0] + .03 * ant, e_[1] + .012 * math.sin(t * 6) - .05 * ant, d), hs(e_[2], d), R(rl), 1 + .10 * ant, 1 - .12 * ant)
        else:
            j = s2(x, 0, .74); P0 = scr(.30, .495, 2.1); P1 = P0.lerp(tip + V((-.10, 0, .0)), j) + V((0, 0, .16 * math.sin(pi * j))); h = hs(.30, 2.1) * (1 - j) + .095 * j; st = 1 + .55 * s2(x, .55, .74)
            if x < .80: boy(P1, h, R(-24 * math.sin(pi * j) - 200 * s2(x, .28, .74)), 1 / math.sqrt(st), st)
    elif nm == "tubo":
        s = .25 + 9.2 * (k ** 1.05); hide(PIPE, False); look(T2(s), T2(s + .6), 24, 34 * math.sin(k * 5.0), .10, t); CLO.location = CAM.location; CL.energy = 1.6; CL.color = (1, .72, .45)
        for j in range(120):
            r_ = RD[j]; v = (1 - (t * 1.35 + r_[0]) % 1); q = s + .3 + v * 3.4; dot("A" if j % 3 else "E", j, T2(q) + V((0, (r_[1] - .5) * .42, (r_[2] - .5) * .42)), .013 * (.6 + r_[3]), (1.5, .50, .10) if j % 3 else (.34, .24, .16))
        boy(T2(s + .74) - V((0, 0, .02)), .27, R(20 * math.sin(t * 15) + 360 * s2(k, .25, .7)))
    elif nm == "putol":
        hide(REST + PLN, False); cyl("CG", rideph(t), (.16, .12, .10), .4); flow(t, 1., False); x = bx(t); P_ = onroute(x); v = (bx(t + .02) - bx(t - .02)) / .04; fast = gt.cl((abs(v) - 3) / 12)
        for k_, o in enumerate(WAV): q = (t * .9 + k_ / 8) % 1; xw = 16.2 + 5.6 * q; o.hide_render = False; o.location = (xw, .02, ZA); s_ = 1.30 * (1 - q) ** .8; o.scale = (1, s_, s_)
        g_on = T_TG - .02 < t < T_GO + .1 and (t < T_TG + .3 or (t * 3.2) % 1 < .62); hide(GH, not g_on); br = math.exp(-(t - T_BR) / .22) * math.sin((t - T_BR) * 24) if t > T_BR else 0
        rm = gt.cl(min(s2(x, 16.0, 16.8), 1 - s2(x, 21.2, 22.0))) * (1 - .62 * max(0, 1 - abs(x - 18) / .75, 1 - abs(x - 20) / .75)); sh_ = s2(t, T_BR - .02, T_BR + .30) * (1 - s2(t, T_GO, T_GO + .25))
        d = kx(t, [(T_CT, 7.0), (T_MU, 7.6), (T_MU + .9, 8.6), (27.2, 8.6), (T_FL + .3, 5.0), (29.5, 5.0), (T_BR, 6.2), (T_TG + .05, 6.0), (31.1, 8.6), (T_GO, 8.4), (T_GO + .4, 6.6), (T_CY, 7.4)]); ld = -.9 * fast; az = -90 + 6 * math.sin(t * .8); end = s2(t, T_CY - .16, T_CY + .02); tg = V((x + ld + .25 * (1 - fast) * (1 - sh_), 0, P_.z - .15 * (1 - sh_) + .15 * sh_)).lerp(V((1.9, 0, 2.35)), end); view(t, [(0, (*tg, az, 6, d, 50, -7 * fast + 2 * math.sin(t * 1.1)))], .10 * fast + .5 * max(0, br) + .35 * math.exp(-max(0, t - T_TG) / .2) * (t > T_TG), 4.2 * (1 - gt.cl(u / .24)) ** 2.4)
        h = .80 + .78 * rm + .95 * sh_; st = 1 + .18 * fast; sk = 1 + .22 * br; lk = .22 * math.sin((t - T_TG) * 5.2) * (T_TG + .35 < t < T_TU); boy(P_ + V((lk, -.62 if sh_ > .1 else -.34, .03 * math.sin(t * 7) * (1 - fast) + .30 * sh_)), h, R(9 * fast * math.sin(t * 13) - 16 * br), st * sk, 1 / st / sk)
    elif nm == "makina":
        hide(CUT[:1], False); ph = rideph(t); q = ph % 720; b = t - T_BM; c, al, _ = gas(q); f = math.exp(-b / .22) if b > 0 else 0; ex = s2(t, 35.72, 36.3)
        if b > 0: c, al, _ = flame(b * .9); c = lerp3(c, (.30, .20, .12), s2(b, .5, 1.1)); al = al + (.50 - al) * s2(b, .5, 1.1)
        cyl("CG", ph, c, al * .85 * (1 - .35 * s2(b, .35, 1.0)), 1.2 * f); flow(t, .8 if t < T_VA + .3 else 1.25 * ex, False, x0=2.2, x1=7.0, n=150 if ex else 300, spd=.45 if ex else .115) if t < T_VA + .3 or ex > .02 else None; z = S["CG_zh"]
        if t > 36.9: stream(t, DIRTY, 1.9, 4.6, 2, 0, sp=.40, s=.62, k=s2(t, 36.9, 37.5), wide=.30, path=onroute)
        view(t, [(T_CY, (1.9, 0, 2.35, -90, 6, 7.4, 50, 0)), (T_VA - .12, (1.1, 0, 2.1, -89, 7, 6.6, 50, -2)), (T_VA + .30, (.35, 0, 1.45, -90, 6, 6.2, 50, 1)), (T_BM - .12, (0, 0, 1.45, -92, 5, 5.9, 50, 2)), (T_BM + .10, (0, 0, 1.0, -90, 6, 8.6, 50, 0)), (35.75, (.2, 0, .95, -88, 7, 7.6, 50, 0)), (36.8, (1.02, 0, 1.45, -90, 6, 9.6, 50, 0)), (T_GN, (1.15, 0, 1.55, -93, 5, 8.9, 50, 1))], 1.0 * f + .12 * s2(t, T_BM - .5, T_BM) * (b < 0))
        if t < T_VA: v = s2(t, T_CY, T_VA - .1); P_ = V((2.5, 0, 2.83)).lerp(V((1.02, 0, 2.80)), v); w = s2(t, T_VA - .16, T_VA); P_ = P_.lerp(V((.62, 0, 2.30)), w); boy(P_ + V((0, -.45, 0)), .70, R(10 * math.sin(t * 16) * (1 - v)), 1 - .45 * w, 1 + .35 * w)
        else: ride("CG", 1.16, fall=(t - T_VA) * 1.5, jig=.55 * (1 - s2(t, T_VA, T_VA + .3)) + (.03 * math.sin(t * 90) if 0 < b < .5 else 0), tn=(1, 1, 1))
        balls(t, T_BM, z)
        if b > 0: sparks(t, T_BM, (0, -.6, z - .2), 46, sp=3.0, off=90, size=.05)
    elif nm == "ganito":                                                                  # the healthy converter drops into the gap
        hide(REST + CAT, False); q = eo(t, T_GN + .02, T_GN + .30); dz = 4.2 * (1 - q) ** 1.5; hit = T_GN + .27; rb = .16 * max(0, math.exp(-(t - hit) / .10) * math.sin((t - hit) * 30)) if t > hit else 0
        for o in CAT: o.location.z = dz + rb
        flow(t, 1., True); f = math.exp(-(t - hit) / .16) if t > hit else 0; view(t, [(T_GN, (9.6, 0, -.1, -98, 8, 11.4, 50, 3)), (hit, (9.6, 0, -.25, -93, 7, 10.4, 50, 0)), (T_HC, (9.0, 0, -.3, -84, 6, 7.6, 50, -1))], .8 * f)
        if t > hit: sparks(t, hit, (7.0, -.4, ZA), 24, sp=2.4, off=90, size=.05); sparks(t, hit, (12.2, -.4, ZA), 24, sp=2.4, off=20, size=.05)
        e_, rl = swoop(t, T_GN, (.25, .665, .25), -1, .42); boy(scr(e_[0], e_[1] + .008 * math.sin(t * 6), 3.2), hs(e_[2], 3.2), R(rl))
    elif nm == "bahay":                                                                   # face on, then a flight at the holes
        hide(HC, False); z_ = s2(t, T_HD - .05, T_HD + .55); view(t, [(T_HC, (.0, 90, .1, -118, 14, 11.5, 50, 8)), (T_HC + .5, (0, 90, .05, -97, 5, 9.4, 50, 0)), (T_HD - .05, (0, 90, .05, -90, 3, 8.6, 50, -1)), (T_HD + .55, (.35, 90, .35, -86, 4, 3.6, 50, 4)), (T_MT, (.35, 90, .35, -89, 3, 2.3, 50, 1))], .25 * math.exp(-max(0, t - T_HD) / .2) * (t > T_HD)); GLW.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 1.5 + .7 * math.sin(t * 5)
        for j in range(90):                                                              # gas streams into the cells
            r_ = RD[j]; c = HCc[(j * 37) % len(HCc)]; v = (t * .9 + r_[0]) % 1; dot("A", j, V((c[0], 90 - 3.0 * (1 - v) + .5 * v, c[1])), .040 * (.6 + .6 * r_[1]) * min(1, v * 5), (.55, .26, .08))
        e_, rl = swoop(t, T_HC, (.24, .665, .28), -1, .45); boy(scr(e_[0], e_[1] + .008 * math.sin(t * 6), 2.0 - .7 * z_), hs(e_[2], 2.0 - .7 * z_), R(rl))
    elif nm == "metal":                                                                   # lining, then the three metals
        hide([MCo, MCg], False); q = sm(t, T_MT + .12, T_MT + .95); MCl.hide_render = q < .01; MCl.scale = (1, max(.01, q), 1); MCl.location.y = 130 + .0; hit = math.exp(-max(0, t - T_MM) / .25) * (t > T_MM)
        view(t, [(T_MT, (1.1, 130, .9, -112, 12, 5.2, 50, 7)), (T_MT + .9, (.5, 130, .45, -98, 6, 6.4, 50, 1)), (T_RH, (0, 130, .35, -88, 4, 7.4, 50, -1)), (48.0, (0, 130, .35, -84, 4, 6.7, 50, 1))], .6 * hit)
        CLO.location = CAM.location + V((.6, 0, .9)); CL.energy = 90; CL.color = (1, .95, .88); d = 3.4
        for i, (o, a, (x_, y_)) in enumerate(zip(ROCK, (T_PT, T_PD, T_RH), ((.20, .335), (.50, .285), (.80, .335)))):
            q = back(t, a - .06, a + .24); o.hide_render = q < .02; b_ = .010 * math.sin(t * 3 + i * 2) + .02 * hit * (-1) ** i; o.location = scr(x_, y_ + b_ + .25 * (1 - min(1, q)), d); o.scale = (.168 * q * (1 + .16 * hit),) * 3; o.rotation_euler = (t * .8 + i, t * 1.1 + i * 2, t * .5)
            if a < t < a + .6: sparks(t, a + .05, scr(x_, y_, d - .3), 16, sp=1.2, off=30 * i, size=.018)
        if t > T_MM: [sparks(t, T_MM + .28 * i, scr(x_, .31, d - .3), 18, sp=1.4, off=30 * i, size=.02) for i, x_ in enumerate((.2, .5, .8))]
        e_, rl = swoop(t, T_MT, (.30, .625, .30), 1, .45); hp = .02 * abs(math.sin(t * 9)) * (t > T_MM); boy(scr(e_[0], e_[1] - hp + .006 * math.sin(t * 6), 2.6), hs(e_[2], 2.6), R(rl))
    elif nm == "gas":                                                                     # dirty in, clean out
        hide(REST + CAT, False); flow(t, 1., True); mv = s2(t, T_OU - .05, T_OU + .85); g_in, g_out = 1 - s2(t, T_OU + .5, T_OU + 1.0), s2(t, T_OU + .2, T_OU + .8)
        view(t, [(T_GS, (4.6, 0, 1.2, -84, 9, 11, 50, 6)), (T_GS + .6, (6.75, 0, .45, -92, 6, 9.2, 50, 0)), (T_OU - .05, (6.95, 0, .45, -88, 6, 8.8, 50, 0)), (T_OU + .85, (12.35, 0, .45, -91, 6, 9.0, 50, 0)), (T_HB, (12.55, 0, .45, -87, 6, 8.5, 50, 0))], .06 * math.sin(pi * mv))
        if g_in > .02: stream(t, DIRTY, 4.9, 7.65, 3, 1, sp=.24, s=.56, k=g_in, wide=.55, path=onroute)
        if g_out > .02: stream(t, CLEAN, 11.55, 15.2, 3, 1, sp=.20, s=.58, k=g_out, wide=.50)
        d = 4.0; gl = V((7.5, -.3, ZA))
        for (kd, a), x_ in zip((("CO", T_CO), ("HC", T_HX), ("NO", T_NX)), (.20, .50, .80)):
            q = back(t, a - .05, a + .25); w = s2(t, T_OU - .02 + .10 * (x_ < .3), T_OU + .40 + .10 * (x_ < .3)); mol(kd, 0, scr(x_, .325 + .010 * math.sin(t * 3 + x_ * 9), d).lerp(gl, w), HS[kd] * q * (1 - w) ** .7, t, x_ * 7)
        for (kd, a), x_ in zip((("N2", T_N2), ("WA", T_WA), ("C2", T_C2)), (.20, .50, .80)):
            q = back(t, a - .05, a + .25); w = eo(t, a - .12, a + .25); mol(kd, 0, V((11.6, -.3, ZA)).lerp(scr(x_, .325 + .010 * math.sin(t * 3 + x_ * 9), d), w), HS[kd] * q if q > 0 else 0, t, x_ * 7)
        e_, rl = swoop(t, T_GS, (.24, .665, .27), 1, .45); fl = math.sin(pi * mv); boy(scr(e_[0] + .10 * fl, e_[1] - .03 * fl + .008 * math.sin(t * 6), 3.0), hs(e_[2], 3.0), R(rl + 14 * fl))
    elif nm in ("hambing", "amoy"):                                                       # with / without, then straight out into the air
        hide(CAT + LA + [o for o in REST if o.name.startswith("ex_mid")] + LB, False); am_ = nm == "amoy"; go = s2(t, T_LS, T_LS + .75)
        flow(t, 1., True, ZA, True, 2.2, 16.0, 150, 0, .20); flow(t, 1.15, False, ZB, True, 2.2, 18.4, 150, 150, .24)
        view(t, [(T_HB, (8.6, 0, -1.6, -96, 7, 15.5, 50, 4)), (T_HB + .45, (9.6, 0, -1.75, -91, 5, 17.6, 50, 0)), (T_LS, (9.9, 0, -1.8, -89, 5, 17.0, 50, 0)), (T_LS + .75, (16.75, 0, ZB + .45, -84, 6, 9.4, 50, -4)), (T_AM, (17.1, 0, ZB + .55, -80, 6, 8.8, 50, 0)), (T_AM + .7, (17.2, 0, ZB + .6, -92, 5, 7.4, 50, 2)), (67.0, (17.2, 0, ZB + .65, -88, 5, 6.4, 50, 0))], .10 * math.sin(pi * go) + .45 * math.exp(-max(0, t - 66.13) / .2) * (t > 66.13))
        a_ = s2(t, T_LS + .1, T_LS + .8); puffs(t, (17.0, 0, ZB), a_, 26, .62, .55, (.42, .34, .24) if not am_ else mix_((.42, .34, .24), (.62, .60, .55), s2(t, T_AM, T_AM + .8)), (1.3, 0, 1.3), .5, .42 * (1 - .75 * s2(t, 64.9, 65.5)), .2)
        stream(t, DIRTY, 13.2, 19.0, 3, 1, ZB, sp=.26, s=.56, k=a_ * (1 - .0 * am_), wide=.6) if not am_ else None
        if am_:                                                                           # carbon monoxide all around him, no smell
            for i in range(9): r_ = RD[i + 20]; an = i * 2.4 + t * .5; q = back(t, 64.32 + .05 * i, 64.62 + .05 * i); mol("CO", i, scr(.5 + (.24 + .17 * r_[0]) * math.cos(an), .40 + (.13 + .09 * r_[1]) * math.sin(an * 1.0), 4.5 + .8 * math.sin(an)), .50 * q, t, i)
            e_, rl = (K(t, [(T_AM, (.24, .60, .26)), (T_AM + .5, (.50, .455, .32)), (67.0, (.50, .46, .34))]), 0); bs = math.sin(t * 60) * .010 * (66.1 < t < 66.6); boy(scr(e_[0] + bs, e_[1] + .008 * math.sin(t * 6), 4.0), hs(e_[2], 4.0), R(6 * math.sin(t * 3)))
        else: e_, rl = swoop(t, T_HB, (.20, .60, .22), -1, .45); e_ = [p_ + (q_ - p_) * s2(t, T_LS + .2, T_LS + .8) for p_, q_ in zip(e_, (.24, .60, .26))]; boy(scr(e_[0] + .12 * math.sin(pi * go), e_[1] + .008 * math.sin(t * 6), 4.0), hs(e_[2], 4.0), R(rl + 16 * math.sin(pi * go)))
    else:                                                                                 # the sensor behind the converter is a gossip
        gone = s2(t, T_NO, T_NO + .30); hide(REST, False); hide(CAT, gone > .97); hide(PLN, gone < .5); sc_ = 1 - gone
        for o in CAT: o.location.z = 3.6 * gone ** 2
        flow(t, 1., gone < .5, x0=6.0, x1=24.0, spd=.17); hide(SN + EYE + WIR + ECU + [ECT], False); sg = t > T_SG; ch = t > T_CH; mad = gone; sp_ = back(t, T_SE + .14, T_SE + .50); wg = math.sin(t * 26) * (.05 if ch else .025 * (T_NO + .2 < t < T_SG + .8)); hop = .07 * abs(math.sin(t * 11)) * ch; al_ = max(0, math.sin((t - T_SG) * 16)) if T_SG < t < T_CH else (.5 + .5 * math.sin(t * 14) if ch else 0)
        for o in SN: o.location = (XS + (wg if o.name != "sn1" else 0), 0, ZT + 2.2 * (1 - min(1, sp_)) ** 1.0 * 1.4); o.rotation_euler = (0, wg * .6, 0)
        oz = SN[0].location.z; look_ = -1 if t < T_SG else 1; lx, lz = (.045 * look_ * (t < T_SG), -.03) if t < T_SG else (-.01, .06); by = -.27
        if T_BT < t < T_NO: lx = .045 * math.sin((t - T_BT) * 6)
        bl = 1 if not any(a <= t < a + .1 for a in (73.9, 75.3, 78.5)) else .12; em_ = 1 + .30 * mad
        for i, s_ in ((0, -1), (1, 1)): EYE[i].location = (XS + wg + s_ * .125, by + .02, oz + .74); EYE[i].scale = (em_, .7, em_ * bl); EYE[i + 2].location = (XS + wg + s_ * .125 + lx, by - .085, oz + .74 + lz); EYE[i + 2].scale = (1.0, .5, bl)
        tk = .35 + .65 * abs(math.sin(t * 17)) if (sg and t < 78.45) or ch else (.9 if T_NO < t < T_SG else .25); EYE[4].location = (XS + wg, by - .0, oz + .47); EYE[4].scale = (1.0, .4, tk)
        rk = .03 * math.sin(t * 40) * al_
        for o, b_ in zip(ECU, ECB): o.location = EC0 + V((rk, 0, 0))
        EKS.hide_render = False; EKS.location = EC0 + V((rk, -.34, -.29)); ECT.location = EC0 + V((rk - .08, -.232, .30)); LMP.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 5 * al_
        if sg:
            for j in range(26): v = ((t - T_SG) * 1.5 + j / 26) % 1; o_ = WPTS[int(v * (len(WPTS) - 1))]; dot("E", 100 + j, o_ + V((0, -.08, 0)), .075 * (.6 + .4 * math.sin(j)) * min(1, (t - T_SG) * 5), (2.6, 1.6, .15))
        view(t, [(T_SE, (10.6, 0, -.1, -99, 8, 9.0, 50, 5)), (73.10, (13.0, 0, .35, -90, 6, 8.2, 50, 0)), (T_BT, (13.55, 0, .75, -88, 5, 6.2, 50, 1)), (T_NO - .05, (13.55, 0, .75, -90, 5, 5.7, 50, 0)), (T_NO + .35, (12.75, 0, .45, -92, 6, 9.2, 50, -1)), (T_SG, (12.9, 0, .7, -90, 6, 9.0, 50, 0)), (T_SG + .7, (13.72, 0, 1.75, -90, 4, 9.4, 50, 0)), (T_CH, (13.72, 0, 1.70, -88, 4, 8.8, 50, 0)), (80.35, (13.72, 0, 1.55, -91, 4, 7.4, 50, 1))], .22 * math.exp(-max(0, t - T_NO) / .2) * (t > T_NO) + .05 * ch)
        e_, rl = swoop(t, T_SE, (.22, .66, .24), -1, .45); e_ = [p_ + (q_ - p_) * s2(t, T_SG, T_SG + .6) for p_, q_ in zip(e_, (.20, .655, .23))]; boy(scr(e_[0], e_[1] + .008 * math.sin(t * 6), 3.4), hs(e_[2], 3.4), R(rl))
    return nm
def mix_(a, b, k): return [x + (y - x) * k for x, y in zip(a, b)]
lib("studio_run.py")
