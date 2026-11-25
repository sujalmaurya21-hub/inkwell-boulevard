# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Mr Miro
"""Encode library walk tests (library/_tests/<id>/fNNN.png, from engine/lib_check.py --render) into
library/_tests/<id>_walk.mp4 (2 s, 30 fps) and remove the frames; optional 'grid' builds a side-by-side review.
    .venv/Scripts/python -I tools/lib_walkvideo.py <id> [...] [--grid out.mp4]"""
import os
import shutil
import subprocess
import sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
T = os.path.join(ROOT, "library", "_tests")
args = sys.argv[1:]
grid = None
if "--grid" in args:
    grid = args[args.index("--grid") + 1]
    args = [a for a in args if a not in ("--grid", grid)]
for i in args:
    d = os.path.join(T, i)
    out = os.path.join(T, f"{i}_walk.mp4")
    if os.path.isdir(d):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "30", "-i", os.path.join(d, "f%03d.png"),
                        "-c:v", "libx264", "-crf", "24", "-pix_fmt", "yuv420p", out], check=True)
        shutil.rmtree(d)
    print(out)
if grid:
    ins = []
    for i in args:
        ins += ["-i", os.path.join(T, f"{i}_walk.mp4")]
    subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", f"hstack=inputs={len(args)}",
                    "-c:v", "libx264", "-crf", "24", "-pix_fmt", "yuv420p", grid], check=True)
    print(grid)
