# How to author a library set (read fully before writing one)

A library set is one Python module `code/engine/sets/<id>.py`, loaded by `sets.load("<id>", time="day|golden|night")`.
Study these first: `code/engine/sets/marina.py`, `code/engine/sets/gas_station.py`, `code/engine/sets/beach_boulevard.py` (library
sets, the pattern to follow), `code/engine/sets/liquor_interior.py` (an interior at the density we want), `code/engine/setkit.py`,
`code/engine/kit.py`, `code/engine/props.py` (`props.cc0(<id>, loc, coll=C)`: the Poly Haven CC0 models in `assets/cc0/models/`).

## The module contract
```python
SUN = {"day": (x, y, z), "golden": (x, y, z)}   # direction TOWARD the sun; light the main spots from the front-left of the
                                                  # wide camera (the cameras look roughly toward +Y; sun with -x, -y works)
MAIN = "<spot id>"                               # the spot the checker stands a character on
SPOTS = {"<id>": dict(loc=(x, y, z_floor), yaw=..., kind="stand" | "sit" | "walk_in" | "walk_out", [to=(x, y, z)])}
CAMS = {"wide": (pos, target, lens), "medium": (...), "close": (...)}      # vertical 9:16 frames
def build(sc, time="day"): ...                   # geometry + practicals into geo.collection("Set"); return {}
```
- 6-10 spots: where characters stand, sit, lean, walk in and out. z = the floor height under the feet.
- A figure stands ~1.3 m tall; its head centre is ~1.15 m above its feet.
- `sets.load` applies the sky/sun/light rig for the time (`code/engine/tod.py`); do not call tod yourself.
- Night: practical lights only at night (or dim at golden) with `setkit.lamp_glow(loc, time, name)` /
  `setkit.point_light(...)`, emissive signs/panels brighter at night. Interiors: always light them with emissive panels +
  `setkit.point_light` fills so they read at day too (windows/doors show the time of day outside).

## The quality bar (an independent critic will judge against this)
- Reads instantly as what it is, from the wide. **15-40 props in every framing.** No empty planes: floors, walls and
  ceilings carry detail (tiles, baseboards, posters with our own words, plants, clutter, wear).
- The show's world: sunny pastel seaside crime-comedy city; painted-real materials (`mats.painted`, `mats.pbr` with
  the CC0 textures listed in `assets/cc0/textures/`), not flat colours everywhere.
- **Signs: only made-up words.** No real brands, logos, chain liveries (no 3-colour stripe on white), real car models
  (use `kit.car`), real agencies/insignia/badges, real landmarks. Never the name of any real game, place or brand.
- **Cameras (9:16):** wide = establishes the place, at most ~30 % empty ground (dress the foreground, lower the camera,
  tilt up); medium = knees-up on the main spot (the checker's head_frac 0.11-0.15); close = chest-up with the face ABOVE
  the caption band (head_frac 0.25-0.30, no "head under the caption band" issue). The main subject must be lit and not
  hidden; nothing at the lens.
- Golden and night must look intentionally different (long warm light; night practicals glowing), not just a sky swap.

## Workflow (all commands from the project root, Git Bash)
```
./tools/blender/blender.exe -b --factory-startup --python-exit-code 1 -P code/engine/set_check.py -- <id> day golden night
.venv/Scripts/python -I code/tools/lib_compose.py sets <id>:day <id>:golden <id>:night
```
`set_check` prints `SETCHECK <id> <time> {...}` (issues per camera, render seconds at 50 %, head_frac) and writes
`library/_gen/sets/<id>/<time>_{wide,medium,close}.png`; `lib_compose` writes `library/sheets/set_<id>_<time>.jpg`.
LOOK at every sheet yourself (Read the jpg) and iterate until it meets the bar. Then delete the intermediate PNGs:
`rm -f library/_gen/sets/<id>/*.png`.

## Rules for helpers
- Write ONLY `code/engine/sets/<id>.py` for your ids (and their files under `library/_gen/sets/<id>/` and
  `library/sheets/set_<id>_*.jpg`). Do not edit setkit.py, kit.py, props.py, __init__.py or any other shared file:
  put helpers you need inside your own module. Every id is already registered in `code/engine/sets/__init__.py`.
- Python patches: avoid shell heredocs containing apostrophes (they break in this shell); write files with the editor.
- Never open any .env file. Never write a user name or personal data anywhere.
