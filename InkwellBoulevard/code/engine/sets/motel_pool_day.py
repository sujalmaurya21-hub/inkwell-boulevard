# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Mr Miro
"""The Pelican Palms motel courtyard by day (ours): a turquoise pool with floats in the middle of a pastel two-storey
motel, loungers with striped towels, umbrellas, a towel cart, an ice machine and a pop machine under the stairs, palms,
the motel doors and the upstairs walkway railing behind, our own name on the roof and on a pole sign.
Pool x in [-4, 4], y in [1.8, 5.8]; deck z = 0; the motel front at y = 9.5 (walkway y 7.7..9.5 at z 3.3); the cameras
stand on the near deck and look toward +Y. Made-up words only."""
import math
import random

import bpy

import core
import geo
import kit
import mats
import props
import setkit

PX0, PX1, PY0, PY1 = -4.0, 4.0, 1.8, 5.8        # the pool
BY = 9.5                                          # the motel front (ground floor wall)
WZ = 3.3                                          # the upstairs walkway level
SUN = {"day": (-0.55, -0.72, 0.55), "golden": (-0.82, -0.45, 0.2)}
MAIN = "pool_edge"
SPOTS = {
    "pool_edge": dict(loc=(-1.2, 1.0, 0.0), yaw=0.25, kind="stand"),          # on the near deck, the pool behind
    "lounger_sit": dict(loc=(3.7, 0.45, 0.42), yaw=0.15, kind="sit"),         # on the near lounger
    "towel_cart": dict(loc=(-4.6, 0.6, 0.0), yaw=0.4, kind="stand"),
    "room_door": dict(loc=(-1.6, 8.9, 0.0), yaw=0.0, kind="stand"),           # outside room 104
    "balcony": dict(loc=(1.6, 8.5, WZ + 0.1), yaw=0.0, kind="stand"),         # on the upstairs walkway, over the pool
    "ice_machine": dict(loc=(7.6, 8.3, 0.0), yaw=-0.3, kind="stand"),
    "far_deck": dict(loc=(-2.4, 6.9, 0.0), yaw=0.1, kind="stand"),            # across the pool
    "walk_in": dict(loc=(-11.0, 0.6, 0.0), yaw=math.pi / 2, kind="walk_in", to=(-1.2, 1.0, 0.0)),
    "walk_out": dict(loc=(-1.2, 1.0, 0.0), yaw=math.pi / 2, kind="walk_out", to=(11.0, 0.6, 0.0)),
}
CAMS = {
    "wide": ((2.0, -1.25, 1.9), (-0.6, 6.0, -1.0), 19),
    "medium": ((-0.4, -1.45, 1.35), (-1.2, 1.0, 0.92), 40),
    "close": ((-0.75, -0.42, 1.27), (-1.2, 1.0, 0.96), 50),
}
FONT = "Bungee-Regular.ttf"


# ------------------------------------------------------------------ small helpers (own module, no shared edits)
def _f(color, rough=0.6, metal=0.0, **kw):
    return mats.flat(f"MP_{color}_{rough}_{metal}", color, rough=rough, metal=metal, **kw)


def _p(color, var=0.06, **kw):
    return mats.painted(f"MPp_{color}_{var}", color, var=var, **kw)


def _glow(color, estr, tag=""):
    return mats.flat(f"MPE_{color}_{estr}{tag}", color, emission=color, estr=estr)


_ROT = {"-y": (math.pi / 2, 0, 0), "+y": (math.pi / 2, 0, math.pi), "+x": (math.pi / 2, 0, math.pi / 2),
        "-x": (math.pi / 2, 0, -math.pi / 2), "up": (0, 0, 0)}


def _txt(C, name, s, size, loc, face="-y", color="#24172a", font=FONT, mat=None, extrude=0.0):
    return geo.text(name, s, size=size, loc=loc, rot=_ROT[face], mat=mat or _f(color, 0.5), font=kit.font(font),
                    extrude=extrude, coll=C)


def _pl(C, name, loc, energy=60, color=(1.0, 0.85, 0.6), radius=0.15, shadow=False):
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


def ring_float(C, name, loc, color="#ff6f91", stripe="#fbf6ea", r=0.42, t=0.12):
    """An inflatable ring: alternating colour segments."""
    x, y, z = loc
    for k in range(8):
        a0 = k * math.pi / 4
        pts = [(x + r * math.cos(a0 + s * math.pi / 16), y + r * math.sin(a0 + s * math.pi / 16), z) for s in range(5)]
        geo.tube(f"{name}_{k}", pts, t, _f(color if k % 2 == 0 else stripe, 0.25, coat=0.4), C)


def lounger_towel(C, name, loc, yaw, color, stripe):
    """A towel draped over a lounger (props.lounger frame: seat at z 0.36-0.40, back tilted at +Y)."""
    root = geo.empty(name, loc, C)
    tm = mats.pbr(f"MP_Towel_{color}", "terry_cloth", tint=color, tint_amt=0.8, scale=0.5)
    sm = mats.pbr(f"MP_Towel_{stripe}", "terry_cloth", tint=stripe, tint_amt=0.8, scale=0.5)
    ps = [geo.box(f"{name}_s", (0.56, 1.1, 0.02), (0, -0.15, 0.415), tm, coll=C),
          geo.box(f"{name}_b", (0.56, 0.62, 0.02), (0, 0.63, 0.67), tm, rot=(-0.85, 0, 0), coll=C),
          geo.box(f"{name}_h", (0.56, 0.02, 0.3), (0, -0.71, 0.27), tm, coll=C)]
    for k, yy in enumerate((-0.4, 0.1)):
        ps.append(geo.box(f"{name}_st{k}", (0.565, 0.08, 0.022), (0, yy, 0.416), sm, coll=C))
    for p in ps:
        p.parent = root
    root.rotation_euler = (0, 0, yaw)


def build(sc, time="day"):
    C = geo.collection("Set")
    rnd = random.Random(17)
    night = time == "night"
    golden = time == "golden"
    # ---------------------------------------------------------------- the deck (pale pavers) around the pool
    deck = mats.pbr("MP_Deck", "concrete_pavement", tint="#f1dccb", tint_amt=0.55, scale=1.6)
    for nm, (x0, x1, y0, y1) in (("DeckS", (-26, 26, -16, PY0)), ("DeckN", (-26, 26, PY1, BY + 6)),
                                 ("DeckW", (-26, PX0, PY0, PY1)), ("DeckE", (PX1, 26, PY0, PY1))):
        geo.box(nm, (x1 - x0, y1 - y0, 0.2), ((x0 + x1) / 2, (y0 + y1) / 2, -0.1), deck, coll=C)
    joint = _f("#d8bfae", 0.9)
    for k in range(-12, 13):                    # paver joints on the near deck: the foreground is not an empty plane
        geo.box(f"JointX{k}", (0.025, 17.0, 0.004), (k * 1.0, -7.1, 0.002), joint, coll=C)
    for j in range(-8, 2):
        geo.box(f"JointY{j}", (40.0, 0.025, 0.004), (0, j * 1.0 + 0.4, 0.002), joint, coll=C)
    stain = mats.flat("MP_Wet", "#b89c8c", rough=0.2, alpha=0.35)
    for k in range(9):                          # wet footprints / splashes near the pool
        geo.box(f"Wet{k}", (rnd.uniform(0.2, 0.7), rnd.uniform(0.15, 0.4), 0.002), (rnd.uniform(-4, 4), rnd.uniform(0.5, 1.6), 0.003),
                stain, rot=(0, 0, rnd.uniform(0, 3)), coll=C)
    # ---------------------------------------------------------------- the pool: tiled basin, coping, water, floats
    tile = mats.pbr("MP_PoolTile", "square_tiles_03", tint="#8fe0ec", tint_amt=0.65, scale=0.6)
    band = mats.pbr("MP_PoolBand", "square_tiles_03", tint="#1f6fa8", tint_amt=0.7, scale=0.3)
    D = 1.4
    geo.box("PoolFloor", (PX1 - PX0, PY1 - PY0, 0.1), ((PX0 + PX1) / 2, (PY0 + PY1) / 2, -D - 0.05), tile, coll=C)
    for nm, sz, loc in (("PoolWN", (PX1 - PX0, 0.1, D), ((PX0 + PX1) / 2, PY1 + 0.05, -D / 2)),
                        ("PoolWS", (PX1 - PX0, 0.1, D), ((PX0 + PX1) / 2, PY0 - 0.05, -D / 2)),
                        ("PoolWW", (0.1, PY1 - PY0, D), (PX0 - 0.05, (PY0 + PY1) / 2, -D / 2)),
                        ("PoolWE", (0.1, PY1 - PY0, D), (PX1 + 0.05, (PY0 + PY1) / 2, -D / 2))):
        geo.box(nm, sz, loc, tile, coll=C)
    for nm, sz, loc in (("BandN", (PX1 - PX0, 0.02, 0.18), ((PX0 + PX1) / 2, PY1 - 0.005, -0.12)),
                        ("BandS", (PX1 - PX0, 0.02, 0.18), ((PX0 + PX1) / 2, PY0 + 0.005, -0.12)),
                        ("BandW", (0.02, PY1 - PY0, 0.18), (PX0 + 0.005, (PY0 + PY1) / 2, -0.12)),
                        ("BandE", (0.02, PY1 - PY0, 0.18), (PX1 - 0.005, (PY0 + PY1) / 2, -0.12))):
        geo.box(nm, sz, loc, band, coll=C)
    for k in range(3):                          # lane lines on the floor
        geo.box(f"Lane{k}", (PX1 - PX0 - 1.0, 0.18, 0.01), (0, PY0 + 1.0 + k * 1.0, -D + 0.01), _f("#1f6fa8", 0.5), coll=C)
    cop = _p("#fbf3e6", 0.04, rough=0.7)
    for nm, sz, loc in (("CopN", (PX1 - PX0 + 0.8, 0.4, 0.08), ((PX0 + PX1) / 2, PY1 + 0.2, 0.04)),
                        ("CopS", (PX1 - PX0 + 0.8, 0.4, 0.08), ((PX0 + PX1) / 2, PY0 - 0.2, 0.04)),
                        ("CopW", (0.4, PY1 - PY0, 0.08), (PX0 - 0.2, (PY0 + PY1) / 2, 0.04)),
                        ("CopE", (0.4, PY1 - PY0, 0.08), (PX1 + 0.2, (PY0 + PY1) / 2, 0.04))):
        geo.box(nm, sz, loc, cop, bevel=0.02, coll=C)
    for k, (x, word) in enumerate(((-3.2, "3 FT"), (0.0, "4 FT"), (3.2, "5 FT"))):     # depth marks on the coping
        _txt(C, f"Depth{k}", word, 0.14, (x, PY0 - 0.2, 0.081), "up", color="#1f6fa8")
    _txt(C, "NoDive", "NO DIVING", 0.13, (-1.6, PY0 - 0.2, 0.081), "up", color="#e2424f")
    if night:
        water = mats.flat("MP_WaterN", "#2bc6e0", rough=0.05, emission="#28d4ff", estr=1.1)
    else:
        water = mats.water("MP_Water", shallow="#6fe8ee", deep="#2fb8d8")
    geo.box("Water", (PX1 - PX0, PY1 - PY0, 0.04), ((PX0 + PX1) / 2, (PY0 + PY1) / 2, -0.17), water, coll=C)
    ring_float(C, "FloatA", (-1.6, 3.4, -0.1), "#ff6f91")
    ring_float(C, "FloatB", (2.2, 4.6, -0.1), "#ffd05a", stripe="#5ec8c0", r=0.36)
    geo.box("Mattress", (0.75, 1.7, 0.12), (0.6, 3.6, -0.1), _f("#ffb07a", 0.3, coat=0.4), bevel=0.05, rot=(0, 0, 0.5), coll=C)
    for k in range(5):
        t = (k - 2) * 0.3
        geo.box(f"MattressRib{k}", (0.76, 0.03, 0.13), (0.6 - math.sin(0.5) * t, 3.6 + math.cos(0.5) * t, -0.1), _f("#f39a64", 0.3),
                rot=(0, 0, 0.5), coll=C)
    geo.box("MattressPillow", (0.7, 0.3, 0.2), (0.6 + math.sin(0.5) * 0.7, 3.6 - math.cos(0.5) * 0.7, -0.06),
            _f("#ffd05a", 0.3, coat=0.4), bevel=0.06, rot=(0, 0, 0.5), coll=C)
    for k, (x, y, cs) in enumerate(((-3.0, 2.6, ("#ff6f91", "#fbf6ea")), (3.2, 2.5, ("#5ec8c0", "#ffd05a")))):
        geo.sphere(f"Ball{k}", 0.2, loc=(x, y, -0.08), mat=_f(cs[0], 0.35, coat=0.3), segs=20, rings=12, coll=C)
        geo.sphere(f"BallB{k}", 0.202, loc=(x, y, -0.08), mat=_f(cs[1], 0.35), scale=(0.35, 1.0, 1.0), segs=20, rings=12, coll=C)
    chrome = _f("#d6dbe0", 0.2, 1.0)
    for s in (-1, 1):                           # the pool ladder
        geo.tube(f"Ladder{s}", [(PX1 - 0.9 + s * 0.25, PY1 + 0.35, 0.0), (PX1 - 0.9 + s * 0.25, PY1 + 0.25, 0.85),
                                (PX1 - 0.9 + s * 0.25, PY1 - 0.05, 0.6), (PX1 - 0.9 + s * 0.25, PY1 - 0.1, -0.8)], 0.025, chrome, C)
    # ---------------------------------------------------------------- the motel: two storeys, doors, walkway, railing
    wall = mats.pbr("MP_Stucco", "white_stucco_02", tint="#f7c9c0", tint_amt=0.85, scale=3.0, bump=0.6)
    trim = _p("#fdf8ee", 0.04)
    door = _p("#5ec8c0", 0.05)
    door2 = _p("#ffd05a", 0.05)
    geo.box("Block", (26, 5, 6.7), (0, BY + 2.5, 3.35), wall, coll=C)
    geo.box("Wainscot", (26, 0.05, 0.6), (0, BY - 0.02, 0.3), _p("#e9a99c", 0.05), coll=C)
    geo.box("Walkway", (26, 1.8, 0.2), (0, BY - 0.9, WZ), mats.pbr("MP_Walk", "brushed_concrete", tint="#f3e3d6", tint_amt=0.6,
                                                                   scale=2.0), coll=C)
    geo.box("WalkFascia", (26, 0.08, 0.3), (0, BY - 1.82, WZ - 0.02), trim, coll=C)
    geo.box("WalkUnder", (26, 1.78, 0.01), (0, BY - 0.9, WZ - 0.105), _p("#fbf0e6", 0.04), coll=C)
    geo.box("Roof", (26.6, 7.6, 0.3), (0, BY + 1.8, 6.85), _p("#5ec8c0", 0.05), coll=C)
    tiles = mats.pbr("MP_RoofTile", "clay_roof_tiles", tint="#e88a6a", tint_amt=0.5, scale=1.2)
    geo.box("Mansard", (26.6, 1.4, 0.7), (0, BY - 1.4, 6.55), tiles, rot=(0.45, 0, 0), coll=C)
    rail = _p("#5ec8c0", 0.04)
    geo.box("RailTop", (26, 0.07, 0.07), (0, BY - 1.78, WZ + 1.0), rail, coll=C)
    geo.box("RailMid", (26, 0.04, 0.04), (0, BY - 1.78, WZ + 0.55), rail, coll=C)
    for i in range(105):
        geo.box(f"Baluster{i}", (0.035, 0.035, 0.9), (-13 + i * 0.25, BY - 1.78, WZ + 0.55), rail, coll=C)
    for i in range(10):
        geo.box(f"Post{i}", (0.2, 0.2, WZ), (-12.6 + i * 2.8, BY - 1.75, WZ / 2), trim, coll=C)
        geo.box(f"PostUp{i}", (0.16, 0.16, 2.9), (-12.6 + i * 2.8, BY - 1.75, WZ + 1.55), trim, coll=C)
    lamp_m = _glow("#fff1d0", 0.8 if night else 0.35, "wl") if not time == "day" else _f("#fff1d0", 0.3)
    num_m = _f("#d9a441", 0.3, 0.8)
    for fl, z in ((0, 0.0), (1, WZ + 0.1)):
        for i in range(8):
            x = -11.0 + i * 3.0
            dm = door if (i + fl) % 3 else door2
            geo.box(f"Door{fl}{i}", (0.95, 0.06, 2.1), (x, BY - 0.03, z + 1.05), dm, coll=C)
            geo.box(f"DoorFr{fl}{i}", (1.1, 0.05, 2.2), (x, BY - 0.01, z + 1.1), trim, coll=C)
            geo.sphere(f"Knob{fl}{i}", 0.035, loc=(x + 0.35, BY - 0.08, z + 1.0), mat=num_m, segs=10, rings=6, coll=C)
            _txt(C, f"Num{fl}{i}", str((fl + 1) * 100 + i + 1), 0.15, (x, BY - 0.07, z + 1.75), mat=num_m)
            lit = night and (i + fl) % 3 != 0
            wx = x + 1.45
            geo.box(f"WinFr{fl}{i}", (1.3, 0.05, 1.0), (wx, BY - 0.01, z + 1.45), trim, coll=C)
            geo.box(f"Win{fl}{i}", (1.18, 0.06, 0.88), (wx, BY - 0.03, z + 1.45),
                    _glow("#ffd59a", 0.8, "win") if lit else _f("#2b4b66", 0.08, spec=0.8), coll=C)
            # half-drawn curtains in every window (rooms, not blank panels)
            cc = ("#ff8fa3", "#ffd05a", "#bfe2dc")[(i + fl) % 3]
            for s in (-1, 1):
                geo.box(f"Curt{fl}{i}{s}", (0.36, 0.02, 0.86), (wx + s * 0.4, BY - 0.07, z + 1.45), _f(cc, 0.8), coll=C)
            geo.box(f"AC{fl}{i}", (0.55, 0.4, 0.32), (wx + 0.3, BY - 0.22, z + 0.65), _p("#e3ded4", 0.08), bevel=0.02, coll=C)
            geo.box(f"WL{fl}{i}", (0.14, 0.1, 0.22), (x - 0.7, BY - 0.06, z + 2.05), lamp_m, bevel=0.02, coll=C)
            geo.box(f"Mat{fl}{i}", (0.8, 0.5, 0.012), (x, BY - 0.35, z + 0.006), _f(("#ff8fa3", "#5ec8c0", "#ffd05a")[i % 3], 0.9), coll=C)
            if night and i % 2 == 0:
                _pl(C, f"Porch{fl}{i}", (x - 0.7, BY - 0.6, z + 2.0), energy=40, color=(1.0, 0.82, 0.6), radius=0.2)
    # life on the walkway and at the doors: chairs, a plant, a towel over the rail, a housekeeping trolley sign
    props.cc0("plastic_monobloc_chair_01", (0.9, BY - 0.6, WZ + 0.1), rot=(0, 0, 3.3), coll=C)
    props.cc0("plastic_monobloc_chair_01", (-4.3, BY - 0.7, 0.0), rot=(0, 0, 2.9), coll=C)
    props.cc0("potted_plant_02", (-2.6, BY - 0.4, WZ + 0.1), coll=C)
    props.cc0("potted_plant_01", (4.3, BY - 0.4, 0.0), coll=C)
    props.cc0("planter_pot_clay", (6.6, BY - 0.4, WZ + 0.1), coll=C)
    for k, (x, col) in enumerate(((-0.3, "#ffd05a"), (5.2, "#ff6f91"), (-6.4, "#5ec8c0"))):
        geo.box(f"RailTowel{k}", (0.8, 0.05, 0.6), (x, BY - 1.82, WZ + 0.75), mats.pbr(f"MP_Towel_{col}", "terry_cloth", tint=col,
                                                                                         tint_amt=0.8, scale=0.5), coll=C)
    kit.sign_board("DND", (1.35, BY - 0.1, WZ + 0.85), ["DO NOT", "DISTURB"], w=0.14, h=0.24, bg="#ff6f91", fg="#fbf6ea",
                   coll=C, posts=False, sizes=[0.03, 0.03])
    # the stairs at the right end, the ice machine + pop machine under them
    for k in range(16):
        geo.box(f"Step{k}", (1.2, 0.28, 0.06), (11.2, 2.6 + k * 0.28, 0.2 + k * 0.206), trim, coll=C)
    for s in (-1, 1):
        geo.tube(f"StairRail{s}", [(11.2 + s * 0.6, 2.6, 1.1), (11.2 + s * 0.6, 2.6 + 15 * 0.28, 1.1 + 15 * 0.206)], 0.03, rail, C)
        geo.box(f"Stringer{s}", (0.06, 4.6, 0.25), (11.2 + s * 0.62, 4.7, 1.75), trim, rot=(0.635, 0, 0), coll=C)
    IX = 7.6
    geo.box("IceMachine", (0.9, 0.8, 1.7), (IX, BY - 0.45, 0.85), _p("#f3f6f8", 0.04), bevel=0.03, coll=C)
    geo.box("IcePanel", (0.8, 0.02, 0.45), (IX, BY - 0.86, 1.35), _f("#2f7fd0", 0.4), coll=C)
    _txt(C, "IceT", "ICE", 0.26, (IX, BY - 0.875, 1.35), color="#ffffff", extrude=0.005)
    geo.box("IceDoor", (0.6, 0.02, 0.5), (IX, BY - 0.86, 0.7), _f("#d6dbe0", 0.3, 0.8), coll=C)
    geo.box("IceHandle", (0.4, 0.04, 0.04), (IX, BY - 0.89, 0.9), chrome, coll=C)
    geo.box("IceBucket", (0.25, 0.25, 0.2), (IX - 0.2, BY - 1.0, 0.1), _f("#ff8fa3", 0.4), coll=C)
    VX = 8.7
    geo.box("PopMachine", (0.95, 0.85, 1.9), (VX, BY - 0.45, 0.95), _p("#e2424f", 0.04), bevel=0.03, coll=C)
    geo.box("PopFace", (0.6, 0.02, 1.2), (VX - 0.1, BY - 0.885, 1.15), _glow("#fff2d6", 1.5 if night else 0.6, "pop"), coll=C)
    for k in range(6):
        geo.box(f"PopBtn{k}", (0.12, 0.02, 0.1), (VX + 0.33, BY - 0.885, 1.6 - k * 0.15),
                _f(("#ffd05a", "#5ec8c0", "#ff8fa3", "#fbf6ea", "#7fd3ff", "#c8f07a")[k], 0.4), coll=C)
    _txt(C, "PopT", "COLD POP", 0.12, (VX - 0.1, BY - 0.9, 1.6), color="#e2424f")
    _txt(C, "PopT2", "25c", 0.12, (VX - 0.1, BY - 0.9, 1.0), color="#24172a", font="Montserrat-Black.ttf")
    # the name: big letters on the roof, a pole sign with VACANCY on the left, the office door sign
    sign_m = _glow("#ff6f91", 1.2 if night else 0.5, "name") if not time == "day" else _f("#ff6f91", 0.35)
    geo.box("RoofSignBack", (9.2, 0.25, 1.4), (-1.0, BY - 1.4, 7.8), _p("#203a5a" if night else "#fbf6ec", 0.03), bevel=0.04, coll=C)
    geo.box("RoofSignRim", (9.4, 0.2, 1.55), (-1.0, BY - 1.33, 7.8), _p("#5ec8c0", 0.04), coll=C)
    _txt(C, "RoofSignT", "Pelican Palms", 0.82, (-1.0, BY - 1.54, 7.9), mat=sign_m, font="Pacifico-Regular.ttf", extrude=0.02)
    for s in (-1, 1):
        geo.box(f"RoofSignLeg{s}", (0.15, 0.15, 1.2), (-1.0 + s * 3.8, BY - 1.2, 6.9), trim, coll=C)
    kit.sign_board("MotelWord", (-1.0, BY - 1.9, WZ - 0.42), ["M O T E L"], w=3.2, h=0.36, bg="#5ec8c0", fg="#fbf6ec", coll=C,
                   posts=False, sizes=[0.24])
    PSX, PSY = -9.0, 6.6               # a low pole sign: outside the medium, whole, lit and turned to the wide camera
    geo.box("PolePost", (0.22, 0.22, 3.9), (PSX, PSY, 1.95), trim, coll=C)
    proot = geo.empty("PoleSignRoot", (PSX, PSY, 0.0), C)
    pparts = [geo.box("PoleSign", (1.9, 0.3, 1.2), (0, 0, 3.45), _p("#203a5a", 0.04), bevel=0.05, coll=C),
              _txt(C, "PoleSignT", "Pelican", 0.34, (0, -0.16, 3.65), mat=sign_m, font="Pacifico-Regular.ttf"),
              _txt(C, "PoleSignT2", "PALMS MOTEL", 0.16, (0, -0.16, 3.2),
                   mat=_glow("#7ff3ff", 1.2, "cy") if night else _f("#7ff3ff", 0.4)),
              geo.box("VacBox", (1.5, 0.25, 0.38), (0, 0, 2.55), _p("#fbf6ec", 0.03), coll=C),
              _txt(C, "VacT", "VACANCY", 0.2, (0, -0.14, 2.55), mat=_glow("#ff6f91", 1.2, "vac") if night else _f("#e2424f", 0.4))]
    for p_ in pparts:
        p_.parent = proot
    proot.rotation_euler = (0, 0, 0.6)
    if night:
        _pl(C, "SignGlow", (PSX + 0.6, PSY - 1.0, 3.3), energy=80, color=(1.0, 0.45, 0.7), radius=0.8)
        _pl(C, "RoofGlow", (-1.0, BY - 2.6, 7.6), energy=110, color=(1.0, 0.5, 0.7), radius=1.0)
    kit.sign_board("PoolRules", (-5.6, 7.2, 0.0), ["POOL HOURS", "9 AM - 9 PM", "NO LIFEGUARD"], w=1.1, h=0.8, bg="#fbf6ec",
                   fg="#1f6fa8", coll=C, posts=True, post_h=0.9, sizes=[0.12, 0.1, 0.09])
    # ---------------------------------------------------------------- deck dressing: loungers + towels, umbrellas, tables
    lcols = (("#5ec8c0", "#ffd05a", "#ff6f91"), ("#ff8fa3", "#fbf6ea", "#5ec8c0"), ("#ffd05a", "#ff6f91", "#fbf6ea"))
    for k, (x, y, yaw) in enumerate(((3.7, 0.45, 0.0), (5.1, 0.45, 0.1), (-3.0, 7.0, math.pi), (-0.4, 7.0, math.pi),
                                     (2.2, 7.0, math.pi), (5.8, 3.2, -math.pi / 2 - 0.1))):
        c = lcols[k % 3]
        props.lounger(f"Lounger{k}", (x, y, 0.0), yaw=yaw, coll=C, color=c[0])
        if k != 3:
            lounger_towel(C, f"LTowel{k}", (x, y, 0.0), yaw, c[1], c[2])
    for k, (x, y, col) in enumerate(((4.4, 0.9, "#ff6f91"), (-1.7, 7.4, "#5ec8c0"), (6.4, 4.6, "#ffd05a"))):
        kit.umbrella(f"Umb{k}", (x, y, 0.0), color=col, coll=C, tilt=0.0)
        geo.cyl(f"UmbBase{k}", 0.25, 0.12, (x, y, 0.0), _f("#e9e2d6", 0.6), segs=16, coll=C)
    for k, (x, y) in enumerate(((4.4, 0.35), (0.9, 7.1))):
        props.side_table(f"Table{k}", (x, y, 0.0), coll=C)
        ck = props.cocktail(f"Drink{k}", color=("#ff8a3d", "#ff5c8a")[k], coll=C)
        ck.location = (x + 0.08, y, 0.6)
        geo.cyl(f"Glass{k}", 0.035, 0.12, (x - 0.1, y + 0.05, 0.54), _f("#e9f6fb", 0.05, alpha=0.45), segs=14, coll=C)
        geo.box(f"Mag{k}", (0.2, 0.28, 0.01), (x - 0.05, y - 0.12, 0.545), _f("#ffd05a", 0.6), rot=(0, 0, 0.4), coll=C)
    for k, (x, y, yaw, col) in enumerate(((1.4, 0.2, 0.4, "#ff6f91"), (1.55, 0.25, 0.9, "#ff6f91"), (-2.6, 0.3, 2.0, "#5ec8c0"),
                                          (-2.45, 0.2, 2.6, "#5ec8c0"))):
        kit.flipflop(f"Flop{k}", (x, y, 0.005), yaw, col, C)
    kit.towel("DeckTowel", (-2.9, -0.9, 0.0), color="#ffd05a", stripe="#5ec8c0", yaw=0.3, coll=C)
    props.cc0("boombox", (-3.3, -0.2, 0.0), rot=(0, 0, 0.5), coll=C, scale=0.8)
    geo.sphere("DeckBall", 0.18, loc=(-3.1, -0.6, 0.18), mat=_f("#fbf6ea", 0.4), segs=20, rings=12, coll=C)
    # the towel cart: a steel frame with stacks of folded towels
    TX, TY = -5.2, 0.9
    for sx in (-1, 1):
        for sy in (-1, 1):
            geo.cyl(f"CartPost{sx}{sy}", 0.02, 1.05, (TX + sx * 0.5, TY + sy * 0.28, 0.08), chrome, segs=8, coll=C)
            geo.cyl(f"CartWheel{sx}{sy}", 0.06, 0.04, (TX + sx * 0.5, TY + sy * 0.28, 0.06), _f("#2b2a30", 0.6),
                    rot=(math.pi / 2, 0, 0), origin="center", segs=12, coll=C)
    for r, z in enumerate((0.2, 0.62, 1.1)):
        geo.box(f"CartShelf{r}", (1.05, 0.6, 0.025), (TX, TY, z), chrome, coll=C)
    tcols = ("#fbf6ea", "#5ec8c0", "#ff8fa3", "#fbf6ea", "#ffd05a")
    for r, z in enumerate((0.215, 0.635)):
        for c in range(3):
            for h in range(4 - r):
                col = tcols[(c + h + r) % 5]
                geo.box(f"CartTowel{r}{c}{h}", (0.3, 0.45, 0.07), (TX - 0.33 + c * 0.33, TY, z + 0.04 + h * 0.072),
                        mats.pbr(f"MP_Towel_{col}", "terry_cloth", tint=col, tint_amt=0.8, scale=0.5), bevel=0.02, coll=C)
    kit.sign_board("CartSign", (TX, TY - 0.31, 0.85), ["TOWELS"], w=0.6, h=0.16, bg="#5ec8c0", fg="#fbf6ea", coll=C, posts=False,
                   sizes=[0.09])
    geo.box("CartBin", (0.45, 0.45, 0.4), (TX + 0.85, TY, 0.2), _f("#2f7fd0", 0.5), bevel=0.02, coll=C)
    for k in range(3):
        geo.box(f"UsedTowel{k}", (0.4, 0.3, 0.06), (TX + 0.85 + 0.05 * k, TY, 0.42 + 0.05 * k),
                mats.pbr("MP_Towel_#fbf6ea", "terry_cloth", tint="#fbf6ea", tint_amt=0.8, scale=0.5), rot=(0.3 * k, 0.2, k), coll=C)
    # ---------------------------------------------------------------- greenery, fence, the street beyond
    for k, (x, y, h, s) in enumerate(((-6.3, 8.2, 7.2, 3), (6.8, 8.0, 7.8, 5), (-9.5, 1.5, 6.5, 7), (9.6, -1.0, 7.0, 9),
                                      (-11.5, 7.5, 8.2, 11))):
        kit.palm(f"Palm{k}", (x, y, 0.0), h=h, lean=(rnd.uniform(-0.5, 0.5), rnd.uniform(-0.4, 0.2)), seed=s, coll=C)
        geo.cyl(f"PalmBed{k}", 0.75, 0.3, (x, y, 0.0), _p("#fbf3e6", 0.04), segs=24, coll=C)
        geo.cyl(f"PalmSoil{k}", 0.68, 0.31, (x, y, 0.0), _p("#6b4a2a", 0.15), segs=24, coll=C)
    # the near deck (the wide's foreground): a cooler, a pool noodle, a snack tray, a wet-floor cone, sandals, a hat
    geo.box("Cooler", (0.55, 0.38, 0.4), (0.5, -0.5, 0.2), _f("#e2424f", 0.4), bevel=0.04, coll=C)
    geo.box("CoolerLid", (0.57, 0.4, 0.07), (0.5, -0.5, 0.43), _f("#fbf6ea", 0.4), bevel=0.02, coll=C)
    geo.box("CoolerHandle", (0.3, 0.04, 0.04), (0.5, -0.5, 0.5), _f("#fbf6ea", 0.4), coll=C)
    for k in range(3):
        geo.cyl(f"Can{k}", 0.033, 0.12, (0.2 + 0.08 * k, -0.85 + 0.05 * (k % 2), 0.0), _f(("#5ec8c0", "#ffd05a", "#ff8fa3")[k], 0.3, 0.4),
                segs=12, coll=C)
    geo.tube("Noodle2", [(1.6, -1.0, 0.06), (2.0, -0.6, 0.06), (2.1, -0.15, 0.06)], 0.06, _f("#ff6f91", 0.5), C)
    geo.cyl("WetCone", 0.16, 0.55, (-3.7, 1.3, 0.0), _f("#ffd05a", 0.5), r2=0.03, segs=4, coll=C)
    geo.box("Tray", (0.36, 0.26, 0.02), (1.25, -0.2, 0.01), _f("#5ec8c0", 0.4), coll=C)
    for k in range(4):
        geo.sphere(f"Snack{k}", 0.035, loc=(1.15 + 0.07 * k, -0.2 + 0.04 * (k % 2), 0.04), mat=_f("#ffb07a", 0.6), segs=10, rings=6,
                   coll=C)
    geo.cyl("SunHat", 0.24, 0.02, (3.8, -0.4, 0.0), _f("#f3dfa8", 0.8), segs=24, coll=C)
    geo.sphere("SunHatTop", 0.11, loc=(3.8, -0.4, 0.02), mat=_f("#f3dfa8", 0.8), scale=(1, 1, 0.7), segs=16, rings=8, coll=C)
    geo.cyl("SunHatBand", 0.112, 0.03, (3.8, -0.4, 0.03), _f("#ff6f91", 0.6), segs=16, coll=C)
    # a sideways lounger right in front of the wide, with a beach bag, a paperback and sunscreen
    props.cc0("potted_plant_01", (2.5, 0.25, 0.0), rot=(0, 0, 0.8), coll=C, scale=1.1)
    props.lounger("LoungerNear", (1.0, 0.15, 0.0), yaw=-math.pi / 2 + 0.15, coll=C, color="#ff8fa3")
    lounger_towel(C, "LTowelNear", (1.0, 0.15, 0.0), -math.pi / 2 + 0.15, "#fbf6ea", "#ff6f91")
    geo.box("BeachBag", (0.4, 0.18, 0.32), (0.75, -0.55, 0.16), mats.pbr("MP_Bag", "rough_linen", tint="#ffd05a", tint_amt=0.7, scale=0.4),
            bevel=0.04, rot=(0, 0, 0.3), coll=C)
    geo.tube("BagStrap", [(0.6, -0.6, 0.3), (0.75, -0.55, 0.5), (0.9, -0.5, 0.3)], 0.012, _f("#ff6f91", 0.5), C)
    geo.box("Paperback", (0.13, 0.19, 0.025), (1.2, 0.05, 0.44), _f("#5ec8c0", 0.6), rot=(0, 0, 0.6), coll=C)
    geo.cyl("Sunscreen", 0.03, 0.15, (1.45, -0.55, 0.0), _f("#ff9b6a", 0.3), segs=12, coll=C)
    for k, (x, y, sx) in enumerate(((-8.0, 8.6, 2.5), (5.5, 8.7, 1.6), (-12.0, 3.0, 2.0))):
        kit.hedge(f"Hedge{k}", (x, y, 0.0), (sx, 0.8, 0.9), coll=C, seed=k + 2)
    for k, (x, y) in enumerate(((-4.8, -1.2), (5.6, -0.8))):
        props.cc0("potted_plant_01", (x, y, 0.0), coll=C)
    fence = _f("#fbf6ea", 0.5)
    for side, x in (("W", -9.0), ("E", 9.0)):
        geo.box(f"FenceTop{side}", (0.05, 9.0, 0.05), (x, 1.5, 1.2), fence, coll=C)
        geo.box(f"FenceBot{side}", (0.05, 9.0, 0.05), (x, 1.5, 0.15), fence, coll=C)
        for k in range(46):
            geo.box(f"Picket{side}{k}", (0.04, 0.04, 1.1), (x, -3.0 + k * 0.2, 0.62), fence, coll=C)
    kit.skyline("MPFar", -60, 60, 40, coll=C, seed=19, hmin=10, hmax=26)
    # ---------------------------------------------------------------- lights
    if night:
        _area(C, "PoolGlow", ((PX0 + PX1) / 2, (PY0 + PY1) / 2, -0.1), (7.5, 3.6), 260, (0.4, 0.9, 1.0))
        for k, x in enumerate((-2.5, 2.5)):
            geo.box(f"PoolLamp{k}", (0.3, 0.02, 0.2), (x, PY0 + 0.01, -0.6), _glow("#bff6ff", 6.0, "pl"), coll=C)
        _pl(C, "KeyDeck", (0.5, -2.5, 2.5), energy=90, color=(1.0, 0.78, 0.55), radius=0.4)
        _pl(C, "VendGlow", (8.2, BY - 1.6, 1.2), energy=60, color=(1.0, 0.9, 0.8), radius=0.4)
    setkit.string_lights("CourtLights", (-7.4, 6.4, 4.6), (6.8, BY - 1.8, WZ + 1.3), n=18, sag=0.6, time=time, coll=C)
    return {}
