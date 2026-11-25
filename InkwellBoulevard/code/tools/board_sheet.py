# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Mr Miro
"""Contact sheet of storyboard frames: python -I tools/board_sheet.py <board_dir> <out.jpg> [cols]"""
import glob
import os
import sys

from PIL import Image, ImageDraw, ImageFont

src, out = sys.argv[1], sys.argv[2]
cols = int(sys.argv[3]) if len(sys.argv) > 3 else 5
files = sorted(glob.glob(os.path.join(src, "*", "f*.png")) + glob.glob(os.path.join(src, "*", "f*.jpg")))
ims = [(os.path.basename(os.path.dirname(p)) + " " + os.path.basename(p)[1:5], Image.open(p).convert("RGB")) for p in files]
w = 300
h = int(w * 16 / 9)
rows = (len(ims) + cols - 1) // cols
o = Image.new("RGB", (cols * (w + 6), rows * (h + 26)), (18, 18, 22))
d = ImageDraw.Draw(o)
f = ImageFont.truetype(os.path.join("assets", "fonts", "Montserrat-ExtraBold.ttf"), 18)
for k, (lab, im) in enumerate(ims):
    x, y = (k % cols) * (w + 6), (k // cols) * (h + 26)
    o.paste(im.resize((w, h)), (x, y + 24))
    d.text((x + 4, y + 2), lab, fill=(255, 220, 120), font=f)
o.save(out, quality=88)
print(out, len(ims))
