# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Mr Miro
"""Signature props for library characters. Same convention as engine/props.py: the grip is at the origin of a root
empty, "forward" is -Y in the holder's frame, every part toon-shaded with the thin prop outline. Our own designs.

    root = libprops.make("metal_detector", "WaltDetector", coll)
    fig.pose(..., hand_props={"R": (root, Matrix.Identity(4))})
"""
import math

import bpy

import char
import geo
import mats


def _m(name, color, shade=0.75, gloss=0.5):
    return char.toon_flat(name, color, shade_mult=shade, gloss=gloss)


def _fin(root, parts, ink=0.004):
    for p_ in parts:
        geo.add_outline(p_, ink, mats.outline_mat())
        p_.parent = root
    return root


def metal_detector(name, coll=None):
    """Grip in the hand, a shaft angled down and forward to a flat search coil just above the ground (~0.9 m long)."""
    root = geo.empty(name, (0, 0, 0), coll)
    dk = _m(f"{name}_dk", "#2e3138", gloss=0.6)
    yl = _m(f"{name}_yl", "#ffd05a")
    ang = 0.95                                     # shaft angle from vertical, pointing forward-down
    L = 0.95
    dx, dz = math.sin(ang), -math.cos(ang)
    ps = [geo.cyl(f"{name}_grip", 0.018, 0.13, (0, 0, -0.05), dk, segs=12, coll=coll),
          geo.box(f"{name}_box", (0.06, 0.1, 0.05), (0, 0.02, 0.06), yl, bevel=0.012, coll=coll),
          geo.cyl(f"{name}_shaft", 0.011, L, (0, 0, 0), _m(f"{name}_al", "#c9ccd3", gloss=0.9), rot=(math.pi - ang, 0, 0),
                  segs=10, coll=coll),        # +Z rotated to (0, -sin a, -cos a): forward and down to the coil
          geo.cyl(f"{name}_coil", 0.11, 0.02, (0, -dx * L, dz * L - 0.01), yl, segs=28, coll=coll, origin="center"),
          geo.cyl(f"{name}_coilin", 0.07, 0.024, (0, -dx * L, dz * L - 0.01), dk, segs=24, coll=coll, origin="center")]
    return _fin(root, ps)


def coffee_pot(name, coll=None):
    """A diner coffee pot: a clear glass bulb with coffee in its lower half, a black lid with a knob, a spout and a big
    black handle at the origin (it read as a grey ball when the glass was greyish and the coffee hidden)."""
    root = geo.empty(name, (0, 0, 0), coll)
    glass = mats.flat(f"{name}_glass", "#eaf8ff", rough=0.03, spec=0.9, alpha=0.18)
    coffee = _m(f"{name}_coffee", "#5a2d16", gloss=0.6)
    dk = _m(f"{name}_dk", "#1e1c22", gloss=0.5)
    ps = [geo.sphere(f"{name}_bulb", 0.08, (0, -0.12, -0.02), glass, segs=28, rings=16, coll=coll),
          geo.cyl(f"{name}_brew", 0.074, 0.06, (0, -0.12, -0.085), coffee, r2=0.07, segs=24, coll=coll),
          geo.cyl(f"{name}_neck", 0.05, 0.05, (0, -0.12, 0.045), glass, r2=0.046, segs=24, coll=coll),
          geo.cyl(f"{name}_lid", 0.054, 0.035, (0, -0.12, 0.085), dk, r2=0.045, segs=24, coll=coll),
          geo.sphere(f"{name}_knob", 0.016, (0, -0.12, 0.13), dk, segs=12, rings=8, coll=coll),
          geo.cyl(f"{name}_spout", 0.012, 0.06, (0, -0.2, 0.07), glass, rot=(-0.9, 0, 0), segs=10, coll=coll),
          geo.box(f"{name}_handle", (0.03, 0.06, 0.13), (0, -0.035, 0.01), dk, bevel=0.012, coll=coll)]
    _fin(root, ps)
    return root


def propeller(name, coll=None):
    """A bronze three-blade boat propeller held by its hub shaft."""
    root = geo.empty(name, (0, 0, 0), coll)
    br = _m(f"{name}_bronze", "#d29a4a", shade=0.7, gloss=0.95)
    ps = [geo.cyl(f"{name}_shaft", 0.014, 0.12, (0, 0, -0.02), _m(f"{name}_st", "#9aa0a8", gloss=0.9), rot=(math.pi / 2, 0, 0),
                  segs=12, coll=coll, origin="center"),
          geo.cyl(f"{name}_hub", 0.035, 0.07, (0, -0.09, -0.02), br, rot=(math.pi / 2, 0, 0), segs=16, coll=coll, origin="center")]
    for k in range(3):
        a = k / 3 * 2 * math.pi
        bl = geo.sphere(f"{name}_blade{k}", 0.075, (0.1 * math.cos(a), -0.09, -0.02 + 0.1 * math.sin(a)), br, segs=16, rings=10,
                        coll=coll)
        bl.scale = (1.0, 0.18, 0.55)
        bl.rotation_euler = (0, -a, 0.35)
        ps.append(bl)
    return _fin(root, ps)


def ring_light(name, coll=None):
    """A selfie pole with a ring light and the phone in its middle; the grip is the bottom of the pole."""
    root = geo.empty(name, (0, 0, 0), coll)
    dk = _m(f"{name}_dk", "#2a2530", gloss=0.6)
    lamp = mats.flat(f"{name}_ring", "#fffaf0", emission="#fff4e0", estr=3.0)
    ring = geo.tube(f"{name}_ringt", [(0.13 * math.cos(a), -0.02, 0.62 + 0.13 * math.sin(a))
                                       for a in [i / 32 * 2 * math.pi for i in range(32)]], 0.016, lamp, coll, cyclic=True)
    ps = [geo.cyl(f"{name}_pole", 0.011, 0.6, (0, 0, -0.04), dk, segs=10, coll=coll),
          geo.box(f"{name}_phone", (0.07, 0.012, 0.13), (0, -0.025, 0.62), dk, bevel=0.01, coll=coll),
          geo.box(f"{name}_screen", (0.06, 0.004, 0.115), (0, -0.033, 0.62), mats.flat(f"{name}_scr", "#ffb3cd", emission="#ffc4d8",
                                                                                     estr=0.8), coll=coll)]
    _fin(root, ps)
    ring.parent = root
    return root


HOLD = {"ring_light": ((0.36, -0.08, -0.06), 0.45), "metal_detector": ((0.2, -0.2, -0.02), 0.0),
        "shoe_boxes": ((0.24, -0.26, -0.3), 0.0), "for_sale_sign": ((0.34, -0.12, -0.28), 0.0),
        "surfboard": ((0.3, -0.05, -0.15), 0.0), "bmx": ((0.3, -0.18, 0.02), 0.0), "fishing_rod": ((0.24, -0.2, 0.0), 0.0),
        "small_dog": ((0.12, -0.24, -0.02), 0.0),
        "squeegee": ((0.26, -0.16, 0.0), 0.0), "traffic_cone": ((0.3, -0.12, -0.02), 0.0)}


def hold(kind):
    """(grip offset in the holder's body space, matrix in the hand) for a signature prop."""
    from mathutils import Matrix, Vector
    off, rot = HOLD.get(kind, ((0.2, -0.22, -0.02), 0.0))
    return Vector(off), Matrix.Rotation(rot, 4, "Y")


KINDS = {"metal_detector": metal_detector, "coffee_pot": coffee_pot, "propeller": propeller, "ring_light": ring_light}


def make(kind, name, coll=None):
    """The signature prop, or None for worn signatures (gold chain, campaign hat: they are parts of the figure)."""
    f = KINDS.get(kind)
    if f is None:
        import libprops_more
        f = libprops_more.KINDS.get(kind)
    if f is None:
        return None
    root = f(name, coll)
    push = PUSH.get(kind, 0.045)              # the prop sits just behind the hand dot, so the grip reads from the front
    if push:
        for ch in root.children:
            ch.location.y += push
    return root


PUSH = {"surfboard": 0.0, "bmx": 0.0, "metal_detector": 0.0, "ring_light": 0.0, "small_dog": 0.0, "fishing_rod": 0.02,
        "golf_club": 0.02, "walking_stick": 0.02, "map": 0.0}
