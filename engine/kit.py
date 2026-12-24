"""Shared paths and settings.  python engine/kit.py info  -> shows the settings (never the API key)"""
import glob, json, os, sys
ENGINE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.dirname(ENGINE); CONFIG = os.path.join(KIT, "config"); EPISODES = os.path.join(KIT, "episodes")
FONTS = os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts"); FONT = os.path.join(FONTS, "seguibl.ttf")
DEFAULTS = {"page_name": "", "logo_text": "", "language": "", "voice_id": "iP95p4xoKVk53GoZ742B", "voice_name": "Chris", "output_dir": "", "blender": "", "render_jobs": 0, "onboarded": False}
def settings():
    p = os.path.join(CONFIG, "brand.json"); d = dict(DEFAULTS)
    if os.path.exists(p): d.update(json.load(open(p, encoding="utf-8")))
    return d
def save_settings(d): json.dump(d, open(os.path.join(CONFIG, "brand.json"), "w", encoding="utf-8"), indent=2, ensure_ascii=False)
def output_dir():
    s = settings(); d = s["output_dir"] or os.path.join(os.path.expanduser("~"), "Downloads", (s["page_name"] or "CAR ENGINE REELS").upper()); os.makedirs(d, exist_ok=True); return d
def env(key):
    """read a secret from config/.env; '' when missing. Never print the result."""
    p = os.path.join(CONFIG, ".env")
    if os.path.exists(p):
        for l in open(p, encoding="utf-8-sig"):
            if l.strip().startswith(key + "="): return l.split("=", 1)[1].strip().strip('"')
    return os.environ.get(key, "")
def blender():
    s = settings()["blender"]
    if s and os.path.exists(s): return s
    ver = lambda p: [int(x) if x.isdigit() else 0 for x in os.path.basename(os.path.dirname(p)).split()[-1].split(".")]
    for pat in (r"C:\Program Files\Blender Foundation\Blender *\blender.exe", os.path.expandvars(r"%LOCALAPPDATA%\Programs\Blender Foundation\Blender *\blender.exe")):
        c = sorted(glob.glob(pat), key=ver)
        if c: return c[-1]
    return ""
def browser():
    """Chrome or Edge, used to draw the little mechanic"""
    for p in (r"C:\Program Files\Google\Chrome\Application\chrome.exe", r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe", os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe"), r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe", r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"):
        if os.path.exists(p): return p
    return ""
def ram_gb():
    import ctypes
    class M(ctypes.Structure): _fields_ = [("l", ctypes.c_ulong), ("p", ctypes.c_ulong)] + [(k, ctypes.c_ulonglong) for k in ("tot", "free", "c", "d", "e", "f", "g")]
    m = M(); m.l = ctypes.sizeof(m); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)); return m.tot / 2 ** 30
def jobs():
    """Blender jobs at the same time: 2 on a 16 GB PC, else 1 (or "render_jobs" in config/brand.json)"""
    return settings()["render_jobs"] or (2 if ram_gb() > 14 else 1)
if __name__ == "__main__":
    s = settings(); print(json.dumps({**s, "blender_found": blender(), "browser_found": browser(), "voice_key_set": bool(env("ELEVENLABS_API_KEY")), "jobs": jobs(), "output": output_dir()}, indent=2, ensure_ascii=False))
