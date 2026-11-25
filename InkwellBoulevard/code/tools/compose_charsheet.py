# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Mr Miro
"""Compose a character sheet from engine/sheet_char.py renders.
python -I tools/compose_charsheet.py <render_dir> <out.jpg> "<NAME>" "<notes>" """
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "engine"))
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

from post import grade  # noqa: E402
import numpy as np  # noqa: E402

src, out, name, notes = sys.argv[1:5]
FB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "fonts", "Montserrat-ExtraBold.ttf")
W = 1860
bg = (246, 240, 232)
ink = (42, 12, 34)


def load(n, w):
    im = Image.open(os.path.join(src, n + ".png")).convert("RGB")
    im = Image.fromarray(grade(np.array(im), 0.55))
    return im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)


f_t = ImageFont.truetype(FB, 54)
f_h = ImageFont.truetype(FB, 26)
f_s = ImageFont.truetype(FB, 20)
turn = [load(n, 560) for n in ("front", "three_quarter", "side")]
exprs = sorted([p[5:-4] for p in os.listdir(src) if p.startswith("expr_")],
               key=lambda s: os.path.getmtime(os.path.join(src, "expr_" + s + ".png")))
ex = [load("expr_" + e, 290) for e in exprs]
walk = [load(f"walk_{i}", 222) for i in range(8)]
H = 120 + turn[0].height + 60 + ex[0].height + 70 + walk[0].height + 70
sheet = Image.new("RGB", (W, H), bg)
d = ImageDraw.Draw(sheet)
d.text((30, 24), name, fill=ink, font=f_t)
d.text((30 + d.textlength(name, font=f_t) + 30, 50), notes, fill=(90, 70, 80), font=f_s)
y = 110
for i, (im, lab) in enumerate(zip(turn, ("FRONT", "3/4", "SIDE"))):
    x = 30 + i * (560 + 45)
    sheet.paste(im, (x, y))
    d.text((x + 8, y + 8), lab, fill=ink, font=f_h)
y += turn[0].height + 20
d.text((30, y), "EXPRESSIONS", fill=ink, font=f_h)
y += 40
for i, (im, lab) in enumerate(zip(ex, exprs)):
    x = 30 + i * (290 + 14)
    sheet.paste(im, (x, y))
    d.text((x + 8, y + im.height - 30), lab, fill=ink, font=f_s)
y += ex[0].height + 20
d.text((30, y), "THE WALK  (one cycle = 2 steps, 8 of 16 frames shown · step = 8 f at 30 fps · head bob, hip sway, loose arms)",
       fill=ink, font=f_h)
y += 40
for i, im in enumerate(walk):
    sheet.paste(im, (30 + i * (222 + 6), y))
    d.text((30 + i * 228 + 6, y + 6), f"f{2 * i}", fill=ink, font=f_s)
sheet.save(out, quality=92)
print(out, sheet.size)
