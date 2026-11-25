# HANDOFF — Inkwell Boulevard Short (`short_decoy`)

**Last updated:** 2026-11-25  
**Current stage:** **Step 5 — Round 1 Visual Audit & Full 37-Shot Director Polish Complete** — Ready for Round 2 single-test-frame re-render (`board_37_safezone.jpg`) on Google Colab Tesla T4 GPU.

---

## 1. Project Summary
- **Working slug:** `short_decoy` (Hinglish WWII deception Short based on user's `/voice.wav` and `/voice.srt`)
- **Audio source:** `/voice.wav` — Mono, `44,100 Hz`, `16-bit PCM`, `5,361,992 bytes`, exact duration **`60.793 s`**
- **Subtitle/timing source:** `/voice.srt` → `examples/short_decoy/words.json` (`33` cues, `212` words, `210 WPM`, span `0.040 s` → `60.680 s`)
- **Caption style (Locked):** Option A — `1–2` words per card, `Montserrat ExtraBold`, centered at 70% height via `code/tools/assemble.py`
- **Target format:** `9:16` vertical (`1080×1920`; preview `50%` = `540×960`), `30 fps`, **`1,824` frames** (`60.800 s`), `37` shots (`S01`–`S37`), `-14 LUFS / <= -1 dBTP`
- **Execution split:** Authoring, visual inspection & static audits in Google AI Studio Build; Blender 5.2.4 Eevee rendering & assembly on **Google Colab NVIDIA Tesla T4 GPU**.

---

## 2. `SKILL.md` Workflow Tracker

| Step | Milestone | Status | Artifacts |
|---|---|---|---|
| **1 ★** | Script & story beat lock | **Approved** | `examples/short_decoy/script.txt` |
| **2 ★** | Voice-over, word timings & captions | **Approved (Option A)** | `voice.wav`, `voice.srt`, `code/tools/words_from_srt.py`, `examples/short_decoy/words.json` |
| **3 ★** | Plan on the words (`PLAN.md` + `plan.json`) | **Approved** | `examples/short_decoy/PLAN.md`, `examples/short_decoy/plan.json` |
| **4** | Cast & sets from `library/CATALOG.md` | **Verified (100% library assets)** | 10 library characters + 2 animals + 6 library sets + custom Inkwell story props |
| **5 ★** | Shot module + single test frames (all 37 shots) | **Round 1 audited & rewritten — ready for Round 2 test-frame render** | `code/examples/short_decoy.py`, `code/tools/test_frames.py` |
| **6 ★** | Critic loop (half-res renders + 2 critics) | Pending Round 2 test-frame sign-off | Next after test-frame board passes clean |
| **7** | Assemble, grade, captions, `-14 LUFS` | Pending Step 6 | `examples/short_decoy/out/short_decoy.mp4` |
| **8 ★** | QA (`qa.json` pass + frame inspection) | Pending Step 7 | `examples/short_decoy/out/qa.json` |

---

## 3. Round 1 Visual Audit Summary (Completed 2026-11-25)
- **What passed in Round 1:** Caption-band clearance (`0` faces under 70% band), night/day/golden mood arc, `bank_lobby` vault lighting, `marina` night sky/moon (`S21`), `beach_boulevard` golden light.
- **What was fixed in Round 1 Director Polish (`code/examples/short_decoy.py`):**
  1. **Head/hat overlaps eliminated** (`S05`, `S12`, `S14`, `S17`, `S30`, `S32`, `S34`, `S37`): widened spacing to `0.80–0.88 m` with verified `HORIZONTAL 36mm` frustum math.
  2. **Furniture clips eliminated:** `S06`/`S29` moved behind `bank_lobby` writing island over a spread-out tactical map; `S23` moved off the 3-crate pile onto a clean crate with a visibly popped-open briefcase.
  3. **Approach changes on broken shots:** `S19`/`S20` relocated to open east dark cypress water (zero neon-pink airboat benches!) with floating briefcase, wrist-chain, water ripples & crash debris; `S02`/`S18`/`S22` re-angled diagonally so characters and floating decoy both read clearly (and Hank's shocked face + `fx.sweat` reads in `S22`); `S35` switched to front-3/4 marching column toward camera; `S37` moved Boone/Clay behind `BBWall` with Gulpy the `pelican` waddling right across the seawall cap (`z=0.68`) in clear view!
  4. **Hero custom story props + 3D FX + life:** Added Inkwell-outlined tactical island map (plus wrong-way arrow map in `S33`), laminated ID card, pink heart love letter (`S12`), gold/red theatre ticket (`S13`), long unpaid tailor's bill (`S14`), silver wrist-chain (`S17`–`S22`), 3D `fx.sweat` (`S10`, `S11`, `S22`, `S25`–`S28`), paper `fx.burst` (`S25`), coffee steam `fx.smoke` (`S32`), 4 distinct camera angles in `pawn_shop`, tighter wides (`S03`, `S07`, `S08`, `S24`, `S25`, `S31`, `S36`), and background HQ officers/guards.
- **Static AST audit after rewrite:** `PASS` (`37/37` shots, `cast=91`, `animals=6`, `libprops=28`, `hero_custom_props=36`, `3D_FX=10`, `camkeys=37`).

---

## 4. Next Action (Run Round 2 Test Frames on Google Colab Tesla T4 GPU)
After pulling these commits in Colab, re-render all 37 single test frames (without `--resume`, so all updated shots overwrite cleanly):

```bash
__EGL_VENDOR_LIBRARY_FILENAMES=/usr/share/glvnd/egl_vendor.d/10_nvidia.json \
env -u DISPLAY .venv/bin/python -I code/tools/test_frames.py examples/short_decoy --scale 50 --samples 12 --quiet
```

Paste `examples/short_decoy/test_frames/board_37_safezone.jpg` back for Round 2 verification before moving to Step 6 half-res video rendering.
