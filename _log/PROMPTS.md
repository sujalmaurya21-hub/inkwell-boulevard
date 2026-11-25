# Prompt Log (Verbatim)

Every user prompt for this Short is recorded word for word below, in chronological order.

---

## Prompt 01 — 2026-11-25 12:14 (Project Kickoff)

```text
Make me a Short based on my voice-over recording in voice.wav and voice.srt in this folder.
Follow SKILL.md step by step and stop at every step to show me.
Use characters and places from library/CATALOG.md.
Voice: my recording voice.wav in this folder (with timing and captions from voice.srt in this folder).
Log every prompt of mine word for word in _log/PROMPTS.md, every decision in _log/DECISIONS.md,
and keep HANDOFF.md up to date, so anyone can take over at any moment.
```

---

## Prompt 02 — 2026-11-25 12:27 (Step 1–2 Approval & Step 3 Plan Brief)

```text
Confirmed — proceed to Step 3 ★ (`PLAN.md` + `plan.json`).

1. Tone & Slug: Yes, `examples/short_decoy/` and the bloodless Inkwell Boulevard toon approach (generic uniforms, zero real insignia/flags on screen) look great.
2. Caption Style: Option A (1–2 words per card via `words.json` so it plugs directly into `assemble.py`).
3. Plan requirements: Shots of 1.5–2 s, each cutting on a word. Show me the plan as a table: time, word, place, framing, who, what they do.

Stop and show me `PLAN.md` (including the table) and `plan.json` before moving to the next step.
```

---

## Prompt 03 — 2026-11-25 12:38 (Step 3 Approval & Step 5 Shot Module + Test Frames)

```text
Looks great — proceed to Step 5 (`code/examples/short_decoy.py` + test frames first, before any video).

Keep the cast, sets, 37-shot beats, and 7 accents as planned, using generic uniforms/props with zero real military insignia or flags on screen.
Test frames: give me the exact command to render one still test frame per shot across all 37 shots first, before any video render, so we can catch a wrong place or a face under the caption in seconds instead of an hour.

Format all commands for headless Linux on Google Colab with Tesla T4 GPU (`__EGL_VENDOR_LIBRARY_FILENAMES=/usr/share/glvnd/egl_vendor.d/10_nvidia.json`, `env -u DISPLAY .venv/bin/python -I ...`).

Show me `code/examples/short_decoy.py` and the single-test-frame command for all 37 shots, and log my prompt verbatim in `_log/PROMPTS.md`, decisions in `_log/DECISIONS.md`, and update `HANDOFF.md`.
```

---

## Prompt 04 — 2026-11-25 13:22 (Round 1 Visual Inspection & Director Polish Pass)

```text
Analyze the 37 frames. What looks good, what looks cheap, and what would you change? Be specific: where in the picture, and what to do instead.

You render too fast. Before the next render, work longer: look at every frame next to the best
frames we have, find every object and detail that's missing, and fix all of it. Then tell me to render.
Act as a director now, not a critic: for every frame, ask what makes it funnier, clearer and more
alive (life in the background, acting between the lines, props in hands).
If a score doesn't move for 3 rounds, change the approach, not the numbers, and write why.
[Attached: board_37_safezone.jpg]
```

---

## Prompt 05 — 2026-11-25 13:52 (Round 2 Approval — Lock All 37 Frames)

```text
Keep this 37 frames in the story
[Attached: board_37_safezone.jpg (Round 2)]
```

---

## Prompt 06 — 2026-11-25 13:59 (Proceed to Step 6 ★ Half-Res Full Render & QA)

```text
Proceed to Step 6 ★ (Half-Res Full Render, Captions, -14 LUFS Mix & QA on Colab T4).
```




