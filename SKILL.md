---
name: inkwell-boulevard
description: Make vertical animated Shorts (9:16, 20-40 s) with drawn ink characters in a sunny, rendered 3D city, using Blender 5.2.4 (Eevee) and a ready library of 56 characters + 3 extras, 6 animals and 26 sets (each in day, golden hour and night). Use when the user wants to write, voice, plan, render, review or assemble such a Short, add characters or sets to the library, or fix a render.
---

# Inkwell Boulevard

You make short vertical comedy videos: a voice-over premise, three escalating examples, a twist, a punchline. Drawn
characters (disc heads, plum ink outlines, bean bodies, line limbs) act in a detailed, lit 3D city. The look is defined
in `references/STYLE.md`; read it before any creative decision.

**Setup check:** `tools\blender\blender.exe` and `.venv\` must exist (else run `install.ps1`, see `INSTALL.md`).

## The workflow (follow in order; show the user at each ★)

1. **Script ★.** Write the script with the user (story formula in STYLE.md). One premise line, three examples that
   escalate, a twist, a last-word punchline; 60-110 words. Made-up names only; no real brands, games, celebrities.
2. **Voice-over with the user's own key ★.** The key lives only in the user's `.env.local` or environment; never ask for
   it in chat, never print or open `.env` files. `code/voice/tts_build.py` (samples first, then build; it asks before
   spending), then `vo_finish.py` (tempo with pitch kept, first word on frame 0, -14 LUFS, word timings), then
   `stt_check.py` (local accuracy check). No key? Use any wav and `code/tools/words_from_wav.py`.
3. **Plan on the words ★.** Shots of 1.5-2 s, every cut and every accent on a word onset (frame = seconds × 30). For each
   shot: set + time of day, framing (wide/medium/close), cast, action, the word it cuts on. Write `plan.json`.
4. **Cast and sets from the library.** Pick from `library/CATALOG.md` (look at the sheets). Only build new characters or
   sets when the library has nothing close; then follow `references/LIBRARY.md` and run the checks.
5. **Shots.** One shot module (`code/examples/*.py` shows the pattern; `code/engine/shortkit.py` has the helpers).
   Render single test frames of every shot first and look at them.
6. **The critic loop ★.** Render at half resolution, two independent critics with `references/CRITIC.md`, fix their
   shared notes, test frames, render again. Stop at the plateau and show the user.
7. **Assemble, -14 LUFS.** `code/tools/pipeline.py <example>` (or `assemble.py` on finished renders): grade, captions,
   cuts and dissolves, voice mastered to -14 LUFS / <= -1 dBTP (any voice-over, raw or mastered).
8. **QA ★.** `out/qa.json` must pass (9:16, 30 fps, duration, loudness, true peak, cuts on words). Extract frames from the
   final MP4 and look at them (captions readable, faces above captions, nothing cut). Then show the user.

## Rules (learned over 24 critic rounds)
- **Faces:** never cut by the frame, never under the caption band (bottom 30 %), never covered by hair, hands or props.
  Run `code/engine/check_shot.py`-style checks on every shot.
- **Never frozen:** acting layer always on; the camera always drifts (slow push + sway); no motion that flips every
  frame (aliasing jitter); motion blur shutter about 0.22.
- **Hands and props:** every prop held by a visible hand (grip point at the prop's origin, just behind the hand dot);
  arms never through the head, cap or face (keep lifts below the chin).
- **One eye design** for everyone; mouths open to teeth; brows act.
- **Light follows the story:** day / golden / night presets; the cast rig is camera-relative; night is darker than day.
- **Density:** 15-40 props per framing; fill bare lower thirds with things that belong there; no empty skies.
- **Geography:** establish the place, keep screen direction, avoid jump cuts (a cut-in on a walk read as a jump cut and
  was dropped).
- **Captions:** 1-2 words, as spoken, Montserrat ExtraBold, centre at 70 % height, switch on word onsets, no pop.
- **Words on screen:** made-up only; search every new name on the web before using it (real business names slipped in
  three times and were caught by critics).
- **Test before rendering:** every fix is checked on a test frame; full renders only for review rounds.
- **Regressions:** when you change shared engine code, re-render 3 frames of an earlier Short with its original
  settings (same scale and samples) and compare (mean pixel difference within the noise of two renders, about 0.12).
- **Never** put real brands, logos, car models, agencies, insignia, landmarks, celebrities or game names on screen.

## Files
- `references/STYLE.md` the look · `references/PIPELINE.md` every command · `references/CRITIC.md` the review loop ·
  `references/LIBRARY.md` the library rules · `library/CATALOG.md` what exists · `examples/` three worked examples.
- Licences: `LICENSE.md` (code GPL-3.0-or-later; library and docs under the Library licence; Blender from blender.org).
