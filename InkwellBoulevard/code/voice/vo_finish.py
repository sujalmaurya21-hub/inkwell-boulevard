# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Mr Miro
"""Finish the VO: tempo (pitch kept), start on frame 0, two-pass loudness to -14 LUFS / -1 dBTP, scaled word timings.

Run from voice/:  python tools/vo_finish.py <tempo> [in_wav] [out_wav]
Writes vo/vo.wav and vo/vo_words.json ([{w, t, end}] on the final timeline).
"""
import json
import re
import subprocess
import sys

F = float(sys.argv[1]) if len(sys.argv) > 1 else 1.2
src = sys.argv[2] if len(sys.argv) > 2 else "vo/vo_raw.wav"
dst = sys.argv[3] if len(sys.argv) > 3 else "vo/vo.wav"
d = json.load(open("vo/timings.json", encoding="utf-8"))
words = [w for t in d["turns"] for w in t["words"]]
lead = max(0.0, words[0]["t"] - 0.01)
tmp = "vo/_tempo.wav"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{lead:.3f}", "-i", src, "-af", f"atempo={F}", "-ar", "48000",
                "-ac", "1", tmp], check=True)


def meas(p, extra=""):
    e = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", p, "-af",
                        (extra + "," if extra else "") + "loudnorm=I=-14:TP=-1.5:LRA=7:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    j = json.loads(e[e.rindex("{"):e.rindex("}") + 1])
    return j


m = meas(tmp)
filt = (f"loudnorm=I=-14:TP=-1.5:LRA=7:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
        f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-af", filt + ",aresample=48000", "-ar", "48000", "-ac", "1",
                "-c:a", "pcm_s16le", dst], check=True)
chk = meas(dst)
out = [dict(w=w["w"], t=round((w["t"] - lead) / F, 3), end=round((w["end"] - lead) / F, 3)) for w in words]
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", dst],
                           capture_output=True, text=True).stdout)
json.dump(dict(audio=dst, tempo=F, duration=round(dur, 3), words=out), open("vo/vo_words.json", "w", encoding="utf-8"),
          indent=1, ensure_ascii=False)
wpm = len(out) / ((out[-1]["end"] - out[0]["t"]) / 60)
print(f"{dst}: {dur:.2f} s, first word {out[0]['t']} s, last word ends {out[-1]['end']} s, {wpm:.0f} wpm, "
      f"integrated {chk['input_i']} LUFS, true peak {chk['input_tp']} dBTP, LRA {chk['input_lra']}")
