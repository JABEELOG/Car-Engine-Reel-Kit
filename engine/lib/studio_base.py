"""studio base: engines, flying camera, the little mechanic, exhaust line (used by every studio.py)"""
import bpy, math, os, sys, json, time; from mathutils import Vector as V, Quaternion as Qn
HG = EPDIR
exec(compile(open(os.path.join(LIB, "engines.py"), encoding="utf-8").read(), "engines", "exec")); import gt; from gt import sm, s2, eo, back, D1, D1X, T_TW, T_UP, T_BO, T_WP, T_CK; SH = gt.SHE
A = sys.argv[sys.argv.index("--") + 1:]
ZG, ZD = S["CG_zh"], S["CD_zh"]; CAM = O["Cam"]; CAM.data.clip_start = .01; CAM.data.clip_end = 200; S.render.resolution_x, S.render.resolution_y = 1080, 1920; mixc = lambda j: GRN if j % 3 == 0 else AIRC
def bez(p, n):
    out = []
    for i in range(len(p) - 1):
        a, b, c, d = p[max(0, i - 1)], p[i], p[i + 1], p[min(len(p) - 1, i + 2)]
        for k in range(n): u = k / n; out.append(V([.5 * ((2 * q) + (-w + r_) * u + (2 * w - 5 * q + 4 * r_ - s_) * u * u + (-w + 3 * q - 3 * r_ + s_) * u ** 3) for w, q, r_, s_ in zip(a, b, c, d)]))
    return out + [V(p[-1])]
def mat(nm, col, em, rough=.35, metal=.8):
    m = bpy.data.materials.new(nm); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Metallic"].default_value = metal; b.inputs["Roughness"].default_value = rough; b.inputs["Emission Color"].default_value = (*col, 1); b.inputs["Emission Strength"].default_value = em; return m
def tube_mesh(nm, pts, r, m, seg=96):
    vs, fs = [], []
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized(); u = V((0, 1, 0)); w = d.cross(u)
        for k in range(seg): a = 2 * pi * k / seg; vs.append(p + (u * math.cos(a) + w * math.sin(a)) * (r(i) if callable(r) else r))
    for i in range(len(pts) - 1):
        for k in range(seg): j = (k + 1) % seg; fs.append((i * seg + k, i * seg + j, (i + 1) * seg + j, (i + 1) * seg + k))
    me = bpy.data.meshes.new(nm); me.from_pydata(vs, [], fs); me.shade_smooth(); me.materials.append(m); o = bpy.data.objects.new(nm, me); S.collection.objects.link(o); o.hide_render = True; return o
MT, MR = mat("tunwall", (.10, .30, .42), .10), mat("tunring", (.25, 1.0, 1.0), 2.6, metal=0)
class Tun:
    def __init__(s, nm, zp, pts):
        s.p = bez([V(q) for q in pts], 14); s.l = [0]; [s.l.append(s.l[-1] + (b - a).length) for a, b in zip(s.p, s.p[1:])]; s.L = s.l[-1]; i0 = next(i for i, l in enumerate(s.l) if l > .52); s.o = [tube_mesh(nm, s.p[i0:], .235, MT)]
        for k in range(17):
            q = .60 + k * .17
            if q < s.L - .1: s.o.append(tube_mesh(f"{nm}{k}", [s(q), s(q + .022)], .231, MR))
        s.o.append(tube_mesh(nm + "m", [V((-2.62, 0, zp)), V((-2.54, 0, zp)), V((-2.46, 0, zp))], lambda i: (.36, .33, .27)[i], MR)); s.zp = zp
    def __call__(s, q): q = max(0, min(s.L - 1e-4, q)); i = next(k for k in range(len(s.l) - 1) if s.l[k + 1] > q); return s.p[i].lerp(s.p[i + 1], (q - s.l[i]) / (s.l[i + 1] - s.l[i]))
z = ZD + .68; TD = Tun("tunD", z, ((-3.1, 0, z), (-2.5, 0, z), (-1.9, 0, z), (-1.3, 0, z - .01), (-.86, 0, z - .07), (-.62, 0, z - .24), (-.53, 0, z - .46), (-.52, 0, ZD + .02), (-.52, 0, ZD - .25)))
z = ZG + .74; TG = Tun("tunG", z, ((-3.1, 0, z), (-2.5, 0, z), (-1.9, 0, z), (-1.25, 0, z - .01), (-.80, 0, z - .10), (-.60, 0, z - .32), (-.50, 0, z - .58), (-.44, 0, ZG - .06), (-.40, 0, ZG - .28)))
CL = bpy.data.lights.new("follow", "POINT"); CLO = bpy.data.objects.new("follow", CL); S.collection.objects.link(CLO); CL.shadow_soft_size = .1; CL.use_shadow = False
# ---- Boy Tornilyo: plane of 960x1000 character units, origin at his middle (520, 580 in the cell); 1000 units = 1 object unit
me = bpy.data.meshes.new("boy"); me.from_pydata([(-.52, -.42, 0), (.44, -.42, 0), (.44, .58, 0), (-.52, .58, 0)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(); [setattr(uv.data[i], "uv", c) for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]
BOY = bpy.data.objects.new("boy", me); S.collection.objects.link(BOY); m = bpy.data.materials.new("boy"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N_ = nt.nodes.new; tx, em, tr, mx, ou = N_("ShaderNodeTexImage"), N_("ShaderNodeEmission"), N_("ShaderNodeBsdfTransparent"), N_("ShaderNodeMixShader"), N_("ShaderNodeOutputMaterial"); oi, mu = N_("ShaderNodeObjectInfo"), N_("ShaderNodeVectorMath"); mu.operation = "MULTIPLY"
nt.links.new(tx.outputs["Color"], mu.inputs[0]); nt.links.new(oi.outputs["Color"], mu.inputs[1]); nt.links.new(mu.outputs[0], em.inputs["Color"]); nt.links.new(tx.outputs["Alpha"], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], ou.inputs[0]); em.inputs["Strength"].default_value = .82; m.surface_render_method = "DITHERED"; tx.extension = "CLIP"; me.materials.append(m); BOY.visible_shadow = False
BALL = bpy.data.meshes.new("ball"); import bmesh; bm_ = bmesh.new(); bmesh.ops.create_icosphere(bm_, subdivisions=4, radius=1); bm_.to_mesh(BALL); bm_.free(); BALL.shade_smooth(); BALL.materials.append(O["CD_gas"].data.materials[0]); BL_ = [bpy.data.objects.new(f"ball{i}", BALL) for i in range(5)]; [S.collection.objects.link(o) for o in BL_]
def boy(P_, h, roll=0., sx=1., sy=1., tint=(1, 1, 1)):
    """middle at world P_, h = world height of the 610-unit body"""
    q = CAM.matrix_world.to_quaternion() if 0 else CAM.rotation_euler.to_quaternion(); BOY.rotation_mode = "QUATERNION"; from mathutils import Quaternion as Qn
    BOY.location = P_; BOY.rotation_quaternion = q @ Qn((0, 0, 1), roll); k = h / .61; BOY.scale = (k * sx, k * sy, k); BOY.color = (*tint, 1); BOY.hide_render = False
def scr(u, v, d):
    """world point at screen u, v (0..1 from top left) and distance d in front of the camera"""
    th = 18. / CAM.data.lens; return CAM.location + CAM.rotation_euler.to_quaternion() @ V(((u - .5) * 2 * th * 9 / 16 * d, (.5 - v) * 2 * th * d, -d))
def unscr(P_): th = 18. / CAM.data.lens; q = CAM.rotation_euler.to_quaternion().inverted() @ (P_ - CAM.location); return .5 + q.x / -q.z / (2 * th * 9 / 16), .5 - q.y / -q.z / (2 * th), -q.z
def hs(h, d): return h * 2 * 18. / CAM.data.lens * d

def look(p, tg, lens, roll, kick=0., t=0., truck=0.):
    p, tg = V(p), V(tg); d = (tg - p).length; p = p + V((math.sin(t * 2.1), 0, math.sin(t * 1.7 + 1))) * .010 * d; tg = tg + V((math.sin(t * 71), math.sin(t * 83), math.sin(t * 97))) * .020 * d * kick; q = (tg - p).to_track_quat("-Z", "Y")
    CAM.location = p + q @ V((truck, 0, 0)); CAM.rotation_mode = "XYZ"; CAM.rotation_euler = (q @ Qn((0, 0, 1), R(roll))).to_euler(); CAM.data.lens = lens; O["LightRig"].rotation_euler.z = math.atan2(p.y - tg.y, p.x - tg.x) + pi / 2
def K(t, keys):
    if t <= keys[0][0]: return keys[0][1]
    for (a, x), (b, y) in zip(keys, keys[1:]):
        if t <= b: k = (t - a) / (b - a); k = k * k * (3 - 2 * k); return [p + (q - p) * k for p, q in zip(x, y)]
    return keys[-1][1]
def view(t, keys, kick=0., truck=0.):
    """keys: (t, (target xyz, azimuth, elevation, distance, lens, roll))"""
    c = K(t, keys); a, e = R(c[3]), R(c[4]); tg = V(c[:3]); look(tg + V((math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e))) * c[5], tg, c[6], c[7], kick, t, truck)
def at(t, keys, d, roll=0., sx=1., sy=1., tint=(1, 1, 1), bob=1.):
    """guide pinned to the screen: keys (t, (u, v, height as part of the screen))"""
    u = K(t, keys); boy(scr(u[0] + .006 * bob * math.sin(t * 3.3), u[1] + .008 * bob * math.sin(t * 6), d), hs(u[2], d), R(roll), sx, sy, tint)
def swoop(t, t0, end, side=1, dur=.5):
    """entrance: big and close past the lens, then settles with a small overshoot"""
    x = eo(t, t0, t0 + dur); ov = math.sin(cl((t - t0 - dur * .6) / .4) * pi) * (t > t0 + dur * .6); a = (1.25 if side > 0 else -.3, .84, 1.05); m = (.62 if side > 0 else .40, .60, .60); u = K(x, [(0, a), (.45, m), (1, end)]); return (u[0] - .045 * ov * side, u[1] + .012 * ov, u[2]), 12 * (1 - x) * side - 7 * ov * side
def ride(p, H1=1.16, fall=None, tn=(1, 1, 1), jig=0.):
    """standing on the piston crown of cylinder p, squeezed between crown and head"""
    zc, zh = CROWN[p], S[p + "_zh"] + (.17 if p == "CG" else 0); gap = zh - zc; f = 1 if fall is None else gt.cl(fall / .28); zf = zc + (zh - .85 - zc) * (1 - f * f); h = (fall or 9) - .28; sq = 1 - .30 * math.exp(-max(0, h) / .09) * math.cos(max(0, h) * 26) * (h > 0); lim = max(.15, (gap - .015) / H1 * .985); sy = min(sq, lim); sx = min(1.42, 1 / math.sqrt(max(.05, sy))) if sy < 1 else 1
    boy(O[p].location + V((jig, -.80, max(zf, zc) + (.30 / .61) * H1 * sy)), H1, R(200 * (1 - f)), sx, sy, tn)
def balls(t, b0, zh, life=.62):
    b = t - b0
    if not 0 < b < life: return
    e = 1 - (1 - b / life) ** 3
    for i, o in enumerate(BL_): r_ = RD[i + 3]; k_ = gt.cl(1 - max(0, b - .10) / (life - .12)); o.hide_render = False; o.location = (2.6 * e * (r_[0] - .5), -.5 - 1.9 * e * (.5 + r_[1]), zh - .15 + 1.9 * e * (r_[2] - .5)); o.scale = ((.25 + (1.5 + .7 * r_[3]) * e),) * 3; o.rotation_euler = (3 * r_[1] + b * 2, 3 * r_[2], b * 3); c, a, f = flame(b * 1.1); o.color = (*c, .92 * k_ ** 1.3)
def tunnel(T, t, a, b, cols):
    """fly through the pipe between a and b, guide in front of the lens"""
    k = gt.cl((t - a) / (b - a)); s = .35 + (T.L - .75) * k ** 1.1; [setattr(o, "hide_render", False) for o in T.o[:-1]]; look(T(s), T(s + .55), 26, 40 * math.sin(k * 3.0) - 10, 0, t); CLO.location = CAM.location; CL.energy = 1.4
    for kd, off, col in cols:
        for j in range(45): o = O[f"dot{kd}{j}"]; r_ = RD[j + off]; u = (t * 1.9 + j / 45 + off * .013) % 1; o.hide_render = False; o.location = T(u * T.L) + V((0, (r_[0] - .5) * .34, (r_[1] - .5) * .34)); o.scale = (.012 if kd == "A" else .014,) * 3; o.color = (*col, 1)
    boy(T(max(.75, s + .62)) - V((0, 0, .02)), .25, R(14 * math.sin(t * 17)))
    for o in O["CG" if T is TG else "CD"].children_recursive:
        if o.type == "MESH" and any(x in o.name for x in ("_hd", "_pt", "_jac", "_vaI", "_spI", "_gas")): o.hide_render = True
CMP0 = O["Vio_cmp"].location.copy()
for o in VG: o.visible_shadow = o.visible_shadow and "Ghost" not in o.name and not o.name.startswith("Vio_Gl")
from gt import *; import gt; SH = gt.SHE; which = lambda t: next((s[0] for s in SH if s[1] <= t < s[2]), None)
def puffs(t, at_, k, n=24, size=.62, sp=.55, col=(.80, .82, .86), wind=(.25, 0, 2.6), spread=.7, al=.34, fw=-.5):
    for i in range(30):
        o = O[f"SMK{i}"]; r_ = RD[i + 40]; u = (t * sp + i / n) % 1
        if i >= n or k < .02: o.hide_render = True; continue
        o.hide_render = False; o.location = V(at_) + V(((r_[0] - .5) * spread * (.3 + u) + wind[0] * u + .16 * math.sin(t * 2 + i), fw - .3 * r_[1], (r_[2] - .5) * spread * .3 + wind[2] * u)); o.scale = (size * (.35 + 1.4 * u) * (.75 + .5 * r_[3]),) * 3; o.color = (*col, al * k * min(1, u * 6) * (1 - u) ** 1.2)
def dot(kind, j, p, r, col, a=1): o = O[f"dot{kind}{j}"]; o.hide_render = r < .002; o.location = p; o.scale = (r,) * 3; o.color = (*col, a)
hide = lambda os_, h=True: [setattr(o, "hide_render", h) for o in os_]; NEW = []
SM, RED, GLD, HOTM, DRK = mat("exsteel", (.52, .55, .60), .0, .28, .9), mat("excut", (.62, .03, .02), .10, .5, .0), mat("exgold", (.85, .55, .14), .12, .35, .6), mat("exhot", (1., .30, .04), 2.2, .4, 0), mat("exwall", (.26, .12, .07), .10, .45, .7)
def new(o): o.hide_render = True; NEW.append(o); return o
def half(nm, pts, ro, ri, m=SM, seg=26):
    """back half of a pipe wall with a red cut face; radii may be functions of the point number"""
    vs, fs, mi = [], [], []; n = seg + 1; fo = lambda r_, i: r_(i) if callable(r_) else r_
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized(); u = V((0, 1, 0)); w = d.cross(u)
        for r_ in (fo(ro, i), fo(ri, i)):
            for k in range(n): a = -pi / 2 + pi * k / seg; vs.append(p + (u * math.cos(a) + w * math.sin(a)) * r_)
    q = 2 * n
    for i in range(len(pts) - 1):
        for k in range(seg): a, b = i * q + k, (i + 1) * q + k; fs += [(a, a + 1, b + 1, b), (a + n, b + n, b + n + 1, a + n + 1)]; mi += [0, 0]
        for k in (0, seg): a, b = i * q + k, (i + 1) * q + k; fs.append((a, b, b + n, a + n)); mi.append(1)
    for i in (0, len(pts) - 1):
        for k in range(seg): a = i * q + k; fs.append((a, a + 1, a + n + 1, a + n)); mi.append(1)
    me = bpy.data.meshes.new(nm); me.from_pydata(vs, [], fs); me.materials.append(m); me.materials.append(RED); me.polygons.foreach_set("material_index", mi); me.polygons.foreach_set("use_smooth", [x == 0 for x in mi]); me.update(); o = bpy.data.objects.new(nm, me); S.collection.objects.link(o); return new(o)
def box(nm, x0, x1, y0, y1, z0, z1, m):
    me = bpy.data.meshes.new(nm); me.from_pydata([(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)], [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]); me.materials.append(m); o = bpy.data.objects.new(nm, me); S.collection.objects.link(o); return new(o)
L_ = lambda *q: [V(p) for p in q]; ZA = -.4
# ---------------------------------------------------------------- 1 the exhaust line under the car (tail pipe on the +y side)
CR = bez(L_((-2.42, .50, .20), (-2.25, .50, .20), (-2.1, .50, .22), (-1.65, .46, .22), (-1.45, .34, .20), (-1.0, .16, .17), (-.5, .05, .16), (.1, .03, .16), (.5, .03, .17), (.80, .04, .24), (.95, .05, .42), (1.22, .05, .58)), 10)
def crr(i): x = CR[i].x; return .115 if -2.08 < x < -1.62 else .040 if x > -2.2 else .052
CARX = [new(tube_mesh("carx", CR, crr, SM, 72)), new(tube_mesh("carxh", CR, lambda i: crr(i) + .004, HOTM, 28))]; HOTM.surface_render_method = "BLENDED"; CARX[1].hide_render = True
CARTIP = new(tube_mesh("carxt", L_((-2.46, .50, .20), (-2.42, .50, .20)), lambda i: .056 if i else .058, HOTM, 72))
# ---------------------------------------------------------------- 2 inside the pipe
Q2 = bez(L_((0, 60, 0), (1, 60, 0), (2.2, 60, .15), (3.4, 60, .75), (4.8, 60, 1.0), (6.2, 60, .55), (7.6, 60, -.2), (9.2, 60, -.3), (11, 60, .5), (12.4, 60, 1.9), (13, 60, 3.8)), 14); LQ = [0]; [LQ.append(LQ[-1] + (b - a).length) for a, b in zip(Q2, Q2[1:])]
def T2(q): q = max(0, min(LQ[-1] - 1e-4, q)); i = next(k for k in range(len(LQ) - 1) if LQ[k + 1] > q); return Q2[i].lerp(Q2[i + 1], (q - LQ[i]) / (LQ[i + 1] - LQ[i]))
PIPE = [new(tube_mesh("pipe2", Q2, .26, DRK, 64))] + [new(tube_mesh(f"pipr{k}", [T2(.4 + k * 1.26), T2(.46 + k * 1.26)], .255, HOTM, 64)) for k in range(int((LQ[-1] - .6) / 1.26))]
# ---------------------------------------------------------------- 3 the cut-open exhaust, joined to the big cylinder's exhaust port
PR, PI_ = .50, .43; lin = lambda a, b, z=ZA: L_((a, 0, z), (b, 0, z)); CUT = []
UP = bez(L_((2.42, 0, 2.83), (3.0, 0, 2.83), (3.7, 0, 2.62), (4.25, 0, 2.0), (4.6, 0, 1.1), (5.0, 0, .2), (5.7, 0, -.3), (6.5, 0, ZA), (7.0, 0, ZA)), 10)
CUT += [half("ex_up", UP, lambda i: .40 + .10 * min(1, i / 14), lambda i: .33 + .10 * min(1, i / 14)), half("ex_mid", lin(12.2, 16.0), PR, PI_), half("ex_tail", lin(22.0, 30.0), PR, PI_), half("ex_tip", lin(29.3, 30.1), .60, .50)]
K1 = L_(*[(x, 0, ZA) for x in (7.0, 7.45, 7.7, 11.5, 11.75, 12.2)]); kr = (.50, .92, 1.12, 1.12, .92, .50); CUT.append(half("ex_cat", K1, lambda i: kr[i], lambda i: kr[i] - .08))
for a, b in ((7.75, 8.75), (10.45, 11.45)):
    for j in range(-6, 7):
        z = j * .165; w = math.sqrt(max(0, 1.03 ** 2 - z * z)); CUT.append(box("ex_hc", a, b, .02, w, ZA + z - .016, ZA + z + .016, GLD))
    CUT.append(box("ex_hb", a, b, .30, .34, ZA - .98, ZA + .98, GLD))
K2 = L_(*[(x, 0, ZA) for x in (16.0, 16.02, 16.12, 21.88, 21.98, 22.0)]); mr = (.50, 1.35, 1.50, 1.50, 1.35, .50); CUT.append(half("ex_muf", K2, lambda i: mr[i], lambda i: max(.43, mr[i] - .09)))
def baffle(nm, x, zc, rh=.46, R1=1.42):
    vs, fs = [], []
    for x_ in (x - .045, x + .045):
        for r_, z_ in ((R1, ZA), (rh, zc)):
            for k in range(25): a = -pi / 2 + pi * k / 24; vs.append((x_, r_ * math.cos(a), z_ + r_ * math.sin(a)))
    for k in range(24): fs += [(k, k + 1, 26 + k, 25 + k), (50 + k, 75 + k, 76 + k, 51 + k), (25 + k, 26 + k, 76 + k, 75 + k)]
    n0 = len(fs); fs += [(0, 25, 75, 50), (24, 74, 99, 49)]; me = bpy.data.meshes.new(nm); me.from_pydata(vs, [], fs); me.materials.append(SM); me.materials.append(RED); [setattr(me.polygons[i], "material_index", 1) for i in range(n0, len(fs))]; o = bpy.data.objects.new(nm, me); S.collection.objects.link(o); CUT.append(new(o))
baffle("ex_b1", 18.0, ZA - .72); baffle("ex_b2", 20.0, ZA + .72); CUT += [half("ex_s1", lin(17.45, 18.55, ZA - .72), .50, .45), half("ex_s2", lin(19.45, 20.55, ZA + .72), .50, .45)]
ARC = [V((0, math.cos(-pi / 2 + pi * k / 30), math.sin(-pi / 2 + pi * k / 30))) for k in range(31)]
def arcm(nm): o = tube_mesh(nm, [p + V((0, .02, 0)) for p in ARC], .03, MR, 8); return new(o)
WAV = [arcm(f"wav{k}") for k in range(8)]
RT = bez(L_((32, 0, ZA), (28, 0, ZA), (22.8, 0, ZA), (21.6, 0, ZA + .10), (20.7, 0, ZA + .66), (20, 0, ZA + .72), (19.3, 0, ZA + .55), (18.75, 0, ZA - .45), (18, 0, ZA - .72), (17.3, 0, ZA - .62), (16.5, 0, ZA - .1), (15.6, 0, ZA), (12, 0, ZA), (7.4, 0, ZA), (6.3, 0, ZA + .02)), 10)[:-1] + list(reversed(UP))[8:] + L_((2.1, 0, 2.82), (1.5, 0, 2.80))
def onroute(x): i = next((k for k in range(len(RT) - 1) if RT[k + 1].x <= x), len(RT) - 2); a, b = RT[i], RT[i + 1]; return a.lerp(b, gt.cl((a.x - x) / max(1e-6, a.x - b.x)))
def kx(t, keys):
    """monotone smooth keys"""
    if t <= keys[0][0]: return keys[0][1]
    for i, ((a, x), (b, y)) in enumerate(zip(keys, keys[1:])):
        if t <= b:
            s = lambda j: 0 if j <= 0 or j >= len(keys) - 1 else (keys[j + 1][1] - keys[j - 1][1]) / (keys[j + 1][0] - keys[j - 1][0]) if (keys[j + 1][1] - keys[j][1]) * (keys[j][1] - keys[j - 1][1]) > 0 else 0
            d = b - a; q = (y - x) / d; m0, m1 = [max(3 * q, min(0, z)) if q < 0 else min(3 * q, max(0, z)) for z in (s(i) if i else q, s(i + 1) if i + 2 < len(keys) else q)]; u = (t - a) / d; return x * (2 * u ** 3 - 3 * u * u + 1) + m0 * d * (u ** 3 - 2 * u * u + u) + y * (3 * u * u - 2 * u ** 3) + m1 * d * (u ** 3 - u * u)
    return keys[-1][1]
