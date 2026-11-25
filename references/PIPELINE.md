# Pipeline reference (commands)

All commands run from the kit folder. `PY` = `.venv\Scripts\python -I`; `BL` = `tools\blender\blender.exe -b --factory-startup --python-exit-code 1`.

## 1. Script
Plain text, one line per sentence, 20-40 s spoken (about 60-110 words). Story formula in `references/STYLE.md`.

## 2. Voice-over (your own ElevenLabs key)
Make a voice project folder (copy `examples/voice_project/`): `script_multivoice.txt` (`NARRATOR: text`, one paragraph per
line) and `voices.json` (copy `voices.example.json`, put your chosen voice id). Put your key in `.env.local` there (from
`.env.example`) or in the environment variable `ELEVENLABS_API_KEY`. From that folder:
```
PY <kit>\code\voice\tts_build.py check      # quota and settings
PY <kit>\code\voice\tts_build.py samples    # a short line per role (few credits)
PY <kit>\code\voice\tts_build.py build      # the whole script; asks before spending; caches every turn
PY <kit>\code\voice\vo_finish.py 1.12       # tempo (pitch kept), first word on frame 0, -14 LUFS, words json
PY <kit>\code\voice\stt_check.py            # local check: word accuracy and timing drift (no key)
```
Or bring any wav and time it locally: `PY code\tools\words_from_wav.py voice.wav words.json`.

## 3. Plan on the words
Write `plan.json` in an example folder (see `examples/ex03_hold_hands/plan.json`): every shot's start frame sits on a word
onset (frame = seconds × 30). Accents (a face change, a jolt) also sit on words. Keep shots 1.5-2 s; keep the face above
the caption band.

## 4. Cast and sets from the library
`library/CATALOG.md` lists every character, animal and set (with spots and the 3 tested cameras). In a shot module:
```python
import shortkit as K
info = K.load_set(sc, "beach_boulevard", "golden")       # day | golden | night
gary = K.cast("tourist_dad")
gary.pose(loc=K.spot(info, "lineup_mid"), yaw=0.15, hands={"R": "rest", "L": "hip"})
```
Animals: `animals.Animal.from_library("gator").pose(loc=..., yaw=..., walk=phase, t=frame)`.

## 5. Shots
One module per Short in `code/examples/` (see `ex02_icecream.py`, `ex03_hold_hands.py`; Short 07's is
`code/engine/shots07.py`). Test single frames before a full render:
```
BL -P code\engine\render_shot.py -- ex03_hold_hands B examples\ex03_hold_hands\renders\B 50 16 60,120
```

## 6. Render, assemble, master, QA — one command
```
PY code\tools\pipeline.py examples\ex03_hold_hands --scale 50 --samples 16
```
It times the words (if needed), prints which word each cut lands on, renders every shot, then `code/tools/assemble.py`
grades, adds captions, masters the voice to -14 LUFS / <= -1 dBTP (gain + true-peak limiter, re-measured until in range: works on raw voice-overs too) and writes `out/<name>.mp4`, `out/qa.json`
(9:16, 30 fps, duration, loudness, true peak, cuts within 2 frames of a word) and `out/times.json`.
Final quality: `--scale 100 --samples 24`.

## 7. Critic loop
See `references/CRITIC.md`.

## Library tools
- New character: `library/cast/<id>.json` → `PY code\tools\libgen.py <id>` → `BL -P code\engine\lib_sheet.py -- <id>` →
  `PY code\tools\lib_compose.py cast <id>` → `BL -P code\engine\lib_check.py -- --render <id>` → `PY code\tools\lib_walkvideo.py <id>`.
- New set: follow `library/SET_GUIDE.md`; check with `BL -P code\engine\set_check.py -- <id> day golden night` and
  `PY code\tools\lib_compose.py sets <id>:day <id>:golden <id>:night`.
- Line-up with Ray and Nova: `BL -P code\engine\lib_lineup.py -- out.png day <id> <id> ray <id> nova <id> <id>`.
- Catalogue and contact sheets: `PY code\tools\lib_catalog.py`, `PY code\tools\lib_compose.py contact`.
