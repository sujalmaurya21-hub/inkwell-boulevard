# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Mr Miro
"""Local STT check (faster-whisper, nothing leaves the PC): word accuracy vs the script and onset drift vs the
TTS word timings.   Run from voice/:  python tools/stt_check.py [model] """
import json
import re
import sys

from faster_whisper import WhisperModel

model = sys.argv[1] if len(sys.argv) > 1 else "small.en"
d = json.load(open("vo/vo_words.json", encoding="utf-8"))
m = WhisperModel(model, device="cpu", compute_type="int8")
import subprocess
import numpy as np
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", d["audio"], "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                     capture_output=True).stdout
audio = np.frombuffer(raw, np.float32)
segs, info = m.transcribe(audio, word_timestamps=True, language="en", beam_size=5)
hyp = [w for s in segs for w in s.words]


def norm(s):
    s = s.lower().replace("6", "six")
    return re.sub(r"[^a-z' ]", "", s).strip()


ref = [norm(w["w"]) for w in d["words"]]
hw = [norm(w.word) for w in hyp]
# alignment (Levenshtein on words)
n, k = len(ref), len(hw)
D = [[0] * (k + 1) for _ in range(n + 1)]
for i in range(n + 1):
    D[i][0] = i
for j in range(k + 1):
    D[0][j] = j
for i in range(1, n + 1):
    for j in range(1, k + 1):
        D[i][j] = min(D[i - 1][j] + 1, D[i][j - 1] + 1, D[i - 1][j - 1] + (ref[i - 1] != hw[j - 1]))
i, j, pairs, errs = n, k, [], []
while i > 0 and j > 0:
    if D[i][j] == D[i - 1][j - 1] + (ref[i - 1] != hw[j - 1]):
        pairs.append((i - 1, j - 1))
        if ref[i - 1] != hw[j - 1]:
            errs.append((d["words"][i - 1]["w"], hyp[j - 1].word.strip()))
        i, j = i - 1, j - 1
    elif D[i][j] == D[i - 1][j] + 1:
        errs.append((d["words"][i - 1]["w"], "<missing>"))
        i -= 1
    else:
        errs.append(("<extra>", hyp[j - 1].word.strip()))
        j -= 1
drift = sorted(abs(d["words"][a]["t"] - hyp[b].start) for a, b in pairs if ref[a] == hw[b])
wer = D[n][k] / n
rep = dict(model=model, words_ref=n, words_stt=k, word_error_rate=round(wer, 3), errors=errs[::-1],
           onset_drift_median_s=round(drift[len(drift) // 2], 3) if drift else None,
           onset_drift_p90_s=round(drift[int(len(drift) * 0.9)], 3) if drift else None,
           transcript=" ".join(w.word.strip() for w in hyp))
json.dump(rep, open("vo/vo_stt.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(json.dumps({k: v for k, v in rep.items() if k != "transcript"}, ensure_ascii=False))
print(rep["transcript"])
