import json; from gt import *
exec(open("shots.py").read()); c = sorted({round(a, 2) for _, a, _ in SHOTS + SHE} - {0}); json.dump(dict(cuts=c, f=[]), open("build/anchors.json", "w")); import overlay; assert all(any(abs(w - q) < .02 for q in c) for w in overlay.WHIP); json.dump(overlay.WHIP + [T_0, T_GS], open("build/whip.json", "w")); print(len(c), "cuts", c)
