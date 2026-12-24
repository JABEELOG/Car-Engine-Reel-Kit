"""python compose.py [--fps 30|60] : overlay in parallel chunks -> build/final.mp4"""
import os, sys, json, subprocess
from concurrent.futures import ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); B = os.path.join(HERE, "build"); FPS = int(sys.argv[sys.argv.index("--fps") + 1]) if "--fps" in sys.argv else 60
NF = json.load(open(os.path.join(B, "timeline.json"), encoding="utf-8"))["frames"] * FPS // 30
def chunk(a):
    import overlay as o
    i, f0, f1 = a; p = os.path.join(B, f"c{i:02d}.mp4")
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", str(FPS), "-i", "-", "-vf", "unsharp=5:5:0.4,eq=saturation=1.05", "-c:v", "libx264", "-crf", "16", "-preset", "fast", "-threads", "2", "-pix_fmt", "yuv420p", p], stdin=subprocess.PIPE)
    for f in range(f0, f1): ff.stdin.write(o.frame(f / FPS, os.path.join(HERE, "frames", f"{f * 60 // FPS:05d}.png")).tobytes())
    ff.stdin.close(); assert ff.wait() == 0; return p
if __name__ == "__main__":
    n = 12; ed = [NF * i // n for i in range(n + 1)]
    with ProcessPoolExecutor(5) as ex: ps = list(ex.map(chunk, [(i, ed[i], ed[i + 1]) for i in range(n)]))
    open(os.path.join(B, "l.txt"), "w").write("".join(f"file '{os.path.basename(p)}'\n" for p in ps)); out = os.path.join(B, f"final{FPS}.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-i", os.path.join(B, "l.txt"), "-i", os.path.join(B, "mix.wav"), "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "-shortest", out], check=True)
    for p in ps: os.remove(p)
    print(out)
