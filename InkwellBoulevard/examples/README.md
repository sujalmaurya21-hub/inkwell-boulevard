# Examples

| Folder | What it shows | Shot file |
|---|---|---|
| `short07/` | A finished 29 s Short (15 shots): its script, its plan and a picture-only preview. | `code/engine/shots07.py` |
| `ex02_icecream/` | 3 s, one shot: two library characters (crowd_parent, crowd_student) at the ice-cream truck (icecream_street, day). | `code/examples/ex02_icecream.py` |
| `ex03_hold_hands/` | 5 s, two shots cut on the words of a raw voice-over that `make_voice.ps1` makes on your PC with Windows' built-in speech (unmastered): the full pipeline (word timing → plan → render → captions → -14 LUFS → QA), no key needed. | `code/examples/ex03_hold_hands.py` |
| `voice_project/` | A template for your own voice-overs with `code/voice/tts_build.py` (your own ElevenLabs key). | — |

Run an example: `.venv\Scripts\python -I code\tools\pipeline.py examples\ex03_hold_hands` → `examples\ex03_hold_hands\out\`.

**About Short 07:** its original premise named a real video game, so in this kit the name is replaced by `[GAME]` in the
script and plan, and the preview has no captions and no voice (picture only). Write your own premise with made-up names.
