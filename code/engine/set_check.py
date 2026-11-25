# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Mr Miro
"""Check and render a library set's 3 cameras (wide / medium / close) at a time of day, with a stand-in from the
library on the main spot (same checks as check_shot.py: lens blocked, head cut by the frame, head hidden by the set,
head under the caption band), render each at 50 % and time it.
blender -b --factory-startup --python-exit-code 1 -P engine/set_check.py -- <set_id> <time> [<time> ...] [--who <lib_id>]
-> library/_gen/sets/<id>/<time>_<cam>.png + <time>_check.json"""
import json
import os
import sys
import time as _t

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "sets")]
import bpy  # noqa: E402
from bpy_extras.object_utils import world_to_camera_view  # noqa: E402
from mathutils import Vector  # noqa: E402

import char  # noqa: E402
import core  # noqa: E402
import library  # noqa: E402
import sets  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:]
who = "small_boss"
if "--who" in args:
    who = args[args.index("--who") + 1]
    args = [a for a in args if a not in ("--who", who)]
set_id, times = args[0], args[1:] or ["day"]
OUT = os.path.join(library.LIB, "_gen", "sets", set_id)
os.makedirs(OUT, exist_ok=True)
MAIN = {"marina": "dock_main", "gas_station": "pump_front", "beach_boulevard": "lineup_mid"}

for tm in times:
    sc = core.reset()
    core.setup_render(sc, w=1080, h=1920, samples=16, scale=50)
    core.compositor(sc, bloom=0.18, bloom_threshold=1.6)
    sc.render.motion_blur_shutter = 0.22
    info = sets.load(set_id, tm, sc)
    spot = info["spots"][info.get("main") or MAIN.get(set_id, next(iter(info["spots"])))]
    fig = char.Figure.from_library(who)
    fig.pose(loc=spot["loc"], yaw=spot["yaw"], weight=0.6, hands={"R": "rest", "L": "hip"})
    dg = bpy.context.evaluated_depsgraph_get()
    report = {}
    cast_names = {o.name for o in fig.all_objects()}
    for cam_name in ("wide", "medium", "close"):
        cam = sets.camera(sc, info, cam_name)
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        issues = []
        cpos = cam.matrix_world.translation
        fwd = cam.matrix_world.to_3x3() @ Vector((0, 0, -1))
        hit, loc, *_ , ob, _m = sc.ray_cast(dg, cpos, fwd, distance=0.6)
        if hit and ob is not None and ob.name not in cast_names:
            issues.append(f"lens blocked by {ob.name}")
        c = fig.head.matrix_world.translation
        p = world_to_camera_view(sc, cam, c)
        right = cam.matrix_world.to_3x3() @ Vector((1, 0, 0))
        r = abs(world_to_camera_view(sc, cam, c + right * char.R * 1.1).x - p.x)
        ry = r * 1080 / 1920
        if not (p.x - r >= 0 and p.x + r <= 1 and p.y - ry >= 0 and p.y + ry <= 1):
            issues.append("head cut by the frame")
        if abs(p.y - 0.296) < ry and cam_name != "wide":     # captions sit at 70.4 % from the top
            issues.append("head under the caption band")
        d = c - cpos
        hit, loc, *_, ob, _m = sc.ray_cast(dg, cpos, d.normalized(), distance=max(0.0, d.length - char.R * 1.2))
        if hit and ob is not None and ob.name not in cast_names:
            issues.append(f"head hidden by {ob.name}")
        t0 = _t.time()
        core.render_still(sc, os.path.join(OUT, f"{tm}_{cam_name}.png"))
        report[cam_name] = dict(issues=issues, render_s_50pct=round(_t.time() - t0, 1), head_frac=round(2 * ry, 3))
    json.dump(report, open(os.path.join(OUT, f"{tm}_check.json"), "w"), indent=1)
    print("SETCHECK", set_id, tm, json.dumps(report))
