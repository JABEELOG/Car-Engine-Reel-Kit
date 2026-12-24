"""renders the pictures asked for on the command line"""
r = S.render; r.engine = "BLENDER_EEVEE"; r.resolution_percentage = int(g("--scale", "100")); S.eevee.use_raytracing = False; S.eevee.use_shadows = True; S.eevee.use_fast_gi = False; r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGB"; r.image_settings.compression = 15; r.use_persistent_data = True
S.view_settings.view_transform = "Khronos PBR Neutral"; S.view_settings.look = "None"; S.view_settings.exposure = .35
for l in bpy.data.lights:
    if l.name.startswith("rim"): l.use_shadow = False
    elif l.name != "follow": l.shadow_filter_radius = 2.0
out = os.path.join(HG, g("--out", "fg")); os.makedirs(out, exist_ok=True); cur = None
if "--times" in A: jobs = [(float(x), f"{float(x):06.2f}.png", 12) for x in g("--times", "").split(",")]
else:
    n, k = int(g("--n", "1")), int(g("--k", "0")); jobs = []
    for f in [f for i, f in enumerate(gt.FR) if (i // 8) % n == k and not (os.path.exists(os.path.join(EPDIR, 'frames', f'{f:05d}.png')) and not os.path.exists(os.path.join(out, f'{f:05d}_0.png')))]:
        m = gt.nsub(f); jobs += [((f + (j + .5) / m * .8) / 60 if m > 1 else f / 60, f"{f:05d}_{j}.png", 4 if m > 4 else 6 if m > 1 else 12) for j in range(m)]
    if "--rev" in A: jobs.reverse()
for t, nm_, spp in jobs:
    fn = os.path.join(out, nm_)
    if "--times" not in A and os.path.exists(fn) and os.path.getsize(fn) > 1000: continue
    if not which(t): t -= .012
    pf = int(t * 30 + 1e-6)
    if pf != cur:
        im = bpy.data.images.load(os.path.join(HG, "build", "gp", f"{pf:04d}.png")); im.alpha_mode = "STRAIGHT"; old = tx.image; tx.image = im; cur = pf
        if old: bpy.data.images.remove(old)
    s = time.time(); S.eevee.taa_render_samples = int(g("--spp", str(spp))); pose(t); r.filepath = fn; bpy.ops.render.render(write_still=True); print("DONE", nm_, round(time.time() - s, 2), flush=True)
