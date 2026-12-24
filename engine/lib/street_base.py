"""street base: people, cars, sky, garage, props (used by every street.py)"""
import bpy, math, os, sys, json, random, time
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as w2c
HERE = EPDIR; O = bpy.data.objects; S = bpy.context.scene; pi = math.pi; R = math.radians
A = sys.argv[sys.argv.index("--") + 1:]; g = lambda k, d: A[A.index(k) + 1] if k in A else d
FPS = 30; TOTAL = json.load(open(os.path.join(HERE, "build", "timeline.json"), encoding="utf-8"))["frames"]
exec(open(os.path.join(HERE, "shots.py"), encoding="utf-8").read())
PP = ["Jun", "Misis", "Kidb", "Kidg", "Lola", "Kap", "Tom", "Ana", "Boy"]; FX = {p: {k: list(v) for k, v in O[p]["fxmap"].items()} for p in PP}; SL = S["slope"]
cl = lambda x: max(0., min(1., x))
def sm(t, a, b): x = cl((t - a) / (b - a)); return x * x * (3 - 2 * x)
def back(t, a, b): x = cl((t - a) / (b - a)); c = 1.6; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2 if x > 0 else 0
def ring(t, a, d=.18, w=22): return math.exp(-(t - a) / d) * math.sin((t - a) * w) if t > a else 0
JN = ["hip", "spine", "neck", "head", "shL", "shR", "elL", "elR", "hpL", "hpR", "knL", "knR"]
def pose(p, loc, rz=0, parent=None, s=1, **kw):
    o = O[p]; o.parent = parent; o.matrix_parent_inverse.identity(); o.location = loc; o.rotation_euler = (0, 0, R(rz)); o.scale = (s, s, s) if not isinstance(s, tuple) else s
    for i in range(3): q = O[f"{p}_sh{i}"]; q.hide_render = parent is not None or loc[2] < -30; q.location.z = -loc[2]
    for j in JN: O[f"{p}_{j}"].rotation_euler = [R(v) for v in kw.get(j, (0, 0, 0))]
def face(p, t, eyes="dots", mouth="smile", brows="brow", ex=(), dy=0):
    if eyes == "dots" and (t * 30 + 37 * PP.index(p)) % 95 < 4: eyes = "smug"
    for k, v in FX[p].items():
        for i, n in enumerate(v):
            o = O[n]
            if k.startswith("x_"):
                o.hide_render = k not in ex
                if k == "x_sweat": u = (t * .9 + i * .4) % 1; o.location = Vector(o["base"]) + Vector((0, -.004, -.10 * u))
            else: o.hide_render = k not in (eyes, mouth, brows)
    for n in FX[p].get(mouth, ()): O[n].hide_render = False                            # shared meshes (open/tongue)
ARM = lambda f=0, out=8: (dict(shL=(f, -out, 0), shR=(f, out, 0)))
# seat: x, y, facing. Far bench faces the camera, near bench shows its back
SEAT = dict(Jun=(.06, .36, 90), Misis=(.10, -.34, 90), Kap=(-.62, .56, 0), Ana=(-1.08, .56, 0), Lola=(-1.56, .56, 0), Tom=(-2.04, .56, 0), Kidb=(-2.46, .56, 0), Boy=(-.86, -.56, 180), Kidg=(-2.24, -.56, 180))
def sit(p, t, look=0, tilt=0, dz=0, wind=0, **kw):
    x, y, rz = SEAT[p]; hz = O[p]["hipz"]; b = .012 * math.sin(t * 7 + PP.index(p)); z = {"Kidb": .90, "Kidg": .92, "Lola": .84}.get(p, .80)
    d = dict(hpL=(-88, 0, 0), hpR=(-88, 0, 0), knL=(88, 0, 0), knR=(88, 0, 0), shL=(-50, -6, 0), shR=(-50, 6, 0), elL=(-40, 0, 0), elR=(-40, 0, 0), neck=(tilt, 0, look)); d.update(kw); pose(p, (x, y, z - hz + b + dz), rz, O["CarBody"], .94, **d)
def hidep(*ps):
    for p in ps: pose(p, (0, 0, -60))
def car(x, y=0, t=0, slope=0, sink=0, pitch=0, roll=0, spin=None, base=None, shake=0):
    b = base or (0, 0, 0); c = O["Car"]; c.location = (b[0] + x * math.cos(slope), b[1] + y, b[2] + x * math.sin(slope)); c.rotation_euler = (0, -slope, 0)
    q = O["CarBody"]; q.location = (shake * math.sin(t * 57) * .5, 0, -sink + shake * math.sin(t * 71)); q.rotation_euler = (R(roll) + shake * .4 * math.sin(t * 43), R(pitch), 0)
    for n in ("Wheel0L", "Wheel0R", "Wheel1L", "Wheel1R"): O[n].rotation_euler.y = (x if spin is None else spin) / .38
def cam(tg, az, el, dist, t, amp=.4, roll=0, lens=50, fs=0):
    tg = Vector(tg); a, e = R(az), R(el); pos = tg + Vector((math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e))) * dist; h = .010 * dist / 10
    pos += Vector((math.sin(t * 5.1), math.sin(t * 4.3 + 1), math.sin(t * 6.1 + 2))) * h * amp + Vector((math.sin(t * 71), math.sin(t * 83), math.sin(t * 97))) * h * max(0, amp - .6)
    c = O["Cam"]; c.location = pos; c.rotation_euler = ((tg - pos).to_track_quat("-Z", "Y").to_matrix() @ __import__("mathutils").Matrix.Rotation(R(roll), 3, "Z")).to_euler(); c.data.lens = lens
def puffs(t, at, on=1, n=26, sp=.55, size=1, drift=(-.4, 0, 1.2)):
    r = random.Random(5)
    for i in range(26):
        o = O[f"Puff{i}"]; u = (t * sp + i / n) % 1; j = [r.random() - .5 for _ in range(3)]
        if i >= n or not on: o.location = (0, 0, -60); continue
        o.location = Vector(at) + Vector((j[0] * .7 + drift[0] * u, j[1] * .8 + drift[1] * u, drift[2] * u)) ; k = size * (.35 + 1.5 * u) * min(1, (1 - u) * 3) * on; o.scale = (k,) * 3
def stars(t, pts, on=1):
    for i in range(7):
        o = O[f"Star{i}"]
        if i >= len(pts) or not on: o.location = (0, 0, -60); continue
        u = (t * 1.5 + i * .37) % 1; k = math.sin(pi * u) * 1.5; o.location = pts[i]; o.scale = (k,) * 3; o.rotation_euler = (0, u * 1.2, O["Cam"].rotation_euler.z)
def ice(t, on=0):
    r = random.Random(9)
    for i in range(18):
        o = O[f"Ice{i}"]
        if not on: o.parent = None; o.location = (0, 0, -60); continue
        u = (t * 1.1 + i / 18) % 1; o.parent = O["CarBody"]; o.location = (.95 - .5 * u + .15 * math.sin(i), (r.random() - .5) * 1.3, 1.02 + .42 * u + .06 * math.sin(t * 5 + i)); k = 1.3 * math.sin(pi * u) * on; o.scale = (k,) * 3; o.rotation_euler = (t * 2 + i, t + i, 0)
def sack(loc=None, rot=(0, 0, 0), s=1, sq=0):
    o = O["Sako"]
    if loc is None: o.parent = None; o.location = (0, 0, -60); return
    o.parent = O["CarBody"]; o.location = loc; o.rotation_euler = [R(v) for v in rot]; o.scale = (s * (1 + sq), s * (1 + sq), s * (1 - 1.4 * sq))
HILL = (0, 200, 0)
def glow(k):
    b = bpy.data.materials["EGlow"].node_tree.nodes["Principled BSDF"]; b.inputs["Emission Strength"].default_value = 6 * k; O["HoodL"].data.energy = 60 * k
    p = bpy.data.materials["Paint"].node_tree.nodes["Principled BSDF"]
def blinkers(on):
    bpy.data.materials["Amber"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 5 if on else .5; bpy.data.materials["Tail"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = .7
def family(t, m="smile", eyes="dots", brows="brow", ex=(), look=-55, who=("Jun", "Misis", "Kidb", "Lola", "Kidg"), **kw):
    for p in who: sit(p, t, look + 6 * math.sin(t * 2.3 + PP.index(p)), **kw); face(p, t, eyes, m, brows, ex)

def zz(t, at=None, on=1):
    for i in range(4):
        o = O[f"Zz{i}"]
        if at is None: o.location = (0, 0, -60); continue
        u = (t * .55 + i / 4) % 1; k = (.35 + .75 * u) * min(1, (1 - u) * 4) * min(1, u * 8) * on; o.location = Vector(at) + Vector((.75 * u + .10 * math.sin(t * 3 + i * 2), -.2, 1.15 * u)); o.scale = (max(k, .001),) * 3; o.rotation_euler = (R(90), R(-14 + 10 * math.sin(t * 2 + i)), O["Cam"].rotation_euler.z)
def smoke(col, em=.25, al=.36):
    b = bpy.data.materials["Puff"].node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Emission Color"].default_value = (*col, 1); b.inputs["Emission Strength"].default_value = em; b.inputs["Alpha"].default_value = al
def light(on=None, at=None):
    O["Stop"].location = at or (0, 0, -60)
    for i in range(3): bpy.data.materials[f"StM{i}"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 5 if i == on else 0
def lolawalk(t, x, y=-1.75, rz=62):
    """grandma strolls to the right, arms and legs swinging"""
    w = math.sin(t * 9); pose("Lola", (x, y, .04 * abs(math.cos(t * 9))), rz, hpL=(28 * w, 0, 0), hpR=(-28 * w, 0, 0), knL=(18 + 18 * -w, 0, 0), knR=(18 + 18 * w, 0, 0), shL=(-30 * w, -10, 0), shR=(30 * w, 10, 0), elL=(-20, 0, 0), elR=(-20, 0, 0), neck=(0, 4 * w, -20))
def fam(t, bounce=0, m="smile", eyes="dots", brows="brow", ex=(), look=-50, who=("Jun", "Misis", "Kidb", "Kidg", "Lola")): family(t, m, eyes, brows, ex, look, who)
def flat(k):
    """blown front-right tyre: wheel drops, car leans on it"""
    w = O["Wheel1R"]; w.scale = (w.scale.x * (1 + .05 * k), w.scale.y * (1 + .9 * k), w.scale.z * (1 - .20 * k)); w.location.z -= .055 * k; q = O["CarBody"]; q.rotation_euler.x += R(3.2) * k; q.rotation_euler.y += R(2.2) * k; q.location.z -= .05 * k
W_ = S.world.node_tree.nodes; RMP = next(n for n in W_ if n.type == "VALTORGB").color_ramp.elements; SKY0 = [tuple(e.color) for e in RMP]; DAWN = [(1, .62, .30, 1), (.98, .60, .52, 1), (.24, .22, .62, 1)]
def sky(k):
    for e, a_, b_ in zip(RMP, SKY0, DAWN): e.color = [x + (y - x) * k for x, y in zip(a_, b_)]
    s_ = O["Sun"].data; s_.color = (1, .96 - .22 * k, .88 - .42 * k); s_.energy = 3.2 - .5 * k
GY = 400
def mug(at=None, rz=0):
    o = O["Mug"]; o.location = at or (0, 0, -60); o.rotation_euler = (0, 0, R(rz)); o.scale = (1.35,) * 3
def flakes(t, at, n=7, r=.3):                                                       # cold flakes around a point
    for i in range(n): o = O[f"Ice{i}"]; u = (t * .7 + i / n) % 1; a_ = i * 2.4 + t; o.parent = None; o.location = Vector(at) + Vector((r * math.cos(a_), -.12, .10 + .45 * u)); k = .75 * math.sin(pi * u); o.scale = (k,) * 3; o.rotation_euler = (t + i, t * 1.3, 0)
def haze(t, k, col=(.44, .42, .36)):
    smoke(col, .12, .07); r = random.Random(3); fog(k, col)
    for i in range(26):
        o = O[f"Puff{i}"]; a_ = [r.random() for _ in range(4)]; q = cl(k * 1.6 - a_[3] * .6); o.location = (-3.0 + 6.0 * a_[0] + .25 * math.sin(t * .8 + i), GY - .6 + 2.6 * a_[1], .5 + 2.3 * a_[2] + .12 * math.sin(t + i * 2)); o.scale = (max(.001, q * (2.6 + 1.8 * a_[3])),) * 3
def fog(k, col=(.44, .42, .36)):
    for i in range(4): b = bpy.data.materials[f"Fog{i}"].node_tree.nodes["Principled BSDF"]; b.inputs["Alpha"].default_value = .21 * k; b.inputs["Base Color"].default_value = b.inputs["Emission Color"].default_value = (*col, 1)
def idle(t, x=0, k=1): car(x, t=t, shake=.0035 * k)
def tail(t, x=0, n=16, on=1, size=.6): puffs(t, (x - 2.45, 0, .42), on, n, .8, size, (-1.0, 0, .55))
def parols(t):
    for i in range(9): O[f"Parol{i}"].rotation_euler = (0, R(5 * math.sin(t * 2.2 + i * 1.3)), 0)

ALL = ("Misis", "Kap", "Ana", "Lola", "Tom", "Kidb", "Boy", "Kidg"); MOOD = [None]
def load(t, m="smile", eyes="dots", brows="brow", ex=(), who=ALL, sway=1, dz=0, drv=None):
    """everyone aboard; drv = driver face (mouth, eyes, brows, extras)"""
    for p in who:
        sit(p, t, (-35 if p == "Misis" else 9 * math.sin(t * 1.7 + PP.index(p) * 1.3)), 0, dz, neck=(0, 5 * sway * math.sin(t * 3.1 + PP.index(p)), -45 if p == "Misis" else 9 * math.sin(t * 1.7 + PP.index(p) * 1.3)), **(dict(shL=(-165, -4, 0), elL=(-14, 0, 0)) if p in ("Tom", "Ana") else {})); face(p, t, eyes, m, brows, ex if p in ("Lola", "Kap") else ())
    d = drv or (m, eyes, brows, ()); sit("Jun", t, -38 + 4 * math.sin(t * 2.6), shL=(-68, -4, 0), shR=(-68, 4, 0), elL=(-22, 0, 0), elR=(-22, 0, 0)); face("Jun", t, d[1], d[0], d[2], d[3])
SOLID = [n for n in S["solid"] if n in O]; DK = [q.name for q in O if q.name.startswith("DK")]; CHASS = [n for n in SOLID if n.startswith(("JBWing", "JBGrl", "JBSlot", "JBHl", "JBPost", "JBRail", "JBBmp", "JBTail"))]
def xray(on):
    O["Ghost"].hide_render = not on
    for n in SOLID: O[n].hide_render = on
    for n in DK: O[n].hide_render = not on
def beads(t, k=0, sp=.9):
    """power flow: engine -> clutch -> gearbox -> shaft -> rear wheels"""
    P_ = [Vector(v) for v in ((1.75, -.34, .86), (1.05, -.36, .74), (.45, -.30, .72), (-.06, -.16, .66), (-1.62, -.16, .42), (-1.85, -.30, .40), (-1.85, -.72, .38))]; L = [0]
    for a_, b_ in zip(P_, P_[1:]): L.append(L[-1] + (b_ - a_).length)
    for i in range(14):
        o = O[f"Bead{i}"]; u = (t * sp * .32 + i / 14) % 1
        if k < .02: o.parent = None; o.location = (0, 0, -60); continue
        d = u * L[-1]; j = max(q for q in range(6) if L[q] <= d); o.parent = O["CarBody"]; o.location = P_[j].lerp(P_[j + 1], (d - L[j]) / (L[j + 1] - L[j])); o.scale = (k * min(1, u * 9, (1 - u) * 9),) * 3
QY = -260
def foot(i, q, over=.0, side=0):
    """shoe on pedal i pressed q 0..1; over = lifted away"""
    for n in range(3): O[f"Pedal{n}"].rotation_euler = (R(-24) * (q if n == i else 0), 0, 0)
    X = (-1.05, -.15, .85)[i] + side; O["Shoe"].location = (X, QY - .62 + .40 * q - .30 * over, .98 + .55 * over + .10 * (1 - q) - .12 * q); O["Shoe"].rotation_euler = (R(38 - 14 * q), 0, 0)
def hillcam(x, dz, az, el, d, t, amp=.5, dx=0): cam((x * math.cos(SL) + dx, 200, x * math.sin(SL) + dz), az, el, d, t, amp)
def exh(t, k=1, col=(.20, .20, .22), n=22, size=.9, slope=0):
    """black diesel smoke from the tail"""
    p = O["Car"].location; smoke(col, .02, .46); puffs(t, (p.x - 3.0 * math.cos(slope), p.y - .35, p.z + .45 - 3.0 * math.sin(slope)), k, n, 1.1, size, (-1.4, 0, .9))
def clutchsmoke(t, k): smoke((.86, .84, .80), .15, .34); p = O["Car"].location; puffs(t, (p.x + .7, p.y - .7, p.z + .35), k, 22, 1.0, .75, (-.5, -.3, .9))
def walk(p, t, x, y, z, rz=62, sp=9, k=1):
    w = math.sin(t * sp); pose(p, (x, y, z + .04 * abs(math.cos(t * sp))), rz, hpL=(28 * w * k, 0, 0), hpR=(-28 * w * k, 0, 0), knL=(18 - 18 * w, 0, 0), knR=(18 + 18 * w, 0, 0), shL=(-30 * w, -10, 0), shR=(30 * w, 10, 0), elL=(-20, 0, 0), elR=(-20, 0, 0), neck=(0, 4 * w, -30))

from mathutils import Quaternion
DSQ = O["DShaft"].rotation_quaternion.copy(); SKYS = ("Flat", "Hill", "Garage", "Old", "Ped", "Gear", "Civic", "Car", "Kwarto", "Park", "UP")
SMAT = {n: bpy.data.materials[n].node_tree.nodes["Principled BSDF"].inputs for n in ("PipeHot", "Tail")}
def civ(x, y=0, t=0, spin=None, shake=0, z=0, pitch=0, base=0):
    c = O["Civ"]; c.location = (x, y + base, z); c.rotation_euler = (0, 0, 0); q = O["CivBody"]; q.location = (0, 0, shake * math.sin(t * 71)); q.rotation_euler = (0, R(pitch), 0)
    for n in ("CW0L", "CW0R", "CW1L", "CW1R"): O[n].rotation_euler.y = (x if spin is None else spin) / .35
def csit(p, t, x=.34, y=-.36, look=0, **kw):
    hz = O[p]["hipz"]; d = dict(hpL=(-90, 0, 0), hpR=(-90, 0, 0), knL=(100, 0, 0), knR=(100, 0, 0), shL=(-68, -4, 0), shR=(-68, 4, 0), elL=(-22, 0, 0), elR=(-22, 0, 0), neck=(0, 0, look)); d.update(kw); pose(p, (x, y, .585 - hz + .008 * math.sin(t * 7)), 90, O["CivBody"], .94, **d)
def arcs(t, at=None, k=1, n=7, sp=1.5, size=2.6, face_=180, tilt=0, y=-.02):
    """sound waves opening away from the pipe"""
    for i in range(12):
        o = O[f"Arc{i}"]
        if at is None or i >= n or k < .02: o.location = (0, 0, -60); continue
        u = (t * sp + i / n) % 1; o.location = Vector(at) + Vector((0, y - .004 * i, 0)); r_ = size * (.12 + .88 * u) * (.6 + .4 * k); o.scale = (r_,) * 3; o.rotation_euler = (0, R(-face_ - tilt), 0); b = bpy.data.materials[f"ArcM{i}"].node_tree.nodes["Principled BSDF"].inputs; b["Alpha"].default_value = .95 * k * min(1, (1 - u) * 2.2)
def jt(): return O["Car"].matrix_basis @ O["CarBody"].matrix_parent_inverse @ O["CarBody"].matrix_basis @ Vector((-3.51, -.66, .585))
def blast(t, k=1, n=7, size=2.4, smk=1, col=(.24, .24, .27), s2=.7):
    """noise + black smoke from the open pipe"""
    a_ = jt(); arcs(t, tuple(a_), k, n, 1.7, size); smoke(col, .03, .42); puffs(t, tuple(a_ + Vector((-.15, 0, 0))), smk, 18, 1.2, s2, (-1.7, -.05, .75))
EARS = dict(shL=(-150, -26, 0), shR=(-150, 26, 0), elL=(-58, 0, 0), elR=(-58, 0, 0))
def stand(p, x, y, t, rz=0, z=0, **kw):
    d = dict(shL=(-8, -10, 0), shR=(-8, 10, 0), neck=(0, 3 * math.sin(t * 2.4 + PP.index(p)), 0)); d.update(kw); pose(p, (x, y, z), rz, **d)
def drv(t, m="smile", e="happy", b="brow", ex=(), look=-40, **kw): d = dict(shL=(-68, -4, 0), shR=(-68, 4, 0), elL=(-22, 0, 0), elR=(-22, 0, 0)); d.update(kw); sit("Jun", t, look, **d); face("Jun", t, e, m, b, ex)
def tsin(at=None, rot=(0, 0, 0), parent=None, s=1.5):
    o = O["Tsin"]; o.parent = parent; o.matrix_parent_inverse.identity(); o.location = at or (0, 0, -60); o.rotation_euler = [R(v) for v in rot]; o.scale = (s,) * 3
def baby(t, cry=1, x=0):
    """neighbour's room: baby in the crib, mother holding her ears"""
    hz = O["Kidg"]["hipz"]; b = .03 * abs(math.sin(t * 11)) * cry; pose("Kidg", (x, 600.02, .60 - hz * .85 + b), 0, None, .85, hpL=(-84, -16, 0), hpR=(-84, 16, 0), knL=(20, 0, 0), knR=(20, 0, 0), shL=(-140 + 22 * math.sin(t * 14), -26, 0), shR=(-140 - 22 * math.sin(t * 14), 26, 0), neck=(-10 * cry, 0, 7 * math.sin(t * 6)))
    face("Kidg", t, "squint", "open", "worry", ("x_sweat",)); [setattr(O[f"Kidg_sh{i}"], "hide_render", True) for i in range(3)]
W0 = 2 * pi / 1.95
def swing(t):
    A_ = 15 + 37 * sm(t, 33.2, 34.2); a_ = A_ * math.cos(W0 * (t - 33.25)); O["Duyan"].rotation_euler = (R(a_), 0, 0); s = .92; hz = O["Kidb"]["hipz"] * s; f = -a_ * .8
    pose("Kidb", (0, .02, -2.08 - hz + .0), 0, O["Duyan"], s, hpL=(-88, 0, 0), hpR=(-88, 0, 0), knL=(60 + f, 0, 0), knR=(60 + f, 0, 0), shL=(-128, 14, 0), shR=(-128, -14, 0), elL=(-30, 0, 0), elR=(-30, 0, 0)); return a_

HID = ["ThP", "Drm", "Fon", "Gate", "Wal", "Pump", "LWh", "Bomb"] + [f"Drop{i}" for i in range(8)] + [f"Bill{i}" for i in range(14)] + [f"Box{i}" for i in range(6)] + [f"Rope{i}" for i in range(3)] + [f"Pd{i}" for i in range(3)] + [f"Wnd{i}" for i in range(9)]
def put(n, loc, rot=(0, 0, 0), s=1): o = O[n]; o.location = loc; o.rotation_euler = [R(v) for v in rot]; o.scale = (s,) * 3
def hood(k):
    for n in DKE: O[n].hide_render = k < .05
    O["Hood"].rotation_euler = (0, R(-52 * k), 0)
def steam(t, x, k=1, y=.6, s=1.0, n=26): smoke((.93, .95, .98), .30, .40); puffs(t, (x + 1.45, y - .25, 1.15), k, n, .85, s, (.15, -.05, 1.9))
def dcol(i, k): b = bpy.data.materials[f"M_Drop{i}"].node_tree; [setattr(q.inputs[0], "default_value", (*[a + (c - a) * k for a, c in zip((.10, .48, .98), (.98, .42, .06))], 1)) for q in b.nodes if q.type in ("BSDF_PRINCIPLED", "BSDF_DIFFUSE") and not q.inputs[0].is_linked]
DKE = [n for n in DK if O[n].matrix_world.translation.x > .9 or min((O[n].matrix_world @ Vector(c)).x for c in O[n].bound_box) > .7]
UPA = dict(shL=(-150, -26, 0), shR=(-150, 26, 0), elL=(-58, 0, 0), elR=(-58, 0, 0))
BB = (0, 800, 0); LEG = list(S["leg"]); LEG = [tuple(LEG[k:k + 2]) for k in range(0, len(LEG), 2)]; yq = lambda x, z: .62 * z + .045 * x * x + .22 * math.sin(x * 1.3 + z) + .16 * math.sin(x * 2.9 - z * 1.7)
def dcar(x, t, y=-.95, **kw): car(x, y, t=t, slope=-SL, base=BB, **kw)
def dcam(x, dz, az, el, d, t, amp=.5, dx=0): cam((x * math.cos(SL) + dx, 799.2, -x * math.sin(SL) + dz), az, el, d, t, amp)
def zcar(s, t, k=.21):
    """tiny jeep on the switchbacks, s = leg number + fraction"""
    i = min(4, int(s)); f = s - i; (xa, za), (xb, zb) = LEG[i], LEG[i + 1]; x, z = xa + (xb - xa) * f, za + (zb - za) * f; a_ = math.atan2(za - zb, abs(xb - xa)); car(-40, 0); c = O["Car"]; c.location = (x, 1000 + yq(x, z) - .16, z); c.rotation_euler = (0, a_, 0 if xb > xa else pi); c.scale = (k,) * 3
    for n in ("Wheel0L", "Wheel0R", "Wheel1L", "Wheel1R"): O[n].rotation_euler.y = t * 14
    return x, z
PRAY = dict(shL=(-44, 0, -45), shR=(-44, 0, 45), elL=(-98, 0, 0), elR=(-98, 0, 0)); BENCH = ("Kap", "Ana", "Lola", "Tom", "Kidb")
def brakelight(k): SMAT["Tail"]["Emission Strength"].default_value = .7 + 7 * k
def hotwheels(t, k, slope=-SL):
    """smoke off the rear wheels"""
    p = O["Car"].matrix_basis @ Vector((-1.9, -.95, .45)); smoke((.93, .93, .95), .35, .55); puffs(t, tuple(p), k, 24, 1.1, .85, (-1.5, -.25, 1.1))
def xbeads(t, k, sp):
    """red pull runs from the wheels up to the engine; engine braking"""
    beads(t, k, -sp)

# ============================================================ ep 13: Tatay (Kap) in the Vios, Tito (Tom) in the Urvan, Nanay (Misis)
EV = dict(Vio=dict(p=-.24, wr=.315, x=.08, z=.06, s=.76), Vi2=dict(p=-.24, wr=.315, x=.08, z=.06, s=.76), Urv=dict(p=.40, wr=.335, x=.97, z=.27, s=.82)); EVC = ["VioC", "Vi2C", "UrvC", "ACK"]
GLS = [o for o in O if o.name.startswith(("Vio_GlS", "Vi2_GlS"))]
def ecar(p, x=0, y=0, t=0, rz=0, z=0, pitch=0, shake=.0, spin=None):
    c = O[p]; c.location = (x, y, z); c.rotation_euler = (0, 0, R(rz)); q = O[p + "Body"]; q.location = (0, 0, shake * math.sin(t * 71)); q.rotation_euler = (shake * .3 * math.sin(t * 43), R(pitch), 0)
    for n in ("0L", "0R", "1L", "1R"): O[f"{p}W{n}"].rotation_euler.y = (x if spin is None else spin) / EV[p]["wr"]
def eoff():
    for p in EV: O[p].location = (0, 0, -60); O[p].rotation_euler = (0, 0, 0); O[p + "Body"].rotation_euler = (0, 0, 0)
    for n in ("Araw", "Pay"): O[n].parent = None; O[n].matrix_parent_inverse.identity(); O[n].location = (0, 0, -60); O[n].rotation_euler = (0, 0, 0); O[n].scale = (1, 1, 1)
    for o in GLS: o.hide_render = False
def esit(q, p, t, y=.34, look=0, dx=0, **kw):
    v = EV[q]; hz = O[p]["hipz"]; s_ = v["s"]; d = dict(hpL=(-90, 0, 0), hpR=(-90, 0, 0), knL=(100, 0, 0), knR=(100, 0, 0), shL=(-68, -4, 0), shR=(-68, 4, 0), elL=(-22, 0, 0), elR=(-22, 0, 0), neck=(0, 0, look)); d.update(kw); pose(p, (v["x"] + dx, y, .50 + v["z"] - hz * s_ + .006 * math.sin(t * 7)), 90, O[q + "Body"], s_, **d)
def araw(t, at, s=.6): O["Araw"].location = at; O["Araw"].scale = (s * (1 + .03 * math.sin(t * 6)),) * 3; O["ArR"].rotation_euler = (0, t * .7, 0); O["Araw"].rotation_euler = (0, 0, O["Cam"].rotation_euler.z)
def pay(at, a=0, s=1.3): put("Pay", at, (0, a, 0), s)
def init_(t, x, y, z=1.2, k=1): smoke((1, .93, .80), .30, .16); puffs(t, (x, y, z), k, 14, .6, .7, (.1, -.1, 1.1))
def flk(t, q, n=16, k=1):
    """cold flakes blowing from the dash inside the car"""
    r = random.Random(9); v = EV[q]
    for i in range(18):
        o = O[f"Ice{i}"]
        if i >= n or k < .02: o.parent = None; o.location = (0, 0, -60); continue
        u = (t * 1.1 + i / n) % 1; o.parent = O[q + "Body"]; o.matrix_parent_inverse.identity(); o.location = (v["x"] + .75 - .95 * u, (r.random() - .5) * 1.0, .98 + 1.0 * v["z"] + .22 * u + .06 * math.sin(t * 5 + i)); s = .95 * math.sin(pi * u) * k; o.scale = (s,) * 3; o.rotation_euler = (t * 2 + i, t + i, 0)

# ============================================================ ep 14: Tatay (Kap) owns the jeep, Kuya (Jun) fills it wrong, Tito (Tom) owns the Vios
N14 = ["PuU", "PuD", "PuUN", "PuDN", "Fil", "Wil", "Hel", "Susi", "BoU", "BoD", "Plan", "AgosE", "JerC"] + [f"Tal{i}" for i in range(6)]
def off14():
    for n in N14: o = O[n]; o.parent = None; o.matrix_parent_inverse.identity(); o.location = (0, 0, -60); o.rotation_euler = (0, 0, 0); o.scale = (1, 1, 1)
    for n in ("PuUH", "PuDH"): O[n].hide_render = True
    O["Car"].rotation_euler = (0, 0, 0); O["Hood"].rotation_euler = (0, 0, 0)
def sepia(k): pass
def hose(p, at, noz, nrot=(0, 0, 0), hang=False):
    """pump p stands at 'at', nozzle at 'noz' (None = in its holster)"""
    put(p, at); n = O[p + "N"]
    if noz is None: noz = (at[0] + .60, at[1] - .10, 1.24); nrot = (50, 0, 0)
    n.location = noz; n.rotation_euler = [R(v) for v in nrot]; bpy.context.view_layer.update(); tail_ = n.matrix_world @ Vector((0, -.15, -.24)); a = Vector((at[0] + .50, at[1] + .02, 1.72)); m = (a + tail_) / 2; m.z = min(.30, tail_.z - .4) if not hang else .45; m.y = min(a.y, tail_.y) - .10
    h = O[p + "H"]; h.hide_render = False; P_ = h.data.splines[0].bezier_points; P_[0].co, P_[1].co, P_[2].co = a, m, tail_
HOLD = dict(shL=(-74, 8, 0), shR=(-78, -8, 0), elL=(-22, 0, 0), elR=(-18, 0, 0))
def drvp(p, t, m="smile", e="dots", b="brow", ex=(), look=-40, **kw):
    s_ = SEAT[p]; SEAT[p] = SEAT["Jun"]; d = dict(shL=(-68, -4, 0), shR=(-68, 4, 0), elL=(-22, 0, 0), elR=(-22, 0, 0)); d.update(kw); sit(p, t, look, **d); SEAT[p] = s_; face(p, t, e, m, b, ex)
def aboard(t, who=("Lola", "Ana", "Tom", "Kidb"), m="smile", eyes="dots", brows="brow", ex=()):
    for p in who: sit(p, t, 9 * math.sin(t * 1.7 + PP.index(p) * 1.3)); face(p, t, eyes, m, brows, ex)
def inhand(p, side="R", off=(0, 0, -.30)): bpy.context.view_layer.update(); return O[f"{p}_el{side}"].matrix_world @ Vector(off)
def run(p, t, x, y, rz=66, panic=False, **kw):
    w = math.sin(t * 15); d = dict(hpL=(52 * w, 0, 0), hpR=(-52 * w, 0, 0), knL=(34 - 34 * w, 0, 0), knR=(34 + 34 * w, 0, 0), shL=(-50 * w, -12, 0), shR=(50 * w, 12, 0), elL=(-80, 0, 0), elR=(-80, 0, 0), spine=(8, 0, 0), neck=(0, 4 * w, -34))
    if panic: d.update(shL=(-158, 34 + 9 * w, 0), shR=(-158, -34 + 9 * w, 0), elL=(-20, 0, 0), elR=(-20, 0, 0))
    d.update(kw); pose(p, (x, y, .09 * abs(math.cos(t * 15))), rz, **d)
def helmet(p, s=1): bpy.context.view_layer.update(); O["Hel"].parent = O[p + "_head"]; O["Hel"].matrix_parent_inverse.identity(); O["Hel"].location = HELAT; O["Hel"].scale = (HELS * s,) * 3
HELAT, HELS = (0, 0, .34), 1.0
def wil(x, y=0, t=0, shake=0, rz=0):
    c = O["Wil"]; c.location = (x, y, 0); c.rotation_euler = (0, 0, R(rz)); b = O["WilB"]; b.location = (0, 0, shake * math.sin(t * 61)); b.rotation_euler = (shake * .5 * math.sin(t * 43), shake * .4 * math.sin(t * 37), 0)
    for n in ("WW0L", "WW0R", "WW1L", "WW1R"): O[n].rotation_euler.y = x / .37
def wsit(p, t, y=.34, look=-50, **kw): kw = dict(kw); hz = O[p]["hipz"]; d = dict(hpL=(-88, 0, 0), hpR=(-88, 0, 0), knL=(70, 0, 0), knR=(70, 0, 0), shL=(-66, -4, 0), shR=(-66, 4, 0), elL=(-22, 0, 0), elR=(-22, 0, 0), neck=(0, 0, look)); d.update(kw); pose(p, (-.24, y, .90 - hz * .9 + .008 * math.sin(t * 9)), 90, O["WilB"], .90, **d)
JS, VS_ = -1.0, -.86                                                                    # side wall of jeepney / Vios relative to its centre line
NOW = [0]
# ============================================================ ep 16: Kuya (Jun, orange cap) and Tito (Tom, box of puto) in the blue Vios that overheats
N16 = ["Hat", "Puto", "Pail", "Jug", "PCk", "Clk", "TGa", "Btn", "Fgr", "Kar", "Tbl", "Bul", "Bu2", "Kan0", "Kan1", "Stu0", "Stu1"]; TLM = {p: bpy.data.materials["evTl" + p].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"] for p in ("Vio", "Vi2")}
CAP0 = O["BCap"].location.copy(); PU0 = [O[f"Pu{i}"].location.copy() for i in range(6)]
def off16():
    for n in N16: o = O[n]; o.parent = None; o.matrix_parent_inverse.identity(); o.location = (0, 0, -60); o.rotation_euler = (0, 0, 0); o.scale = (1, 1, 1)
    for q in TLM.values(): q.default_value = .25
    O["VHd"].rotation_euler = (0, 0, 0); b = O["BCap"]; b.parent = O["Vi2Body"]; b.location = CAP0; b.rotation_euler = (0, 0, 0); b.scale = (.001,) * 3; O["BtP"].location.y = -.05; led(1)
    for i in range(6): O[f"Pu{i}"].location = PU0[i]; O[f"Pu{i}"].scale = (1, 1, 1)
def seat(car_, p, t, m="smile", e="dots", b="brow", ex=(), look=-58, y=-.26, **kw): esit(car_, p, t, y, look, **kw); face(p, t, e, m, b, ex)
def hat(at_=None, rot=(0, 0, 0), tip=0):
    """Kuya's cap: on his head, or flying at a world point"""
    h = O["Hat"]
    if at_ is None: h.parent = O["Jun_head"]; h.matrix_parent_inverse.identity(); h.location = (0, .01, .33); h.rotation_euler = (R(-6 + tip), 0, 0); h.scale = (1.06,) * 3
    else: h.parent = None; h.location = at_; h.rotation_euler = [R(v) for v in rot]; h.scale = (1.06,) * 3
def lid(k): O["VHd"].rotation_euler = (0, R(-62 * k), 0)
def bay(x=0, z=0, y=0): return O["Vi2"].matrix_basis @ Vector((1.76 + x, -.20 + y, .85 + z))
def vapor(t, k=1, s=.8, up=1.7, n=26, dx=-.25, at_=None, sp=.85, col=(.96, .97, 1.0), al=.42): smoke(col, .62, al); a_ = at_ or bay(-.1); puffs(t, tuple(a_), k, n, sp, s, (dx, -.10, up))
def handp(p, side="R", off=(0, 0, -.30)): return inhand(p, side, off)
def putobox(at_, rz=0, left=6, s=.8):
    put("Puto", at_, (0, 0, rz), s)
    for i in range(6): O[f"Pu{i}"].scale = (1 if i < left else .001,) * 3
def carry(p, t, rz=0, left=6): a, b = handp(p, "R"), handp(p, "L"); m = (a + b) / 2; putobox((m.x, m.y, m.z - .02), rz, left)
CAR2 = dict(shL=(-66, 8, 0), shR=(-66, -8, 0), elL=(-34, 0, 0), elR=(-34, 0, 0))
AKIMBO = dict(shL=(-20, -46, 0), elL=(-64, 0, -40), shR=(-20, 46, 0), elR=(-64, 0, 40))
def splash(t, a, b, k=1, h=.55, s=.55):
    for i in range(8): v = (t * 2.0 + i / 8) % 1; p = Vector(a).lerp(Vector(b), v); put(f"Drop{i}", (p.x + .06 * math.sin(i * 2.4), p.y + .05 * math.cos(i * 3.1), p.z + h * 4 * v * (1 - v)), (0, 0, 0), s * k * min(1, v * 7, (1 - v) * 7) + .001)
def clock(at_, h, m, s=1, rz=0): put("Clk", at_, (0, 0, rz), s); O["ClM"].rotation_euler = (0, 2 * pi * m, 0); O["ClH"].rotation_euler = (0, 2 * pi * h, 0)
PRL = [q_ for i in range(9) for q_ in (O[f"Parol{i}"], *O[f"Parol{i}"].children_recursive)]
