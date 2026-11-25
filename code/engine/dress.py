# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Mr Miro
"""Frustum-aware foreground dressing: fill the bare lower part of a shot's view with context props.

dress(sc, cam_pos, cam_tgt, lens, kind, seed, exclude) raycasts a grid of rays through the LOWER part of the frame
(where a lively frame always has textured, prop-rich ground) onto the built set, and drops small props of the
given kind on upward-facing hits, away from the cast's marks (exclude = [(x, y, radius)]). Deterministic per seed."""
import math
import random

import bpy
from mathutils import Matrix, Vector

import char
import geo
import mats


def _basis(pos, tgt):
    fwd = (Vector(tgt) - Vector(pos)).normalized()
    right = fwd.cross(Vector((0, 0, 1)))
    if right.length < 1e-4:
        right = Vector((1, 0, 0))
    right.normalize()
    up = right.cross(fwd).normalized()
    return fwd, right, up


# ------------------------------------------------------------------ prop makers (small, readable, toy-scaled)
def _box(n, size, loc, col, rot=0.0, C=None, rough=0.7, ink=False):
    b = geo.box(n, size, (loc[0], loc[1], loc[2] + size[2] / 2), mats.flat(f"Dr_{col}", col, rough=rough), rot=(0, 0, rot),
                bevel=min(size) * 0.12, coll=C)
    if ink:
        geo.add_outline(b, 0.004, mats.outline_mat())
    return b


def _cyl(n, r, h, loc, col, C=None, rot=(0, 0, 0)):
    return geo.cyl(n, r, h, loc, mats.flat(f"Dr_{col}", col, rough=0.5), rot=rot, segs=12, coll=C)


def _cc0(asset, loc, r, C, scale=1.0):
    import props
    return props.cc0(asset, (loc[0], loc[1], loc[2]), rot=(0, 0, r.uniform(0, 6.28)), scale=scale, coll=C)


def p_store(n, loc, r, C):
    """Store floor stock (real CC0 models + our bottles); no flat coloured blobs (they read as debris)."""
    import bottles
    k = r.randint(0, 5)
    if k == 0:        # a stack of cardboard cases
        for i in range(r.randint(1, 3)):
            if _cc0("cardboard_box_01", (loc[0], loc[1], loc[2] + i * 0.42), r, C) is None:
                _box(f"{n}_c{i}", (0.42, 0.32, 0.3), (loc[0], loc[1], loc[2] + i * 0.3), "#c49a63", r.uniform(-0.3, 0.3), C)
    elif k in (1, 2):  # a crate of bottles being restocked
        _cc0(("plastic_crate_01", "plastic_crate_02")[k - 1], loc, r, C)
        kind = r.randint(0, 11)
        for a in range(2):
            for b in range(3):
                bottles.place(kind, (loc[0] - 0.12 + 0.12 * b, loc[1] - 0.07 + 0.14 * a, loc[2] + 0.04), rot_z=r.uniform(0, 6.28), coll=C)
    elif k == 3:      # bottles standing in a short row on the floor display
        kind = r.randint(0, 11)
        for b in range(4):
            bottles.place(kind, (loc[0] + 0.11 * b, loc[1], loc[2]), rot_z=r.uniform(-0.4, 0.4) + 1.57, coll=C)
    elif k == 4:
        _cc0("wooden_crate_01", loc, r, C, scale=0.8)
    else:
        _cc0("plastic_bottle_gallon", loc, r, C)


def p_counter(n, loc, r, C):
    k = r.randint(0, 3)
    if k == 0:        # a fan of scratch-off tickets (flat cards, not coloured blocks)
        for i in range(4):
            _box(f"{n}_g{i}", (0.07, 0.11, 0.002), (loc[0] + 0.03 * i, loc[1] + 0.01 * i, loc[2] + 0.001 * i),
                 ("#ff6f91", "#ffd05a", "#7fd3ff", "#c8f07a")[i], 0.25 * i - 0.4, C)
    elif k == 1:
        _box(f"{n}_fl", (0.16, 0.22, 0.004), loc, "#fbf8f2", r.uniform(0, 3), C)
    elif k == 2:
        for i in range(5):
            _cyl(f"{n}_co{i}", 0.012, 0.003, (loc[0] + r.uniform(-0.06, 0.06), loc[1] + r.uniform(-0.06, 0.06), loc[2]), "#d9b44a", C)
    else:
        _cyl(f"{n}_cup", 0.035, 0.1, loc, "#ffffff", C)


def p_sidewalk(n, loc, r, C):
    k = r.randint(0, 9)
    if k >= 6 and _cc0(("fire_hydrant", "potted_plant_04", "planter_box_01", "planter_pot_clay")[k - 6], loc, r, C):
        return
    if k == 0:       # paper cup
        _cyl(f"{n}_cup", 0.04, 0.11, loc, "#ffffff", C, rot=(math.pi / 2, 0, r.uniform(0, 3)))
    elif k == 1:     # newspaper
        _box(f"{n}_np", (0.3, 0.4, 0.01), loc, "#ebe6da", r.uniform(0, 3), C)
    elif k == 2:     # pigeon
        b = geo.sphere(f"{n}_pg", 0.07, loc=(loc[0], loc[1], loc[2] + 0.07), mat=char.toon_flat("Pigeon", "#9aa0b0", 0.8, 0.3),
                       scale=(1.4, 0.8, 0.8), coll=C)
        geo.add_outline(b, 0.006, mats.outline_mat())
        h = geo.sphere(f"{n}_ph", 0.04, loc=(loc[0] + 0.09, loc[1], loc[2] + 0.13), mat=char.toon_flat("Pigeon", "#9aa0b0", 0.8, 0.3), coll=C)
        geo.add_outline(h, 0.005, mats.outline_mat())
    elif k == 3:     # small planter with flowers
        _box(f"{n}_pl", (0.45, 0.22, 0.22), loc, "#f4f1ea", r.uniform(0, 3), C)
        for i in range(3):
            geo.sphere(f"{n}_fl{i}", 0.045, loc=(loc[0] - 0.12 + 0.12 * i, loc[1], loc[2] + 0.27), mat=mats.flat("Dr_fl", "#ff6f91"), coll=C)
    elif k == 4:     # skateboard
        _box(f"{n}_sk", (0.75, 0.2, 0.025), (loc[0], loc[1], loc[2] + 0.06), "#5ec8c0", r.uniform(0, 3), C)
    elif k == 5:     # leaves cluster
        for i in range(6):
            _box(f"{n}_lf{i}", (0.05, 0.03, 0.004), (loc[0] + r.uniform(-0.3, 0.3), loc[1] + r.uniform(-0.3, 0.3), loc[2]),
                 ("#6b7f35", "#8f6f34", "#7a5634")[i % 3], r.uniform(0, 3), C)
    else:            # (no trash bags / black blobs: they read as debris in the foreground) - a newspaper box
        _box(f"{n}_nb", (0.4, 0.35, 0.9), (loc[0], loc[1], loc[2] + 0.45), ("#5ec8c0", "#ff6f91", "#ffd05a")[r.randint(0, 2)],
             r.uniform(0, 3), C)


def p_beach(n, loc, r, C):
    k = r.randint(0, 9)
    if k >= 7 and _cc0(("boombox", "wicker_basket_01", "plastic_bottle_gallon")[k - 7], loc, r, C):
        return
    if k == 0:
        _box(f"{n}_tw", (0.8, 1.6, 0.012), loc, ("#ffd05a", "#7fd3ff", "#ff8fa3")[r.randint(0, 2)], r.uniform(0, 3), C)
    elif k == 1:
        _cyl(f"{n}_bt", 0.035, 0.22, loc, "#4fb7e9", C)
    elif k == 2:
        b = geo.sphere(f"{n}_ball", 0.16, loc=(loc[0], loc[1], loc[2] + 0.16), mat=mats.flat("Dr_ball", "#ffffff"), coll=C)
        for i, col in enumerate(("#ff6f91", "#ffd05a", "#5ec8c0")):
            geo.sphere(f"{n}_bs{i}", 0.161, loc=(loc[0], loc[1], loc[2] + 0.16), mat=mats.flat(f"Dr_{col}", col), coll=C,
                       scale=(1, 0.35, 1)).rotation_euler = (0, 0, i * 1.05)
    elif k == 3:
        for i in range(4):
            geo.sphere(f"{n}_sh{i}", 0.03, loc=(loc[0] + r.uniform(-0.3, 0.3), loc[1] + r.uniform(-0.3, 0.3), loc[2] + 0.01),
                       mat=mats.flat("Dr_shell", "#fbe6d6"), scale=(1, 0.7, 0.4), coll=C)
    elif k == 4:      # bucket and spade
        _cyl(f"{n}_bu", 0.1, 0.16, loc, "#ff9b3d", C)
        geo.box(f"{n}_sp", (0.05, 0.3, 0.01), (loc[0] + 0.15, loc[1], loc[2] + 0.02), mats.flat("Dr_spade", "#3fc8c0"), coll=C)
    elif k == 5:      # flip-flops
        for i in (-1, 1):
            _box(f"{n}_ff{i}", (0.09, 0.24, 0.02), (loc[0] + 0.07 * i, loc[1], loc[2]), "#ff6f91", 0.2, C)
    else:             # cooler
        _box(f"{n}_co", (0.45, 0.3, 0.3), loc, "#2f7fd0", r.uniform(0, 3), C, rough=0.4)


def p_road(n, loc, r, C):
    k = r.randint(0, 3)
    if k == 0:       # traffic cone
        geo.cyl(f"{n}_cone", 0.14, 0.45, loc, mats.flat("Dr_cone", "#ff7a2a", rough=0.5), r2=0.02, segs=16, coll=C)
        geo.cyl(f"{n}_cb", 0.11, 0.06, (loc[0], loc[1], loc[2] + 0.2), mats.flat("Dr_white", "#ffffff"), r2=0.08, segs=16, coll=C)
    elif k == 1:     # lane reflector bumps
        for i in range(3):
            _box(f"{n}_rf{i}", (0.1, 0.1, 0.025), (loc[0] + i * 1.2, loc[1], loc[2]), "#f2c230", 0, C, rough=0.3)
    elif k == 2:     # tyre marks
        _box(f"{n}_tm", (2.2, 0.18, 0.003), loc, "#2a2a30", r.uniform(-0.2, 0.2), C)
    else:            # patched asphalt
        _box(f"{n}_pa", (r.uniform(0.6, 1.4), r.uniform(0.4, 1.0), 0.004), loc, "#3d3d44", r.uniform(0, 3), C)


KINDS = {"store": p_store, "counter": p_counter, "sidewalk": p_sidewalk, "beach": p_beach, "road": p_road}


def dress(sc, cam_pos, cam_tgt, lens, kinds, seed=1, exclude=(), n=34, max_dist=9.0, y0=0.03, y1=0.42, min_gap=0.55,
          coll=None, clear=()):
    """kinds: dict {object-name-substring or '*': kind}. The hit object's name picks the kind (first match)."""
    C = coll or geo.collection("Dress")
    dg = bpy.context.evaluated_depsgraph_get()
    fwd, right, up = _basis(cam_pos, cam_tgt)
    half_w = 18.0 / lens            # 36 mm sensor width
    half_h = half_w * 16 / 9
    r = random.Random(seed)
    placed = []
    tries = 0
    while len(placed) < n and tries < n * 12:
        tries += 1
        sx = r.uniform(-0.95, 0.95)
        sy = r.uniform(y0, y1)            # 0 = bottom edge
        d = (fwd + right * (sx * half_w) + up * ((sy * 2 - 1) * half_h)).normalized()
        hit, loc, nrm, idx, ob, mw = sc.ray_cast(dg, Vector(cam_pos), d, distance=max_dist)
        if not hit or nrm.z < 0.75 or ob is None:
            continue
        name = ob.name
        kind = None
        for key, k in kinds.items():
            if key != "*" and key in name:
                kind = k
                break
        kind = kind or kinds.get("*")
        if kind is None:
            continue
        if any((Vector((x, y)) - loc.xy).length < rad for x, y, rad in exclude):
            continue
        if any((p - loc).length < min_gap for p in placed):
            continue
        if (loc - Vector(cam_pos)).length < 2.2:      # never a giant blob right at the lens
            continue
        if any((Vector(c).xy - loc.xy).length < 1.1 for c in clear):   # keep the moving camera's path clear
            continue
        placed.append(loc.copy())
        KINDS[kind](f"Dr{seed}_{len(placed)}", (loc.x, loc.y, loc.z + 0.002), r, C)
    return len(placed)
