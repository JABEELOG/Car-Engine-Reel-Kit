"""finds every word listed in BEEP (beats.py) and writes build/beeps.json; WORD_FIX corrects a wrong word time: {("b04", "converter", 1): 29.87}"""
import json; import beats
W = json.load(open("build/words.json", encoding="utf-8")); n_ = lambda w: w.lower().strip("\"'.,!?…:;"); cnt = {}
for w in W:
    k = (w["beat"], n_(w["w"])); cnt[k] = cnt.get(k, 0) + 1; f = getattr(beats, "WORD_FIX", {}).get((*k, cnt[k]))
    if f is not None: w["s"] = f; w["e"] = max(w["e"], f + .12)
for a, b in zip(W, W[1:]):
    if a["beat"] == b["beat"]: a["e"] = min(a["e"], b["s"])
BE = {n_(x) for x in getattr(beats, "BEEP", [])}; out = [[round(w["s"] + .24 * (w["e"] - w["s"]), 2), round(w["s"] + .88 * (w["e"] - w["s"]), 2)] for w in W if n_(w["w"]) in BE]
out = [getattr(beats, "BEEP_AT", {}).get(i, b) for i, b in enumerate(out)]                    # hand-set beeps: BEEP_AT = {0: [.46, .86]}
json.dump(W, open("build/words.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0); json.dump(out, open("build/beeps.json", "w")); print(len(out), "beeps", out, "- LISTEN to build/voice.wav: no swear may be understandable")
