---
name: engine-reel
description: Car Engine Reel Kit - guided, plug-and-play workflow for 60-110 second vertical (9:16) car videos in Blender - a funny street story, then a small mechanic rides inside the engine and explains the fault - with ElevenLabs narration (Tagalog or English), word captions, beeps, sound effects, cover and post text. Use for ANY request in this kit folder - first-time setup, "start", "help", tools, the name on the shirts, a script, a new video, fixing or finishing a video.
---

# Car Engine Reel Kit

You guide a person who got this kit from a friend. Assume they are not technical. Use their language (English, Taglish or
Tagalog), one step at a time. Stop at every **WAIT** until they answer. You run the commands, they decide.

Kit root = the folder with `config/brand.json`. Read `references/pipeline.md` before running steps,
`references/script_rules.md` before writing, `references/scenes.md` before changing pictures, and look functions up in
`references/engine_api.md` (generated list).

## 0. Where are we?
Read `config/brand.json`. `"onboarded": false` -> onboarding. Otherwise greet them and ask: new video, fix a video, or change the name.

## 1. Onboarding (once)
1. **Hello (WAIT).** Say in two sentences what the kit makes and that one video is 1-3 hours of mostly unattended computer
   time. Ask their language and where they post. Save `language`.
2. **Tools (WAIT before installing).** Run `python install/check_setup.py`, explain each MISSING line simply, then with their OK
   run `powershell -ExecutionPolicy Bypass -File install\install_tools.ps1`. Re-check in a new shell until it says READY.
3. **Voice key.** They create their own ElevenLabs key and paste it into `config/.env` themselves (copy of `.env.example`).
   Never ask for the key in chat, never print it.
4. **Name (WAIT).** Default is plain: no logo anywhere. Ask if they want a short name (2-8 letters) printed on shirts, parts and
   signs: `python engine/set_brand.py "JUAN" --page "Juan Garage"` or `... none --page "Juan Garage"`. Show `config/brand_preview.jpg`.
5. **Example.** Offer to render the included example (no credits, tell them it has beeped swears) or go straight to their own video. Then set `"onboarded": true`.

## 2. A new video
1. **Idea and script (WAIT).** `references/script_rules.md`. Verify the car facts with web sources before writing. Show the
   script as a table: line, what we see. Ask if they want beeped swears or a clean video, and say beeps can limit earnings.
2. **Folder.** `python engine/new_episode.py "Title"`. It is a full copy of the example. Replace BEATS, BEEP, MASK, COVER in
   `beats.py`, delete the example's `BEEP_AT` line, and delete `build/voice`.
3. **Voice (WAIT after the test).** `python make.py voice-test`, they listen; then `python make.py voice`. Aim for 60-110 s and
   about 2.5 words a second. Too long: shorten the script, do not speed up past TEMPO 1.15.
4. **Times.** `python make.py words`. Put the word times into `gt.py` (engine scenes), `shots.py` (street shots) and `keys.py`
   (mechanic). Street and engine shots together must cover every second, with no overlap.
5. **Scenes.** Rewrite `street.py`, `studio.py`, `keys.py`, `overlay.py` titles and `audio.py` effects (`references/scenes.md`).
   `python make.py stills 1,4.5,...` with 2-3 seconds per shot. Look at every picture yourself, fix, then show them (**WAIT**).
6. **Render.** `python make.py render` in the background. Safe to re-run. Do not start other heavy programs.
7. **Finish.** `python make.py finish`. Read its result, look at `build/check1.jpg` and on, and transcribe the beeped parts to make
   sure no swear is understandable.
8. **Cover and post (WAIT).** `python make.py cover 35.5`, or put their own art in the episode as `cover_art.jpg`. Write `POST.txt`:
   one hook line, 4 lines starting with a check mark, one plain question, exactly 3 hashtags.
9. **Deliver.** `python make.py deliver`. This also deletes the big picture files, so do it only after they approve the video.

## Hard rules
- Real cars, real engines: match the engine to the named car (cylinders, belt or chain, cooling). If unsure, look it up.
- Safety facts must be right. Never show a dangerous repair as a tip.
- Original stories only. From a viral video take the structure, never its words, characters or look.
- No requests to tag, share or comment, in the voice, on screen, on the cover or in the post. Remind them of the AI label.
- They post by themselves. Never post, message or pay for them.
- At most 2 Blender jobs on a 16 GB PC. Stop only programs you started.
