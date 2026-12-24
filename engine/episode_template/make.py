"""Runs one step for one video, from the episode folder:   python make.py <step>
 voice-test   first line only -> build/voice-test.mp3 (uses a few ElevenLabs credits)
 voice        every line, then timing, word times, beeps     (uses credits)
 retime       timing, word times and beeps again, no new voice (after changing TEMPO, BEEP or WORD_FIX in beats.py)
 words        prints the second at which every word is spoken (use these times in gt.py, shots.py, keys.py)
 poses        draws the little mechanic's poses (after changing keys.py)
 stills 3,12.5,40   test pictures of those seconds, with titles -> build/stills.jpg
 render       the whole video; safe to stop and run again, finished pictures are skipped
 status       how much is left
 finish       blends, adds titles + sound -> build/final60.mp4, then checks it
 cover [sec]  build/cover.jpg from cover_art.jpg/png if it is there, else from that second of the video
 deliver      copies mp4 + cover + POST.txt to your output folder and deletes the big picture files"""
import os, shutil, subprocess, sys, time, json
EP = os.path.dirname(os.path.abspath(__file__)); K = os.path.dirname(os.path.dirname(EP)); K = K if os.path.exists(os.path.join(K, "engine", "kit.py")) else os.path.dirname(K); sys.path[:0] = [EP, os.path.join(K, "engine")]; os.chdir(EP); import kit
ENV = dict(os.environ, PYTHONUTF8="1", PYTHONDONTWRITEBYTECODE="1"); os.makedirs("build", exist_ok=True)
def py(*a): r = subprocess.run([sys.executable, *a], env=ENV); r.returncode and sys.exit(f"{a[0]} failed")
def bl(which, *a, log=None):
    B = kit.blender() or sys.exit("Blender not found: run install\\install_tools.ps1"); c = [B, "-b", os.path.join(kit.ENGINE, "scenes", which + ".blend"), "-P", os.path.join(EP, {"engine": "studio.py", "street": "street.py"}[which]), "--", *a]
    return subprocess.Popen(c, stdout=open(log, "w"), stderr=subprocess.STDOUT, cwd=EP)
def left():
    import gt; F = set(gt.FR); ok = lambda p: os.path.exists(p) and os.path.getsize(p) > 1000
    return sum(not ok(f"fg/{f:05d}_{j}.png") for f in gt.FR for j in range(gt.nsub(f)) if not ok(f"frames/{f:05d}.png")), sum(not ok(f"frames/{f:05d}.png") for f in range(gt.NF) if f not in F)
def timing(): py("timeline.py"); py("words.py"); py("beeps.py"); py("voice_mix.py")
step = sys.argv[1] if len(sys.argv) > 1 else "help"; rest = sys.argv[2:]
if step == "voice-test": py("make_voice.py", "--test")
elif step == "voice": py("make_voice.py"); timing()
elif step == "retime": timing()
elif step == "words": print("\n".join(f"{w['s']:7.2f}  {w['beat']}  {w['w']}" for w in json.load(open("build/words.json", encoding="utf-8"))))
elif step == "poses": shutil.rmtree("build/gp", ignore_errors=True); py("gposes.py")
elif step == "stills":
    import gt; ts = [float(x) for x in ",".join(rest).split(",") if x]; shutil.rmtree("build/st", ignore_errors=True); st = lambda t: any(a <= t < b for a, b in gt.RG); A = [t for t in ts if st(t)]; S = [t for t in ts if not st(t)]; ps = []
    if A: py("gposes.py", ",".join(map(str, A)))
    for w, L in (("engine", A), ("street", S)):
        if L: ps.append((w, bl(w, "--times", ",".join(map(str, L)), "--scale", "40", "--out", os.path.join("build", "st"), log=f"build/st_{w}.log")))
        if kit.jobs() < 2 and ps: ps[-1][1].wait()
    [p.wait() for _, p in ps]
    for w, _ in ps:
        t = open(f"build/st_{w}.log", errors="ignore").read()
        if "Traceback" in t or "DONE" not in t: print(t[-2500:]); sys.exit(f"{w} stills failed")
    py("mkanch.py"); py("sheet.py", "build/st", "build/stills.jpg")
elif step == "render":
    import gt
    if not os.path.isdir("build/gp") or len(os.listdir("build/gp")) < 5 or any(not os.path.exists(f"build/gp/{int(f / 2):04d}.png") for f in gt.FR): py("gposes.py")
    n = kit.jobs(); t0 = time.time(); print("left (engine pictures, street pictures):", left(), "with", n, "job(s)", flush=True)
    for tries in range(4):
        if left()[0]: ps = [bl("engine", "--n", str(n), "--k", str(k), log=f"build/r_engine{k}.log") for k in range(n)]; [p.wait() for p in ps]
        if left()[1]: ps = [bl("street", "--mul", "2", *(["--rev"] if k else []), log=f"build/r_street{k}.log") for k in range(n)]; [p.wait() for p in ps]
        if not sum(left()): break
        print("some pictures are missing, trying again", left(), flush=True)
    print("LEFT", left(), "minutes", round((time.time() - t0) / 60, 1)); sys.exit(1 if sum(left()) else 0)
elif step == "status": a = left(); print("left: engine pictures", a[0], "| street pictures", a[1])
elif step == "finish":
    if sum(left()): sys.exit(f"render is not finished: {left()}")
    py("avg.py"); py("mkanch.py"); py("audio.py"); py("compose.py"); py("check.py")
elif step == "cover": py("cover.py", *rest)
elif step == "deliver":
    name = open("TITLE.txt", encoding="utf-8").read().strip(); t = name.split(" - ", 1)[-1]; d = os.path.join(kit.output_dir(), name); v = "build/final60.mp4"
    for p in (v, "build/cover.jpg", "POST.txt"): os.path.exists(p) or sys.exit(p + " is missing")
    os.makedirs(d, exist_ok=True); shutil.copy2(v, os.path.join(d, t + ".mp4")); shutil.copy2("build/cover.jpg", os.path.join(d, t + "-cover.jpg")); shutil.copy2("POST.txt", os.path.join(d, t + "-POST.txt"))
    if os.path.getsize(os.path.join(d, t + ".mp4")) == os.path.getsize(v): [shutil.rmtree(x, ignore_errors=True) for x in ("frames", "fg", "build/gp", "build/st")]
    print("delivered ->", d)
else: print(__doc__)
