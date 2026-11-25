# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Mr Miro
"""Character sheet renders: front, 3/4, side, 6 expressions, 8 walk frames.
blender -b -P engine/sheet_char.py -- <char> <out_dir> [scale%]"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from mathutils import Vector  # noqa: E402

import char  # noqa: E402
import core  # noqa: E402
import geo  # noqa: E402
import mats  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:]
key, outdir = argv[0], os.path.abspath(argv[1])
scale = int(argv[2]) if len(argv) > 2 else 100
os.makedirs(outdir, exist_ok=True)

EXPR = {
    "ray": [("smirk", "half", "cocky", "smirk", None), ("grin", "open", "raised", "grin", None),
            ("shocked", "wide", "raised", "shock", None), ("angry", "squint", "angry", "grit", None),
            ("worried", "sad", "sad", "frown", "sweat"), ("laughing", "happy", "raised", "talk_A", None)],
    "nova": [("smile", "open", "neutral", "smile", None), ("smirk", "half", "cocky", "smirk", None),
             ("laughing", "happy", "raised", "grin", None), ("shocked", "wide", "raised", "shock", None),
             ("angry", "squint", "angry", "shout", None), ("unimpressed", "half", "flat", "frown", None)],
}

sc = core.reset()
core.setup_render(sc, w=900, h=1200, samples=32, scale=scale)
core.world_sky(sc, top="#cfe6f2", horizon="#f6efe6", clouds=0.0, light_strength=0.5, light_color="#e8e4f0")
toward = Vector((-0.55, -0.8, 0.7))
core.sun(sc, toward=toward, energy=3.2, color="#ffe9cc", angle_deg=2.0)
core.compositor(sc, bloom=0.0)
geo.collection("Studio")
# warm cyclorama: floor + curved back
geo.plane("Floor", 30, 30, mat=mats.painted("CycFloor", "#efe3d3", var=0.03, bump=0.0))
bk = geo.cyl("Back", 9.0, 8.0, (0, 9.5, -0.5), mats.painted("CycBack", "#f3e9dc", var=0.02, bump=0.0), segs=64)
f = char.Figure(key, char.CAST[key])
base_face = dict(eyes="open", brows="neutral", mouth="smirk" if key == "ray" else "smile")


def shot(name, cam, tgt, lens):
    core.camera(sc, cam, tgt, lens=lens)
    core.render_still(sc, os.path.join(outdir, name + ".png"))


# turnaround (weight on one leg, a confident idle)
f.set_face(**base_face)
for name, yaw in (("front", 0.0), ("three_quarter", 0.62), ("side", math.pi / 2)):
    f.pose(loc=(0, 0, 0), yaw=yaw, weight=0.6 if name != "side" else 0.0,
           hands={"R": "hip", "L": "rest"} if name != "side" else {})
    shot(name, (0, -2.75, 0.9), (0, 0, 0.74), 50)
# expressions: head close-ups, slight 3/4
sc.render.resolution_x, sc.render.resolution_y = 700, 700
for name, e, b, m, x in EXPR[key]:
    f.set_face(eyes=e, brows=b, mouth=m, extra=x or char.CAST[key].get("extra", "none"))
    f.pose(loc=(0, 0, 0), yaw=0.25, head=(0.0, 0.04, 0.0), hands={"R": "hip", "L": "rest"})
    hz = f.M["head"].translation.z
    shot("expr_" + name, (0.25, -1.75, hz + 0.05), (0, 0, hz - 0.05), 55)
# the walk: 8 frames over one cycle, 3/4 view, walking toward the camera's right
f.set_face(**base_face)
sc.render.resolution_x, sc.render.resolution_y = 500, 900
for i in range(8):
    ph = i / 8
    f.pose(loc=(0, 0, 0), yaw=-1.05, walk=ph, stride=0.3, swagger=1.2, hands={})
    shot(f"walk_{i}", (0.35, -2.5, 0.85), (0, 0, 0.72), 50)
print("sheet renders ->", outdir)
