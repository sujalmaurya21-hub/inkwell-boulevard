# Install (Windows 10/11, x64)

You need: about 3 GB free disk space, an internet connection for the first install, and PowerShell (built into Windows).
`winget` (the Windows package manager, built into Windows 11 and recent Windows 10) is used only if Python 3.12 or
ffmpeg is missing.

## One step
1. Unzip the kit to a folder, for example `D:\InkwellBoulevard\`. A short path without special characters is best.
2. Open PowerShell in that folder and run:
   ```powershell
   powershell -ExecutionPolicy Bypass -File .\install.ps1
   ```
   The script does three things and prints the time of each:
   - **Python 3.12** (installed with winget if missing) → a local `.venv` → the pinned packages from `requirements.txt`.
   - **ffmpeg** with winget (`Gyan.FFmpeg`) if `ffmpeg` is not on PATH yet.
   - **Blender 5.2.4**, the official portable zip from `https://download.blender.org/release/Blender5.2/`. It checks the
     SHA-256 against blender.org's published `blender-5.2.4.sha256`; if they don't match, it stops and nothing is
     unpacked. Blender goes into `tools\blender\`. It is never part of this kit; you get it from blender.org under its
     own licence (GPL).
3. Check it works (no key needed):
   ```powershell
   .venv\Scripts\python -I code\tools\pipeline.py examples\ex02_icecream
   ```
   This renders a 3-second shot with two library characters at the ice-cream truck and writes
   `examples\ex02_icecream\out\ex02_icecream.mp4` plus `qa.json`.
   ```powershell
   .venv\Scripts\python -I code\tools\pipeline.py examples\ex03_hold_hands
   ```
   This runs the full pipeline on a 5-second raw voice-over that it first makes on your PC with Windows' built-in speech
   (`examples\ex03_hold_hands\make_voice.ps1`; unmastered, no audio ships with the kit): it times the words
   locally (the speech model downloads once into `tools\models\`), renders 2 shots cut on the words, adds captions,
   masters to -14 LUFS / <= -1 dBTP and writes `qa.json`.
   On that first download the speech library may print a warning like "You are sending unauthenticated requests to the
   HF Hub ... set a HF_TOKEN". It is harmless: the model is public, no token or account is needed, and nothing is sent
   from your PC except the download request.

## Start with Claude
1. Open Claude Code in the kit folder (the folder that holds `SKILL.md` and `CLAUDE.md`), for example: open a terminal
   in `D:\InkwellBoulevard\` and run `claude`, or open that folder in the Claude desktop app's Code tab.
2. Send a first message like:
   > Read SKILL.md and make me a 20-second Short about a pelican who runs a car wash.
3. Claude reads `CLAUDE.md` automatically, then `SKILL.md` and `references/`, and walks you through the steps (script,
   voice-over, plan, cast and sets, test frames, critic loop, assemble, QA), showing you the result at each ★ step.

## The voice-over key (only for new voice-overs)
Voice-overs are made with **your own** ElevenLabs account. Copy `.env.example` to `.env.local` in your voice project
folder (or set the environment variable `ELEVENLABS_API_KEY`) and put your key there. Never share that file. Everything
else (rendering, the library, word timing, captions, mastering) runs locally without any key.

## Options
- `-SkipBlender`: don't download Blender (if you already put a Blender 5.2.4 portable in `tools\blender\`).
- `-SkipFfmpeg`: don't touch ffmpeg.

## If something fails
- "ffmpeg is installed but not on PATH yet": open a new PowerShell window and run `install.ps1` again.
- A slow first render is normal: Blender compiles its shaders on the first frame.
- GPU: Eevee needs a GPU with OpenGL 4.3 / Vulkan support (any recent NVIDIA, AMD or Intel GPU).
