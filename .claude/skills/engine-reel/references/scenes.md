# Building the pictures

## Two worlds
- **Street** (`engine/scenes/street.blend` + `street.py`): flat cartoon people, cars, houses, garage, junk shop. `shot(t)` finds the shot name from `shots.py` and has one block per name.
- **Engine studio** (`engine/scenes/engine.blend` + `studio.py`): realistic metal engines on dark blue. `pose(t)` has one block per scene name in `gt.SHE`.

Every picture is a pure function of the time `t` in seconds. Never keep state between frames: frames render in any order.

## Street people and helpers
People: `Jun` (the owner, orange cap), `Misis`, `Kidb`, `Kidg`, `Lola`, `Kap` (older man), `Tom`, `Ana`, `Boy`. Cars: `Vio` (red Vios), `Vi2` (blue Vios), `Urv` (van), a jeepney and an old Civic.
- `stand(person, x, y, t, turn, shR=..., elR=..., neck=...)` stands someone up; arms are (forward, out, twist) in degrees.
- `face(person, t, eyes, mouth, brows, extras)`: eyes `dots happy squint smug`, mouth `smile open flat o frown`, brows `brow angry worry`, extras `("x_sweat",)`.
- `ecar(car, x, y, t, ...)` places a car, `seat(car, person, t, ...)` puts someone in it, `cam(target, angle, height, distance, t)` aims the camera (-90 = from the front of the street).
- `put(object, place, rotation, scale)` places a prop. Hide a prop at (0, 0, -60).

## Studio helpers
- `K(t, keys)` / `view(t, keys)`: camera moves through (time, (x, y, z, angle, height, distance, lens, roll)).
- `swoop(...)`, `boy(...)`: the little mechanic's fast, blurred entrance and position. His acting is in `keys.py`.
- `mat(name, colour, glow, roughness, metal)`, `half(...)` (cut-open pipe), `box`, `solid`, `web` (honeycomb), `mol` (molecules).

## What keeps people watching
- Cut every 1.5-3 seconds. Fast sideways cuts between places, slow push-in inside a shot.
- Faces turned toward the camera, never hidden behind props. The part being named is the biggest thing on screen.
- Titles in the top third, captions at height 1500, nothing important behind them.

## Look before you render
Make stills of the start, middle and end of every shot. Check: right part named, real engine for the car, nothing cut through a face, text readable, hands on the object, no floating props.
