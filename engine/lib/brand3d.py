"""Puts the creator's own name (config/brand.json "logo_text") on every shirt, part and sign. Empty text = everything stays plain."""
import bpy, json, os
def _brand(kit): return json.load(open(os.path.join(kit, "config", "brand.json"), encoding="utf-8")).get("logo_text", "").strip()
def text_mesh(tx):
    """3D letters in the standard slot frame: width 1.25, height .54, front face looking along -Y"""
    f = bpy.data.curves.new("brandtx", "FONT"); f.body = tx; f.align_x = "CENTER"; f.align_y = "CENTER"; f.font = bpy.data.fonts.load(r"C:\Windows\Fonts\ariblk.ttf", check_existing=True); f.resolution_u = 3; f.extrude = .02
    o = bpy.data.objects.new("brandtx", f); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
    xs, ys = [v.co.x for v in me.vertices], [v.co.y for v in me.vertices]; w, h = max(xs) - min(xs), max(ys) - min(ys); k = min(1.25 / w, .54 / h); cx, cy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
    for v in me.vertices: x, y, z = v.co; v.co = ((x - cx) * k, -.329 + .02 - z, (y - cy) * k)
    return me
def apply(kit):
    tx = _brand(kit); lp = os.path.join(kit, "config", "brand_logo.png")
    for im in bpy.data.images:
        if im.name.startswith("brand_logo") and tx and os.path.exists(lp):
            new = bpy.data.images.load(lp, check_existing=True); new.alpha_mode = "STRAIGHT"; im.user_remap(new)
    if not tx: return
    src = text_mesh(tx); import bmesh
    for o in bpy.data.objects:
        if "brand_slot" not in o or o.type != "MESH": continue
        a = o["brand_slot"]; b = bmesh.new(); b.from_mesh(o.data); n0 = len(b.verts); f0 = len(b.faces); b.from_mesh(src); b.verts.ensure_lookup_table(); b.faces.ensure_lookup_table()
        for v in b.verts[n0:]: x, y, z = v.co; v.co = [a[4 * r] * x + a[4 * r + 1] * y + a[4 * r + 2] * z + a[4 * r + 3] for r in range(3)]
        for f in b.faces[f0:]: f.material_index = o["brand_mat"]
        b.to_mesh(o.data); b.free()
def badge(name, width):
    """a free copy of one logo slot, centred on 0 and `width` wide; an empty object when there is no logo"""
    o = bpy.data.objects[name]; me = o.data.copy(); w = [o.matrix_world @ v.co for v in me.vertices]
    if w:
        lo, hi = [min(v[i] for v in w) for i in range(3)], [max(v[i] for v in w) for i in range(3)]; k = width / max(h - l for l, h in zip(lo, hi))
        for v, q in zip(me.vertices, w): v.co = [(q[i] - (lo[i] + hi[i]) / 2) * k for i in range(3)]
    b = bpy.data.objects.new("badge", me); bpy.context.scene.collection.objects.link(b); return b
