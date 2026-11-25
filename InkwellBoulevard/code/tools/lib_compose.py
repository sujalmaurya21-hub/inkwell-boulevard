# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Mr Miro
"""Compose library sheets (run with the venv). Characters: library/_gen/<id>/sheet/*.png -> library/sheets/<id>.jpg
(1280x512: front, 3/4, side, walk + a column of 3 expressions), graded like the film (engine/post.py).
Sets: library/_gen/sets/<id>/<time>_{wide,medium,close}.png -> library/sheets/set_<id>_<time>.jpg (864x512).

    .venv/Scripts/python -I tools/lib_compose.py cast [id ...]
    .venv/Scripts/python -I tools/lib_compose.py sets [id ...]
    .venv/Scripts/python -I tools/lib_compose.py contact      (library/contact_cast.jpg + contact_sets.jpg)
"""
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "code", "engine"))
from post import grade  # noqa: E402

LIB = os.path.join(ROOT, "library")
GEN = os.path.join(LIB, "_gen")
SHEETS = os.path.join(LIB, "sheets")
FONT = os.path.join(ROOT, "assets", "fonts", "Montserrat-ExtraBold.ttf")


def g(path, size=None):
    im = Image.open(path).convert("RGB")
    if size and im.size != size:
        im = im.resize(size, Image.LANCZOS)
    return Image.fromarray(grade(np.asarray(im)))


def label(im, text, sub=None, xy=(8, 6)):
    d = ImageDraw.Draw(im)
    f1 = ImageFont.truetype(FONT, 17)
    f2 = ImageFont.truetype(FONT, 12)
    x, y = xy
    d.text((x, y), text, font=f1, fill=(255, 255, 255), stroke_width=3, stroke_fill=(42, 12, 34))
    if sub:
        d.text((x, y + 22), sub, font=f2, fill=(255, 255, 255), stroke_width=2, stroke_fill=(42, 12, 34))


def cast_sheet(lib_id):
    src = os.path.join(GEN, lib_id, "sheet")
    jp = os.path.join(LIB, "cast", lib_id + ".json")
    if not os.path.exists(jp):
        jp = os.path.join(LIB, "core", lib_id + ".json")             # the core cast
    j = json.load(open(jp, encoding="utf-8"))
    out = Image.new("RGB", (1280, 512), (243, 233, 220))
    for k, name in enumerate(("front", "three_quarter", "side", "walk")):
        out.paste(g(os.path.join(src, name + ".png"), (256, 512)), (k * 256, 0))
    for k, name in enumerate(("happy", "angry", "shocked")):
        out.paste(g(os.path.join(src, f"expr_{name}.png"), (256, 170)), (1024, k * 171))
    label(out, j.get("name", lib_id), f'{j.get("role", "")} · {lib_id}')
    os.makedirs(SHEETS, exist_ok=True)
    p = os.path.join(SHEETS, lib_id + ".jpg")
    out.save(p, quality=86)
    return p


def animal_sheet(aid):
    src = os.path.join(GEN, "anim_" + aid, "sheet")
    j = json.load(open(os.path.join(LIB, "animals", aid + ".json"), encoding="utf-8"))
    out = Image.new("RGB", (1280, 512), (243, 233, 220))
    for k, name in enumerate(("front", "three_quarter", "side", "walk")):
        p = os.path.join(src, name + ".png")
        if Image.open(p).size[0] > Image.open(p).size[1]:            # long/low animal: a 2x2 grid of landscape tiles
            out.paste(g(p, (512, 256)), ((k % 2) * 512, (k // 2) * 256))
        else:
            out.paste(g(p, (256, 512)), (k * 256, 0))
    for k, name in enumerate(("look_left", "look_right", "close")):
        out.paste(g(os.path.join(src, f"pose_{name}.png"), (256, 170)), (1024, k * 171))
    label(out, j.get("name", aid), f'{j.get("kind", "")} (animal) · {aid}')
    os.makedirs(SHEETS, exist_ok=True)
    p = os.path.join(SHEETS, "anim_" + aid + ".jpg")
    out.save(p, quality=86)
    return p


def set_sheet(set_id, time):
    src = os.path.join(GEN, "sets", set_id)
    out = Image.new("RGB", (864, 512), (20, 20, 24))
    for k, name in enumerate(("wide", "medium", "close")):
        out.paste(g(os.path.join(src, f"{time}_{name}.png"), (288, 512)), (k * 288, 0))
    label(out, set_id, time)
    os.makedirs(SHEETS, exist_ok=True)
    p = os.path.join(SHEETS, f"set_{set_id}_{time}.jpg")
    out.save(p, quality=86)
    return p


def contact():
    cast = sorted(f for f in os.listdir(SHEETS) if not f.startswith("set_") and f.endswith(".jpg"))
    sets = sorted(f for f in os.listdir(SHEETS) if f.startswith("set_") and f.endswith(".jpg"))
    for files, name, tw in ((cast, "contact_cast.jpg", 640), (sets, "contact_sets.jpg", 432)):
        if not files:
            continue
        cols = 4 if name == "contact_cast.jpg" else 6
        ims = [Image.open(os.path.join(SHEETS, f)) for f in files]
        th = int(ims[0].size[1] * tw / ims[0].size[0])
        rows = (len(ims) + cols - 1) // cols
        page = Image.new("RGB", (cols * tw, rows * th), (16, 14, 18))
        for i, im in enumerate(ims):
            page.paste(im.resize((tw, th), Image.LANCZOS), ((i % cols) * tw, (i // cols) * th))
        page.save(os.path.join(LIB, name), quality=84)
        print(name, len(ims))


if __name__ == "__main__":
    mode, rest = sys.argv[1], sys.argv[2:]
    if mode == "cast":
        for i in rest or sorted(d for d in os.listdir(GEN) if os.path.isdir(os.path.join(GEN, d, "sheet")) and not d.startswith("anim_")):
            print(cast_sheet(i))
    elif mode == "animals":
        for i in rest:
            print(animal_sheet(i))
    elif mode == "sets":
        for i in rest:
            sid, t = i.split(":")
            print(set_sheet(sid, t))
    elif mode == "contact":
        contact()
