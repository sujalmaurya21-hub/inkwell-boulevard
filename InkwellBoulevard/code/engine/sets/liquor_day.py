# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Mr Miro
"""The corner liquor store by day (exterior): sunny street, pastel deco blocks, sidewalk life. Made-up names only.
Facade of the store at y=0 facing -Y; sidewalk y in [-4, 0]; road y in [-12, -4]."""
import math
import random

import bpy
from mathutils import Matrix, Vector

import char
import core
import geo
import kit
import mats
import props


def interior(C):
    """The shop behind the glass: floor, ceiling lights, back shelves full of bottles, lit coolers, counter."""
    floor = mats.painted("ShopFloor", "#e9e1d2", var=0.06, detail_scale=30, bump=0.05)
    geo.box("ShopFloorB", (11.4, 2.9, 0.05), (0, 1.5, 0.02), floor, coll=C)
    geo.box("ShopCeil", (11.4, 2.9, 0.08), (0, 1.5, 3.0), mats.painted("ShopCeilM", "#f3efe6", var=0.03), coll=C)
    geo.box("ShopBack", (11.4, 0.1, 3.0), (0, 2.95, 1.5), mats.painted("ShopWallM", "#f0dcc8", var=0.05), coll=C)
    for i, x in enumerate((-4, -1, 2, 5)):
        geo.box(f"ShopTube{i}", (1.4, 0.12, 0.04), (x, 1.5, 2.95), mats.flat("Tube", "#ffffff", emission="#fff6e6", estr=6.0),
                coll=C)
    shelf_m = mats.painted("ShelfWood", "#8a5a3c", var=0.1)
    cols = ["#7a2f2a", "#2f6b3f", "#c9a24a", "#e9e2d0", "#3b4f8f", "#a8372f", "#d98c2f", "#5b2a4a"]
    rnd = random.Random(5)
    for sx0 in (-5.4, -1.0):
        for row in range(5):
            z = 0.35 + row * 0.48
            geo.box(f"Shelf{sx0}_{row}", (3.6, 0.45, 0.04), (sx0 + 1.8, 2.65, z), shelf_m, coll=C)
            for b in range(17):
                col = cols[rnd.randint(0, len(cols) - 1)]
                bm = mats.flat(f"Bottle_{col}", col, rough=0.15, spec=0.7)
                xx = sx0 + 0.12 + b * 0.21
                hh = rnd.uniform(0.24, 0.36)
                geo.cyl(f"Btl{sx0}_{row}_{b}", 0.05, hh * 0.68, (xx, 2.62, z + 0.02), bm, segs=10, coll=C)
                geo.cyl(f"Btn{sx0}_{row}_{b}", 0.02, hh * 0.32, (xx, 2.62, z + 0.02 + hh * 0.68), bm, segs=8, coll=C)
    # coolers with lit doors on the right
    for i in range(3):
        x = 3.0 + i * 0.95
        geo.box(f"Cooler{i}", (0.9, 0.6, 2.3), (x, 2.55, 1.15), mats.flat("CoolerBody", "#dfe6ea", rough=0.4), coll=C)
        geo.box(f"CoolerLit{i}", (0.78, 0.05, 2.0), (x, 2.24, 1.2), mats.flat("CoolerLight", "#e8fbff", emission="#dff6ff",
                                                                                estr=1.5), coll=C)
        for r in range(5):
            for c in range(4):
                col = ("#e94f5c", "#ffd05a", "#4fb7e9", "#7ad07a")[(r + c + i) % 4]
                geo.cyl(f"Can{i}_{r}_{c}", 0.05, 0.16, (x - 0.27 + c * 0.18, 2.18, 0.35 + r * 0.38),
                        mats.flat(f"Can_{col}", col, rough=0.3, metal=0.3), segs=10, coll=C)
    # counter with a register and a snack rack
    geo.box("Counter", (2.2, 0.8, 1.05), (-3.6, 1.2, 0.53), mats.painted("CounterM", "#5cc3b4", var=0.05), bevel=0.02, coll=C)
    geo.box("CounterTop", (2.3, 0.9, 0.06), (-3.6, 1.2, 1.08), mats.flat("CounterTopM", "#f6f1e6", rough=0.3), coll=C)
    geo.box("Register", (0.45, 0.4, 0.3), (-3.2, 1.2, 1.26), mats.flat("RegisterM", "#3a3946", rough=0.4), bevel=0.03, coll=C)
    for k in range(4):
        col = ("#ff9b6a", "#ffd05a", "#ff6f91", "#7fd3ff")[k]
        geo.box(f"Snack{k}", (0.16, 0.06, 0.22), (-4.4 + k * 0.2, 0.9, 1.25), mats.flat(f"Snack_{col}", col, rough=0.6),
                coll=C)
    kit_light = bpy.data.lights.new("ShopFill", "AREA")
    kit_light.energy = 220
    kit_light.size = 9
    kit_light.size_y = 2
    kit_light.color = (1.0, 0.93, 0.82)
    ob = bpy.data.objects.new("ShopFill", kit_light)
    ob.location = (0, 1.5, 2.85)
    C.objects.link(ob)


def storefront(C):
    # store block (2 floors) x in [-6, 6]
    info = kit.deco_building("Store", (-6, 0, 0), (12, 10, 7.6), wall="#f7c6b4", trim="#fdf8ee", accent="#5cc3b4",
                             floors=2, coll=C, seed=3, corner_round=True,
                             openings=[(0.6, 4.4), (4.8, 8.2), (8.6, 10.9)], open_h=3.05)
    interior(C)
    gm = mats.flat("ShopGlass", "#25455a", rough=0.06, spec=0.8)
    fr = mats.flat("ShopFrame", "#2f6f6a", rough=0.4, metal=0.3)
    kick = mats.painted("Kick", "#5cc3b4", var=0.05)
    # ground floor shop windows + door
    for i, (x0, x1) in enumerate(((-5.4, -1.6), (2.6, 4.9))):
        w = x1 - x0
        geo.box(f"SW{i}_kick", (w + 0.2, 0.2, 0.6), ((x0 + x1) / 2, -0.1, 0.3), kick, coll=C)
        geo.box(f"SW{i}_g", (w, 0.06, 2.3), ((x0 + x1) / 2, -0.05, 1.8), gm, coll=C)
        for k in range(int(w / 1.3) + 2):
            xx = x0 + k * w / max(1, int(w / 1.3) + 1)
            geo.box(f"SW{i}_mul{k}", (0.07, 0.12, 2.4), (xx, -0.08, 1.8), fr, coll=C)
        geo.box(f"SW{i}_top", (w + 0.1, 0.14, 0.08), ((x0 + x1) / 2, -0.09, 2.98), fr, coll=C)
    # door (open, glass) + frame
    geo.box("Door_frame_l", (0.1, 0.15, 2.5), (-1.2, -0.08, 1.25), fr, coll=C)
    geo.box("Door_frame_r", (0.1, 0.15, 2.5), (2.2, -0.08, 1.25), fr, coll=C)
    geo.box("Door_frame_t", (3.5, 0.15, 0.12), (0.5, -0.08, 2.5), fr, coll=C)
    # interior glimpse: shelves with bottles behind the door
    shelf_m = mats.painted("ShelfWood", "#8a5a3c", var=0.1)
    cols = ["#7a2f2a", "#2f6b3f", "#c9a24a", "#e9e2d0", "#3b4f8f", "#a8372f", "#d98c2f"]
    rnd = random.Random(5)
    for row in range(4):
        z = 0.5 + row * 0.5
        geo.box(f"Shelf{row}", (3.0, 0.4, 0.04), (0.5, 0.6, z), shelf_m, coll=C)
        for b in range(14):
            col = cols[rnd.randint(0, len(cols) - 1)]
            bm = mats.flat(f"Bottle_{col}", col, rough=0.15, spec=0.7)
            x = -0.85 + b * 0.2
            hh = rnd.uniform(0.25, 0.36)
            geo.cyl(f"Btl{row}_{b}", 0.045, hh * 0.7, (x, 0.55, z + 0.02), bm, segs=10, coll=C)
            geo.cyl(f"Btn{row}_{b}", 0.018, hh * 0.3, (x, 0.55, z + 0.02 + hh * 0.7), bm, segs=8, coll=C)
    # the open door: a frame swung outward (no glass panel, so the interior reads)
    for k, (dx, dz, sx, sz) in enumerate(((0, 1.15, 0.06, 2.3), (0, 0.04, 1.2, 0.08), (0, 2.27, 1.2, 0.08))):
        geo.box(f"DoorLeaf{k}", (sx, 0.06, sz), (-1.15 + 0.6 * math.cos(-1.1) + dx, -0.6 * math.sin(1.1) - 0.1, dz), fr,
                rot=(0, 0, -1.1), coll=C)
    # cooler glow strip inside
    geo.box("CoolerGlow", (0.9, 0.05, 2.0), (1.7, 0.9, 1.2), mats.flat("CoolerLight", "#e8fbff", emission="#dff6ff", estr=2.0),
            coll=C)
    # striped awning over the windows
    for i, (x0, x1) in enumerate(((-5.6, -1.4), (2.4, 5.1))):
        w = x1 - x0
        n = int(w / 0.35)
        for k in range(n):
            col = "#fbf6ec" if k % 2 else "#ef6f8e"
            geo.box(f"Awn{i}_{k}", (w / n, 1.2, 0.04), (x0 + (k + 0.5) * w / n, -0.55, 3.25),
                    mats.flat(f"Awn_{col}", col, rough=0.7), rot=(-0.42, 0, 0), coll=C)
        geo.box(f"AwnV{i}", (w, 0.03, 0.22), ((x0 + x1) / 2, -1.1, 2.93), mats.flat("Awn_#ef6f8e", "#ef6f8e"), coll=C)
    # the main sign: 3D letters on a mint board
    geo.box("SignBoard", (8.6, 0.25, 1.5), (0.0, -0.15, 4.3), mats.painted("SignMint", "#5cc3b4", var=0.04), bevel=0.05,
            coll=C)
    geo.text("SignMain", "LUCKY PELICAN", size=0.86, loc=(0.0, -0.31, 4.45), mat=mats.flat("SignPink", "#ff6f91", rough=0.4),
             font=kit.font("Bungee-Regular.ttf"), extrude=0.06, coll=C)
    geo.text("SignSub", "LIQUOR  ·  DELI  ·  ICE", size=0.3, loc=(0.0, -0.31, 3.8), mat=mats.flat("SignCream", "#fff8ea"),
             font=kit.font("Bungee-Regular.ttf"), extrude=0.02, coll=C)
    # neon script in the window (unlit-ish by day)
    geo.text("NeonOpen", "open", size=0.55, loc=(-3.5, -0.12, 2.35), mat=mats.flat("NeonDay", "#ff7aa8", emission="#ff5c96",
                                                                                 estr=1.2), font=kit.font("Pacifico-Regular.ttf"),
             extrude=0.02, coll=C)
    # posters in the windows (made-up words)
    posters = [("COLD", "ONES"), ("ICE", "COLD"), ("2 FOR", "5"), ("SNACKS", "")]
    for i, (a, b) in enumerate(posters):
        x = (-5.0, -2.3, 3.2, 4.4)[i]
        col = ("#ffd05a", "#7fd3ff", "#ff9b6a", "#c8f07a")[i]
        geo.box(f"Poster{i}", (0.75, 0.02, 0.95), (x, -0.1, 1.35), mats.flat(f"Poster_{col}", col, rough=0.8), coll=C)
        geo.text(f"PosterA{i}", a, size=0.17, loc=(x, -0.115, 1.5), mat=mats.flat("PosterInk", "#24172a"),
                 font=kit.font("Bungee-Regular.ttf"), coll=C)
        if b:
            geo.text(f"PosterB{i}", b, size=0.2, loc=(x, -0.115, 1.22), mat=mats.flat("PosterInk", "#24172a"),
                     font=kit.font("Bungee-Regular.ttf"), coll=C)
    return info


def build(sc, with_cast=True):
    C = geo.collection("Set")
    storefront(C)
    # neighbours
    kit.deco_building("Hotel", (6.3, 1.5, 0), (13, 12, 17.5), wall="#bfe8dc", trim="#fffaf0", accent="#f28aa5", floors=5,
                      coll=C, seed=7, corner_round=False, fin_text="BREEZELLA")
    kit.deco_building("Pawn", (-16.5, 0.4, 0), (10.3, 10, 6.2), wall="#f5e1a8", trim="#fdf8ee", accent="#e2675c", floors=2,
                      coll=C, seed=9, corner_round=False)
    geo.box("PawnSign", (5.2, 0.2, 0.8), (-11.3, -0.2, 3.55), mats.painted("PawnSignB", "#e2675c", var=0.04), coll=C)
    geo.text("PawnSignT", "TIDEWATER PAWN", size=0.4, loc=(-11.3, -0.32, 3.55), mat=mats.flat("SignCream", "#fff8ea"),
             font=kit.font("Bungee-Regular.ttf"), extrude=0.03, coll=C)
    kit.skyline("Far", -60, 70, 60, coll=C, seed=4)
    # ground: sidewalk, road, far sidewalk, fill
    kit.sidewalk("Walk", -40, 40, -4, 0.3, coll=C)
    kit.road("Road", -60, 60, -12.5, -4, coll=C, lanes=2)
    kit.sidewalk("Walk2", -60, 60, -16.5, -12.5, coll=C)
    # grass verges along the curb (real 3D blades in tufts) on both sidewalks
    soil = mats.flat("VergeSoil", "#5a4632", rough=0.95)
    for i, (gx0, gx1) in enumerate(((-30, -17), (-11.5, -6.5), (4.5, 11.5), (16, 30))):
        geo.box(f"VergeSoil{i}", (gx1 - gx0, 0.55, 0.02), ((gx0 + gx1) / 2, -3.68, 0.155), soil, coll=C)
        kit.grass_patch(f"Verge{i}", gx0, gx1, -3.93, -3.43, z=0.16, n=int((gx1 - gx0) * 260), h=0.14, seed=11 + i, coll=C)
    for i, (gx0, gx1) in enumerate(((-40, -22), (-14, 2), (8, 26))):
        geo.box(f"VergeSoilB{i}", (gx1 - gx0, 0.6, 0.02), ((gx0 + gx1) / 2, -12.9, 0.155), soil, coll=C)
        kit.grass_patch(f"VergeB{i}", gx0, gx1, -13.18, -12.62, z=0.16, n=int((gx1 - gx0) * 200), h=0.16, seed=31 + i, coll=C)
    geo.plane("Fill", 300, 300, loc=(0, 0, -0.06), mat=mats.painted("FillGround", "#cfc7b6", var=0.05), coll=C)
    # far side of the street: low pastel buildings facing +Y (seen at the edges of wide shots)
    kit.palm("PalmA", (-7.3, -3.2, 0.15), h=7.2, lean=(-0.8, 0.3), seed=2, coll=C)
    kit.palm("PalmB", (8.0, -3.3, 0.15), h=8.4, lean=(0.9, -0.2), seed=5, coll=C)
    kit.palm("PalmC", (-24, -3.2, 0.15), h=6.8, lean=(0.4, 0.2), seed=8, coll=C)
    kit.palm("PalmD", (22, -3.2, 0.15), h=7.6, lean=(-0.5, 0.1), seed=11, coll=C)
    for nm, x in (("PlanterA", -7.3), ("PlanterB", 8.0)):
        geo.box(nm, (1.2, 1.2, 0.4), (x, -3.2, 0.35), mats.painted("Planter", "#f7f1e4", var=0.04), coll=C)
    kit.lamp_post("LampA", (-10.5, -3.6, 0.15), coll=C, yaw=-math.pi / 2)
    kit.lamp_post("LampB", (13.0, -3.6, 0.15), coll=C, yaw=-math.pi / 2)
    if props.cc0("fire_hydrant", (-8.2, -3.55, 0.15), coll=C) is None:
        kit.hydrant("Hydrant", (-8.2, -3.55, 0.15), coll=C)
    props.cc0("power_box_01", (-9.6, -0.4, 0.15), rot=(0, 0, math.pi), coll=C)
    props.cc0("planter_box_02", (4.6, -0.55, 0.15), coll=C)
    # sidewalk litter: leaves, a bottle cap, gum spots
    rl = random.Random(21)
    for i in range(40):
        x, y = rl.uniform(-6, 6), rl.uniform(-3.8, -0.4)
        col = ("#6b7f35", "#8f6f34", "#7a5634")[i % 3]
        geo.box(f"Leaf{i}", (0.045, 0.025, 0.004), (x, y, 0.152), mats.flat(f"Leaf_{col}", col, rough=0.8),
                rot=(0, 0, rl.uniform(0, 3.14)), coll=C)
    for i in range(14):
        x, y = rl.uniform(-6, 6), rl.uniform(-3.8, -0.4)
        geo.cyl(f"Gum{i}", rl.uniform(0.02, 0.04), 0.003, (x, y, 0.15), mats.flat("Gum", "#9b948a", rough=0.9), segs=8,
                coll=C)
    kit.trash_can("Bin", (-8.8, -3.3, 0.15), coll=C)
    kit.newsbox("NewsA", (5.6, -0.6, 0.15), coll=C, color="#2f7fd0", word="DAILY TIDE")
    kit.newsbox("NewsB", (6.25, -0.6, 0.15), coll=C, color="#e2424f", word="SUN WEEKLY")
    kit.ice_chest("Ice", (-4.8, -0.6, 0.15), coll=C)
    import props as _pr
    if _pr.cc0("painted_wooden_bench", (-13.0, -1.2, 0.15), coll=C) is None:
        kit.bench("Bench", (-13.0, -1.2, 0.15), coll=C)
    for nm, loc, a in (("potted_plant_01", (-1.8, -0.55, 0.15), 0.0), ("potted_plant_02", (2.75, -0.55, 0.15), 1.0),
                       ("planter_box_01", (-5.6, -0.5, 0.15), 0.0), ("metal_trash_can", (-7.9, -0.55, 0.15), 0.3),
                       ("trashbag", (-8.4, -0.5, 0.15), 1.2), ("utility_box_01", (6.9, -0.4, 0.15), 3.14)):
        if props.cc0(nm, loc, rot=(0, 0, a), coll=C) is None and nm.startswith("potted"):
            kit.flower_pot(nm, loc, coll=C)
    kit.utility_pole("PoleA", (-19, -3.7, 0.15), coll=C)
    kit.utility_pole("PoleB", (17, -3.7, 0.15), coll=C)
    kit.wire("WireA", (-19, -3.7, 8.6), (17, -3.7, 8.6), sag=1.2, coll=C)
    kit.wire("WireB", (-19, -3.0, 8.9), (17, -3.0, 8.9), sag=1.0, coll=C)
    # cars: parked at the curb + traffic
    kit.car("CarTeal", (-10.8, -5.1, 0), 0.0, "#79d1c3", "sedan", C, plate="SUN 845")
    kit.car("CarPink", (6.4, -5.15, 0), math.pi, "#f59ab4", "convertible", C, plate="KEY 210")
    kit.car("CarLemon", (-14, -9.8, 0), math.pi, "#f3dc7a", "wagon", C, plate="BAY 377")
    kit.car("CarLilac", (19, -7.0, 0), 0.0, "#c8b6f0", "sedan", C, plate="PALM 11")
    # gulls
    for i, (p, s) in enumerate((((-3, 12, 13), 1.0), ((4, 20, 16), 0.9), ((9, 30, 19), 0.8))):
        kit.gull(f"Gull{i}", p, span=0.9 * s, flap=0.25 + 0.15 * i, yaw=0.4 * i, coll=C)
    # people in the background (our extras; shots that animate their own walkers pass with_cast=False)
    extras = []
    if not with_cast:
        return C
    for i, (k, loc, yaw) in enumerate((("extra1", (-9.5, -1.6, 0.15), 1.2), ("extra2", (-12.6, -1.15, 0.6), 0.1),
                                       ("extra3", (10.5, -2.0, 0.15), -1.4))):
        f = char.Figure(f"bg{i}", char.CAST[k])
        extras.append((f, loc, yaw))
    for i, (f, loc, yaw) in enumerate(extras):
        if i == 1:
            f.pose(loc=loc[:2] + (0.0,), yaw=yaw, sit=0.62, hands={"L": "rest", "R": "rest"})
        else:
            f.pose(loc=loc, yaw=yaw, walk=0.25 + 0.3 * i, hands={})
        f.set_face(eyes="open", mouth="smile" if i else "neutral")
    return C


def props_for_cast(C):
    kraft = mats.painted("Kraft", "#c49a63", var=0.1, detail_scale=80, bump=0.3)
    # grip point = origin: the bag hangs below the hand, the bottle neck pokes out of the top
    bag = geo.empty("Bag", (0, 0, 0), C)
    body = geo.box("BagBody", (0.2, 0.14, 0.3), (0, 0, -0.17), kraft, bevel=0.01, coll=C)
    neck = geo.cyl("BagBottle", 0.025, 0.12, (0.04, 0, -0.04), mats.flat("BottleGreen", "#2f6b3f", rough=0.15), segs=10,
                   coll=C)
    for p_ in (body, neck):
        p_.parent = bag
    cup = geo.cyl("Cup", 0.06, 0.2, (0, 0, 0), mats.flat("CupRed", "#e94f5c", rough=0.5), r2=0.075, segs=16, coll=C)
    lid = geo.cyl("CupLid", 0.078, 0.02, (0, 0, 0.2), mats.flat("CupLid", "#fbfbf7", rough=0.4), segs=16, coll=C)
    straw = geo.cyl("Straw", 0.008, 0.18, (0.02, 0, 0.21), mats.flat("Straw", "#ffd05a"), segs=8, coll=C,
                    rot=(0, 0.25, 0))
    lid.parent = cup
    straw.parent = cup
    return bag, cup
