# Decision Log

Every creative, editorial, and technical decision for this Short is logged below with its rationale and `SKILL.md` alignment.

---

## D-01 — Project Slug & Folder Structure (2026-11-25)
- **Decision:** Use project slug `short_decoy` — project folder `examples/short_decoy/` and shot module `code/examples/short_decoy.py`.
- **Rationale:**
  - `code/engine/render_shot.py` adds `code/examples/` to `sys.path`, so placing the shot module at `code/examples/short_decoy.py` lets `code/tools/pipeline.py examples/short_decoy` run with zero edits to shared engine code (`SKILL.md` regression rule).
  - Keeps the working title neutral and descriptive ("The Decoy" / Operation Mincemeat story) while following the `examples/` layout used by `ex02_icecream`, `ex03_hold_hands`, and `short07`.

## D-02 — Audio Reference Without Binary Duplication (2026-11-25)
- **Decision:** Point `plan.json` directly to `"audio": "../../voice.wav"` (the user's 5.11 MB recording at repository root: mono, 44,100 Hz, 16-bit PCM, exact duration `60.793 s`).
- **Rationale:** Both `code/tools/pipeline.py` and `code/tools/assemble.py` resolve `os.path.join(ex, plan["audio"])`. Referencing `../../voice.wav` avoids duplicating a 5.2 MB binary file in Git while allowing `assemble.py` to master it to `-14 LUFS / <= -1 dBTP` into `examples/short_decoy/out/`.

## D-03 — SRT-Driven Word Timings Instead of English-Only Whisper (2026-11-25)
- **Decision:** Create `code/tools/words_from_srt.py` (stdlib-only Python) to convert `/voice.srt` (33 Hinglish cues, 212 words, `0.040 s` to `60.680 s`) directly into `examples/short_decoy/words.json`, anchoring the first word of every SRT cue to its exact cue start timestamp and weighting intra-cue word durations by character length.
- **Rationale:**
  - `code/tools/words_from_wav.py` runs `faster-whisper` with `model="base.en"` and `language="en"`, which would corrupt Romanized Hindi/Hinglish spellings.
  - The user explicitly requested timing and captions from `voice.srt`.
  - Preserving exact SRT cue onsets gives `0`-frame cut drift on every cue boundary and lets `code/tools/assemble.py` generate standard `SKILL.md` captions (`1–2` words per card, `Montserrat ExtraBold`, centered at 70% height `(540, 1352)`, sentence-punctuation card breaks) without modifying `assemble.py`.

## D-04 — Picture End Frame (`1824` frames = `60.800 s` at `30 fps`) (2026-11-25)
- **Decision:** Set target picture length to `1,824` frames (`60.800 s` at `30 fps`).
- **Rationale:** `voice.wav` is `60.793 s` and the final subtitle ends at `60.680 s` (`f1820`). `assemble.py` muxes with `ffmpeg -shortest` and checks `abs(duration - expected) < 0.1 s`. Setting `end = 1824` (`60.800 s`) yields a `0.007 s` delta against `voice.wav`, passing QA cleanly with a natural `0.11 s` breath after the last word.

## D-05 — `SKILL.md` Visual Compliance for Historical War Deception Story (2026-11-25)
- **Decision:** Keep the user's recorded Hinglish narration and captions verbatim from `voice.srt`, while ensuring all **on-screen 3D visuals** obey every `SKILL.md` rule:
  - **Zero real insignia, flags, badges, swastikas, country names, or real-world maps on screen:** Use only generic library uniforms (`cop`, `cop_dana`, `trooper`, `guard`, `rookie_cop`, `swamp_sheriff`, `crowd_office`, `lawyer`, `fisherman`, etc.) and made-up words/shapes on any visible papers, signs, or maps.
  - **PG Inkwell Boulevard visual tone for "laash" (the decoy body):** Depict the decoy officer in Inkwell Boulevard's sunny, bloodless toon style (eyes closed / limp posture in generic uniform with chained briefcase, floating calmly or resting on the pier/shore—zero gore).
  - **100% Library Cast & Sets:** Pull exclusively from `library/CATALOG.md` (56 characters + 3 extras, 6 animals, 26 sets × `day`/`golden`/`night`).

## D-06 — Step-by-Step Checkpoint Discipline (2026-11-25)
- **Decision:** Pause after **Step 1 ★ (Script & Story Beats)** and **Step 2 ★ (Voice-over, Word Timing & Captions)** for user sign-off before authoring Step 3 ★ (`plan.json` shot breakdown & cast/set mapping).
- **Rationale:** User explicitly instructed: *"Follow SKILL.md step by step and stop at every step to show me."*

## D-07 — Caption Mode Locked to Option A (2026-11-25)
- **Decision:** Confirmed Option A (`1–2` words per card via `examples/short_decoy/words.json`, `Montserrat ExtraBold`, 70% height) directly compatible with `code/tools/assemble.py`.
- **Rationale:** Explicitly approved by user in Prompt 02; matches `SKILL.md` caption rule with zero changes to `assemble.py`.

## D-08 — 37-Shot Edit Pacing & Zero-Drift Word Cuts (2026-11-25)
- **Decision:** Structured the `60.80 s` (`1,824` frames at `30 fps`) Short into **`37` shots (`S01`–`S37`)** averaging `1.64 s` (`1.10 s`–`2.17 s`), with every single cut placed on an exact word onset from `examples/short_decoy/words.json` (`0`-frame cut delta) and `7` story-accent frames pinned to key Hinglish beat words.
- **Rationale:** Keeps visual momentum tight per `SKILL.md` (`1.5–2 s` shots), guarantees `assemble.py` `cuts_on_words` QA pass (`<= 2` frames tolerance), and alternates Wide/Medium/Close framings across every same-set cut to prevent jump cuts.

## D-09 — Visual Geography & Lighting Contrast Between Opposing Sides (2026-11-25)
- **Decision:** Assigned visually unmistakable sets, lighting moods, and character silhouettes to each faction using 100% existing `library/CATALOG.md` assets (zero new library builds needed):
  - **Allied Planners:** `police_station` (`day`/`golden`, warm sunlit desks) + `pawn_shop` (`day`, forgery counter) with `cop_dana` (navy), `rookie_cop` (light blue), `lawyer` (pantsuit + `briefcase`).
  - **Rival Command:** `bank_lobby` (`night`, cool marble columns + round vault door) + `beach_boulevard` (`day`/`golden`, coastal deployment) with `trooper` (tall olive), `swamp_sheriff` (heavy campaign hat), `crowd_office` (courier), `bouncer` + `extra1` (extra squad).
  - **Decoy & Discovery:** `guard` (generic grey uniform, eyes shut) + `fisherman` (Hank Reel) + `pelican`/`gull` on `marina` (`night` drop → `golden` dawn discovery) and `airboat_dock` (`night` drifting cover story).
- **Rationale:** Eliminates faction confusion without using any real-world insignia, flags, or logos (`SKILL.md` compliance) and maximizes lighting-driven storytelling (`night` hook → `day` prep → `night` drop → `golden` dawn → `golden`/`night` double-bluff → `day` reveal → `golden` comedic payoff).

## D-10 — Pause at Step 3 ★ Before Shot Coding (2026-11-25)
- **Decision:** Present `examples/short_decoy/PLAN.md` and `examples/short_decoy/plan.json` for user approval before writing `code/examples/short_decoy.py` (Step 5).
- **Rationale:** User requested to stop and inspect `PLAN.md` and `plan.json` before moving on.

## D-11 — Complete 37-Shot Module (`code/examples/short_decoy.py`) with Zero Engine Edits (2026-11-25)
- **Decision:** Implemented all `37` shots (`S01`–`S37`), `7` word-locked accents (`ACC_ISLAND=179`, `ACC_NAKLI=457`, `ACC_BAAKI=692`, `ACC_LAASH=999`, `ACC_CODE=1309`, `ACC_GALAT=1606`, `ACC_NAHI=1813`), two-pass prop grips (`_pose_props` updating `fig.M["body"]` before attaching `hand_props`), continuous `anim.CamKeys` motion + `K.update_rig(sc)` every frame, and strict `plan.json` alignment inside `code/examples/short_decoy.py` without touching any shared `code/engine/*.py` modules.
- **Rationale:** Keeps shared regression tests clean (`SKILL.md`), ensures all props stay visibly gripped below the chin without crossing faces, and passes a full static AST verification (`37/37` shots, `83` cast builds, `5` animal builds, `34` held props, `33` verified set spots, `100%` valid `facegen` keys).

## D-12 — Bloodless Toon Decoy Float & Obstacle-Free Marina/Airboat Water Corridors (2026-11-25)
- **Decision:**
  - Implemented `_decoy_limp` and `_decoy_float` for `guard` (`idle_amt = 0.0`, `eyes="closed"`, `brows="flat"`, `mouth="neutral"`, buoyant half-submerged float at `z = -0.68` with gentle sinusoidal water bob and briefcase held beside the waterline) so he reads clearly as a peaceful, bloodless toon decoy.
  - Audited `marina.py` boat/pier/piling coordinates (`YachtA` at `x=-3.0`, `YachtB` at `x=2.0`, static `Pelican1` at `(0.25, 8.6)`) and staged water-drop/discovery shots (`S02`, `S18`, `S21`, `S22`) cleanly down the unobstructed `Pier1` corridor (`x in [-1.1, 0.1]`, open bay `y > 9.3`) with animated `pelican`/`gull` on the unoccupied piling `(-1.25, 8.6, 1.62)`.
  - Staged `airboat_dock` water shots (`S19`, `S20`) in the open dark water pocket `(0.62, 5.05)` looking north from the dock edge, clear of `FishTable`, lanterns, lily pads, and airboats.
- **Rationale:** Eliminates boat/counter/double-pelican collisions before the very first GPU test render.

## D-13 — Caption-Band Safe-Zone Framing & Pocket-Beat Counter Clearance (2026-11-25)
- **Decision:** Anchored camera heights and look targets (`z ≈ floor + 0.94..1.18`) to each set's verified `CAMS` geometry so faces sit cleanly in the upper 60% of the 9:16 frame (well above the 70% caption band), and staged `pawn_shop` pocket beats (`S12`–`S14`) on the camera side of the glass display case (`case_front`, `y = 2.95 < 3.75`) so no counter blocks arm or pocket actions.
- **Rationale:** Prevents caption-over-face defects and foreground occlusion on the first test-frame pass.

## D-14 — Single Test-Frame Runner & Caption Safe-Zone Contact Sheet (`code/tools/test_frames.py`) (2026-11-25)
- **Decision:** Added `code/tools/test_frames.py` to render 1 representative still frame per shot across all 37 shots (accent frame `+4` for accent shots, midpoint `(a+b)//2` for all others) via `code/engine/render_shot.py`, automatically stitching both a clean contact sheet (`board_37.jpg`) and a 70%-caption-band safe-zone overlay contact sheet (`board_37_safezone.jpg`).
- **Rationale:** Matches the user's request for a single Colab T4 command that catches any wrong place, prop clip, or face-under-caption issue in ~2–3 minutes before committing to a full 1,824-frame render.

