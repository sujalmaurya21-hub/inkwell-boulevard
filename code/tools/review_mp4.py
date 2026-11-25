# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Mr Miro
"""Extract 1 representative frame per shot directly from an assembled MP4 (with burned-in captions & grade),
stitch a labeled review contact sheet (<example>/out/review_<N>_mp4.jpg), and print a compact QA + timing summary.

Linux / Google Colab usage:
    env -u DISPLAY .venv/bin/python -I code/tools/review_mp4.py examples/short_decoy
"""
import json
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))


def _pick_frame(sid, a, b, accents):
    if sid in accents:
        return min(b - 1, max(a, accents[sid] + 4))
    return (a + b) // 2


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: review_mp4.py <example_dir> [--cols 7]")
    ex = os.path.abspath(sys.argv[1])
    cols = int(sys.argv[sys.argv.index("--cols") + 1]) if "--cols" in sys.argv else 7
    plan = json.load(open(os.path.join(ex, "plan.json"), encoding="utf-8"))
    fps = float(plan["fps"])
    name = plan.get("name", os.path.basename(ex))
    out_dir = os.path.join(ex, "out")
    mp4 = os.path.join(out_dir, f"{name}.mp4")
    if not os.path.exists(mp4):
        raise SystemExit(f"Missing assembled video: {mp4}")

    accents = {a["shot"]: int(a["frame"]) for a in plan.get("accents", [])}
    meta = plan.get("plan_on_words", {})
    tmp_dir = os.path.join(out_dir, "_review_frames")
    os.makedirs(tmp_dir, exist_ok=True)

    items = []
    for sid, a, b, _ in plan["shots"]:
        f = _pick_frame(sid, a, b, accents)
        t_sec = f / fps
        jpg = os.path.join(tmp_dir, f"{sid}_f{f:04d}.jpg")
        subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-ss", f"{t_sec:.4f}", "-i", mp4, "-frames:v", "1", "-q:v", "2", jpg],
            check=True,
        )
        items.append((sid, f, jpg))

    font_path = os.path.join(ROOT, "assets", "fonts", "Montserrat-ExtraBold.ttf")
    font = ImageFont.truetype(font_path, 16) if os.path.exists(font_path) else ImageFont.load_default()
    small = ImageFont.truetype(font_path, 12) if os.path.exists(font_path) else ImageFont.load_default()

    w = 300
    h = int(w * 16 / 9)
    pad_x, head_h, pad_y = 8, 34, 8
    cell_w, cell_h = w + pad_x, h + head_h + pad_y
    rows = (len(items) + cols - 1) // cols

    sheet = Image.new("RGB", (cols * cell_w + pad_x, rows * cell_h + pad_y), (18, 18, 22))
    draw = ImageDraw.Draw(sheet)
    for idx, (sid, f, jpg) in enumerate(items):
        if not os.path.exists(jpg):
            continue
        x = pad_x + (idx % cols) * cell_w
        y = pad_y + (idx // cols) * cell_h
        m = meta.get(sid, {})
        label = f"{sid} f{f:04d} · {m.get('set', '')} ({m.get('time', '')})"
        sub = f"{m.get('framing', '').upper()} · \"{m.get('cut_word', '')}\""
        draw.text((x + 2, y), label[:34], fill=(255, 220, 120), font=font)
        draw.text((x + 2, y + 17), sub[:38], fill=(185, 200, 215), font=small)
        im = Image.open(jpg).convert("RGB").resize((w, h), Image.Resampling.LANCZOS)
        sheet.paste(im, (x, y + head_h))

    board_path = os.path.join(out_dir, f"review_{len(items)}_mp4.jpg")
    sheet.save(board_path, quality=90)
    print(f"MP4 REVIEW BOARD -> {board_path} ({len(items)} frames)")

    qa_path = os.path.join(out_dir, "qa.json")
    if os.path.exists(qa_path):
        qa = json.load(open(qa_path, encoding="utf-8"))
        print("QA REPORT ->", json.dumps(qa, indent=2))
    times_path = os.path.join(out_dir, "times.json")
    if os.path.exists(times_path):
        times = json.load(open(times_path, encoding="utf-8"))
        print(f"TOTAL TIME -> {times.get('total', '?')}s (assemble_qa={times.get('assemble_qa', '?')}s)")


if __name__ == "__main__":
    main()
