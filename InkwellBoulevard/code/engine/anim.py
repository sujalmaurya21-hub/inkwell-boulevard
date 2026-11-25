# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Mr Miro
"""Animation helpers: eased key tracks, blinks, walk phase from distance, blended hand targets, camera keys, and the
frame handler. Every value is a pure function of the (sub)frame number, so Eevee motion blur and multi-pass renders
are deterministic. Timing rules come from expression snaps 1-2 f, arm gestures 5-6 f with
1-2 f overshoot, turns ≈3 f, blinks 4 f every 2-4 s, steps ≈8 f."""
import math

import bpy
from mathutils import Matrix, Vector

import core


def smooth(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def io_cubic(x):
    x = min(max(x, 0.0), 1.0)
    return 4 * x ** 3 if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2


def out_back(x, s=1.70158):
    x = min(max(x, 0.0), 1.0)
    x -= 1
    return x * x * ((s + 1) * x + s) + 1


def out_cubic(x):
    x = min(max(x, 0.0), 1.0)
    return 1 - (1 - x) ** 3


EASE = {"io": io_cubic, "back": out_back, "out": out_cubic, "lin": lambda x: min(max(x, 0.0), 1.0), "smooth": smooth}


def lerp(a, b, t):
    if isinstance(a, (int, float)):
        return a + (b - a) * t
    if isinstance(a, Vector):
        return a.lerp(b, t)
    if isinstance(a, tuple):
        return tuple(x + (y - x) * t for x, y in zip(a, b))
    return b if t >= 1.0 else a


class Track:
    """keys: [(frame, value, ease_into_this_key)] or (frame, value). Strings / dicts step (snap) at the key."""

    def __init__(self, *keys):
        self.keys = sorted([(k[0], k[1], k[2] if len(k) > 2 else "io") for k in keys], key=lambda k: k[0])

    def at(self, f):
        ks = self.keys
        if f <= ks[0][0]:
            return ks[0][1]
        for (f0, v0, _), (f1, v1, e) in zip(ks, ks[1:]):
            if f < f1:
                if isinstance(v0, (str, dict)) or v0 is None:
                    return v0
                t = (f - f0) / max(f1 - f0, 1e-6)
                return lerp(v0, v1, EASE[e](t))
        return ks[-1][1]


def blink_eyes(f, base, seed=0, period=(70, 95)):
    """Returns the eyes state with a 4-frame blink (2 closed, 1 half, back) every 2.3-3.2 s."""
    if base in ("closed", "happy", "wide"):
        return base
    p = period[0] + (seed * 37) % (period[1] - period[0])
    ph = (f + seed * 13) % p
    if ph < 2:
        return "closed"
    if ph < 3:
        return "half" if base == "open" else base
    return base


def walk_phase(dist, stride=0.3):
    return dist / (2 * stride)


def path_point(pts, s):
    """Point at arc length s along a polyline; returns (point, heading yaw for a figure facing -Y at yaw 0)."""
    acc = 0.0
    for a, b in zip(pts, pts[1:]):
        a, b = Vector(a), Vector(b)
        L = (b - a).length
        if acc + L >= s or b is Vector(pts[-1]):
            t = (s - acc) / max(L, 1e-6)
            t = min(max(t, 0.0), 1.0)
            d = (b - a).normalized()
            yaw = math.atan2(d.x, -d.y)
            return a.lerp(b, t), yaw
        acc += L
    a, b = Vector(pts[-2]), Vector(pts[-1])
    d = (b - a).normalized()
    return b, math.atan2(d.x, -d.y)


def path_length(pts):
    return sum((Vector(b) - Vector(a)).length for a, b in zip(pts, pts[1:]))


def hands_blend(fig, f, track_L, track_R):
    """Hand tracks hold named specs or Vectors; blend between consecutive keys in world space (needs fig.M)."""
    out = {}
    for side, tr in (("L", track_L), ("R", track_R)):
        if tr is None:
            out[side] = "rest"
            continue
        ks = tr.keys
        if f <= ks[0][0] or len(ks) == 1:
            out[side] = _res(fig, ks[0][1], side)
            continue
        val = _res(fig, ks[-1][1], side)
        for (f0, v0, _), (f1, v1, e) in zip(ks, ks[1:]):
            if f < f1:
                t = EASE[e]((f - f0) / max(f1 - f0, 1e-6))
                val = _res(fig, v0, side).lerp(_res(fig, v1, side), t)
                break
        out[side] = val
    return out


def _res(fig, spec, side):
    if callable(spec):
        return Vector(spec())
    if isinstance(spec, Vector):
        return spec
    return fig.resolve(spec, side)


class CamKeys:
    """[(frame, pos, target, lens, roll, ease)] — between keys the camera eases (moves) or drifts (holds)."""

    def __init__(self, *keys):
        self.keys = [(k[0], Vector(k[1]), Vector(k[2]), k[3] if len(k) > 3 else 28.0, k[4] if len(k) > 4 else 0.0,
                      k[5] if len(k) > 5 else "io") for k in keys]

    def at(self, f):
        ks = self.keys
        if f <= ks[0][0]:
            k = ks[0]
            return k[1], k[2], k[3], k[4]
        for a, b in zip(ks, ks[1:]):
            if f < b[0]:
                t = EASE[b[5]]((f - a[0]) / max(b[0] - a[0], 1e-6))
                return a[1].lerp(b[1], t), a[2].lerp(b[2], t), a[3] + (b[3] - a[3]) * t, a[4] + (b[4] - a[4]) * t
        k = ks[-1]
        return k[1], k[2], k[3], k[4]


SHAKES = []          # [(frame, strength)] set by the film's shot module
CAM_SCALE = 1.0      # < 1 pulls every keyed camera toward its target (per shot, from the head-size check)


def shake_offset(f):
    off = Vector((0.0, 0.0, 0.0))
    for f0, amp in SHAKES:
        dt = f - f0
        if 0.0 <= dt < 12.0:
            e = amp * math.exp(-dt / 3.2)
            off += Vector((math.sin(dt * 2.1), math.sin(dt * 2.7 + 1.0), math.sin(dt * 1.8 + 2.0))) * e   # (7-9 rad/frame aliased into jitter)
    return off


def apply_cam(cam, keys, f, drift=0.0012, sway=0.004, orbit=0.0015):
    """Keys + a constant slow dolly-in (the camera never rests; ~1/3 of peak speed between moves) and a
    gentle lateral sway, so holds are never still."""
    pos, tgt, lens, roll = keys.at(f)
    pos = tgt + (pos - tgt) * CAM_SCALE
    d = (tgt - pos)
    if d.length > 1e-6:
        dn = d.normalized()
        t0 = keys.keys[0][0]
        push = min(drift * (f - t0), 0.14 * d.length)
        side = dn.cross(Vector((0, 0, 1)))
        if side.length > 1e-6:
            side.normalize()
        off = dn * push + side * (sway * math.sin((f - t0) * 0.045))
        pos = pos + off
        tgt = tgt + off * 0.6
        # slow continuous orbit around the target (test: the camera keeps drifting at ~1/3 of move speed)
        sgn = 1 if int(t0) % 2 == 0 else -1
        ang = sgn * orbit * (f - t0)
        rel = pos - tgt
        rel = Vector((rel.x * math.cos(ang) - rel.y * math.sin(ang), rel.x * math.sin(ang) + rel.y * math.cos(ang), rel.z))
        pos = tgt + rel
    sh = shake_offset(f)
    cam.location = pos + sh * 0.03
    core.look_at(cam, tgt + sh * 0.02, roll)
    cam.data.lens = lens


def install(update):
    """Register update(frame_float) to run before every (sub)frame."""
    def handler(scene, depsgraph=None):
        f = scene.frame_current + scene.frame_subframe
        import char
        char.TIME = f
        update(f)
        import ambient
        ambient.update(f)
    bpy.app.handlers.frame_change_pre.clear()
    bpy.app.handlers.frame_change_pre.append(handler)
    return handler


# ------------------------------------------------------------------ simple FX meshes
def heart_mesh(name, size=0.25, coll=None):
    import bmesh
    import char
    import geo
    import mats
    bm = bmesh.new()
    pts = []
    for i in range(48):
        t = 2 * math.pi * i / 48
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((x / 17 * size, 0, y / 17 * size))
    vs = [bm.verts.new(p) for p in pts]
    f = bm.faces.new(vs)
    ext = bmesh.ops.extrude_face_region(bm, geom=[f])
    bmesh.ops.translate(bm, vec=Vector((0, size * 0.08, 0)), verts=[v for v in ext["geom"] if isinstance(v, bmesh.types.BMVert)])
    bmesh.ops.translate(bm, vec=Vector((0, -size * 0.04, 0)), verts=bm.verts)
    ob = geo.obj_from_bm(name, bm, mats.unlit("HeartFlat", "#ff5c8a", 1.0), coll=coll)
    geo.add_outline(ob, 0.02 * size / 0.25, mats.outline_mat())
    return ob


def pop_scale(f, f0, dur=8):
    """0 -> overshoot -> 1 pop (comic marks)."""
    if f < f0:
        return 0.0
    return out_back((f - f0) / dur, 2.4)


# ------------------------------------------------------------------ acting layer (test §2: never frozen)
def _hash(i, seed):
    x = math.sin(i * 12.9898 + seed * 78.233) * 43758.5453
    return x - math.floor(x)


def act(f, seed=0, amp=1.0, period=(18, 32), trans=9):     # smoother (owner, prompt 12): 6 -> 9 f, overshoot 1.4 -> 0.9
    """Head (yaw, pitch, roll) offsets that snap to a new attitude every 18-32 frames with a 6-frame out-back move
    (overshoot ~10%), plus breathing. Deterministic per seed."""
    # find the segment containing f
    t = 0.0
    i = 0
    lens = []
    while t <= f + 64:
        L = period[0] + _hash(i, seed + 3) * (period[1] - period[0])
        lens.append((t, L))
        t += L
        i += 1
        if i > 4000:
            break
    k = max(j for j, (t0, L) in enumerate(lens) if t0 <= f) if f >= 0 else 0

    def pose_k(j):
        return (amp * 0.22 * (2 * _hash(j, seed) - 1), amp * 0.09 * (2 * _hash(j, seed + 1) - 1),
                amp * 0.1 * (2 * _hash(j, seed + 2) - 1))
    a = pose_k(k - 1) if k > 0 else (0.0, 0.0, 0.0)
    b = pose_k(k)
    u = out_back((f - lens[k][0]) / trans, 0.9)
    y, p, r = (x + (z - x) * u for x, z in zip(a, b))
    breath = 0.012 * math.sin(f * 2 * math.pi / 75 + seed)
    return (y, p + breath, r)


def add3(a, b):
    return tuple(x + y for x, y in zip(a, b))


def gest(f, seed=0, amp=0.08, period=(26, 36), trans=9):
    """A hand offset (Vector) that snaps to a new position about every second with a 6-frame overshoot move."""
    t = 0.0
    i = 0
    starts = []
    while t <= f + 80:
        L = period[0] + _hash(i, seed + 7) * (period[1] - period[0])
        starts.append((t, L))
        t += L
        i += 1
        if i > 4000:
            break
    k = max(j for j, (t0, L) in enumerate(starts) if t0 <= f) if f >= 0 else 0

    def off(j):
        return Vector((amp * (2 * _hash(j, seed + 11) - 1), amp * 0.6 * (2 * _hash(j, seed + 12) - 1),
                       amp * (2 * _hash(j, seed + 13) - 1)))
    a = off(k - 1) if k > 0 else Vector((0, 0, 0))
    b = off(k)
    u = out_back((f - starts[k][0]) / trans, 1.6)
    return a.lerp(b, u) if u <= 1.0 else b + (b - a) * (u - 1.0)
