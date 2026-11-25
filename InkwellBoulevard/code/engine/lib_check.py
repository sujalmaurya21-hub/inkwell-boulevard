# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Mr Miro
"""Library character checks + a 2 s walk test (60 frames at 30 fps), every frame posed with the character's walk style
and signature prop:
  - missing outline: every visible mesh part needs the ink hull (except ink-coloured parts and tiny trims)
  - limbs through the body: arm/leg samples (past the shoulder/hip) inside the body bean
  - floating hands: a hand away from its arm's end, or buried in the body
  - hair through the hat: 3D hair vertices outside the hat's crown at the same height
blender -b --factory-startup --python-exit-code 1 -P engine/lib_check.py -- [--render] <id> [<id> ...]
-> library/_tests/<id>_check.json (+ frames for tools/lib_walkvideo.py when --render)"""
import json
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

args = sys.argv[sys.argv.index("--") + 1:]
render = "--render" in args
ids = [a for a in args if not a.startswith("--")]
TESTS = os.path.join(library.LIB, "_tests")
os.makedirs(TESTS, exist_ok=True)


def curve_pts(ob):
    sp = ob.data.splines[0]
    return [ob.matrix_world @ bp.co for bp in sp.bezier_points]


def sample(pts, n=24):
    out = []
    for i in range(n + 1):
        t = i / n * (len(pts) - 1)
        k = min(int(t), len(pts) - 2)
        out.append(pts[k].lerp(pts[k + 1], t - k))
    return out


def inside_body(fig, p, margin=0.85):
    q = fig.body.matrix_world.inverted() @ p
    return (q.x / (fig.bw / 2)) ** 2 + (q.y / (fig.bd / 2)) ** 2 + (q.z / (fig.bh / 2)) ** 2 < margin


def ink_like(ob):
    m = ob.active_material
    return m is not None and ("Ink" in m.name or "ink" in m.name)


def check_frame(fig, f, issues):
    for k in ("armL", "armR"):
        pts = sample(curve_pts(fig.limbs[k]))
        bad = [p for p in pts[8:-2] if inside_body(fig, p)]
        if len(bad) > 3:
            issues.setdefault(f"arm through body {k}", []).append(f)
        hand = fig.hands[k[-1]].matrix_world.translation
        if (hand - pts[-1]).length > 0.03:
            issues.setdefault(f"hand detached {k[-1]}", []).append(f)
        if inside_body(fig, hand, 0.7):
            issues.setdefault(f"hand inside body {k[-1]}", []).append(f)
    for k in ("legL", "legR"):
        pts = sample(curve_pts(fig.limbs[k]))
        bad = [p for p in pts[6:] if inside_body(fig, p, 0.8)]
        if len(bad) > 3:
            issues.setdefault(f"leg through body {k}", []).append(f)


def check_static(fig, issues):
    for ob in fig.all_objects():
        if ob.type != "MESH" or ob.hide_render or ink_like(ob) or ob.name.endswith("_tags") or "_lens" in ob.name:   # (tag stripe; clear glass lenses)
            continue
        if not any(m.type == "SOLIDIFY" and m.name.startswith("Outline") for m in ob.modifiers):
            dims = ob.dimensions
            if max(dims) * max(1.0, max(ob.matrix_world.to_scale())) > 0.06:
                issues.setdefault("missing outline", []).append(ob.name)
    # hair through the hat (3D hair parts vs the hat parts, in head space)
    hats = [o for o in fig.all_objects() if o.type == "MESH" and any(t in o.name for t in ("_hcrown", "_crown", "_hband", "_pcrown"))]
    hairs = [o for o in fig.all_objects() if o.type == "MESH" and any(t in o.name for t in ("_hive", "_hcap", "_lh", "_bun", "_afro",
                                                                                             "_bob", "_spike", "_wild", "_curl", "_quiff", "_pt"))]
    if hats and hairs:
        Hinv = fig.head.matrix_world.inverted()
        rings = {}
        for o in hats:
            for v in o.data.vertices:
                p = Hinv @ (o.matrix_world @ v.co)
                zb = round(p.z / 0.02)
                rings[zb] = max(rings.get(zb, 0.0), math.hypot(p.x, p.y))
        if rings:
            zmin = min(rings) * 0.02
            for o in hairs:
                for v in list(o.data.vertices)[::3]:
                    p = Hinv @ (o.matrix_world @ v.co)
                    zb = round(p.z / 0.02)
                    if p.z > zmin + 0.02 and zb in rings and math.hypot(p.x, p.y) > rings[zb] + 0.01:
                        issues.setdefault("hair through hat", []).append(o.name)
                        break


results = {}
for lib_id in ids:
    sc = core.reset()
    core.setup_render(sc, w=288, h=432, samples=8, scale=100)
    core.world_sky(sc, top="#cfe6f2", horizon="#f6efe6", clouds=0.0, light_strength=0.5, light_color="#e8e4f0")
    core.sun(sc, toward=Vector((-0.55, -0.8, 0.7)), energy=3.2, color="#ffe9cc", angle_deg=2.0)
    core.compositor(sc, bloom=0.0)
    geo.collection("Studio")
    geo.plane("Floor", 40, 40, mat=mats.painted("CycFloor", "#efe3d3", var=0.03, bump=0.0))
    lightrig.build(sc, "day")
    fig = char.Figure.from_library(lib_id)
    lib = fig.spec["lib"]
    sig = lib.get("signature", {}).get("prop")
    prop = libprops.make(sig, f"{lib_id}_sig", geo.collection("Cast")) if sig else None
    w = lib.get("walk", {})
    stride = w.get("stride", 0.34)
    issues = {}
    fig.pose(loc=(0, 0, 0), yaw=0.0, hands={"R": "rest", "L": "hip"})
    check_static(fig, issues)
    speed = stride * 2 / (16 / 30)                      # one step every 8 frames (our tests)
    outd = os.path.join(TESTS, lib_id)
    os.makedirs(outd, exist_ok=True)
    for f in range(60):
        char.TIME = f
        x = -1.2 + f / 30 * speed
        kw = dict(loc=(x, 0, 0), yaw=-math.pi / 2, walk=(f / 30 * speed) / (stride * 2), stride=stride,
                  swagger=w.get("swagger", 1.0), bob=w.get("bob", 0.08), lean=w.get("lean", 0.0))
        fig.pose(**kw, hands={})
        if prop:
            g, rot = libprops.hold(sig)
            fig.pose(**kw, hands={"R": fig.M["body"] @ g}, hand_props={"R": (prop, rot)})
        check_frame(fig, f, issues)
        if render:
            core.camera(sc, (x * 0.6, -3.2, 0.85), (x, 0, 0.65), lens=40)
            lightrig.update(sc)
            core.render_still(sc, os.path.join(outd, f"f{f:03d}.png"))
    summ = {k: (v if k in ("missing outline", "hair through hat") else f"{len(v)}/60 frames") for k, v in issues.items()}
    results[lib_id] = summ
    json.dump(summ, open(os.path.join(TESTS, f"{lib_id}_check.json"), "w"), indent=1)
    print("CHECK", lib_id, json.dumps(summ))
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
