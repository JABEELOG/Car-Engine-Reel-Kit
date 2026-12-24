"""python engine/new_episode.py "Short title"  -> episodes/NN_slug : a full copy of the worked example, ready to rewrite"""
import os, re, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import kit
name = " ".join(sys.argv[1:]).strip() or "Example"; slug = re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")[:30] or "video"; os.makedirs(kit.EPISODES, exist_ok=True)
n = max([int(m[1]) for d in os.listdir(kit.EPISODES) for m in [re.match(r"(\d+)_", d)] if m], default=0) + 1; dst = os.path.join(kit.EPISODES, f"{n:02d}_{slug}")
shutil.copytree(os.path.join(kit.ENGINE, "episode_template"), dst, ignore=shutil.ignore_patterns("__pycache__", "frames", "fg", "gp", "stills*")); open(os.path.join(dst, "TITLE.txt"), "w", encoding="utf-8").write(f"{n:02d} - {name}\n"); print(dst)
