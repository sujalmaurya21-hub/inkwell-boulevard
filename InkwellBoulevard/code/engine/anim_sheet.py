# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Mr Miro
"""Library animal sheet tiles: front, 3/4, side, a walk frame + 3 small tiles (look left, look right, close).
Same studio and rig as lib_sheet.py. blender -b ... -P engine/anim_sheet.py -- <id> [<id> ...]
Tiles -> library/_gen/anim_<id>/sheet/*.png ; tools/lib_compose.py animals builds library/sheets/anim_<id>.jpg"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "sets")]
import math  # noqa: E402

import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import animals  # noqa: E402
import core  # noqa: E402
import geo  # noqa: E402
import lightrig  # noqa: E402
import mats  # noqa: E402


def studio():
    sc = core.reset()
    core.setup_render(sc, w=256, h=512, samples=24, scale=100)
    core.world_sky(sc, top="#cfe6f2", horizon="#f6efe6", clouds=0.0, light_strength=0.5, light_color="#e8e4f0")
    core.sun(sc, toward=Vector((-0.55, -0.8, 0.7)), energy=3.2, color="#ffe9cc", angle_deg=2.0)
    core.compositor(sc, bloom=0.0)
    geo.collection("Studio")
    geo.plane("Floor", 30, 30, mat=mats.painted("CycFloor", "#efe3d3", var=0.03, bump=0.0))
    geo.cyl("Back", 14.0, 8.0, (0, 14.5, -0.5), mats.painted("CycBack", "#f3e9dc", var=0.02, bump=0.0), segs=64)
    lightrig.build(sc, "day")
    return sc


GEN = os.path.join(HERE, "..", "library", "_gen")
ids = sys.argv[sys.argv.index("--") + 1:]

for aid in ids:
    sc = studio()
    out = os.path.join(GEN, "anim_" + aid, "sheet")
    os.makedirs(out, exist_ok=True)
    a = animals.Animal.from_library(aid)
    a.pose()
    bb = [ob.matrix_world @ v.co for ob in a.all_objects() if ob.type == "MESH" for v in list(ob.data.vertices)[::7]]
    top = max(v.z for v in bb)
    length = max(v.y for v in bb) - min(v.y for v in bb)
    width = max(v.x for v in bb) - min(v.x for v in bb)
    cy = 0.5 * (max(v.y for v in bb) + min(v.y for v in bb))
    cz = 0.5 * top
    size = max(top, 0.25)

    tall = top > 1.3 * length                       # tall animals: portrait tiles; long/low ones: landscape tiles
    W, H = (256, 512) if tall else (512, 256)
    tv, th = (0.72, 0.36) if tall else (0.36, 0.72)  # visible height / width per metre of distance (50 mm)

    def dist(yaw):
        ext = abs(length * math.sin(yaw)) + abs(width * math.cos(yaw))
        return max(1.3 * top / tv, 1.15 * ext / th, 0.9 * length * abs(math.cos(yaw)), 0.6)

    def shot(name, cam, tgt, lens, w=256, h=512):
        sc.render.resolution_x, sc.render.resolution_y = w, h
        core.camera(sc, cam, tgt, lens=lens)
        lightrig.update(sc)
        core.render_still(sc, os.path.join(out, name + ".png"))

    for name, yaw in (("front", 0.25), ("three_quarter", 0.75), ("side", 1.45), ("walk", -1.2)):
        a.pose(yaw=yaw, walk=0.25 if name == "walk" else None, t=3.0 if name == "walk" else 0.0)
        c = Vector((-cy * math.sin(yaw), cy * math.cos(yaw), cz))       # body centre after the yaw
        d = dist(yaw)
        shot(name, (c.x, c.y - d, cz + 0.3 * d), (c.x, c.y, cz), 50, w=W, h=H)
    for name, turn in (("look_left", 0.5), ("look_right", -0.5), ("close", 0.0)):
        a.pose(yaw=0.35, head_turn=turn, t=4.0)
        head = a.parts["head"].matrix_world.translation
        r = max(a.parts["head"].dimensions) if a.parts["head"].dimensions.length > 0 else 0.2
        d = (3.2 if name != "close" else 2.2) * max(r, 0.12) + 0.3
        shot("pose_" + name, (head.x + 0.25 * d, head.y - d, head.z + 0.12 * d), (head.x, head.y, head.z - 0.01), 55, w=256, h=170)
    print("SHEET", aid, out)
    bpy.ops.wm.read_factory_settings(use_empty=True)
