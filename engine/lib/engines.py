"""the engines, corrected and quiet: loads engine_parts.py"""
import os, sys, math, bpy
exec(compile(open(os.path.join(LIB, "engine_parts.py"), encoding="utf-8").read(), "engine_parts", "exec"))
_cyl = cyl; JD_ = [o for o in O if o.name.startswith("JD_") and o.type == "MESH"]
def cyl(p, ph, col=(.03, .25, .95), al=.4, fire=0, loc=(0, 0, 0), hide=()):
    _cyl(p, ph, col, al, fire, loc, hide); q = ph % 720
    if p == "CG": g_ = O["CG_gas2"]; g_.color = (*col, al); g_.hide_render = al < .02
    for n, pk, s in (("I", 95, -1), ("E", 625, 1)):
        lf = -O[f"{p}_v{n}"].location.z
        if p == "CG": O[f"CG_cam{n}"].rotation_euler.y = R(((q - pk + 360) % 720 - 360) / 2)
        else: O[f"CD_rk{n}"].rotation_euler.y = -s * lf / .43; O[f"CD_pr{n}"].location.z = lf
def jeng(th):
    """the whole jeepney diesel"""
    engine("F", th, XS4, OFF4, 0, "full"); acc(th, only=("tcover", "pul_crank", "pul_pump", "pul_alt", "belt", "mark", "alt"), hoses=False); turbo(0, 0)
    for o in O:
        if o.name.startswith(("F_inj", "F_oil", "K_", "F_rail", "F_full_intake", "F_full_exhaust", "F_full_pipes")): o.hide_render = True
    for o in JD_: o.hide_render = False
    O["JD_fanE"].rotation_euler.x = -R(th) * .9; O["podium"].hide_render = O["podium_glow"].hide_render = False
import bmesh as _bm                                                                   # round dots, calmer cast-metal grain
for _d in {o.data for o in O if o.name.startswith(("dotA", "dotE")) and o.type == "MESH"}:
    _r = max(abs(v.co.x) for v in _d.vertices); _m = _d.materials[0]; _b = _bm.new(); _bm.ops.create_icosphere(_b, subdivisions=4, radius=_r); _b.to_mesh(_d); _b.free(); _d.shade_smooth()
    if not _d.materials: _d.materials.append(_m)
for _m in bpy.data.materials:
    if _m.use_nodes:
        for _n in _m.node_tree.nodes:
            if _n.type == "BUMP": _n.inputs["Strength"].default_value *= .35
