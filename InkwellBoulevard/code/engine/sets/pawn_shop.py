# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Mr Miro
"""Inside the Golden Gator pawn shop (ours): a long glass display case across the room (watches, rings, cameras on
velvet trays, chains on velvet busts, a bell and a loupe on top), a side case on the right wall, guitars and amps on the
back-left wall, a wall of TVs on the back-right, a barred window to the sunny street on the left wall, a ceiling fan,
pendant lamps over the case, merchandise on the floor, price tags everywhere, our own shop name and posters.
Room x in [-3.8, 3.8], y in [0, 6.4], ceiling 3.0; the cameras look toward +Y. Made-up words only."""
import math
import random

import bpy

import core
import geo
import kit
import mats
import props
import setkit

W0, W1, D, H = -3.8, 3.8, 6.4, 3.0
CY = 3.75                      # the main case centre line
SUN = {"day": (-0.78, -0.42, 0.48), "golden": (-0.9, -0.3, 0.2)}
MAIN = "case_front"
SPOTS = {
    "case_front": dict(loc=(-0.3, 2.95, 0.0), yaw=0.3, kind="stand"),        # customer at the case, turned to the camera
    "behind_counter": dict(loc=(0.3, 4.55, 0.0), yaw=0.0, kind="stand"),      # the clerk behind the case
    "stool_sit": dict(loc=(1.5, 4.75, 0.62), yaw=0.15, kind="sit"),           # clerk stool behind the register
    "guitar_wall": dict(loc=(-2.6, 5.15, 0.0), yaw=0.35, kind="stand"),
    "window_look": dict(loc=(-2.9, 2.6, 0.0), yaw=-math.pi / 2, kind="stand"),  # looking out of the barred window
    "camera_case": dict(loc=(2.45, 2.2, 0.0), yaw=math.pi / 2, kind="stand"),    # browsing the side case
    "walk_in": dict(loc=(-4.9, 0.75, 0.0), yaw=math.pi / 2, kind="walk_in", to=(-0.3, 2.95, 0.0)),
    "walk_out": dict(loc=(-0.3, 2.95, 0.0), yaw=-math.pi / 2, kind="walk_out", to=(-4.9, 0.75, 0.0)),
}
CAMS = {
    "wide": ((2.25, 0.3, 1.75), (-1.0, 5.0, -1.2), 21),          # from the front-right, tilted down onto the floor stock
    "medium": ((0.55, 0.45, 1.32), (-0.3, 2.95, 0.92), 40),
    "close": ((0.15, 1.5, 1.27), (-0.3, 2.95, 0.96), 50),
}

FONT = "Bungee-Regular.ttf"


# ------------------------------------------------------------------ small helpers (own module, no shared edits)
def _f(color, rough=0.6, metal=0.0, **kw):
    return mats.flat(f"PS_{color}_{rough}_{metal}", color, rough=rough, metal=metal, **kw)


def _glow(color, estr, tag=""):
    return mats.flat(f"PSE_{color}_{estr}{tag}", color, emission=color, estr=estr)


_ROT = {"-y": (math.pi / 2, 0, 0), "+y": (math.pi / 2, 0, math.pi), "+x": (math.pi / 2, 0, math.pi / 2),
        "-x": (math.pi / 2, 0, -math.pi / 2), "up": (0, 0, 0)}
_YAW = {"-y": 0.0, "+x": math.pi / 2, "-x": -math.pi / 2, "+y": math.pi}
_N = {"-y": (0, -1), "+x": (1, 0), "-x": (-1, 0), "+y": (0, 1)}


def _txt(C, name, s, size, loc, face="-y", color="#24172a", font=FONT, mat=None, extrude=0.0):
    return geo.text(name, s, size=size, loc=loc, rot=_ROT[face], mat=mat or _f(color, 0.5), font=kit.font(font),
                    extrude=extrude, coll=C)


def _tag(C, name, loc, price, face="-y", rnd=None):
    """A little white price tag with a hand-written price, facing `face`."""
    x, y, z = loc
    n = _N[face]
    yaw = _YAW[face]
    tilt = rnd.uniform(-0.2, 0.2) if rnd else 0.1
    geo.box(f"{name}_t", (0.13, 0.004, 0.07), (x, y, z), _f("#fbf6ea", 0.7), rot=(0, tilt, yaw), coll=C)
    tx = _txt(C, f"{name}_p", price, 0.045, (x + n[0] * 0.004, y + n[1] * 0.004, z - 0.003), face, color="#d0343f",
              font="Montserrat-Black.ttf")
    tx.rotation_euler[1] = tilt if face in ("-y",) else 0.0


def _pl(C, name, loc, energy=60, color=(1.0, 0.85, 0.6), radius=0.15, shadow=False):
    """A point light without shadows by default (the Eevee shadow pool overflows with many shadowed practicals)."""
    ob = setkit.point_light(name, loc, energy=energy, color=color, radius=radius, coll=C)
    ob.data.use_shadow = shadow
    return ob


def _area(C, name, loc, size, energy, color=(1.0, 0.95, 0.86), rot=(0, 0, 0)):
    lt = bpy.data.lights.new(name, "AREA")
    lt.energy = energy
    lt.shape = "RECTANGLE"
    lt.size, lt.size_y = size
    lt.color = color
    ob = bpy.data.objects.new(name, lt)
    ob.location = loc
    ob.rotation_euler = rot
    C.objects.link(ob)
    return ob


def _spot(C, name, loc, target, energy, color, size=0.6, blend=0.2, soft=0.05):
    sp = bpy.data.lights.new(name, "SPOT")
    sp.energy = energy
    sp.color = color
    sp.spot_size = size
    sp.spot_blend = blend
    sp.shadow_soft_size = soft
    ob = bpy.data.objects.new(name, sp)
    ob.location = loc
    C.objects.link(ob)
    core.look_at(ob, target)
    return ob


def guitar(C, name, loc, body="#e2424f", face="-y", tilt=0.0, acoustic=False, rnd=None, price=None):
    """A guitar hanging flat against a wall (body down), facing `face`; loc = the body/neck joint."""
    x, y, z = loc
    root = geo.empty(name, (x, y, z), C)
    bm = _f(body, 0.25) if not acoustic else mats.pbr(f"PS_GtrWood_{body}", "wood_planks", tint=body, tint_amt=0.55, scale=0.4)
    dark = _f("#1d1418", 0.4)
    neckm = _f("#5a3424", 0.5)
    chrome = _f("#d6dbe0", 0.25, 1.0)
    ps = [geo.cyl(f"{name}_lo", 0.2, 0.08, (0, 0, -0.32), bm, rot=(math.pi / 2, 0, 0), origin="center", segs=28, coll=C),
          geo.cyl(f"{name}_up", 0.155, 0.08, (0, 0, -0.1), bm, rot=(math.pi / 2, 0, 0), origin="center", segs=28, coll=C),
          geo.box(f"{name}_neck", (0.055, 0.03, 0.5), (0, -0.05, 0.33), neckm, coll=C),
          geo.box(f"{name}_head", (0.08, 0.03, 0.15), (0, -0.05, 0.65), dark, bevel=0.01, coll=C),
          geo.box(f"{name}_bridge", (0.13, 0.02, 0.03), (0, -0.045, -0.36), dark, coll=C)]
    if acoustic:
        ps.append(geo.cyl(f"{name}_hole", 0.055, 0.01, (0, -0.042, -0.14), dark, rot=(math.pi / 2, 0, 0), origin="center",
                          segs=20, coll=C))
    else:
        ps.append(geo.box(f"{name}_guard", (0.16, 0.012, 0.18), (0.04, -0.043, -0.28), _f("#fbf6ea", 0.4), bevel=0.02, coll=C))

        for k in range(2):
            ps.append(geo.box(f"{name}_pu{k}", (0.09, 0.016, 0.025), (0, -0.05, -0.2 - k * 0.12), chrome, coll=C))
        for k in range(3):
            ps.append(geo.cyl(f"{name}_kn{k}", 0.013, 0.02, (0.1 + 0.02 * k, -0.05, -0.38 + 0.05 * k), chrome,
                              rot=(math.pi / 2, 0, 0), origin="center", segs=10, coll=C))
    for k in range(3):
        for s in (-1, 1):
            ps.append(geo.cyl(f"{name}_peg{k}{s}", 0.008, 0.03, (s * 0.05, -0.05, 0.6 + k * 0.04), chrome,
                              rot=(0, math.pi / 2, 0), origin="center", segs=8, coll=C))
    for k in range(4):
        ps.append(geo.box(f"{name}_str{k}", (0.0015, 0.0015, 0.95), (-0.015 + k * 0.01, -0.068, 0.12), _f("#9a9ea6", 0.3, 1.0),
                          coll=C))
    for p in ps[:2]:                # wide, flat bouts with a pinched waist: a guitar body, not two stacked discs
        p.scale = (1.22, 1.0, 1.0)
    for p in ps:
        p.parent = root
    yaw = _YAW[face]
    root.rotation_euler = (0, tilt, yaw)
    if price:
        n = _N[face]
        _tag(C, f"{name}_tag", (x + 0.13 * math.cos(yaw) + n[0] * 0.07, y + 0.13 * math.sin(yaw) + n[1] * 0.07, z + 0.02), price,
             face, rnd)
    return root


def tv(C, name, loc, w=0.5, screen="#5ab8d8", on=True, flat=False, bars=False, estr=1.2):
    """A CRT (or flat) TV facing -Y; loc = bottom centre."""
    x, y, z = loc
    h = w * (0.78 if not flat else 0.6)
    d = w * (0.8 if not flat else 0.08)
    body = _f("#2b2a30", 0.45) if (int(x * 7) % 3) else _f("#c9bfae", 0.5)
    geo.box(f"{name}_b", (w, d, h), (x, y, z + h / 2), body, bevel=0.03 if not flat else 0.008, coll=C)
    if flat:
        geo.box(f"{name}_ft", (0.2, 0.15, 0.03), (x, y, z + 0.015), body, coll=C)
    sw, sh = w * (0.74 if not flat else 0.92), h * (0.74 if not flat else 0.86)
    sx = x - (0.06 * w if not flat else 0)
    if bars and on:
        cols = ("#f4f1ea", "#f3dd4a", "#5fd9e0", "#68d36a", "#e26bd6", "#e2424f", "#3d5fd8")
        for k, c in enumerate(cols):
            geo.box(f"{name}_bar{k}", (sw / 7, 0.01, sh), (sx - sw / 2 + sw / 14 + k * sw / 7, y - d / 2 - 0.005, z + h * 0.52),
                    _glow(c, estr), coll=C)
    else:
        geo.box(f"{name}_s", (sw, 0.01, sh), (sx, y - d / 2 - 0.005, z + h * 0.52),
                _glow(screen, estr) if on else _f("#1c2a30", 0.15), coll=C)
    if not flat:
        for k in range(2):
            geo.cyl(f"{name}_k{k}", 0.018, 0.02, (x + w * 0.4, y - d / 2 - 0.01, z + h * (0.65 - 0.2 * k)), _f("#8d8a86", 0.4),
                    rot=(math.pi / 2, 0, 0), origin="center", segs=10, coll=C)
        ant = _f("#d6dbe0", 0.3, 1.0)
        geo.tube(f"{name}_ant", [(x - 0.05, y, z + h), (x - 0.18, y + 0.02, z + h + 0.22)], 0.004, ant, C)
        geo.tube(f"{name}_ant2", [(x + 0.03, y, z + h), (x + 0.15, y + 0.02, z + h + 0.24)], 0.004, ant, C)


def watch(C, name, loc, face_col="#f6f1e6", band="#2b2a30", gold=False, s=1.0):
    x, y, z = loc
    case = _f("#d9b24a", 0.25, 1.0) if gold else _f("#d6dbe0", 0.2, 1.0)
    geo.box(f"{name}_band", (0.03 * s, 0.15 * s, 0.006), (x, y, z + 0.003), _f(band, 0.5), coll=C)
    geo.cyl(f"{name}_case", 0.03 * s, 0.014, (x, y, z + 0.004), case, segs=18, coll=C)
    geo.cyl(f"{name}_face", 0.024 * s, 0.002, (x, y, z + 0.018), _f(face_col, 0.3), segs=18, coll=C)
    geo.box(f"{name}_hand", (0.003, 0.018 * s, 0.001), (x, y + 0.006, z + 0.0205), _f("#1d1418", 0.4), coll=C)


def ring(C, name, loc, gem=None, gold=True, r=0.02):
    x, y, z = loc
    m = _f("#e0b84e", 0.2, 1.0) if gold else _f("#e3e6ea", 0.15, 1.0)
    geo.tube(f"{name}", [(x + r * math.cos(a), y, z + r + 0.004 + r * math.sin(a)) for a in
                         [i / 10 * 2 * math.pi for i in range(10)]], 0.004, m, C, cyclic=True)
    if gem:
        geo.sphere(f"{name}_gem", 0.009, loc=(x, y, z + 2 * r + 0.012), mat=_f(gem, 0.05, spec=1.0), segs=10, rings=6, coll=C)
    geo.box(f"{name}_slot", (0.012, 0.03, 0.012), (x, y, z + 0.006), mats.painted("PS_Velvet2", "#14283f", var=0.08, rough=0.95),
            coll=C)


def camera_prop(C, name, loc, yaw=0.0, col="#2b2a30"):
    x, y, z = loc
    root = geo.empty(name, (x, y, z), C)
    ps = [geo.box(f"{name}_b", (0.15, 0.055, 0.09), (0, 0, 0.045), _f(col, 0.45), bevel=0.008, coll=C),
          geo.box(f"{name}_top", (0.055, 0.045, 0.03), (-0.02, 0, 0.1), _f(col, 0.45), coll=C),
          geo.cyl(f"{name}_l", 0.03, 0.06, (0.0, -0.027, 0.045), _f("#1d1418", 0.3), rot=(math.pi / 2, 0, 0), segs=16, coll=C),
          geo.cyl(f"{name}_g", 0.021, 0.004, (0.0, -0.088, 0.045), _f("#5c7f9a", 0.05, spec=1.0), rot=(math.pi / 2, 0, 0),
                  segs=16, coll=C),
          geo.box(f"{name}_trim", (0.151, 0.056, 0.022), (0, 0, 0.078), _f("#cfd3d8", 0.3, 0.9), coll=C)]
    for p in ps:
        p.parent = root
    root.rotation_euler = (0, 0, yaw)


def bust(C, name, loc, chains=2):
    """A velvet neck bust with gold chains (reads as jewellery from far)."""
    x, y, z = loc
    vel = mats.painted("PS_BustVel", "#6a5aa8", var=0.1, rough=0.95, bump=0.05)
    geo.box(f"{name}_base", (0.18, 0.12, 0.03), (x, y, z + 0.015), vel, bevel=0.01, coll=C)
    geo.cyl(f"{name}_neck", 0.045, 0.2, (x, y, z + 0.03), vel, segs=16, coll=C)
    sh = geo.sphere(f"{name}_sh", 0.12, loc=(x, y, z + 0.08), mat=vel, scale=(1.0, 0.45, 0.55), segs=20, rings=10, coll=C)
    gold = _f("#e0b84e", 0.2, 1.0)
    for k in range(chains):
        rr = 0.06 + 0.02 * k
        geo.tube(f"{name}_ch{k}", [(x + rr * math.cos(a), y - 0.055 - 0.004 * k, z + 0.2 - rr * 0.9 * math.sin(a))
                                   for a in [math.pi * i / 8 for i in range(9)]], 0.006, gold, C)
    geo.sphere(f"{name}_pend", 0.016, loc=(x, y - 0.065, z + 0.2 - 0.085), mat=gold, segs=10, rings=6, coll=C)


def display_case(C, name, a0, a1, c, depth=0.62, base_h=0.62, glass_h=0.38, along="x"):
    """A glass-topped display case. along='x': long axis along X from a0..a1, centre line y=c; along='y': long axis
    along Y, centre line x=c (the clerk side faces +X / +Y; the customer panels face -Y / -X)."""
    L = a1 - a0
    m = (a0 + a1) / 2
    wood = mats.pbr("PS_CaseWood", "wood_planks", tint="#6b3f2a", tint_amt=0.55, scale=0.9)
    trim = _f("#d9b24a", 0.3, 0.9)
    glass = mats.flat("PS_CaseGlass", "#dff2f6", rough=0.03, spec=0.9, alpha=0.1)
    velvet = mats.painted("PS_Velvet", "#3a1f4d", var=0.1, rough=0.95, bump=0.05)
    panel = mats.pbr("PS_CasePanel", "wood_planks", tint="#8a5638", tint_amt=0.55, scale=0.6)

    def B(nm, size, loc, mat, **kw):       # (along, across, z) -> world
        if along == "y":
            size = (size[1], size[0], size[2])
            loc = (loc[1], loc[0], loc[2])
        return geo.box(nm, size, loc, mat, coll=C, **kw)

    B(f"{name}_base", (L, depth, base_h), (m, c, base_h / 2), wood, bevel=0.01)
    B(f"{name}_kick", (L + 0.02, depth + 0.02, 0.08), (m, c, 0.04), _f("#2b1d18", 0.6))
    B(f"{name}_floor", (L - 0.04, depth - 0.04, 0.02), (m, c, base_h + 0.01), velvet)
    B(f"{name}_top", (L, depth, 0.015), (m, c, base_h + glass_h), glass)
    for s in (-1, 1):
        B(f"{name}_gl{s}", (L, 0.012, glass_h), (m, c + s * depth / 2, base_h + glass_h / 2), glass)
        B(f"{name}_ge{s}", (0.012, depth, glass_h), (m + s * L / 2, c, base_h + glass_h / 2), glass)
        B(f"{name}_rt{s}", (L, 0.02, 0.02), (m, c + s * depth / 2, base_h + glass_h), trim)
        B(f"{name}_rb{s}", (L, 0.02, 0.025), (m, c + s * depth / 2, base_h), trim)
        for e in (-1, 1):
            B(f"{name}_post{s}{e}", (0.02, 0.02, glass_h), (m + e * L / 2, c + s * depth / 2, base_h + glass_h / 2), trim)
    n = max(1, int(L / 1.2))
    for k in range(1, n):
        B(f"{name}_div{k}", (0.02, depth, glass_h), (a0 + k * L / n, c, base_h + glass_h / 2), trim)
    B(f"{name}_lamp", (L - 0.1, 0.03, 0.015), (m, c + 0.2, base_h + glass_h - 0.02), _glow("#fff3dc", 5.0, "case"))
    for k in range(int(L / 0.7)):
        B(f"{name}_pan{k}", (0.58, 0.012, base_h - 0.2), (a0 + 0.35 + k * (L - 0.7) / max(1, int(L / 0.7) - 1),
                                                          c - depth / 2 - 0.006, base_h / 2 + 0.03), panel)
    return base_h


def build(sc, time="day"):
    C = geo.collection("Set")
    rnd = random.Random(7)
    night = time == "night"
    # ---------------------------------------------------------------- shell: worn wood floor, mint plaster, tin ceiling
    floor = mats.pbr("PS_FloorWood", "wood_floor_deck", tint="#b98a5e", tint_amt=0.45, scale=1.6)
    geo.box("Floor", (W1 - W0 + 0.4, D + 0.4, 0.1), (0, D / 2, -0.05), floor, coll=C)
    scuff = mats.flat("PS_Scuff", "#4a3a2e", rough=0.95, alpha=0.22)
    for k in range(12):
        geo.box(f"Scuff{k}", (rnd.uniform(0.3, 0.9), rnd.uniform(0.1, 0.4), 0.002), (rnd.uniform(-3, 3), rnd.uniform(0.5, 3.2), 0.002),
                scuff, rot=(0, 0, rnd.uniform(0, 3)), coll=C)
    rugm = mats.pbr("PS_Rug", "rough_linen", tint="#7a1f2c", tint_amt=0.8, scale=0.5)
    geo.box("Rug", (1.6, 2.4, 0.012), (-0.9, 2.0, 0.006), rugm, coll=C)
    geo.box("RugBand", (1.4, 2.2, 0.013), (-0.9, 2.0, 0.0065), mats.pbr("PS_RugIn", "rough_linen", tint="#e7b65a", tint_amt=0.7,
                                                                       scale=0.5), coll=C)
    geo.box("RugCore", (1.25, 2.05, 0.014), (-0.9, 2.0, 0.007), rugm, coll=C)
    for k in range(9):
        geo.box(f"RugFr{k}", (0.012, 0.08, 0.004), (-1.5 + k * 0.15, 0.76, 0.006), _f("#f3e3c0", 0.9), coll=C)
    wall = mats.pbr("PS_Wall", "plastered_wall_04", tint="#cfe6d4", tint_amt=0.78, scale=2.5)
    wains = mats.pbr("PS_Wains", "wood_planks", tint="#2f6f6a", tint_amt=0.7, scale=1.0)
    rail = mats.painted("PS_Rail", "#f3ead8", var=0.04)
    geo.box("WallBack", (W1 - W0 + 0.4, 0.2, H), (0, D + 0.1, H / 2), wall, coll=C)
    geo.box("WallR", (0.2, D + 0.4, H), (W1 + 0.1, D / 2, H / 2), wall, coll=C)
    geo.box("WallF", (W1 - W0 + 0.4, 0.2, H), (0, -0.1, H / 2), wall, coll=C)
    WY0, WY1, WZ0, WZ1 = 1.4, 4.1, 0.85, 2.4          # the barred window (left wall)
    for nm, (ya, yb), (za, zb) in (("WLa", (-0.2, 0.3), (0, H)), ("WLb", (1.2, WY0), (0, H)), ("WLc", (WY1, D + 0.2), (0, H)),
                                   ("WLlow", (WY0, WY1), (0, WZ0)), ("WLtop", (WY0, WY1), (WZ1, H)),
                                   ("WLdoor", (0.3, 1.2), (2.2, H))):
        geo.box(nm, (0.2, yb - ya, zb - za), (W0 - 0.1, (ya + yb) / 2, (za + zb) / 2), wall, coll=C)
    for nm, sz, loc in (("WainB", (W1 - W0, 0.03, 0.9), (0, D - 0.015, 0.45)), ("WainR", (0.03, D, 0.9), (W1 - 0.015, D / 2, 0.45)),
                        ("WainLa", (0.03, WY1 - WY0, WZ0), (W0 + 0.015, (WY0 + WY1) / 2, WZ0 / 2)),
                        ("WainLb", (0.03, D - WY1, 0.9), (W0 + 0.015, (WY1 + D) / 2, 0.45))):
        geo.box(nm, sz, loc, wains, coll=C)
    for nm, sz, loc in (("RailB", (W1 - W0, 0.05, 0.05), (0, D - 0.03, 0.92)), ("RailR", (0.05, D, 0.05), (W1 - 0.03, D / 2, 0.92)),
                        ("RailL", (0.05, D - WY1, 0.05), (W0 + 0.03, (WY1 + D) / 2, 0.92)),
                        ("CrownB", (W1 - W0, 0.08, 0.1), (0, D - 0.04, H - 0.05)), ("CrownR", (0.08, D, 0.1), (W1 - 0.04, D / 2, H - 0.05)),
                        ("CrownL", (0.08, D, 0.1), (W0 + 0.04, D / 2, H - 0.05)),
                        ("BaseB", (W1 - W0, 0.03, 0.1), (0, D - 0.035, 0.05)), ("BaseR", (0.03, D, 0.1), (W1 - 0.035, D / 2, 0.05))):
        geo.box(nm, sz, loc, rail, coll=C)
    geo.box("Ceiling", (W1 - W0 + 0.4, D + 0.4, 0.1), (0, D / 2, H + 0.05), mats.painted("PS_Ceil", "#efe8da", var=0.05), coll=C)
    geo.box("TinCeil", (W1 - W0, D, 0.02), (0, D / 2, H - 0.01), mats.patterned("PS_TinPat", "#cfdcd0", pattern="tiles", scale=0.4, line="#9fb0a2", var=0.06, rough=0.7, mortar=0.06), coll=C)
    tube_on = _glow("#fff6e6", 5.0, "tube") if time == "day" else _f("#e8e4da", 0.3)
    for i, x in enumerate((-2.3, 2.3)):
        for j, y in enumerate((1.6, 4.9)):
            geo.box(f"TubeHous{i}{j}", (1.3, 0.24, 0.06), (x, y, H - 0.05), _f("#e7e3da", 0.5), coll=C)
            geo.box(f"Tube{i}{j}", (1.2, 0.16, 0.03), (x, y, H - 0.085), tube_on, coll=C)
    fan = props.cc0("ceiling_fan", (0.3, 2.2, H - 0.02), coll=C)
    if fan is not None:
        import ambient
        ambient.spin(fan, "Z", speed=0.22)
    # pendant lamps over the case (night practicals: warm cones on the glass)
    shade = mats.painted("PS_Shade", "#1f5f58", var=0.05, rough=0.4)
    bulb = _glow("#ffe2b0", 3.0 if time == "day" else 6.0, "pend")
    for k, x in enumerate((-1.3, 0.0, 1.3)):
        geo.cyl(f"PendCord{k}", 0.006, 0.55, (x, CY, H - 0.55), _f("#1d1418", 0.5), segs=6, coll=C)
        geo.cyl(f"PendShade{k}", 0.2, 0.18, (x, CY, H - 0.73), shade, r2=0.05, segs=24, coll=C)
        geo.cyl(f"PendBulb{k}", 0.17, 0.01, (x, CY, H - 0.735), bulb, segs=24, coll=C)
        if time != "day":
            sp = _spot(C, f"PendL{k}", (x, CY, H - 0.8), (x, CY, 0.0), 160 if night else 90, (1.0, 0.78, 0.5), size=1.9, blend=0.7, soft=0.1)
        else:
            _pl(C, f"PendL{k}", (x, CY, H - 0.85), energy=25, color=(1.0, 0.8, 0.55), radius=0.12)
    # things hung from the ceiling: a bicycle, a double-sided banner
    tyre = _f("#1d1418", 0.6)
    bikef = _f("#ff8fa3", 0.35)
    chrome = _f("#d6dbe0", 0.18, 1.0)
    for xx in (-2.95, -2.0):
        geo.tube(f"HBikeW{xx}", [(xx + 0.3 * math.cos(a), 1.3, 2.35 + 0.3 * math.sin(a)) for a in
                                 [i / 16 * 2 * math.pi for i in range(16)]], 0.02, tyre, C, cyclic=True)
    geo.tube("HBikeFrame", [(-2.95, 1.3, 2.35), (-2.5, 1.3, 2.37), (-2.0, 1.3, 2.35), (-2.15, 1.3, 2.75), (-2.65, 1.3, 2.75),
                            (-2.5, 1.3, 2.37)], 0.02, bikef, C)
    for xx in (-2.8, -2.2):
        geo.cyl(f"HBikeHook{xx}", 0.005, 0.3, (xx, 1.3, H - 0.3), _f("#1d1418", 0.5), segs=6, coll=C)
    geo.box("Banner", (1.5, 0.03, 0.34), (-2.2, 3.1, 2.6), _f("#ffd05a", 0.7), coll=C)
    _txt(C, "BannerT", "BUY  SELL  TRADE", 0.14, (-2.2, 3.08, 2.6), color="#a8323a")
    _txt(C, "BannerTb", "BUY  SELL  TRADE", 0.14, (-2.2, 3.12, 2.6), "+y", color="#a8323a")
    for sx in (-0.65, 0.65):
        geo.cyl(f"BannerW{sx}", 0.004, 0.2, (-2.2 + sx, 3.1, 2.77), _f("#1d1418", 0.5), segs=6, coll=C)
    # ---------------------------------------------------------------- outside: the sunny street through the window/door
    geo.box("OutWalk", (4.0, 30, 0.1), (W0 - 2.2, 3.0, -0.05), mats.pbr("PS_Walk", "concrete_pavement", tint="#e3d6c4", tint_amt=0.4,
                                                                         scale=2.0), coll=C)
    geo.box("OutRoad", (9.0, 30, 0.1), (W0 - 8.7, 3.0, -0.08), mats.pbr("PS_Asph", "asphalt_02", tint="#7a7a80", tint_amt=0.3, scale=3),
            coll=C)
    for k in range(6):
        geo.box(f"OutLane{k}", (0.15, 1.6, 0.01), (W0 - 8.7, -6 + k * 3.5, -0.025), _f("#f3e3a0", 0.6), coll=C)
    geo.box("OutCurb", (0.2, 30, 0.14), (W0 - 4.2, 3.0, -0.03), _f("#e9e2d2", 0.6), coll=C)
    facade = mats.pbr("PS_Across", "white_stucco_02", tint="#f6c9b6", tint_amt=0.85, scale=3.0)
    AX = W0 - 13.5
    geo.box("Across", (1.0, 26, 9.0), (AX, 3.0, 4.5), facade, coll=C)
    for r in range(3):
        for k in range(8):
            yy = -6 + k * 2.6
            geo.box(f"AcrWin{r}_{k}", (0.1, 1.1, 1.2), (AX + 0.55, yy, 1.8 + r * 2.8), _f("#2b4b66", 0.08, spec=0.8), coll=C)
            geo.box(f"AcrWinF{r}_{k}", (0.08, 1.25, 1.35), (AX + 0.52, yy, 1.8 + r * 2.8), _f("#fdf8ee", 0.5), coll=C)
    for k, (yy, col) in enumerate(((0.4, "#5ec8c0"), (4.2, "#ff8fa3"), (8.0, "#ffd05a"))):
        for s in range(5):
            geo.box(f"AcrAwn{k}_{s}", (1.2, 0.6, 0.05), (AX + 1.1, yy - 1.2 + s * 0.6, 3.0), _f(col if s % 2 else "#fbf6ec", 0.6),
                    rot=(0, 0.35, 0), coll=C)
    kit.sign_board("AcrSign", (AX + 0.6, 4.2, 3.6), ["CAFE CUBANITO"], w=3.0, h=0.5, bg="#fbf6ec", fg="#e2424f", coll=C, posts=False,
                   sizes=[0.28], yaw=math.pi / 2)
    kit.palm("OutPalm", (W0 - 3.4, 4.6, 0.0), h=7.0, lean=(-0.4, 0.2), seed=5, coll=C)
    kit.palm("OutPalm2", (W0 - 3.6, -2.0, 0.0), h=6.0, lean=(-0.2, -0.3), seed=8, coll=C)
    kit.car("OutCar", (W0 - 6.2, 2.4, 0.0), math.pi / 2, "#ffd05a", "sedan", C)
    kit.car("OutCar2", (W0 - 10.6, 7.0, 0.0), -math.pi / 2, "#c8b6f0", "wagon", C)
    kit.hydrant("OutHyd", (W0 - 3.0, 1.0, 0.0), coll=C)
    kit.lamp_post("OutLamp", (W0 - 3.9, 5.6, 0.0), h=4.6, coll=C, arm=0.8, yaw=0.0)
    setkit.lamp_glow((W0 - 3.9, 5.6, 4.3), time, "OutLampL", energy=300, coll=C)
    # the window: glass, frame, steel bars outside, a hand-lettered card
    glass = mats.flat("PS_WinGlass", "#cfe8ee", rough=0.03, spec=0.8, alpha=0.15)
    g = geo.box("WinGlass", (0.02, WY1 - WY0, WZ1 - WZ0), (W0 - 0.1, (WY0 + WY1) / 2, (WZ0 + WZ1) / 2), glass, coll=C)
    g.visible_shadow = False
    frame = _f("#f3ead8", 0.5)
    WYc = (WY0 + WY1) / 2
    for nm, sz, loc in (("WinSill", (0.3, WY1 - WY0 + 0.2, 0.06), (W0 + 0.02, WYc, WZ0)),
                        ("WinHead", (0.25, WY1 - WY0 + 0.2, 0.08), (W0, WYc, WZ1)),
                        ("WinMull", (0.22, 0.06, WZ1 - WZ0), (W0 - 0.1, WYc, (WZ0 + WZ1) / 2))):
        geo.box(nm, sz, loc, frame, coll=C)
    bars = _f("#2b2a30", 0.35, 0.7)
    nb = int((WY1 - WY0) / 0.17)
    for k in range(nb + 1):
        geo.cyl(f"Bar{k}", 0.014, WZ1 - WZ0, (W0 - 0.24, WY0 + 0.05 + k * (WY1 - WY0 - 0.1) / nb, WZ0), bars, segs=8, coll=C)
    for z in (1.25, 2.05):
        geo.box(f"BarH{z}", (0.03, WY1 - WY0, 0.04), (W0 - 0.24, WYc, z), bars, coll=C)
    # the door (front of the left wall): glass with a barred gate, a little bell, an hours card facing in
    gd = geo.box("DoorGlass", (0.03, 0.9, 2.15), (W0 - 0.1, 0.75, 1.08), glass, coll=C)
    gd.visible_shadow = False
    for nm, sz, loc in (("DoorFrameA", (0.22, 0.06, 2.25), (W0 - 0.1, 0.3, 1.12)), ("DoorFrameB", (0.22, 0.06, 2.25), (W0 - 0.1, 1.2, 1.12)),
                        ("DoorFrameT", (0.22, 1.0, 0.06), (W0 - 0.1, 0.75, 2.2))):
        geo.box(nm, sz, loc, frame, coll=C)
    geo.box("DoorPush", (0.04, 0.6, 0.05), (W0 + 0.02, 0.75, 1.05), _f("#d9b24a", 0.3, 0.9), coll=C)
    for k in range(6):
        geo.cyl(f"GateBar{k}", 0.012, 2.1, (W0 - 0.22, 0.38 + k * 0.15, 0.02), bars, segs=8, coll=C)
    geo.sphere("DoorBell", 0.04, loc=(W0 + 0.08, 0.75, 2.12), mat=_f("#d9b24a", 0.25, 1.0), segs=12, rings=8, coll=C)
    geo.box("HoursCard", (0.01, 0.4, 0.3), (W0 - 0.07, 0.75, 1.5), _f("#fbf6ea", 0.6), coll=C)
    _txt(C, "HoursT1", "OPEN", 0.08, (W0 - 0.06, 0.75, 1.58), "+x", color="#d0343f")
    _txt(C, "HoursT2", "9 TO 9", 0.06, (W0 - 0.06, 0.75, 1.47), "+x", font="Montserrat-Black.ttf")
    # ---------------------------------------------------------------- the main display case + its contents
    bz = display_case(C, "CaseMain", -2.0, 2.0, CY)
    tray_cols = ("#2c1838", "#14283f", "#3d1420")
    for k, x in enumerate((-1.35, 0.0, 1.35)):
        geo.box(f"Tray{k}", (1.2, 0.46, 0.03), (x, CY, bz + 0.035), mats.painted(f"PS_Tray{k}", tray_cols[k], var=0.08, rough=0.95),
                coll=C)
    for r in range(2):                                          # watches, left section
        for c in range(5):
            watch(C, f"Watch{r}{c}", (-1.85 + c * 0.22, CY - 0.1 + r * 0.2, bz + 0.05),
                  face_col=("#f6f1e6", "#1d2a40", "#e9d6a8")[(r + c) % 3],
                  band=("#2b2a30", "#7a4a2a", "#d6dbe0")[(c + 2 * r) % 3], gold=(r + c) % 3 == 1)
    for r in range(3):                                          # rings, middle section
        for c in range(8):
            ring(C, f"Ring{r}{c}", (-0.5 + c * 0.14, CY - 0.14 + r * 0.14, bz + 0.05),
                 gem=("#ff4f6f", "#e9f6ff", "#38d0a8", None)[(r * 3 + c) % 4], gold=(r + c) % 3 != 0)
    for c in range(4):                                          # cameras, right section
        camera_prop(C, f"Cam{c}", (0.85 + c * 0.3, CY + 0.02 * (c % 2), bz + 0.05), yaw=0.15 * (c - 1.5),
                    col=("#2b2a30", "#c9bfae", "#2b2a30", "#7a3a2e")[c])
    for k, (x, word) in enumerate(((-1.35, "WATCHES"), (0.0, "RINGS"), (1.35, "CAMERAS"))):   # cards inside the front glass
        geo.box(f"CaseCard{k}", (0.32, 0.004, 0.07), (x, CY - 0.28, bz + 0.07), _f("#fbf6ea", 0.7), rot=(-0.3, 0, 0), coll=C)
        t = _txt(C, f"CaseCardT{k}", word, 0.04, (x, CY - 0.284, bz + 0.07), color="#a8323a")
        t.rotation_euler[0] = math.pi / 2 - 0.3
    top = bz + 0.385
    geo.cyl("BellBase", 0.05, 0.015, (-1.0, CY - 0.15, top), _f("#1d1418", 0.4), segs=20, coll=C)
    geo.sphere("BellDome", 0.045, loc=(-1.0, CY - 0.15, top + 0.02), mat=chrome, scale=(1, 1, 0.7), segs=20, rings=10, coll=C)
    geo.cyl("BellBtn", 0.009, 0.025, (-1.0, CY - 0.15, top + 0.045), chrome, segs=8, coll=C)
    geo.cyl("Loupe", 0.022, 0.035, (-0.7, CY - 0.18, top), _f("#1d1418", 0.35), segs=16, coll=C)
    geo.cyl("LoupeGlass", 0.018, 0.003, (-0.7, CY - 0.18, top + 0.035), _f("#bfe6f0", 0.02, spec=1.0), segs=16, coll=C)
    geo.box("Pad", (0.36, 0.24, 0.012), (-0.25, CY - 0.05, top + 0.006), mats.painted("PS_Pad", "#14283f", var=0.08, rough=0.95), coll=C)
    ring(C, "PadRing", (-0.32, CY - 0.08, top + 0.012), gem="#38d0a8")
    watch(C, "PadWatch", (-0.15, CY - 0.02, top + 0.012), gold=True, band="#7a4a2a")
    bust(C, "BustA", (-1.6, CY + 0.05, top), chains=3)
    bust(C, "BustB", (-1.3, CY + 0.12, top), chains=2)
    geo.box("Scale", (0.18, 0.16, 0.05), (0.3, CY + 0.05, top + 0.025), _f("#2b2a30", 0.4), bevel=0.01, coll=C)
    geo.cyl("ScalePan", 0.06, 0.008, (0.3, CY + 0.05, top + 0.05), chrome, segs=16, coll=C)
    geo.box("ScaleLcd", (0.08, 0.005, 0.025), (0.3, CY - 0.032, top + 0.03), _glow("#9fe6c8", 1.0, "lcd"), coll=C)
    geo.box("Register", (0.42, 0.4, 0.22), (1.45, CY + 0.08, top + 0.11), _f("#c9bfae", 0.45), bevel=0.02, coll=C)
    geo.box("RegKeys", (0.34, 0.18, 0.02), (1.45, CY - 0.02, top + 0.225), _f("#2b2a30", 0.45), rot=(-0.3, 0, 0), coll=C)
    geo.box("RegScreen", (0.22, 0.04, 0.12), (1.45, CY + 0.18, top + 0.3), _glow("#9fe6c8", 0.9, "reg"), coll=C)
    geo.box("Receipts", (0.12, 0.18, 0.08), (1.85, CY + 0.05, top + 0.04), _f("#fbf6ea", 0.7), coll=C)
    kit.sign_board("CaseSign", (0.75, CY - 0.18, top), ["ASK TO SEE"], w=0.42, h=0.16, bg="#ffd05a", fg="#24172a", coll=C, posts=False,
                   sizes=[0.055])
    geo.cyl("PenCup", 0.04, 0.1, (1.9, CY + 0.2, top), _f("#5ec8c0", 0.5), segs=14, coll=C)
    for k in range(3):
        geo.cyl(f"Pen{k}", 0.005, 0.14, (1.89 + 0.01 * k, CY + 0.2, top + 0.02), _f(("#e2424f", "#3d6fa8", "#2b2a30")[k], 0.4),
                rot=(0.15 * (k - 1), 0.1, 0), segs=6, coll=C)
    # the side case on the right wall (cameras + watches; a boombox and a tape player on top)
    SX = W1 - 0.55
    display_case(C, "CaseSide", 0.9, 3.3, SX, along="y")
    for c in range(4):
        camera_prop(C, f"SCam{c}", (SX + 0.1, 1.15 + c * 0.6, bz + 0.05), yaw=-math.pi / 2 + 0.2 * (c % 2), col=("#2b2a30", "#c9bfae")[c % 2])
        watch(C, f"SWatch{c}", (SX - 0.15, 1.3 + c * 0.6, bz + 0.05), gold=c % 2 == 0)
    props.cc0("boombox", (SX + 0.05, 1.7, top), rot=(0, 0, math.pi / 2), coll=C, scale=0.8)
    _tag(C, "BoomTag", (SX - 0.25, 1.7, top + 0.12), "$35", "-x", rnd)
    props.cc0("portable_cassette_player", (SX, 2.8, top + 0.06), rot=(0, 0, math.pi / 2), coll=C)
    # ---------------------------------------------------------------- back wall: guitars + amps (left), TVs (right)
    slat = mats.patterned("PS_Slat", "#d8cdb8", pattern="planks", scale=0.12, line="#8f8678")
    geo.box("Slatwall", (3.6, 0.03, 1.55), (-1.95, D - 0.02, 1.78), slat, coll=C)
    gcols = (("#e2424f", False), ("#c9883a", True), ("#5ec8c0", False), ("#2b2a30", False), ("#d9a25a", True), ("#ffd05a", False))
    for k, (col, ac) in enumerate(gcols):
        gx = -3.45 + k * 0.6
        guitar(C, f"Gtr{k}", (gx, D - 0.08, 1.72), body=col, acoustic=ac, tilt=0.06 * (k % 2 * 2 - 1), rnd=rnd,
               price=("$120", "$95", "$180", "$75", "$110", "$140")[k])
        geo.cyl(f"GtrHook{k}", 0.01, 0.1, (gx, D - 0.05, 2.42), _f("#2b2a30", 0.4), rot=(math.pi / 2, 0, 0), segs=6, coll=C)
    for k, (x, w, h) in enumerate(((-3.35, 0.7, 0.55), (-2.55, 0.55, 0.45), (-1.85, 0.6, 0.7), (-1.15, 0.5, 0.4))):
        geo.box(f"Amp{k}", (w, 0.35, h), (x, D - 0.3, h / 2), _f("#2b2a30", 0.6), bevel=0.02, coll=C)
        geo.box(f"AmpGrille{k}", (w - 0.08, 0.01, h - 0.15), (x, D - 0.48, h / 2 - 0.04),
                mats.patterned("PS_Grille", "#4a4048", pattern="tiles", scale=0.03, line="#1d1418"), coll=C)
        geo.box(f"AmpPanel{k}", (w - 0.04, 0.01, 0.07), (x, D - 0.48, h - 0.06), _f("#c9a24a", 0.4, 0.6), coll=C)
        _tag(C, f"AmpTag{k}", (x + w / 2 - 0.1, D - 0.49, h - 0.17), ("$60", "$45", "$85", "$30")[k], "-y", rnd)
    geo.cyl("Trumpet", 0.02, 0.4, (-1.85, D - 0.3, 0.75), _f("#d9a441", 0.25, 1.0), rot=(0, math.pi / 2, 0), origin="center", segs=10,
            coll=C)
    geo.cyl("TrumpetBell", 0.07, 0.1, (-1.6, D - 0.3, 0.75), _f("#d9a441", 0.25, 1.0), r2=0.02, rot=(0, -math.pi / 2, 0),
            origin="center", segs=16, coll=C)
    geo.cyl("LampBase", 0.08, 0.3, (-3.35, D - 0.3, 0.55), _f("#5ec8c0", 0.4), segs=16, coll=C)
    geo.cyl("LampShade", 0.16, 0.18, (-3.35, D - 0.3, 0.85), _glow("#ffe2b0", 2.5 if night else 0.6, "shade"), r2=0.1, segs=20, coll=C)
    shelf = mats.pbr("PS_Shelf", "wood_planks", tint="#8a5a3c", tint_amt=0.6, scale=0.8)
    for r, z in enumerate((0.8, 1.5)):
        geo.box(f"TvShelf{r}", (3.0, 0.5, 0.04), (2.25, D - 0.25, z), shelf, coll=C)
    for s in (0.75, 3.75):
        geo.box(f"TvUpr{s}", (0.04, 0.5, 2.1), (s, D - 0.25, 1.05), shelf, coll=C)
    lay = [((1.1, 0.0), 0.6, False, True), ((1.85, 0.0), 0.7, False, False), ((2.65, 0.0), 0.55, False, True),
           ((3.35, 0.0), 0.6, True, False),
           ((1.1, 0.82), 0.55, False, False), ((1.8, 0.82), 0.6, False, True), ((2.55, 0.82), 0.5, False, False),
           ((3.3, 0.82), 0.65, True, True),
           ((1.15, 1.52), 0.5, False, True), ((1.85, 1.52), 0.55, True, False), ((2.6, 1.52), 0.5, False, False),
           ((3.3, 1.52), 0.55, False, True)]
    screens = ("#5ab8d8", "#7fd3ff", "#ff8fa3", "#9fe6c8")
    for k, ((x, z), w, fl, bars_) in enumerate(lay):
        on = (k % 3) != 2
        tv(C, f"TV{k}", (x, D - 0.25, z + 0.02), w=w, screen=screens[k % 4], on=on, flat=fl, bars=bars_ and on,
           estr=1.4 if night else 0.9)
        dd = w * (0.8 if not fl else 0.08)
        _tag(C, f"TVTag{k}", (x + w / 2 - 0.09, D - 0.25 - dd / 2 - 0.01, z + 0.1), ("$40", "$25", "$60", "$15")[k % 4], "-y", rnd)
    # ---------------------------------------------------------------- shop sign, neon, posters, clock
    geo.box("ShopSignRim", (3.9, 0.06, 0.6), (-0.35, D - 0.04, 2.7), _f("#d9b24a", 0.3, 0.9), coll=C)
    geo.box("ShopSign", (3.8, 0.08, 0.52), (-0.35, D - 0.06, 2.7), mats.painted("PS_SignBg", "#1f5f58", var=0.05), coll=C)
    _txt(C, "ShopSignT", "GOLDEN GATOR", 0.27, (-0.35, D - 0.11, 2.76), mat=_f("#ffd05a", 0.4, 0.3), extrude=0.01)
    _txt(C, "ShopSignT2", "PAWN  &  LOAN", 0.11, (-0.35, D - 0.11, 2.53), color="#fbf6ea", font="Montserrat-Black.ttf")
    neon = mats.unlit(f"PS_Neon{time}", "#ff6fa8", 4.0 if night else 2.0)
    geo.box("NeonBack", (0.03, 1.5, 0.42), (W1 - 0.02, 4.55, 2.3), _f("#24172a", 0.5), coll=C)
    _txt(C, "NeonGold", "We Buy Gold", 0.2, (W1 - 0.05, 4.55, 2.3), "-x", mat=neon, font="Pacifico-Regular.ttf")
    if night:
        _pl(C, "NeonGlow", (W1 - 0.6, 4.55, 2.3), energy=25, color=(1.0, 0.45, 0.7), radius=0.4)
    for k, (y, words, bg, fg) in enumerate(((4.7, ["CASH", "LOANS"], "#ffd05a", "#24172a"), (5.6, ["NO", "REFUNDS"], "#fbf6ea", "#d0343f"))):
        kit.sign_board(f"PosterL{k}", (W0 + 0.03, y, 1.7), words, w=0.7, h=0.8, bg=bg, fg=fg, coll=C, posts=False, sizes=[0.17, 0.13],
                       yaw=math.pi / 2)
    kit.sign_board("PosterR", (W1 - 0.03, 5.6, 1.4), ["ALL SALES", "FINAL"], w=0.8, h=0.4, bg="#ff8fa3", fg="#24172a", coll=C,
                   posts=False, sizes=[0.09, 0.09], yaw=-math.pi / 2)
    geo.cyl("ClockRim", 0.2, 0.04, (2.5, D - 0.05, 2.3), _f("#d9b24a", 0.3, 0.9), rot=(math.pi / 2, 0, 0), origin="center", segs=28,
            coll=C)
    geo.cyl("ClockFace", 0.17, 0.045, (2.5, D - 0.055, 2.3), _f("#fbf6ea", 0.4), rot=(math.pi / 2, 0, 0), origin="center", segs=28,
            coll=C)
    geo.box("ClockH", (0.02, 0.01, 0.1), (2.5, D - 0.085, 2.33), _f("#1d1418", 0.4), rot=(0, 0.6, 0), coll=C)
    geo.box("ClockM", (0.015, 0.01, 0.14), (2.53, D - 0.085, 2.27), _f("#1d1418", 0.4), rot=(0, -1.9 + math.pi, 0), coll=C)
    kit.sign_board("TVSign", (2.25, D - 0.04, 1.98), ["TV  $15 & UP"], w=1.4, h=0.22, bg="#fbf6ea", fg="#a8323a", coll=C, posts=False,
                   sizes=[0.1])
    # ---------------------------------------------------------------- right wall: power tools on a pegboard above the side case
    peg = mats.patterned("PS_Peg", "#c9a27a", pattern="tiles", scale=0.08, line="#6b5444", mortar=0.08)
    geo.box("Pegboard", (0.03, 2.6, 1.0), (W1 - 0.02, 2.1, 1.75), peg, coll=C)
    for k in range(4):
        y = 1.1 + k * 0.62
        col = ("#ffd05a", "#e2424f", "#3d6fa8", "#5ec8c0")[k]
        geo.box(f"Drill{k}", (0.1, 0.26, 0.12), (W1 - 0.1, y, 2.05), _f(col, 0.45), bevel=0.02, coll=C)
        geo.box(f"DrillGrip{k}", (0.08, 0.07, 0.2), (W1 - 0.1, y + 0.06, 1.9), _f("#2b2a30", 0.5), coll=C)
        _tag(C, f"DrillTag{k}", (W1 - 0.17, y - 0.16, 1.92), ("$25", "$20", "$30", "$18")[k], "-x", rnd)
    for k in range(6):
        geo.cyl(f"Wrench{k}", 0.012, 0.18 + 0.03 * k, (W1 - 0.05, 1.0 + k * 0.42, 1.35), _f("#cfd3d8", 0.3, 1.0), segs=6, coll=C)
    # ---------------------------------------------------------------- floor merchandise (the wide's foreground)
    for yy in (1.75, 2.75):                               # a bike leaning under the window
        geo.tube(f"BikeW{yy}", [(W0 + 0.28, yy + 0.33 * math.cos(a), 0.34 + 0.33 * math.sin(a)) for a in
                                [i / 16 * 2 * math.pi for i in range(16)]], 0.022, tyre, C, cyclic=True)
    geo.tube("BikeFrame", [(W0 + 0.28, 1.75, 0.34), (W0 + 0.28, 2.25, 0.36), (W0 + 0.28, 2.75, 0.34), (W0 + 0.28, 2.55, 0.8),
                           (W0 + 0.28, 2.1, 0.78), (W0 + 0.28, 2.25, 0.36)], 0.02, _f("#5ec8c0", 0.35), C)
    geo.box("BikeSeat", (0.08, 0.22, 0.05), (W0 + 0.28, 2.08, 0.84), _f("#2b2a30", 0.5), coll=C)
    geo.tube("BikeBar", [(W0 + 0.1, 2.58, 0.95), (W0 + 0.28, 2.58, 0.9), (W0 + 0.46, 2.58, 0.95)], 0.015, chrome, C)
    _tag(C, "BikeTag", (W0 + 0.45, 2.4, 0.75), "$70", "+x", rnd)
    geo.cyl("Kick", 0.28, 0.4, (-2.5, 0.95, 0.3), _f("#e2424f", 0.3), rot=(math.pi / 2, 0, 0.3), origin="center", segs=28, coll=C)
    geo.cyl("KickHead", 0.27, 0.41, (-2.5, 0.95, 0.3), _f("#f6f1e6", 0.5), rot=(math.pi / 2, 0, 0.3), origin="center", segs=28, coll=C)
    geo.cyl("Snare", 0.17, 0.14, (-1.95, 0.75, 0.55), _f("#d6dbe0", 0.25, 1.0), segs=24, coll=C)
    geo.cyl("SnareStand", 0.012, 0.55, (-1.95, 0.75, 0.0), chrome, segs=8, coll=C)
    geo.cyl("Cymbal", 0.22, 0.01, (-3.0, 1.3, 1.1), _f("#d9a441", 0.2, 1.0), r2=0.02, segs=28, coll=C)
    geo.cyl("CymStand", 0.012, 1.1, (-3.0, 1.3, 0.0), chrome, segs=8, coll=C)
    _tag(C, "DrumTag", (-2.5, 0.7, 0.5), "$220", "-y", rnd)
    guitar(C, "GtrStand", (-0.95, 0.75, 0.55), body="#ff8fa3", tilt=-0.2, rnd=rnd, price="$90")
    geo.tube("GStand", [(-1.1, 0.85, 0.0), (-1.0, 0.85, 0.4), (-0.85, 0.85, 0.0)], 0.012, _f("#2b2a30", 0.4), C)
    geo.box("Bin", (0.7, 0.5, 0.55), (0.95, 1.0, 0.275), mats.pbr("PS_Bin", "wood_planks", tint="#b07a4a", tint_amt=0.5, scale=0.6),
            coll=C)
    for k in range(12):
        geo.box(f"Rec{k}", (0.6, 0.012, 0.3), (0.95, 0.81 + k * 0.032, 0.55 + 0.01 * (k % 3)),
                _f(("#ffd05a", "#3d6fa8", "#e2424f", "#5ec8c0", "#fbf6ea", "#2b2a30")[k % 6], 0.5), rot=(0.25, 0, 0), coll=C)
    kit.sign_board("BinSign", (0.95, 0.74, 0.32), ["RECORDS $2"], w=0.62, h=0.14, bg="#fbf6ea", fg="#d0343f", coll=C, posts=False,
                   sizes=[0.07])
    # golf bag, a guitar case, a toolbox, a floor fan
    GBX, GBY = 3.3, 4.3
    geo.cyl("GolfBag", 0.14, 0.85, (GBX, GBY, 0.0), _f("#3d6fa8", 0.5), rot=(0.0, -0.12, 0), segs=16, coll=C)
    for k in range(4):
        geo.cyl(f"Club{k}", 0.01, 0.4, (GBX - 0.15 + 0.04 * k, GBY + 0.03 * (k % 2), 0.83), chrome, rot=(0.0, -0.12, 0), segs=6, coll=C)
        geo.box(f"ClubHead{k}", (0.06, 0.08, 0.06), (GBX - 0.2 + 0.04 * k, GBY + 0.03 * (k % 2), 1.24), _f("#2b2a30", 0.4), coll=C)
    # a small jewellery island near the door side (the wide's foreground): chains on busts, watches, sunglasses
    IY = 1.75
    display_case(C, "CaseIsland", 1.15, 2.35, IY, depth=0.55)
    for k, x in enumerate((1.4, 1.75, 2.1)):
        bust(C, f"IBust{k}", (x, IY + 0.08, bz + 0.03), chains=3 - k % 2)
    for c in range(5):
        watch(C, f"IWatch{c}", (1.3 + c * 0.2, IY - 0.15, bz + 0.05), gold=c % 2 == 1, band=("#2b2a30", "#7a4a2a")[c % 2])
    for c in range(3):
        sx = 1.45 + c * 0.35
        for s in (-1, 1):
            geo.sphere(f"Shades{c}{s}", 0.03, loc=(sx + s * 0.035, IY - 0.02, top + 0.02), mat=_f("#1d1418", 0.1, spec=1.0),
                       scale=(1, 0.3, 0.8), segs=12, rings=8, coll=C)
        geo.box(f"ShadesBr{c}", (0.14, 0.01, 0.008), (sx, IY - 0.02, top + 0.045), _f("#d9b24a", 0.3, 0.9), coll=C)
        geo.box(f"ShadesStand{c}", (0.12, 0.1, 0.01), (sx, IY, top + 0.005), _f("#fbf6ea", 0.5), coll=C)
    kit.sign_board("IslandSign", (1.75, IY - 0.29, bz + 0.12), ["GOLD 50% OFF"], w=0.5, h=0.1, bg="#ff6f91", fg="#fbf6ea", coll=C,
                   posts=False, sizes=[0.05])
    geo.box("GtrCase", (0.4, 0.12, 1.1), (-0.5, 0.45, 0.55), _f("#2b2a30", 0.6), bevel=0.08, rot=(0.15, 0, 0.3), coll=C)
    for k in range(3):
        props.cc0("cardboard_box_01", (W1 - 0.4, 0.45 + k * 0.05, k * 0.34), rot=(0, 0, 0.12 * k), coll=C)
    props.cc0("metal_stool_01", (1.5, 4.75, 0.0), coll=C)
    props.cc0("wooden_crate_01", (-3.2, 4.4, 0.0), rot=(0, 0, 1.4), coll=C)
    props.cc0("potted_plant_02", (W0 + 0.4, 5.9, 0.0), coll=C)
    # an odds-and-ends table by the rug (the medium's lower left): a typewriter, a trophy, a lamp, a vase
    TX, TY = -1.0, 2.62
    props.cc0("side_table_01", (TX, TY, 0.0), coll=C)
    tz = 0.55
    geo.box("Typewriter", (0.3, 0.24, 0.1), (TX - 0.05, TY - 0.02, tz + 0.05), _f("#5ec8c0", 0.4), bevel=0.02, coll=C)
    geo.box("TypeKeys", (0.24, 0.1, 0.02), (TX - 0.05, TY - 0.1, tz + 0.1), _f("#2b2a30", 0.4), rot=(-0.3, 0, 0), coll=C)
    geo.cyl("TypeRoll", 0.025, 0.32, (TX - 0.05, TY + 0.08, tz + 0.12), _f("#2b2a30", 0.4), rot=(0, math.pi / 2, 0), origin="center",
            segs=12, coll=C)
    geo.box("TypePaper", (0.18, 0.005, 0.16), (TX - 0.05, TY + 0.1, tz + 0.2), _f("#fbf6ea", 0.7), rot=(-0.2, 0, 0), coll=C)
    gold = _f("#e0b84e", 0.2, 1.0)
    geo.box("TrophyBase", (0.08, 0.08, 0.06), (TX + 0.18, TY + 0.05, tz + 0.03), _f("#2b1d18", 0.5), coll=C)
    geo.cyl("TrophyStem", 0.012, 0.1, (TX + 0.18, TY + 0.05, tz + 0.06), gold, segs=8, coll=C)
    geo.cyl("TrophyCup", 0.05, 0.08, (TX + 0.18, TY + 0.05, tz + 0.16), gold, r2=0.06, segs=16, coll=C)
    _tag(C, "TypeTag", (TX - 0.05, TY - 0.2, tz + 0.06), "$55", "-y", rnd)
    geo.cyl("Vase", 0.05, 0.22, (TX - 0.2, TY + 0.12, tz), _f("#ff8fa3", 0.3), r2=0.03, segs=16, coll=C)
    # a combo amp with a boombox on it beside the customer spot (the medium's lower right)
    geo.box("FloorAmp", (0.5, 0.32, 0.45), (0.55, 2.15, 0.225), _f("#2b2a30", 0.6), bevel=0.02, coll=C)
    geo.box("FloorAmpGr", (0.42, 0.01, 0.3), (0.55, 1.985, 0.2), mats.patterned("PS_Grille", "#4a4048", pattern="tiles", scale=0.03,
                                                                                 line="#1d1418"), coll=C)
    geo.box("FloorAmpPanel", (0.46, 0.01, 0.06), (0.55, 1.985, 0.4), _f("#c9a24a", 0.4, 0.6), coll=C)
    _tag(C, "FloorAmpTag", (0.72, 1.98, 0.3), "$50", "-y", rnd)
    props.cc0("boombox", (0.55, 2.2, 0.45), rot=(0, 0, 0.15), coll=C, scale=0.6)
    # a sandwich board on the floor by the door side
    for s in (-1, 1):
        geo.box(f"SBoard{s}", (0.5, 0.03, 0.75), (-2.2, 1.9 + s * 0.12, 0.36), mats.painted("PS_SBoard", "#2b2a30", var=0.03),
                rot=(s * 0.16, 0, 0), coll=C)
    kit.sign_board("SBoardT", (-2.2, 1.765, 0.22), ["TODAY", "GUITARS", "20% OFF"], w=0.42, h=0.46, bg="#2b2a30", fg="#fbf6ea",
                   coll=C, posts=False, sizes=[0.07, 0.07, 0.07])
    # ---------------------------------------------------------------- lights
    if not night:      # sunlit street bounce on the facade across (it faces away from the sun): reads sunny through the bars
        _area(C, "StreetBounce", (W0 - 5.0, 3.0, 3.5), (6.0, 12.0), 2500 if time == "day" else 1500,
              (1.0, 0.95, 0.85) if time == "day" else (1.0, 0.75, 0.55), rot=(0, math.pi / 2, 0))
    else:              # lit windows across the street
        for r in range(3):
            for k in range(8):
                if (r * 5 + k * 3) % 4 == 0:
                    geo.box(f"AcrLit{r}_{k}", (0.1, 1.0, 1.1), (AX + 0.57, -6 + k * 2.6, 1.8 + r * 2.8),
                            _glow("#ffcf8a", 2.0, "acr"), coll=C)
    # day: an even cool-white shop; golden: a warmer, dimmer room cut by long orange shafts from the window;
    # night: the tubes are off, the shop lives on the pendants over the case, the neon, the TVs and a desk lamp
    fill = {"day": (520, (1.0, 0.95, 0.86)), "golden": (170, (1.0, 0.66, 0.4)), "night": (70, (1.0, 0.78, 0.55))}[time]
    _area(C, "ShopFill", (0, D / 2, H - 0.12), (6.5, 5.5), fill[0], fill[1])
    _pl(C, "CaseGlow", (0.0, CY - 0.3, 1.3), energy=50 if not night else 15, color=(1.0, 0.9, 0.75), radius=0.5)
    _pl(C, "TVGlow", (2.25, D - 1.1, 1.3), energy=35 if not night else 30, color=(0.6, 0.85, 1.0), radius=0.6)
    _pl(C, "GtrFill", (-2.0, D - 1.3, 2.2), energy=50 if not night else 6, color=(1.0, 0.85, 0.65), radius=0.5)
    _pl(C, "FrontFill", (0.4, 1.2, 2.3), energy=60 if time == "day" else (40 if time == "golden" else 10),
        color=(1.0, 0.93, 0.85), radius=0.6)
    if night:
        _pl(C, "LampGlow", (-3.35, D - 0.5, 1.0), energy=25, color=(1.0, 0.75, 0.45))
        _pl(C, "IslandGlow", (1.75, IY, 1.3), energy=10, color=(1.0, 0.85, 0.6), radius=0.4)
    if time == "golden":
        air = geo.box("ShopAir", (W1 - W0 - 0.2, D - 0.2, H - 0.1), (0, D / 2, H / 2), mats.air_volume("PS_Air", 0.012), coll=C)
        air.hide_viewport = True              # invisible to ray casts; rendered as volume only
        bpy.context.scene.eevee.volumetric_end = 25.0
        # closing time: the low sun rakes through the barred window in long orange shafts right across the floor
        # and onto the case (the tubes are off, the pendants on)
        for k, (oy, tgt) in enumerate(((1.0, (0.3, 3.45, 0.55)), (2.6, (1.0, 4.6, 0.95)))):
            sp = _spot(C, f"WinSunG{k}", (W0 - 5.0, oy, 1.95), tgt, 60000, (1.0, 0.55, 0.28), size=0.3, blend=0.12, soft=0.02)
            sp.data.volume_factor = 3.0
    elif time == "day":
        _spot(C, "WinSunD", (W0 - 2.6, 1.6, 3.6), (W0 + 1.3, 3.7, 0.0), 6000, (1.0, 0.92, 0.78), size=0.6, blend=0.2, soft=0.04)
    # a footlocker of odds and ends right in front of the wide (its foreground)
    lock = mats.pbr("PS_Locker", "wood_planks", tint="#3d6fa8", tint_amt=0.7, scale=0.5)
    geo.box("Locker", (0.75, 0.42, 0.36), (1.75, 1.05, 0.18), lock, bevel=0.015, coll=C)
    geo.box("LockerLid", (0.75, 0.04, 0.42), (1.75, 1.28, 0.55), lock, rot=(-0.25, 0, 0), coll=C)
    brass = _f("#d9b24a", 0.3, 0.9)
    for sx in (-0.3, 0.3):
        geo.box(f"LockerCorner{sx}", (0.06, 0.43, 0.37), (1.75 + sx, 1.05, 0.185), brass, coll=C)
    for k in range(8):
        geo.box(f"VHS{k}", (0.19, 0.03, 0.11), (1.5 + (k % 4) * 0.17, 0.92 + (k // 4) * 0.2, 0.39),
                _f(("#2b2a30", "#e2424f", "#2b2a30", "#3d6fa8")[k % 4], 0.5), rot=(0.4 - 0.15 * (k % 3), 0, 0.1 * (k % 2)), coll=C)
    kit.sign_board("LockerSign", (1.75, 0.83, 0.12), ["ALL $5"], w=0.36, h=0.14, bg="#ffd05a", fg="#24172a", coll=C, posts=False,
                   sizes=[0.08])
    return {}
