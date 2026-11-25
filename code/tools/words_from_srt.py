# SPDX-License-Identifier: GPL-3.0-or-later
"""Convert a user-supplied .srt subtitle file (and optional .wav) into assemble.py's words.json format.

    python code/tools/words_from_srt.py voice.srt examples/short_decoy/words.json [voice.wav]

Preserves exact SRT cue start timestamps on the first word of every cue and distributes intra-cue words
proportionally by character length so Hinglish / non-English transcripts keep exact spelling and timing.
"""
import json
import os
import re
import sys
import wave


def parse_ts(s):
    h, m, sec, ms = map(int, re.split(r"[:,.]", s.strip()))
    return round(h * 3600 + m * 60 + sec + ms / 1000.0, 3)


def wav_duration(path):
    with wave.open(path, "rb") as w:
        return round(w.getnframes() / float(w.getframerate()), 3)


def parse_srt(path):
    raw = open(path, encoding="utf-8-sig").read().strip()
    blocks = re.split(r"\r?\n\r?\n+", raw)
    words = []
    max_end = 0.0
    for block in blocks:
        lines = [ln.strip() for ln in block.splitlines() if ln.strip()]
        if len(lines) < 3 or "-->" not in lines[1]:
            continue
        t0, t1 = [parse_ts(x) for x in lines[1].split("-->")]
        text = " ".join(lines[2:])
        toks = [t for t in text.split() if t]
        if not toks:
            continue
        weights = [max(2, len(re.sub(r"[^A-Za-z0-9]", "", tok))) for tok in toks]
        total_w = float(sum(weights))
        span = max(0.05, t1 - t0)
        cur = t0
        for idx, (tok, wt) in enumerate(zip(toks, weights)):
            nxt = t1 if idx == len(toks) - 1 else round(cur + span * (wt / total_w), 3)
            words.append({"w": tok, "t": round(cur, 3), "end": round(nxt, 3)})
            cur = nxt
        max_end = max(max_end, t1)
    return words, round(max_end, 3)


def main():
    srt_path = sys.argv[1]
    out_path = sys.argv[2]
    wav_path = sys.argv[3] if len(sys.argv) > 3 else None
    words, srt_end = parse_srt(srt_path)
    dur = wav_duration(wav_path) if wav_path and os.path.exists(wav_path) else srt_end
    payload = {
        "audio": os.path.basename(wav_path) if wav_path else os.path.basename(srt_path),
        "source_srt": os.path.basename(srt_path),
        "duration": dur,
        "words": words,
    }
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, indent=1, ensure_ascii=False)
        fh.write("\n")
    print(f"{len(words)} words ({dur}s) -> {out_path}")


if __name__ == "__main__":
    main()
