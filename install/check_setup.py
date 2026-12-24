"""python install/check_setup.py : one line per requirement, with the fix"""
import importlib.util, os, shutil, subprocess, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "engine")); import kit
bad = 0
def row(ok, name, detail, fix="", opt=False):
    global bad; bad += not ok and not opt; print(f"[{'OK' if ok else 'OPTIONAL' if opt else 'MISSING':8}] {name}: {detail}" + (f"\n           fix: {fix}" if not ok and fix else ""))
def out(*c):
    try: return subprocess.run(c, capture_output=True, text=True, timeout=90).stdout.strip()
    except Exception: return ""
row(sys.version_info >= (3, 10), "Python", sys.version.split()[0], "winget install Python.Python.3.12")
for m, p in (("PIL", "pillow"), ("numpy", "numpy"), ("faster_whisper", "faster-whisper")): ok = importlib.util.find_spec(m) is not None; row(ok, "Python package " + p, "installed" if ok else "not installed", "python -m pip install " + p)
for x in ("ffmpeg", "ffprobe"): row(bool(shutil.which(x)), x, shutil.which(x) or "not found", "winget install Gyan.FFmpeg, then open a NEW window")
B = kit.blender(); v = (out(B, "-b", "--version").splitlines() or [""])[0] if B else ""; row(bool(B), "Blender", v or "not found", "winget install BlenderFoundation.Blender")
if v: n = v.split()[1]; row([int(x) for x in n.split(".")[:2]] >= [5, 3], "Blender version", n + " (kit made with 5.3)", "update Blender to 5.3 or newer")
row(bool(kit.browser()), "Chrome or Edge", kit.browser() or "not found", "winget install Google.Chrome")
for f, n in (("seguibl.ttf", "Segoe UI Black"), ("ariblk.ttf", "Arial Black"), ("arialbd.ttf", "Arial Bold"), ("segoeuib.ttf", "Segoe UI Bold")): row(os.path.exists(os.path.join(kit.FONTS, f)), "Windows font " + n, f, "Windows 10 or 11 is needed")
row(all(os.path.exists(os.path.join(kit.ENGINE, "scenes", x)) for x in ("engine.blend", "street.blend")), "3D files", "engine/scenes", "download the kit again")
row(bool(kit.env("ELEVENLABS_API_KEY")), "ElevenLabs voice key", "set" if kit.env("ELEVENLABS_API_KEY") else "not set (only needed for new videos)", "copy config/.env.example to config/.env and paste your own key", opt=True)
row(bool(kit.settings()["logo_text"]), "Your name on shirts and parts", kit.settings()["logo_text"] or "plain, no logo", 'python engine/set_brand.py "NAME"', opt=True)
g = out("nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader"); row(bool(g), "NVIDIA graphics card", g or "none found, rendering will be slow", opt=True)
r = kit.ram_gb(); row(r > 7, "RAM", f"{r:.0f} GB, {kit.jobs()} render job(s) at a time", "8 GB or more is needed"); d = shutil.disk_usage(kit.KIT).free / 2 ** 30; row(d > 20, "Free space", f"{d:.0f} GB", "free up space: one video needs about 15 GB until it is delivered")
print("\nRESULT:", "READY" if not bad else f"{bad} required item(s) missing"); sys.exit(1 if bad else 0)
