"""renders the pictures asked for on the command line"""
_p = bpy.data.materials["PipeHot"].node_tree.nodes["Principled BSDF"].inputs; _p["Base Color"].default_value = (.95, .42, .12, 1)
S.render.resolution_x, S.render.resolution_y = 1080, 1920; MINE = {s[0] for s in SHOTS}
def which(t): return next((s[0] for s in SHOTS if s[1] <= t < s[2]), None)
if "--anchors" in A:
    d = {}
    P_ = [int(v) for v in g("--part", "0/1").split("/")]; todo = [f for f in range(TOTAL) if which(f / FPS)]; todo = todo[len(todo) * P_[0] // P_[1]:len(todo) * (P_[0] + 1) // P_[1]]
    for o in S.objects: o.hide_viewport = o.type in ("MESH", "CURVE", "FONT") and not o.children
    for f in todo:
        if 1: nm = shot(f / FPS); d[f] = {"s": nm, **anchors()}
    json.dump(d, open(os.path.join(HERE, "build", f"anch_street{P_[0]}.json"), "w")); print("anchors", len(d)); sys.exit()
r = S.render; r.engine = "BLENDER_EEVEE"; r.resolution_percentage = int(g("--scale", "100")); S.eevee.taa_render_samples = int(g("--spp", "16")); S.eevee.use_raytracing = False; S.eevee.use_shadows = True
r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGB"; r.image_settings.compression = 15; r.use_persistent_data = True; S.view_settings.view_transform = "Standard"; S.view_settings.look = "None"; S.view_settings.exposure = 0
out = os.path.join(HERE, g("--out", "frames")); os.makedirs(out, exist_ok=True)
if "--times" in A: jobs = [(float(x), os.path.join(out, f"{float(x):06.2f}.png")) for x in g("--times", "").split(",")]
else: mul = int(g("--mul", "1")); jobs = [(f / FPS / mul, os.path.join(out, f"{f:05d}.png")) for f in range(TOTAL * mul)]
jobs = [j for j in jobs if which(j[0])]
jobs = [j for j in jobs if j[0] >= float(g("--from", "0"))]
if "--rev" in A: jobs.reverse()
if "--mid" in A: jobs = jobs[len(jobs) // 2:] + jobs[:len(jobs) // 2]
for t, fn in jobs:
    if "--times" not in A and os.path.exists(fn) and os.path.getsize(fn) > 1000: continue
    s = time.time(); shot(t); r.filepath = fn; bpy.ops.render.render(write_still=True); print("DONE", os.path.basename(fn), round(time.time() - s, 2), flush=True)
