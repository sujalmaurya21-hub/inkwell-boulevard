# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Mr Miro
"""Render one representative still test frame per shot for a Short, then stitch labeled contact sheets.

Linux / Google Colab Tesla T4 usage:
    __EGL_VENDOR_LIBRARY_FILENAMES=/usr/share/glvnd/egl_vendor.d/10_nvidia.json \\
    env -u DISPLAY .venv/bin/python -I code/tools/test_frames.py examples/short_decoy --scale 50 --samples 12

Options:
    --scale <int>      Render scale % (default: 50 -> 540x960)
    --samples <int>    Eevee samples (default: 12)
    --out <dir>        Output directory (default: <example>/test_frames)
    --shots S01,S02    Comma list of shot IDs to render (default: all shots in plan.json)
    --cols <int>       Columns in contact sheets (default: 7)
    --resume           Skip shots whose target test frame already exists
    --quiet            Suppress Blender stdout
"""
import json
import os
import subprocess
import sys
import time

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))


def _find_blender():
    for name in ("blender", "blender.exe"):
        p = os.path.join(ROOT, "tools", "blender", name)
        if os.path.exists(p):
            return p
    raise SystemExit(f"Blender binary not found under {os.path.join(ROOT, 'tools', 'blender')}")


def _arg(name, default=None):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


def _pick_frame(sid, a, b, accents_by_shot):
    """Pick the shot's accent reaction frame (+4 frames into peak, clamped) or midpoint."""
    if sid in accents_by_shot:
        return min(b - 1, max(a, accents_by_shot[sid] + 4))
    return (a + b) // 2


def _make_boards(out_dir, items, cols, plan_meta):
    """Build clean contact sheet + caption safe-zone overlay contact sheet."""
    from PIL import Image, ImageDraw, ImageFont

    font_path = os.path.join(ROOT, "assets", "fonts", "Montserrat-ExtraBold.ttf")
    font = ImageFont.truetype(font_path, 16) if os.path.exists(font_path) else ImageFont.load_default()
    small = ImageFont.truetype(font_path, 12) if os.path.exists(font_path) else ImageFont.load_default()

    w = 300
    h = int(w * 16 / 9)
    pad_x, head_h, pad_y = 8, 34, 8
    cell_w, cell_h = w + pad_x, h + head_h + pad_y
    rows = (len(items) + cols - 1) // cols

    for safezone, fname in ((False, f"board_{len(items)}.jpg"), (True, f"board_{len(items)}_safezone.jpg")):
        sheet = Image.new("RGB", (cols * cell_w + pad_x, rows * cell_h + pad_y), (18, 18, 22))
        draw = ImageDraw.Draw(sheet, "RGBA")
        for idx, (sid, frame, path) in enumerate(items):
            if not os.path.exists(path):
                continue
            x = pad_x + (idx % cols) * cell_w
            y = pad_y + (idx // cols) * cell_h
            meta = plan_meta.get(sid, {})
            label = f"{sid} f{frame:04d} · {meta.get('set', '')} ({meta.get('time', '')})"
            sub = f"{meta.get('framing', '').upper()} · \"{meta.get('cut_word', '')}\""
            draw.text((x + 2, y), label[:34], fill=(255, 220, 120), font=font)
            draw.text((x + 2, y + 17), sub[:38], fill=(185, 200, 215), font=small)
            im = Image.open(path).convert("RGB").resize((w, h), Image.Resampling.LANCZOS)
            sheet.paste(im, (x, y + head_h))
            if safezone:
                # assemble.py places Montserrat ExtraBold captions centered around y = 1352 / 1920 (~70.4%)
                y_top = y + head_h + int(h * 0.65)
                y_mid = y + head_h + int(h * 0.704)
                y_bot = y + head_h + int(h * 0.77)
                draw.rectangle([(x, y_top), (x + w, y_bot)], fill=(255, 60, 80, 48))
                draw.line([(x, y_top), (x + w, y_top)], fill=(255, 90, 100, 210), width=2)
                draw.line([(x, y_mid), (x + w, y_mid)], fill=(255, 230, 90, 220), width=2)
                draw.line([(x, y_bot), (x + w, y_bot)], fill=(255, 90, 100, 210), width=2)
        out_path = os.path.join(out_dir, fname)
        sheet.save(out_path, quality=90)
        print(f"BOARD -> {out_path} ({len(items)} frames)")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: test_frames.py <example_dir> [--scale 50] [--samples 12] [--resume]")
    ex = os.path.abspath(sys.argv[1])
    scale = _arg("--scale", "50")
    samples = _arg("--samples", "12")
    out_dir = os.path.abspath(_arg("--out", os.path.join(ex, "test_frames")))
    cols = int(_arg("--cols", "7"))
    only_shots = set(_arg("--shots").split(",")) if _arg("--shots") else None
    resume = "--resume" in sys.argv
    quiet = "--quiet" in sys.argv

    plan = json.load(open(os.path.join(ex, "plan.json"), encoding="utf-8"))
    accents = {a["shot"]: int(a["frame"]) for a in plan.get("accents", [])}
    plan_meta = plan.get("plan_on_words", {})
    blender = _find_blender()
    render_py = os.path.join(ROOT, "code", "engine", "render_shot.py")

    os.makedirs(out_dir, exist_ok=True)
    t_start = time.time()
    items = []

    selected = [s for s in plan["shots"] if only_shots is None or s[0] in only_shots]
    print(f"Rendering {len(selected)} test frames for '{plan['module']}' (scale={scale}%, samples={samples}) -> {out_dir}")

    for idx, (sid, a, b, _tin) in enumerate(selected, 1):
        frame = _pick_frame(sid, a, b, accents)
        shot_dir = os.path.join(out_dir, sid)
        jpg = os.path.join(shot_dir, f"f{frame:04d}.jpg")
        items.append((sid, frame, jpg))
        if resume and os.path.exists(jpg):
            print(f"[{idx:02d}/{len(selected):02d}] {sid} f{frame:04d} (cached)")
            continue
        t1 = time.time()
        cmd = [
            blender, "-b", "--factory-startup", "--python-exit-code", "1",
            "-P", render_py, "--", plan["module"], sid, shot_dir, str(scale), str(samples), str(frame),
        ]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL if quiet else None)
        print(f"[{idx:02d}/{len(selected):02d}] {sid} f{frame:04d} ({time.time() - t1:.1f}s)")

    _make_boards(out_dir, items, cols, plan_meta)
    print(f"DONE: {len(items)} test frames in {time.time() - t_start:.1f}s -> {out_dir}")


if __name__ == "__main__":
    main()
