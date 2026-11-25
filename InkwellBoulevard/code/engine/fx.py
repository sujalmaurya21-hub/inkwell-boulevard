# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Mr Miro
"""Story effects as deterministic particles (pure functions of the frame, so isolated frames, motion blur and re-renders
all agree; no simulation cache): ballistic bursts (drink splash, sparks, debris, confetti, bills) and smoke/steam puffs.

    fx.burst("Splash", origin, f0=166, n=18, speed=1.6, up=1.2, spread=0.9, gravity=9.8, size=0.018,
             color="#ffb347", life=14, kind="drop")
    fx.smoke("Incense", point_fn, rate=4, life=60, rise=0.012, grow=0.004, color="#e9e4f0", alpha=0.45)
All objects are registered with ambient (updated every (sub)frame after the shot's own update).
"""
import math
import random

import bpy
from mathutils import Matrix, Vector

import ambient
import geo
import mats


def _fade_mat(name, color, strength=1.0, alpha=1.0, emissive=True):
    """Unlit or toon-ish material whose alpha follows the object's colour alpha (per-particle fades)."""
    key = ("fxmat", name)
    if key in mats._cache:
        return mats._cache[key]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    oi = nt.nodes.new("ShaderNodeObjectInfo")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = mats.srgb(color)
    em.inputs["Strength"].default_value = strength
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = alpha
    nt.links.new(oi.outputs["Alpha"], mul.inputs[0])
    nt.links.new(mul.outputs[0], mix.inputs[0])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    for attr, val in (("surface_render_method", "BLENDED"), ("blend_method", "BLEND")):
        try:
            setattr(m, attr, val)
        except (AttributeError, TypeError):
            pass
    mats._cache[key] = m
    return m


def burst(name, origin, f0, n=16, speed=1.4, up=1.0, spread=1.0, gravity=9.8, size=0.02, color="#ffffff", life=14,
          kind="drop", seed=1, floor=None, coll=None, direction=(0, 0, 1), strength=1.2):
    """n pieces leave `origin` (a point or a function f -> point) at frame f0 on ballistic arcs.
    kind: 'drop' (stretched along the velocity), 'spark' (thin, bright, fades), 'chunk' (tumbling debris), 'bill'."""
    rnd = random.Random(seed)
    C = coll or geo.collection("FX")
    mat = _fade_mat(f"FX_{name}", color, strength=strength)
    parts = []
    dirv = Vector(direction).normalized()
    for i in range(n):
        a = rnd.uniform(0, 2 * math.pi)
        r = rnd.uniform(0.2, 1.0) * spread
        v = Vector((math.cos(a) * r, math.sin(a) * r, 0.0)) * speed + dirv * (up * rnd.uniform(0.6, 1.2))
        if kind == "chunk":
            ob = geo.box(f"{name}_{i}", (size, size * rnd.uniform(0.6, 1.0), size * rnd.uniform(0.4, 0.8)), mat=mat, coll=C)
        elif kind == "bill":
            ob = geo.box(f"{name}_{i}", (size * 1.6, size * 0.7, size * 0.02), mat=mat, coll=C)
        else:
            ob = geo.sphere(f"{name}_{i}", size, mat=mat, coll=C, segs=10, rings=6)
        parts.append((ob, v, rnd.uniform(0.7, 1.15) * life, Vector((rnd.uniform(-9, 9), rnd.uniform(-9, 9), rnd.uniform(-9, 9))),
                      rnd.uniform(0, 2)))

    def fn(f):
        o0 = Vector(origin(f0) if callable(origin) else origin)
        for ob, v, lf, spin, delay in parts:
            t = (f - f0 - delay) / 30.0
            age = (f - f0 - delay) / lf
            if t < 0 or age > 1:
                ob.matrix_world = Matrix.Translation(o0) @ Matrix.Scale(1e-4, 4)
                ob.color[3] = 0.0
                continue
            drag = 1.0 if kind != "bill" else math.exp(-2.2 * t)
            g = gravity if kind != "bill" else gravity * 0.18
            p = o0 + v * (t * drag) + Vector((0, 0, -0.5 * g * t * t))
            if floor is not None and p.z < floor:
                p.z = floor
            vel = v * drag + Vector((0, 0, -g * t))
            if kind == "drop":
                d = vel.normalized() if vel.length > 1e-4 else Vector((0, 0, 1))
                q = d.to_track_quat("Z", "Y").to_matrix().to_4x4()
                st = 1.0 + min(2.2, vel.length * 0.5)
                M = Matrix.Translation(p) @ q @ Matrix.Diagonal((1.0, 1.0, st, 1.0))
                s = 1.0 - age * 0.6
            elif kind in ("chunk", "bill"):
                M = Matrix.Translation(p) @ (Matrix.Rotation(spin.x * t, 4, "X") @ Matrix.Rotation(spin.y * t, 4, "Y") @
                                             Matrix.Rotation(spin.z * t, 4, "Z"))
                s = 1.0
            else:   # spark
                M = Matrix.Translation(p)
                s = 1.0 - age
            ob.matrix_world = M @ Matrix.Scale(max(s, 1e-4), 4)
            ob.color[3] = max(0.0, 1.0 - max(0.0, age - 0.6) / 0.4)
    ambient.add(fn)
    return [p[0] for p in parts]


def smoke(name, point, rate=4, life=60, rise=0.012, grow=0.004, size=0.03, color="#eeeaf2", alpha=0.4, f_range=(0, 99999),
          wind=(0.004, 0.0, 0.0), seed=3, coll=None, strength=0.8):
    """Puffs born every `rate` frames at point (or point(f)), rising, drifting, growing and fading over `life` frames."""
    rnd = random.Random(seed)
    C = coll or geo.collection("FX")
    mat = _fade_mat(f"Smoke_{name}", color, strength=strength, alpha=alpha)
    pool = int(life / rate) + 2
    puffs = [(geo.sphere(f"{name}_{i}", size, mat=mat, coll=C, segs=12, rings=8), rnd.uniform(-1, 1), rnd.uniform(-1, 1))
             for i in range(pool)]
    wv = Vector(wind)

    def fn(f):
        for i, (ob, jx, jy) in enumerate(puffs):
            # puff i was born at the latest birth frame b <= f with b = i*rate (mod pool*rate)
            period = pool * rate
            b = f - ((f - i * rate) % period)
            age = (f - b) / life
            if b < f_range[0] or b > f_range[1] or age > 1:
                ob.matrix_world = Matrix.Scale(1e-4, 4)
                ob.color[3] = 0.0
                continue
            o = Vector(point(b) if callable(point) else point)
            t = f - b
            wob = Vector((0.02 * math.sin(t * 0.15 + jx * 3), 0.02 * math.sin(t * 0.12 + jy * 3), 0.0))
            p = o + Vector((0, 0, rise * t)) + wv * t + wob * min(1.0, t / 20)
            s = 1.0 + grow * t / size
            ob.matrix_world = Matrix.Translation(p) @ Matrix.Scale(s, 4)
            ob.color[3] = math.sin(math.pi * min(1.0, age)) ** 0.8
    ambient.add(fn)
    return [p[0] for p in puffs]


# ------------------------------------------------------------------ real water (owner, prompt 12)
def water_mat(name, tint="#eef8ff", rough=0.03, transmission=1.0, rim=0.35):
    """Clear water: a refracting principled shader (IOR 1.33, transmission, very low roughness) with a thin fresnel rim
    so a 1-2 cm drop still reads at phone size; its alpha follows the object's colour alpha (per-drop fades)."""
    key = ("watermat", name)
    if key in mats._cache:
        return mats._cache[key]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    for k, v in (("Base Color", mats.srgb(tint)), ("Roughness", rough), ("IOR", 1.33), ("Transmission Weight", transmission),
                 ("Transmission", transmission), ("Specular IOR Level", 0.9), ("Coat Weight", 0.25), ("Coat Roughness", 0.02)):
        if k in bs.inputs:
            bs.inputs[k].default_value = v
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.2
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (1.0, 1.0, 1.0, 1.0)
    em.inputs["Strength"].default_value = 2.2
    rimm = nt.nodes.new("ShaderNodeMath")
    rimm.operation = "MULTIPLY"
    rimm.inputs[1].default_value = rim
    nt.links.new(lw.outputs["Fresnel"], rimm.inputs[0])
    mix_r = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(rimm.outputs[0], mix_r.inputs[0])
    nt.links.new(bs.outputs[0], mix_r.inputs[1])
    nt.links.new(em.outputs[0], mix_r.inputs[2])
    oi = nt.nodes.new("ShaderNodeObjectInfo")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix_a = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(oi.outputs["Alpha"], mix_a.inputs[0])
    nt.links.new(tr.outputs[0], mix_a.inputs[1])
    nt.links.new(mix_r.outputs[0], mix_a.inputs[2])
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(mix_a.outputs[0], out.inputs["Surface"])
    for attr, val in (("surface_render_method", "DITHERED"), ("use_raytrace_refraction", True), ("use_screen_refraction", True),
                      ("thickness_mode", "SPHERE"), ("blend_method", "HASHED")):
        try:
            setattr(m, attr, val)
        except (AttributeError, TypeError):
            pass
    mats._cache[key] = m
    return m


def teardrop(name, r, mat, coll, tail=1.6, outline=0.12):
    """A water drop: round at +Z, tapering to a point at -Z (it leads with the round end, the tail trails). A thin ink
    outline (fraction of r) keeps a clear drop readable at phone size, like the drawn world around it."""
    ob = geo.sphere(name, r, mat=mat, coll=coll, segs=18, rings=12)
    for v in ob.data.vertices:
        z = v.co.z / r
        if z < 0:
            k = -z
            sq = 1.0 - 0.88 * k ** 1.6
            v.co.x *= sq
            v.co.y *= sq
            v.co.z = -r * k * tail
    if outline:                     # a pale water-blue edge (a dark ink edge made the drops read as metal/plum beads)
        geo.add_outline(ob, r * outline * 0.7, mats.unlit("WaterEdge", "#cdeeff", 1.1))
    return ob


def _hide(ob):
    ob.matrix_world = Matrix.Scale(1e-4, 4)
    ob.color[3] = 0.0


def water_burst(name, origin, f0, n=10, speed=0.8, up=1.0, spread=1.0, gravity=9.8, size=0.014, tint="#eef8ff", life=16,
                seed=1, floor=None, coll=None, direction=(0, 0, 1), transmission=1.0):
    """Real water drops on ballistic arcs: teardrops aligned with their velocity (stretching with speed), and, when
    they reach `floor`, a splat that spreads thin and fades."""
    rnd = random.Random(seed)
    C = coll or geo.collection("FX")
    mat = water_mat(f"Water_{tint}_{transmission}", tint, transmission=transmission)
    dirv = Vector(direction).normalized()
    parts = []
    for i in range(n):
        a = rnd.uniform(0, 2 * math.pi)
        r = rnd.uniform(0.2, 1.0) * spread
        v = Vector((math.cos(a) * r, math.sin(a) * r, 0.0)) * speed + dirv * (up * rnd.uniform(0.6, 1.2))
        s = size * rnd.uniform(0.7, 1.25)
        parts.append((teardrop(f"{name}_{i}", s, mat, C), v, rnd.uniform(0.75, 1.2) * life, rnd.uniform(0, 2), s))

    def fn(f):
        o0 = Vector(origin(f0) if callable(origin) else origin)
        for ob, v, lf, delay, s in parts:
            t = (f - f0 - delay) / 30.0
            if t < 0:
                _hide(ob)
                continue
            p = o0 + v * t + Vector((0, 0, -0.5 * gravity * t * t))
            vel = v + Vector((0, 0, -gravity * t))
            t_hit = None
            if floor is not None:
                aq, bq, cq = -0.5 * gravity, v.z, o0.z - floor          # z(t) = z0 + vz t - g t^2 / 2 = floor
                disc = bq * bq - 4 * aq * cq
                if disc >= 0:
                    t_hit = (-bq - math.sqrt(disc)) / (2 * aq)
            if t_hit is not None and t > t_hit:
                ah = min(1.0, (t - t_hit) * 30 / 10)                     # 10 frames: spread thin, fade
                ph = o0 + v * t_hit
                ob.matrix_world = (Matrix.Translation((ph.x, ph.y, floor + 0.002)) @
                                   Matrix.Diagonal((1.4 + 2.6 * ah, 1.4 + 2.6 * ah, 0.18 * (1 - 0.6 * ah), 1.0)))
                ob.color[3] = max(0.0, 1.0 - ah)
                continue
            age = (f - f0 - delay) / lf
            if age > 1:
                _hide(ob)
                continue
            d = vel.normalized() if vel.length > 1e-4 else Vector((0, 0, -1))
            q = d.to_track_quat("Z", "Y").to_matrix().to_4x4()
            st = 1.0 + min(1.3, vel.length * 0.35)
            ob.matrix_world = Matrix.Translation(p) @ q @ Matrix.Diagonal((1.0 / math.sqrt(st), 1.0 / math.sqrt(st), st, 1.0))
            ob.color[3] = max(0.0, 1.0 - max(0.0, age - 0.75) / 0.25)
    ambient.add(fn)
    return [p[0] for p in parts]


def sweat(fig, name, f0, f1, n=3, seed=5, r=0.012, period=32, coll=None, lon=(0.55, 1.05), lat=(0.3, 0.5)):
    """Sweat beads on a head: each forms at the temple or forehead, grows, slides down the skin following the head
    surface (and its movement), then drips off on a ballistic arc. Repeats every `period` frames in [f0, f1]."""
    import char
    rnd = random.Random(seed)
    C = coll or geo.collection("FX")
    mat = water_mat("Sweat", "#d9f1ff", rim=0.8)
    beads = []
    for i in range(n):
        ob = teardrop(f"{name}_{i}", r, mat, C, tail=1.35)
        side = 1 if i % 2 == 0 else -1
        beads.append((ob, side * rnd.uniform(*lon), rnd.uniform(*lat), i * period / n + rnd.uniform(0, 4), rnd.uniform(0.85, 1.2)))
    slide, fall = 15, 12

    def surf(Mh, lo, la):
        Rr = char.R * 1.025
        return Mh @ Vector((math.sin(lo) * math.cos(la) * Rr, -math.cos(lo) * math.cos(la) * Rr, math.sin(la) * Rr))

    def fn(f):
        Mh = fig.head.matrix_world
        for ob, lo, la0, off, sc in beads:
            k = f - f0 - off
            if f < f0 or f > f1 or k < 0 or fig.head.hide_render:
                _hide(ob)
                continue
            t = k % period
            la1 = -0.12
            if t < slide:
                u = t / slide
                grow = 0.45 + 0.55 * min(1.0, u * 2.5)
                ease = u * u * (3 - 2 * u)
                pw = surf(Mh, lo, la0 + (la1 - la0) * ease)
                ob.matrix_world = (Matrix.Translation(pw) @ Matrix.Rotation(math.pi, 4, "X") @
                                   Matrix.Diagonal((sc * grow, sc * grow, sc * grow * (1.0 + 0.4 * ease), 1.0)))
                ob.color[3] = 1.0
            elif t < slide + fall:
                tt = (t - slide) / 30.0
                pe = surf(Mh, lo, la1)
                out = (pe - Mh.translation)
                out.z = 0.0
                out = out.normalized() if out.length > 1e-5 else Vector((0, -1, 0))
                v = out * 0.35
                p = pe + v * tt + Vector((0, 0, -0.5 * 9.8 * tt * tt))
                vel = v + Vector((0, 0, -9.8 * tt))
                q = vel.normalized().to_track_quat("Z", "Y").to_matrix().to_4x4()
                st = 1.0 + min(1.2, vel.length * 0.35)
                ob.matrix_world = Matrix.Translation(p) @ q @ Matrix.Diagonal((sc / math.sqrt(st), sc / math.sqrt(st), sc * st, 1.0))
                ob.color[3] = max(0.0, 1.0 - max(0.0, (t - slide) / fall - 0.7) / 0.3)
            else:
                _hide(ob)
    ambient.add(fn)
    return [b[0] for b in beads]
