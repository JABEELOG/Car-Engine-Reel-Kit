# Pipeline: what each step reads and writes

All steps run inside the episode folder as `python make.py <step>`.

| Step | Script | Makes |
|---|---|---|
| voice | `make_voice.py` | `build/voice/*.raw.mp3` |
| | `timeline.py` | `build/timeline.json` (line starts, total length) |
| | `words.py` | `build/words.json` (Whisper times matched to the script) |
| | `beeps.py` | `build/beeps.json` |
| | `voice_mix.py` | `build/voice.wav` (beeped parts cut) |
| poses | `gposes.py` | `build/gp/*.png`, the mechanic at 30 pictures a second, mouth follows the voice |
| render | `studio.py` | `fg/<frame>_<part>.png`, engine scenes, several parts per frame for motion blur |
| | `street.py` | `frames/<frame>.png`, street scenes |
| finish | `avg.py` | blends `fg` into `frames` |
| | `mkanch.py` | `build/anchors.json`, `build/whip.json` (cuts) |
| | `audio.py` | `build/mix.wav` |
| | `compose.py` | `build/final60.mp4` with titles and captions, -14 LUFS |
| | `check.py` | size, length, loudness, black and frozen parts, contact sheets |

## Good to know
- 60 pictures a second. `gt.py` is the one clock: every engine scene time is a `T_...` number there.
- `gt.SHE` = engine scenes (name, start, end). `gt.RG` = the time ranges they cover. `shots.py SHOTS` = street shots.
- `gt.FINE` / `gt.FAST` = where motion is fast and needs 6 or 3 parts per frame. Everything else gets 1.
- After changing `studio.py`, delete the affected `fg/*.png` **and** `frames/*.png`; after `street.py`, the affected `frames/*.png`. Then render again: only missing pictures are made.
- After changing `keys.py`, run `poses`. After changing only titles or sounds, run `finish`.
- `overlay.WHIP` = cuts that get a sideways blur and a whoosh. Every entry must be a real cut.
- Low memory: `"render_jobs": 1` in `config/brand.json`.
- Word times wrong? Look at `python make.py words`, then set `WORD_FIX` in `beats.py` and run `retime`.
