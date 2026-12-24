"""checks build/final60.mp4: size, length, loudness, black or frozen parts; makes build/check1.jpg ..."""
import json, os, re, subprocess, sys
V = "build/final60.mp4"; run = lambda *a: subprocess.run(a, capture_output=True, text=True, errors="ignore"); T = json.load(open("build/timeline.json", encoding="utf-8")); bad = []
v = json.loads(run("ffprobe", "-v", "error", "-count_packets", "-show_entries", "stream=codec_type,width,height,nb_read_packets", "-of", "json", V).stdout)["streams"]; s = next(x for x in v if x["codec_type"] == "video"); n = int(s["nb_read_packets"])
if (s["width"], s["height"]) != (1080, 1920): bad.append("wrong size")
if abs(n - T["frames"] * 2) > 2: bad.append(f"frames {n}, expected {T['frames'] * 2}")
if len(v) < 2: bad.append("no sound")
I = re.findall(r"I:\s+(-?[\d.]+) LUFS", run("ffmpeg", "-hide_banner", "-nostats", "-i", V, "-vn", "-af", "ebur128", "-f", "null", "-").stderr); lu = float(I[-1]) if I else 0
if not -16 < lu < -12: bad.append(f"loudness {lu}")
e = run("ffmpeg", "-hide_banner", "-nostats", "-i", V, "-an", "-vf", "scale=270:-2,blackdetect=d=.05:pix_th=.08,freezedetect=n=.0005:d=.6", "-f", "null", "-").stderr; bad += re.findall(r"black_start:\S+|freeze_start: \S+", e)
run("ffmpeg", "-loglevel", "error", "-y", "-i", V, "-vf", "fps=1.5,scale=180:-2,tile=16x5", "build/check%d.jpg"); print("pictures", n, "loudness", lu, "->", "ALL GOOD" if not bad else bad); print("look at build/check1.jpg (and check2, check3) before you deliver")
