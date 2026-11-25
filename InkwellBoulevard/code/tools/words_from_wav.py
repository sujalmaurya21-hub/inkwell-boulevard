# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Mr Miro
"""Word timings from a voice-over, locally (faster-whisper; nothing leaves the PC; no API key).

    .venv\\Scripts\\python -I code/tools/words_from_wav.py <voice.wav> <words.json> [model]

Writes {"audio": ..., "duration": s, "words": [{"w": word, "t": start_s, "end": end_s}, ...]}.
The model (default "base.en") downloads once from Hugging Face into tools/models/.
"""
import json
import os
import subprocess
import sys

import numpy as np

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))


def main():
    wav, out = sys.argv[1], sys.argv[2]
    model_name = sys.argv[3] if len(sys.argv) > 3 else "base.en"
    from faster_whisper import WhisperModel
    m = WhisperModel(model_name, device="cpu", compute_type="int8", download_root=os.path.join(ROOT, "tools", "models"))
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", wav, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    audio = np.frombuffer(raw, np.float32)
    segs, _ = m.transcribe(audio, word_timestamps=True, language="en", beam_size=5)
    words = [dict(w=w.word.strip(), t=round(w.start, 3), end=round(w.end, 3)) for s in segs for w in s.words]
    json.dump(dict(audio=os.path.basename(wav), duration=round(len(audio) / 16000, 3), words=words),
              open(out, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(f"{len(words)} words -> {out}: " + " ".join(w["w"] for w in words))


if __name__ == "__main__":
    main()
