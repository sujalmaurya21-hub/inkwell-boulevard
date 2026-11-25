# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Mr Miro
"""Library character sheet tiles: front, 3/4, side, a walk frame (signature prop in hand), 3 expressions.
Same studio as sheet_char.py, lit by the film's camera-relative rig (lightrig "day").
blender -b --factory-startup --python-exit-code 1 -P engine/lib_sheet.py -- <id> [<id> ...]
Tiles -> library/_gen/<id>/sheet/*.png ; tools/lib_compose.py grades them and builds library/sheets/<id>.jpg"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "sets")]
from mathutils import Matrix, Vector  # noqa: E402

import char  # noqa: E402
import core  # noqa: E402
import geo  # noqa: E402
import library  # noqa: E402
import libprops  # noqa: E402
import lightrig  # noqa: E402
import mats  # noqa: E402

ids = sys.argv[sys.argv.index("--") + 1:]


def studio():
    sc = core.reset()
    core.setup_render(sc, w=256, h=512, samples=24, scale=100)
    core.world_sky(sc, top="#cfe6f2", horizon="#f6efe6", clouds=0.0, light_strength=0.5, light_color="#e8e4f0")
    core.sun(sc, toward=Vector((-0.55, -0.8, 0.7)), energy=3.2, color="#ffe9cc", angle_deg=2.0)
    core.compositor(sc, bloom=0.0)
    geo.collection("Studio")
    geo.plane("Floor", 30, 30, mat=mats.painted("CycFloor", "#efe3d3", var=0.03, bump=0.0))
    geo.cyl("Back", 9.0, 8.0, (0, 9.5, -0.5), mats.painted("CycBack", "#f3e9dc", var=0.02, bump=0.0), segs=64)
    lightrig.build(sc, "day")
    return sc


HOLD = {"ring_light": (0.36, -0.08, -0.06), "metal_detector": (0.2, -0.2, -0.02)}     # grip point in body space
EXPRS = [("happy", "happy", "raised", "grin"), ("angry", "squint", "angry", "grit"), ("shocked", "wide", "raised", "shock")]

for lib_id in ids:
    sc = studio()
    out = os.path.join(library.gen_dir(lib_id), "sheet")
    os.makedirs(out, exist_ok=True)
    f = char.Figure.from_library(lib_id)
    lib = f.spec["lib"]
    base_face = dict(lib.get("expression") or dict(eyes="open", brows="neutral", mouth="smile"))
    sig = lib.get("signature", {}).get("prop")
    prop = libprops.make(sig, f"{lib_id}_sig", geo.collection("Cast")) if sig else None
    grip, rot = libprops.hold(sig)
    held = {"R": (prop, rot)} if prop else None

    def shot(name, cam, tgt, lens, w=256, h=512):
        sc.render.resolution_x, sc.render.resolution_y = w, h
        core.camera(sc, cam, tgt, lens=lens)
        lightrig.update(sc)                    # the rig follows the camera, as in the film
        core.render_still(sc, os.path.join(out, name + ".png"))

    f.set_face(**base_face)
    # "side" is a near-profile (70 deg): in a true profile the drawn face slides off the disc, as in the reference
    for name, yaw in (("front", 0.0), ("three_quarter", 0.62), ("side", 1.22)):
        kw = dict(loc=(0, 0, 0), yaw=yaw, weight=0.6 if name != "side" else 0.0)
        hands = {"R": "rest", "L": "hip"}
        f.pose(**kw, hands=hands)
        if held:
            f.pose(**kw, hands=dict(hands, R=f.M["body"] @ grip), hand_props=held)
        shot(name, (0, -2.15, 0.82), (0, 0, 0.68), 50)
    w = lib.get("walk", {})
    f.pose(loc=(0, 0, 0), yaw=-1.05, walk=0.3, stride=w.get("stride", 0.34), swagger=w.get("swagger", 1.0),
           bob=w.get("bob", 0.08), lean=w.get("lean", 0.0), hands={})
    if held:
        f.pose(loc=(0, 0, 0), yaw=-1.05, walk=0.3, stride=w.get("stride", 0.34), swagger=w.get("swagger", 1.0),
               bob=w.get("bob", 0.08), lean=w.get("lean", 0.0), hands={"R": f.M["body"] @ grip},
               hand_props=held)
    shot("walk", (0.3, -2.15, 0.82), (0, 0, 0.68), 50)
    if prop:
        for o in [prop] + list(prop.children_recursive):
            o.hide_render = True
    for name, e, b, m in EXPRS:
        f.set_face(eyes=e, brows=b, mouth=m)
        f.pose(loc=(0, 0, 0), yaw=0.25, head=(0.0, 0.04, 0.0), hands={"R": "rest", "L": "rest"})
        hz = f.M["head"].translation.z
        shot("expr_" + name, (0.3, -1.95, hz + 0.05), (0, 0, hz - 0.03), 55, w=256, h=170)
    print("SHEET", lib_id, out)
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
