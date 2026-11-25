# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Mr Miro
"""Phone screen for the video call (Ray's phone shows Nova live): built from our own character-sheet renders.
python -I tools/make_videocall.py <nova_face.png> <ray_face.png>"""
import os
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
W, H = 600, 1300
nova, ray = Image.open(sys.argv[1]).convert("RGB"), Image.open(sys.argv[2]).convert("RGB")


def crop_face(im, zoom=0.62, aspect=W / H):
    """Portrait crop inside the image: the head in the upper middle (no black bands)."""
    w, h = im.size
    ch = int(h * zoom)
    cw = int(ch * aspect)
    cx = w // 2
    y0 = int(h * 0.01)
    return im.crop((cx - cw // 2, y0, cx + cw // 2, min(h, y0 + ch)))


bg = crop_face(nova, 0.98).resize((W, H))
d = ImageDraw.Draw(bg)
f = ImageFont.truetype(os.path.join(ROOT, "assets", "fonts", "Montserrat-ExtraBold.ttf"), 54)
f2 = ImageFont.truetype(os.path.join(ROOT, "assets", "fonts", "Montserrat-ExtraBold.ttf"), 36)
top = Image.new("RGBA", (W, 170), (20, 16, 30, 150))
bg.paste(top, (0, 0), top)
d.text((W / 2, 70), "Nova", fill=(255, 255, 255), font=f, anchor="mm")
d.text((W / 2, 125), "00:42", fill=(220, 215, 235), font=f2, anchor="mm")
pip = crop_face(ray, 0.6, 170 / 250).resize((170, 250))
pip_border = Image.new("RGB", (182, 262), (255, 255, 255))
bg.paste(pip_border, (W - 212, 200))
bg.paste(pip, (W - 206, 206))
for cx, col in ((150, (240, 70, 80)), (300, (90, 90, 110)), (450, (90, 90, 110))):
    d.ellipse([cx - 52, H - 190, cx + 52, H - 86], fill=col)
out = os.path.join(ROOT, "assets", "tex", "phone_videocall.png")
bg.save(out)
print(out)
