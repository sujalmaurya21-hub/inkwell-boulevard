# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Mr Miro
"""More 3D parts for library characters (hats, hair shapes, worn items), same family as libparts.py: toon materials,
the plum ink hull, attached to the head (inside the head scale) or the body. libparts.build falls back here for any
style/shape/kind it does not know. Head space: units of R, x right, y back (the face looks to -y), z up.
Nothing may cover the face area (|x| < 0.7 R, z < 0.55 R on the front half)."""
import math

from mathutils import Matrix

import char
import geo
import mats
from libparts import R, _S, _T, _att, _face_free, _link, _m, _shell


# ------------------------------------------------------------------ hats
def hat(fig, h):
    n, style = fig.name, h.get("style")
    col = h.get("color", "#e9dcc0")
    hm = _m(f"{n}_libhat2", col, shade=0.76, gloss=0.25)
    acc = _m(f"{n}_libhat2b", h.get("band", "#3a2a22"), shade=0.75, gloss=0.3)
    if style == "straw":                         # a wide straw hat (crown + flat wide brim + band)
        straw = mats.pbr(f"{n}_straw", "rough_linen", tint=col, tint_amt=0.7, scale=0.25)
        crown = _link(fig, geo.cyl(f"{n}_hcrown", R * 0.98, R * 0.78, mat=straw, r2=R * 0.8, segs=40))
        _att(fig, crown, _T(0, 0, R * 0.36), ink=char.HEAD_INK * 0.8)
        brim = _link(fig, geo.cyl(f"{n}_hbrim", R * 1.85, R * 0.05, mat=straw, segs=48, origin="center"))
        _att(fig, brim, _T(0, 0, R * 0.42) @ Matrix.Rotation(-0.08, 4, "X"), ink=char.HEAD_INK * 0.7)
        bd = _link(fig, geo.cyl(f"{n}_hband", R * 1.0, R * 0.14, mat=acc, r2=R * 0.97, segs=40))
        _att(fig, bd, _T(0, 0, R * 0.44), ink=char.PROP_INK * 0.6)
    elif style == "floppy":                      # a floppy sun hat: a wide drooping brim
        crown = _link(fig, geo.cyl(f"{n}_hcrown", R * 0.98, R * 0.62, mat=hm, r2=R * 0.7, segs=40))
        _att(fig, crown, _T(0, 0, R * 0.4), ink=char.HEAD_INK * 0.8)
        brim = _link(fig, geo.cyl(f"{n}_hbrim", R * 2.0, R * 0.32, mat=hm, r2=R * 1.0, segs=48))
        _att(fig, brim, _T(0, 0, R * 0.14), ink=char.HEAD_INK * 0.7)
        bd = _link(fig, geo.cyl(f"{n}_hband", R * 1.0, R * 0.12, mat=acc, r2=R * 0.98, segs=40))
        _att(fig, bd, _T(0, 0, R * 0.44), ink=char.PROP_INK * 0.6)
    elif style == "legionnaire":                 # a sun cap with a neck flap
        dome = _link(fig, _shell(f"{n}_hcrown", R * 1.07, lambda c: c.z > 0.3 and _face_free(c), hm))
        _att(fig, dome, ink=char.HEAD_INK * 0.8)
        flap = _link(fig, _shell(f"{n}_hflap", R * 1.1, lambda c: c.y > 0.05 and -0.75 < c.z < 0.45, hm))
        _att(fig, flap, ink=char.HEAD_INK * 0.7)
        me = char.half_disc_mesh(f"{n}_hvisor", R * 0.62, R * 0.06, cut=0.0)
        vis = _link(fig, char.mk(f"{n}_hvisor", me, acc, None, None))
        _att(fig, vis, _T(0, -R * 0.8, R * 0.42) @ Matrix.Rotation(-0.22, 4, "X"), ink=char.PROP_INK)
    elif style == "captain":                     # a white captain's hat: crown, black visor, gold band
        crown = _link(fig, geo.cyl(f"{n}_hcrown", R * 1.0, R * 0.42, mat=hm, r2=R * 1.12, segs=40))
        _att(fig, crown, _T(0, R * 0.05, R * 0.52) @ Matrix.Rotation(-0.12, 4, "X"), ink=char.HEAD_INK * 0.8)
        top = _link(fig, geo.cyl(f"{n}_htop", R * 1.12, R * 0.06, mat=hm, segs=40, origin="center"))
        _att(fig, top, _T(0, R * 0.1, R * 0.95) @ Matrix.Rotation(-0.12, 4, "X"), ink=char.HEAD_INK * 0.7)
        bd = _link(fig, geo.cyl(f"{n}_hband", R * 1.01, R * 0.12, mat=_m(f"{n}_gold", h.get("band", "#f0c14a"), gloss=0.4), r2=R * 1.03,
                                segs=40))
        _att(fig, bd, _T(0, R * 0.03, R * 0.55) @ Matrix.Rotation(-0.12, 4, "X"), ink=char.PROP_INK * 0.6)
        me = char.half_disc_mesh(f"{n}_hvisor", R * 0.6, R * 0.06, cut=0.0)
        vis = _link(fig, char.mk(f"{n}_hvisor", me, _m(f"{n}_visor", h.get("visor", "#2a2530"), gloss=0.12), None, None))
        _att(fig, vis, _T(0, -R * 0.78, R * 0.52) @ Matrix.Rotation(-0.25, 4, "X"), ink=char.PROP_INK)
    elif style == "hard_hat":
        dome = _link(fig, _shell(f"{n}_hcrown", R * 1.1, lambda c: c.z > 0.3, hm))
        _att(fig, dome, ink=char.HEAD_INK * 0.8)
        rim = _link(fig, geo.cyl(f"{n}_hband", R * 1.08, R * 0.08, mat=hm, r2=R * 1.06, segs=40))
        _att(fig, rim, _T(0, 0, R * 0.3), ink=char.PROP_INK)
        me = char.half_disc_mesh(f"{n}_hhbrim", R * 0.5, R * 0.06, cut=0.0)
        br = _link(fig, char.mk(f"{n}_hhbrim", me, hm, None, None))
        _att(fig, br, _T(0, -R * 0.95, R * 0.36) @ Matrix.Rotation(-0.2, 4, "X"), ink=char.PROP_INK)
        ridge = _link(fig, geo.box(f"{n}_ridge", (R * 0.18, R * 1.8, R * 0.12), mat=hm, bevel=0.01))
        _att(fig, ridge, _T(0, 0, R * 1.08), ink=char.PROP_INK)
    elif style == "beanie":
        sh = _link(fig, _shell(f"{n}_hcrown", R * 1.07, lambda c: c.z > 0.36, hm))
        _att(fig, sh, ink=char.HEAD_INK * 0.8)
        ring = [(R * 0.98 * math.cos(a), R * 0.98 * math.sin(a), R * 0.42) for a in [i / 40 * 2 * math.pi for i in range(40)]]
        roll = _link(fig, geo.tube(f"{n}_hband", ring, R * 0.1, acc, None, cyclic=True))
        _att(fig, roll, ink=char.PROP_INK * 0.8)
        if h.get("pom", True):
            pom = _link(fig, geo.sphere(f"{n}_pom", R * 0.18, mat=acc, segs=16, rings=10))
            _att(fig, pom, _T(0, 0, R * 1.15), ink=char.PROP_INK)
    elif style == "flat_cap":
        sh = _link(fig, _shell(f"{n}_hcrown", R * 1.08, lambda c: c.z > 0.42, hm))
        _att(fig, sh, _S(1.04, 1.1, 0.8) @ _T(0, -R * 0.05, R * 0.18), ink=char.HEAD_INK * 0.8)
        me = char.half_disc_mesh(f"{n}_fcbrim", R * 0.55, R * 0.06, cut=0.0)
        br = _link(fig, char.mk(f"{n}_fcbrim", me, hm, None, None))
        _att(fig, br, _T(0, -R * 0.82, R * 0.5) @ Matrix.Rotation(-0.35, 4, "X"), ink=char.PROP_INK)
    elif style == "visor":
        ring = [(R * 0.94 * math.cos(a), R * 0.94 * math.sin(a), R * 0.45) for a in [i / 40 * 2 * math.pi for i in range(40)]]
        bd = _link(fig, geo.tube(f"{n}_hband", ring, R * 0.07, hm, None, cyclic=True))
        _att(fig, bd, ink=char.PROP_INK * 0.8)
        me = char.half_disc_mesh(f"{n}_vbrim", R * 0.7, R * 0.07, cut=0.0)
        br = _link(fig, char.mk(f"{n}_vbrim", me, acc, None, None))
        _att(fig, br, _T(0, -R * 0.75, R * 0.48) @ Matrix.Rotation(-0.2, 4, "X"), ink=char.PROP_INK)
    elif style == "helmet":                      # an open-face helmet with a stripe and a clear visor peak
        sh = _link(fig, _shell(f"{n}_hcrown", R * 1.16, lambda c: _face_free(c) and c.z > -0.25, hm))
        _att(fig, sh, ink=char.HEAD_INK * 0.9)
        arc = [(0.0, -R * 1.17 * math.cos(a), R * 1.17 * math.sin(a)) for a in [0.55 + i / 20 * (math.pi - 0.75) for i in range(21)]]
        st = _link(fig, geo.tube(f"{n}_hstripe", arc, R * 0.08, acc, None))       # a stripe that follows the shell
        _att(fig, st, outline=False)
        me = char.half_disc_mesh(f"{n}_hpeak", R * 0.5, R * 0.05, cut=0.0)
        pk = _link(fig, char.mk(f"{n}_hpeak", me, hm, None, None))
        _att(fig, pk, _T(0, -R * 1.0, R * 0.56) @ Matrix.Rotation(-0.2, 4, "X"), ink=char.PROP_INK)
    elif style == "paper_hat":                   # a soda-jerk paper hat: a long wedge on top
        w = _link(fig, geo.box(f"{n}_hcrown", (R * 0.5, R * 1.7, R * 0.45), mat=hm, bevel=0.01))
        _att(fig, w, _T(0, 0, R * 1.0) @ _S(1, 1, 1) @ Matrix.Rotation(0.0, 4, "X"), ink=char.PROP_INK)
        bd = _link(fig, geo.box(f"{n}_hband", (R * 0.52, R * 1.72, R * 0.1), mat=acc))
        _att(fig, bd, _T(0, 0, R * 0.84), ink=char.PROP_INK * 0.6)
    elif style == "beret":
        b = _link(fig, geo.sphere(f"{n}_hcrown", R * 0.95, mat=hm, segs=28, rings=14))
        _att(fig, b, _T(R * 0.12, 0, R * 0.82) @ Matrix.Rotation(0.25, 4, "Y") @ _S(1.15, 1.1, 0.32), ink=char.HEAD_INK * 0.8)
    elif style == "headset_cap":                 # a headset over hair (DJ / security): band + ear cups
        ring = [(R * 1.02 * math.cos(a), 0, R * 1.02 * math.sin(a)) for a in [i / 24 * math.pi for i in range(25)]]
        bd = _link(fig, geo.tube(f"{n}_hband", ring, R * 0.06, hm, None))
        _att(fig, bd, ink=char.PROP_INK * 0.8)
        for sx in (-1, 1):
            cup = _link(fig, geo.cyl(f"{n}_cup{sx}", R * 0.28, R * 0.16, mat=acc, segs=20, origin="center"))
            _att(fig, cup, _T(sx * R * 1.0, 0, 0) @ Matrix.Rotation(math.pi / 2, 4, "Y"), ink=char.PROP_INK)


# ------------------------------------------------------------------ hair
def hair(fig, h):
    n, col = fig.name, h.get("color", "#3a2418")
    shape = h.get("shape")
    hm = _m(f"{n}_libhair2", col, shade=0.8, gloss=0.15)
    if shape == "curly_bob":                     # puffs all round the back and sides (not Nova's one-sided curls)
        cap = _link(fig, _shell(f"{n}_hcap", R * 1.04, lambda c: c.z > 0.3 and _face_free(c), hm))
        _att(fig, cap, ink=char.HEAD_INK * 0.8)
        k = 0
        for lat in (0.55, 0.15, -0.25):
            for i in range(9):
                lon = math.radians(-130 + 260 * (i + 0.5) / 9)          # 0 = back
                x, y = math.sin(lon) * math.cos(lat), math.cos(lon) * math.cos(lat)
                if y < -0.3 and lat < 0.5:
                    continue
                p = _link(fig, geo.sphere(f"{n}_puff{k}", R * 0.28, mat=hm, segs=16, rings=10))
                _att(fig, p, _T(x * R * 1.08, y * R * 1.08, math.sin(lat) * R * 1.08), ink=char.HEAD_INK * 0.6)
                k += 1
    elif shape == "flattop":                     # a flat-top: short sides + a squared, flat top
        cap = _link(fig, _shell(f"{n}_hcap", R * 1.03, lambda c: c.z > 0.15 and _face_free(c), hm))
        _att(fig, cap, ink=char.HEAD_INK * 0.8)
        top = _link(fig, geo.cyl(f"{n}_ftop", R * 0.86, R * 0.42, mat=hm, r2=R * 0.9, segs=40))
        _att(fig, top, _T(0, R * 0.04, R * 0.72) @ _S(1.04, 0.96, 1.0), ink=char.HEAD_INK * 0.8)
    elif shape == "mohawk":
        for k in range(7):                       # back of the head (-1.2 rad) to just behind the hairline (+0.5 rad):
            a = -1.2 + 1.7 * k / 6               # the front fin used to sit at +1.1 rad, on the forehead (a red dot)
            fin = _link(fig, geo.cyl(f"{n}_mo{k}", R * 0.16, R * 0.5, mat=hm, r2=0.0, segs=10))
            _att(fig, fin, Matrix.Rotation(a, 4, "X") @ _T(0, 0, R * 0.9), ink=char.HEAD_INK * 0.6)
    elif shape == "curlers":                     # hair rolled in curlers under a scarf-less top
        cap = _link(fig, _shell(f"{n}_hcap", R * 1.04, lambda c: c.z > 0.35 and _face_free(c), hm))
        _att(fig, cap, ink=char.HEAD_INK * 0.8)
        cm = _m(f"{n}_curler", h.get("accent", "#ff8fa3"), gloss=0.6)
        for k, (x, y, z) in enumerate(((-0.5, -0.2, 0.9), (0.0, -0.3, 1.0), (0.5, -0.2, 0.9), (-0.3, 0.4, 0.95),
                                       (0.3, 0.4, 0.95), (0.0, 0.6, 0.85))):
            c = _link(fig, geo.cyl(f"{n}_cur{k}", R * 0.17, R * 0.36, mat=cm, segs=18, origin="center"))   # round ends face front
            _att(fig, c, _T(x * R, y * R, z * R) @ Matrix.Rotation(math.pi / 2, 4, "X"), ink=char.PROP_INK)
    elif shape == "braid":                       # a single braid down the back
        cap = _link(fig, _shell(f"{n}_hcap", R * 1.03, lambda c: c.z > 0.2 and _face_free(c), hm))
        _att(fig, cap, ink=char.HEAD_INK * 0.8)
        for j in range(8):                       # overlapping, alternating plaits: one rope, not beads
            s = _link(fig, geo.sphere(f"{n}_br{j}", R * (0.19 - 0.012 * j), mat=hm, segs=14, rings=8))
            geo.add_outline(s, char.HEAD_INK * 0.5, mats.outline_mat())
            fig._attach(s, _T(R * 0.04 * (1 if j % 2 else -1), R * 1.0, R * (0.15 - 0.19 * j)) @ _S(1.05, 0.9, 1.3),
                        to=("dangle", min(j // 2, 3), j * 0.4))


# ------------------------------------------------------------------ worn items
def item(fig, kind, opt):
    n, bw, bh, bd = fig.name, fig.bw, fig.bh, fig.bd
    if kind == "glasses_square":
        frm = _m(f"{n}_sqf", opt.get("color", "#2a1f2a"), gloss=0.6)
        for sx in (-1, 1):
            ring = [(sx * R * 0.29 + R * 0.16 * math.copysign(abs(math.cos(a)) ** 0.4, math.cos(a)), -R * 1.0,
                     R * 0.04 + R * 0.12 * math.copysign(abs(math.sin(a)) ** 0.4, math.sin(a))) for a in [i / 24 * 2 * math.pi for i in range(24)]]
            g = _link(fig, geo.tube(f"{n}_sq{sx}", ring, 0.005, frm, None, cyclic=True))
            _att(fig, g, outline=False)
    elif kind == "earpiece":
        e = _link(fig, geo.sphere(f"{n}_ear", R * 0.09, mat=_m(f"{n}_earm", "#2a2a30"), segs=12, rings=8))
        _att(fig, e, _T(R * 1.0, R * 0.05, -R * 0.05), ink=char.PROP_INK)
        cord = _link(fig, geo.tube(f"{n}_earc", [(R * 1.0, R * 0.1, -R * 0.1), (R * 0.95, R * 0.4, -R * 0.6), (R * 0.8, R * 0.5, -R * 1.0)],
                                   0.003, _m(f"{n}_cordm", "#d9d4ca"), None))
        _att(fig, cord, outline=False)
    elif kind == "pearls":
        wm = _m(f"{n}_pearl", "#fbf6ee", gloss=0.95)
        for i in range(13):
            a = math.pi * (0.15 + 0.7 * i / 12)
            p = _link(fig, geo.sphere(f"{n}_pe{i}", 0.012, mat=wm, segs=10, rings=6))
            _att(fig, p, _T(-math.cos(a) * bw * 0.32, -bd * 0.48 * math.sin(a) - 0.005, bh * (0.36 - 0.12 * math.sin(a))),
                 to="body", outline=False)
    elif kind == "shell_necklace":
        wm = _m(f"{n}_shell", "#f3e4cf", gloss=0.6)
        cord = _link(fig, geo.tube(f"{n}_snc", [(-0.08, -bd * 0.35, bh * 0.42), (0, -bd * 0.52, bh * 0.28), (0.08, -bd * 0.35, bh * 0.42)],
                                   0.003, _m(f"{n}_sncm", "#6b5444"), None))
        _att(fig, cord, to="body", outline=False)
        for i, x in enumerate((-0.05, 0.0, 0.05)):
            s = _link(fig, geo.sphere(f"{n}_sh{i}", 0.013, mat=wm, segs=10, rings=6))
            _att(fig, s, _T(x, -bd * 0.52, bh * 0.29 - abs(x) * 0.5), to="body", ink=char.PROP_INK * 0.5)
    elif kind in ("whistle", "lanyard"):
        col = opt.get("color", "#e2424f")
        cord = _link(fig, geo.tube(f"{n}_lan", [(-0.07, -bd * 0.35, bh * 0.43), (0, -bd * 0.54, bh * 0.12), (0.07, -bd * 0.35, bh * 0.43)],
                                   0.004, _m(f"{n}_lanm", col), None))
        _att(fig, cord, to="body", outline=False)
        end = _link(fig, geo.box(f"{n}_lanend", (0.03, 0.012, 0.045) if kind == "lanyard" else (0.06, 0.03, 0.035),
                                 mat=_m(f"{n}_lane", opt.get("end", "#c9ccd3"), gloss=0.8)))
        _att(fig, end, _T(0, -bd * 0.56, bh * 0.08), to="body", ink=char.PROP_INK * 0.6)
    elif kind == "stethoscope":
        dk = _m(f"{n}_steth", "#3a3a42", gloss=0.5)
        t = _link(fig, geo.tube(f"{n}_st", [(-0.09, -bd * 0.3, bh * 0.44), (-0.07, -bd * 0.5, bh * 0.2), (-0.02, -bd * 0.53, bh * 0.05),
                                             (0.06, -bd * 0.5, bh * 0.22), (0.09, -bd * 0.3, bh * 0.44)], 0.006, dk, None))
        _att(fig, t, to="body", outline=False)
        disc = _link(fig, geo.cyl(f"{n}_std", 0.022, 0.01, mat=_m(f"{n}_stdm", "#c9ccd3", gloss=0.9), segs=16, origin="center"))
        _att(fig, disc, _T(-0.02, -bd * 0.55, bh * 0.04) @ Matrix.Rotation(math.pi / 2, 4, "X"), to="body", ink=char.PROP_INK * 0.5)
    elif kind == "camera_neck":
        strap = _link(fig, geo.tube(f"{n}_cstr", [(-0.08, -bd * 0.35, bh * 0.43), (0, -bd * 0.55, bh * 0.05), (0.08, -bd * 0.35, bh * 0.43)],
                                    0.005, _m(f"{n}_cstrm", "#2a2a30"), None))
        _att(fig, strap, to="body", outline=False)
        cam = _link(fig, geo.box(f"{n}_cam", (0.08, 0.04, 0.055), mat=_m(f"{n}_camm", "#2a2a30", gloss=0.5), bevel=0.008))
        _att(fig, cam, _T(0, -bd * 0.58, bh * 0.02), to="body", ink=char.PROP_INK * 0.7)
        lens = _link(fig, geo.cyl(f"{n}_caml", 0.02, 0.03, mat=_m(f"{n}_camlm", "#4a4a55", gloss=0.9), segs=16, origin="center"))
        _att(fig, lens, _T(0, -bd * 0.62, bh * 0.02) @ Matrix.Rotation(math.pi / 2, 4, "X"), to="body", ink=char.PROP_INK * 0.5)
    elif kind == "bow_tie":
        bm = _m(f"{n}_bow", opt.get("color", "#1c1a22"), gloss=0.5)
        for sx in (-1, 1):
            w = _link(fig, geo.sphere(f"{n}_bow{sx}", 0.025, mat=bm, segs=12, rings=8))
            _att(fig, w, _T(sx * 0.026, -bd * 0.5, bh * 0.4) @ _S(1.3, 0.5, 0.8), to="body", ink=char.PROP_INK * 0.6)
    elif kind == "fanny_pack":
        pm = _m(f"{n}_fp", opt.get("color", "#ff6f91"), gloss=0.4)
        p = _link(fig, geo.box(f"{n}_fpk", (0.16, 0.06, 0.08), mat=pm, bevel=0.02))
        _att(fig, p, _T(0.02, -bd * 0.55, -bh * 0.18), to="body", ink=char.PROP_INK * 0.7)
        ring = [((bw * 0.52) * math.cos(a), (bd * 0.52) * math.sin(a), -bh * 0.18) for a in [i / 24 * 2 * math.pi for i in range(24)]]
        st = _link(fig, geo.tube(f"{n}_fps", ring, 0.008, _m(f"{n}_fpsm", "#2a2a30"), None, cyclic=True))
        _att(fig, st, to="body", outline=False)
    elif kind in ("backpack", "delivery_box"):
        col = opt.get("color", "#3d6fa8" if kind == "backpack" else "#ff7a3a")
        size = (bw * 0.85, 0.12, bh * 0.75) if kind == "backpack" else (bw * 1.05, bd * 0.9, bh * 0.9)
        b = _link(fig, geo.box(f"{n}_pack", size, mat=_m(f"{n}_packm", col, gloss=0.3), bevel=0.02))
        _att(fig, b, _T(0, bd * 0.5 + size[1] / 2, bh * 0.05), to="body", ink=char.PROP_INK)
        for sx in (-1, 1):
            s = _link(fig, geo.tube(f"{n}_strap{sx}", [(sx * bw * 0.22, bd * 0.45, bh * 0.38), (sx * bw * 0.26, -bd * 0.45, bh * 0.3),
                                                        (sx * bw * 0.3, -bd * 0.42, -bh * 0.1)], 0.01, _m(f"{n}_strapm", "#2a2a30"), None))
            _att(fig, s, to="body", outline=False)
    elif kind == "tool_belt":
        lm = _m(f"{n}_tb", opt.get("color", "#8a5a36"), gloss=0.3)
        ring = [((bw * 0.53) * math.cos(a), (bd * 0.53) * math.sin(a), -bh * 0.28) for a in [i / 24 * 2 * math.pi for i in range(24)]]
        st = _link(fig, geo.tube(f"{n}_tbr", ring, 0.014, lm, None, cyclic=True))
        _att(fig, st, to="body", outline=False)
        for sx in (-1, 1):
            p = _link(fig, geo.box(f"{n}_tbp{sx}", (0.07, 0.05, 0.08), mat=lm, bevel=0.01))
            _att(fig, p, _T(sx * bw * 0.4, -bd * 0.38, -bh * 0.34), to="body", ink=char.PROP_INK * 0.7)
    elif kind == "loupe":
        lp = _link(fig, geo.cyl(f"{n}_loupe", R * 0.13, R * 0.2, mat=_m(f"{n}_loupem", "#2a2a30", gloss=0.7), segs=16, origin="center"))
        _att(fig, lp, _T(R * 0.28, -R * 0.86, R * 0.5) @ Matrix.Rotation(math.pi / 2 - 0.3, 4, "X"), ink=char.PROP_INK)
    elif kind == "scarf":
        sm = _m(f"{n}_scarf", opt.get("color", "#ff8fa3"), gloss=0.2)
        ring = [((bw * 0.4) * math.cos(a), (bd * 0.45) * math.sin(a), bh * 0.44) for a in [i / 24 * 2 * math.pi for i in range(24)]]
        r_ = _link(fig, geo.tube(f"{n}_scr", ring, 0.025, sm, None, cyclic=True))
        _att(fig, r_, to="body", ink=char.PROP_INK * 0.6)
        tail = _link(fig, geo.box(f"{n}_sct", (0.06, 0.02, 0.18), mat=sm, bevel=0.01))
        _att(fig, tail, _T(0.05, -bd * 0.5, bh * 0.3), to="body", ink=char.PROP_INK * 0.6)
    elif kind == "earrings_stud":
        gm = _m(f"{n}_stud", opt.get("color", "#f0c14a"), gloss=0.95)
        for sx in (-1, 1):
            s = _link(fig, geo.sphere(f"{n}_stud{sx}", R * 0.05, mat=gm, segs=10, rings=6))
            _att(fig, s, _T(sx * R * 1.0, R * 0.02, -R * 0.32), outline=False)
    elif kind == "wristband":
        pass                                     # (use the engine's "wrist" key)
