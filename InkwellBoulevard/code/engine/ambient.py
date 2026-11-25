# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Mr Miro
"""Ambient motion for set dressing: everything that should never be frozen in a hold.
Sets register objects here while they are built (matrix_basis: valid before any depsgraph update; parented parts move in their parent space); render_shot/check_shot call ambient.update(f) every (sub)frame
after the shot's own update. All motion is a pure function of the frame (motion-blur and re-render safe).

    ambient.sway(ob, pivot, amp=0.04, freq=0.09)     # palm fronds, umbrellas, flags, hanging signs
    ambient.flap(gull_root, wings, speed=0.5)       # gulls cross the frame and flap
    ambient.spin(ob, axis="Z", speed=0.35)          # ceiling fans, wheels
    ambient.bob(ob, amp=0.03, freq=0.05)            # boats, floats, buoys
    ambient.flicker(light, base, depth=0.25)        # neon / tube lights / candles
"""
import math

from mathutils import Matrix, Vector

_items = []
WIND = {"dir": Vector((0.8, 0.4, 0.0)).normalized(), "gust": 1.0}


def clear():
    _items.clear()


def add(fn):
    _items.append(fn)
    return fn


def update(f):
    for fn in _items:
        fn(f)


def _gust(f, ph):
    """Slow wind with gusts: base sway + a slower envelope, so a palm never ticks like a metronome."""
    env = 0.65 + 0.35 * math.sin(f * 0.021 + ph * 0.7) * math.sin(f * 0.013 + ph)
    return env * WIND["gust"]


def sway(ob, pivot, amp=0.04, freq=0.09, phase=0.0, flutter=0.0):
    """Rotate ob about a world pivot, mostly round the horizontal axis across the wind (+ a little twist).
    flutter adds a fast small tremble (leaves, fabric)."""
    base = ob.matrix_basis.copy()
    pv = Vector(pivot)
    across = Vector((0, 0, 1)).cross(WIND["dir"]).normalized()

    def fn(f):
        g = _gust(f, phase)
        a = amp * g * (math.sin(f * freq + phase) + 0.35 * math.sin(f * freq * 2.3 + phase * 1.7))
        if flutter:
            a += flutter * math.sin(f * 1.7 + phase * 3.1)
        tw = 0.4 * amp * g * math.sin(f * freq * 0.7 + phase + 1.3)
        R = Matrix.Rotation(a, 4, across) @ Matrix.Rotation(tw, 4, "Z")
        ob.matrix_basis = Matrix.Translation(pv) @ R @ Matrix.Translation(-pv) @ base
    return add(fn)


def flap(root, wings, speed=0.55, phase=0.0, glide=(0.0, 0.0, 0.0), amp=0.55):
    """Gull: wings beat (with glide pauses), the bird drifts along `glide` m/frame and bobs."""
    base = root.matrix_basis.copy()
    wbase = [w.matrix_basis.copy() for w in wings]
    gv = Vector(glide)

    def fn(f):
        beat = math.sin(f * speed + phase)
        pause = 0.5 + 0.5 * math.sin(f * 0.045 + phase)          # long glides between bursts of flapping
        a = amp * beat * (0.25 + 0.75 * pause)
        for k, (w, wb) in enumerate(zip(wings, wbase)):
            s = 1 if k % 2 == 0 else -1
            w.matrix_basis = Matrix.Rotation(-s * a, 4, "X") @ wb
        bobz = 0.06 * math.sin(f * speed + phase - 1.2)
        root.matrix_basis = Matrix.Translation(gv * f + Vector((0, 0, bobz))) @ base
    return add(fn)


def spin(ob, axis="Z", speed=0.35, phase=0.0):
    base = ob.matrix_basis.copy()

    def fn(f):
        ob.matrix_basis = base @ Matrix.Rotation(f * speed + phase, 4, axis)
    return add(fn)


def bob(ob, amp=0.03, freq=0.05, phase=0.0, roll=0.03):
    base = ob.matrix_basis.copy()

    def fn(f):
        z = amp * math.sin(f * freq + phase)
        r = roll * math.sin(f * freq * 0.8 + phase + 0.9)
        ob.matrix_basis = Matrix.Translation((0, 0, z)) @ base @ Matrix.Rotation(r, 4, "X")
    return add(fn)


def flicker(light, base=None, depth=0.25, seed=0.0, rate=0.9):
    """A light (bpy light datablock or object) whose energy hums and occasionally dips."""
    ld = getattr(light, "data", light)
    e0 = base if base is not None else ld.energy

    def fn(f):
        n = math.sin(f * rate + seed) * math.sin(f * rate * 2.7 + seed * 1.9)
        dip = 1.0 - depth * max(0.0, math.sin(f * 0.11 + seed * 3.0) - 0.92) * 12.5   # a rare stutter
        ld.energy = max(0.0, e0 * (1.0 - depth * 0.25 * (0.5 + 0.5 * n)) * dip)
    return add(fn)


def drift(ob, vel, wrap=None, phase=0.0, wobble=0.0):
    """Linear drift (clouds, boats far out, dust motes); wrap=(axis_index, lo, hi) loops it inside a range."""
    base = ob.matrix_basis.copy()
    v = Vector(vel)

    def fn(f):
        off = v * (f + phase)
        if wrap:
            i, lo, hi = wrap
            span = hi - lo
            p = base.translation[i] + off[i]
            off[i] += ((p - lo) % span + lo) - p
        off.z += wobble * math.sin(f * 0.07 + phase)
        ob.matrix_basis = Matrix.Translation(off) @ base
    return add(fn)
