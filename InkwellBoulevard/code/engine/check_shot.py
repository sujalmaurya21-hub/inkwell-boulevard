# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Mr Miro
"""Framing check without rendering: runs a shot's update() over its frames and reports faces cut by the frame edge
and heads under the caption box.  blender -b -P engine/check_shot.py -- <shot|all> [step]"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "sets")]
import bpy  # noqa: E402
from bpy_extras.object_utils import world_to_camera_view  # noqa: E402
from mathutils import Vector  # noqa: E402

import anim  # noqa: E402
import char  # noqa: E402
import core  # noqa: E402
import shots07  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:]
which = argv[0]
step = int(argv[1]) if len(argv) > 1 else 2
CAP_Y = 1 - 1352 / 1920          # caption centre (from the bottom, normalised)
CAP_H = 75 / 1920
ids = [s[0] for s in shots07.SHOTS] if which == "all" else [which]
report = []
for sid in ids:
    sc = core.reset()
    cam = shots07.setup(sc, 4, 25)
    shots07.FIGS.clear()
    build, light, kw = shots07.BUILD[sid]
    anim.CAM_SCALE = shots07.TIGHT.get(sid, 1.0)
    light(sc, **kw)
    update = build(sc, cam)
    a, b = shots07.render_range(sid)
    issues = {}
    heads = []
    cast_names = set()
    for g in shots07.FIGS:
        cast_names.update(o.name for o in g.all_objects())
    for f in range(a, b, step):
        char.TIME = f
        update(f)
        import ambient
        ambient.update(f)
        bpy.context.view_layer.update()
        cd = cam.data
        dg = bpy.context.evaluated_depsgraph_get()
        cpos = cam.matrix_world.translation
        fwd = cam.matrix_world.to_3x3() @ Vector((0, 0, -1))
        hit, loc, nrm, idx, ob, mw = sc.ray_cast(dg, cpos, fwd, distance=0.35)
        if hit and ob is not None and ob.name not in cast_names:
            issues.setdefault(("lens-blocked", ob.name), []).append(f)
        # a figure (extras included) right at the lens fills the frame: flag it too
        for g in shots07.FIGS:
            if g.head.hide_render:
                continue
            if (g.head.matrix_world.translation - cpos).length < char.R * 1.6 or                     (g.body.matrix_world.translation - cpos).length < 0.35:
                issues.setdefault(("lens-blocked-by-figure", g.name), []).append(f)
        best = 0.0
        for g in shots07.FIGS:
            if g.head.hide_render or g.body.hide_render:
                continue
            c = g.head.matrix_world.translation
            p = world_to_camera_view(sc, cam, c)
            if p.z <= 0:
                continue
            right = cam.matrix_world.to_3x3() @ Vector((1, 0, 0))
            pr = world_to_camera_view(sc, cam, c + right * char.R)
            r = abs(pr.x - p.x)
            ry = r * 1080 / 1920
            inside = 0 <= p.x <= 1 and 0 <= p.y <= 1
            visible = p.x + r > 0 and p.x - r < 1 and p.y + ry > 0 and p.y - ry < 1
            fully = p.x - r >= 0 and p.x + r <= 1 and p.y - ry >= 0 and p.y + ry <= 1
            cut = visible and not fully
            if fully and p.z > 0:
                best = max(best, 2 * ry)
            if cut and (inside or r > 0.02):
                frac = r * 2
                if frac > 0.03:
                    issues.setdefault(("cut", g.name), []).append(f)
            if inside and not g.head.hide_render:
                d = c - cpos
                dist = d.length
                hit, loc, nrm, idx, ob, mw = sc.ray_cast(dg, cpos, d.normalized(), distance=max(0.0, dist - char.R * 1.2))
                if hit and ob is not None and ob.name not in cast_names and ob.hide_render is False:
                    issues.setdefault(("occluded-by " + ob.name, g.name), []).append(f)
            for k in "LR":
                hd = g.hands[k]
                if hd.hide_render or k not in g.arm_pts:
                    continue
                hpnt = hd.matrix_world.translation
                ph_ = world_to_camera_view(sc, cam, hpnt)
                if not (0.02 < ph_.x < 0.98 and 0.02 < ph_.y < 0.98 and ph_.z > 0):
                    continue
                dh = hpnt - cpos
                hit, loc, nrm, idx, ob, mw = sc.ray_cast(dg, cpos, dh.normalized(), distance=max(0.0, dh.length - char.HAND_R * 1.3))
                if hit and ob is not None and ob is not hd:
                    continue                     # the hand itself is hidden
                sh_, el, hn = g.arm_pts[k]
                seen = 0
                inframe = 0
                blockers = set()
                own = {g.hands[k].name} | {o.name for o, sd, _ in g.wrist if sd == k}
                for t in (0.45, 0.75, 1.0):
                    sp = hn.lerp(el, t) if t < 0.95 else el
                    pp = world_to_camera_view(sc, cam, sp)
                    if not (0 < pp.x < 1 and 0 < pp.y < 1 and pp.z > 0):
                        continue
                    inframe += 1
                    ds = sp - cpos
                    hit, loc, nrm, idx, ob, mw = sc.ray_cast(dg, cpos, ds.normalized(), distance=max(0.0, ds.length - 0.03))
                    if not hit or ob.name == g.limbs["arm" + k].name or ob.name in own:
                        seen += 1
                    else:
                        blockers.add(ob.name)
                if inframe >= 2 and seen == 0:
                    issues.setdefault(("floating-hand " + k + " behind " + ",".join(sorted(blockers))[:60], g.name), []).append(f)
            capw = 0.26
            if inside and abs(p.y - CAP_Y) < CAP_H + ry * 0.85 and abs(p.x - 0.5) < capw + r * 0.85 and r > 0.02:
                issues.setdefault(("caption", g.name), []).append(f)
        heads.append(best)
    hs = sorted(h for h in heads if h > 0)
    med = hs[len(hs) // 2] if hs else 0.0
    flag = "  <-- small (target >= 0.12)" if med < 0.12 else ""
    print(f"HEAD {sid}: median largest face = {med:.3f} of frame height{flag}")
    report.append(f"{sid}: head median {med:.3f}{flag}")
    for (kind, name), fr in issues.items():
        line = f"{sid}: {kind} {name} frames {fr[0]}-{fr[-1]} ({len(fr)} samples)"
        report.append(line)
        print("ISSUE", line)
    print("CHECKED", sid, "issues:", len(issues))
open(os.path.join(os.getcwd(), f"check_{which}.txt"), "w").write("\n".join(report) + "\n")
