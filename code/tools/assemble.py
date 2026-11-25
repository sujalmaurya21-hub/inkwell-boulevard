# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Mr Miro
"""Assemble a Short from rendered shots (any shot module): cuts and dissolves, the show's grade, word-synced captions,
the voice-over mastered to -14 LUFS / <= -1 dBTP (gain + limiter loop, any input), then a QA report.

    .venv\\Scripts\\python -I code/tools/assemble.py <example_dir>        (reads <example_dir>/plan.json)

plan.json: {"module": "ex03_hold_hands", "fps": 30, "end": 150, "shots": [["A", 0, 42, null], ["B", 42, 150, "cut"]],
            "audio": "sample.wav" | null, "words": "words.json" | null, "captions": true}
Renders are read from <example_dir>/renders/<shot>/fNNNN.jpg; the result is <example_dir>/out/<name>.mp4 + qa.json.
Captions: 1-2 words per card, as spoken, Montserrat ExtraBold with a dark stroke, centred at 70 % of the height,
switching on each word's onset (references/STYLE.md).
"""
import json
import os
import subprocess
import sys

import numpy as np
from PIL import Image

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "code", "engine"))
from post import grade  # noqa: E402

DIS = 8


def frames(ex, plan):
    shots, end = plan["shots"], plan["end"]
    rd, fd = os.path.join(ex, "renders"), os.path.join(ex, "renders", "_final")
    os.makedirs(fd, exist_ok=True)

    def load(sid, f):
        return np.asarray(Image.open(os.path.join(rd, sid, f"f{f:04d}.jpg")).convert("RGB"), dtype=np.float32)

    for g in range(end):
        i = max(k for k, s in enumerate(shots) if s[1] <= g)
        sid, a, b, tin = shots[i]
        if tin == "dissolve" and g < a + DIS // 2:
            t = (g - (a - DIS // 2) + 0.5) / DIS
            img = load(shots[i - 1][0], g) * (1 - t) + load(sid, g) * t
        elif i + 1 < len(shots) and shots[i + 1][3] == "dissolve" and g >= b - DIS // 2:
            t = (g - (b - DIS // 2) + 0.5) / DIS
            img = load(sid, g) * (1 - t) + load(shots[i + 1][0], g) * t
        else:
            img = load(sid, g)
        Image.fromarray(grade(np.clip(img, 0, 255).astype(np.uint8))).save(os.path.join(fd, f"f{g:04d}.jpg"), quality=95)
    return fd


def groups(words):
    """1-2 words per caption card; a word that ends a sentence closes its card."""
    out, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) == 2 or w["w"][-1:] in ".,!?":
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    return [(g[0]["t"], " ".join(x["w"] for x in g)) for g in out]


def ts(t):
    t = max(0.0, t)
    return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"


def captions(ex, plan, words):
    g = groups(words)
    dur = plan["end"] / plan["fps"]
    ass = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1080", "PlayResY: 1920", "WrapStyle: 2", "", "[V4+ Styles]",
           "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, "
           "Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, "
           "MarginV, Encoding",
           "Style: Cap,Montserrat ExtraBold,100,&H00FFFFFF,&H00FFFFFF,&H00000000,&H78000000,0,0,0,0,100,100,0,0,1,7.5,4.5,5,40,40,0,1",
           "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
    for k, (t0, txt) in enumerate(g):
        t0 = 0.0 if k == 0 else t0
        t1 = g[k + 1][0] if k + 1 < len(g) else dur
        ass.append(f"Dialogue: 0,{ts(t0)},{ts(t1)},Cap,,0,0,0,,{{\\pos(540,1352)\\blur0.6}}{txt}")
    p = os.path.join(ex, "out", "captions.ass")
    open(p, "w", encoding="utf-8").write("\n".join(ass) + "\n")
    return p


def loudness(path):
    """EBU R128 integrated loudness (LUFS) and true peak (dBTP) of a file, measured by ffmpeg's loudnorm analyser."""
    e = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af",
                        "loudnorm=I=-14:TP=-1:LRA=7:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
    return json.loads(e[e.rindex("{"):e.rindex("}") + 1])


TARGET_I, TOL_I, MAX_TP = -14.0, 0.3, -1.2       # aim inside the QA window (-14 +-0.5 LUFS, <= -1 dBTP) with a margin


def master(src, dst, aac=None, passes=8):
    """Master ANY voice-over (raw or already mastered) to -14 LUFS integrated and a true peak <= -1 dBTP.
    Gain to -14, a look-ahead limiter on the peaks (run at 4x the sample rate so it also catches inter-sample peaks),
    re-measure, correct the gain (and lower the ceiling if the true peak is still too high), repeat until both are in
    range. Gain and limiting only: word timings stay valid. When `aac` is given, every pass is measured on the AAC
    encode that goes into the video (the encoder can add a few tenths of a dB of peak), and that file is kept."""
    m = loudness(src)
    if float(m["input_i"]) < -70:
        raise SystemExit(f"master: {src} is silent")
    gain, ceil = TARGET_I - float(m["input_i"]), -1.6
    tmp, last = dst + ".tmp.wav", None
    for k in range(1, passes + 1):
        lim = 10 ** (ceil / 20)
        filt = (f"volume={gain:.3f}dB,aresample=192000,alimiter=limit={lim:.4f}:attack=2:release=60:level=false:asc=1,"
                "aresample=48000")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-af", filt, "-ar", "48000", "-c:a", "pcm_s16le", tmp],
                       check=True)
        probe = tmp
        if aac:
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-c:a", "aac", "-b:a", "192k", aac], check=True)
            probe = aac
        r = loudness(probe)
        got_i, got_tp = float(r["input_i"]), float(r["input_tp"])
        print(f"master pass {k}: gain {gain:+.2f} dB, ceiling {ceil:.2f} dBFS -> {got_i:.2f} LUFS, {got_tp:.2f} dBTP")
        if abs(got_i - TARGET_I) <= TOL_I and got_tp <= MAX_TP:
            break
        # the limiter eats part of each gain step: correct with the measured slope (LUFS per dB of gain), 0.2-1
        slope = 1.0 if last is None or abs(gain - last[0]) < 0.05 else             min(1.0, max(0.2, (got_i - last[1]) / (gain - last[0])))
        last = (gain, got_i)
        gain += (TARGET_I - got_i) / slope
        if got_tp > MAX_TP:
            ceil -= (got_tp - MAX_TP) + 0.1
    os.replace(tmp, dst)
    return got_i, got_tp


def qa(out, plan, words):
    pr = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", out],
                                   capture_output=True, text=True, check=True).stdout)
    v = next(s for s in pr["streams"] if s["codec_type"] == "video")
    a = next((s for s in pr["streams"] if s["codec_type"] == "audio"), None)
    num, den = map(int, v["r_frame_rate"].split("/"))
    rep = dict(file=os.path.basename(out), width=v["width"], height=v["height"], fps=round(num / den, 3),
               duration=round(float(pr["format"]["duration"]), 3), expected=round(plan["end"] / plan["fps"], 3), checks={})
    c = rep["checks"]
    c["vertical_9x16"] = abs(v["width"] / v["height"] - 9 / 16) < 0.01
    c["fps_30"] = abs(rep["fps"] - plan["fps"]) < 0.01
    c["duration"] = abs(rep["duration"] - rep["expected"]) < 0.1
    if a is not None:
        m = loudness(out)
        rep["lufs"], rep["true_peak"] = float(m["input_i"]), float(m["input_tp"])
        c["lufs_-14"] = abs(rep["lufs"] + 14) <= 0.5
        c["true_peak_<=-1"] = rep["true_peak"] <= -1.0
    if words:
        cuts = [s[1] for s in plan["shots"][1:]]
        onsets = [round(w["t"] * plan["fps"]) for w in words]
        rep["cut_to_word_frames"] = [min(abs(cf - o) for o in onsets) for cf in cuts]
        c["cuts_on_words"] = all(d <= 2 for d in rep["cut_to_word_frames"])
    rep["pass"] = all(c.values())
    return rep


def main():
    ex = os.path.abspath(sys.argv[1])
    plan = json.load(open(os.path.join(ex, "plan.json"), encoding="utf-8"))
    os.makedirs(os.path.join(ex, "out"), exist_ok=True)
    fd = frames(ex, plan)
    words = None
    if plan.get("words") and os.path.exists(os.path.join(ex, plan["words"])):
        words = json.load(open(os.path.join(ex, plan["words"]), encoding="utf-8"))["words"]
    vf = "format=yuv420p"
    if words and plan.get("captions", True):
        assp = captions(ex, plan, words).replace("\\", "/").replace(":", "\\:")
        fonts = os.path.join(ROOT, "assets", "fonts").replace("\\", "/").replace(":", "\\:")
        vf = f"ass='{assp}':fontsdir='{fonts}',format=yuv420p"
    name = plan.get("name", os.path.basename(ex))
    out = os.path.join(ex, "out", f"{name}.mp4")
    cmd = ["ffmpeg", "-v", "error", "-y", "-framerate", str(plan["fps"]), "-i", os.path.join(fd, "f%04d.jpg")]
    if plan.get("audio"):
        mix = os.path.join(ex, "out", "mix_-14lufs.wav")
        mix_aac = os.path.join(ex, "out", "mix_-14lufs.m4a")
        master(os.path.join(ex, plan["audio"]), mix, mix_aac)
        cmd += ["-i", mix_aac, "-c:a", "copy", "-shortest"]
    cmd += ["-vf", vf, "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out]
    subprocess.run(cmd, check=True)
    rep = qa(out, plan, words)
    json.dump(rep, open(os.path.join(ex, "out", "qa.json"), "w", encoding="utf-8"), indent=1)
    print(out)
    print("QA", "PASS" if rep["pass"] else "FAIL", json.dumps(rep["checks"]))


if __name__ == "__main__":
    main()
