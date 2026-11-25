# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Mr Miro
"""A second-floor living room (ours): a coral couch facing the camera (sitcom style) on a geometric rug with a coffee
table, an armchair, an 80s TV on a media console angled from the right wall, a kitchen at the back (counters, uppers,
a pastel fridge, an island with stools), a big window on the back-left wall over a sunny street (palms, a deco block
across), a bookshelf, lamps, plants, a ceiling fan, framed posters with our own words. Room x in [-3.8, 3.8],
y in [0, 8], ceiling 2.9 m; the street is 4 m below the floor. Made-up words only."""
import math
import random

import bpy

import geo
import kit
import mats
import props
import setkit
import bottles

SUN = {"day": (-0.55, -0.7, 0.5), "golden": (-0.8, -0.45, 0.2)}
MAIN = "room_main"
SPOTS = {
    "room_main": dict(loc=(0.6, 2.9, 0.0), yaw=0.15, kind="stand"),
    "couch_left": dict(loc=(-1.3, 4.25, 0.46), yaw=0.0, kind="sit"),
    "couch_right": dict(loc=(-0.1, 4.25, 0.46), yaw=0.0, kind="sit"),
    "armchair": dict(loc=(2.05, 2.55, 0.44), yaw=-1.1, kind="sit"),
    "kitchen": dict(loc=(1.7, 6.55, 0.0), yaw=0.0, kind="stand"),
    "island_stool": dict(loc=(2.4, 5.05, 0.72), yaw=math.pi, kind="sit"),
    "window_look": dict(loc=(-2.0, 7.2, 0.0), yaw=math.pi, kind="stand"),
    "tv_front": dict(loc=(2.6, 4.0, 0.0), yaw=2.1, kind="stand"),
    "walk_in": dict(loc=(-3.3, 1.0, 0.0), yaw=-math.pi / 2, kind="walk_in", to=(0.2, 2.7, 0.0)),
}
CAMS = {
    "wide": ((0.9, -1.4, 2.35), (-0.3, 6.0, -1.7), 27),        # high, square to the back wall: couch, window, kitchen, TV right
    "medium": ((1.25, 0.32, 1.32), (0.6, 2.9, 1.0), 40),        # knees-up, the couch + kitchen behind
    "close": ((0.95, 1.33, 1.28), (0.6, 2.9, 1.02), 50),        # chest-up, face above the caption band
}


def _img_poster(C, name, loc, rot, w, h, bg, lines, fg="#24172a", frame="#f6f1e6", sizes=None, font="Bungee-Regular.ttf"):
    """A framed poster on a wall: frame, paper, our own words. rot = the wall orientation (z rotation; 0 faces -Y)."""
    yaw = rot
    root = geo.empty(name, loc, C)
    parts = [geo.box(f"{name}_fr", (w + 0.08, 0.03, h + 0.08), (0, 0.0, 0), mats.flat(f"Frame_{frame}", frame, rough=0.4), coll=C),
             geo.box(f"{name}_pp", (w, 0.035, h), (0, -0.003, 0), mats.painted(f"Paper_{bg}", bg, var=0.06, bump=0.05), coll=C)]
    sizes = sizes or [h * 0.16] * len(lines)
    n = len(lines)
    for i, (t, sz) in enumerate(zip(lines, sizes)):
        zz = (n - 1) * sz * 0.6 - i * sz * 1.2
        parts.append(geo.text(f"{name}_t{i}", t, size=sz, loc=(0, -0.025, zz), mat=mats.flat(f"Ink_{fg}", fg),
                              font=kit.font(font), coll=C))
    for p_ in parts:
        p_.parent = root
    root.rotation_euler = (0, 0, yaw)
    return root


def build(sc, time="day"):
    C = geo.collection("Set")
    rnd = random.Random(17)
    night = time == "night"
    on = {"day": 0.0, "golden": 0.5, "night": 1.0}[time]
    # ---------------------------------------------------------------- shell
    wood = mats.pbr("AptWood", "wood_floor_deck", tint="#e6c49c", tint_amt=0.7, scale=1.3)
    geo.box("Floor", (7.8, 10.2, 0.1), (0, 3.0, -0.05), wood, coll=C)
    kit_floor = mats.pbr("AptKitTile", "checkered_pavement_tiles", tint="#f2e6dc", tint_amt=0.3, scale=0.9)
    geo.box("KitFloor", (4.0, 2.4, 0.01), (2.0, 6.85, 0.005), kit_floor, coll=C)
    wall = mats.pbr("AptWall", "plastered_wall_04", tint="#f7d5c2", tint_amt=0.8, scale=2.5)
    kwall = mats.pbr("AptKitWall", "plastered_wall_04", tint="#cdeee6", tint_amt=0.8, scale=2.5)
    geo.box("WallL", (0.2, 10.2, 3.0), (-3.9, 3.0, 1.5), wall, coll=C)        # (no front wall: the cameras stand where it would be)
    geo.box("WallR", (0.2, 10.2, 3.0), (3.9, 3.0, 1.5), wall, coll=C)
    # back wall with the window opening (x -3.4 .. -0.6, z 0.8 .. 2.5)
    geo.box("WallBackR", (4.4, 0.2, 3.0), (1.6, 8.1, 1.5), kwall, coll=C)
    geo.box("WallBackL", (0.4, 0.2, 3.0), (-3.6, 8.1, 1.5), wall, coll=C)
    geo.box("WallBackLow", (2.8, 0.2, 0.8), (-2.0, 8.1, 0.4), wall, coll=C)
    geo.box("WallBackTop", (2.8, 0.2, 0.5), (-2.0, 8.1, 2.75), wall, coll=C)
    geo.box("Ceiling", (7.8, 10.2, 0.1), (0, 3.0, 2.7), mats.painted("AptCeil", "#d9efe8", var=0.06, bump=0.1), coll=C)
    trim = mats.painted("AptTrim", "#fbf8f1", var=0.03)
    for nm, sz, lc in (("BaseL", (0.03, 10.0, 0.12), (-3.79, 3.0, 0.06)), ("BaseR", (0.03, 10.0, 0.12), (3.79, 3.0, 0.06)),
                       ("BaseB", (7.6, 0.03, 0.12), (0, 7.99, 0.06)), ("CrownL", (0.08, 10.0, 0.08), (-3.76, 3.0, 2.61)),
                       ("CrownR", (0.08, 10.0, 0.08), (3.76, 3.0, 2.61)), ("CrownB", (7.6, 0.08, 0.08), (0, 7.96, 2.61))):
        geo.box(nm, sz, lc, trim, coll=C)
    geo.box("ChairRail", (0.03, 10.0, 0.05), (-3.79, 3.0, 0.95), trim, coll=C)
    # ---------------------------------------------------------------- the window + the street outside, 4 m below
    frame = mats.painted("WinFrame", "#fbf8f1", var=0.03)
    for nm, sz, lc in (("WinSill", (2.95, 0.3, 0.06), (-2.0, 7.92, 0.8)), ("WinHead", (2.95, 0.12, 0.08), (-2.0, 8.02, 2.5)),
                       ("WinJambL", (0.08, 0.12, 1.7), (-3.42, 8.02, 1.65)), ("WinJambR", (0.08, 0.12, 1.7), (-0.58, 8.02, 1.65)),
                       ("WinMullion", (0.06, 0.1, 1.7), (-2.0, 8.02, 1.65)), ("WinTransom", (2.85, 0.1, 0.05), (-2.0, 8.02, 2.05))):
        geo.box(nm, sz, lc, frame, coll=C)
    gl = geo.box("WinGlass", (2.84, 0.02, 1.68), (-2.0, 8.08, 1.65), mats.flat("WinGlassClear", "#e6f4f6", rough=0.03, alpha=0.12), coll=C)
    gl.visible_shadow = False
    for k in range(6):                                          # blinds half down
        geo.box(f"Blind{k}", (2.8, 0.03, 0.05), (-2.0, 7.97, 2.42 - k * 0.07), mats.flat("Blind", "#fff6ea", rough=0.6),
                rot=(0.5, 0, 0), coll=C)
    curtain = mats.pbr("Curtain", "cotton_jersey", tint="#5ec8c0", tint_amt=0.85, scale=0.4)
    for s in (-1, 1):
        for k in range(5):
            geo.cyl(f"Curt{s}{k}", 0.06, 2.2, (-2.0 + s * (1.55 + k * 0.08), 7.9, 0.35), curtain, segs=10, coll=C)
    geo.cyl("CurtRod", 0.018, 3.6, (-3.8, 7.88, 2.56), mats.flat("Brass", "#e2b84a", metal=1.0, rough=0.3), rot=(0, math.pi / 2, 0),
            segs=10, coll=C)
    _outside(C, time, rnd)
    # ---------------------------------------------------------------- the living area
    rug = mats.painted("RugBase", "#fff0dc", var=0.06, bump=0.3, rough=0.95)
    geo.box("Rug", (5.4, 4.4, 0.015), (0.0, 2.45, 0.008), rug, coll=C)
    for k, col in enumerate(("#5ec8c0", "#ff8fa3", "#ffd05a", "#5ec8c0", "#ff8fa3", "#ffd05a", "#5ec8c0")):
        geo.box(f"RugStripe{k}", (5.2, 0.14, 0.017), (0.0, 0.6 + k * 0.6, 0.009), mats.painted(f"RugS_{col}", col, var=0.08, bump=0.3,
                                                                                                    rough=0.95), coll=C)
    geo.box("RugTri", (0.5, 0.5, 0.018), (-0.6, 3.35, 0.009), mats.painted("RugS_#ffd05a", "#ffd05a", var=0.08, bump=0.3, rough=0.95),
            rot=(0, 0, math.pi / 4), coll=C)
    # the couch (coral velvet, rolled arms, cushions, throw pillows)
    sofa = mats.pbr("CouchFab", "cotton_jersey", tint="#ff8a7a", tint_amt=0.85, scale=0.35)
    geo.box("CouchBase", (2.6, 0.95, 0.3), (-0.7, 4.45, 0.2), sofa, bevel=0.05, coll=C)
    for k in range(2):
        geo.box(f"CouchCush{k}", (1.18, 0.82, 0.16), (-1.3 + k * 1.2, 4.38, 0.42), sofa, bevel=0.06, coll=C)
        geo.box(f"CouchBackC{k}", (1.18, 0.25, 0.5), (-1.3 + k * 1.2, 4.86, 0.72), sofa, bevel=0.08, rot=(-0.15, 0, 0), coll=C)
    for s in (-1, 1):
        geo.box(f"CouchArm{s}", (0.22, 0.95, 0.38), (-0.7 + s * 1.38, 4.45, 0.45), sofa, bevel=0.09, coll=C)
        geo.cyl(f"CouchArmRoll{s}", 0.13, 0.95, (-0.7 + s * 1.38, 3.98, 0.64), sofa, rot=(-math.pi / 2, 0, 0), segs=16, coll=C)
    geo.box("CouchBackFrame", (2.8, 0.18, 0.6), (-0.7, 4.98, 0.6), sofa, bevel=0.06, coll=C)
    for k in range(4):
        geo.cyl(f"CouchLeg{k}", 0.03, 0.07, (-1.9 + (k % 2) * 2.4, 4.05 + (k // 2) * 0.8, 0.0), mats.flat("Brass", "#e2b84a", metal=1.0,
                                                                                                         rough=0.3), segs=8, coll=C)
    for k, (x, col) in enumerate(((-1.85, "#5ec8c0"), (0.45, "#ffd05a"), (-0.2, "#fff6ea"))):
        geo.box(f"Pillow{k}", (0.38, 0.14, 0.36), (x, 4.68, 0.72), mats.pbr(f"Pillow_{col}", "cotton_jersey", tint=col, tint_amt=0.85,
                                                                              scale=0.3), bevel=0.06, rot=(-0.2, 0.1 * (k - 1), 0.2 * (k - 1)),
                coll=C)
    geo.box("Throw", (0.5, 0.9, 0.03), (0.22, 4.55, 0.52), mats.pbr("Throw", "waffle_pique_cotton", tint="#b9a5f0", tint_amt=0.8, scale=0.3),
            rot=(0.1, 0, 0.1), coll=C)
    # coffee table + clutter
    tw = mats.pbr("TableWood", "wood_planks", tint="#d8b98e", tint_amt=0.4, scale=0.8)
    geo.box("CoffeeTop", (1.4, 0.7, 0.05), (-0.7, 3.15, 0.42), mats.flat("CoffeeGlass", "#dff3f6", rough=0.04, spec=0.8, alpha=0.5), coll=C)
    geo.box("CoffeeBase", (1.2, 0.5, 0.36), (-0.7, 3.15, 0.2), tw, bevel=0.02, coll=C)
    geo.box("Mag0", (0.24, 0.32, 0.01), (-1.1, 3.1, 0.45), mats.flat("Mag0", "#ff6f91"), rot=(0, 0, 0.3), coll=C)
    geo.box("Mag1", (0.24, 0.32, 0.01), (-1.05, 3.12, 0.46), mats.flat("Mag1", "#7fd3ff"), rot=(0, 0, -0.2), coll=C)
    geo.box("PizzaBox", (0.4, 0.4, 0.05), (-0.45, 3.2, 0.47), mats.painted("PizzaBox", "#e6c89a", var=0.08), rot=(0, 0, 0.15), coll=C)
    geo.text("PizzaTxt", "SLICE ISLE", size=0.045, loc=(-0.45, 3.2, 0.497), rot=(0, 0, 0.15), mat=mats.flat("PizzaInk", "#e2424f"),
             font=kit.font("Bungee-Regular.ttf"), coll=C)
    geo.box("Remote", (0.05, 0.17, 0.02), (-0.95, 2.95, 0.455), mats.flat("RemoteM", "#2a2730"), rot=(0, 0, 0.5), coll=C)
    geo.cyl("Mug", 0.04, 0.09, (-0.2, 2.98, 0.445), mats.flat("MugM", "#ffd05a", rough=0.3), segs=14, coll=C)
    geo.cyl("FruitBowl", 0.13, 0.06, (-1.2, 3.35, 0.445), mats.flat("BowlM", "#5ec8c0", rough=0.3), r2=0.17, segs=20, coll=C)
    for k in range(3):
        props.cc0("food_apple_01", (-1.25 + 0.06 * k, 3.33 + 0.03 * (k % 2), 0.47), rot=(0, 0, k), coll=C)
    props.cc0("food_lime_01", (-1.15, 3.4, 0.49), coll=C)
    # the armchair (mint, tub shape) + a side table with a lamp
    chair = mats.pbr("ChairFab", "cotton_jersey", tint="#7fd8c4", tint_amt=0.85, scale=0.35)
    root = geo.empty("Armchair", (2.25, 2.45, 0.0), C)
    parts = [geo.box("ArmSeat", (0.75, 0.75, 0.4), (0, 0, 0.22), chair, bevel=0.08, coll=C),
             geo.box("ArmBack", (0.8, 0.2, 0.55), (0, 0.42, 0.62), chair, bevel=0.09, rot=(-0.15, 0, 0), coll=C)]
    for s in (-1, 1):
        parts.append(geo.box(f"ArmSide{s}", (0.16, 0.8, 0.55), (s * 0.42, 0.02, 0.3), chair, bevel=0.07, coll=C))
    for p_ in parts:
        p_.parent = root
    root.rotation_euler = (0, 0, -1.1 + math.pi)
    # media console + an 80s TV angled toward the couch, a VCR, tapes, a game console
    tv = geo.empty("TVRig", (3.25, 3.9, 0.0), C)
    tparts = [geo.box("Console", (1.6, 0.45, 0.5), (0, 0, 0.25), tw, bevel=0.02, coll=C),
              geo.box("ConsoleTop", (1.65, 0.48, 0.03), (0, 0, 0.515), mats.flat("ConsoleTopM", "#f4efe6", rough=0.4), coll=C),
              geo.box("TVBody", (0.85, 0.55, 0.62), (0, 0.02, 0.84), mats.pbr("TVWood", "wood_planks", tint="#8a5a3c", tint_amt=0.5, scale=0.6),
                      bevel=0.04, coll=C),
              geo.box("TVBezel", (0.72, 0.02, 0.52), (0, -0.26, 0.84), mats.flat("TVBezel", "#2a2730", rough=0.4), coll=C)]
    scr = mats.flat(f"TVScreen{time}", "#3fb7d0", rough=0.1, emission="#7fe0f0", estr=1.2 if night else 0.6)
    tparts.append(geo.box("TVScreen", (0.56, 0.02, 0.42), (-0.05, -0.275, 0.84), scr, bevel=0.04, coll=C))
    tparts.append(geo.text("TVShow", "CH 7", size=0.06, loc=(-0.2, -0.29, 0.99), mat=mats.flat("TVInk", "#fff6ea", emission="#fff6ea",
                                                                                                    estr=1.0), font=kit.font("Bungee-Regular.ttf"), coll=C))
    for k in range(2):
        tparts.append(geo.cyl(f"TVKnob{k}", 0.025, 0.02, (0.3, -0.27, 0.95 - k * 0.1), mats.flat("Chrome", "#d8dde4", metal=1.0, rough=0.2),
                              rot=(math.pi / 2, 0, 0), segs=12, coll=C))
    for s in (-1, 1):
        tparts.append(geo.cyl(f"Antenna{s}", 0.006, 0.45, (0.0, 0.05, 1.15), mats.flat("Chrome", "#d8dde4", metal=1.0, rough=0.2),
                              rot=(0, s * 0.5, 0), segs=6, coll=C))
    tparts.append(geo.box("VCR", (0.55, 0.32, 0.09), (0.0, -0.02, 0.33), mats.flat("VCRM", "#2f2b36", rough=0.4), coll=C))
    tparts.append(geo.box("VCRLed", (0.08, 0.01, 0.02), (0.15, -0.185, 0.34), mats.flat("VCRLed", "#7fe08a", emission="#7fe08a", estr=2.0),
                          coll=C))
    for k in range(5):
        col = ("#ff6f91", "#5ec8c0", "#ffd05a", "#b9a5f0", "#2a2730")[k]
        tparts.append(geo.box(f"VHS{k}", (0.03, 0.19, 0.11), (-0.55 + k * 0.035, -0.05, 0.12), mats.flat(f"VHS_{col}", col, rough=0.5),
                              coll=C))
    for p_ in tparts:
        p_.parent = tv
    tv.rotation_euler = (0, 0, -0.95)
    # ---------------------------------------------------------------- the kitchen at the back
    cab = mats.painted("KitCab", "#7fd8c4", var=0.05)
    top = mats.pbr("KitTop", "terrazzo_tiles", tint="#fbf4ec", tint_amt=0.35, scale=0.7)
    handle = mats.flat("Chrome", "#d8dde4", metal=1.0, rough=0.2)
    geo.box("KitBase", (3.0, 0.62, 0.86), (1.4, 7.67, 0.43), cab, bevel=0.01, coll=C)
    geo.box("KitTopB", (3.05, 0.66, 0.05), (1.4, 7.66, 0.885), top, coll=C)
    for k in range(5):
        geo.box(f"KitDoorLine{k}", (0.01, 0.01, 0.7), (0.0 + k * 0.6, 7.355, 0.42), mats.flat("DoorLine", "#5fb8a6"), coll=C)
        geo.box(f"KitHandle{k}", (0.12, 0.02, 0.015), (0.3 + k * 0.6, 7.345, 0.72), handle, coll=C)
    geo.box("Upper", (2.6, 0.35, 0.7), (1.2, 7.82, 2.1), cab, bevel=0.01, coll=C)
    for k in range(4):
        geo.box(f"UpperHandle{k}", (0.015, 0.02, 0.12), (0.2 + k * 0.65 + 0.25, 7.635, 1.85), handle, coll=C)
    geo.box("Backsplash", (3.0, 0.02, 0.6), (1.4, 7.98, 1.2), mats.patterned("Splash", "#fff0dc", pattern="tiles", scale=0.15,
                                                                               line="#c8b8a0"), coll=C)
    geo.box("Sink", (0.55, 0.4, 0.02), (0.9, 7.65, 0.905), mats.flat("SinkSteel", "#c9ccd3", metal=0.9, rough=0.25), coll=C)
    geo.tube("Faucet", [(0.9, 7.9, 0.91), (0.9, 7.9, 1.2), (0.9, 7.7, 1.22), (0.9, 7.62, 1.1)], 0.015, handle, C)
    geo.box("Stove", (0.6, 0.02, 0.5), (2.45, 7.355, 0.45), mats.flat("OvenDoor", "#2a2730", rough=0.2, spec=0.8), coll=C)
    for k in range(4):
        geo.cyl(f"Burner{k}", 0.09, 0.012, (2.3 + (k % 2) * 0.3, 7.55 + (k // 2) * 0.22, 0.91), mats.flat("Burner", "#2a2730"), segs=16,
                coll=C)
    geo.cyl("Kettle", 0.09, 0.18, (2.3, 7.55, 0.92), mats.flat("Kettle", "#ff6f91", rough=0.3, coat=0.4), r2=0.06, segs=16, coll=C)
    geo.box("Toaster", (0.28, 0.18, 0.2), (0.15, 7.7, 1.01), mats.flat("Toaster", "#d8dde4", metal=0.8, rough=0.25), bevel=0.04, coll=C)
    geo.box("Cereal", (0.2, 0.08, 0.3), (1.55, 7.8, 1.06), mats.flat("CerealBoxTeal", "#5ec8c0"), coll=C)
    geo.text("CerealTxt", "SUNNY BITS", size=0.03, loc=(1.55, 7.755, 1.12), mat=mats.flat("CerealInkPink", "#ff6f91"),
             font=kit.font("Bungee-Regular.ttf"), coll=C)
    for k in range(3):
        bottles.place((1, 4, 8)[k], (0.45 + k * 0.1, 7.85, 0.91), rot_z=math.pi, coll=C, scale=0.9, name=f"KitBottle{k}")
    # the pastel fridge (rounded, ours) in the right corner, magnets + a note
    fr = mats.flat("Fridge", "#ffb7c5", rough=0.3, coat=0.4)
    geo.box("Fridge", (0.8, 0.7, 1.85), (3.3, 7.55, 0.925), fr, bevel=0.1, segs=3, coll=C)
    geo.box("FridgeLine", (0.78, 0.01, 0.015), (3.3, 7.195, 1.25), mats.flat("FridgeLine", "#e898aa"), coll=C)
    geo.box("FridgeHandle", (0.03, 0.04, 0.4), (2.98, 7.17, 1.5), handle, bevel=0.01, coll=C)
    for k, col in enumerate(("#5ec8c0", "#ffd05a", "#7fd3ff")):
        geo.box(f"Magnet{k}", (0.06, 0.02, 0.06), (3.2 + 0.15 * k, 7.19, 1.6 - 0.1 * k), mats.flat(f"Mag_{col}", col), coll=C)
    geo.box("Note", (0.15, 0.01, 0.2), (3.4, 7.192, 1.4), mats.flat("Note", "#fff6ea"), rot=(0, 0.1, 0), coll=C)
    # wall phone with a coiled cord, a clock
    geo.box("WallPhone", (0.1, 0.06, 0.22), (0.35, 7.95, 1.6), mats.flat("PhoneY", "#ffd05a", rough=0.4), bevel=0.02, coll=C)
    geo.tube("PhoneCoil", [(0.35 + 0.03 * math.cos(a * 2.2), 7.9, 1.48 - 0.02 * a) for a in range(14)], 0.005, mats.flat("PhoneY", "#ffd05a"), C)
    geo.cyl("Clock", 0.16, 0.03, (3.0, 7.97, 2.3), mats.flat("ClockFace", "#fff6ea"), rot=(math.pi / 2, 0, 0), segs=24, coll=C,
            origin="center")
    geo.box("ClockHand", (0.012, 0.01, 0.12), (3.0, 7.94, 2.33), mats.flat("Ink", "#24172a"), rot=(0, 0.6, 0), coll=C)
    # the island with two stools
    geo.box("Island", (2.0, 0.7, 0.9), (1.8, 5.75, 0.45), cab, bevel=0.01, coll=C)
    geo.box("IslandTop", (2.15, 0.85, 0.05), (1.8, 5.7, 0.925), top, coll=C)
    for k, x in enumerate((1.2, 2.4)):
        props.stool(f"IslandStool{k}", (x, 5.05, 0.0), coll=C, h=0.7)
    geo.cyl("IslandVase", 0.07, 0.25, (1.2, 5.75, 0.95), mats.flat("Vase", "#5ec8c0", rough=0.2), r2=0.04, segs=14, coll=C)
    for k in range(4):
        geo.sphere(f"Flower{k}", 0.04, loc=(1.2 + 0.05 * math.cos(k * 1.6), 5.75 + 0.05 * math.sin(k * 1.6), 1.25 + 0.03 * k),
                   mat=mats.flat("Bloom", "#ff5f8f", rough=0.5), segs=10, rings=6, coll=C)
    ck = props.cocktail("IslandDrink", "#ff8a3d", C)
    ck.location = (2.6, 5.6, 1.0)
    # ---------------------------------------------------------------- shelves, plants, lamps, art
    shelf = mats.pbr("ShelfWood", "wood_planks", tint="#f3ead8", tint_amt=0.6, scale=0.7)
    geo.box("Bookcase", (0.35, 1.4, 2.2), (-3.6, 6.4, 1.1), shelf, coll=C)
    for r in range(5):
        z = 0.1 + r * 0.44
        geo.box(f"BookShelf{r}", (0.36, 1.32, 0.03), (-3.55, 6.4, z), mats.flat("ShelfIn", "#e6dcc8"), coll=C)
        x = 5.75
        while x < 7.0:
            col = ("#ff6f91", "#5ec8c0", "#ffd05a", "#b9a5f0", "#ff9b6a", "#3d6fa8", "#fff6ea")[rnd.randint(0, 6)]
            w = rnd.uniform(0.03, 0.06)
            h = rnd.uniform(0.24, 0.34)
            if r == 2 and x > 6.3:
                break
            geo.box(f"Book{r}_{x:.2f}", (0.22, w, h), (-3.5, x, z + 0.015 + h / 2), mats.flat(f"Book_{col}", col, rough=0.6),
                    rot=(rnd.uniform(-0.05, 0.05), 0, 0), coll=C)
            x += w + 0.008
    geo.cyl("Trophy", 0.04, 0.22, (-3.5, 6.85, 0.98), mats.flat("Gold", "#e2b84a", metal=1.0, rough=0.25), r2=0.08, segs=14, coll=C)
    for k in range(4):
        geo.cyl(f"Vinyl{k}", 0.15, 0.01, (-3.48, 6.0 + k * 0.012, 1.86), mats.flat(f"Vinyl{k}", ("#2a2730", "#ff6f91")[k % 2]),
                rot=(math.pi / 2, 0, math.pi / 2), segs=24, coll=C, origin="center")
    props.cc0("potted_plant_01", (-3.2, 0.7, 0.0), coll=C, scale=1.3)
    props.cc0("potted_plant_02", (-2.9, 7.55, 0.0), coll=C)
    props.cc0("potted_plant_04", (3.4, 1.2, 0.0), coll=C, scale=1.2)
    props.cc0("potted_plant_04", (-0.4, 7.5, 0.0), coll=C, scale=1.1)
    # the near floor: a beanbag by the couch, a basket of records by the TV, sneakers by the door
    bb = geo.sphere("Beanbag", 0.36, loc=(-2.85, 2.35, 0.23), mat=mats.pbr("BeanbagFab", "denim_fabric", tint="#ff6f91", tint_amt=0.85,
                                                                              scale=0.4), segs=24, rings=14, coll=C)
    bb.scale = (1.0, 1.0, 0.62)
    props.cc0("wicker_basket_01", (2.9, 1.9, 0.0), coll=C)
    for k in range(4):
        geo.box(f"Record{k}", (0.32, 0.012, 0.32), (2.9, 1.83 + k * 0.03, 0.3), mats.flat(f"Sleeve{k}", ("#ffd05a", "#5ec8c0", "#ff6f91",
                                                                                                         "#b9a5f0")[k]), rot=(0.15, 0, 0),
                coll=C)
    for k in range(2):
        geo.box(f"Sneaker{k}", (0.1, 0.26, 0.09), (-3.2 + 0.14 * k, 1.75, 0.05), mats.flat("Sneaker", "#fff6ea", rough=0.6), bevel=0.03,
                rot=(0, 0, 0.3 * k), coll=C)
    # macrame hangers with trailing plants over the front of the room (fill the top of the wide)
    rope = mats.flat("Macrame", "#f2e6c4", rough=0.9)
    leaf = mats.painted("HangLeaf", "#3e8f3a", var=0.25, base2="#7bbf3e", bump=0.3)
    for k, (hx, hy, hz) in enumerate(((2.4, 2.6, 2.05), (-0.7, 1.3, 2.0), (3.2, 4.9, 1.95))):
        for q in range(3):
            a = q * 2.09
            geo.cyl(f"HangRope{k}{q}", 0.006, 2.6 - hz, (hx + 0.12 * math.cos(a), hy + 0.12 * math.sin(a), hz), rope,
                    rot=(0.06 * math.sin(a), -0.06 * math.cos(a), 0), segs=6, coll=C)
        geo.cyl(f"HangPot{k}", 0.13, 0.18, (hx, hy, hz - 0.12), mats.painted("TerracottaH", "#d98c5f", var=0.1), r2=0.16, segs=16, coll=C)
        for q in range(7):
            a = q * 0.9 + k
            pts = [(hx + 0.1 * math.cos(a), hy + 0.1 * math.sin(a), hz + 0.05),
                   (hx + 0.22 * math.cos(a), hy + 0.22 * math.sin(a), hz - 0.2 - 0.06 * (q % 3)),
                   (hx + 0.26 * math.cos(a), hy + 0.26 * math.sin(a), hz - 0.45 - 0.1 * (q % 3))]
            geo.tube(f"Vine{k}{q}", pts, 0.012, leaf, C)
            for j in range(3):
                t = (j + 1) / 4
                geo.sphere(f"VLeaf{k}{q}{j}", 0.035, loc=(hx + (0.1 + 0.16 * t) * math.cos(a), hy + (0.1 + 0.16 * t) * math.sin(a),
                                                       hz + 0.05 - 0.5 * t - 0.1 * (q % 3) * t), mat=leaf, scale=(1.0, 0.5, 1.4),
                           segs=8, rings=5, coll=C)
    # a skylight (shows the sky / the night) and pastel paper lanterns near the front
    sky_on = {"day": ("#9fd4f5", 0.7), "golden": ("#ffb88a", 0.6), "night": ("#1c2458", 0.3)}[time]
    geo.box("Skylight", (1.3, 1.7, 0.02), (1.0, 1.5, 2.64), mats.flat(f"SkyGlass{time}", sky_on[0], emission=sky_on[0], estr=sky_on[1]),
            coll=C)
    for nm, sz, lc in (("SkyFrA", (1.45, 0.08, 0.1), (1.0, 0.62, 2.6)), ("SkyFrB", (1.45, 0.08, 0.1), (1.0, 2.38, 2.6)),
                       ("SkyFrC", (0.08, 1.85, 0.1), (0.31, 1.5, 2.6)), ("SkyFrD", (0.08, 1.85, 0.1), (1.69, 1.5, 2.6)),
                       ("SkyMull", (1.3, 0.04, 0.06), (1.0, 1.5, 2.62))):
        geo.box(nm, sz, lc, trim, coll=C)
    for k, (lx, ly, col) in enumerate(((-1.6, 2.0, "#ff8fa3"), (-2.3, 3.5, "#ffd05a"), (-2.6, 5.2, "#7fd8c4"))):
        geo.cyl(f"LanternCord{k}", 0.004, 0.45, (lx, ly, 2.2), mats.flat("Wire", "#1f1d22"), segs=6, coll=C)
        ln = geo.sphere(f"Lantern{k}", 0.24, loc=(lx, ly, 2.0), mat=mats.flat(f"Lantern_{col}{time}", col, rough=0.7,
                                                                                emission=col, estr=0.05 + 1.5 * on), segs=20, rings=12, coll=C)
        for j in range(4):
            geo.cyl(f"LanternRib{k}{j}", 0.244, 0.006, (lx, ly, 1.85 + j * 0.1), mats.flat("LanternRib", "#fff6ea"), segs=20, coll=C)
    # one deliberate movie-night group on the rug in front of the coffee table: a floor cushion + a bowl of popcorn
    geo.cyl("Popcorn", 0.16, 0.12, (0.25, 1.8, 0.016), mats.flat("PopBowl", "#ff6f91", rough=0.4), r2=0.2, segs=20, coll=C)
    for k in range(12):
        geo.sphere(f"Pop{k}", 0.025, loc=(0.25 + 0.1 * math.cos(k * 2.4) * (k % 3) / 2, 1.8 + 0.1 * math.sin(k * 2.4) * (k % 3) / 2,
                                          0.13 + 0.01 * (k % 4)), mat=mats.flat("Popcorn", "#fff3d6", rough=0.8), segs=6, rings=4, coll=C)
    geo.box("FloorCushion", (0.55, 0.55, 0.14), (-0.25, 2.0, 0.08), mats.pbr("Pillow_#5ec8c0", "cotton_jersey", tint="#5ec8c0", tint_amt=0.85,
                                                                         scale=0.3), bevel=0.06, rot=(0, 0, 0.3), coll=C)
    # ceiling beams (painted wood) so the ceiling is never a blank plane
    beam = mats.pbr("CeilBeam", "wood_planks", tint="#e2c49a", tint_amt=0.55, scale=0.8)
    for k in range(7):
        geo.box(f"Beam{k}", (7.6, 0.14, 0.12), (0, 0.6 + k * 1.15, 2.59), beam, coll=C)
    _sideboard(C, time, on)
    # floating shelves on the left wall with plants + photo frames
    for k, z in enumerate((1.55, 2.05)):
        geo.box(f"Float{k}", (0.25, 1.2, 0.04), (-3.68, 2.9, z), shelf, coll=C)
        for q in range(3):
            if (q + k) % 2:
                geo.cyl(f"FloatPot{k}{q}", 0.06, 0.12, (-3.66, 2.5 + q * 0.4, z + 0.02), mats.painted("Terracotta", "#c8683f"), segs=12, coll=C)
                geo.sphere(f"FloatLeaf{k}{q}", 0.1, loc=(-3.66, 2.5 + q * 0.4, z + 0.2), mat=mats.painted("Hedge", "#3e7f35", var=0.25),
                           segs=10, rings=6, coll=C)
            else:
                geo.box(f"Photo{k}{q}", (0.03, 0.18, 0.22), (-3.66, 2.5 + q * 0.4, z + 0.13), mats.flat("PhotoFrame", "#e2b84a",
                                                                                                         metal=0.8, rough=0.3), coll=C)
    # framed posters with our own words
    _img_poster(C, "PosterA", (-3.78, 1.6, 1.8), -math.pi / 2, 0.7, 0.95, "#ff8fa3", ["PINK", "HOUR", "'86"], sizes=[0.1, 0.1, 0.13])
    _img_poster(C, "PosterB", (3.78, 2.0, 1.75), math.pi / 2, 0.8, 0.6, "#7fd3ff", ["FLAMINGO", "FEVER"], sizes=[0.1, 0.1])
    _img_poster(C, "PosterD", (3.78, 5.4, 1.75), math.pi / 2, 0.6, 0.8, "#c8f07a", ["KEEP", "IT", "BREEZY"], sizes=[0.1, 0.1, 0.1])
    import os
    pth = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "assets", "tex", "poster_flamingo.png")
    if os.path.exists(pth):
        img_ = bpy.data.images.load(os.path.abspath(pth), check_existing=True)
        geo.box("FlamingoFrame", (0.04, 0.76, 1.08), (-3.78, 4.4, 1.75), mats.flat("Frame_#f6f1e6", "#f6f1e6", rough=0.4), coll=C)
        geo.plane("FlamingoArt", 0.7, 1.0, loc=(-3.755, 4.4, 1.75), mat=mats.image_mat("FlamingoArtM", img_, rough=0.7, alpha=False),
                  rot=(math.pi / 2, 0, math.pi / 2), coll=C)
    # the front door (left wall front) with a coat hook + a doormat
    geo.box("Door", (0.06, 0.95, 2.1), (-3.78, 1.0, 1.05), mats.painted("DoorM", "#5ec8c0", var=0.05), coll=C)
    geo.box("DoorFrame", (0.08, 1.1, 2.2), (-3.8, 1.0, 1.1), trim, coll=C)
    geo.sphere("DoorKnob", 0.035, loc=(-3.73, 0.62, 1.0), mat=mats.flat("Brass", "#e2b84a", metal=1.0, rough=0.3), segs=12, rings=8, coll=C)
    geo.box("Doormat", (0.6, 0.9, 0.015), (-3.35, 1.0, 0.008), mats.painted("Doormat", "#c49a63", var=0.1, bump=0.4), coll=C)
    # lamps (practicals): an arc floor lamp by the couch, a table lamp on a side table, the ceiling fan + a fixture
    brass = mats.flat("Brass", "#e2b84a", metal=1.0, rough=0.3)
    shade_m = mats.flat(f"LampShade{time}", "#fff0d6", rough=0.6, emission="#ffd59a", estr=0.1 + 3.0 * on)
    geo.cyl("ArcBase", 0.18, 0.04, (-2.35, 4.7, 0.0), mats.flat("Marble", "#f4efe6", rough=0.3), segs=20, coll=C)
    geo.tube("ArcLamp", [(-2.35, 4.7, 0.0), (-2.35, 4.6, 1.5), (-1.95, 4.2, 2.0), (-1.5, 3.8, 1.85)], 0.018, brass, C)
    geo.sphere("ArcShade", 0.18, loc=(-1.5, 3.8, 1.78), mat=shade_m, scale=(1, 1, 0.6), segs=18, rings=10, coll=C)
    geo.cyl("SideTable", 0.25, 0.04, (0.95, 4.5, 0.55), tw, segs=20, coll=C)
    geo.cyl("SideLeg", 0.03, 0.55, (0.95, 4.5, 0.0), brass, segs=8, coll=C)
    geo.cyl("TLampBase", 0.07, 0.25, (0.95, 4.55, 0.57), mats.flat("LampBase", "#5ec8c0", rough=0.2), r2=0.05, segs=14, coll=C)
    geo.cyl("TLampShade", 0.16, 0.2, (0.95, 4.55, 0.84), shade_m, r2=0.11, segs=18, coll=C)
    fan = props.cc0("ceiling_fan", (-1.4, 3.6, 2.65), coll=C)
    if fan is not None:
        import ambient
        ambient.spin(fan, "Z", speed=0.22)
    geo.cyl("KitPendant", 0.18, 0.18, (1.8, 5.75, 2.05), mats.flat("Pend", "#ffd05a", rough=0.4), r2=0.04, segs=18, coll=C)
    geo.cyl("KitPendWire", 0.005, 0.5, (1.8, 5.75, 2.2), mats.flat("Wire", "#1f1d22"), segs=6, coll=C)
    geo.sphere("KitPendBulb", 0.05, loc=(1.8, 5.75, 2.04), mat=mats.flat("Bulb", "#fff4dc", emission="#ffd59a", estr=1.0 + 6.0 * on), coll=C)
    # ---------------------------------------------------------------- light
    fill = bpy.data.lights.new("AptFill", "AREA")
    fill.energy = {"day": 330, "golden": 230, "night": 14}[time]
    fill.size, fill.size_y = 6.0, 6.0
    fill.color = {"day": (1.0, 0.9, 0.76), "golden": (1.0, 0.8, 0.62), "night": (1.0, 0.75, 0.55)}[time]
    fob = bpy.data.objects.new("AptFill", fill)
    fob.location = (0, 3.4, 2.55)
    C.objects.link(fob)
    up = bpy.data.lights.new("AptBounce", "AREA")          # warm floor bounce onto the ceiling and the upper walls
    up.energy = fill.energy * 0.45
    up.size, up.size_y = 6.0, 6.0
    up.color = (1.0, 0.9, 0.78)
    up.use_shadow = False
    uob = bpy.data.objects.new("AptBounce", up)
    uob.location = (0, 3.8, 0.6)
    uob.rotation_euler = (math.pi, 0, 0)
    C.objects.link(uob)
    if time != "night":
        import core
        ws = bpy.data.lights.new("WinSun", "SPOT")          # a sun patch through the window onto the rug and the couch
        ws.energy = 5000 if time == "day" else 6000
        ws.color = (1.0, 0.9, 0.75) if time == "day" else (1.0, 0.7, 0.45)
        ws.spot_size = 0.7
        ws.spot_blend = 0.1
        ws.shadow_soft_size = 0.05
        wo = bpy.data.objects.new("WinSun", ws)
        wo.location = (-2.2, 11.0, 3.0 if time == "day" else 2.6)       # through the window opening (under its head)
        C.objects.link(wo)
        core.look_at(wo, (-1.2, 2.6, 0.0) if time == "day" else (-0.6, 3.0, 0.2))
    for nm, loc, e in (("ArcLight", (-1.5, 3.8, 1.6), 150), ("TableLight", (0.95, 4.55, 0.95), 80), ("PendLight", (1.8, 5.75, 1.9), 110)):
        if on > 0:
            ob = setkit.point_light(nm, loc, energy=e * on, color=(1.0, 0.78, 0.5), radius=0.1, coll=C)
            ob.data.use_shadow = nm == "ArcLight"
    if night:
        setkit.point_light("TVGlow", (2.7, 3.6, 0.9), energy=25, color=(0.5, 0.85, 1.0), radius=0.3, coll=C).data.use_shadow = False
    return {}


def _outside(C, time, rnd):
    """The street 4 m below the window: road, sidewalks, palms, a parked car, a deco block across with our own name."""
    Z = -4.0
    geo.box("OutGround", (80, 40, 0.2), (0, 28, Z - 0.1), mats.pbr("OutWalkPBR", "concrete_pavement", tint="#d9cbb8", tint_amt=0.45,
                                                                    scale=2.4), coll=C)
    asph = mats.pbr("OutRoadPBR", "road_damaged_clean", tint="#8c8a90", tint_amt=0.25, scale=5.0)
    geo.box("OutRoad", (80, 8, 0.1), (0, 15.0, Z + 0.01), asph, coll=C)
    for dx in (-0.09, 0.09):
        geo.box(f"OutYel{dx}", (80, 0.1, 0.01), (0, 15.0 + dx, Z + 0.065), mats.flat("RoadYellow", "#f2c230"), coll=C)
    geo.box("OutWallBelow", (7.8, 0.2, 4.0), (0, 8.1, Z + 2.0), mats.pbr("AptOutStucco", "white_stucco_02", tint="#f7d5c2", tint_amt=0.85,
                                                                         scale=3.0), coll=C)
    for k, x in enumerate((-7.0, 1.5, 9.0)):
        kit.palm(f"OutPalm{k}", (x, 10.5 + (k % 2) * 0.6, Z), h=rnd.uniform(7.4, 8.4), lean=(0.3, 0.2), seed=k + 70, coll=C)
    kit.palm("OutPalmFar", (-3.5, 20.2, Z), h=8.0, seed=77, coll=C)
    kit.car("OutCar", (-3.0, 12.8, Z), 0.0, "#ffd05a", "convertible", C)
    kit.car("OutCar2", (4.0, 17.2, Z), math.pi, "#c8b6f0", "sedan", C)
    kit.deco_building("Across", (-14.0, 20.5, Z), (16.0, 8.0, 14.0), wall="#bfe2dc", accent="#ff8fa3", floors=4, coll=C, seed=81,
                      fin_text="CORALINO")
    kit.deco_building("Across2", (2.6, 21.0, Z), (12.0, 8.0, 11.0), wall="#f6e2b8", accent="#3d6fa8", floors=3, coll=C, seed=82)
    kit.sign_board("AcrossSign", (-6.0, 20.4, Z + 3.4), ["HOTEL CORALINO"], w=5.0, h=0.7, bg="#ff8fa3", fg="#fbf6ee", coll=C, posts=False,
                   sizes=[0.4])
    kit.lamp_post("OutLamp", (-0.5, 10.4, Z), h=5.5, coll=C, arm=1.0, yaw=math.pi / 2)
    kit.skyline("OutFar", -80, 80, 60, coll=C, seed=88, hmin=14, hmax=34)
    if time == "night":
        lit = mats.flat("AcrossLit", "#ffe2a8", emission="#ffcf80", estr=2.5)
        for k in range(10):
            geo.box(f"AcrossLit{k}", (1.0, 0.05, 0.7), (rnd.uniform(-13, 13), 20.4, Z + rnd.choice((5.0, 7.6, 10.2))), lit, coll=C)
        setkit.point_light("OutLampL", (-0.5, 11.4, Z + 5.4), energy=300, color=(1.0, 0.8, 0.55), coll=C).data.use_shadow = False


def _sideboard(C, time, on):
    """A low pastel sideboard in front of the rug (y ~ -0.75): the wide looks over it, so the near floor is a dressed layer, not
    bare boards. A record player, records, a lamp, books, a plant, a framed photo, a bowl of keys."""
    Y = -0.75
    body = mats.painted("Sideboard", "#ffb7a8", var=0.05)
    top = mats.pbr("TableWood", "wood_planks", tint="#d8b98e", tint_amt=0.4, scale=0.8)
    brass = mats.flat("Brass", "#e2b84a", metal=1.0, rough=0.3)
    geo.box("Sideboard", (3.0, 0.5, 0.62), (-0.2, Y, 0.39), body, bevel=0.02, coll=C)
    geo.box("SideboardTop", (3.08, 0.55, 0.04), (-0.2, Y, 0.72), top, coll=C)
    for k in range(4):
        geo.box(f"SideDoor{k}", (0.68, 0.01, 0.5), (-1.3 + k * 0.73, Y - 0.255, 0.39), mats.painted("SideDoor", "#ffc8bc", var=0.04), coll=C)
        geo.cyl(f"SideKnob{k}", 0.02, 0.03, (-1.0 + k * 0.73 - 0.3 * (k % 2), Y - 0.27, 0.42), brass, rot=(math.pi / 2, 0, 0), segs=10, coll=C)
    for k in range(4):
        geo.cyl(f"SideLeg{k}", 0.025, 0.08, (-1.6 + (k % 2) * 2.8, Y - 0.18 + (k // 2) * 0.36, 0.0), brass, segs=8, coll=C)
    # record player with a spinning record
    geo.box("Turntable", (0.42, 0.34, 0.1), (-1.2, Y, 0.79), mats.pbr("TTWood", "wood_planks", tint="#8a5a3c", tint_amt=0.5, scale=0.4),
            bevel=0.01, coll=C)
    rec = geo.cyl("TTRecord", 0.14, 0.012, (-1.24, Y, 0.845), mats.flat("Vinyl", "#2a2730", rough=0.3), segs=28, coll=C)
    geo.cyl("TTLabel", 0.045, 0.014, (-1.24, Y, 0.845), mats.flat("RecLabelP", "#ff6f91"), segs=16, coll=C)
    geo.tube("TTArm", [(-1.04, Y + 0.12, 0.86), (-1.06, Y - 0.02, 0.87), (-1.14, Y - 0.08, 0.86)], 0.006, mats.flat("Chrome", "#d8dde4", metal=1.0, rough=0.2), C)
    import ambient
    ambient.spin(rec, "Z", speed=0.35)
    for k in range(6):
        col = ("#ffd05a", "#5ec8c0", "#ff6f91", "#b9a5f0", "#fff6ea", "#3d6fa8")[k]
        geo.box(f"SideRec{k}", (0.012, 0.3, 0.3), (-0.75 + k * 0.025, Y, 0.89), mats.flat(f"Sleeve{k}", col), rot=(0, 0.12, 0), coll=C)
    for k in range(5):
        col = ("#ff6f91", "#5ec8c0", "#ffd05a", "#3d6fa8", "#fff6ea")[k]
        geo.box(f"SideBook{k}", (0.22, 0.16, 0.04), (0.1, Y + 0.02, 0.76 + k * 0.042), mats.flat(f"Book_{col}", col, rough=0.6), rot=(0, 0, 0.1 * k - 0.2),
                coll=C)
    geo.cyl("SideLampBase", 0.08, 0.3, (0.75, Y, 0.74), mats.flat("LampBase2", "#ffd05a", rough=0.2), r2=0.05, segs=14, coll=C)
    geo.cyl("SideLampShade", 0.17, 0.2, (0.75, Y, 1.04), mats.flat(f"LampShade{time}", "#fff0d6", rough=0.6, emission="#ffd59a",
                                                                       estr=0.1 + 0.9 * on), r2=0.12, segs=18, coll=C)
    if on > 0:
        ob = setkit.point_light("SideLight", (0.75, Y, 1.1), energy=35 * on, color=(1.0, 0.78, 0.5), radius=0.1, coll=C)
        ob.data.use_shadow = False
    props.cc0("potted_plant_02", (1.15, Y, 0.74), coll=C, scale=0.6)
    geo.box("SidePhoto", (0.2, 0.03, 0.25), (0.4, Y + 0.1, 0.87), mats.flat("PhotoFrame", "#e2b84a", metal=0.8, rough=0.3), rot=(-0.15, 0, 0.2), coll=C)
    geo.cyl("KeyBowl", 0.1, 0.05, (-0.25, Y - 0.05, 0.74), mats.flat("BowlM", "#5ec8c0", rough=0.3), r2=0.13, segs=18, coll=C)
