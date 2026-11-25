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

## D-15 — Round 1 Visual Audit: Head/Hat Clearance Law (`>= 0.80 m` Two-Shot Spacing) (2026-11-25)
- **Finding (`board_37_safezone.jpg`):** Inkwell disc heads (`~0.34 m` wide) and Boone's campaign hat brim physically collided/overlapped in `S05`, `S12`, `S14`, `S17`, `S30`, `S32`, `S34`, and `S37` at `0.52–0.56 m` spacing.
- **Decision:** Enforced `0.80–0.88 m` center-to-center spacing on every two-shot (`0.88 m` whenever `swamp_sheriff` Boone is framed) with verified `HORIZONTAL 36mm` camera frustum lenses (`38–44 mm`) so zero heads overlap AND zero outer edges clip.

## D-16 — Zero Furniture Clipping & Approach Changes in `bank_lobby`, `marina`, `airboat_dock`, `beach_boulevard` (2026-11-25)
- **Findings (`board_37_safezone.jpg`):**
  1. `S06` & `S29`: Characters stood inside `bank_lobby`'s green marble writing island (`y ∈ [3.20, 4.00]`).
  2. `S23`: Hank was sunk inside `marina`'s 3-crate pile with his briefcase buried.
  3. `S19` & `S20`: A neon-pink Florida tour airboat bench (`AirboatB` at `(1.05, 7.8)`) sat directly behind the floating decoy's head, breaking the dark wartime cover-story mood, and the briefcase was underwater.
  4. `S02`, `S18`, `S22`: Shooting straight down `Pier1` hid the floating decoy behind the characters' backs (and hid Hank's shocked face in `S22`).
  5. `S35`: Lateral walk pushed Boone & Teo off-screen left while `extra1` wandered alone.
  6. `S37`: Gulpy the `pelican` walked below the bottom frame edge — completely invisible in the punchline!
- **Decision (Approach Changes, Not Tiny Tweaks):**
  1. `S06` & `S29`: Stand Boone/Clay/Glen cleanly **behind** `Island` at `y = 4.38` leaning over a large spread-out tactical island map lying right on top of the desk (`z = 1.018`).
  2. `S23`: Stage Hank standing at `dock_left` behind a single clean wooden crate topped with a **popped-open leather briefcase spilling white papers**, lifting the big tactical map cleanly into frame.
  3. `S19` & `S20`: Relocate decoy to the open east dark cypress water (`(5.8, 5.4)`) aiming northeast away from both airboats (zero pink benches!), lift briefcase + silver wrist-chain visibly above the `z = 0` waterline, and add translucent water ripples + bobbing painted plane-crash wing debris slats.
  4. `S02`, `S18`, `S22`: Re-stage on a **3/4 diagonal `Pier1` angle** (characters left in 3/4 view, floating decoy + briefcase + ripples cleanly unobstructed on right; in `S22` Hank whips 3/4 toward camera with `fx.sweat` beads so both his shock face and the floating decoy read together).
  5. `S35`: Replace lateral walk with a dynamic **front-3/4 diagonal echelon marching toward camera** ahead of `BBBenchBack` so all 4 rivals stay big and centered.
  6. `S37`: Place Boone & Clay at `y = -1.75` (`0.88 m` apart) right behind `BBWall`, and send Gulpy the `pelican` waddling directly across the **top of `BBWallCap` (`y = -2.75, z = 0.68`)** cleanly framed below their chins!

## D-17 — Hero Custom Inkwell-Outlined Story Props for Instant Visual Comedy (2026-11-25)
- **Finding:** Default tiny `libprops` cards/bills were invisible or unreadable in `S04`, `S09`, `S12`, `S13`, `S14`, `S16`, `S17`, `S23`, `S31`, `S33`.
- **Decision:** Built bespoke, plum-outlined Inkwell story props inside `short_decoy.py` (zero real words, logos, or geography): `_make_tactical_map` (with red target X, and wrong-way red arrow variant for `S33`), `_held_fake_id` (laminated portrait card), `_held_love_letter` (bright pink envelope + red heart seal for `S12`), `_held_theatre_ticket` (gold & crimson dual-stub ticket for `S13`), `_held_tailor_bill` (0.42 m dangling receipt with red unpaid stamp for `S14`), `_make_wrist_chain` (silver cuff + chain links visibly fastening `briefcase` to `guard`'s wrist), and `_make_open_briefcase_on_crate` (`S23`).

## D-18 — Camera Variety Across Multi-Shot Sets (`pawn_shop` & `police_station`) & Tighter Wides (2026-11-25)
- **Finding:** `S09`–`S15` repeated the exact same webcam angle on `pawn_shop`'s yellow guitar wall; `S03`/`S25`/`S07`/`S31`/`S36` had tiny distant figures with dead ceiling/floor voids.
- **Decision:** Cut `pawn_shop` across 4 distinct angles (front-wide with `guard` seated center-front on a wooden stool, left-diagonal barred window, right-diagonal retro TV wall for `S10`, and alternating 3/4 pocket angles for `S12`–`S14` + low celebratory two-shot `S15`); pulled all wide cameras `1.4–2.5 m` closer (`S03`, `S07`, `S08`, `S24`, `S25`, `S31`, `S36`) and added background HQ life (`cop` in `police_station`, `bouncer` guard in `bank_lobby`, perched `gull` on seawall in `S07`/`S36`).

## D-19 — 3D Comedy FX (`fx.sweat`, `fx.smoke`, `fx.burst`) & Expressive `cop_dana` Acting (2026-11-25)
- **Finding:** `cop_dana`'s blue glasses hid subtle eye changes in `S10`, `S26`, `S28`, and her walkie was too low to read in `S26`/`S28`.
- **Decision:** Lifted `walkie` beside her jaw in `S26` + added 3D `fx.sweat` beads (`S10` Benji, `S11` Benji, `S22` Hank, `S25` Vivian, `S26` Dana, `S27` Benji & Vivian, `S28` Dana stopping on exact accent frame `ACC_CODE=1309`), added flying paper `fx.burst` in `S25`, added coffee steam `fx.smoke` on `S32`, and drove Dana's acting with high-contrast white-tooth `"shout"` / `"grin"` mouths and a fourth-wall turn on `S28` (`ACC_CODE`) with Benji grinning behind her.

## D-20 — Quality Plateau Rule Logged (2026-11-25)
- **Decision:** Track Round 1 baseline visual assessment (~5.5/10 — solid lighting/caption safety, broken by head overlaps, desk/crate clips, invisible props, pink airboat, and missing S37 pelican) against Round 2 test-frame board; if any shot stalls for 3 rounds, replace the staging/camera approach rather than tweaking numbers.

## D-21 — Round 2 Visual Sign-Off (~8.5/10) & 37-Frame Story Lock (2026-11-25)
- **Decision:** Locked all `37` shots (`S01`–`S37`) in `code/examples/short_decoy.py` per user approval (*"Keep this 37 frames in the story"*), keeping `code/examples/short_decoy.py` untouched before Step 6 half-res rendering.
- **Visual delta (Round 1 `5.5/10` → Round 2 `8.5/10`):** Zero head/hat overlaps across all 37 frames, `37/37` caption safe-zone pass, pink airboat eliminated (`S19`/`S20`), crisp custom Inkwell props legible in hands (`S04`, `S12`, `S13`, `S14`, `S17`, `S23`, `S30`, `S33`), 3D sweat/burst/steam FX reading clearly (`S10`, `S11`, `S22`, `S25`–`S28`, `S32`), and all 4 rivals centered in `S35`.
- **Optional micro-polish notes flagged for user awareness (not changed without sign-off):** In `S37`, Gulpy the pelican crosses close enough to camera on `BBWallCap` to graze Clay's lower cheek; in `S06`/`S29`, Boone/Clay/Glen peek just over the marble desk rim.

## D-22 — Cross-Platform Linux/Colab Support & `--resume` in `code/tools/pipeline.py` (2026-11-25)
- **Decision:** Replaced the hardcoded `tools/blender/blender.exe` path in `code/tools/pipeline.py` with `_find_blender()` (checking `blender` then `blender.exe`), added `--resume` (skipping shots whose full dissolve-padded frame range already exists in `renders/<sid>/`), and added `[01/37]` per-shot progress output. Zero changes to `code/engine/*.py`.
- **Rationale:** Without this fix, `code/tools/pipeline.py` would fail immediately on Linux/Google Colab with `FileNotFoundError` looking for `blender.exe`, and `--resume` protects the 1,824-frame Colab render against session disconnects.

## D-23 — Step 6 ★ Pre-Flight Audit & MP4 Caption-Review Extractor (`code/tools/review_mp4.py`) (2026-11-25)
- **Decision:** Ran full pre-flight parity check across `plan.json`, `code/examples/short_decoy.py`, `words.json`, and `voice.wav` (`37/37` shots identical, `0`-frame max cut drift, `60.793 s` audio vs `60.800 s` picture, `1,920` total dissolve-padded frames) and added `code/tools/review_mp4.py` to extract 1 frame per shot directly from `examples/short_decoy/out/short_decoy.mp4` into `examples/short_decoy/out/review_37_mp4.jpg` alongside `qa.json`.
- **Rationale:** Lets the user run one Colab block for Step 6 ★ and immediately return both `qa.json` and the burned-in caption/grade review board (`review_37_mp4.jpg`) for our two-critic review before committing to the 100% full-res final render.




