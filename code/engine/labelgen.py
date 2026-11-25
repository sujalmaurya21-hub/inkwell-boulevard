# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Mr Miro
"""Draw the bottle labels (PIL, venv): .venv/Scripts/python -I engine/labelgen.py"""
import math
import os
import random
import sys

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
FONTS = os.path.join(ROOT, "assets", "fonts")
TEXOUT = os.path.join(ROOT, "assets", "tex", "labels")


def _vars():
    import ast
    src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "bottles.py"), encoding="utf-8").read()
    t = ast.parse(src)
    out = {}
    for node in t.body:
        if isinstance(node, ast.Assign) and node.targets[0].id in ("NAMES", "VARIANTS"):
            out[node.targets[0].id] = ast.literal_eval(node.value)
    return out["NAMES"], out["VARIANTS"]


NAMES, VARIANTS = _vars()


def _font(name, size):
    for fn in (name, "Montserrat-ExtraBold.ttf"):
        p = os.path.join(FONTS, fn)
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def label_image(k):
    """512x256 label (wraps half-way round the bottle): border, invented name, kind, a little emblem."""
    os.makedirs(TEXOUT, exist_ok=True)
    path = os.path.join(TEXOUT, f"label_{k:02d}.png")
    if not os.path.exists(path):
        name, kind = NAMES[k % len(NAMES)]
        bg, ink, acc = VARIANTS[k % len(VARIANTS)][5]
        W, H = 512, 256
        im = Image.new("RGB", (W, H), bg)
        d = ImageDraw.Draw(im)
        d.rectangle((10, 10, W - 11, H - 11), outline=acc, width=6)
        d.rectangle((22, 22, W - 23, H - 23), outline=ink, width=2)
        rnd = random.Random(k)
        cx, cy = W // 2, 78
        e = rnd.randint(0, 2)
        if e == 0:                                        # sun
            d.ellipse((cx - 30, cy - 30, cx + 30, cy + 30), fill=acc)
            for a in range(12):
                t = a * math.pi / 6
                d.line((cx + 38 * math.cos(t), cy + 38 * math.sin(t), cx + 50 * math.cos(t), cy + 50 * math.sin(t)),
                       fill=acc, width=5)
        elif e == 1:                                      # palm
            d.line((cx, cy + 40, cx + 6, cy - 20), fill=ink, width=7)
            for a in (-2.6, -2.0, -1.2, -0.5, 0.1):
                d.line((cx + 6, cy - 20, cx + 6 + 48 * math.cos(a), cy - 20 + 30 * math.sin(a) + 18), fill=acc, width=9)
        else:                                             # wave
            for j in range(3):
                pts = [(cx - 60 + i * 6, cy - 14 + j * 16 + 8 * math.sin(i * 0.6)) for i in range(21)]
                d.line(pts, fill=acc if j != 1 else ink, width=6)
        f1 = _font("Bungee-Regular.ttf", 64 if len(name) <= 8 else 54)
        d.text((cx, 158), name, fill=ink, font=f1, anchor="mm")
        d.text((cx, 214), kind, fill=acc, font=_font("Montserrat-ExtraBold.ttf", 30), anchor="mm")
        im.save(path)
    return path



if __name__ == "__main__":
    for k in range(len(NAMES)):
        print(label_image(k))
