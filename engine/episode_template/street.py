"""the street scenes of this video; one block per shot name in shots.py. blender -b street.blend -P street.py -- --times 1,5"""
import bpy, os, sys
EPDIR = os.path.dirname(os.path.abspath(sys.argv[sys.argv.index("-P") + 1])); KIT = os.path.dirname(os.path.dirname(EPDIR)); KIT = KIT if os.path.exists(os.path.join(KIT, "engine", "kit.py")) else os.path.dirname(KIT); LIB = os.path.join(KIT, "engine", "lib"); sys.path[:0] = [EPDIR, LIB]
import brand3d; brand3d.apply(KIT)
lib = lambda n: exec(compile(open(os.path.join(LIB, n), encoding="utf-8").read(), n, "exec"), globals())
lib("street_base.py")
# worked example: Kuya (Jun, orange cap) sells the catalytic converter of the blue Vios to the junk shop (Kap); Misis (Misis) gets the smoke
N18 = ["Jnk", "Ctr", "Cat", "Tub", "Cel", "Pwr", "Emt", "Prc"] + [f"Bill{i}" for i in range(14)] + [f"Ts{i}" for i in range(8)]
AMB = bpy.data.materials["N18_amber"].node_tree.nodes["Principled BSDF"].inputs
def amber(k): AMB["Emission Strength"].default_value = 1.0 * k; AMB["Emission Color"].default_value = (1, .33, .0, 1); AMB["Base Color"].default_value = (.06, .035, .02, 1)
def off18():
    for n in N18: o = O[n]; o.parent = None; o.matrix_parent_inverse.identity(); o.location = (0, 0, -60); o.rotation_euler = (0, 0, 0); o.scale = (1, 1, 1)
    amber(1)
def shop(cat=True, ctr=True):
    put("Jnk", (0, 1.25, 0)); ctr and put("Ctr", (.25, .72, 0)); cat and put("Cat", (-.08, .66, 1.045))
def hold(n, p, dz=0, rot=(0, 0, 0), s=1, dy=-.10):
    a, b = handp(p, "R"), handp(p, "L"); m = (a + b) / 2; put(n, (m.x, m.y + dy, m.z + dz), rot, s); return m
def fan(p, side="R", n=7, s=1., rz=0, dx=0):
    """fan of bills in one hand"""
    m = handp(p, side)
    for i in range(n): a = -48 + 96 * i / (n - 1); put(f"Bill{i}", (m.x + dx + .15 * s * math.sin(R(a)), m.y - .13 - .004 * i, m.z + .06 + .15 * s * math.cos(R(a))), (0, a + 90, rz), s)
def rain(t, t0, i0=7, x0=0, y0=0, w=1.6):
    r = random.Random(4)
    for i in range(i0, 14): v = max(0, t - t0 - .05 * (i - i0)); a = r.random(); put(f"Bill{i}", (x0 + w * (a - .5) + .12 * math.sin(t * 5 + i), y0 - .25 * r.random(), 2.65 - 1.05 * v), (60 * math.sin(t * 4 + i), 40 * math.cos(t * 5 + i * 2), 30 * i), .95 if v > 0 else .001)
def tears(t, p, k=1):
    bpy.context.view_layer.update(); m = O[p + "_head"].matrix_world
    for i in range(8): v = (t * 1.0 + (i // 2) / 2 + .25 * (i % 2)) % 1; s = 1 if i % 2 else -1; q = m @ Vector((s * (.115 + .035 * v), -.262 + .03 * v * v, .225 - .22 * v)); put(f"Ts{i}", q, (0, 0, 0), (i < 4) * k * min(1, v * 8, (1 - v) * 6) + .001)
STK = (.52, .49, .38)
def stink(t, k, s, at_, up=1.0, dx=-1.0, al=.46, sp=.9): vapor(t, k, s, up, dx=dx, at_=Vector(at_), sp=sp, col=STK, al=al)
WIDE_ = ("baho", "usok")
def shot(t):
    nm, t0, t1 = next(s for s in SHOTS if s[1] <= t < s[2]); t1 = min(t1, TOTAL / FPS); k = cl((t - t0) / (t1 - t0)); u = t - t0; NOW[0] = t; gar = nm.startswith("garahe")
    vis_ = {"UP", *EVC, "Garage" if gar else "Flat"}
    for c in SKYS + ("Bundok", "Zigzag"): bpy.data.collections[c].hide_render = c not in vis_
    for c in EVC: bpy.data.collections[c].hide_render = False
    hidep(*PP); O["Car"].scale = O["Vio"].scale = O["Vi2"].scale = (1, 1, 1); puffs(t, (0, 0, 0), 0); stars(t, []); ice(t); O["HoodL"].data.energy = 0; zz(t); light(); sky(.0); O["Lubak"].location = O["Karatula"].location = O["Book"].location = O["Old"].location = (0, 0, -60); O["JunBelt"].hide_render = True; O["GLamp"].data.energy = O["KLamp"].data.energy = 0; mug(); arcs(t); tsin()
    for i in range(3): O[f"Kahon{i}"].location = (0, 0, -60)
    for n in HID: O[n].location = (0, 0, -60)
    sack(); xray(False); beads(t); parols(t); O["Car"].location = O["Civ"].location = (0, 0, -60); foot(2, 0, 3); eoff(); off14(); off16(); off18(); blinkers(0); [setattr(q_, "hide_render", nm not in WIDE_) for q_ in PRL]; talk = "open" if (t * 7) % 1 < .55 else "smile"; sw = ("x_sweat",); w = math.sin(t * 13); HU = dict(shL=(-158, 30 + 9 * w, 0), shR=(-158, -30 + 9 * w, 0), elL=(-20, 0, 0), elR=(-20, 0, 0)); O["BCap"].scale = (.001,) * 3
    NOSE = dict(shR=(-120, -22, 0), elR=(-112, 0, 0))
    if nm == "benta":                                                                 # hook: the converter slams on the counter, cash comes out
        T0 = .26; q = cl(t / T0) ** 2; b = max(0, ring(t, T0, .10, 26)); shop(cat=False); put("Cat", (-.08, .66, 1.045 + .75 * (1 - q) + .05 * b), (0, 14 * (1 - q), 0)); j = back(t, .44, .72)
        stand("Kap", .74, 1.22, t, -18, shR=(-78 - 24 * j, -6, 0), elR=(-24, 0, 0), shL=(-40, -16, 0), elL=(-40, 0, 0)); face("Kap", t, "happy", "smile"); fan("Kap", "R", 6, .95, dx=.02); O["Bill6"].location.z = -60
        stand("Jun", -.86, .50, t, 46, shL=(-96, 6, 0), shR=(-96, -6, 0), elL=(-20, 0, 0), elR=(-20, 0, 0), spine=(8 * q, 0, 0)); face("Jun", t, "happy", "open" if t > .3 else "smile"); hat(tip=6 * b); stars(t, [(-.35, .3, 1.5), (.9, .3, 1.55), (0, .3, 1.75)], T0 < t < .95); cam((.12, .6, 1.12 + .05 * b), -84 - 9 * k, 7, 5.6 - .7 * k, t, .5 + 2.6 * b)
    elif nm == "junk":                                                                # the whole shop, the Vios parked next to it
        shop(); stand("Kap", .74, 1.22, t, -24, shR=(-92 + 8 * w, -8, 0), elR=(-30, 0, 0), shL=(-20, -40, 0), elL=(-60, 0, -40)); face("Kap", t, "happy", talk); stand("Jun", -.85, .42, t, 42, shL=(-70, 10, 0), elL=(-60, 0, 0), shR=(-116 - 6 * w, -10, 0), elR=(-18, 0, 0)); face("Jun", t, "happy", "smile"); hat(); fan("Jun", "R", 6, .85); ecar("Vi2", -4.05 + .0 * u, .1, t, spin=0); cam((.05 - .15 * k, .9, 1.62), -98 + 13 * k, 4, 14.6 - 3.6 * k, t, .4)
    elif nm == "pera":                                                                # five thousand, cash
        shop(cat=False, ctr=False); q = back(t, 4.20, 4.5); stand("Jun", .02, .30, t, 0, .05 * abs(w), shR=(-128 * q, -26, 0), elR=(-24, 0, 0), shL=(-128 * q, 26, 0), elL=(-24, 0, 0), neck=(0, 8 * math.sin(t * 7), 0)); face("Jun", t, "happy", "open"); hat(); fan("Jun", "R", 7, 1.15); rain(t, 4.95, 7, 0, .2, 2.0); cam((.02, .3, 1.28), -90 + 5 * math.sin(k * 3), 3, 5.4 - .9 * k, t, .5 + 1.2 * max(0, ring(t, 5.12)))
    elif nm == "tubo":                                                                # brags with the straight pipe
        shop(cat=False, ctr=False); f_ = t > 7.28; q = back(t, 7.28, 7.55); stand("Jun", -.42, .28, t, 12, .04 * abs(w) * f_, shR=(-76, -52, 0), elR=(-20, 0, 0), shL=(-88 - 60 * q, 20 + 20 * q, 0), elL=(-30 - 70 * q, 0, 0), neck=(0, 6 * math.sin(t * 7), 10)); face("Jun", t, "smug" if not f_ else "happy", talk); hat()
        p = handp("Jun", "R"); put("Tub", (p.x - .22, p.y - .10, p.z + .16), (0, -76 + 4 * w, 0), .82); stand("Misis", .78, .38, t, -34, **AKIMBO); face("Misis", t, "squint", "flat", "angry" if t > 6.7 else "brow"); cam((.04, .3, 1.14), -94 + 9 * k, 4, 6.8 - .8 * k, t, .5 + 1.4 * max(0, ring(t, 6.66), ring(t, 7.34)))
    elif nm == "ukit":                                                                # his name on it, so nobody steals it
        shop(); z_ = sm(t, 8.5, 11.4); put("Cat", (.25, .30, 1.045)); O["Ctr"].location.y = .46; g_ = cl((t - 9.7) / 1.2); x_ = -.02 + .52 * g_ + .02 * math.sin(t * 9); put("Fgr", (x_, -.02, .905 + .02 * math.sin(t * 8)), (-34, -10, 0), .30); cam((.25, .28, 1.05), -101 + 14 * k, 9, 3.7 - 1.2 * z_, t, .4)
    elif nm == "baho":                                                                # next day: the smell
        x = -.9 + .85 * u; ecar("Vi2", x, 0, t, shake=.006); seat("Vi2", "Jun", t, "squint", "squint", "worry", sw, -46, .30, dx=.16); seat("Vi2", "Misis", t, "open" if t > 13.0 else "flat", "squint", "angry", (), -50, -.28, dx=-.20, **NOSE); hat(); O["Hat"].location.z = .30; stink(t, 1, 1.05, (x - 2.30, -.35, .40), 1.5, -.35, .52); cam((x - .75, 0, 1.12), -98 + 12 * k, 7, 13.2 - 2.0 * k, t, .5)
    elif nm in ("cel", "cel2"):                                                       # check engine light
        a_ = 14.06 if nm == "cel" else 71.40; on = t > a_ and (t < a_ + .12 or t > a_ + .2) and not (t > a_ + .75 and (t * 2.6) % 1 > .72); amber(1 if on else .03); put("Cel", (0, -400, 5)); cam((0, -400, 4.96), -96 + 10 * k, 4, 6.8 - 1.2 * k, t, .4 + 1.6 * max(0, ring(t, a_ + .02)))
    elif nm == "luha":                                                                # Misis in tears
        ecar("Vi2", .9, .95, t, shake=.008, spin=0); stand("Misis", .05, -.55, t, -4, shL=(-128, 30, 0), elL=(-104, 0, 0), shR=(-24, 14, 0), elR=(-30, 0, 0), neck=(6, 5 * math.sin(t * 9), 0)); face("Misis", t, "dots", "frown" if "frown" in FX["Misis"] else "flat", "worry"); stand("Jun", -1.0, .10, t, 40, shR=(-70, -10, 0), elR=(-40, 0, 0)); face("Jun", t, "dots", "o", "worry", sw); hat(); tears(t, "Misis"); stink(t, 1, .62, (-1.35, .55, .40), 1.3, .5, .40); cam((-.02, -.4, 1.18), -92 + 6 * k, 3, 5.0 - 1.2 * k, t, .4)
    elif nm == "usok":                                                                # not the drama: the smoke
        ecar("Vi2", .9, .95, t, shake=.012, spin=0); q = back(t, 18.95, 19.2); stand("Misis", .05, -.55, t, -30 * q, .05 * abs(w) * q, **(dict(shR=(-100 - 6 * w, 10, 0), elR=(-10, 0, 0), shL=(-128, 30, 0), elL=(-104, 0, 0)) if q > .3 else dict(shL=(-128, 30, 0), elL=(-104, 0, 0), shR=(-24, 14, 0), elR=(-30, 0, 0)))); face("Misis", t, "squint", "open", "angry" if q > .3 else "worry"); tears(t, "Misis"); stand("Jun", -1.0, .10, t, 40, **HU); face("Jun", t, "squint", "open", "worry", sw); hat(); run("Kidb", t, 1.1 + 1.3 * u, -1.05, 70, True); face("Kidb", t, "squint", "open", "worry"); stink(t, 1, 1.25 + .35 * k, (-1.45, .35, .5), 2.0, 1.4, .50, .75); cam((-.02 + .1 * k, 0, 1.22), -86 - 8 * k, 5, 5.6 + 4.0 * eo_(t, 17.8, 18.9), t, .5 + 1.2 * max(0, ring(t, 19.0)))
    elif nm == "bili":                                                                # the buyer hugs it
        shop(cat=False, ctr=True); q = back(t, 48.52, 48.8); stand("Kap", .25, .30, t, 0, .05 * abs(w), shL=(-74, 16, 0), shR=(-74, -16, 0), elL=(-62, 0, 34), elR=(-62, 0, -34), neck=(0, 9 * math.sin(t * 6), 0)); O["Ctr"].location = (.25, 1.05, 0); face("Kap", t, "happy" if t < 49.3 else "smug", talk if t < 49.4 else "smirk"); hold("Cat", "Kap", -.14, (6 * w * .4, 0, 0), .86, -.10); stars(t, [(-.42, -.1, 1.55), (.95, -.1, 1.5), (-.30, -.1, .72), (.85, -.1, .80)], 1); rain(t, 48.3, 7, .25, .2, 2.0); cam((.25, .2, 1.12), -82 - 14 * k, 5, 5.9 - 1.0 * k, t, .5 + 1.4 * max(0, ring(t, 49.45)))
    elif gar:                                                                         # never in a closed garage
        GY = 400; [setattr(O[q_], "hide_render", True) for n_ in DYN for q_ in [n_] + [c_.name for c_ in O[n_].children_recursive]]; two = nm == "garahe2"; h_ = (t - 67.0) / 4.4; ecar("Vi2", -.95, GY + .55, t, shake=.005, spin=0); haze(t, .10 + .62 * h_, (.50, .47, .36)); O["GLamp"].data.energy = 200; O["GDoor"].scale.z = .15 + .85 * back(t, 67.5, 67.95) if t < 67.95 else 1; smoke((.56, .53, .42), .06, .40); puffs(t, (-2.7, GY - .1, .5), min(1, .35 + h_), 26, .5, 1.05, (1.9, 0, 1.7))
        if not two:
            q = back(t, 68.68, 68.95); stand("Jun", .55, GY - 1.75, t, 6, .03 * abs(w) * (t > 68.7), shR=(-96 * q, 34 * q, 0), elR=(-58 * q, 0, 0), shL=(-96 * q, -34 * q, 0), elL=(-58 * q, 0, 0), neck=(0, 12 * math.sin(t * 9) * q, 0)); face("Jun", t, "squint" if q > .5 else "dots", "open" if q > .5 and (t * 7) % 1 < .6 else "flat", "angry" if q > .5 else "worry"); hat(); cam((-.35, GY, 1.50), -99 + 12 * k, 5, 13.4 - 1.6 * k, t, .5 + 1.0 * max(0, ring(t, 68.75)))
        else:
            stand("Jun", .30, GY - 1.75, t, 0, .03 * abs(w), shR=(-104, 40, 0), elR=(-62, 0, 0), shL=(-104, -40, 0), elL=(-62, 0, 0), neck=(0, 13 * math.sin(t * 9), 0)); face("Jun", t, "squint", "open" if (t * 7) % 1 < .6 else "flat", "angry", sw); hat(); cam((.22, GY - 1.6, 1.12), -84 - 12 * k, 3, 5.4 - .9 * k, t, .5 + 1.2 * max(0, ring(t, 69.45)))
    elif nm == "apak":                                                                # floors it, nothing happens
        ecar("Vi2", 0, 0, t, shake=.016, spin=t * 9, pitch=-.7 * abs(w)); seat("Vi2", "Jun", t, "open", "squint", "angry", sw, -42, .30, dx=.16, shL=(-78, -4, 0), shR=(-78, 4, 0), elL=(-6, 0, 0), elR=(-6, 0, 0)); hat(); O["Hat"].location.z = .30; seat("Vi2", "Misis", t, "flat", "smug", "brow", (), -78, -.28, dx=-.20); stink(t, 1, .7, (-2.35, -.35, .40), 1.0, -.9, .50, 1.1); cam((.02, 0, 1.08), -100 + 14 * k, 7, 9.8 - 2.6 * k, t, 1.0)
    elif nm in ("lakas", "lakas2"):                                                               # the needle hardly moves
        a0 = -8; b_ = 5.5 * back(t, 80.85, 81.1) - 4.0 * sm(t, 81.5, 82.0); no = 9 * math.sin((t - 82.93) * 15) * math.exp(-max(0, t - 82.93) / .5) * (t > 82.93) + 9 * math.sin((t - 83.72) * 17) * math.exp(-max(0, t - 83.72) / .4) * (t > 83.72); put("Pwr", (0, -400, 5)); O["PwG"].rotation_euler = (0, R(a0), 0); O["PwN"].rotation_euler = (0, R(a0 + b_ + no + .6 * math.sin(t * 40)), 0); cam((0, -400, 4.98), -97 + 12 * k, 4, 6.9 - 1.3 * k, t, .4 + 1.4 * max(0, ring(t, 80.9), ring(t, 83.74)))
    elif nm == "bagsak":                                                              # emission test
        ecar("Vi2", -3.05, .15, t, 180, shake=.006, spin=0); put("Emt", (1.18, .10, 0)); q = back(t, 85.18, 85.42)
        for i in range(6): O[f"EmG{i}"].hide_render = i > (t - 84.75) * 9
        stand("Ana", 1.98, -.05, t, -30, shR=(-20, -46, 0), elR=(-64, 0, 40), shL=(-96 * q, -10, 0), elL=(-14, 0, 0)); O["Ana_shR"].rotation_euler = [R(v) for v in (-20, 46, 0)]; O["Ana_elR"].rotation_euler = [R(v) for v in (-64, 0, 40)]; face("Ana", t, "squint", "open" if q > .5 else "flat", "angry"); stand("Jun", .28, .95, t, 24, shR=(-150, -20, 0), elR=(-70, 0, 0), shL=(-150, 20, 0), elL=(-70, 0, 0)); face("Jun", t, "dots", "o", "worry", sw); hat(tip=8 * q); stink(t, .8, .55, (-.72, -.30, .36), .9, .5, .42); cam((.75, 0, 1.02), -84 - 10 * k, 5, 8.6 - 1.0 * k, t, .5 + 1.4 * max(0, ring(t, 85.22)))
    elif nm == "surplus":                                                             # back at the very same shop
        shop(); q = back(t, 88.62, 88.86); O["Cat"].rotation_euler = (R(178), 0, 0); stand("Kap", .74, 1.22, t, -24, shR=(-88 - 20 * q, -8, 0), elR=(-30 + 16 * q, 0, 0), shL=(-20, -40, 0), elL=(-60, 0, -40), neck=(0, 6 * math.sin(t * 5), 0)); face("Kap", t, "happy", talk); x = -2.3 + 1.45 * sm(t, 86.7, 87.7)
        if t < 87.65: walk("Jun", t, x, .42, 0, 70, 11)
        else: stand("Jun", -.85, .42, t, 42, shR=(-130, -34, 0), elR=(-100, 0, 0), shL=(-10, -10, 0))
        face("Jun", t, "dots", "flat" if t < 88.6 else "smile", "worry"); hat(); ecar("Vi2", -4.05, .1, t, spin=0); cam((.0, .9, 1.55), -84 - 10 * k, 4, 12.6 - 3.4 * k, t, .4)
    elif nm == "kinse":                                                               # price tag drops
        shop(); O["Cat"].rotation_euler = (R(178), 0, 0); q = back(t, 89.50, 89.74); put("Prc", (.10, .28, 3.0 - 1.06 * q), (0, 9 * ring(t, 89.62, .3, 14), 0), 1.12); stand("Kap", .74, 1.22, t, -14); face("Kap", t, "smug", "smirk"); stand("Jun", -.82, .50, t, 44, shR=(-150, -20, 0), elR=(-70, 0, 0), shL=(-150, 20, 0), elL=(-70, 0, 0)); face("Jun", t, "dots", "open", "worry", sw); hat(tip=8 * max(0, ring(t, 89.75))); cam((.02, .6, 1.36), -92 + 6 * k, 5, 6.4 - .8 * k, t, .5 + 1.8 * max(0, ring(t, 89.7)))
    elif nm == "silip":                                                               # he lifts it and looks underneath
        shop(cat=False); O["Ctr"].location = (.55, 1.0, 0); q = eo_(t, 90.72, 91.15); stand("Jun", .0, .25, t, 0, shR=(-70 - 92 * q, -12, 0), elR=(-16, 0, 0), shL=(-70 - 92 * q, 12, 0), elL=(-16, 0, 0), neck=(-20 * q, 5 * math.sin(t * 5), 0)); face("Jun", t, "squint" if t < 91.6 else "dots", "flat" if t < 91.6 else "o", "brow"); hat(tip=-16); hold("Cat", "Jun", .36, (178, 0, 0), .92, -.12); cam((0, .2, 1.36 + .16 * q), -96 + 10 * k, 1 - 3 * q, 5.9 - .8 * k, t, .4)
    elif nm == "ukit2":                                                               # it turns: KUYA
        shop(ctr=False, cat=False); q = back(t, 92.50, 93.10); put("Cat", (.02, .1, 1.62), (178 * (1 - q), 0, 0)); g_ = sm(t, 93.05, 94.0); stars(t, [(-.42, -.25, 1.84), (.45, -.25, 1.42), (.38, -.25, 1.88)], t > 93.1); cam((.02 - .02 * g_, .1, 1.62), -97 + 9 * k, 2, 3.7 - 1.45 * g_, t, .4 + 1.8 * max(0, ring(t, 93.1)))
    elif nm == "akin":                                                                # his face
        shop(ctr=False, cat=False); j = max(0, ring(t, 94.1, .2)); stand("Jun", 0, .25, t, 0, shR=(-66, -10, 0), elR=(-46, 0, 0), shL=(-66, 10, 0), elL=(-46, 0, 0), neck=(4 * j, 3 * w * (t > 95.0), 0)); face("Jun", t, "dots", "open" if t < 94.8 or (t * 7) % 1 < .6 else "o", "worry", sw); hat((0, .16, 1.62 + .26 * max(0, math.sin(min(1, (t - 94.08) / .42) * pi)))) if 94.08 < t < 94.5 else hat(tip=5 * j); hold("Cat", "Jun", -.13, (0, 3 * w * (t > 94.1), 0), .88, -.10); cam((0, .2, 1.16), -90 + 3 * k, 2, 5.6 - 1.5 * eo_(t, 94.02, 95.6), t, .4 + 2.2 * j)
    elif nm == "sabi":                                                                # Misis delivers the line
        shop(ctr=True, cat=False); O["Ctr"].location = (.9, 1.25, 0); q = back(t, 97.2, 97.45); stand("Misis", .62, .18, t, -26, .03 * abs(w) * (t > 98.2), **(AKIMBO if t < 98.25 else dict(shL=(-20, -46, 0), elL=(-64, 0, -40), shR=(-104 - 7 * w, -10, 0), elR=(-24, 0, 0))), neck=(0, 9 * math.sin(t * 6) * q, 0)); face("Misis", t, "smug" if t < 98.2 else "squint", talk if t > 97.1 else "smirk", "angry" if t > 98.2 else "brow"); stand("Jun", -.50, .30, t, 30, shR=(-66, -10, 0), elR=(-46, 0, 0), shL=(-66, 10, 0), elL=(-46, 0, 0), neck=(8, 0, 0)); face("Jun", t, "dots", "flat", "worry", sw); hat(tip=4); hold("Cat", "Jun", -.12, (0, 0, 24), .80, -.08); stand("Kap", 1.35, 1.75, t, -30); face("Kap", t, "happy", "smile"); cam((.08 + .22 * sm(t, 97.0, 98.3), .2, 1.10), -86 - 8 * k, 4, 6.6 - 1.4 * k, t, .5 + 1.0 * max(0, ring(t, 98.3)))
    elif nm == "lang":                                                                # she walks off, he is frozen, the shop owner counts
        shop(ctr=True, cat=False); O["Ctr"].location = (.75, 1.05, 0); go = t > 100.92; x = .62 + 1.75 * max(0, t - 100.92)
        if go: walk("Misis", t, x, -.05, 0, 78, 11); face("Misis", t, "smug", "smirk")
        else: q = back(t, 99.5, 99.75); stand("Misis", .62, .10, t, -40, .04 * abs(w), shR=(-98 - 8 * w, -6, 0), elR=(-8, 0, 0), shL=(-20, -46, 0), elL=(-64, 0, -40)); face("Misis", t, "squint", "open" if (t * 7) % 1 < .6 else "smile", "angry")
        f_ = t > 100.6; stand("Jun", -.42, .22, 0 if f_ else t, 8, shR=(-66, -10, 0), elR=(-46, 0, 0), shL=(-66, 10, 0), elL=(-46, 0, 0), neck=(0, 0, 0)); face("Jun", 1.0, "dots", "o" if t < 100.6 else "flat", "worry", sw); hat(tip=7 * max(0, ring(t, 100.62))); hold("Cat", "Jun", -.13, (0, 0, 6), .84, -.10); stand("Kap", .95, 1.60, t, -20, shR=(-104, -14, 0), elR=(-40, 0, 0), shL=(-60, 10, 0), elL=(-50, 0, 0)); face("Kap", t, "happy", "open" if go else "smile"); fan("Kap", "R", 6, .85); cam((.06 - .30 * sm(t, 101.0, 102.2), .2, 1.14), -92 + 5 * k, 3, 6.3 - 1.5 * sm(t, 100.9, 102.3), t, .5 + 1.4 * max(0, ring(t, 100.62)))
    return nm
DYN = [n for n in ("DyBed", "DyL", "DyR0", "DyR1", "ScB", "ScF", "ScG", "ScG.001", "ScG.002", "ScG.003", "ScP") if n in O]
def eo_(t, a, b): x = cl((t - a) / (b - a)); return 1 - (1 - x) ** 3
def led(on): pass
def anchors():
    bpy.context.view_layer.update(); out = {}
    def pt(n, v): c = w2c(S, O["Cam"], Vector(v)); out[n] = (round(c.x * 1080, 1), round((1 - c.y) * 1920, 1))
    for p in PP:
        if O[p].matrix_world.translation.z > -30: pt(p, O[p + "_head"].matrix_world @ Vector((0, 0, .5)))
    for n in ("Cat", "Prc", "Tub"):
        if O[n].location.z > -30: pt(n, O[n].matrix_world @ Vector((0, 0, 0)))
    return out
lib("street_run.py")
