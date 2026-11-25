# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Mr Miro
"""Set kit for our sunny seaside city (all our own designs; generic shapes, made-up words only)."""
import math
import os
import random

import bmesh
import bpy
from mathutils import Matrix, Vector

import geo
import mats
from core import srgb

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
FONTS = os.path.join(ROOT, "assets", "fonts")


def font(name):
    return geo.load_font(os.path.join(FONTS, name))


# ------------------------------------------------------------------ vegetation
def palm(name, loc, h=6.5, lean=(0.6, 0.2), seed=1, fronds=11, frond_len=2.6, coll=None):
    rnd = random.Random(seed)
    trunk_m = mats.painted("PalmTrunk", "#8f7a62", var=0.18, scale=2, detail_scale=60, bump=0.4, rough=0.9,
                           base2="#b9a688")
    leaf_m = mats.painted("PalmLeaf", "#3f8f3a", var=0.2, scale=1.2, detail_scale=8, bump=0.05, rough=0.6,
                          base2="#7bbf3e")
    leaf_m.use_backface_culling = False
    x, y, z = loc
    lx, ly = lean
    pts = []
    for i in range(7):
        t = i / 6
        pts.append((x + lx * t * t * 1.4, y + ly * t * t * 1.4, z + h * t))
    tr = geo.tube(f"{name}_trunk", pts, 0.2, trunk_m, coll, res=4, bevel_res=3,
                  taper=[1.25, 1.05, 0.95, 0.9, 0.85, 0.8, 0.75])
    top = Vector(pts[-1])
    # crown bulb
    geo.sphere(f"{name}_crown", 0.28, loc=top, mat=trunk_m, coll=coll, scale=(1, 1, 1.2))
    for k in range(fronds):
        yaw = 2 * math.pi * k / fronds + rnd.uniform(-0.2, 0.2)
        elev = rnd.uniform(-0.15, 0.55)
        L = frond_len * rnd.uniform(0.8, 1.15)
        fr = _frond(f"{name}_frond{k}", top, yaw, elev, L, leaf_m, coll, rnd)
        import ambient
        ambient.sway(fr, top, amp=0.05 + 0.03 * rnd.random(), freq=0.075 + 0.03 * rnd.random(), phase=seed * 1.3 + k * 0.9,
                     flutter=0.008)
    # coconuts
    for k in range(4):
        a = k * 1.7
        geo.sphere(f"{name}_coco{k}", 0.11, loc=top + Vector((0.18 * math.cos(a), 0.18 * math.sin(a), -0.2)),
                   mat=mats.painted("Coco", "#6b4a2a", var=0.1), coll=coll)
    return tr


def _frond(name, base, yaw, elev, L, mat, coll, rnd):
    bm = bmesh.new()
    n = 14
    d = Vector((math.cos(yaw) * math.cos(elev), math.sin(yaw) * math.cos(elev), math.sin(elev)))
    side = Vector((-math.sin(yaw), math.cos(yaw), 0))
    spine = []
    for i in range(n + 1):
        t = i / n
        p = base + d * (L * t) + Vector((0, 0, -L * 0.55 * t * t))
        spine.append(p)
    for i in range(1, n):
        t = i / n
        p = spine[i]
        nxt = spine[i + 1] - spine[i]
        ll = 0.75 * L * 0.42 * math.sin(math.pi * min(1.0, t * 1.05)) + 0.1
        for s in (-1, 1):
            tip = p + side * (s * ll) + nxt.normalized() * ll * 0.35 + Vector((0, 0, -ll * 0.45))
            v0 = bm.verts.new(p)
            v1 = bm.verts.new(p + nxt * 0.9)
            v2 = bm.verts.new(tip)
            bm.faces.new((v0, v1, v2))
    for i in range(n):
        a, b = spine[i], spine[i + 1]
        w = 0.03 * (1 - i / n) + 0.008
        v = [bm.verts.new(a - side * w), bm.verts.new(a + side * w), bm.verts.new(b + side * w), bm.verts.new(b - side * w)]
        bm.faces.new(v)
    ob = geo.obj_from_bm(name, bm, mat, coll=coll)
    return ob


def hedge(name, loc, size, coll=None, seed=3):
    m = mats.painted("Hedge", "#3e7f35", var=0.25, scale=3, detail_scale=30, bump=0.6, rough=0.85, base2="#6fb043")
    rnd = random.Random(seed)
    sx, sy, sz = size
    for i in range(max(2, int(sx / 0.5))):
        x = loc[0] - sx / 2 + (i + 0.5) * sx / max(2, int(sx / 0.5))
        geo.sphere(f"{name}_{i}", sz * 0.62, loc=(x, loc[1], loc[2] + sz * 0.45), mat=m, coll=coll,
                   scale=(1.0 + rnd.uniform(-0.1, 0.1), sy / sz, 0.9), segs=16, rings=10)


def flower_pot(name, loc, coll=None):
    geo.cyl(f"{name}_pot", 0.22, 0.4, loc=loc, mat=mats.painted("Terracotta", "#c8683f", var=0.1), coll=coll, r2=0.27)
    geo.sphere(f"{name}_plant", 0.32, loc=(loc[0], loc[1], loc[2] + 0.6), mat=mats.painted("Hedge", "#3e7f35"),
               coll=coll, scale=(1, 1, 0.85))
    for k in range(5):
        a = k * 1.25
        geo.sphere(f"{name}_fl{k}", 0.06, loc=(loc[0] + 0.25 * math.cos(a), loc[1] + 0.25 * math.sin(a), loc[2] + 0.75),
                   mat=mats.flat("Bloom", "#ff5f8f", rough=0.5), coll=coll)


# ------------------------------------------------------------------ cars (generic 80s shapes, not real models)
def _lerp_knots(knots, x):
    ks = sorted(knots)
    if x <= ks[0][0]:
        return ks[0][1]
    for (x0, y0), (x1, y1) in zip(ks, ks[1:]):
        if x <= x1:
            t = (x - x0) / (x1 - x0)
            t = t * t * (3 - 2 * t)
            return y0 + (y1 - y0) * t
    return ks[-1][1]


def car_body_mesh(name, Lc=4.5, W=1.8, kind="convertible", stations=28):
    """Lofted 80s body: cross-sections along X (rounded sides, tumblehome, crowned top), a wedge nose, a sloped hood,
    a long belt and a raised rear deck; smoothed by a subdivision surface. Front faces +X."""
    top = [(Lc / 2, 0.64), (Lc / 2 - 0.25, 0.75), (1.2, 0.84), (0.45, 0.9), (-1.2, 0.93), (-Lc / 2 + 0.3, 0.97),
           (-Lc / 2, 0.86)]
    half = [(Lc / 2, 0.74), (Lc / 2 - 0.3, 0.86), (1.0, 0.9), (-1.0, 0.9), (-Lc / 2 + 0.3, 0.88), (-Lc / 2, 0.8)]
    bm = bmesh.new()
    rings = []
    for i in range(stations + 1):
        x = Lc / 2 - Lc * i / stations
        zt = _lerp_knots(top, x)
        hw = _lerp_knots(half, x) * (W / 1.8)
        zb = 0.3 + 0.08 * max(0.0, (abs(x) - (Lc / 2 - 0.35)) / 0.35)
        right = [(0.0, zb), (0.8 * hw, zb), (hw, zb + 0.12), (hw, 0.64), (0.985 * hw, zt - 0.07), (0.9 * hw, zt - 0.005),
                 (0.45 * hw, zt + 0.012), (0.0, zt + 0.016)]
        left = [(-y, z) for y, z in reversed(right[1:-1])]
        ring = [bm.verts.new((x, y, z)) for y, z in right + left]
        rings.append(ring)
    m = len(rings[0])
    for a, b in zip(rings, rings[1:]):
        for k in range(m):
            k2 = (k + 1) % m
            bm.faces.new((a[k], a[k2], b[k2], b[k]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.shade_smooth()
    return me


def car(name, loc, yaw=0.0, color="#7fd3c7", kind="sedan", coll=None, plate="SUN 845", wheel_side=1):
    """A boxy 80s two/four-door, a wagon or a convertible. Front faces +X before yaw."""
    paint = mats.flat(f"CarPaint_{color}", color, rough=0.46, coat=0.22, spec=0.32)    # satin clear coat: the low sun spread, not a white blob
    chrome = mats.flat("Chrome", "#c9ced6", rough=0.32, metal=1.0)
    glass = mats.flat("CarGlassT", "#2a4b5c", rough=0.05, spec=0.8, alpha=0.55)
    rubber = mats.flat("Rubber", "#1b1a1e", rough=0.8)
    trim = mats.flat("CarTrim", "#26252b", rough=0.6)
    seat = mats.pbr("CarSeatLeather", "leather_white", tint="#efe4cc", tint_amt=0.5, scale=0.5)
    root = geo.empty(f"{name}", loc, coll)
    parts = []
    Lc, W = 4.5, 1.8
    me = car_body_mesh(f"{name}_body", Lc, W, kind)
    me.materials.append(paint)
    body = bpy.data.objects.new(f"{name}_body", me)
    (coll or bpy.context.scene.collection).objects.link(body)
    sub = body.modifiers.new("Smooth", "SUBSURF")
    sub.levels = 2
    sub.render_levels = 2
    parts.append(body)
    if kind == "convertible":            # tail fins
        for sy in (-1, 1):
            fb = bmesh.new()
            pts = [(-1.35, 0.92), (-Lc / 2 + 0.02, 0.95), (-Lc / 2 - 0.02, 1.1), (-1.95, 1.05)]
            v0 = [fb.verts.new((x, sy * 0.74 - 0.03, z)) for x, z in pts]
            v1 = [fb.verts.new((x, sy * 0.74 + 0.03, z)) for x, z in pts]
            fb.faces.new(v0)
            fb.faces.new(list(reversed(v1)))
            for k in range(4):
                k2 = (k + 1) % 4
                fb.faces.new((v0[k], v1[k], v1[k2], v0[k2]))
            bmesh.ops.recalc_face_normals(fb, faces=fb.faces)
            bmesh.ops.bevel(fb, geom=list(fb.edges), offset=0.012, segments=2, affect="EDGES")
            parts.append(geo.obj_from_bm(f"{name}_fin{sy}", fb, paint, coll=coll))
            parts.append(geo.cyl(f"{name}_finlamp{sy}", 0.035, 0.12, (-Lc / 2 - 0.0, sy * 0.74, 1.02),
                                 mats.flat("TailLamp", "#c4202f", rough=0.2, emission="#ff3040", estr=0.6),
                                 rot=(0, math.pi / 2, 0), origin="center", segs=14, coll=coll))
    arch = mats.flat("WheelArch", "#141318", rough=0.8)
    for ax in (-1.42, 1.42):                       # dark wheel arches cut into the flanks
        parts.append(geo.cyl(f"{name}_arch{ax}", 0.42, W + 0.012, (ax, 0, 0.36), arch, rot=(math.pi / 2, 0, 0),
                             origin="center", segs=28, coll=coll))
    parts.append(geo.box(f"{name}_skirt", (Lc * 0.98, W * 0.98, 0.18), (0, 0, 0.32), trim, bevel=0.03, coll=coll))
    if kind in ("sedan", "wagon"):
        cl = 2.2 if kind == "sedan" else 2.9
        cx = -0.25 if kind == "sedan" else -0.55
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        for v in bm.verts:
            v.co.x *= cl
            v.co.y *= W * 0.9
            v.co.z *= 0.52
            if v.co.z > 0:
                v.co.x *= 0.78 if kind == "sedan" else 0.92
                v.co.y *= 0.92
                if kind == "wagon" and v.co.x < 0:
                    v.co.x = -cl / 2 * 0.98
        bmesh.ops.translate(bm, vec=Vector((cx, 0, 1.18)), verts=bm.verts)
        cab = geo.obj_from_bm(f"{name}_cabin", bm, glass, coll=coll)
        parts.append(cab)
        roof = geo.box(f"{name}_roof", (cl * (0.76 if kind == "sedan" else 0.9), W * 0.84, 0.06), (cx, 0, 1.45), paint,
                       bevel=0.02, coll=coll)
        parts.append(roof)
        for s in (-1, 1):       # pillars
            parts.append(geo.box(f"{name}_pillar{s}", (0.08, 0.06, 0.5), (cx + s * cl * 0.44, W * 0.43, 1.18), paint,
                                 rot=(0, -s * 0.35, 0), coll=coll))
            parts.append(geo.box(f"{name}_pillarb{s}", (0.08, 0.06, 0.5), (cx + s * cl * 0.44, -W * 0.43, 1.18), paint,
                                 rot=(0, -s * 0.35, 0), coll=coll))
    else:   # convertible: windshield frame, seats, dash, steering wheel
        parts.append(geo.box(f"{name}_wind", (0.05, W * 0.86, 0.38), (0.45, 0, 1.12), glass, rot=(0, -0.45, 0),
                             coll=coll))
        parts.append(geo.box(f"{name}_windframe", (0.06, W * 0.88, 0.04), (0.37, 0, 1.3), chrome, coll=coll))
        carpet = mats.pbr("CarCarpet", "rough_linen", tint="#3a2f3a", tint_amt=0.85, scale=0.35)
        insert = mats.pbr(f"CarSeatInsert_{color}", "leather_white", tint=color, tint_amt=0.7, scale=0.5)
        parts.append(geo.box(f"{name}_cockpit", (2.0, W * 0.8, 0.1), (-0.4, 0, 0.95), carpet, coll=coll))
        for s in (-1, 1):
            parts.append(geo.box(f"{name}_doorcap{s}", (1.9, 0.05, 0.03), (-0.35, s * W * 0.41, 1.23), chrome, bevel=0.01, coll=coll))
        parts.append(geo.cyl(f"{name}_mstalk", 0.008, 0.13, (0.37, 0.0, 1.3), chrome, segs=8, coll=coll))
        parts.append(geo.box(f"{name}_mirror", (0.03, 0.2, 0.06), (0.37, 0.0, 1.46), chrome, bevel=0.01, coll=coll))
        dice = mats.flat("FuzzyDice", "#fff6ea", rough=0.95)
        dot = mats.flat("DiceDot", "#1b1a1e")
        for di, (dy, dz) in enumerate(((0.04, 1.37), (0.08, 1.34))):
            parts.append(geo.cyl(f"{name}_dstring{di}", 0.002, 1.43 - dz - 0.025, (0.335, dy, dz + 0.025), dot, segs=4, coll=coll))
            parts.append(geo.box(f"{name}_die{di}", (0.045, 0.045, 0.045), (0.335, dy, dz), dice, bevel=0.012, rot=(0.3 * di, 0.2, 0.5 + di), coll=coll))
        for s in (-1, 1):
            parts.append(geo.box(f"{name}_seat{s}", (0.5, 0.55, 0.12), (-0.25, s * 0.42, 1.02), seat, bevel=0.04,
                                 coll=coll))
            parts.append(geo.box(f"{name}_back{s}", (0.14, 0.55, 0.55), (-0.55, s * 0.42, 1.25), insert, bevel=0.05,
                                 rot=(0, -0.2, 0), coll=coll))
            for k in range(4):           # rolled vertical pleats on the seat back
                parts.append(geo.cyl(f"{name}_bpleat{s}{k}", 0.032, 0.44, (-0.465, s * 0.42 - 0.15 + k * 0.1, 1.04),
                                     insert if k % 2 == 0 else seat, rot=(0, -0.2, 0), segs=12, coll=coll))
            for k in range(5):           # rolled pleats
                parts.append(geo.cyl(f"{name}_pleat{s}{k}", 0.035, 0.42, (-0.475 + 0.0, s * 0.42 - 0.2 + k * 0.1, 1.03),
                                     insert if k % 2 == 0 else seat, rot=(0, -0.2, 0), segs=12, coll=coll))
        dash = mats.pbr(f"CarDashPad_{color}", "leather_white", tint=color, tint_amt=0.55, scale=0.5)
        parts.append(geo.box(f"{name}_dash", (0.3, W * 0.8, 0.2), (0.36, 0, 1.19), dash, bevel=0.04, coll=coll))
        parts.append(geo.box(f"{name}_dashtrim", (0.02, W * 0.8, 0.025), (0.185, 0, 1.25), chrome, coll=coll))
        face_m = mats.flat("GaugeFace", "#f6f1e4", rough=0.3)
        for gi, gy in enumerate((-0.12, 0.0, 0.12)):          # three round gauges in front of the driver
            gy2 = 0.42 * wheel_side + gy
            parts.append(geo.cyl(f"{name}_grim{gi}", 0.05, 0.02, (0.195, gy2, 1.16), chrome, rot=(0, math.pi / 2, 0),
                                 origin="center", segs=20, coll=coll))
            parts.append(geo.cyl(f"{name}_gface{gi}", 0.042, 0.02, (0.19, gy2, 1.16), face_m, rot=(0, math.pi / 2, 0),
                                 origin="center", segs=20, coll=coll))
            parts.append(geo.box(f"{name}_gneedle{gi}", (0.005, 0.004, 0.032), (0.178, gy2 + 0.008, 1.17), mats.flat("Needle", "#e2424f"),
                                 rot=(0.6 - 0.5 * gi, 0, 0), coll=coll))
        parts.append(geo.box(f"{name}_radio", (0.02, 0.22, 0.07), (0.19, 0.0, 1.12), chrome, bevel=0.01, coll=coll))
        # from the dash face up and back into the wheel hub at (0.02, 1.3): +Z tilted toward -X by atan(0.17 / 0.18)
        col_ = geo.cyl(f"{name}_column", 0.025, 0.26, (0.19, 0.42 * wheel_side, 1.12), rubber, rot=(0, -math.atan2(0.17, 0.18), 0),
                       segs=10, coll=coll)
        parts.append(geo.sphere(f"{name}_hub", 0.035, loc=(0.02, 0.42 * wheel_side, 1.3), mat=chrome, coll=coll, segs=12, rings=6))
        parts.append(col_)
        sw = geo.tube(f"{name}_wheel", [(0.14 * math.cos(a), 0.14 * math.sin(a), 0) for a in
                                         [i / 16 * 2 * math.pi for i in range(16)]], 0.02, rubber, coll, cyclic=True)
        sw.location = (0.02, 0.42 * wheel_side, 1.3)
        sw.rotation_euler = (0, math.radians(-60), 0)
        parts.append(sw)
    for sx in (-1, 1):
        for sy in (-1, 1):
            wx, wy = sx * 1.42, sy * (W / 2 - 0.12)
            parts.append(geo.cyl(f"{name}_tire{sx}{sy}", 0.33, 0.24, (wx, wy, 0.33), rubber, rot=(math.pi / 2, 0, 0),
                                 origin="center", segs=24, coll=coll))
            parts.append(geo.cyl(f"{name}_hub{sx}{sy}", 0.2, 0.02, (wx, wy + sy * 0.125, 0.33), chrome,
                                 rot=(math.pi / 2, 0, 0), origin="center", segs=16, coll=coll))
    for sx in (-1, 1):
        parts.append(geo.cyl(f"{name}_bumper{sx}", 0.075, W * 0.98, (sx * (Lc / 2 + 0.03), 0, 0.42), chrome,
                             rot=(math.pi / 2, 0, 0), origin="center", segs=20, coll=coll))
        for sy in (-1, 1):
            parts.append(geo.sphere(f"{name}_bcap{sx}{sy}", 0.075, loc=(sx * (Lc / 2 + 0.03), sy * W * 0.49, 0.42), mat=chrome,
                                    coll=coll, segs=16, rings=8))
            if sx > 0:
                for k, yy in enumerate((0.5, 0.71)):
                    parts.append(geo.cyl(f"{name}_hbez{sy}{k}", 0.085, 0.05, (Lc / 2 - 0.02, sy * yy, 0.62), chrome,
                                         rot=(0, math.pi / 2, 0), origin="center", segs=24, coll=coll))
                    parts.append(geo.cyl(f"{name}_head{sy}{k}", 0.068, 0.05, (Lc / 2 + 0.0, sy * yy, 0.62),
                                         mats.flat("HeadLamp", "#fff7e0", rough=0.1, emission="#fff4d8", estr=0.25),
                                         rot=(0, math.pi / 2, 0), origin="center", segs=24, coll=coll))
            else:
                parts.append(geo.box(f"{name}_tail{sy}", (0.04, 0.4, 0.14), (-Lc / 2 - 0.01, sy * 0.6, 0.72),
                                     mats.flat("TailLamp", "#c4202f", rough=0.2, emission="#ff3040", estr=0.3),
                                     coll=coll))
    parts.append(geo.box(f"{name}_grille", (0.03, 0.62, 0.17), (Lc / 2 - 0.02, 0, 0.6), trim, coll=coll))
    for k in range(5):
        parts.append(geo.box(f"{name}_gbar{k}", (0.035, 0.62, 0.012), (Lc / 2 - 0.005, 0, 0.53 + k * 0.035), chrome, coll=coll))
    parts.append(geo.box(f"{name}_gframe", (0.04, 0.66, 0.2), (Lc / 2 - 0.03, 0, 0.6), chrome, bevel=0.02, coll=coll))
    # 80s detailing: chrome side strips, whitewall rings, mirrors, wrap-around tail lamps, hood line
    white = mats.flat("Whitewall", "#f4f1ea", rough=0.6)
    for sy in (-1, 1):
        parts.append(geo.tube(f"{name}_strip{sy}", [(Lc * 0.43, sy * W * 0.462, 0.7), (0.0, sy * W * 0.5, 0.72),
                                                     (-Lc * 0.42, sy * W * 0.47, 0.74)], 0.012, chrome, coll))
        parts.append(geo.box(f"{name}_mirror{sy}", (0.1, 0.12, 0.08), (0.55, sy * (W / 2 + 0.06), 1.02), paint, bevel=0.02, coll=coll))
        parts.append(geo.box(f"{name}_wrap{sy}", (0.25, 0.04, 0.13), (-Lc / 2 + 0.12, sy * (W / 2 + 0.005), 0.72),
                             mats.flat("TailLamp", "#c4202f", rough=0.2, emission="#ff3040", estr=0.3), coll=coll))
        for sx in (-1, 1):
            parts.append(geo.cyl(f"{name}_ww{sx}{sy}", 0.27, 0.02, (sx * 1.42, sy * (W / 2 + 0.005), 0.33), white,
                                 rot=(math.pi / 2, 0, 0), origin="center", segs=24, coll=coll))
            parts.append(geo.cyl(f"{name}_wwi{sx}{sy}", 0.2, 0.025, (sx * 1.42, sy * (W / 2 + 0.01), 0.33), chrome,
                                 rot=(math.pi / 2, 0, 0), origin="center", segs=16, coll=coll))
    pl = geo.box(f"{name}_plate", (0.02, 0.4, 0.13), (-Lc / 2 - 0.05, 0, 0.5), mats.flat("Plate", "#f4f1e6"), coll=coll)
    parts.append(pl)
    t = geo.text(f"{name}_platetxt", plate, size=0.085, loc=(-Lc / 2 - 0.065, 0, 0.5), rot=(math.pi / 2, 0, -math.pi / 2),
                 mat=mats.flat("PlateInk", "#203a7a"), font=font("Bungee-Regular.ttf"), coll=coll)
    parts.append(t)
    for p in parts:
        p.parent = root
    root.rotation_euler = (0, 0, yaw)
    return root


# ------------------------------------------------------------------ buildings
def window_row(prefix, x0, x1, z, y, w=1.0, h=1.3, gap=0.6, coll=None, glass="#2b4b66", frame="#f7f3ea",
               face=-1, blinds_seed=None):
    gm = mats.flat(f"Glass_{glass}", glass, rough=0.08, spec=0.7)
    fm = mats.painted(f"Frame_{frame}", frame, var=0.03, bump=0.02)
    n = max(1, int((x1 - x0 + gap) / (w + gap)))
    span = n * w + (n - 1) * gap
    start = (x0 + x1) / 2 - span / 2 + w / 2
    rnd = random.Random(blinds_seed or 0)
    for i in range(n):
        x = start + i * (w + gap)
        geo.box(f"{prefix}_f{i}", (w + 0.12, 0.08, h + 0.12), (x, y + face * 0.02, z), fm, coll=coll)
        geo.box(f"{prefix}_g{i}", (w, 0.08, h), (x, y + face * 0.05, z), gm, coll=coll)
        geo.box(f"{prefix}_m{i}", (0.05, 0.1, h), (x, y + face * 0.07, z), fm, coll=coll)
        if blinds_seed is not None and rnd.random() < 0.5:
            bh = h * rnd.uniform(0.2, 0.6)
            geo.box(f"{prefix}_b{i}", (w * 0.96, 0.02, bh), (x, y + face * 0.085, z + h / 2 - bh / 2),
                    mats.flat(f"Blind{rnd.randint(0, 2)}", ("#f2e6d0", "#e9d8b8", "#d6e9ea")[rnd.randint(0, 2)]),
                    coll=coll)
        # AC unit on some windows
        if blinds_seed is not None and rnd.random() < 0.25:
            geo.box(f"{prefix}_ac{i}", (0.6, 0.45, 0.4), (x, y + face * 0.3, z - h / 2 + 0.25),
                    mats.painted("ACUnit", "#d9d6cf", var=0.08), bevel=0.02, coll=coll)


def deco_building(name, loc, size, wall="#f6c9b0", trim="#fbf6ec", accent="#5fc2b5", floors=3, coll=None, seed=1,
                  corner_round=True, fin_text=None, ground_floor=True, face=-1, openings=None, open_h=3.0):
    """Pastel art-deco block. loc = front-left-bottom corner (x, y=front face, z). Front faces -Y."""
    x, y, z = loc
    w, d, h = size
    wm = mats.pbr(f"StuccoPBR_{wall}", "white_stucco_02", tint=wall, tint_amt=0.85, scale=3.0, bump=0.6)
    tm = mats.painted(f"Trim_{trim}", trim, var=0.04, bump=0.05)
    am = mats.painted(f"Accent_{accent}", accent, var=0.05, bump=0.04)
    if openings:
        # ground floor walls only between the openings; the rest of the mass sits above them
        geo.box(f"{name}_mass", (w, d, h - open_h), (x + w / 2, y + d / 2, z + open_h + (h - open_h) / 2), wm, coll=coll)
        geo.box(f"{name}_back", (w, d - 3.0, open_h), (x + w / 2, y + 3.0 + (d - 3.0) / 2, z + open_h / 2), wm, coll=coll)
        edges = [x] + [v for o in sorted(openings) for v in (x + o[0], x + o[1])] + [x + w]
        for k in range(0, len(edges), 2):
            a, b = edges[k], edges[k + 1]
            if b - a > 0.01:
                geo.box(f"{name}_gw{k}", (b - a, 0.35, open_h), ((a + b) / 2, y + 0.175, z + open_h / 2), wm, coll=coll)
        geo.box(f"{name}_sideL", (0.3, 3.0, open_h), (x + 0.15, y + 1.5, z + open_h / 2), wm, coll=coll)
        geo.box(f"{name}_sideR", (0.3, 3.0, open_h), (x + w - 0.15, y + 1.5, z + open_h / 2), wm, coll=coll)
    else:
        geo.box(f"{name}_mass", (w, d, h), (x + w / 2, y + d / 2, z + h / 2), wm, coll=coll)
    if corner_round:
        geo.cyl(f"{name}_corner", 1.1, h + 0.6, (x + w, y + 0.9, z), wm, segs=40, coll=coll)
        for k in range(floors):
            geo.cyl(f"{name}_cband{k}", 1.16, 0.12, (x + w, y + 0.9, z + 3.0 * (k + 1)), tm, segs=40, coll=coll)
    fh = h / (floors + (0.4 if ground_floor else 0))
    gf = fh * 1.3 if ground_floor else 0
    for k in range(floors - (1 if ground_floor else 0)):
        zz = z + gf + fh * (k + 0.5)
        window_row(f"{name}_w{k}", x + 0.6, x + w - (1.6 if corner_round else 0.6), zz, y, w=1.1, h=fh * 0.48,
                   gap=0.7, coll=coll, blinds_seed=seed * 10 + k)
        # eyebrow ledge
        geo.box(f"{name}_eb{k}", (w - 0.4, 0.45, 0.1), (x + w / 2, y - 0.2, zz + fh * 0.3), tm, coll=coll)
        geo.box(f"{name}_band{k}", (w, 0.1, 0.18), (x + w / 2, y - 0.04, zz - fh * 0.38), am, coll=coll)
    # parapet with deco steps
    geo.box(f"{name}_par", (w + 0.1, d + 0.1, 0.35), (x + w / 2, y + d / 2, z + h + 0.17), tm, coll=coll)
    for k, (sx, sh) in enumerate(((0.5, 0.9), (0.33, 1.5), (0.17, 2.1))):
        geo.box(f"{name}_step{k}", (w * sx, 0.5, sh), (x + w / 2, y + 0.25, z + h + sh / 2), wm if k % 2 else tm, coll=coll)
    for i in range(3):
        geo.box(f"{name}_flute{i}", (0.14, 0.55, 2.0), (x + w / 2 + (i - 1) * 0.4, y + 0.2, z + h + 1.0), am, coll=coll)
    if fin_text:
        geo.box(f"{name}_fin", (0.3, 1.0, 5.0), (x + w - 0.2, y - 0.5, z + h - 1.6), tm, coll=coll)
        for i, ch in enumerate(fin_text):
            geo.text(f"{name}_fint{i}", ch, size=0.62, loc=(x + w - 0.2, y - 1.02, z + h + 0.4 - i * 0.62),
                     rot=(math.pi / 2, 0, 0), mat=am, extrude=0.03, font=font("Bungee-Regular.ttf"), coll=coll)
    return (x, y, z, w, d, h, gf)


def skyline(prefix, x0, x1, y, coll=None, seed=5, hmin=10, hmax=38):
    rnd = random.Random(seed)
    x = x0
    pal = ["#f3c7c1", "#f6e2b8", "#bfe2dc", "#e9d4ec", "#fbefe0", "#cfe0f2"]
    i = 0
    while x < x1:
        w = rnd.uniform(6, 14)
        h = rnd.uniform(hmin, hmax)
        col = pal[rnd.randint(0, len(pal) - 1)]
        m = mats.facade(f"Far_{col}", col)
        geo.box(f"{prefix}{i}", (w, 6, h), (x + w / 2, y, h / 2), m, coll=coll)
        # deco crown + a coloured band
        geo.box(f"{prefix}{i}_crown", (w * 0.6, 4, 1.6), (x + w / 2, y, h + 0.8), mats.painted(f"Far_{col}c", col, var=0.04), coll=coll)
        geo.box(f"{prefix}{i}_band", (w + 0.1, 6.1, 0.5), (x + w / 2, y, h - 0.6),
                mats.flat("FarBand", ("#5ec8c0", "#ff8fa3", "#ffd05a")[i % 3], rough=0.6), coll=coll)
        x += w + rnd.uniform(0.5, 4)
        i += 1


# ------------------------------------------------------------------ street furniture
def road(name, x0, x1, y0, y1, coll=None, lanes=2):
    asph = mats.pbr("RoadPBR", "road_damaged_clean", tint="#8c8a90", tint_amt=0.25, scale=5.0)
    geo.box(name, (x1 - x0, y1 - y0, 0.1), ((x0 + x1) / 2, (y0 + y1) / 2, -0.05), asph, coll=coll)
    paint = mats.flat("RoadPaint", "#f4eedb", rough=0.7)
    yel = mats.flat("RoadYellow", "#f2c230", rough=0.7)
    yc = (y0 + y1) / 2
    for s in (-0.08, 0.08):
        geo.box(f"{name}_yc{s}", (x1 - x0, 0.1, 0.012), ((x0 + x1) / 2, yc + s, 0.006), yel, coll=coll)
    x = x0
    k = 0
    while x < x1:
        for yy in (y0 + (y1 - y0) * 0.25, y0 + (y1 - y0) * 0.75) if lanes >= 4 else ():
            geo.box(f"{name}_d{k}_{yy:.0f}", (3.0, 0.12, 0.012), (x + 1.5, yy, 0.006), paint, coll=coll)
        x += 9
        k += 1
    for yy in (y0 + 0.25, y1 - 0.25):
        geo.box(f"{name}_edge{yy:.0f}", (x1 - x0, 0.12, 0.012), ((x0 + x1) / 2, yy, 0.006), paint, coll=coll)


def sidewalk(name, x0, x1, y0, y1, coll=None, h=0.15, color="#c9bba6"):
    m = mats.pbr(f"WalkPBR_{color}", "concrete_pavement", tint=color, tint_amt=0.45, scale=2.4)
    geo.box(name, (x1 - x0, y1 - y0, h), ((x0 + x1) / 2, (y0 + y1) / 2, h / 2), m, coll=coll)
    joint = mats.flat("Joint", "#a59d90", rough=0.9)
    x = x0 + 1.5
    k = 0
    while x < x1:
        geo.box(f"{name}_j{k}", (0.025, y1 - y0, 0.004), (x, (y0 + y1) / 2, h + 0.002), joint, coll=coll)
        x += 1.5
        k += 1
    geo.box(f"{name}_curb", (x1 - x0, 0.18, h + 0.02), ((x0 + x1) / 2, y0 + 0.09, (h + 0.02) / 2),
            mats.painted("Curb", "#e8e2d6", var=0.05), coll=coll)


def lamp_post(name, loc, h=5.5, coll=None, arm=1.2, yaw=0.0):
    m = mats.flat("PoleGreen", "#2f5d55", rough=0.5, metal=0.4)
    x, y, z = loc
    geo.cyl(f"{name}_pole", 0.07, h, loc, m, segs=12, coll=coll)
    geo.cyl(f"{name}_base", 0.14, 0.5, loc, m, segs=12, coll=coll)
    ax, ay = math.cos(yaw) * arm, math.sin(yaw) * arm
    geo.tube(f"{name}_arm", [(x, y, z + h - 0.3), (x + ax * 0.5, y + ay * 0.5, z + h + 0.1), (x + ax, y + ay, z + h)],
             0.04, m, coll)
    geo.sphere(f"{name}_lamp", 0.2, loc=(x + ax, y + ay, z + h - 0.1), mat=mats.flat("LampGlass", "#fff6e2", rough=0.2),
               coll=coll, scale=(1.3, 1.3, 0.6))


def hydrant(name, loc, coll=None):
    m = mats.flat("Hydrant", "#e9c330", rough=0.45)
    geo.cyl(f"{name}_b", 0.14, 0.55, loc, m, segs=16, coll=coll)
    geo.sphere(f"{name}_t", 0.15, loc=(loc[0], loc[1], loc[2] + 0.55), mat=m, coll=coll, scale=(1, 1, 0.7))
    for s in (-1, 1):
        geo.cyl(f"{name}_n{s}", 0.06, 0.12, (loc[0] + s * 0.18, loc[1], loc[2] + 0.38), m, rot=(0, math.pi / 2, 0),
                origin="center", segs=12, coll=coll)


def trash_can(name, loc, coll=None, color="#3e6f8f"):
    m = mats.painted(f"Bin_{color}", color, var=0.08)
    geo.cyl(f"{name}", 0.3, 0.95, loc, m, segs=20, coll=coll)
    geo.cyl(f"{name}_lid", 0.33, 0.08, (loc[0], loc[1], loc[2] + 0.95), mats.flat("BinLid", "#2b2b33"), segs=20, coll=coll)


def newsbox(name, loc, coll=None, color="#d6453d", word="DAILY TIDE"):
    m = mats.flat(f"News_{color}", color, rough=0.4)
    geo.box(f"{name}", (0.5, 0.45, 0.9), (loc[0], loc[1], loc[2] + 0.45), m, bevel=0.02, coll=coll)
    geo.box(f"{name}_win", (0.4, 0.02, 0.3), (loc[0], loc[1] - 0.23, loc[2] + 0.7), mats.flat("NewsPaper", "#efe9da"),
            coll=coll)
    geo.text(f"{name}_t", word, size=0.06, loc=(loc[0], loc[1] - 0.245, loc[2] + 0.78), mat=mats.flat("NewsInk", "#1d1b22"),
             font=font("Bungee-Regular.ttf"), coll=coll)


def ice_chest(name, loc, coll=None, word="ICE"):
    m = mats.painted("IceBox", "#f3f6f8", var=0.04)
    geo.box(f"{name}", (1.3, 0.75, 1.3), (loc[0], loc[1], loc[2] + 0.65), m, bevel=0.03, coll=coll)
    geo.box(f"{name}_band", (1.32, 0.77, 0.35), (loc[0], loc[1], loc[2] + 1.05), mats.flat("IceBlue", "#2f7fd0"), coll=coll)
    geo.text(f"{name}_t", word, size=0.28, loc=(loc[0], loc[1] - 0.39, loc[2] + 1.05), mat=mats.flat("White", "#ffffff"),
             font=font("Bungee-Regular.ttf"), coll=coll, extrude=0.005)


def bench(name, loc, yaw=0.0, coll=None, color="#e8a35d"):
    wood = mats.painted(f"Bench_{color}", color, var=0.1, detail_scale=40)
    iron = mats.flat("Iron", "#2e2c33", rough=0.5, metal=0.6)
    root = geo.empty(name, loc, coll)
    ps = [geo.box(f"{name}_s{i}", (1.6, 0.1, 0.04), (0, -0.15 + i * 0.12, 0.45), wood, coll=coll) for i in range(3)]
    ps += [geo.box(f"{name}_b{i}", (1.6, 0.04, 0.1), (0, 0.18, 0.6 + i * 0.13), wood, coll=coll) for i in range(2)]
    for s in (-1, 1):
        ps.append(geo.box(f"{name}_l{s}", (0.06, 0.4, 0.45), (s * 0.7, 0, 0.225), iron, coll=coll))
    for p in ps:
        p.parent = root
    root.rotation_euler = (0, 0, yaw)
    return root


def utility_pole(name, loc, h=9.0, coll=None):
    m = mats.painted("PoleWood", "#7a6048", var=0.12, detail_scale=50, bump=0.3)
    geo.cyl(f"{name}", 0.13, h, loc, m, segs=10, coll=coll)
    geo.box(f"{name}_x", (0.12, 1.8, 0.12), (loc[0], loc[1], loc[2] + h - 0.6), m, coll=coll)
    geo.cyl(f"{name}_tr", 0.25, 0.8, (loc[0] + 0.3, loc[1], loc[2] + h - 2.0), mats.flat("Transformer", "#8a8f96", metal=0.5),
            coll=coll)


def wire(name, a, b, sag=0.6, coll=None):
    a, b = Vector(a), Vector(b)
    pts = [a.lerp(b, t) + Vector((0, 0, -sag * 4 * t * (1 - t))) for t in (0, 0.25, 0.5, 0.75, 1.0)]
    geo.tube(name, pts, 0.012, mats.flat("Wire", "#1f1d22"), coll)


def gull(name, loc, span=0.9, flap=0.3, yaw=0.0, coll=None):
    """A simple gull in flight: white toon body + grey-tipped wings with a thin ink outline (reads at distance)."""
    import char
    bm_ = char.toon_flat("GullBody", "#fbfbf8", shade_mult=0.8, gloss=0.3)
    root = geo.empty(name, loc, coll)
    b = geo.sphere(f"{name}_b", 0.1, mat=bm_, coll=coll, scale=(2.2, 0.8, 0.7))
    geo.add_outline(b, 0.012, mats.outline_mat())
    parts = [b]
    _gull_flap = True
    for s in (-1, 1):
        bm = bmesh.new()
        v = [bm.verts.new(p) for p in ((0.05, 0, 0), (-0.12, 0, 0), (-0.05, s * span * 0.5, flap * 0.3),
                                       (0.12, s * span * 0.95, -flap * 0.2 + 0.05))]
        bm.faces.new(v)
        w = geo.obj_from_bm(f"{name}_w{s}", bm, bm_, coll=coll)
        w.data.materials.append(mats.outline_mat())
        parts.append(w)
    for p in parts:
        p.parent = root
    root.rotation_euler = (0, 0, yaw)
    import ambient
    fwd = (math.cos(yaw) * 0.045, math.sin(yaw) * 0.045, 0.0)
    ambient.flap(root, parts[1:], speed=0.5 + 0.1 * (sum(map(ord, name)) % 5) / 5, phase=(sum(map(ord, name)) % 17) * 0.4, glide=fwd)
    return root


# ------------------------------------------------------------------ water, sand
def sea(name, x0, x1, y0, y1, z=0.0, coll=None, shallow="#47dcd2", deep="#1b8fc0"):
    m = mats.water("Sea", shallow, deep)
    return geo.plane(name, x1 - x0, y1 - y0, loc=((x0 + x1) / 2, (y0 + y1) / 2, z), mat=m, coll=coll)


def sand(name, x0, x1, y0, y1, coll=None, seed=2, amp=0.06, res=60, color="#f1e4c6"):
    m = mats.pbr(f"SandPBR_{color}", "coast_sand_04", tint=color, tint_amt=0.88, scale=3.5)
    bm = bmesh.new()
    nx = res
    ny = max(2, int(res * (y1 - y0) / (x1 - x0)))
    rnd = random.Random(seed)
    ph = [rnd.uniform(0, 6.28) for _ in range(6)]
    verts = []
    for j in range(ny + 1):
        row = []
        for i in range(nx + 1):
            x = x0 + (x1 - x0) * i / nx
            y = y0 + (y1 - y0) * j / ny
            zz = amp * (math.sin(x * 0.7 + ph[0]) * math.cos(y * 0.5 + ph[1]) + 0.5 * math.sin(x * 1.9 + y * 1.3 + ph[2]))
            row.append(bm.verts.new((x, y, zz)))
        verts.append(row)
    for j in range(ny):
        for i in range(nx):
            bm.faces.new((verts[j][i], verts[j][i + 1], verts[j + 1][i + 1], verts[j + 1][i]))
    return geo.obj_from_bm(name, bm, m, smooth=True, coll=coll)


def foam_line(name, x0, x1, y, coll=None, seed=4):
    m = mats.flat("Foam", "#ffffff", rough=0.5)
    rnd = random.Random(seed)
    x = x0
    k = 0
    while x < x1:
        L = rnd.uniform(1.5, 4.0)
        geo.box(f"{name}{k}", (L, rnd.uniform(0.15, 0.35), 0.02), (x + L / 2, y + rnd.uniform(-0.25, 0.25), 0.01), m,
                bevel=0.008, coll=coll)
        x += L + rnd.uniform(0.2, 1.2)
        k += 1


def umbrella(name, loc, color="#ff7a8a", color2="#fff3e4", coll=None, tilt=0.15):
    pole = mats.flat("UmbPole", "#f5f1ea")
    x, y, z = loc
    geo.cyl(f"{name}_p", 0.03, 2.3, loc, pole, segs=8, coll=coll, rot=(tilt, 0, 0))
    bm = bmesh.new()
    n = 12
    c = bm.verts.new((0, 0, 0.35))
    ring = [bm.verts.new((1.2 * math.cos(2 * math.pi * i / n), 1.2 * math.sin(2 * math.pi * i / n), 0)) for i in range(n)]
    for i in range(n):
        f = bm.faces.new((c, ring[i], ring[(i + 1) % n]))
        f.material_index = i % 2
    ob = geo.obj_from_bm(f"{name}_c", bm, [mats.flat(f"Umb_{color}", color, rough=0.6),
                                            mats.flat(f"Umb_{color2}", color2, rough=0.6)], coll=coll)
    ob.location = (x, y - math.sin(tilt) * 2.3, z + 2.25)
    ob.rotation_euler = (tilt, 0, 0)
    import ambient
    ambient.sway(ob, (x, y, z + 0.3), amp=0.012, freq=0.11, phase=x * 0.7 + y, flutter=0.002)


def towel(name, loc, color="#ffd05a", stripe="#ff6f91", yaw=0.0, coll=None):
    geo.box(f"{name}", (0.8, 1.7, 0.02), (loc[0], loc[1], loc[2] + 0.01),
            mats.pbr(f"TowelT_{color}", "terry_cloth", tint=color, tint_amt=0.75, scale=0.5),
            rot=(0, 0, yaw), coll=coll)
    geo.box(f"{name}_s", (0.8, 0.2, 0.025), (loc[0], loc[1], loc[2] + 0.012),
            mats.pbr(f"TowelT_{stripe}", "terry_cloth", tint=stripe, tint_amt=0.75, scale=0.5),
            rot=(0, 0, yaw), coll=coll)


def lifeguard_tower(name, loc, coll=None, color="#ffb07a", accent="#5ec8c0"):
    x, y, z = loc
    wood = mats.painted(f"LG_{color}", color, var=0.08)
    acc = mats.painted(f"LG_{accent}", accent, var=0.05)
    white = mats.painted("LGWhite", "#fbf8f0", var=0.03)
    for sx in (-1, 1):
        for sy in (-1, 1):
            geo.box(f"{name}_leg{sx}{sy}", (0.14, 0.14, 2.2), (x + sx * 1.0, y + sy * 0.9, z + 1.1), white, coll=coll)
    geo.box(f"{name}_deck", (2.8, 2.6, 0.15), (x, y, z + 2.25), white, coll=coll)
    geo.box(f"{name}_hut", (2.2, 2.0, 1.7), (x, y + 0.1, z + 3.15), wood, bevel=0.05, coll=coll)
    geo.box(f"{name}_win", (1.6, 0.05, 0.6), (x, y - 0.92, z + 3.4), mats.flat("LGGlass", "#2c4e63", rough=0.1), coll=coll)
    geo.box(f"{name}_roof", (2.6, 2.4, 0.2), (x, y + 0.1, z + 4.1), acc, bevel=0.05, coll=coll)
    geo.box(f"{name}_ramp", (0.8, 2.6, 0.08), (x, y - 2.2, z + 1.1), white, rot=(-0.75, 0, 0), coll=coll)
    for k in range(5):
        geo.box(f"{name}_rail{k}", (0.05, 0.05, 0.9), (x - 1.35 + k * 0.67, y - 1.28, z + 2.75), white, coll=coll)
    geo.box(f"{name}_railtop", (2.8, 0.06, 0.06), (x, y - 1.28, z + 3.2), white, coll=coll)
    geo.text(f"{name}_n", "7", size=0.6, loc=(x + 0.75, y - 0.93, z + 3.3), mat=mats.flat("LGNum", "#e2424f"),
             font=font("Bungee-Regular.ttf"), coll=coll)


# ------------------------------------------------------------------ gym gear
def barbell(name, coll=None, length=1.8, plate_r=0.22):
    """Barbell along local X, centred at the origin. Returns the root empty."""
    steel = mats.flat("Steel", "#c9ccd3", rough=0.25, metal=1.0)
    plate = mats.flat("PlateBlack", "#23222a", rough=0.5)
    pc = mats.flat("PlateColor", "#e2424f", rough=0.45)
    root = geo.empty(name, (0, 0, 0), coll)
    ps = [geo.cyl(f"{name}_bar", 0.016, length, (-length / 2, 0, 0), steel, rot=(0, math.pi / 2, 0), segs=12, coll=coll,
                  origin="bottom")]
    for s in (-1, 1):
        for k, (r, m) in enumerate(((plate_r, plate), (plate_r * 0.82, pc))):
            ps.append(geo.cyl(f"{name}_pl{s}{k}", r, 0.045, (s * (length / 2 - 0.25 - k * 0.05), 0, 0), m,
                              rot=(0, math.pi / 2, 0), origin="center", segs=24, coll=coll))
        ps.append(geo.cyl(f"{name}_col{s}", 0.03, 0.04, (s * (length / 2 - 0.36), 0, 0), steel, rot=(0, math.pi / 2, 0),
                          origin="center", segs=12, coll=coll))
    for p in ps:
        p.parent = root
    return root


def dumbbell(name, coll=None, color="#2f9fd8", size=1.0):
    root = geo.empty(name, (0, 0, 0), coll)
    steel = mats.flat("Steel", "#c9ccd3", rough=0.25, metal=1.0)
    m = mats.flat(f"DB_{color}", color, rough=0.45)
    dark = mats.flat("DBDark", "#2a2a31", rough=0.5)
    ps = [geo.cyl(f"{name}_h", 0.017 * size, 0.24 * size, (-0.12 * size, 0, 0), steel, rot=(0, math.pi / 2, 0), segs=10,
                  coll=coll)]
    for s in (-1, 1):
        ps.append(geo.cyl(f"{name}_w{s}", 0.06 * size, 0.05 * size, (s * 0.1 * size, 0, 0), dark,
                          rot=(0, math.pi / 2, 0), origin="center", segs=6, coll=coll))
        ps.append(geo.cyl(f"{name}_c{s}", 0.045 * size, 0.03 * size, (s * 0.135 * size, 0, 0), m,
                          rot=(0, math.pi / 2, 0), origin="center", segs=6, coll=coll))
    for p in ps:
        p.parent = root
    return root


def bench_press(name, loc, yaw=0.0, coll=None):
    x, y, z = loc
    frame = mats.flat("GymFrame", "#2f3a47", rough=0.4, metal=0.5)
    pad = mats.painted("GymPad", "#e2424f", var=0.05, bump=0.05)
    root = geo.empty(name, loc, coll)
    ps = [geo.box(f"{name}_pad", (0.32, 1.3, 0.1), (0, 0.1, 0.48), pad, bevel=0.03, coll=coll)]
    for sy in (-0.35, 0.55):
        ps.append(geo.box(f"{name}_leg{sy}", (0.08, 0.08, 0.44), (0, sy, 0.22), frame, coll=coll))
        ps.append(geo.box(f"{name}_foot{sy}", (0.5, 0.08, 0.05), (0, sy, 0.025), frame, coll=coll))
    for sx in (-1, 1):
        ps.append(geo.box(f"{name}_up{sx}", (0.07, 0.07, 1.15), (sx * 0.42, -0.55, 0.575), frame, coll=coll))
        ps.append(geo.box(f"{name}_hook{sx}", (0.1, 0.12, 0.05), (sx * 0.42, -0.6, 1.08), frame, coll=coll))
    for p in ps:
        p.parent = root
    root.rotation_euler = (0, 0, yaw)
    return root


def pullup_bars(name, loc, coll=None, n=3, w=1.4, h=2.4):
    x, y, z = loc
    steel = mats.flat("SteelPaint", "#5ec8c0", rough=0.35, metal=0.3)
    for i in range(n + 1):
        geo.cyl(f"{name}_post{i}", 0.06, h, (x + i * w, y, z), steel, segs=12, coll=coll)
    for i in range(n):
        hh = h - 0.1 - 0.25 * (i % 2)
        geo.cyl(f"{name}_bar{i}", 0.025, w, (x + i * w, y, z + hh), mats.flat("Steel", "#c9ccd3", rough=0.25, metal=1.0),
                rot=(0, math.pi / 2, 0), segs=10, coll=coll)


def db_rack(name, loc, coll=None, n=6):
    x, y, z = loc
    frame = mats.flat("GymFrame", "#2f3a47", rough=0.4, metal=0.5)
    geo.box(f"{name}_t0", (2.0, 0.5, 0.06), (x, y, z + 0.55), frame, rot=(0.2, 0, 0), coll=coll)
    geo.box(f"{name}_t1", (2.0, 0.5, 0.06), (x, y + 0.45, z + 0.85), frame, rot=(0.2, 0, 0), coll=coll)
    for sx in (-1, 1):
        geo.box(f"{name}_l{sx}", (0.08, 0.9, 0.9), (x + sx * 0.96, y + 0.2, z + 0.45), frame, coll=coll)
    cols = ["#2f9fd8", "#e2424f", "#f2c230", "#5ec8c0", "#ff8fa3", "#7a6cf0"]
    for i in range(n):
        for row, (yy, zz, sc) in enumerate(((y, z + 0.66, 0.9 + i * 0.06), (y + 0.45, z + 0.96, 1.0 + i * 0.07))):
            d = dumbbell(f"{name}_db{row}{i}", coll, cols[(i + row) % len(cols)], sc)
            d.location = (x - 0.8 + i * 0.32, yy, zz)
            d.rotation_euler = (0, 0, math.pi / 2)


def kettlebell(name, loc, color="#23222a", coll=None):
    m = mats.flat(f"KB_{color}", color, rough=0.4)
    geo.sphere(f"{name}", 0.13, loc=(loc[0], loc[1], loc[2] + 0.12), mat=m, coll=coll, scale=(1, 1, 0.9))
    geo.tube(f"{name}_h", [(loc[0] - 0.08, loc[1], loc[2] + 0.2), (loc[0], loc[1], loc[2] + 0.36),
                           (loc[0] + 0.08, loc[1], loc[2] + 0.2)], 0.018, m, coll)


def rubber_mat(name, loc, size, coll=None, color="#3a3d45"):
    m = mats.pbr(f"MatPBR_{color}", "rubber_tiles", tint=color, tint_amt=0.6, scale=2.0)
    geo.box(name, (size[0], size[1], 0.04), (loc[0], loc[1], loc[2] + 0.02), m, coll=coll)


def sign_board(name, loc, text_lines, w=3.0, h=1.0, bg="#fbf6ec", fg="#e2424f", yaw=0.0, coll=None, posts=True,
               font_name="Bungee-Regular.ttf", sizes=None, face=-1, post_h=2.0):
    x, y, z = loc
    root = geo.empty(name, loc, coll)
    ps = [geo.box(f"{name}_b", (w, 0.1, h), (0, 0, post_h + h / 2 if posts else h / 2), mats.painted(f"SB_{bg}", bg, var=0.04),
                  bevel=0.02, coll=coll)]
    if posts:
        for s in (-1, 1):
            ps.append(geo.box(f"{name}_p{s}", (0.1, 0.1, post_h), (s * w * 0.4, 0.05, post_h / 2),
                              mats.flat("PostWhite", "#f4f1ea"), coll=coll))
    sizes = sizes or [h * 0.42] * len(text_lines)
    n = len(text_lines)
    for i, (t, sz) in enumerate(zip(text_lines, sizes)):
        zz = (post_h if posts else 0) + h / 2 + (n - 1) * sz * 0.55 - i * sz * 1.1
        ps.append(geo.text(f"{name}_t{i}", t, size=sz, loc=(0, -0.06, zz), mat=mats.flat(f"SBT_{fg}", fg),
                           font=font(font_name), extrude=0.01, coll=coll))
    for p in ps:
        p.parent = root
    root.rotation_euler = (0, 0, yaw)
    return root


# ------------------------------------------------------------------ real grass (individual 3D blades, reference §2)
def grass_material(name="GrassBlades", root="#2f6a2a", tip="#9ccf55"):
    key = ("grass", name)
    if key in mats._cache:
        return mats._cache[key]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes.get("Principled BSDF")
    p.inputs["Roughness"].default_value = 0.6
    attr = nt.nodes.new("ShaderNodeAttribute")
    attr.attribute_name = "blade_t"
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = mats.srgb(root)
    ramp.color_ramp.elements[1].color = mats.srgb(tip)
    nt.links.new(attr.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], p.inputs["Base Color"])
    try:
        p.inputs["Subsurface Weight"].default_value = 0.15
    except KeyError:
        pass
    m.use_backface_culling = False
    mats._cache[key] = m
    return m


def grass_patch(name, x0, x1, y0, y1, z=0.0, n=1500, h=0.16, seed=7, coll=None, tufts=True, root="#2f6a2a", tip="#9ccf55"):
    """n bent blades (2 quads each, tapering) scattered in tufts over a rectangle; a per-vertex 0..1 height attribute
    drives the root→tip colour. Static geometry: no particle system, no cache."""
    rnd = random.Random(seed)
    bm = bmesh.new()
    lay = bm.verts.layers.float.new("blade_t")
    centres = [(rnd.uniform(x0, x1), rnd.uniform(y0, y1)) for _ in range(max(1, n // 14))] if tufts else None
    for i in range(n):
        if tufts:
            cx, cy = centres[rnd.randrange(len(centres))]
            x, y = cx + rnd.gauss(0, 0.06), cy + rnd.gauss(0, 0.06)
            x, y = min(max(x, x0), x1), min(max(y, y0), y1)
        else:
            x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
        hh = h * rnd.uniform(0.55, 1.25)
        w = 0.012 * rnd.uniform(0.7, 1.3)
        a = rnd.uniform(0, 2 * math.pi)
        side = Vector((math.cos(a), math.sin(a), 0))
        bend = Vector((-math.sin(a), math.cos(a), 0)) * rnd.uniform(0.02, 0.08)
        pts = []
        for k, t in enumerate((0.0, 0.55, 1.0)):
            c = Vector((x, y, z)) + Vector((0, 0, hh * t)) + bend * (t * t)
            ww = w * (1 - t) + 0.0005
            pts.append((c - side * ww, c + side * ww, t))
        vs = []
        for l, r_, t in pts:
            v1, v2 = bm.verts.new(l), bm.verts.new(r_)
            v1[lay] = t
            v2[lay] = t
            vs.append((v1, v2))
        for (a1, a2), (b1, b2) in zip(vs, vs[1:]):
            bm.faces.new((a1, a2, b2, b1))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    me.materials.append(grass_material(f"Grass_{root}_{tip}", root, tip))
    (coll or bpy.context.scene.collection).objects.link(ob)
    return ob



def flipflop(name, loc, yaw, color, coll=None):
    """A flip-flop: a rounded foot-shaped sole + a Y strap (not a flat slab)."""
    x, y, z = loc
    sole = geo.cyl(f"{name}_sole", 0.05, 0.018, (0, 0, 0), mats.flat(f"Flop_{color}", color, rough=0.6), segs=20, coll=coll)
    sole.scale = (1.0, 2.4, 1.0)
    strap_m = mats.flat("FlopStrap", "#fff6ea", rough=0.5)
    pts = [(-0.04, 0.02, 0.018), (0.0, 0.07, 0.035), (0.04, 0.02, 0.018)]
    st = geo.tube(f"{name}_strap", pts, 0.006, strap_m, coll)
    toe = geo.tube(f"{name}_toe", [(0.0, 0.07, 0.035), (0.0, 0.095, 0.018)], 0.005, strap_m, coll)
    root = geo.empty(name, loc, coll)
    for o in (sole, st, toe):
        o.parent = root
    root.rotation_euler = (0, 0, yaw)
    return root
