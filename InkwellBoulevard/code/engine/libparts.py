# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Mr Miro
"""3D parts for library characters (hair shapes, hats, glasses, jewellery, garments), built from the same family as
the core cast: toon-flat or sewn materials, the plum ink outline, attached to the head (inside the head scale, so they
follow every turn) or to the body. Called by char.Figure only when a spec has "parts" (the core cast never does).

Head-local space: units of the head radius R, x right, y back (the face looks to -y), z up.
Rule: nothing may cover the face area (|x| < 0.7 R, z < 0.55 R on the front half) -- the lesson of the hair maps.
"""
import math

import bpy
from mathutils import Matrix, Vector

import char
import geo
import mats

R = char.R


def _m(name, color, shade=0.74, gloss=0.4):
    return char.toon_flat(name, color, shade_mult=shade, gloss=gloss)


def _att(fig, ob, M=Matrix.Identity(4), to="head", ink=char.PROP_INK, outline=True):
    if outline:
        geo.add_outline(ob, ink, mats.outline_mat())
    fig._attach(ob, M, to=to)
    return ob


def _S(x, y, z):
    return Matrix.Diagonal((x, y, z, 1.0))


def _T(x, y, z):
    return Matrix.Translation((x, y, z))


def _shell(name, r, keep, mat):
    """A hair/hat shell at high resolution (96 x 48): char.shell_mesh's 40 x 24 left jagged, blocky cut edges round the
    face in 3/4 views."""
    import bmesh
    import bpy
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=96, v_segments=48, radius=r)
    # No deleted faces (they left stair-stepped cut edges in turned views): the cut-away part is tucked inside the
    # head instead, through a smoothed keep field, so the visible edge is the smooth curve where shell meets skin.
    bm.verts.ensure_lookup_table()
    f = [1.0 if keep(v.co / r) else 0.0 for v in bm.verts]
    nb = [[e.other_vert(v).index for e in v.link_edges] for v in bm.verts]
    for _ in range(9):
        f = [0.5 * f[i] + 0.5 * sum(f[j] for j in nb[i]) / max(1, len(nb[i])) for i in range(len(f))]
    rin = 0.8 * R
    for v, k in zip(bm.verts, f):
        k = min(1.0, max(0.0, (k - 0.15) / 0.7))
        k = k * k * (3 - 2 * k)
        v.co = v.co.normalized() * (rin + (r - rin) * k)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.shade_smooth()
    return char.mk(name, me, mat, None, None)


def _link(fig, ob):
    if ob.users_collection:
        for c in ob.users_collection:
            c.objects.unlink(ob)
    fig.coll.objects.link(ob)
    return ob


def _face_free(c):
    """True outside the face area (unit direction c)."""
    if c.y >= -0.18:
        return True
    zx = max(c.z, 0.0) / 0.56                   # rounded top corners (a box window read as a step in turned views)
    return (abs(c.x) / 0.8) ** 4 + zx ** 4 >= 1.0


# ------------------------------------------------------------------ hair shapes
def hair(fig, h):
    n, col = fig.name, h.get("color", "#3a2418")
    shape = h.get("shape")
    hm = _m(f"{n}_libhair", col, shade=0.8, gloss=0.15)
    if shape == "beehive":
        if h.get("cap_shell", True):            # (or a painted hair map on top: no notch at the hairline)
            cap = _link(fig, _shell(f"{n}_hcap", R * 1.04, lambda c: c.z > 0.3 and _face_free(c), hm))
            _att(fig, cap, ink=char.HEAD_INK * 0.8)
        hive = _link(fig, geo.sphere(f"{n}_hive", R * 0.78, mat=hm, segs=28, rings=16))
        _att(fig, hive, _T(0, R * 0.12, R * 0.98) @ _S(0.92, 0.95, 1.25), ink=char.HEAD_INK * 0.8)
        band = _link(fig, geo.cyl(f"{n}_hiveband", R * 0.7, R * 0.08, mat=_m(f"{n}_hiveb", h.get("accent", "#ff8fa3")),
                                  segs=32, origin="center"))
        _att(fig, band, _T(0, R * 0.12, R * 0.74) @ _S(1.08, 1.12, 1.0) @ Matrix.Rotation(-0.15, 4, "X"))
    elif shape in ("ponytail", "bun", "top_bun"):
        if h.get("cap_shell", True):
            cap = _link(fig, _shell(f"{n}_hcap", R * 1.03, lambda c: c.z > 0.25 and _face_free(c), hm))
            _att(fig, cap, ink=char.HEAD_INK * 0.8)
        if shape == "bun":
            b = _link(fig, geo.sphere(f"{n}_bun", R * 0.36, mat=hm, segs=24, rings=14))
            _att(fig, b, _T(0, R * 0.55, R * 0.85), ink=char.HEAD_INK * 0.7)
        elif shape == "top_bun":
            sz = h.get("size", 1.0)               # size > 1: a big puff
            b = _link(fig, geo.sphere(f"{n}_bun", R * 0.38 * sz, mat=hm, segs=24, rings=14))
            _att(fig, b, _T(0, R * 0.12, R * (0.8 + 0.38 * sz)), ink=char.HEAD_INK * 0.7)
        else:
            root = _link(fig, geo.sphere(f"{n}_ptroot", R * 0.2, mat=hm, segs=20, rings=12))
            _att(fig, root, _T(0, R * 0.98, R * 0.3), ink=char.HEAD_INK * 0.6)
            for j in range(3):                 # the tail swings with the head like the curls do
                seg = _link(fig, geo.sphere(f"{n}_pt{j}", R * (0.24 - 0.04 * j), mat=hm, segs=20, rings=12))
                geo.add_outline(seg, char.HEAD_INK * 0.6, mats.outline_mat())
                fig._attach(seg, _T(0, R * (1.08 + 0.04 * j), R * (0.05 - 0.32 * j)) @ _S(0.85, 0.85, 1.3),
                            to=("dangle", j, 0.7 + j * 0.5))
    elif shape == "long":
        if h.get("cap_shell", True):           # (or a painted hair map on top: a smooth inked hairline)
            keep = lambda c: (c.z > -0.25 or c.y > 0.15) and _face_free(c)
            cap = _link(fig, _shell(f"{n}_hcap", R * 1.06, keep, hm))
            _att(fig, cap, ink=char.HEAD_INK * 0.8)
        # the mass falling behind the shoulders, wider than the head so it frames her from the front (ombre tips)
        tip = _m(f"{n}_libtip", h.get("tips", col), shade=0.8, gloss=0.15)
        for j, (z, w) in enumerate(((-0.2, 1.0), (-0.7, 1.0), (-1.15, 0.9))):
            ob = _link(fig, geo.sphere(f"{n}_lh{j}", R * 0.62, mat=hm if j < 2 else tip, segs=24, rings=14))
            geo.add_outline(ob, char.HEAD_INK * 0.7, mats.outline_mat())
            fig._attach(ob, _T(0, R * 0.55, R * z) @ _S(2.0 * w, 0.6, 0.95), to=("dangle", j, 0.3 + j))
    elif shape == "pompadour":                # slicked sides (the hair map) + a quiff rising above the forehead
        cap = _link(fig, _shell(f"{n}_hcap", R * 1.04, lambda c: c.z > 0.42 and _face_free(c), hm))
        _att(fig, cap, ink=char.HEAD_INK * 0.8)
        q = _link(fig, geo.sphere(f"{n}_quiff", R * 0.62, mat=hm, segs=28, rings=16))
        _att(fig, q, _T(0, -R * 0.18, R * 0.92) @ Matrix.Rotation(0.35, 4, "X") @ _S(1.0, 1.15, 0.55), ink=char.HEAD_INK * 0.8)
    elif shape == "space_buns":
        cap = _link(fig, _shell(f"{n}_hcap", R * 1.03, lambda c: c.z > 0.3 and _face_free(c), hm))
        _att(fig, cap, ink=char.HEAD_INK * 0.8)
        for sx in (-1, 1):
            b = _link(fig, geo.sphere(f"{n}_bun{sx}", R * 0.36, mat=hm, segs=24, rings=14))
            _att(fig, b, _T(sx * R * 0.58, R * 0.08, R * 0.9), ink=char.HEAD_INK * 0.7)
    elif shape == "high_pony":                # a high ponytail: root on the crown, the tail arcing back and down
        root = _link(fig, geo.sphere(f"{n}_ptroot", R * 0.26, mat=hm, segs=20, rings=12))
        _att(fig, root, _T(0, R * 0.45, R * 0.95), ink=char.HEAD_INK * 0.6)
        tip = _m(f"{n}_libtip", h.get("tips", col), shade=0.8, gloss=0.15)
        for j, (y, z, r) in enumerate(((0.85, 1.05, 0.3), (1.25, 0.8, 0.28), (1.45, 0.4, 0.24), (1.5, 0.0, 0.2))):
            seg = _link(fig, geo.sphere(f"{n}_pt{j}", R * r, mat=hm if j < 3 else tip, segs=20, rings=12))
            geo.add_outline(seg, char.HEAD_INK * 0.6, mats.outline_mat())
            fig._attach(seg, _T(0, R * y, R * z) @ _S(0.9, 0.9, 1.25), to=("dangle", min(j, 3), 0.8 + j * 0.4))
    elif shape == "afro":                      # a soft mass with a lumpy, textured outline (not a smooth helmet)
        keep = lambda c: _face_free(c) and c.z > -0.45
        ob = _link(fig, _shell(f"{n}_afro", R * 1.26, keep, hm))
        _att(fig, ob, ink=char.HEAD_INK * 0.8)
        golden = math.pi * (3 - math.sqrt(5))
        k = 0
        for i in range(60):
            z = 1 - 2 * (i + 0.5) / 60
            rr = math.sqrt(max(0.0, 1 - z * z))
            d = Vector((rr * math.cos(golden * i), rr * math.sin(golden * i), z))
            if d.z < -0.3 or not keep(d) or (d.y < -0.1 and d.z < 0.62 and abs(d.x) < 0.9):
                continue
            lump = _link(fig, geo.sphere(f"{n}_afl{k}", R * 0.3, mat=hm, segs=14, rings=8))
            _att(fig, lump, _T(*(d * R * 1.24)), ink=char.HEAD_INK * 0.7)
            k += 1
    elif shape == "bob":                       # top from the hair map; the bob mass round the back and sides, past the jaw
        keep = lambda c: c.y > -0.12 and c.z > -0.78
        ob = _link(fig, _shell(f"{n}_bob", R * 1.13, keep, hm))
        _att(fig, ob, ink=char.HEAD_INK * 0.8)
    elif shape == "spiky":
        cap = _link(fig, _shell(f"{n}_hcap", R * 1.03, lambda c: c.z > 0.3 and _face_free(c), hm))
        _att(fig, cap, ink=char.HEAD_INK * 0.8)
        for k in range(9):
            a = k / 9 * 2 * math.pi
            tilt = 0.55
            sp = _link(fig, geo.cyl(f"{n}_spike{k}", R * 0.16, R * 0.45, mat=hm, r2=0.0, segs=10))
            M = (Matrix.Rotation(a, 4, "Z") @ Matrix.Rotation(tilt, 4, "X") @ _T(0, 0, R * 0.85))
            _att(fig, sp, M, ink=char.HEAD_INK * 0.6)
    elif shape == "wild":
        for k, (x, y, z, r) in enumerate(((0, 0.4, 0.9, 0.5), (-0.7, 0.5, 0.5, 0.45), (0.7, 0.5, 0.5, 0.45),
                                           (-0.5, 0.8, 0.0, 0.42), (0.5, 0.8, 0.0, 0.42), (0, 0.95, 0.4, 0.5))):
            ob = _link(fig, geo.sphere(f"{n}_wild{k}", R * r, mat=hm, segs=20, rings=12))
            _att(fig, ob, _T(x * R, y * R, z * R), ink=char.HEAD_INK * 0.7)
    else:
        import libparts_more
        libparts_more.hair(fig, h)


# ------------------------------------------------------------------ hats
def hat(fig, h):
    """Hat with optional size (an oversized cap), tilt (front brim raised, rad) and lift (in R): applied about the head
    centre to every part the hat attaches."""
    size, tilt, lift = h.get("size", 1.0), h.get("tilt", 0.0), h.get("lift", 0.0)
    if size == 1.0 and not tilt and not lift:
        return _hat(fig, h)
    W = _T(0, 0, R * lift) @ Matrix.Rotation(-tilt, 4, "X") @ _S(size, size, size)
    orig = fig._attach

    def att(ob, M=Matrix.Identity(4), to="head"):
        return orig(ob, W @ M, to=to)
    fig._attach = att
    try:
        _hat(fig, h)
    finally:
        del fig._attach


def _hat(fig, h):
    n, style = fig.name, h.get("style")
    col = h.get("color", "#e9dcc0")
    hm = _m(f"{n}_libhat", col, shade=0.76, gloss=0.25)
    band = _m(f"{n}_libhatb", h.get("band", "#3a2a22"), shade=0.75, gloss=0.3)
    if style in ("bucket", "fishing"):
        up = Matrix.Rotation(-0.2, 4, "X") @ _T(0, 0, R * 0.14)    # worn high and tipped back: eyes and brows stay visible
        crown = _link(fig, geo.cyl(f"{n}_hcrown", R * 1.0, R * 0.84, mat=hm, r2=R * 0.74, segs=40))
        _att(fig, crown, up @ _T(0, 0, R * 0.3), ink=char.HEAD_INK * 0.8)
        brim = _link(fig, geo.cyl(f"{n}_hbrim", R * 1.36, R * 0.16, mat=hm, r2=R * 1.0, segs=40))   # slopes down and out
        _att(fig, brim, up @ _T(0, 0, R * 0.16), ink=char.HEAD_INK * 0.7)
        bd = _link(fig, geo.cyl(f"{n}_hband", R * 1.01, R * 0.1, mat=band, r2=R * 0.97, segs=40))
        _att(fig, bd, up @ _T(0, 0, R * 0.33), ink=char.PROP_INK * 0.6)
        if style == "fishing":                 # a few lures pinned to the band
            for k, a in enumerate((-0.6, 0.2, 0.9)):
                lure = _link(fig, geo.sphere(f"{n}_lure{k}", R * 0.06, mat=_m(f"{n}_lurem{k}", ("#ff6f91", "#ffd05a", "#5ec8c0")[k])))
                _att(fig, lure, up @ _T(R * 0.98 * math.sin(a), -R * 0.98 * math.cos(a), R * 0.42), ink=char.PROP_INK * 0.6)
    elif style == "campaign":
        brim = _link(fig, geo.cyl(f"{n}_hbrim", R * 1.62, R * 0.05, mat=hm, segs=48, origin="center"))
        _att(fig, brim, _T(0, 0, R * 0.42), ink=char.HEAD_INK * 0.7)
        crown = _link(fig, geo.cyl(f"{n}_hcrown", R * 1.0, R * 0.74, mat=hm, r2=R * 0.6, segs=8))   # a pinched peak
        _att(fig, crown, _T(0, 0, R * 0.42) @ Matrix.Rotation(math.pi / 8, 4, "Z"), ink=char.HEAD_INK * 0.8)
        bd = _link(fig, geo.cyl(f"{n}_hband", R * 1.02, R * 0.12, mat=band, r2=R * 0.98, segs=8))
        _att(fig, bd, _T(0, 0, R * 0.43) @ Matrix.Rotation(math.pi / 8, 4, "Z"), ink=char.PROP_INK * 0.6)
    elif style == "headband":
        rr = R * (math.sqrt(1 - 0.48 ** 2) + 0.04)       # the head radius at that height (it floated at 1.03 R)
        ring = [(rr * math.cos(a), rr * math.sin(a), R * 0.48) for a in [i / 40 * 2 * math.pi for i in range(40)]]
        hb = _link(fig, geo.tube(f"{n}_hband", ring, R * 0.07, hm, None, cyclic=True))
        _att(fig, hb, ink=char.PROP_INK * 0.8)
    elif style == "bandana":
        cap = _link(fig, _shell(f"{n}_hband", R * 1.05, lambda c: c.z > 0.36, hm))
        _att(fig, cap, ink=char.HEAD_INK * 0.8)
        dots = _m(f"{n}_bdots", h.get("band", "#fbf6ee"), shade=0.85)
        for k in range(7):
            a = k / 7 * 2 * math.pi
            d = _link(fig, geo.sphere(f"{n}_bdot{k}", R * 0.05, mat=dots, segs=10, rings=6))
            _att(fig, d, _T(R * 0.92 * math.sin(a), R * 0.92 * math.cos(a), R * 0.5) @ _S(1, 0.3, 1), outline=False)
        for sx in (-1, 1):                      # the knot and two tails at the back
            k_ = _link(fig, geo.sphere(f"{n}_knot{sx}", R * 0.14, mat=hm, segs=14, rings=8))
            _att(fig, k_, _T(sx * R * 0.12, R * 1.0, R * 0.36), ink=char.PROP_INK)
            t_ = _link(fig, geo.sphere(f"{n}_tail{sx}", R * 0.12, mat=hm, segs=14, rings=8))
            geo.add_outline(t_, char.PROP_INK, mats.outline_mat())
            fig._attach(t_, _T(sx * R * 0.18, R * 1.05, R * 0.12) @ _S(0.7, 0.4, 1.8), to=("dangle", 1, sx))
    elif style not in ("headband",):
        import libparts_more
        libparts_more.hat(fig, h)


# ------------------------------------------------------------------ face, ears, neck, body
def sunglasses(fig, kind="dark", up=False, color="#1d1a24", frame="#1d1a24"):
    n = fig.name
    lens_m = char.toon_flat(f"{n}_lens", color, shade_mult=0.8, gloss=0.35)       # matte: a glossy lens turned clear in turns
    frm = _m(f"{n}_frame", frame, shade=0.8, gloss=0.9)
    if up:                                     # pushed up on the head
        base = _T(0, -R * 0.42, R * 0.86) @ Matrix.Rotation(-0.75, 4, "X")
    else:
        base = _T(0, -R * 0.99, R * 0.06)
    for sx in (-1, 1):
        lens = _link(fig, geo.sphere(f"{n}_sg{sx}", R * 0.18, mat=lens_m, segs=20, rings=12))
        shape = _S(1.25, 0.32, 0.9) if kind != "aviator" else _S(1.15, 0.3, 1.05)
        _att(fig, lens, base @ _T(sx * R * 0.29, 0, 0) @ shape, ink=char.PROP_INK * 0.9)
    br = _link(fig, geo.tube(f"{n}_sgbr", [(-R * 0.1, 0, R * 0.03), (0, -R * 0.02, R * 0.05), (R * 0.1, 0, R * 0.03)], 0.006, frm, None))
    _att(fig, br, base, outline=False)


def hoops(fig, color="#f0c14a", r=0.16):
    n = fig.name
    gm = char.toon_flat(f"{n}_hoop", color, shade_mult=0.72, gloss=0.95)
    for sx in (-1, 1):
        ring = _link(fig, geo.tube(f"{n}_hoop{sx}", [(0, R * r * math.cos(a), R * r * math.sin(a))
                                                     for a in [i / 16 * 2 * math.pi for i in range(16)]], 0.006, gm, None,
                                   cyclic=True))
        _att(fig, ring, _T(sx * R * 1.0, R * 0.02, -R * 0.42), outline=False)


def headphones_neck(fig, color="#2a2a30", cushion="#e9566b"):
    n, bw, bh, bd = fig.name, fig.bw, fig.bh, fig.bd
    dk = _m(f"{n}_hp", color, shade=0.8, gloss=0.5)
    band = _link(fig, geo.tube(f"{n}_hpband", [(-0.1, -bd * 0.25, bh * 0.47), (0, bd * 0.3, bh * 0.52),
                                               (0.1, -bd * 0.25, bh * 0.47)], 0.009, dk, None))
    _att(fig, band, to="body", outline=False)
    for sx in (-1, 1):                       # small cups resting on the collarbones (they read as shoulder tabs)
        cup = _link(fig, geo.cyl(f"{n}_hpcup{sx}", 0.032, 0.026, mat=_m(f"{n}_hpc", cushion), segs=20, origin="center"))
        _att(fig, cup, _T(sx * 0.1, -bd * 0.42, bh * 0.43) @ Matrix.Rotation(0.5, 4, "X"), to="body")


def chain_big(fig, color="#f0c14a", medal=True):
    n, bw, bh, bd = fig.name, fig.bw, fig.bh, fig.bd
    gold = char.toon_flat(f"{n}_bigchain", color, shade_mult=0.7, gloss=0.95)
    pts = [(-0.1, -bd * 0.3, bh * 0.43), (-0.07, -bd * 0.47, bh * 0.25), (0.0, -bd * 0.52, bh * 0.16),
           (0.07, -bd * 0.47, bh * 0.25), (0.1, -bd * 0.3, bh * 0.43)]
    ch = _link(fig, geo.tube(f"{n}_bigchainc", pts, 0.0085, gold, None))
    _att(fig, ch, to="body", outline=False)
    if medal:
        md = _link(fig, geo.cyl(f"{n}_medal", 0.034, 0.008, mat=gold, segs=24, origin="center"))
        _att(fig, md, _T(0, -bd * 0.535, bh * 0.1) @ Matrix.Rotation(math.pi / 2, 4, "X"), to="body", ink=char.PROP_INK * 0.7)


def tied_sleeves(fig, color="#3d6fa8", at="waist"):
    """Sleeves tied round the waist (coveralls) or, at="shoulders", a sweater knotted over the shoulders (a rolled band +
    a knot + two hanging sleeves at the front)."""
    n, bw, bh, bd = fig.name, fig.bw, fig.bh, fig.bd
    m = _m(f"{n}_tied", color, shade=0.72)
    z, rr = (-bh * 0.22, 0.53) if at != "shoulders" else (bh * 0.3, 0.45)
    ring = [((bw * rr) * math.cos(a), (bd * rr) * math.sin(a), z) for a in [i / 28 * 2 * math.pi for i in range(28)]]
    band = _link(fig, geo.tube(f"{n}_tiedr", ring, 0.022, m, None, cyclic=True))
    _att(fig, band, to="body", ink=char.PROP_INK * 0.8)
    knot = _link(fig, geo.sphere(f"{n}_tiedk", 0.04, mat=m, segs=16, rings=10))
    _att(fig, knot, _T(0, -bd * (rr + 0.03), z), to="body")
    for sx in (-1, 1):
        sl = _link(fig, geo.tube(f"{n}_tieds{sx}", [(sx * 0.01, -bd * (rr + 0.05), z), (sx * 0.05, -bd * (rr + 0.12), z - 0.08),
                                                     (sx * 0.06, -bd * (rr + 0.14), z - 0.15)], 0.02, m, None))
        _att(fig, sl, to="body", ink=char.PROP_INK * 0.8)


def build(fig):
    p = fig.spec.get("parts", {})
    if p.get("hair"):
        hair(fig, p["hair"])
    if p.get("hat"):
        hat(fig, p["hat"])
    for item in p.get("items", []):
        kind = item if isinstance(item, str) else item.get("kind")
        opt = {} if isinstance(item, str) else {k: v for k, v in item.items() if k != "kind"}
        if kind == "sunglasses":
            sunglasses(fig, **opt)
        elif kind == "sunglasses_up":
            sunglasses(fig, up=True, **opt)
        elif kind == "aviators":
            sunglasses(fig, kind="aviator", **opt)
        elif kind == "hoops":
            hoops(fig, **opt)
        elif kind == "headphones_neck":
            headphones_neck(fig, **opt)
        elif kind == "chain_big":
            chain_big(fig, **opt)
        elif kind == "tied_sleeves":
            tied_sleeves(fig, **{k: v for k, v in opt.items() if k in ("color", "at")})
        elif kind not in ("toothpick",):
            import libparts_more
            libparts_more.item(fig, kind, opt)
        if kind == "toothpick":
            tp = _link(fig, geo.cyl(f"{fig.name}_toothpick", 0.0035, R * 0.42, mat=_m(f"{fig.name}_tp", "#f0d9a4"), segs=6))
            _att(fig, tp, _T(R * 0.16, -R * 0.97, -R * 0.4) @ Matrix.Rotation(-1.35, 4, "Y") @ Matrix.Rotation(0.25, 4, "X"),
                  ink=char.PROP_INK * 0.4)
