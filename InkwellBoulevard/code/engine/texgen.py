# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Mr Miro
"""Clothing and sign textures (run with the project venv: python -I engine/texgen.py). Our own designs only.

Body textures: <name>_front.png is the front detail layer (projected on the front of the bean, transparent elsewhere),
<name>_print.png is an all-over tiling print. Coordinates of the front layer: x,z in [-1,1] of the bean's local
unit size (x right, z up)."""
import math
import os
import random

from PIL import Image, ImageDraw

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "tex")
INK = (42, 12, 34, 255)
S = 1024


def P(x, z, s=S):
    return ((0.5 + x / 2) * s, (0.5 - z / 2) * s)


def save(im, name, size=None):
    os.makedirs(OUT, exist_ok=True)
    if size:
        im = im.resize(size, Image.LANCZOS)
    im.save(os.path.join(OUT, name + ".png"))


def line(d, pts, w, fill=INK):
    px = [P(*p) for p in pts]
    d.line(px, fill=fill, width=int(w), joint="curve")
    for p in (px[0], px[-1]):
        d.ellipse([p[0] - w / 2, p[1] - w / 2, p[0] + w / 2, p[1] + w / 2], fill=fill)


def palm_print(bg, leaf, leaf2, name, seed=4):
    """Tiling palm-leaf print for a bowling shirt."""
    random.seed(seed)
    s = 1024
    im = Image.new("RGBA", (s, s), bg)
    d = ImageDraw.Draw(im)
    for k in range(14):
        cx, cy = random.uniform(0, s), random.uniform(0, s)
        ang = random.uniform(0, 2 * math.pi)
        col = leaf if k % 3 else leaf2
        for dx in (-s, 0, s):
            for dy in (-s, 0, s):
                x0, y0 = cx + dx, cy + dy
                # a frond: a spine and 9 blades
                L = 170
                ex, ey = x0 + L * math.cos(ang), y0 + L * math.sin(ang)
                d.line([(x0, y0), (ex, ey)], fill=col, width=8)
                for j in range(1, 10):
                    t = j / 10
                    px, py = x0 + (ex - x0) * t, y0 + (ey - y0) * t
                    for sgn in (-1, 1):
                        a2 = ang + sgn * (1.0 - 0.25 * t)
                        bl = 70 * (1 - 0.6 * t)
                        qx, qy = px + bl * math.cos(a2), py + bl * math.sin(a2)
                        d.polygon([(px, py), (qx, qy), (px + 14 * math.cos(ang), py + 14 * math.sin(ang))], fill=col)
    save(im, name)


def denim(bg, name, seam=(0, 0, 0, 60), seed=2):
    random.seed(seed)
    s = 512
    im = Image.new("RGBA", (s, s), bg)
    d = ImageDraw.Draw(im)
    for i in range(0, s * 2, 6):
        d.line([(i, 0), (i - s, s)], fill=tuple(max(0, c - 14) for c in bg[:3]) + (90,), width=2)
    for _ in range(900):
        x, y = random.uniform(0, s), random.uniform(0, s)
        d.point((x, y), fill=tuple(min(255, c + 25) for c in bg[:3]) + (255,))
    save(im, name)


def ray_front():
    """Bowling shirt front: open camp collar, V showing a white tank + gold chain, button placket, hem band of shorts."""
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    W = 9
    # white tank in the V
    d.polygon([P(-0.36, 0.98), P(0.36, 0.98), P(0.0, 0.22)], fill=(250, 246, 236, 255))
    # gold chain
    pts = [(-0.3 + 0.6 * i / 20, 0.86 - 0.42 * math.sin(math.pi * i / 20)) for i in range(21)]
    for i, (x, z) in enumerate(pts):
        cx, cy = P(x, z)
        d.ellipse([cx - 10, cy - 7, cx + 10, cy + 7], outline=(150, 100, 20, 255), fill=(240, 196, 70, 255), width=3)
    # collar points (cream) over the shirt
    for s in (-1, 1):
        d.polygon([P(s * 0.38, 1.0), P(s * 0.03, 0.24), P(s * 0.12, 0.62), P(s * 0.62, 0.86)], fill=(246, 238, 220, 255))
        line(d, [(s * 0.38, 1.0), (s * 0.03, 0.24), (s * 0.12, 0.62), (s * 0.62, 0.86), (s * 0.38, 1.0)], W)
    # placket + buttons below the V
    line(d, [(0.0, 0.24), (0.0, -0.62)], 7)
    for z in (0.05, -0.2, -0.45):
        cx, cy = P(0.06, z)
        d.ellipse([cx - 11, cy - 11, cx + 11, cy + 11], fill=(246, 238, 220, 255), outline=INK, width=4)
    # shirt hem + shorts band
    d.rectangle([*P(-1, -0.66), *P(1, -1)], fill=(222, 200, 156, 255))
    line(d, [(-1, -0.66), (1, -0.66)], W)
    line(d, [(0.0, -0.75), (0.0, -1.0)], 5)
    save(im, "ray_front")


def nova_front():
    """Oversized pink denim jacket: open front over a white crop top, stitched pockets, light denim shorts band."""
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    W = 8
    # white crop top in the opening
    d.polygon([P(-0.22, 1.0), P(0.22, 1.0), P(0.17, -0.38), P(-0.17, -0.38)], fill=(252, 250, 246, 255))
    # skin gap? (no: figures have no skin on the body) -> shorts band starts under the top
    # jacket lapels
    for s in (-1, 1):
        d.polygon([P(s * 0.22, 1.0), P(s * 0.46, 0.98), P(s * 0.3, 0.45), P(s * 0.18, 0.2)], fill=(236, 130, 172, 255))
        line(d, [(s * 0.22, 1.0), (s * 0.18, 0.2), (s * 0.17, -0.6)], W)
        line(d, [(s * 0.46, 0.98), (s * 0.3, 0.45), (s * 0.18, 0.2)], W)
        # chest pocket with flap + stitching
        x0 = s * 0.48
        d.rectangle([*P(x0 - 0.13, 0.32), *P(x0 + 0.13, 0.08)], outline=INK, width=6)
        line(d, [(x0 - 0.13, 0.32), (x0, 0.24), (x0 + 0.13, 0.32)], 6)
        for i in range(10):
            xx = x0 - 0.11 + 0.022 * i
            d.line([P(xx, 0.1), P(xx + 0.011, 0.1)], fill=(255, 235, 245, 255), width=4)
        # buttons
        cx, cy = P(s * 0.3, -0.25)
        d.ellipse([cx - 12, cy - 12, cx + 12, cy + 12], fill=(220, 220, 230, 255), outline=INK, width=4)
    # waistband seam of the jacket
    for i in range(30):
        x = -1 + i / 14.5
        d.line([P(x, -0.52), P(x + 0.03, -0.52)], fill=(255, 225, 240, 255), width=5)
    # shorts band under the jacket hem
    d.rectangle([*P(-1, -0.72), *P(1, -1)], fill=(150, 192, 232, 255))
    line(d, [(-1, -0.72), (1, -0.72)], W)
    save(im, "nova_front")


def clerk_front():
    """Short-sleeve shop polo with a name tag and an apron."""
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # polo collar
    for s in (-1, 1):
        d.polygon([P(s * 0.02, 0.95), P(s * 0.36, 1.0), P(s * 0.3, 0.72)], fill=(240, 240, 232, 255))
        line(d, [(s * 0.02, 0.95), (s * 0.36, 1.0), (s * 0.3, 0.72), (s * 0.02, 0.95)], 7)
    line(d, [(0, 0.95), (0, 0.55)], 6)
    # apron
    d.polygon([P(-0.62, 0.42), P(0.62, 0.42), P(0.78, -1.0), P(-0.78, -1.0)], fill=(214, 92, 70, 255))
    line(d, [(-0.62, 0.42), (0.62, 0.42), (0.78, -1.0)], 8)
    line(d, [(-0.62, 0.42), (-0.78, -1.0)], 8)
    line(d, [(-0.62, 0.42), (-0.4, 0.95)], 8)
    line(d, [(0.62, 0.42), (0.4, 0.95)], 8)
    # apron pocket
    d.rectangle([*P(-0.4, -0.15), *P(0.4, -0.55)], outline=INK, width=6)
    line(d, [(0, -0.15), (0, -0.55)], 5)
    # name tag (blank: no words needed)
    d.rounded_rectangle([*P(0.18, 0.72), *P(0.5, 0.56)], radius=8, fill=(250, 250, 245, 255), outline=INK, width=4)
    d.rectangle([*P(0.22, 0.66), *P(0.46, 0.63)], fill=(60, 60, 90, 255))
    save(im, "clerk_front")


def cop_front():
    """Generic navy uniform shirt: no insignia, no badge, no lettering. Pockets, placket, belt."""
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for s in (-1, 1):
        d.polygon([P(s * 0.02, 0.95), P(s * 0.4, 1.0), P(s * 0.3, 0.68)], fill=(52, 66, 112, 255))
        line(d, [(s * 0.02, 0.95), (s * 0.4, 1.0), (s * 0.3, 0.68), (s * 0.02, 0.95)], 7)
        x0 = s * 0.42
        d.rectangle([*P(x0 - 0.16, 0.48), *P(x0 + 0.16, 0.12)], outline=INK, width=6)
        line(d, [(x0 - 0.16, 0.48), (x0, 0.38), (x0 + 0.16, 0.48)], 6)
    line(d, [(0, 0.95), (0, -0.55)], 6)
    for z in (0.7, 0.35, 0.0, -0.35):
        cx, cy = P(0.06, z)
        d.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=(30, 36, 60, 255))
    d.rectangle([*P(-1, -0.58), *P(1, -0.76)], fill=(34, 30, 36, 255))
    d.rectangle([*P(-0.1, -0.6), *P(0.1, -0.74)], fill=(190, 190, 200, 255), outline=INK, width=4)
    d.rectangle([*P(-1, -0.76), *P(1, -1)], fill=(36, 44, 78, 255))
    save(im, "cop_front")


def extra_front(name, top, shorts, tank=True):
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if tank:
        for s in (-1, 1):
            line(d, [(s * 0.25, 1.0), (s * 0.18, 0.7)], 8)
        d.chord([*P(-0.3, 1.2), *P(0.3, 0.6)], 0, 180, fill=(0, 0, 0, 0))
    d.rectangle([*P(-1, -0.64), *P(1, -1)], fill=shorts)
    line(d, [(-1, -0.64), (1, -0.64)], 8)
    save(im, name)


def curls(name, bg, line_col, seed=7):
    """Curl strokes for big curly hair (tiling)."""
    random.seed(seed)
    s = 512
    im = Image.new("RGBA", (s, s), bg)
    d = ImageDraw.Draw(im)
    for _ in range(40):
        x, y = random.uniform(0, s), random.uniform(0, s)
        r = random.uniform(18, 34)
        a0 = random.uniform(0, 360)
        for dx in (-s, 0, s):
            for dy in (-s, 0, s):
                d.arc([x + dx - r, y + dy - r, x + dx + r, y + dy + r], a0, a0 + 230, fill=line_col, width=6)
    save(im, name)


def build():
    palm_print((150, 224, 200, 255), (236, 112, 112, 255), (250, 196, 96, 255), "ray_print")
    denim((238, 140, 182, 255), "nova_print")
    denim((48, 62, 108, 255), "cop_print", seed=5)
    ray_front()
    nova_front()
    clerk_front()
    cop_front()
    extra_front("extra1_front", (255, 120, 160, 255), (60, 140, 200, 255))
    extra_front("extra2_front", (250, 220, 90, 255), (240, 240, 235, 255))
    extra_front("extra3_front", (120, 200, 230, 255), (230, 120, 90, 255))
    curls("nova_curls", (74, 40, 30, 255), (40, 18, 14, 255))
    print("tex ->", os.path.normpath(OUT))


if __name__ == "__main__":
    build()


# ------------------------------------------------------------------ phone screens (our own simple UI; big type)
def _font(sz, w="ExtraBold"):
    from PIL import ImageFont
    return ImageFont.truetype(os.path.join(os.path.dirname(OUT), "fonts", f"Montserrat-{w}.ttf"), sz)


def _heart(d, cx, cy, s, fill):
    pts = []
    for i in range(40):
        t = 2 * math.pi * i / 40
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((cx + x / 17 * s, cy - y / 17 * s))
    d.polygon(pts, fill=fill)


def _moon(d, cx, cy, r, fill, bg):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fill)
    d.ellipse([cx - r + r * 0.55, cy - r - r * 0.2, cx + r + r * 0.55, cy + r - r * 0.2], fill=bg)


def phone_screens():
    W, H = 600, 1300
    pink, grey, white, dark = (255, 112, 150), (232, 232, 238), (255, 255, 255), (30, 24, 40)

    def base(title, bg=(250, 247, 244)):
        im = Image.new("RGB", (W, H), bg)
        d = ImageDraw.Draw(im)
        d.rectangle([0, 0, W, 190], fill=(255, 255, 255))
        d.ellipse([40, 70, 130, 160], fill=(255, 190, 210))
        d.text((155, 88), title, fill=dark, font=_font(58))
        d.line([0, 190, W, 190], fill=(220, 215, 220), width=3)
        return im, d

    def bubble(d, y, text, mine, hearts=0, moon=False, size=68):
        f = _font(size)
        tw = d.textlength(text, font=f) + (80 if hearts or moon else 0)
        x0 = W - 40 - tw - 70 if mine else 40
        x1 = x0 + tw + 70
        bh = int(size * 1.9)
        d.rounded_rectangle([x0, y, x1, y + bh], radius=bh // 2 - 8, fill=pink if mine else grey)
        d.text((x0 + 35, y + int(size * 0.38)), text, fill=white if mine else dark, font=f)
        if hearts:
            _heart(d, x1 - 62, y + bh // 2, 34, white if mine else pink)
        if moon:
            _moon(d, x1 - 58, y + bh // 2, 24, (255, 236, 150), pink if mine else grey)
        return y + bh + 30

    # Nova texting Ray (day)
    im, d = base("Ray")
    y = bubble(d, 260, "where u at?", False)
    y = bubble(d, y, "on my way", True, hearts=1)
    y = bubble(d, y, "date night!!", True)
    im.save(os.path.join(OUT, "phone_text.png"))
    # Ray calling Nova
    im = Image.new("RGB", (W, H), (36, 30, 52))
    d = ImageDraw.Draw(im)
    d.ellipse([170, 230, 430, 490], fill=(255, 150, 185))
    d.text((W / 2, 580), "Nova", fill=white, font=_font(96), anchor="mm")
    d.text((W / 2, 690), "calling...", fill=(200, 196, 220), font=_font(54, "ExtraBold"), anchor="mm")
    d.ellipse([90, 1020, 250, 1180], fill=(240, 70, 80))
    d.ellipse([350, 1020, 510, 1180], fill=(70, 200, 110))
    _heart(d, W / 2, 360, 70, white)
    im.save(os.path.join(OUT, "phone_call.png"))
    # Nova sends goodnight (night theme)
    # (her own sent bubble on the right, under his earlier grey one: the "Read" receipt is clearly on HER message)
    im, d = base("Ray")
    y = bubble(d, 250, "fun day!!", False, size=50)
    y = bubble(d, y + 10, "goodnight", True, moon=True, size=54)
    im.save(os.path.join(OUT, "phone_gn.png"))
    imt, dt = base("Ray")
    bubble(dt, 250, "fun day!!", False, size=50)
    dt.rounded_rectangle([30, 760, W - 120, 850], radius=44, fill=(255, 255, 255), outline=(220, 214, 224), width=4)
    dt.text((62, 778), "goodnight", fill=dark, font=_font(48, "ExtraBold"))
    _moon(dt, 352, 805, 20, (255, 214, 110), (255, 255, 255))
    dt.ellipse([W - 104, 762, W - 18, 848], fill=pink)
    dt.polygon([(W - 78, 790), (W - 40, 805), (W - 78, 820)], fill=white)
    dt.rectangle([0, 880, W, H], fill=(214, 210, 222))
    for r_ in range(3):
        for c_ in range(10 - r_):
            x_ = 14 + c_ * 58 + r_ * 29
            y_ = 905 + r_ * 112
            dt.rounded_rectangle([x_, y_, x_ + 50, y_ + 92], radius=10, fill=(252, 251, 254))
    dt.rounded_rectangle([150, 1245, 450, 1290], radius=12, fill=(252, 251, 254))
    imt.save(os.path.join(OUT, "phone_gn_typing.png"))
    im2 = im.copy()
    d2 = ImageDraw.Draw(im2)
    rc = (70, 120, 230)
    d2.text((W - 120, y + 2), "Read", fill=rc, font=_font(54, "ExtraBold"), anchor="ra")
    for dx in (0, 22):                                   # double check mark
        x = W - 104 + dx
        d2.line([(x, y + 36), (x + 12, y + 50), (x + 34, y + 18)], fill=rc, width=7)
    im2.save(os.path.join(OUT, "phone_gn_read.png"))
    # Ray's phone lights up on the table: a lock screen with the notification
    im = Image.new("RGB", (W, H), (28, 34, 70))
    d = ImageDraw.Draw(im)
    d.text((W / 2, 260), "11:42", fill=white, font=_font(150), anchor="mm")
    d.rounded_rectangle([30, 470, W - 30, 700], radius=40, fill=(250, 248, 252))
    d.text((70, 500), "Nova", fill=dark, font=_font(58))
    d.text((70, 590), "goodnight", fill=dark, font=_font(60, "ExtraBold"))
    _moon(d, W - 100, 620, 30, (255, 200, 60), (250, 248, 252))
    im.save(os.path.join(OUT, "phone_lock.png"))
    # dark screen (phone face down / off)
    Image.new("RGB", (W, H), (14, 14, 20)).save(os.path.join(OUT, "phone_off.png"))


if __name__ == "__main__" and len(__import__("sys").argv) > 1 and __import__("sys").argv[1] == "phone":
    phone_screens()
    print("phone screens done")


def facade():
    """One floor-by-bay tile (3.2 m x 3.2 m): a deco window with frame, sill and a blind; transparent wall around it."""
    S = 256
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([60, 70, 196, 190], fill=(250, 246, 236, 255))
    d.rectangle([70, 80, 186, 180], fill=(52, 86, 118, 255))
    d.rectangle([70, 80, 186, 110], fill=(238, 226, 200, 255))
    d.line([128, 80, 128, 180], fill=(250, 246, 236, 255), width=6)
    d.rectangle([52, 190, 204, 200], fill=(250, 246, 236, 255))
    d.rectangle([0, 236, S, 246], fill=(255, 255, 255, 90))
    im.save(os.path.join(OUT, "facade.png"))


if __name__ == "__main__" and len(__import__("sys").argv) > 1 and __import__("sys").argv[1] == "facade":
    facade()
    print("facade done")
