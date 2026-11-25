# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Mr Miro
"""Face layer textures for the cast (run with the project venv: python -I engine/facegen.py).

The head is a sphere of radius R; a face layer is a square texture covering [-R, R] x [-R, R] of the front view
(u = 0.5 + x / 2R, v = 0.5 + z / 2R). Layers are transparent PNGs: eyes_*, brows_*, mouth_*, extra_*.
Measured placement (test, S08 f1484): eyes ≈0.16 R tall, centres ±0.27 R apart from the middle, at the head centre
height; brows ≈0.27 R above the eyes; mouth ≈0.38 R below the centre. Ink = deep plum.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFilter

S = 2048          # draw size (supersampled), saved at 1024
INK = (42, 12, 34, 255)
TEETH = (250, 248, 240, 255)
TONGUE = (232, 110, 128, 255)
MOUTH_IN = (92, 22, 40, 255)
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "faces")


def P(x, z):
    """face coords in units of R (x right, z up) -> pixel"""
    return ((0.5 + x / 2) * S, (0.5 - z / 2) * S)


def R(v):
    return v / 2 * S


def new():
    return Image.new("RGBA", (S, S), (0, 0, 0, 0))


def save(im, char, name):
    d = os.path.join(OUT, char)
    os.makedirs(d, exist_ok=True)
    im.resize((S // 2, S // 2), Image.LANCZOS).save(os.path.join(d, name + ".png"))


def ellipse(d, cx, cz, rx, rz, fill=INK):
    x0, y0 = P(cx - rx, cz + rz)
    x1, y1 = P(cx + rx, cz - rz)
    d.ellipse([x0, y0, x1, y1], fill=fill)


def stroke(d, pts, w, fill=INK, taper=False):
    """polyline with round joins; w in R units; taper narrows both ends"""
    px = [P(x, z) for x, z in pts]
    n = len(px)
    for i in range(n - 1):
        t0, t1 = i / (n - 1), (i + 1) / (n - 1)
        def wid(t):
            if not taper:
                return w
            return w * (0.35 + 0.65 * math.sin(math.pi * min(max(t, 0.0), 1.0)))
        a, b = px[i], px[i + 1]
        seg = math.hypot(b[0] - a[0], b[1] - a[1])
        steps = max(2, int(seg / max(2.0, R(w) * 0.12)))
        for k in range(steps + 1):
            tt = t0 + (t1 - t0) * k / steps
            x = a[0] + (b[0] - a[0]) * k / steps
            y = a[1] + (b[1] - a[1]) * k / steps
            r = R(wid(tt)) / 2
            d.ellipse([x - r, y - r, x + r, y + r], fill=fill)


def bez(p0, p1, p2, n=16):
    out = []
    for i in range(n + 1):
        t = i / n
        out.append(((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
                    (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]))
    return out


def poly(d, pts, fill):
    d.polygon([P(x, z) for x, z in pts], fill=fill)


# ------------------------------------------------------------------ eyes
EX, EZ = 0.28, 0.04          # eye centre offset
ERX, ERZ = 0.085, 0.118      # eye radii (R units): reference eyes ≈ 9 % of the head width, tall ovals


def eyes(style="open", look=0.0, lash=False, scale=1.0):
    im = new()
    d = ImageDraw.Draw(im)
    rx, rz = ERX * scale, ERZ * scale
    for s in (-1, 1):
        cx = s * EX + look * 0.05
        cz = EZ
        if style == "open":
            ellipse(d, cx, cz, rx, rz)
        elif style == "wide":
            # on model: the same dark oval, bigger, with a catchlight (the ringed white "O" read as another character)
            ellipse(d, cx, cz + rz * 0.1, rx * 1.32, rz * 1.32)
            ellipse(d, cx - rx * 0.4, cz + rz * 0.55, rx * 0.34, rz * 0.3, fill=(255, 255, 255, 255))
        elif style == "half":
            # half-lid: oval with a flat top lid line
            ellipse(d, cx, cz - rz * 0.25, rx * 1.05, rz * 0.75)
            stroke(d, [(cx - rx * 1.6, cz + rz * 0.35), (cx + rx * 1.6, cz + rz * 0.35)], 0.035)
            # erase the top of the oval above the lid
            poly(d, [(cx - rx * 1.4, cz + rz * 0.36 + 0.018), (cx + rx * 1.4, cz + rz * 0.36 + 0.018),
                     (cx + rx * 1.4, cz + rz * 1.4), (cx - rx * 1.4, cz + rz * 1.4)], (0, 0, 0, 0))
            stroke(d, [(cx - rx * 1.6, cz + rz * 0.35), (cx + rx * 1.6, cz + rz * 0.35)], 0.035)
        elif style == "closed":
            stroke(d, bez((cx - rx * 1.5, cz), (cx, cz - rz * 0.9), (cx + rx * 1.5, cz)), 0.035)
        elif style == "happy":
            stroke(d, bez((cx - rx * 1.5, cz - rz * 0.3), (cx, cz + rz * 1.2), (cx + rx * 1.5, cz - rz * 0.3)), 0.04)
        elif style == "squint":
            ellipse(d, cx, cz - rz * 0.1, rx * 1.0, rz * 0.55)
            poly(d, [(cx - rx * 1.6, cz + rz * 0.15 - s * 0.0), (cx + rx * 1.6, cz + rz * 0.15),
                     (cx + rx * 1.6, cz + rz * 1.2), (cx - rx * 1.6, cz + rz * 1.2)], (0, 0, 0, 0))
            stroke(d, [(cx - rx * 1.5, cz + rz * 0.15 + s * 0.02), (cx + rx * 1.5, cz + rz * 0.15 - s * 0.02)], 0.035)
        elif style == "sad":
            ellipse(d, cx, cz - rz * 0.1, rx * 0.95, rz * 0.9)
        if lash and style in ("open", "half", "sad", "squint"):
            ox = cx + s * rx * 0.6
            stroke(d, [(ox, cz + rz * 0.55), (ox + s * 0.05, cz + rz * 0.95)], 0.022)
            stroke(d, [(ox + s * 0.02, cz + rz * 0.25), (ox + s * 0.075, cz + rz * 0.5)], 0.02)
    return im


# ------------------------------------------------------------------ brows
def brows(style="neutral", thick=0.06, arch=0.0, length=0.2):
    im = new()
    d = ImageDraw.Draw(im)
    bz = EZ + 0.29
    for s in (-1, 1):
        cx = s * EX
        inner, outer = cx - s * length / 2, cx + s * length / 2
        if style == "neutral":
            a, b, c = (inner, bz), (cx, bz + 0.03 + arch), (outer, bz - 0.01)
        elif style == "raised":
            a, b, c = (inner, bz + 0.06), (cx, bz + 0.12 + arch), (outer, bz + 0.05)
        elif style == "angry":
            a, b, c = (inner, bz - 0.07), (cx, bz - 0.0), (outer, bz + 0.06)
        elif style == "sad":
            a, b, c = (inner, bz + 0.07), (cx, bz + 0.04), (outer, bz - 0.04)
        elif style == "cocky":        # one up (viewer's right), one flat-down
            if s > 0:
                a, b, c = (inner, bz + 0.05), (cx, bz + 0.12), (outer, bz + 0.06)
            else:
                a, b, c = (inner, bz - 0.035), (cx, bz - 0.01), (outer, bz + 0.0)
        elif style == "flat":
            a, b, c = (inner, bz - 0.02), (cx, bz - 0.01), (outer, bz - 0.02)
        stroke(d, bez(a, b, c), thick, taper=True)
    return im


# ------------------------------------------------------------------ mouths
MZ = -0.38


def mouth(style="smirk", w=1.0, lip=None):
    im = new()
    d = ImageDraw.Draw(im)
    z = MZ
    if style == "smirk":
        stroke(d, bez((-0.13 * w, z + 0.005), (0.02, z - 0.035), (0.15 * w, z + 0.05)), 0.04, taper=True)
    elif style == "neutral":
        stroke(d, [(-0.08 * w, z), (0.08 * w, z)], 0.035)
    elif style == "smile":
        stroke(d, bez((-0.15 * w, z + 0.04), (0.0, z - 0.09), (0.15 * w, z + 0.04)), 0.04, taper=True)
    elif style == "frown":
        stroke(d, bez((-0.12 * w, z - 0.04), (0.0, z + 0.05), (0.12 * w, z - 0.04)), 0.04, taper=True)
    elif style in ("grin", "talk_A", "talk_E", "shout", "talk_O", "shock", "grit"):
        if style == "grin":
            pts = bez((-0.24 * w, z + 0.06), (0.0, z - 0.06), (0.24 * w, z + 0.06)) + bez((0.24 * w, z + 0.06), (0.0, z - 0.32), (-0.24 * w, z + 0.06))
            teeth_top, tongue = True, False
        elif style == "talk_A":
            pts = bez((-0.13 * w, z + 0.03), (0.0, z + 0.01), (0.13 * w, z + 0.03)) + bez((0.13 * w, z + 0.03), (0.0, z - 0.25), (-0.13 * w, z + 0.03))
            teeth_top, tongue = True, True
        elif style == "talk_E":
            pts = bez((-0.16 * w, z + 0.03), (0.0, z + 0.0), (0.16 * w, z + 0.03)) + bez((0.16 * w, z + 0.03), (0.0, z - 0.14), (-0.16 * w, z + 0.03))
            teeth_top, tongue = True, False
        elif style == "talk_O":
            pts = [(0.075 * math.cos(a), z - 0.06 + 0.095 * math.sin(a)) for a in [i / 32 * 2 * math.pi for i in range(32)]]
            teeth_top, tongue = False, True
        elif style == "shock":
            pts = [(0.11 * math.cos(a), z - 0.08 + 0.15 * math.sin(a)) for a in [i / 32 * 2 * math.pi for i in range(32)]]
            teeth_top, tongue = False, True
        elif style == "shout":
            pts = bez((-0.2 * w, z + 0.05), (0.0, z + 0.08), (0.2 * w, z + 0.05)) + bez((0.2 * w, z + 0.05), (0.0, z - 0.36), (-0.2 * w, z + 0.05))
            teeth_top, tongue = True, True
        elif style == "grit":
            pts = [(-0.2 * w, z + 0.05), (0.2 * w, z + 0.05), (0.2 * w, z - 0.1), (-0.2 * w, z - 0.1)]
            teeth_top, tongue = True, False
        mask = Image.new("L", (S, S), 0)
        ImageDraw.Draw(mask).polygon([P(x, zz) for x, zz in pts], fill=255)
        inner = Image.new("RGBA", (S, S), MOUTH_IN)
        layer = new()
        ld = ImageDraw.Draw(layer)
        if tongue:
            ellipse(ld, 0.0, z - 0.2, 0.12, 0.08, fill=TONGUE)
        if teeth_top:
            if style == "grit":
                ld.rectangle([*P(-0.22, z + 0.06), *P(0.22, z - 0.12)], fill=TEETH)
                for k in range(-3, 4):
                    stroke(ld, [(k * 0.055, z + 0.06), (k * 0.055, z - 0.12)], 0.012)
                stroke(ld, [(-0.22, z - 0.025), (0.22, z - 0.025)], 0.012)
            else:
                ld.rectangle([*P(-0.3, z + 0.1), *P(0.3, z - 0.035)], fill=TEETH)
                for k in range(-3, 4):
                    stroke(ld, [(k * 0.06, z + 0.1), (k * 0.06, z - 0.035)], 0.01)
        base = Image.composite(Image.alpha_composite(inner, layer), new(), mask)
        im.alpha_composite(base)
        d = ImageDraw.Draw(im)
        stroke(d, pts + [pts[0]], 0.032)
    if lip:
        pass
    return im


def extra(kind):
    im = new()
    d = ImageDraw.Draw(im)
    if kind == "mustache_thin":        # Ray: thin pencil mustache, no stubble
        stroke(d, bez((-0.19, MZ + 0.065), (-0.07, MZ + 0.125), (-0.012, MZ + 0.1)), 0.05, taper=True)
        stroke(d, bez((0.012, MZ + 0.1), (0.07, MZ + 0.125), (0.19, MZ + 0.065)), 0.05, taper=True)
    elif kind == "blush":
        for s in (-1, 1):
            ellipse(d, s * 0.42, -0.2, 0.1, 0.05, fill=(255, 150, 160, 110))
    elif kind == "sweat":
        for (x, z, r) in ((0.62, 0.32, 0.07), (-0.66, 0.12, 0.05)):
            pts = [(x + r * math.cos(a), z - r * 0.4 + r * math.sin(a)) for a in [i / 24 * math.pi * 2 for i in range(24)]]
            pts = [(x, z + r * 1.6)] + [p for p in pts if p[1] < z]
            poly(d, pts, (170, 225, 255, 255))
            stroke(d, pts + [pts[0]], 0.02)
    elif kind in ("domino", "domino_mustache", "domino_pink"):
        col = (233, 84, 140, 255) if kind == "domino_pink" else (28, 34, 64, 255)
        band = new()
        bd = ImageDraw.Draw(band)
        pts = []
        for i in range(41):
            t = i / 40
            x = -0.66 + 1.32 * t
            pts.append((x, EZ + 0.23 - 0.05 * math.sin(math.pi * t)))
        for i in range(41):
            t = 1 - i / 40
            x = -0.66 + 1.32 * t
            pts.append((x, EZ - 0.2 + 0.07 * math.sin(math.pi * t)))
        poly(bd, pts, col)
        for sx in (-1, 1):            # eye holes (the eye layer shows through)
            ellipse(bd, sx * EX, EZ, 0.14, 0.15, fill=(0, 0, 0, 0))
        stroke(bd, pts + [pts[0]], 0.03)
        for sx in (-1, 1):            # tied ends
            stroke(bd, [(sx * 0.66, EZ + 0.02), (sx * 0.85, EZ + 0.12)], 0.06)
        im.alpha_composite(band)
        if kind == "domino_mustache":
            d = ImageDraw.Draw(im)
            stroke(d, bez((-0.19, MZ + 0.065), (-0.07, MZ + 0.125), (-0.012, MZ + 0.1)), 0.05, taper=True)
            stroke(d, bez((0.012, MZ + 0.1), (0.07, MZ + 0.125), (0.19, MZ + 0.065)), 0.05, taper=True)
    elif kind == "none":
        pass
    return im


def build():
    # shared eye/brow/mouth sets per character (styles differ: lashes, brow weight, mouth width)
    cast = {
        "ray": dict(lash=False, brow_thick=0.11, brow_len=0.27, mouth_w=1.3, extra=["mustache_thin"]),
        "nova": dict(lash=True, brow_thick=0.08, brow_len=0.25, mouth_w=1.2, extra=["blush"]),
        "clerk": dict(lash=False, brow_thick=0.085, brow_len=0.24, mouth_w=1.2, extra=["sweat"]),
        "cop": dict(lash=False, brow_thick=0.13, brow_len=0.29, mouth_w=1.3, extra=[]),
        "extra": dict(lash=False, brow_thick=0.085, brow_len=0.24, mouth_w=1.25, extra=[]),
    }
    for ch, c in cast.items():
        for st in ("open", "half", "wide", "closed", "happy", "squint", "sad"):
            for lk, lv in (("", 0.0), ("_L", -1.0), ("_R", 1.0)):
                if lk and st not in ("open", "half"):
                    continue
                save(eyes(st, lv, c["lash"]), ch, f"eyes_{st}{lk}")
        for st in ("neutral", "raised", "angry", "sad", "cocky", "flat"):
            save(brows(st, c["brow_thick"], 0.0, c["brow_len"]), ch, f"brows_{st}")
        for st in ("smirk", "neutral", "smile", "frown", "grin", "talk_A", "talk_E", "talk_O", "shock", "shout", "grit"):
            save(mouth(st, c["mouth_w"]), ch, f"mouth_{st}")
        save(extra("none"), ch, "extra_none")
        for e in c["extra"] + ["sweat", "blush", "domino", "domino_mustache", "domino_pink"]:
            # sweat is real 3D water now (fx.sweat beads on the head); the drawn drop decal stays empty
            save(extra("none") if e == "sweat" else extra(e), ch, f"extra_{e}")
    print("faces ->", os.path.normpath(OUT))


if __name__ == "__main__":
    build()


# ------------------------------------------------------------------ hair maps (spherical lon/lat textures)
# u = atan2(y, x) / 2pi + 0.5 (front of the face, -Y, is u = 0.25; back +Y is u = 0.75; +X is u = 0.5)
# v = asin(z) / pi + 0.5 (top = 1)
def hair_map(char, hairline, color, ink=INK, strands=True, W=2048, H=1024, seed=3, top=None):
    """hairline(u) -> latitude in degrees (hair above it); None = no hair at that longitude."""
    import random
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pts = []
    for i in range(W + 1):
        u = i / W
        lat = hairline(u)
        pts.append((i, (0.5 - (lat if lat is not None else 90) / 180) * H))
    if top is None:
        poly_ = [(0, 0)] + pts + [(W, 0)]
    else:
        tp = [(i, (0.5 - top(i / W) / 180) * H) for i in range(W + 1)]
        poly_ = tp + pts[::-1]
    d.polygon(poly_, fill=color)
    if top is not None:
        d.line(tp, fill=ink, width=10, joint="curve")
    if strands:
        rnd = random.Random(seed)
        dark = tuple(max(0, c - 22) for c in color[:3]) + (255,)
        for _ in range(260):
            x = rnd.uniform(0, W)
            lat0 = hairline(x / W)
            if lat0 is None or lat0 > 80:
                continue
            y1 = (0.5 - lat0 / 180) * H - rnd.uniform(4, 30)
            y0 = y1 - rnd.uniform(30, 120)
            d.line([(x, y0), (x + rnd.uniform(-12, 12), y1)], fill=dark, width=5)
    # inked hairline
    seg = []
    for (x, y), i in zip(pts, range(len(pts))):
        lat = hairline(i / W)
        if lat is not None and lat < 85:
            seg.append((x, y))
        else:
            if len(seg) > 1:
                d.line(seg, fill=ink, width=12, joint="curve")
            seg = []
    if len(seg) > 1:
        d.line(seg, fill=ink, width=12, joint="curve")
    dd = os.path.join(OUT, char)
    os.makedirs(dd, exist_ok=True)
    im.save(os.path.join(dd, "hair.png"))


def _interp(knots):
    """knots: [(u, lat)], periodic in u; smooth (cosine) interpolation."""
    ks = sorted(knots)
    ks = [(u - 1, l) for u, l in ks] + ks + [(u + 1, l) for u, l in ks]

    def f(u):
        for (u0, l0), (u1, l1) in zip(ks, ks[1:]):
            if u0 <= u <= u1:
                if l0 is None or l1 is None:
                    return None
                t = (u - u0) / max(u1 - u0, 1e-6)
                t = (1 - math.cos(math.pi * t)) / 2
                return l0 + (l1 - l0) * t
        return None
    return f


def build_hair():
    # Ray: short crop under a backwards cap; small sideburns; nape at the back
    # (reference: hair sits on top and at the back only; the sides of the head stay white, so a 3/4 or profile view
    #  never reads as "all hair" -- the old map came down to the ears and covered the face side in turns)
    ray = _interp([(0.25, 95.0), (0.135, 36.0), (0.365, 36.0), (0.0, 27.0), (0.5, 27.0), (0.62, 12.0), (0.88, 12.0),
                   (0.75, 4.0)])            # the band under the cap stays above eye level in 3/4 turns
    hair_map("ray", ray, (43, 26, 18, 255))
    # Cop: short dark hair at the sides and back under the patrol cap
    cop = _interp([(0.25, 95.0), (0.14, 36.0), (0.36, 36.0), (0.0, 30.0), (0.5, 30.0), (0.75, 8.0)])
    hair_map("cop", cop, (42, 26, 20, 255))
    # Clerk: bald on top, a horseshoe fringe around the back
    clerk = _interp([(0.25, 95.0), (0.12, 95.0), (0.38, 95.0), (0.06, 8.0), (0.44, 8.0), (0.75, -6.0)])

    def clerk2(u):
        lat = clerk(u)
        return lat

    clerk = _interp([(0.25, 95.0), (0.13, 95.0), (0.37, 95.0), (0.07, 16.0), (0.43, 16.0), (0.75, 4.0)])
    ctop = _interp([(0.25, 95.0), (0.0, 22.0), (0.5, 22.0), (0.75, 18.0)])
    hair_map("clerk", clerk, (92, 70, 58, 255), top=ctop)
    # extras: a generic short cut
    ex = _interp([(0.25, 45.0), (0.12, 36.0), (0.38, 36.0), (0.0, 30.0), (0.5, 30.0), (0.75, 6.0)])
    hair_map("extra", ex, (60, 40, 28, 255))
    print("hair maps done")


if __name__ == "__main__" and len(__import__("sys").argv) > 1 and __import__("sys").argv[1] == "hair":
    build_hair()
