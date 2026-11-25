# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Mr Miro
"""The highway over the water: a 4-lane causeway on pylons, turquoise shallows, sandbars with palms, boats, a hazy
pastel skyline at the far end. Road deck top at z = DECK; the road runs along X."""
import math
import random

from mathutils import Vector

import geo
import kit
import mats

DECK = 6.0


def build(sc):
    C = geo.collection("Set")
    kit.sea("Water", -1500, 1500, -1500, 1500, z=0.0, coll=C, shallow="#4fe0d0", deep="#1690c4")
    concrete = mats.pbr("BridgeConc", "concrete_floor_01", tint="#ece3d3", tint_amt=0.45, scale=3.0)
    # deck
    geo.box("Deck", (900, 17, 0.9), (0, 0, DECK - 0.45), concrete, coll=C)
    asph = mats.pbr("BridgeRoad", "asphalt_02", tint="#7a7a82", tint_amt=0.2, scale=5.0)
    geo.box("DeckRoad", (900, 15.6, 0.04), (0, 0, DECK + 0.02), asph, coll=C)
    paint = mats.flat("RoadPaint", "#f4eedb", rough=0.7)
    yel = mats.flat("RoadYellow", "#f2c230", rough=0.7)
    for s in (-0.12, 0.12):
        geo.box(f"Yel{s}", (900, 0.12, 0.01), (0, s, DECK + 0.045), yel, coll=C)
    for x in range(-450, 450, 10):
        for y in (-3.9, 3.9):
            geo.box(f"Dash{x}_{y}", (3.0, 0.14, 0.01), (x, y, DECK + 0.045), paint, coll=C)
    for y in (-7.2, 7.2):
        geo.box(f"Edge{y}", (900, 0.14, 0.01), (0, y, DECK + 0.045), paint, coll=C)
        # jersey barrier + rail
        geo.box(f"Barrier{y}", (900, 0.45, 0.85), (0, y + math.copysign(0.45, y), DECK + 0.42), concrete, bevel=0.06, coll=C)
        geo.box(f"Rail{y}", (900, 0.08, 0.1), (0, y + math.copysign(0.45, y), DECK + 1.05),
                mats.flat("RailSteel", "#c9ccd3", rough=0.3, metal=0.8), coll=C)
    # pylons
    for x in range(-440, 440, 22):
        for y in (-5.0, 5.0):
            geo.cyl(f"Pylon{x}_{y}", 0.8, DECK - 0.9, (x, y, -0.5), concrete, segs=16, coll=C)
        geo.box(f"Cap{x}", (2.0, 15.0, 0.6), (x, 0, DECK - 1.2), concrete, coll=C)
    # lamp posts on the median side of the barriers
    for x in range(-400, 400, 32):
        kit.lamp_post(f"LampN{x}", (x, 7.4, DECK), coll=C, yaw=-math.pi / 2, h=6.5, arm=1.6)
        kit.lamp_post(f"LampS{x + 16}", (x + 16, -7.4, DECK), coll=C, yaw=math.pi / 2, h=6.5, arm=1.6)
    # sandbars and islands with palms
    rnd = random.Random(7)
    sandm = mats.painted("Sandbar", "#f3e6c4", var=0.06, bump=0.2, base2="#fff4da")
    islands = ((-30, -45, 9), (25, -70, 14), (-80, 55, 12), (60, 40, 8), (140, -90, 20), (-150, -120, 22), (90, 120, 18),
               (-60, -30, 7), (-120, 38, 10), (-200, -60, 16), (-260, 70, 18), (-45, 30, 6))
    for i, (x, y, r) in enumerate(islands):
        geo.sphere(f"Isle{i}", r, loc=(x, y, -r * 0.9), mat=sandm, coll=C, scale=(1.4, 1.0, 1.0), segs=32, rings=16)
        geo.sphere(f"IsleGreen{i}", r * 0.6, loc=(x, y, -r * 0.6 + 0.1), mat=mats.painted("Hedge", "#3e7f35"), coll=C,
                   scale=(1.3, 1.0, 0.9), segs=24, rings=12)
        for k in range(max(2, int(r / 4))):
            a = rnd.uniform(0, 6.28)
            rr = rnd.uniform(0, r * 0.5)
            kit.palm(f"IsPalm{i}_{k}", (x + rr * math.cos(a), y + rr * math.sin(a), 0.4), h=rnd.uniform(6, 9),
                     lean=(rnd.uniform(-1, 1), rnd.uniform(-1, 1)), seed=i * 10 + k, coll=C, fronds=9)
    # shallow-water colour patches (lighter turquoise over sand)
    for i in range(14):
        x, y = rnd.uniform(-200, 200), rnd.choice([-1, 1]) * rnd.uniform(15, 120)
        geo.sphere(f"Shoal{i}", rnd.uniform(8, 20), loc=(x, y, -0.6), mat=mats.flat("Shoal", "#7ff0dc", rough=0.15),
                   coll=C, scale=(2.0, 1.0, 0.04), segs=24, rings=8)
    # boats
    for i, (x, y, yaw) in enumerate(((-40, -28, 0.3), (35, 32, -0.8), (-90, 70, 1.2), (110, -40, 0.1))):
        b = geo.box(f"Boat{i}", (6, 2.2, 1.0), (x, y, 0.45), mats.flat("BoatWhite", "#fbfbf6", rough=0.3), bevel=0.35,
                    rot=(0, 0, yaw), coll=C)
        geo.box(f"BoatTop{i}", (2.2, 1.6, 0.7), (x, y, 1.2), mats.flat("BoatGlass", "#2c4e63", rough=0.1), rot=(0, 0, yaw),
                coll=C)
        geo.box(f"Wake{i}", (12, 1.6, 0.02), (x - 9 * math.cos(yaw), y - 9 * math.sin(yaw), 0.03),
                mats.flat("Foam", "#ffffff", rough=0.5), rot=(0, 0, yaw), coll=C)
    # far skyline at the end of the causeway (+X), hazy
    kit.skyline("City", 420, 620, -60, coll=C, seed=12, hmin=18, hmax=70)
    kit.skyline("City2", 430, 640, 60, coll=C, seed=13, hmin=14, hmax=55)
    # the far shore at the -X end: a hazy pastel skyline seen when looking back along the causeway
    import bpy
    from mathutils import Matrix
    for nm in ("CityW", "CityW2"):
        pass
    _x0 = len(C.objects)
    kit.skyline("CityW", -140, 140, 0, coll=C, seed=31, hmin=16, hmax=75)
    for ob in list(C.objects)[_x0:]:
        # rotate the strip to face +X and push it to x = -520
        ob.matrix_world = Matrix.Translation((-520, 0, 0)) @ Matrix.Rotation(-math.pi / 2, 4, "Z") @ ob.matrix_world
    ads = [((-42, -12.5), ["SUNFIZZO", "taste the coast"], "#ffd05a", "#e2424f"),
           ((-110, 12.5), ["PALMERITO", "gold rum"], "#5ec8c0", "#fff6ea"),
           ((46, -12.5), ["SEA SPRAY", "motel · pool · ice"], "#ff6f91", "#fff6ea"),
           ((150, 12.5), ["KEYLIMO", "agave"], "#c8f07a", "#2a4a2a"),
           ((-200, -12.5), ["FLAMINGRO", "pink gin"], "#ffb3cd", "#5a1834")]
    for i, ((bx, by), lines, bg, fg) in enumerate(ads):
        face = 1 if by < 0 else -1
        kit.sign_board(f"Billboard{i}", (bx, by, DECK + 4.5), lines, w=7.5, h=3.2, bg=bg, fg=fg, coll=C, posts=True,
                       sizes=[1.1, 0.5], face=face, post_h=4.5)
    gm = mats.flat("GantryGrey", "#9aa0a8", rough=0.4, metal=0.6)
    gx = -70
    for y in (-8.2, 8.2):
        geo.cyl(f"GantryPost{y}", 0.18, 7.2, (gx, y, DECK), gm, segs=12, coll=C)
    geo.box("GantryBeam", (0.5, 16.8, 0.5), (gx, 0, DECK + 6.9), gm, coll=C)
    for k, (yy, txt) in enumerate(((-3.8, ["DOWNTOWN", "EXIT 12 ->"]), (3.8, ["SEA SPRAY BEACH", "2 MI"]))):
        kit.sign_board(f"Exit{k}", (gx + 0.3, yy, DECK + 5.4), txt, w=5.6, h=1.9, bg="#1f7a4e", fg="#fbfaf2", coll=C,
                       posts=False, sizes=[0.55, 0.45], face=1)
    kit.skyline("NorthShore", -300, 300, 170, coll=C, seed=21, hmin=8, hmax=26)
    for i in range(16):
        kit.palm(f"ShorePalm{i}", (-280 + i * 37, 158, 0), h=10, lean=(0.4, 0.2), seed=90 + i, coll=C)
    geo.box("ShoreSand", (700, 14, 0.6), (0, 158, 0.0), mats.painted("Sandbar", "#f3e6c4", var=0.06), coll=C)
    for i, p in enumerate(((10, -8, 16), (24, 6, 19), (-6, 10, 14))):
        kit.gull(f"Gull{i}", p, span=1.0, flap=0.25 + 0.1 * i, yaw=1.2 + 0.4 * i, coll=C)
    return C


def traffic(C):
    cars = []
    for i, (x, y, yaw, col, kind) in enumerate(((-26, -1.9, 0.0, "#79d1c3", "sedan"), (-48, -5.6, 0.0, "#f3dc7a", "wagon"),
                                                (34, 5.6, math.pi, "#c8b6f0", "sedan"), (70, 1.9, math.pi, "#ff9b6a", "sedan"),
                                                (-80, -1.9, 0.0, "#fbf6ec", "sedan"))):
        cars.append(kit.car(f"Traffic{i}", (x, y, DECK + 0.02), yaw, col, kind, C, plate=f"SUN {300 + i * 37}"))
    return cars
