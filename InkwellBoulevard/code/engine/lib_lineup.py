# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Mr Miro
"""The "same show" proof: library characters next to Ray and Nova on the beach boulevard (16:9 check render).
blender -b --factory-startup --python-exit-code 1 -P engine/lib_lineup.py -- <out.png> <time> <id> ... (ray / nova = core cast)
Animals: anim:<id> takes a spot; anim:<id>@<x> stands in front of the line at x (no spot used)."""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "sets")]
from mathutils import Matrix, Vector  # noqa: E402

import char  # noqa: E402
import core  # noqa: E402
import geo  # noqa: E402
import libprops  # noqa: E402
import lightrig  # noqa: E402
import sets  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:]
out, tm, who = os.path.abspath(args[0]), args[1], args[2:]
sc = core.reset()
core.setup_render(sc, w=1920, h=1080, samples=32, scale=100)
core.compositor(sc, bloom=0.18, bloom_threshold=1.6)
info = sets.load("beach_boulevard", tm, sc)
spots = [info["spots"][f"lineup_{k}"] for k in "abcdefg"]
FACE = {"ray": dict(eyes="half", brows="cocky", mouth="smirk"), "nova": dict(eyes="open", brows="raised", mouth="smile")}
import animals  # noqa: E402
front = [w for w in who if w.startswith("anim:") and "@" in w]
who = [w for w in who if w not in front]
for w in front:
    aid, x = w[5:].split("@")
    animals.Animal.from_library(aid).pose(loc=(float(x), spots[0]["loc"][1] - 0.55, spots[0]["loc"][2]), yaw=1.35 if aid == "gator" else (0.5 if float(x) < 0 else -0.5))
for k, (w, sp) in enumerate(zip(who, spots)):
    if w.startswith("anim:"):
        animals.Animal.from_library(w[5:]).pose(loc=sp["loc"], yaw=1.35 if w[5:] == "gator" else (sp["loc"][0]) * -0.08)
        continue
    if w in char.CAST:
        f = char.Figure(w, char.CAST[w])
        f.set_face(**FACE.get(w, {}))
        prop = None
    else:
        f = char.Figure.from_library(w)
        sig = f.spec["lib"].get("signature", {}).get("prop")
        prop = libprops.make(sig, f"{w}_sig", geo.collection("Cast")) if sig else None
    yaw = (sp["loc"][0]) * -0.06                       # all turned a little toward the middle
    kw = dict(loc=sp["loc"], yaw=yaw, weight=0.6 if k % 2 else -0.6, head=(0.0, 0.03, 0.0))
    f.pose(**kw, hands={"R": "rest", "L": "hip"})
    if prop:
        g, rot = libprops.hold(sig)
        f.pose(**kw, hands={"R": f.M["body"] @ g, "L": "hip"}, hand_props={"R": (prop, rot)})
core.camera(sc, (0.0, -2.35, 1.15), (0.0, 1.4, 0.92), lens=19)        # on the promenade, in front of the seawall
lightrig.update(sc)
core.render_still(sc, out)
print("LINEUP", out)
