# HANDOFF — Inkwell Boulevard Short (`short_decoy`)

**Last updated:** 2026-11-25  
**Current stage:** **Step 5 ★ Locked (Round 2 `board_37_safezone.jpg` approved — ~8.5/10)** — Ready for **Step 6 ★ Half-Res Full Render + Assembly + Critic Review** on Google Colab Tesla T4 GPU.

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
| **5 ★** | Shot module + single test frames (all 37 shots) | **Approved & Locked (Round 2 `8.5/10`)** | `code/examples/short_decoy.py`, `code/tools/test_frames.py` |
| **6 ★** | Critic loop (half-res render + 2 critics) | **Active — Ready to run on Colab T4** | `code/tools/pipeline.py` (Linux + `--resume` ready) |
| **7** | Assemble, grade, captions, `-14 LUFS` | Runs automatically via `pipeline.py` | `examples/short_decoy/out/short_decoy.mp4` |
| **8 ★** | QA (`qa.json` pass + final frame check) | Pending Step 6/7 output | `examples/short_decoy/out/qa.json` |

---

## 3. Round 2 Visual Sign-Off (Completed 2026-11-25)
- **Score jump:** Round 1 `5.5 / 10` → Round 2 **`8.5 / 10`** (`+3.0`).
- **Locked per user approval:** All 37 shots kept in `code/examples/short_decoy.py` untouched.
- **Confirmed wins:** `37/37` caption-safe, zero head/hat overlaps, pink airboat removed (`S19`/`S20`), custom Inkwell story props legible (`S04`, `S12`–`S14`, `S17`, `S23`, `S30`, `S33`), 3D sweat/burst/steam FX clean (`S10`, `S11`, `S22`, `S25`–`S28`, `S32`), all 4 rivals centered in `S35`.
- **Optional micro-polish notes (logged, untouched unless requested):** `S37` pelican slightly grazes Clay's lower cheek on `BBWallCap`; `S06`/`S29` heads peek right above the marble desk rim.
- **Tooling fix:** Updated `code/tools/pipeline.py` to find Linux `tools/blender/blender` automatically and support `--resume` + `[01/37]` progress output.

---

## 4. Next Action (Step 6 ★ Half-Res Full Render + Assembly + QA + MP4 Review Sheet on Google Colab Tesla T4)
Pre-flight check passed (`37/37` shots synced, `0`-frame cut drift, `1,920` dissolve-padded frames, `voice.wav` `60.793 s` vs `60.800 s`). Pull the latest commit in Colab, then run:

```bash
__EGL_VENDOR_LIBRARY_FILENAMES=/usr/share/glvnd/egl_vendor.d/10_nvidia.json \
env -u DISPLAY .venv/bin/python -I code/tools/pipeline.py examples/short_decoy --scale 50 --samples 16 --resume --quiet && \
env -u DISPLAY .venv/bin/python -I code/tools/review_mp4.py examples/short_decoy
```

Outputs saved to:
- `examples/short_decoy/out/short_decoy.mp4` (`540×960` half-res review cut with burned-in Montserrat ExtraBold captions & `-14 LUFS` voice)
- `examples/short_decoy/out/qa.json` (must show `"pass": true`)
- `examples/short_decoy/out/review_37_mp4.jpg` (37-frame contact sheet extracted directly from the assembled MP4 for Step 6 ★ two-critic inspection)
- `examples/short_decoy/out/times.json` (per-shot render timings)


