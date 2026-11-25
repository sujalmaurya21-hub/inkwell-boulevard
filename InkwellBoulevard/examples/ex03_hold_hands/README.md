# Example 3 — "Hold hands" (5 s, the full pipeline, no key needed)
Voice-over: "You can hold hands. You can text and call each other when you're apart. But be careful."

The kit ships no audio: `make_voice.ps1` makes the voice-over on your PC with Windows' built-in speech (System.Speech,
Microsoft David, rate 3) and writes `sample.wav` here, **raw and unmastered** (about -20 LUFS, peaks near 0 dBTP), so
this example also proves that the master step brings any voice-over to -14 LUFS / <= -1 dBTP. `pipeline.py` runs the
script by itself when `sample.wav` is missing; to make it by hand:
```powershell
powershell -ExecutionPolicy Bypass -File examples\ex03_hold_hands\make_voice.ps1
```
1. Words: `code/tools/words_from_wav.py` times every word locally → `words.json` (the second "You" starts at frame 42.6).
2. Plan on the words: `plan.json`: shot A (two-shot, they hold hands) until the second "You" at frame 43, shot B (Gary
   alone: "apart"), his face drops on "careful" at frame 120.
3. Render, grade, captions, -14 LUFS, QA: `.venv\Scripts\python -I code\tools\pipeline.py examples\ex03_hold_hands`.
Cast: Gary and Linda Pruitt (tourist_dad, tourist_mom). Set: `beach_boulevard`, golden. Shot file: `code/examples/ex03_hold_hands.py`.

**If your Windows has no Microsoft David voice** (some non-English Windows installs), the script uses another installed
voice and warns you: the words then land on other frames, so the "cuts on words" QA check can fail. Open `words.json`,
move the cut in `plan.json` and `SHOTS` / `CAREFUL` in the shot file to the new word frames (seconds × 30), and run the
pipeline again. Add David under Settings → Time & language → Speech → Add voices (English (United States)).

Make a raw voice-over for your own Short the same way: copy `make_voice.ps1` into your example folder and change `$Text`.
