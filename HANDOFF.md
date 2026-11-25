# HANDOFF — Inkwell Boulevard Short (`short_decoy`)

**Last updated:** 2026-11-25  
**Current stage:** **Step 5 (`code/examples/short_decoy.py` + `code/tools/test_frames.py`) Complete** — Awaiting Google Colab T4 single-test-frame render (`board_37.jpg` & `board_37_safezone.jpg`) for visual inspection before any video render.

---

## 1. Project Summary
- **Working slug:** `short_decoy` (Hinglish WWII deception Short based on user's `/voice.wav` and `/voice.srt`)
- **Audio source:** `/voice.wav` — Mono, `44,100 Hz`, `16-bit PCM`, `5,361,992 bytes`, exact duration **`60.793 s`**
- **Subtitle/timing source:** `/voice.srt` → `examples/short_decoy/words.json` (`33` cues, `212` words, `210 WPM`, span `0.040 s` → `60.680 s`)
- **Caption style (Locked):** Option A — `1–2` words per card, `Montserrat ExtraBold`, centered at 70% height via `code/tools/assemble.py`
- **Target format:** `9:16` vertical (`1080×1920`; preview `50%` = `540×960`), `30 fps`, **`1,824` frames** (`60.800 s`), `37` shots (`S01`–`S37`), `-14 LUFS / <= -1 dBTP`
- **Execution split:** Authoring & static audits in Google AI Studio Build (Linux); Blender 5.2.4 Eevee test frames, critic renders, and final assembly run on **Google Colab NVIDIA Tesla T4 GPU**.

---

## 2. `SKILL.md` Workflow Tracker

| Step | Milestone | Status | Artifacts |
|---|---|---|---|
| **1 ★** | Script & story beat lock | **Approved** | `examples/short_decoy/script.txt` |
| **2 ★** | Voice-over, word timings & captions | **Approved (Option A)** | `voice.wav`, `voice.srt`, `code/tools/words_from_srt.py`, `examples/short_decoy/words.json` |
| **3 ★** | Plan on the words (`PLAN.md` + `plan.json`) | **Approved** | `examples/short_decoy/PLAN.md`, `examples/short_decoy/plan.json` |
| **4** | Cast & sets from `library/CATALOG.md` | **Verified (100% library assets)** | 9 library characters (`cop_dana`, `rookie_cop`, `lawyer`, `guard`, `fisherman`, `trooper`, `swamp_sheriff`, `crowd_office`, `bouncer`, `extra1`) + 2 animals (`pelican`, `gull`) + 6 library sets |
| **5 ★** | Shot module + single test frames (all 37 shots) | **Code ready — awaiting Colab test frames** | `code/examples/short_decoy.py`, `code/tools/test_frames.py` |
| **6 ★** | Critic loop (half-res renders + 2 critics) | Pending Step 5 test-frame review | Rendered frames pasted back by user for visual critique |
| **7** | Assemble, grade, captions, `-14 LUFS` | Pending Step 6 | `examples/short_decoy/out/short_decoy.mp4` |
| **8 ★** | QA (`qa.json` pass + frame inspection) | Pending Step 7 | `examples/short_decoy/out/qa.json` |

---

## 3. Repository File Map (Added / Active for This Short)
- `/voice.wav` — User's recorded voice-over (`60.793 s`)
- `/voice.srt` — User's timed Hinglish subtitles (`33` cues)
- `/_log/PROMPTS.md` — Verbatim log of Prompts 01–03
- `/_log/DECISIONS.md` — Decision log (`D-01` .. `D-14`)
- `/HANDOFF.md` — This file
- `/code/tools/words_from_srt.py` — Stdlib-only `.srt` → `words.json` converter
- `/code/tools/test_frames.py` — Renders 1 hero test frame per shot across all shots in `plan.json` + builds `board_37.jpg` & `board_37_safezone.jpg`
- `/code/examples/short_decoy.py` — Complete 37-shot module (`S01`–`S37`, `7` accents, static AST audit PASS)
- `/examples/short_decoy/script.txt` — Verbatim Hinglish script
- `/examples/short_decoy/words.json` — Word-level timings (`212` words)
- `/examples/short_decoy/PLAN.md` — Full 37-shot director table, cast/props/sets manifest, lighting arc
- `/examples/short_decoy/plan.json` — Machine-readable shot plan (`37` shots, `0`-frame cut error verified)

---

## 4. Next Action (Run on Google Colab Tesla T4 GPU)
After pulling these commits in Colab, run the single test-frame command across all 37 shots:

```bash
__EGL_VENDOR_LIBRARY_FILENAMES=/usr/share/glvnd/egl_vendor.d/10_nvidia.json \
env -u DISPLAY .venv/bin/python -I code/tools/test_frames.py examples/short_decoy --scale 50 --samples 12 --quiet
```

Outputs saved to:
- `examples/short_decoy/test_frames/S01..S37/fNNNN.jpg` (37 individual 540×960 stills)
- `examples/short_decoy/test_frames/board_37.jpg` (clean 37-shot contact sheet)
- `examples/short_decoy/test_frames/board_37_safezone.jpg` (contact sheet with 70% caption safe-zone overlay)

Share `board_37_safezone.jpg` (and any close-up frames of concern) back here for visual inspection and surgical fixes before rendering any full video.
