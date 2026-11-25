# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Mr Miro
"""Reusable pieces for the library sets (our own designs, painted-real materials like the film's sets).
Boats, docks, pilings, life rings, rope, string lights, canopy lights, and night practicals."""
import math
import random

import bpy
from mathutils import Vector

import geo
import kit
import mats


def point_light(name, loc, energy=60, color=(1.0, 0.85, 0.6), radius=0.15, coll=None):
    ld = bpy.data.lights.new(name, "POINT")
    ld.energy = energy
    ld.color = color
    ld.shadow_soft_size = radius
    ob = bpy.data.objects.new(name, ld)
    ob.location = loc
    (coll or bpy.context.scene.collection).objects.link(ob)
    return ob


def lamp_glow(loc, time, name, energy=80, coll=None):
    """A practical that only shines at night (golden: dim)."""
    e = {"night": energy, "golden": energy * 0.15}.get(time, 0.0)
    if e > 0:
        point_light(name, loc, energy=e, coll=coll)


def string_lights(name, a, b, n=14, sag=0.35, time="day", coll=None):
    a, b = Vector(a), Vector(b)
    kit.wire(f"{name}_w", tuple(a), tuple(b), sag=sag, coll=coll)
    on = time in ("night", "golden")
    bulb = mats.flat(f"Bulb_{on}", "#fff1d0", emission="#ffd59a" if on else None, estr=4.0 if on else 0.0)
    for i in range(1, n):
        t = i / n
        p = a.lerp(b, t) + Vector((0, 0, -sag * 4 * t * (1 - t)))
        geo.sphere(f"Bulb{name}{i}", 0.045, loc=tuple(p - Vector((0, 0, 0.06))), mat=bulb, coll=coll, segs=12, rings=8)
    if time == "night":
        point_light(f"{name}_glow", tuple(a.lerp(b, 0.5) + Vector((0, 0, -sag - 0.3))), energy=120, coll=coll)


def life_ring(name, loc, yaw=0.0, coll=None):
    red = mats.flat("LifeRed", "#e2424f", rough=0.5)
    wht = mats.flat("LifeWhite", "#f6f3ec", rough=0.5)
    for k in range(4):
        a0 = k * math.pi / 2
        pts = [(0.28 * math.cos(a0 + t * math.pi / 2), 0.0, 0.28 * math.sin(a0 + t * math.pi / 2)) for t in (0, 0.25, 0.5, 0.75, 1.0)]
        ob = geo.tube(f"{name}_{k}", [(loc[0] + p[0] * math.cos(yaw), loc[1] + p[0] * math.sin(yaw), loc[2] + p[2]) for p in pts],
                      0.07, red if k % 2 == 0 else wht, coll)


def pelican(name, loc, yaw=0.0, coll=None):
    """A dozing pelican (ours, the show family: cel shading + the plum outline): body, wing, head, a long orange bill."""
    import char
    root = geo.empty(name, loc, coll)
    wm = char.toon_flat("PelicanBody", "#e9e4da", shade_mult=0.72, gloss=0.3)
    gm = char.toon_flat("PelicanWing", "#8d8a86", shade_mult=0.72, gloss=0.3)
    om = char.toon_flat("PelicanBill", "#f2a93b", shade_mult=0.75, gloss=0.5)
    ps = [geo.sphere(f"{name}_b", 0.22, (0, 0, 0.18), wm, segs=20, rings=12, coll=coll),
          geo.sphere(f"{name}_w", 0.2, (0, 0.06, 0.2), gm, segs=20, rings=12, coll=coll),
          geo.sphere(f"{name}_h", 0.1, (0, -0.16, 0.42), wm, segs=16, rings=10, coll=coll),
          geo.cyl(f"{name}_bill", 0.035, 0.34, (0, -0.2, 0.42), om, r2=0.012, rot=(1.95, 0, 0), segs=10, coll=coll),
          geo.sphere(f"{name}_eye", 0.016, (0.06, -0.22, 0.45), char.toon_flat("PelicanEye", "#2a0c22"), segs=8, rings=6, coll=coll)]
    ps[0].scale = (0.8, 1.2, 0.9)
    ps[1].scale = (0.85, 1.1, 0.7)
    for p_ in ps:
        geo.add_outline(p_, 0.006, mats.outline_mat())
        p_.parent = root
    root.rotation_euler = (0, 0, yaw)
    return root


def piling(name, loc, h=2.2, coll=None, seed=1):
    m = mats.pbr("PilingWood", "wood_planks", tint="#6b5444", tint_amt=0.6, scale=0.6)
    x, y, z = loc
    geo.cyl(f"{name}", 0.16, h, (x, y, z - 1.0), m, segs=14, coll=coll)
    geo.cyl(f"{name}_cap", 0.17, 0.05, (x, y, z - 1.0 + h), mats.flat("PilingCap", "#e9e2d2", rough=0.6), segs=14, coll=coll)
    geo.cyl(f"{name}_rope", 0.172, 0.1, (x, y, z + 0.3), mats.flat("Rope", "#d8c49a", rough=0.9), segs=14, coll=coll)


def dock(name, x0, x1, y0, y1, z=0.35, coll=None):
    deck = mats.pbr("DockPBR", "wood_floor_deck", tint="#c8a87e", tint_amt=0.35, scale=1.4)
    geo.box(name, (x1 - x0, y1 - y0, 0.12), ((x0 + x1) / 2, (y0 + y1) / 2, z), deck, coll=coll)
    edge = mats.pbr("DockEdge", "wood_planks", tint="#7a5e48", tint_amt=0.5, scale=0.8)
    for yy in (y0, y1):
        geo.box(f"{name}_e{yy:.1f}", (x1 - x0, 0.1, 0.22), ((x0 + x1) / 2, yy, z - 0.05), edge, coll=coll)


def cleat(name, loc, coll=None):
    m = mats.flat("Cleat", "#c9ccd3", rough=0.3, metal=1.0)
    geo.box(name, (0.22, 0.06, 0.05), loc, m, bevel=0.015, coll=coll)


def boat(name, loc, yaw=0.0, L=7.0, W=2.4, hull="#fbf8f1", stripe="#5ec8c0", cabin=True, coll=None, seed=1,
         outboard=False, mast=False):
    """A pastel cabin cruiser (ours): bevelled hull with a pointed bow, a stripe, a white cabin with a tinted windscreen,
    a rail, an outboard if small. loc = centre at the waterline; the bow points +X before yaw."""
    root = geo.empty(name, loc, coll)
    parts = []
    hm = mats.flat(f"Hull_{hull}", hull, rough=0.35, coat=0.3, spec=0.5)
    sm = mats.flat(f"Stripe_{stripe}", stripe, rough=0.4, coat=0.3)
    bm = geo.box(f"{name}_hull", (L * 0.78, W, 0.9), (-L * 0.11, 0, 0.25), hm, bevel=0.25, segs=3, coll=coll)
    parts.append(bm)
    bow = geo.cyl(f"{name}_bow", W * 0.5, 0.9, (L * 0.28, 0, -0.2), hm, segs=24, coll=coll)
    bow.scale = (1.6, 1.0, 1.0)
    parts.append(bow)
    parts.append(geo.box(f"{name}_stripe", (L * 0.8, W * 1.01, 0.14), (-L * 0.08, 0, 0.42), sm, coll=coll))
    parts.append(geo.box(f"{name}_deck", (L * 0.75, W * 0.9, 0.06), (-L * 0.1, 0, 0.72),
                         mats.pbr("BoatDeck", "wood_floor_deck", tint="#d8b98e", tint_amt=0.3, scale=0.9), coll=coll))
    if cabin:
        parts.append(geo.box(f"{name}_cabin", (L * 0.3, W * 0.7, 0.9), (-L * 0.05, 0, 1.2), hm, bevel=0.12, coll=coll))
        parts.append(geo.box(f"{name}_ws", (0.06, W * 0.66, 0.5), (L * 0.11, 0, 1.45),
                             mats.flat("BoatGlass", "#2a4b5c", rough=0.05, spec=0.8, alpha=0.7), rot=(0, -0.5, 0), coll=coll))
        for s in (-1, 1):
            parts.append(geo.box(f"{name}_port{s}", (L * 0.18, 0.03, 0.22), (-L * 0.05, s * W * 0.35, 1.3),
                                 mats.flat("BoatPort", "#25455a", rough=0.1, spec=0.8), coll=coll))
    rail = mats.flat("Rail", "#d6dbe0", rough=0.25, metal=1.0)
    for s in (-1, 1):
        parts.append(geo.tube(f"{name}_rail{s}", [(-L * 0.45, s * W * 0.45, 1.05), (L * 0.1, s * W * 0.45, 1.05),
                                                  (L * 0.42, s * W * 0.12, 1.05)], 0.025, rail, coll))
    if mast and cabin:                        # a short radar mast with a pennant: reads as a boat from any angle
        parts.append(geo.cyl(f"{name}_mast", 0.035, 1.6, (-L * 0.05, 0, 1.6), rail, segs=10, coll=coll))
        parts.append(geo.box(f"{name}_flag", (0.02, 0.5, 0.28), (-L * 0.05, 0.27, 3.0), mats.flat(f"Flag_{stripe}", stripe,
                                                                                                 rough=0.6), coll=coll))
        parts.append(geo.box(f"{name}_radar", (0.5, 0.12, 0.06), (-L * 0.05, 0, 2.6), mats.flat("Radar", "#fbf8f1"), coll=coll))
    if outboard:
        parts.append(geo.box(f"{name}_ob", (0.35, 0.4, 0.8), (-L * 0.52, 0, 0.6), mats.flat("Outboard", "#2a2a30", rough=0.4),
                             bevel=0.08, coll=coll))
    for p_ in parts:
        p_.parent = root
    root.rotation_euler = (0, 0, yaw)
    return root
