# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Mr Miro
"""Generate a library character's textures from its JSON (run with the venv): face layers, hair map, clothing front
and print -> library/_gen/<id>/. Uses the same drawing functions as the core cast (engine/facegen.py, texgen.py).

    .venv/Scripts/python -I tools/libgen.py [id ...]      (no ids = every JSON in library/cast/)
"""
import json
import math
import os
import random
import sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "code", "engine"))
import facegen as fg  # noqa: E402
import texgen as tg  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

CAST = os.path.join(ROOT, "library", "cast")
GEN = os.path.join(ROOT, "library", "_gen")


def rgba(h, a=255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def darker(c, k=0.75):
    return (int(c[0] * k), int(c[1] * k), int(c[2] * k), c[3])


# ------------------------------------------------------------------ face decals (composited into extra_lib.png)
def decal(kind, color=None):
    im = fg.new()
    d = ImageDraw.Draw(im)
    if kind in ("beard", "beard_white", "beard_grey"):
        col = rgba(color or {"beard": "#3a2418", "beard_white": "#eeeae2", "beard_grey": "#a8a29a"}[kind])
        pts = []
        for i in range(25):                    # jaw from cheek to cheek, round chin
            a = math.pi * (1.05 + 0.9 * i / 24)
            pts.append((0.78 * math.cos(a), -0.12 + 0.86 * math.sin(a)))
        inner = []
        for i in range(25):
            a = math.pi * (1.95 - 0.9 * i / 24)
            inner.append((0.55 * math.cos(a), -0.2 + 0.32 * math.sin(a)))
        fg.poly(d, pts + inner, col)
        # moustache over the lip
        for s in (-1, 1):
            fg.poly(d, [(0.0, fg.MZ + 0.1), (s * 0.26, fg.MZ + 0.05), (s * 0.3, fg.MZ - 0.02), (s * 0.04, fg.MZ + 0.05)], col)
            fg.stroke(d, [(0.0, fg.MZ + 0.1), (s * 0.26, fg.MZ + 0.05), (s * 0.3, fg.MZ - 0.02)], 0.025)
        cut = fg.new()                          # keep the mouth area open
        cd = ImageDraw.Draw(cut)
        fg.ellipse(cd, 0, fg.MZ - 0.06, 0.24, 0.11, fill=(255, 255, 255, 255))
        im = Image.composite(Image.new("RGBA", im.size, (0, 0, 0, 0)), im, cut.split()[3])
    elif kind == "mustache_wide":
        col = rgba(color or "#4a3424")
        for s in (-1, 1):
            pts = [(0.0, fg.MZ + 0.13), (s * 0.16, fg.MZ + 0.16), (s * 0.34, fg.MZ + 0.08), (s * 0.4, fg.MZ - 0.04),
                   (s * 0.3, fg.MZ + 0.0), (s * 0.12, fg.MZ + 0.05), (0.0, fg.MZ + 0.06)]
            fg.poly(d, pts, col)
            fg.stroke(d, pts, 0.025)
    elif kind == "stubble":
        rnd = random.Random(4)
        for _ in range(260):
            a = rnd.uniform(math.pi * 1.08, math.pi * 1.92)
            r = rnd.uniform(0.55, 0.84)
            x, z = r * math.cos(a), -0.1 + r * math.sin(a) * 0.95
            if abs(x) < 0.26 and abs(z - fg.MZ) < 0.12:
                continue
            fg.ellipse(d, x, z, 0.008, 0.008, fill=(60, 40, 40, 95))
    elif kind == "wrinkles":
        for z in (0.55, 0.47):
            fg.stroke(d, fg.bez((-0.3, z), (0, z + 0.03), (0.3, z)), 0.018, taper=True)
        for s in (-1, 1):
            for k in (-1, 0, 1):
                x0 = s * (fg.EX + 0.15)
                fg.stroke(d, [(x0, fg.EZ + 0.02 * k), (x0 + s * 0.08, fg.EZ + 0.05 * k)], 0.014)
    elif kind == "freckles":
        rnd = random.Random(7)
        for s in (-1, 1):
            for _ in range(9):
                fg.ellipse(d, s * rnd.uniform(0.25, 0.55), rnd.uniform(-0.25, -0.08), 0.014, 0.014, fill=(160, 90, 60, 200))
    elif kind == "blush":
        for s in (-1, 1):
            fg.ellipse(d, s * 0.42, -0.2, 0.1, 0.05, fill=(255, 150, 160, 110))
    elif kind == "beauty_mark":
        fg.ellipse(d, 0.3, fg.MZ + 0.12, 0.025, 0.025)
    elif kind == "smudge":
        for (x, z) in ((-0.45, -0.3), (0.5, 0.35)):
            fg.ellipse(d, x, z, 0.09, 0.04, fill=(70, 55, 50, 120))
    elif kind == "scar":
        fg.stroke(d, [(0.42, 0.3), (0.55, 0.05)], 0.02)
        for t in (0.3, 0.55, 0.8):
            x, z = 0.42 + 0.13 * t, 0.3 - 0.25 * t
            fg.stroke(d, [(x - 0.04, z - 0.01), (x + 0.04, z + 0.01)], 0.012)
    return im


def build_face(lib_id, face):
    out = os.path.join(GEN, lib_id, "face")
    os.makedirs(out, exist_ok=True)
    lash = face.get("lash", False)
    for st in ("open", "half", "wide", "closed", "happy", "squint", "sad"):
        for lk, lv in (("", 0.0), ("_L", -1.0), ("_R", 1.0)):
            if lk and st not in ("open", "half"):
                continue
            im = fg.eyes(st, lv, lash)
            if face.get("eye_whites") and st in ("open", "wide", "sad"):     # dark skin: a white behind the pupil
                wh = fg.new()
                wd = ImageDraw.Draw(wh)
                k = 1.32 if st == "wide" else 1.0
                for s in (-1, 1):
                    fg.ellipse(wd, s * fg.EX + lv * 0.05, fg.EZ + 0.01, fg.ERX * 1.55 * k, fg.ERZ * 1.3 * k, fill=(252, 249, 240, 255))
                wh.alpha_composite(im)
                im = wh
            fg.save(im, out, f"eyes_{st}{lk}")
    for st in ("neutral", "raised", "angry", "sad", "cocky", "flat"):
        fg.save(fg.brows(st, face.get("brow_thick", 0.09), 0.0, face.get("brow_len", 0.25)), out, f"brows_{st}")
    for st in ("smirk", "neutral", "smile", "frown", "grin", "talk_A", "talk_E", "talk_O", "shock", "shout", "grit"):
        fg.save(fg.mouth(st, face.get("mouth_w", 1.2)), out, f"mouth_{st}")
    for e in ("none", "sweat"):
        fg.save(fg.extra("none"), out, f"extra_{e}")
    for e in ("blush", "domino", "domino_pink"):
        fg.save(fg.extra(e), out, f"extra_{e}")
    lib = fg.new()
    for k in face.get("decals", []):
        lib.alpha_composite(decal(k, face.get("beard_color")))
    fg.save(lib, out, "extra_lib")


# ------------------------------------------------------------------ hair maps
HAIRLINES = {
    "short": [(0.25, 45.0), (0.12, 36.0), (0.38, 36.0), (0.0, 30.0), (0.5, 30.0), (0.75, 6.0)],
    "crop": [(0.25, 95.0), (0.135, 36.0), (0.365, 36.0), (0.0, 27.0), (0.5, 27.0), (0.62, 12.0), (0.88, 12.0), (0.75, 4.0)],
    "slick": [(0.25, 62.0), (0.13, 42.0), (0.37, 42.0), (0.0, 26.0), (0.5, 26.0), (0.75, 2.0)],
    "low_back": [(0.25, 95.0), (0.13, 40.0), (0.37, 40.0), (0.0, 22.0), (0.5, 22.0), (0.75, -8.0)],
}


def build_hair(lib_id, h):
    preset = h.get("map")
    if not preset:
        return
    out = os.path.join(GEN, lib_id, "face")
    os.makedirs(out, exist_ok=True)
    if preset == "fringe":                     # bald top, a horseshoe fringe round the back that tapers at the temples
        line = fg._interp([(0.25, 95.0), (0.15, 95.0), (0.35, 95.0), (0.11, 9.0), (0.39, 9.0), (0.0, 9.0), (0.5, 9.0), (0.75, 3.0)])
        top = fg._interp([(0.25, 0.0), (0.12, 9.0), (0.38, 9.0), (0.0, 30.0), (0.5, 30.0), (0.75, 26.0)])
        fg.hair_map(out, line, rgba(h.get("color", "#3a2418")), top=None)
        import numpy as np
        p = os.path.join(out, "hair.png")
        im = np.array(Image.open(p).convert("RGBA"))
        Hh, Ww = im.shape[:2]
        ys = np.arange(Hh)[:, None]
        us = (np.arange(Ww) + 0.5) / Ww
        tl = np.array([max(top(u), line(u)) for u in us])
        ytop = (0.5 - tl / 180.0) * Hh
        im[ys < ytop[None, :]] = 0                      # bald above the fringe's top edge
        res = Image.fromarray(im)
        d = ImageDraw.Draw(res)
        seg = []
        for i, u in enumerate(us):                       # ink along the top edge only where there is hair under it
            if top(u) > line(u) + 1.5:
                seg.append((i, ytop[i]))
            elif len(seg) > 1:
                d.line(seg, fill=fg.INK, width=10, joint="curve")
                seg = []
            else:
                seg = []
        if len(seg) > 1:
            d.line(seg, fill=fg.INK, width=10, joint="curve")
        res.save(p)
    else:
        fg.hair_map(out, fg._interp(HAIRLINES[preset]), rgba(h.get("color", "#3a2418")))


# ------------------------------------------------------------------ clothing fronts (composable features)
def front(lib_id, o, skin):
    S = tg.S
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    P, line = tg.P, tg.line
    W = 8
    base = rgba(o.get("color", "#cccccc"))
    bottom_z = o.get("bottom_z", -0.64)
    if o.get("tank"):                          # tank straps over the shoulders (the body colour is the tank)
        for s in (-1, 1):
            line(d, [(s * 0.3, 1.0), (s * 0.22, 0.62)], W)
        line(d, [(-0.22, 0.62), (0.0, 0.5), (0.22, 0.62)], W)
    if o.get("inner"):                         # open shirt / jacket: the inner layer in the V
        inner = rgba(o["inner"])
        d.polygon([P(-0.34, 1.0), P(0.34, 1.0), P(0.0, 0.2)], fill=inner)
    if o.get("lapels"):                        # jacket lapels (suit, blazer)
        lap = rgba(o["lapels"]) if isinstance(o["lapels"], str) else base
        for s in (-1, 1):
            d.polygon([P(s * 0.34, 1.0), P(s * 0.6, 0.92), P(s * 0.26, 0.42), P(s * 0.0, 0.2)], fill=darker(lap, 0.92))
            line(d, [(s * 0.34, 1.0), (s * 0.6, 0.92), (s * 0.26, 0.42), (s * 0.0, 0.2)], W)
        line(d, [(0.0, 0.2), (0.0, bottom_z)], 6)
        for z in (-0.05, -0.32):
            cx, cy = P(0.08, z)
            d.ellipse([cx - 11, cy - 11, cx + 11, cy + 11], fill=darker(base, 0.7), outline=tg.INK, width=4)
    if o.get("collar") == "camp":
        cc = rgba(o.get("collar_color", o.get("inner", "#f6efe0")))
        for s in (-1, 1):
            d.polygon([P(s * 0.34, 1.0), P(s * 0.04, 0.3), P(s * 0.14, 0.64), P(s * 0.6, 0.86)], fill=cc)
            line(d, [(s * 0.34, 1.0), (s * 0.04, 0.3), (s * 0.14, 0.64), (s * 0.6, 0.86), (s * 0.34, 1.0)], W)
    elif o.get("collar") in ("shirt", "polo"):
        cc = rgba(o.get("collar_color", o.get("color")))
        for s in (-1, 1):
            d.polygon([P(s * 0.02, 0.95), P(s * 0.38, 1.0), P(s * 0.3, 0.7)], fill=darker(cc, 0.95))
            line(d, [(s * 0.02, 0.95), (s * 0.38, 1.0), (s * 0.3, 0.7), (s * 0.02, 0.95)], 7)
    elif o.get("collar") == "round":           # a rounded "peter pan" collar
        cc = rgba(o.get("collar_color", "#fbf8f1"))
        for s in (-1, 1):
            d.chord([*P(s * 0.02 - (0.36 if s > 0 else 0), 1.08), *P(s * 0.02 + (0.36 if s < 0 else 0), 0.62)], 180, 360,
                    fill=cc, outline=tg.INK, width=7)
    if o.get("placket"):
        line(d, [(0, 0.92), (0, bottom_z + 0.06)], 6)
        for z in (0.7, 0.4, 0.1, -0.2, -0.45):
            if z > bottom_z + 0.08:
                cx, cy = P(0.06, z)
                d.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=darker(base, 0.65))
    if o.get("pockets"):
        for s in (-1, 1):
            x0 = s * 0.44
            d.rectangle([*P(x0 - 0.16, 0.48), *P(x0 + 0.16, 0.12)], outline=tg.INK, width=6)
            line(d, [(x0 - 0.16, 0.48), (x0, 0.38), (x0 + 0.16, 0.48)], 6)
    if o.get("pocket_square"):
        cx, cy = P(0.42, 0.42)
        d.polygon([P(0.34, 0.38), P(0.5, 0.38), P(0.44, 0.52), P(0.38, 0.5)], fill=rgba(o["pocket_square"]))
        line(d, [(0.3, 0.38), (0.56, 0.38)], 6)
    if o.get("apron"):
        ap = rgba(o["apron"])
        top_z = o.get("apron_top", 0.1)
        d.polygon([P(-0.56, top_z), P(0.56, top_z), P(0.7, -0.95), P(-0.7, -0.95)], fill=ap)
        line(d, [(-0.56, top_z), (0.56, top_z), (0.7, -0.95), (-0.7, -0.95), (-0.56, top_z)], W)
        d.rectangle([*P(-0.34, -0.3), *P(0.34, -0.62)], outline=tg.INK, width=6)
        line(d, [(0, -0.3), (0, -0.62)], 5)
        for s in (-1, 1):
            line(d, [(s * 0.56, top_z), (s * 0.9, top_z + 0.04)], 6)
    if o.get("midriff"):                       # crop top: a band of skin above the bottom
        z0, z1 = o["midriff"]
        d.rectangle([*P(-1, z0), *P(1, z1)], fill=rgba(skin))
        line(d, [(-1, z0), (1, z0)], W)
        cx, cy = P(0.0, (z0 + z1) / 2)
        d.ellipse([cx - 7, cy - 9, cx + 7, cy + 9], fill=darker(rgba(skin), 0.6))
    if o.get("belt_band"):
        bb = rgba(o["belt_band"])
        d.rectangle([*P(-1, bottom_z + 0.12), *P(1, bottom_z)], fill=bb)
        d.rectangle([*P(-0.09, bottom_z + 0.11), *P(0.09, bottom_z + 0.01)], fill=(214, 186, 92, 255), outline=tg.INK, width=4)
    if o.get("grease"):
        rnd = random.Random(3)
        for _ in range(5):
            x, z = rnd.uniform(-0.6, 0.6), rnd.uniform(-0.5, 0.6)
            cx, cy = P(x, z)
            d.ellipse([cx - 22, cy - 9, cx + 22, cy + 9], fill=(60, 50, 50, 90))
    if o.get("hoodie"):                        # a kangaroo pocket + drawstrings
        hc = darker(base, 0.88)
        d.rounded_rectangle([*P(-0.48, -0.05), *P(0.48, -0.48)], radius=30, fill=hc, outline=tg.INK, width=6)
        for s in (-1, 1):
            line(d, [(s * 0.12, 0.98), (s * 0.14, 0.62)], 5)
            cx, cy = P(s * 0.14, 0.6)
            d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=(250, 248, 240, 255), outline=tg.INK, width=3)
    if o.get("zip"):
        line(d, [(0.0, 0.98), (0.0, bottom_z + 0.04)], 6)
        cx, cy = P(0.04, 0.72)
        d.rectangle([cx - 8, cy - 18, cx + 8, cy + 18], fill=(200, 200, 210, 255), outline=tg.INK, width=3)
    if o.get("side_stripe"):                   # one piping stripe down each side (never three)
        sc = rgba(o["side_stripe"])
        for s in (-1, 1):
            d.rectangle([*P(s * 0.7 - 0.05, 0.9), *P(s * 0.7 + 0.05, bottom_z)], fill=sc)
    if o.get("panels"):                        # racing jacket: contrasting shoulder panels
        pc = rgba(o["panels"])
        for s in (-1, 1):
            d.polygon([P(s * 0.25, 1.0), P(s * 1.0, 1.0), P(s * 1.0, 0.5), P(s * 0.35, 0.72)], fill=pc)
            line(d, [(s * 0.25, 1.0), (s * 0.35, 0.72), (s * 1.0, 0.5)], 6)
    if o.get("vest"):                          # a vest over the shirt (open V + buttons)
        vc = rgba(o["vest"])
        for s in (-1, 1):
            d.polygon([P(s * 0.08, 0.6), P(s * 0.5, 0.98), P(s * 1.0, 0.98), P(s * 1.0, bottom_z), P(s * 0.08, bottom_z)], fill=vc)
            line(d, [(s * 0.08, 0.6), (s * 0.5, 0.98)], 6)
        line(d, [(0.0, 0.58), (0.0, bottom_z)], 5)
        for z in (0.35, 0.05, -0.25):
            cx, cy = P(0.06, z)
            d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=darker(vc, 0.6))
    if o.get("tie"):
        tc = rgba(o["tie"])
        d.polygon([P(-0.05, 0.9), P(0.05, 0.9), P(0.1, -0.2), P(0.0, -0.35), P(-0.1, -0.2)], fill=tc)
        line(d, [(-0.05, 0.9), (-0.1, -0.2), (0.0, -0.35), (0.1, -0.2), (0.05, 0.9)], 5)
    if o.get("hi_vis"):                        # a high-visibility vest: two reflective bands
        hv = rgba(o["hi_vis"])
        for s in (-1, 1):
            d.polygon([P(s * 0.1, 0.7), P(s * 0.45, 1.0), P(s * 1.0, 1.0), P(s * 1.0, bottom_z), P(s * 0.1, bottom_z)], fill=hv)
        for z in (0.2, -0.25):
            d.rectangle([*P(-1, z + 0.06), *P(1, z - 0.06)], fill=(232, 236, 240, 255))
            line(d, [(-1, z + 0.06), (1, z + 0.06)], 3)
    if o.get("scrubs"):                        # a V neck + a chest pocket
        line(d, [(-0.25, 0.98), (0.0, 0.62), (0.25, 0.98)], 7)
        d.rectangle([*P(-0.55, 0.45), *P(-0.25, 0.18)], outline=tg.INK, width=5)
    if o.get("bib"):                           # bib overalls: the bib, two straps, two buttons
        bb = rgba(o["bib"])
        d.rectangle([*P(-0.42, 0.45), *P(0.42, bottom_z)], fill=bb)
        line(d, [(-0.42, 0.45), (0.42, 0.45)], 6)
        for s in (-1, 1):
            d.polygon([P(s * 0.3, 0.45), P(s * 0.42, 0.45), P(s * 0.5, 1.0), P(s * 0.38, 1.0)], fill=bb)
            cx, cy = P(s * 0.34, 0.4)
            d.ellipse([cx - 11, cy - 11, cx + 11, cy + 11], fill=(214, 186, 92, 255), outline=tg.INK, width=3)
        d.rectangle([*P(-0.22, 0.25), *P(0.22, 0.0)], outline=tg.INK, width=5)
        if not o.get("bottom"):
            o = dict(o, bottom=o["bib"])
    if o.get("cardigan"):
        cc = rgba(o["cardigan"])
        for s in (-1, 1):
            d.polygon([P(s * 0.06, 0.95), P(s * 0.45, 1.0), P(s * 1.0, 1.0), P(s * 1.0, bottom_z), P(s * 0.06, bottom_z)], fill=cc)
            line(d, [(s * 0.06, 0.95), (s * 0.06, bottom_z)], 5)
        for z in (0.5, 0.15, -0.2):
            cx, cy = P(0.1, z)
            d.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=darker(cc, 0.6))
    if o.get("bottom"):
        bc = rgba(o["bottom"])
        d.rectangle([*P(-1, bottom_z), *P(1, -1)], fill=bc)
        line(d, [(-1, bottom_z), (1, bottom_z)], W)
        if o.get("bottom_fly", True):
            line(d, [(0.0, bottom_z - 0.08), (0.0, -1.0)], 5)
        if o.get("cargo"):
            for s in (-1, 1):
                d.rectangle([*P(s * 0.62 - 0.14, bottom_z - 0.08), *P(s * 0.62 + 0.14, -0.98)], outline=tg.INK, width=5)
    out = os.path.join(GEN, lib_id)
    os.makedirs(out, exist_ok=True)
    im.save(os.path.join(out, "front.png"))


def prints(lib_id, o):
    kind = o.get("print")
    if not kind:
        return
    out = os.path.join(GEN, lib_id, "print")
    if kind == "palm":
        tg.palm_print(rgba(o.get("color")), rgba(o.get("print_a", "#ec7070")), rgba(o.get("print_b", "#fac460")), out)
    elif kind == "denim":
        tg.denim(rgba(o.get("color")), out)
    elif kind in ("argyle", "floral", "sequins"):
        s = 512
        im = Image.new("RGBA", (s, s), rgba(o.get("color")))
        d = ImageDraw.Draw(im)
        a = rgba(o.get("print_a", "#fbf6ee"))
        b = rgba(o.get("print_b", "#ff6f91"))
        if kind == "argyle":
            for i in range(0, s + 128, 128):
                for j in range(0, s + 128, 128):
                    d.polygon([(j, i - 64), (j + 64, i), (j, i + 64), (j - 64, i)], fill=a if ((i + j) // 128) % 2 else b)
            for i in range(-s, s, 64):
                d.line([(i, 0), (i + s, s)], fill=(250, 250, 250, 160), width=3)
                d.line([(i + s, 0), (i, s)], fill=(250, 250, 250, 160), width=3)
        elif kind == "floral":
            import random as _r
            rr = _r.Random(5)
            for _ in range(26):
                x, y = rr.uniform(0, s), rr.uniform(0, s)
                for k in range(5):
                    ang = k / 5 * 6.283
                    d.ellipse([x + 18 * math.cos(ang) - 14, y + 18 * math.sin(ang) - 14, x + 18 * math.cos(ang) + 14,
                               y + 18 * math.sin(ang) + 14], fill=a)
                d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=b)
        else:
            for i in range(0, s, 24):
                for j in range(0, s, 24):
                    off = 12 if (i // 24) % 2 else 0
                    d.ellipse([j + off - 8, i - 8, j + off + 8, i + 8], fill=a if (i + j) % 48 else b)
        im.save(out + ".png")
    elif kind in ("stripes", "dots", "check"):
        s = 512
        im = Image.new("RGBA", (s, s), rgba(o.get("color")))
        d = ImageDraw.Draw(im)
        a = rgba(o.get("print_a", "#fbf6ee"))
        if kind == "stripes":
            for i in range(0, s, 64):
                d.rectangle([0, i, s, i + 26], fill=a)
        elif kind == "dots":
            for i in range(0, s, 64):
                for j in range(0, s, 64):
                    off = 32 if (i // 64) % 2 else 0
                    d.ellipse([j + off - 9, i - 9, j + off + 9, i + 9], fill=a)
        else:
            for i in range(0, s, 64):
                d.rectangle([i, 0, i + 26, s], fill=a[:3] + (120,))
                d.rectangle([0, i, s, i + 26], fill=a[:3] + (120,))
        im.save(out + ".png")


def build(lib_id):
    with open(os.path.join(CAST, lib_id + ".json"), encoding="utf-8") as fh:
        j = json.load(fh)
    build_face(lib_id, j.get("face", {}))
    build_hair(lib_id, j.get("hair", {}))
    front(lib_id, j.get("outfit", {}), j.get("skin", "#fbf8f1"))
    prints(lib_id, j.get("outfit", {}))
    print("gen", lib_id)


if __name__ == "__main__":
    want = sys.argv[1:] or sorted(f[:-5] for f in os.listdir(CAST) if f.endswith(".json"))
    for i in want:
        build(i)
