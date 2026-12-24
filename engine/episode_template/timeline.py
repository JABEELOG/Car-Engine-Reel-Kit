"""Re-process raw voice at TEMPO, write build/timeline.json (beat start/dur, frames @30fps)."""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import beats; from beats import BEATS
TEMPO = getattr(beats, "TEMPO", 1.0); FPS = 30
V = os.path.join(HERE, "build", "voice")
LEAD, GAP, TAIL = 0.3, 0.32, 1.4
bts, t = [], LEAD
for bid, text in BEATS:
    wav = os.path.join(V, bid + ".wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(V, bid + ".raw.mp3"), "-af",
                    "silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
                    "silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
                    "silenceremove=stop_periods=-1:stop_duration=0.7:stop_threshold=-40dB:stop_silence=0.4,"
                    f"acompressor=threshold=-18dB:ratio=3:attack=5:release=80,atempo={TEMPO}",
                    "-ar", "48000", "-ac", "1", wav], check=True)
    d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", wav],
                             capture_output=True, text=True).stdout)
    bts.append({"id": bid, "text": text, "vstart": round(t, 3), "vdur": round(d, 3)}); t += d + GAP
total = t - GAP + TAIL
# shot spans: each shot runs from its voice start (first from 0) to next voice start (last to end)
for k, b in enumerate(bts):
    s0 = 0 if k == 0 else b["vstart"] - GAP / 2
    s1 = total if k == len(bts) - 1 else bts[k + 1]["vstart"] - GAP / 2
    b["f0"], b["f1"] = round(s0 * FPS), round(s1 * FPS)
json.dump({"fps": FPS, "total": round(total, 3), "frames": round(total * FPS), "beats": bts},
          open(os.path.join(HERE, "build", "timeline.json"), "w"), indent=1, ensure_ascii=False)
print("total", round(total, 2), "s;", [(b["id"], b["f1"] - b["f0"]) for b in bts])
