"""ElevenLabs eleven_v4, voice Chris, one request per beat -> build/voice/*.wav + durations.json (calm pace)."""
import json, os, subprocess, sys, urllib.request, urllib.error
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from beats import BEATS
K_ = os.path.dirname(os.path.dirname(HERE)); K_ = K_ if os.path.exists(os.path.join(K_, "engine", "kit.py")) else os.path.dirname(K_); sys.path[:0] = [os.path.join(K_, "engine"), os.path.join(K_, "engine", "lib")]; import kit
KEYS = [(n, kit.env(n)) for n in ("ELEVENLABS_API_KEY", "ELEVENLABS_API_KEY_BACKUP") if kit.env(n)]
if not KEYS: sys.exit("No ElevenLabs key yet: copy config/.env.example to config/.env and paste your key after ELEVENLABS_API_KEY=")
def request(url, body):
    err = "no ElevenLabs key found"
    for name, key in KEYS:
        req = urllib.request.Request(url, data=body, method="POST", headers={"Content-Type": "application/json", "xi-api-key": key})
        try: return urllib.request.urlopen(req, timeout=240).read()
        except urllib.error.HTTPError as e:
            msg = e.read().decode(errors="replace")
            if "concurrent_limit" in msg:                      # the account is busy: wait, then ask once more
                import time; time.sleep(12)
                try: return urllib.request.urlopen(req, timeout=240).read()
                except urllib.error.HTTPError as e2: msg = e2.read().decode(errors="replace")
            err = f"{name}: HTTP {e.code} {msg[:300]}"
            if "quota_exceeded" not in msg: raise RuntimeError(err)
            print(name, "is out of credits, trying the next key", flush=True)
    raise RuntimeError(err)
VOICE_ID = kit.settings()["voice_id"]
if "--test" in sys.argv:
    b = json.dumps({"text": BEATS[0][1], "model_id": "eleven_v4", "voice_settings": {"stability": 0.38, "similarity_boost": 0.8, "style": 0.35, "use_speaker_boost": True}}).encode(); os.makedirs("build", exist_ok=True); open("build/voice-test.mp3", "wb").write(request(f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE_ID}?output_format=mp3_44100_128", b)); print("listen to build/voice-test.mp3"); sys.exit()
out = os.path.join(HERE, "build", "voice"); os.makedirs(out, exist_ok=True)
only = set(sys.argv[1:])
dj = os.path.join(out, "durations.json")
durs = json.load(open(dj)) if os.path.exists(dj) else {}
def one(bt):
    bid, text = bt
    if only and bid not in only:
        return
    body = json.dumps({"text": text, "model_id": "eleven_v4",
                       "voice_settings": {"stability": 0.38, "similarity_boost": 0.8, "style": 0.35, "use_speaker_boost": True}}).encode()
    try: audio = request(f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE_ID}?output_format=mp3_44100_128", body)
    except RuntimeError as e: sys.exit(f"{bid}: {e}")
    raw = os.path.join(out, bid + ".raw.mp3"); open(raw, "wb").write(audio)
    wav = os.path.join(out, bid + ".wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-af",
                    "silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
                    "silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
                    "acompressor=threshold=-18dB:ratio=3:attack=5:release=80",
                    "-ar", "48000", "-ac", "1", wav], check=True)
    d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", wav],
                             capture_output=True, text=True).stdout)
    durs[bid] = d; print(bid, round(d, 2), flush=True)
    json.dump(durs, open(dj, "w"), indent=1)
from concurrent.futures import ThreadPoolExecutor
list(ThreadPoolExecutor(1).map(one, BEATS))
print("total voice", round(sum(durs.values()), 1))
