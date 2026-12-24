# Car Engine Reel Kit

Make 60-110 second vertical car videos (Facebook Reels, TikTok, YouTube Shorts) on your own Windows PC: a funny street story, then a ride **inside the engine** with a small mechanic who explains what is wrong. Tagalog or English narrator, captions, beeps, sound effects, cover and post text included.

You do not need to know Blender or coding. You talk to **Claude**, and Claude runs the kit.

![What it looks like](docs/sample.jpg)

## What you need

| Item | Notes |
|---|---|
| Windows 10 or 11 | 16 GB RAM recommended. 8 GB works but is slower. |
| About 25 GB free space | One video uses about 15 GB while it renders. It is freed after delivery. |
| NVIDIA graphics card | Recommended. Without one, rendering takes much longer. |
| [Claude desktop app](https://claude.ai/download) | You need a plan that includes Claude Code. |
| [ElevenLabs](https://elevenlabs.io) account | For the narrator voice. Use your own account and key. |

Python, Git, FFmpeg, Blender and Chrome are free. The kit installs them for you.

## Step 1: Download the kit

1. On this page, click the green **Code** button, then **Download ZIP**.
2. Right-click the ZIP and choose **Extract All**.
3. Move the folder somewhere simple, for example `Documents\Car-Engine-Reel-Kit`.

Got a ZIP from a friend instead? Start from number 2.

## Step 2: Open it in Claude

1. Open the Claude app and click the **Code** tab.
2. Choose the `Car-Engine-Reel-Kit` folder as the project folder.
3. Type **start**.

Claude reads the kit and guides you through the next steps, one at a time.

## Step 3: Install the free tools

Claude checks your PC and shows what is missing. Say yes and it installs everything. To do it yourself, open PowerShell in the kit folder and run:

```powershell
powershell -ExecutionPolicy Bypass -File install\install_tools.ps1
```

Close PowerShell, open it again, then check:

```powershell
python install\check_setup.py
```

You are done when it says `RESULT: READY`. The voice key can still say OPTIONAL. You need it for your own videos, and that is the next step.

## Step 4: Add your voice key

1. Sign in at [elevenlabs.io](https://elevenlabs.io), open your profile, then **API keys**, and create a key.
2. In the `config` folder, copy the file `.env.example` and name the copy `.env`.
3. Open `.env` with Notepad, paste the key after `ELEVENLABS_API_KEY=`, and save.

Never paste the key in a chat and never share the `.env` file.

## Step 5: Put your own name on it (optional)

Shirts, engine parts and signs start **plain, with no logo**. To print your own short name on all of them:

```powershell
python engine\set_brand.py "JUAN" --page "Juan Garage"
```

Two to eight letters look best. Open `config\brand_preview.jpg` to see it. To go back to plain, use `none` as the name.

## Step 6: See the example video first

The kit comes with one complete video: Kuya sells the catalytic converter of his Vios. Its narration is included, so this costs no voice credits. The example has beeped swear words.

```powershell
python engine\new_episode.py "My example"
cd episodes\01_my_example
python make.py render
python make.py finish
```

`render` takes about 2 hours on an RTX 2050 laptop. Without a graphics card it can take much longer. You can stop it and run it again. Finished pictures are kept. The video is `build\final60.mp4`.

## Step 7: Make your own video

Tell Claude: **new video**, plus your idea. For example: *new video, why a car engine shakes when a spark plug is dead, use the Vios.*

| Order | What happens | What you do |
|---|---|---|
| 1 | Claude writes a hook, a story and the engine explanation | Approve or change the script |
| 2 | It records one test line | Listen, then say OK |
| 3 | It records the full voice and finds when every word is spoken | Nothing |
| 4 | It builds the scenes and shows test pictures | Point out anything wrong |
| 5 | It renders, adds captions, beeps and sound, then checks the video | Wait |
| 6 | It makes the cover and post text | Approve |
| 7 | It saves everything in its own folder in `Downloads` | Post it yourself |

## All the commands

Run these inside the video's folder, for example `episodes\02_dead_spark_plug`.

| Command | What it does |
|---|---|
| `python make.py voice-test` | Records only the first line |
| `python make.py voice` | Records every line, then timing, captions and beeps |
| `python make.py retime` | Redoes timing and beeps without paying for a new voice |
| `python make.py words` | Shows the second each word is spoken |
| `python make.py stills 3,12.5,40` | Makes test pictures of those seconds |
| `python make.py render` | Renders the video. Safe to stop and continue. |
| `python make.py status` | Shows how much is left |
| `python make.py finish` | Adds titles and sound, then checks the video |
| `python make.py cover` | Makes the cover |
| `python make.py deliver` | Saves the video, cover and post text, then frees the space |

## The skills inside

They are in `.claude\skills`. Claude loads them by itself when you open the kit folder.

| Skill | What it is for |
|---|---|
| `engine-reel` | The main workflow: setup, script, voice, scenes, render, cover, delivery |
| `blender-core` | How Claude controls Blender safely |
| `blender-animation` | Movement and timing |
| `blender-asset-qa` | Checks 3D parts for faults |
| `blender-lighting-lookdev` | Lights and camera look |
| `blender-pbr-materials` | Metal, glass, rubber and paint |
| `blender-pipeline-automation` | Running many Blender jobs |
| `blender-rendering` | Render quality and speed |
| `blender-scene-setup` | Keeping 3D files tidy |
| `blender-stylized-npr` | Cartoon look for the street scenes |
| `blender-video-editing` | Video editing and tracking |

To use them in other projects too, copy the skill folders into `C:\Users\<your name>\.claude\skills`.

## If something goes wrong

| Problem | Fix |
|---|---|
| `python` is not recognized | Install the tools, then open a **new** PowerShell window |
| Render is very slow or the PC freezes | Close other apps, and set `"render_jobs": 1` in `config\brand.json` |
| Render stopped | Run `python make.py render` again. It continues. |
| "a beeped word is missing in MASK" | Add how that word should look in the captions to `MASK` in `beats.py` |
| A swear word can still be understood | Set the exact seconds in `BEEP_AT` in `beats.py`, then run `python make.py retime` |
| "is out of credits" | Your ElevenLabs credits are used up. Add a second key as `ELEVENLABS_API_KEY_BACKUP` or wait for the reset. |
| Anything else | Copy the error to Claude and say **fix this** |

## Before you post

- Beeped swear words can still limit reach and earnings. For a clean video, write the script without them and set `BEEP = []`.
- Do not ask people to tag, share or comment. Facebook can reduce the reach of those posts.
- Turn on the AI label when the platform asks for it.
- Make your own stories. Learn from viral videos, but do not copy their words or characters.

Credits and licenses: [LICENSES.md](LICENSES.md)
