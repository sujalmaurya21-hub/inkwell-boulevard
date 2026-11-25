# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Mr Miro
"""Helpers for writing a Short as a shot module (see code/examples/*.py and references/PIPELINE.md).

A shot module defines:
    FPS = 30
    SHOTS = [(shot_id, start_frame, end_frame, "cut" | "dissolve" | None), ...]   # global frames, end exclusive
    def build_<id>(sc, cam) -> update(frame)                                       # one per shot
    BUILD = {shot_id: build_fn}
and code/engine/render_shot.py renders any shot of it:
    blender -b --factory-startup --python-exit-code 1 -P code/engine/render_shot.py -- <module> <shot> <out_dir> [scale%] [samples]
"""
import math

import anim
import char
import core
import lightrig
import sets

DISSOLVE = 8


def setup(sc, samples, scale):
    """Render settings of the show: Eevee, motion blur, soft bloom, a camera the shot moves with anim.CamKeys."""
    core.setup_render(sc, samples=samples, scale=scale)
    sc.render.use_motion_blur = True
    sc.render.motion_blur_shutter = 0.22
    core.compositor(sc, bloom=0.18, bloom_threshold=1.6)
    return core.camera(sc, (0, -5, 1.5), (0, 0, 1), lens=28)


def render_range(shots, sid):
    """Frames to render for a shot: its span plus half a dissolve on each dissolving side."""
    i = [s[0] for s in shots].index(sid)
    _, a, b, tin = shots[i]
    if tin == "dissolve":
        a -= DISSOLVE // 2
    if i + 1 < len(shots) and shots[i + 1][3] == "dissolve":
        b += DISSOLVE // 2
    return a, b


def load_set(sc, set_id, time="day"):
    """A library set at a time of day; returns its info (spots, cams, main)."""
    return sets.load(set_id, time, sc)


def cast(lib_id):
    """A library character (library/cast/<id>.json)."""
    return char.Figure.from_library(lib_id)


def spot(info, name, dx=0.0, dy=0.0):
    x, y, z = info["spots"][name]["loc"]
    return (x + dx, y + dy, z)


def cam_from(info, which, f0=0, push=0.0, lens_add=0.0, f1=None):
    """CamKeys starting at one of the set's tested cameras; push > 0 moves toward the target by that fraction."""
    pos, tgt, lens = info["cams"][which]
    from mathutils import Vector
    p0, t0 = Vector(pos), Vector(tgt)
    p1 = t0 + (p0 - t0) * (1.0 - push)
    keys = [(f0, tuple(p0), tuple(t0), lens)]
    if f1 is not None:
        keys.append((f1, tuple(p1), tuple(t0), lens + lens_add))
    return anim.CamKeys(*keys)


def walk(fig, a, b, f, f0, f1, stride=None, swagger=None, **kw):
    """Walk fig from a to b between frames f0 and f1 (eased start and stop), in the character's own walk style."""
    from mathutils import Vector
    w = fig.spec.get("lib", {}).get("walk", {})
    stride = stride or w.get("stride", 0.34)
    t = anim.smooth((f - f0) / max(1, f1 - f0))
    A, B = Vector(a), Vector(b)
    p = A.lerp(B, t)
    d = (B - A)
    yaw = math.atan2(d.x, -d.y)
    moving = f0 < f < f1
    dist = (p - A).length
    fig.pose(loc=tuple(p), yaw=yaw, walk=anim.walk_phase(dist, stride) if moving else None, stride=stride,
             swagger=swagger if swagger is not None else w.get("swagger", 1.0), bob=w.get("bob", 0.08),
             lean=w.get("lean", 0.0), **kw)
    return p, yaw


def update_rig(sc):
    lightrig.update(sc)
