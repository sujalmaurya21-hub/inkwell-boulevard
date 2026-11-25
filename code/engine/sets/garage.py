# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Mr Miro
"""The mechanic's garage (ours): "GREASE PALM AUTO", a concrete bay (x -7 .. 7, y 0 .. 13, ceiling 5 m) with a car up
on a two-post lift, red tool chests, stacked tyres, oil drums, a workbench with a pegboard, steel shelves of parts,
posters with our own words, fluorescent tubes, and a big roll-up door in the back wall (x 0.4 .. 5.6) open to the
sunny street. Made-up words only."""
import math
import random

import bpy

import geo
import kit
import mats
import props
import setkit

SUN = {"day": (-0.5, -0.6, 0.62), "golden": (0.12, 0.95, 0.22)}     # day: the street is sunlit; golden: low sun in through the door
MAIN = "lift_side"
H = 5.0
DOOR = (0.4, 5.6, 3.8)                          # x0, x1, height of the roll-up door opening (back wall y = 13)
SPOTS = {
    "lift_side": dict(loc=(0.5, 5.0, 0.0), yaw=0.42, kind="stand"),
    "under_car": dict(loc=(-2.4, 6.6, 0.0), yaw=0.3, kind="stand"),
    "workbench": dict(loc=(-4.6, 11.4, 0.0), yaw=0.2, kind="stand"),
    "tool_chest": dict(loc=(5.0, 4.2, 0.0), yaw=-0.6, kind="stand"),
    "doorway": dict(loc=(3.0, 12.4, 0.0), yaw=0.0, kind="stand"),
    "tyre_sit": dict(loc=(5.6, 8.6, 0.66), yaw=-0.8, kind="sit"),
    "walk_in": dict(loc=(3.0, 18.0, 0.0), yaw=0.0, kind="walk_in", to=(0.5, 5.0, 0.0)),
    "walk_out": dict(loc=(0.5, 5.0, 0.0), yaw=math.pi, kind="walk_out", to=(3.0, 18.0, 0.0)),
}
CAMS = {
    "wide": ((4.5, 0.6, 1.5), (-1.4, 12.5, 1.2), 24),
    "medium": ((1.5, 2.75, 1.09), (0.5, 5.0, 0.64), 40),
    "close": ((1.12, 3.7, 1.21), (0.5, 5.0, 0.91), 50),
}


def tyre(name, loc, C, flat=True, r=0.34, w=0.24):
    x, y, z = loc
    rub = mats.painted("TyreRubber", "#26252b", var=0.12, scale=20, detail_scale=90, bump=0.4, rough=0.85)
    rot = (0, 0, 0) if flat else (math.pi / 2, 0, 0)
    geo.cyl(f"{name}", r, w, (x, y, z + (w / 2 if flat else r)), rub, rot=rot, origin="center", segs=28, coll=C)
    geo.cyl(f"{name}_side", r * 0.62, w + 0.01, (x, y, z + (w / 2 if flat else r)), mats.flat("TyreInner", "#3a3a42", rough=0.7),
            rot=rot, origin="center", segs=24, coll=C)
    geo.cyl(f"{name}_hole", r * 0.45, w + 0.02, (x, y, z + (w / 2 if flat else r)), mats.flat("TyreHole", "#0e0e12", rough=0.9),
            rot=rot, origin="center", segs=20, coll=C)


def drum(name, loc, C, color="#3d6fa8", word="LUBE"):
    x, y, z = loc
    m = mats.painted(f"Drum_{color}", color, var=0.08, bump=0.15, rough=0.5, metal=0.4)
    geo.cyl(name, 0.29, 0.88, (x, y, z), m, segs=24, coll=C)
    for k, zz in enumerate((0.29, 0.59)):
        geo.cyl(f"{name}_rib{k}", 0.3, 0.03, (x, y, z + zz), m, segs=24, coll=C)
    geo.cyl(f"{name}_lid", 0.27, 0.01, (x, y, z + 0.88), mats.flat("DrumLid", "#c9ccd3", metal=0.7, rough=0.35), segs=24, coll=C)
    geo.cyl(f"{name}_bung", 0.035, 0.02, (x + 0.15, y, z + 0.885), mats.flat("Bung", "#2a2a30"), segs=10, coll=C)
    geo.box(f"{name}_label", (0.3, 0.01, 0.2), (x, y - 0.292, z + 0.45), mats.flat("DrumLabel", "#fbf6ee"), coll=C)
    geo.text(f"{name}_word", word, size=0.07, loc=(x, y - 0.3, z + 0.45), mat=mats.flat("DrumInk", "#2a2530"), font=kit.font("Bungee-Regular.ttf"),
             coll=C)
    geo.sphere(f"{name}_drip", 0.25, loc=(x + 0.25, y - 0.25, 0.001), mat=mats.flat("OilDrip", "#3a352f", rough=0.15, alpha=0.6),
               scale=(1.3, 1.0, 0.01), segs=12, rings=6, coll=C)


def tool_chest(name, loc, yaw, C, color="#e2424f", h=1.0, top=True):
    """A rolling tool chest: drawers with chrome pulls, casters, an optional top box with a lid; front faces local -Y."""
    root = geo.empty(name, loc, C)
    m = mats.flat(f"Chest_{color}", color, rough=0.3, coat=0.5, spec=0.6)
    chrome = mats.flat("Chrome", "#c9ced6", rough=0.32, metal=1.0)
    blk = mats.flat("ChestGap", "#1f1d22", rough=0.6)
    ps = [geo.box(f"{name}_body", (1.1, 0.55, h), (0, 0, 0.12 + h / 2), m, bevel=0.02, coll=C)]
    n = 6
    for k in range(n):
        zz = 0.18 + (k + 0.5) * (h - 0.1) / n
        ps.append(geo.box(f"{name}_gap{k}", (1.0, 0.01, 0.012), (0, -0.276, 0.16 + k * (h - 0.1) / n), blk, coll=C))
        ps.append(geo.box(f"{name}_pull{k}", (0.8, 0.03, 0.02), (0, -0.29, zz + 0.04), chrome, coll=C))
    for sx in (-1, 1):
        for sy in (-1, 1):
            ps.append(geo.cyl(f"{name}_caster{sx}{sy}", 0.05, 0.04, (sx * 0.45, sy * 0.2, 0.06), mats.flat("Caster", "#2a2a30"),
                              rot=(math.pi / 2, 0, 0), origin="center", segs=10, coll=C))
    ps.append(geo.box(f"{name}_mat", (1.08, 0.53, 0.02), (0, 0, 0.13 + h), mats.flat("ChestMat", "#2a2a30", rough=0.8), coll=C))
    if top:
        ps.append(geo.box(f"{name}_top", (1.0, 0.48, 0.42), (0, 0.02, 0.35 + h), m, bevel=0.02, coll=C))
        ps.append(geo.box(f"{name}_lid", (1.02, 0.5, 0.06), (0, 0.02, 0.58 + h), m, bevel=0.02, coll=C))
        for k in range(2):
            ps.append(geo.box(f"{name}_tpull{k}", (0.7, 0.03, 0.02), (0, -0.23, 0.25 + h + k * 0.16), chrome, coll=C))
        ps.append(geo.box(f"{name}_badge", (0.3, 0.01, 0.06), (0.25, -0.225, 0.48 + h), mats.flat("Badge", "#fbf6ee"), coll=C))
    ps.append(geo.box(f"{name}_handle", (0.04, 0.5, 0.04), (0.6, 0, 0.1 + h), chrome, coll=C))
    for p_ in ps:
        p_.parent = root
    root.rotation_euler = (0, 0, yaw)
    return root


def poster(name, loc, yaw, lines, C, w=0.9, h=1.2, bg="#ffd05a", fg="#2a2530", sizes=None, art=None):
    """A paper poster on a wall (front faces local -Y): a coloured sheet, our own words, an optional simple picture."""
    root = geo.empty(name, loc, C)
    ps = [geo.box(f"{name}_sheet", (w, 0.01, h), (0, 0, 0), mats.flat(f"Poster_{bg}", bg, rough=0.8), coll=C)]
    f = kit.font("Bungee-Regular.ttf")
    sizes = sizes or [0.11] * len(lines)
    z = h / 2 - 0.15
    for k, (t, sz) in enumerate(zip(lines, sizes)):
        ps.append(geo.text(f"{name}_t{k}", t, size=sz, loc=(0, -0.012, z), mat=mats.flat(f"PosterInk_{fg}", fg), font=f, coll=C))
        z -= sz * 1.25
    if art == "car":
        ps.append(geo.box(f"{name}_cb", (w * 0.6, 0.012, h * 0.12), (0, -0.012, -h * 0.22), mats.flat("PosterCar", "#5ec8c0"), bevel=0.02, coll=C))
        ps.append(geo.box(f"{name}_ct", (w * 0.35, 0.012, h * 0.08), (-0.02, -0.012, -h * 0.12), mats.flat("PosterCar", "#5ec8c0"), coll=C))
        for s in (-1, 1):
            ps.append(geo.cyl(f"{name}_cw{s}", h * 0.05, 0.014, (s * w * 0.2, -0.012, -h * 0.29), mats.flat("PosterTyre", "#2a2530"),
                              rot=(math.pi / 2, 0, 0), origin="center", segs=16, coll=C))
    elif art == "wrench":
        ps.append(geo.box(f"{name}_wr", (0.05, 0.012, h * 0.42), (0, -0.012, -h * 0.2), mats.flat("PosterWrench", "#c9ccd3"), rot=(0, 0.6, 0),
                          coll=C))
        ps.append(geo.cyl(f"{name}_wh", 0.07, 0.014, (0.13, -0.012, -h * 0.03), mats.flat("PosterWrench", "#c9ccd3"), rot=(math.pi / 2, 0, 0),
                          origin="center", segs=6, coll=C))
    elif art == "palm":
        ps.append(geo.box(f"{name}_pt", (0.04, 0.012, h * 0.4), (0, -0.012, -h * 0.25), mats.flat("PosterTrunk", "#8a5a3c"), coll=C))
        for k in range(5):
            ps.append(geo.box(f"{name}_pf{k}", (0.32, 0.012, 0.05), (0.0, -0.013, -h * 0.05), mats.flat("PosterLeaf", "#3f8f3a"),
                              rot=(0, -0.9 + 0.45 * k, 0), coll=C))
    for p_ in ps:
        p_.parent = root
    root.rotation_euler = (0, 0, yaw)
    return root


def two_post_lift(name, cx, cy, C, lift=1.75):
    """A two-post lift for a car lying along X: yellow posts at y = cy -/+ 1.55, swing arms under the sills, a top
    beam, a floor cover plate and the yellow safety outline of the bay."""
    yel = mats.painted("LiftYellow", "#ffc93a", var=0.06, rough=0.45)
    steel = mats.flat("LiftSteel", "#5f646c", rough=0.4, metal=0.7)
    for s in (-1, 1):
        y = cy + s * 1.55
        geo.box(f"{name}_post{s}", (0.38, 0.32, 3.9), (cx, y, 1.95), yel, bevel=0.02, coll=C)
        geo.box(f"{name}_base{s}", (0.7, 0.6, 0.04), (cx, y, 0.02), steel, coll=C)
        geo.box(f"{name}_carriage{s}", (0.44, 0.36, 0.5), (cx, y - s * 0.04, lift - 0.15), steel, coll=C)
        for k, dx in enumerate((-1, 1)):
            geo.box(f"{name}_arm{s}{k}", (0.1, 1.0, 0.08), (cx + dx * 0.55, y - s * 0.55, lift - 0.3), steel,
                    rot=(0, 0, dx * s * 0.6), coll=C)
            geo.cyl(f"{name}_pad{s}{k}", 0.08, 0.1, (cx + dx * 0.9, y - s * 0.95, lift - 0.3), mats.flat("LiftPad", "#2a2a30"), segs=12, coll=C)
    geo.box(f"{name}_ctrl", (0.12, 0.18, 0.25), (cx + 0.25, cy - 1.55, 1.2), mats.flat("LiftCtrl", "#2a2a30"), coll=C)
    geo.box(f"{name}_top", (0.25, 3.4, 0.25), (cx, cy, 3.95), yel, coll=C)
    geo.box(f"{name}_cover", (0.3, 2.8, 0.03), (cx, cy, 0.015), steel, coll=C)
    yl = mats.flat("SafetyYellow", "#ffc93a", rough=0.7)
    for nm, sz, loc in (("n", (6.0, 0.1, 0.004), (cx, cy + 2.3, 0.003)), ("s", (6.0, 0.1, 0.004), (cx, cy - 2.3, 0.003)),
                        ("w", (0.1, 4.6, 0.004), (cx - 3.0, cy, 0.003)), ("e", (0.1, 4.6, 0.004), (cx + 3.0, cy, 0.003))):
        geo.box(f"{name}_line{nm}", sz, loc, yl, coll=C)


def build(sc, time="day"):
    C = geo.collection("Set")
    mats.flat("Chrome", "#c3c8cf", rough=0.5, metal=0.8)     # satin chrome (claims the shared name first: no melted-looking glints)
    rnd = random.Random(97)
    night = time == "night"
    # the bay: floor, walls with the roll-up door opening, ceiling with trusses
    floor = mats.pbr("GarageFloor", "brushed_concrete", tint="#bdb8b0", tint_amt=0.45, scale=3.0)
    geo.box("Floor", (14.4, 13.4, 0.1), (0, 6.5, -0.05), floor, coll=C)
    for k in range(14):
        geo.sphere(f"OilStain{k}", rnd.uniform(0.25, 0.6), loc=(rnd.uniform(-5.5, 5.5), rnd.uniform(1.0, 12.0), 0.002),
                   mat=mats.flat("OilStain", "#4a443c", rough=0.2, alpha=rnd.choice((0.35, 0.5))), scale=(1.4, 1.0, 0.01), segs=14, rings=6,
                   coll=C)
    for k in range(1, 5):                                   # slab joints
        geo.box(f"SlabJ{k}", (14.2, 0.02, 0.003), (0, k * 2.6, 0.002), mats.flat("SlabJoint", "#8a857c"), coll=C)
    geo.box("Drain", (0.8, 0.25, 0.004), (2.7, 8.6, 0.003), mats.patterned("DrainGrate", "#5a5f66", pattern="tiles", scale=0.04,
                                                                          line="#151518", mortar=0.3), coll=C)
    wall = mats.patterned("BlockWall", "#e9e2d4", pattern="tiles", scale=0.4, line="#b8ae9c", var=0.06, mortar=0.025)
    wall_lo = mats.painted("WallLow", "#5ec8c0", var=0.06, bump=0.1)
    # left wall with a row of high clerestory windows (the low sun streams in by day and at golden hour)
    geo.box("WallL", (0.2, 13.4, 3.4), (-7.1, 6.5, 1.7), wall, coll=C)
    geo.box("WallLTop", (0.2, 13.4, 0.5), (-7.1, 6.5, H - 0.25), wall, coll=C)
    win_y = ((1.4, 3.4), (4.4, 6.4), (7.4, 9.4), (10.4, 12.4))
    edges = [-0.2] + [v for w_ in win_y for v in w_] + [13.2]
    for k in range(0, len(edges), 2):
        geo.box(f"WallLPier{k}", (0.2, edges[k + 1] - edges[k], 1.1), (-7.1, (edges[k] + edges[k + 1]) / 2, 3.95), wall, coll=C)
    sky = "#2a3560" if night else None
    for k, (ya, yb) in enumerate(win_y):
        g = geo.box(f"Clerestory{k}", (0.03, yb - ya, 1.1), (-7.05, (ya + yb) / 2, 3.95),
                    mats.flat(f"ClereGlass{night}", "#9fc8e0" if not night else "#20284a", rough=0.05, alpha=0.25 if not night else 0.9),
                    coll=C)
        g.visible_shadow = False
        for j in range(3):
            geo.box(f"ClereMull{k}{j}", (0.06, 0.05, 1.1), (-7.03, ya + (j + 1) * (yb - ya) / 4, 3.95), mats.flat("Mullion", "#6b7078", metal=0.5),
                    coll=C)
    geo.box("WallR", (0.2, 13.4, H), (7.1, 6.5, H / 2), wall, coll=C)
    geo.box("WallF", (14.4, 0.2, H), (0, -0.1, H / 2), wall, coll=C)
    x0, x1, dh = DOOR
    geo.box("WallBL", (x0 + 7.2, 0.25, H), ((x0 - 7.2) / 2, 13.1, H / 2), wall, coll=C)
    geo.box("WallBR", (7.2 - x1, 0.25, H), ((x1 + 7.2) / 2, 13.1, H / 2), wall, coll=C)
    geo.box("WallBTop", (x1 - x0, 0.25, H - dh), ((x0 + x1) / 2, 13.1, dh + (H - dh) / 2), wall, coll=C)
    for nm, sz, loc in (("L", (0.06, 13.0, 1.1), (-6.97, 6.5, 0.55)), ("R", (0.06, 13.0, 1.1), (6.97, 6.5, 0.55)),
                        ("BL", (x0 + 7.0, 0.06, 1.1), ((x0 - 7.0) / 2, 12.95, 0.55)), ("BR", (7.0 - x1, 0.06, 1.1), ((x1 + 7.0) / 2, 12.95, 0.55))):
        geo.box(f"Wainscot{nm}", sz, loc, wall_lo, coll=C)
    geo.box("Ceiling", (14.4, 13.4, 0.12), (0, 6.5, H + 0.06), mats.painted("GarCeil", "#d9d6cf", var=0.05), coll=C)
    truss = mats.flat("Truss", "#6b7078", rough=0.5, metal=0.6)
    for k in range(5):
        y = 1.3 + k * 2.6
        geo.box(f"Truss{k}", (14.0, 0.12, 0.3), (0, y, H - 0.2), truss, coll=C)
        for j in range(8):
            geo.box(f"TrussW{k}{j}", (0.05, 0.05, 0.42), (-6.1 + j * 1.75, y, H - 0.45), truss, rot=(0, 0.7 if j % 2 else -0.7, 0), coll=C)
        geo.box(f"TrussB{k}", (14.0, 0.08, 0.08), (0, y, H - 0.7), truss, coll=C)
    # the roll-up door: drum housing, the last slats showing, side tracks, a weather seal
    shutter = mats.pbr("ShutterPBR", "painted_metal_shutter", tint="#dfe4e8", tint_amt=0.5, scale=1.5)
    geo.cyl("DoorDrum", 0.42, x1 - x0 + 0.4, ((x0 + x1) / 2, 12.7, dh + 0.35), shutter, rot=(0, math.pi / 2, 0), origin="center", segs=24,
            coll=C)
    geo.box("DoorSlats", (x1 - x0, 0.06, 0.5), ((x0 + x1) / 2, 12.85, dh - 0.25), shutter, coll=C)
    geo.box("DoorBar", (x1 - x0, 0.1, 0.08), ((x0 + x1) / 2, 12.85, dh - 0.52), mats.flat("DoorBar", "#3a3d45", metal=0.6), coll=C)
    for x in (x0, x1):
        geo.box(f"DoorTrack{x}", (0.1, 0.15, dh), (x, 12.9, dh / 2), mats.flat("DoorTrack", "#8a8f96", metal=0.7), coll=C)
    geo.box("DoorPull", (0.03, 0.03, 1.3), (x0 + 0.3, 12.85, dh - 1.2), mats.flat("Rope", "#d8c49a", rough=0.9), coll=C)
    # outside the door: the sunny street (apron, sidewalk, road, a deco building across, a palm, a car)
    geo.box("Apron", (8.0, 3.0, 0.1), ((x0 + x1) / 2, 14.7, -0.05), mats.pbr("ApronPBR", "concrete_floor_01", tint="#e3ddd2", tint_amt=0.4,
                                                                               scale=2.8), coll=C)
    kit.sidewalk("GarWalk", -40, 40, 16.2, 18.4, coll=C, color="#e3d6c4")
    kit.road("GarRoad", -40, 40, 18.4, 26.0, coll=C)
    kit.sidewalk("GarWalkFar", -40, 40, 26.0, 28.0, coll=C, color="#e3d6c4")
    kit.deco_building("Across0", (-6.0, 28.0, 0.0), (11.0, 8.0, 10.0), wall="#f6c9b0", accent="#5ec8c0", floors=3, coll=C, seed=21,
                      fin_text="SOL")
    kit.deco_building("Across1", (5.6, 28.0, 0.0), (10.0, 8.0, 12.0), wall="#cfe8e0", accent="#ff8fa3", floors=3, coll=C, seed=22)
    kit.palm("OutPalm", (4.6, 17.4, 0.15), h=7.5, seed=7, coll=C)
    kit.palm("OutPalm2", (-1.0, 27.2, 0.15), h=8.0, seed=8, coll=C)
    kit.car("OutCar", (1.5, 20.4, 0.0), math.pi, "#ffd05a", "convertible", C, plate="SUN 707")
    kit.lamp_post("OutLamp", (0.6, 17.6, 0.15), h=4.8, coll=C, arm=0.9, yaw=math.pi / 2)
    setkit.lamp_glow((0.6, 18.5, 4.7), time, "OutLampL", energy=250, coll=C)
    kit.hydrant("OutHydrant", (5.8, 17.0, 0.15), coll=C)
    kit.skyline("GarFar", -80, 80, 70, coll=C, seed=61, hmin=10, hmax=30)
    kit.sign_board("ShopSign", (-3.85, 12.9, 3.0), ["GREASE PALM AUTO"], w=5.4, h=1.05, bg="#ff6f91", fg="#fbf6ee", coll=C,
                   posts=False, sizes=[0.6])
    sign_lit = mats.flat(f"SignLamp{time}", "#fff6e6", emission="#fff0d8", estr={"night": 5.0, "golden": 3.0}.get(time, 2.0))
    geo.box("ShopSignLamp", (5.0, 0.12, 0.06), (-3.85, 12.6, 4.15), sign_lit, coll=C)
    geo.box("ShopSignHood", (5.2, 0.3, 0.05), (-3.85, 12.72, 4.2), mats.flat("TubeHood", "#c9ccd3", metal=0.5), coll=C)
    # the car up on the lift + the lift; tools under it
    LX, LY, LZ = -2.7, 7.0, 1.75
    two_post_lift("Lift", LX, LY, C, lift=LZ)
    kit.car("LiftCar", (LX, LY, LZ - 0.25), 0.0, "#7fd3c7", "sedan", C, plate="FIX 042")
    geo.cyl("OilPan", 0.35, 0.08, (LX + 1.0, LY, 0.0), mats.flat("OilPan", "#2a2a30", metal=0.5), r2=0.4, segs=20, coll=C)
    geo.cyl("OilPanOil", 0.33, 0.01, (LX + 1.0, LY, 0.06), mats.flat("Oil", "#3a2a18", rough=0.05), segs=20, coll=C)
    for k, (x, y) in enumerate(((LX - 1.6, LY - 0.6), (LX + 1.8, LY + 0.7))):
        geo.cyl(f"JackStand{k}", 0.15, 0.6, (x, y, 0.0), mats.flat("JackStand", "#e2424f"), r2=0.05, segs=4, coll=C)
    geo.box("Creeper", (0.5, 1.1, 0.06), (LX + 0.6, LY - 0.4, 0.12), mats.flat("Creeper", "#2f5d55", rough=0.5), bevel=0.02, coll=C)
    for sx in (-1, 1):
        for sy in (-1, 1):
            geo.sphere(f"CreeperW{sx}{sy}", 0.04, loc=(LX + 0.6 + sx * 0.2, LY - 0.4 + sy * 0.45, 0.04), mat=mats.flat("Caster", "#2a2a30"), coll=C)
    geo.box("FloorJack", (0.35, 1.2, 0.15), (-0.6, 4.3, 0.1), mats.flat("FloorJack", "#e2424f", rough=0.4), rot=(0, 0, 0.3), coll=C)
    geo.cyl("FloorJackH", 0.02, 1.2, (-0.35, 3.7, 0.15), mats.flat("Chrome", "#c9ced6", metal=1.0, rough=0.3), rot=(0.9, 0, 0.3), segs=8, coll=C)
    # right wall: tool chests, tyre stacks, oil drums, a compressor
    tool_chest("ChestA", (6.3, 3.6, 0.0), math.pi / 2, C, color="#e2424f")
    tool_chest("ChestB", (6.3, 5.0, 0.0), math.pi / 2, C, color="#2fa89a", h=0.9, top=False)
    tool_chest("ChestC", (3.6, 4.2, 0.0), 0.35, C, color="#e2424f", h=0.85, top=False)
    for k in range(5):
        tyre(f"TyreA{k}", (5.9, 8.4, 0.24 * k), C)
    for k in range(3):
        tyre(f"TyreB{k}", (6.4, 9.3, 0.24 * k), C)
    tyre("TyreLean", (5.2, 9.6, 0.0), C, flat=False)
    for k, (x, y, col, wd) in enumerate(((6.4, 10.8, "#3d6fa8", "LUBE"), (5.8, 11.3, "#ffd05a", "COOLANT"), (6.5, 11.7, "#e2424f", "LUBE"),
                                         (-6.4, 1.8, "#3d6fa8", "WASTE OIL"))):
        drum(f"Drum{k}", (x, y, 0.0), C, color=col, word=wd)
    geo.cyl("Compressor", 0.3, 1.2, (6.4, 7.0, 0.42), mats.flat("Compressor", "#e2424f", rough=0.35, coat=0.4), rot=(math.pi / 2, 0, 0),
            origin="center", segs=20, coll=C)
    geo.box("CompMotor", (0.4, 0.35, 0.3), (6.4, 7.0, 0.88), mats.flat("CompMotor", "#2a2a30", metal=0.4), coll=C)
    geo.tube("AirHose", [(6.2 + 0.25 * math.cos(a), 7.0 + 0.25 * math.sin(a), 1.9 + 0.01 * a) for a in [i * 0.5 for i in range(30)]], 0.015,
             mats.flat("AirHoseM", "#ffd05a"), C)
    # back-left: the workbench with a pegboard, a vise, a lamp, a radio, coffee
    bench_top = mats.pbr("BenchTop", "wood_planks", tint="#a07a52", tint_amt=0.4, scale=0.9)
    geo.box("BenchTop", (3.6, 0.8, 0.08), (-4.6, 12.4, 0.92), bench_top, coll=C)
    geo.box("BenchShelf", (3.5, 0.7, 0.04), (-4.6, 12.45, 0.25), bench_top, coll=C)
    for sx in (-1, 1):
        geo.box(f"BenchLeg{sx}", (0.08, 0.7, 0.9), (-4.6 + sx * 1.7, 12.45, 0.45), mats.flat("BenchLeg", "#3a3d45", metal=0.5), coll=C)
    peg = mats.patterned("Pegboard", "#c9a878", pattern="tiles", scale=0.05, line="#5a4630", mortar=0.12, var=0.04)
    geo.box("Pegboard", (3.4, 0.04, 1.4), (-4.6, 12.95, 1.85), peg, coll=C)
    tool = mats.flat("ToolSteel", "#c9ced6", rough=0.3, metal=1.0)
    red = mats.flat("ToolRed", "#e2424f", rough=0.4)
    for k in range(7):                                       # wrenches in a row, a hammer, screwdrivers, pliers
        geo.box(f"Wrench{k}", (0.03, 0.02, 0.18 + 0.03 * k), (-5.9 + k * 0.12, 12.92, 2.2), tool, coll=C)
    geo.box("HammerH", (0.03, 0.02, 0.35), (-4.8, 12.92, 2.05), mats.flat("Wood", "#a07a52"), coll=C)
    geo.box("HammerHead", (0.16, 0.03, 0.05), (-4.8, 12.91, 2.24), tool, coll=C)
    for k in range(5):
        geo.box(f"Screwdr{k}", (0.025, 0.02, 0.24), (-4.3 + k * 0.1, 12.92, 2.05), tool, coll=C)
        geo.box(f"ScrewdrH{k}", (0.04, 0.03, 0.1), (-4.3 + k * 0.1, 12.91, 2.2), red if k % 2 else mats.flat("ToolYel", "#ffd05a"), coll=C)
    for k in range(3):
        geo.box(f"Saw{k}", (0.5, 0.02, 0.1), (-3.5, 12.92, 2.35 - 0.2 * k), tool, coll=C)
    geo.box("Vise", (0.22, 0.3, 0.18), (-3.1, 12.2, 1.05), mats.flat("Vise", "#3d6fa8", metal=0.4), coll=C)
    props.cc0("boombox", (-5.6, 12.3, 0.96), rot=(0, 0, 0.1), coll=C)
    geo.cyl("Mug", 0.045, 0.1, (-4.9, 12.15, 0.96), mats.flat("Mug", "#ff8fa3"), segs=12, coll=C)
    geo.box("Rags", (0.3, 0.25, 0.08), (-4.2, 12.2, 1.0), mats.flat("Rag", "#e2424f", rough=0.95), rot=(0, 0, 0.3), coll=C)
    geo.cyl("BenchLamp", 0.15, 0.12, (-3.6, 12.6, 1.9), mats.flat("BenchLamp", "#2f5d55"), r2=0.05, rot=(0.4, 0, 0), segs=14, coll=C)
    # left wall: steel shelves of parts boxes, a tyre rack, a fire extinguisher, a clock, the office door
    for k, y in enumerate((2.6, 4.6)):
        props.cc0("steel_frame_shelves_01", (-6.65, y, 0.0), rot=(0, 0, math.pi / 2), coll=C)
    for k in range(6):
        props.cc0("cardboard_box_01", (-6.6, 2.2 + k * 0.6, 0.0 if k < 3 else 0.42), rot=(0, 0, 0.1 * k), coll=C, scale=0.8)
    for k in range(6):
        tyre(f"TyreRack{k}", (-6.7, 8.2 + k * 0.42, 0.0), C, flat=False)
    geo.box("TyreRackBar", (0.08, 2.8, 0.08), (-6.85, 9.25, 0.8), mats.flat("RackBar", "#3a3d45", metal=0.6), coll=C)
    geo.cyl("Extinguisher", 0.08, 0.5, (-6.9, 6.9, 0.9), mats.flat("Extinguisher", "#e2424f", rough=0.3, coat=0.5), segs=14, coll=C)
    geo.cyl("Clock", 0.25, 0.04, (-6.98, 6.9, 3.4), mats.flat("ClockFace", "#fbf6ee"), rot=(0, math.pi / 2, 0), origin="center", segs=28, coll=C)
    geo.box("ClockHand", (0.01, 0.02, 0.18), (-6.95, 6.9, 3.46), mats.flat("ClockInk", "#2a2530"), rot=(0.6, 0, 0), coll=C)
    geo.box("OfficeDoor", (0.08, 1.0, 2.1), (-6.97, 11.2, 1.05), mats.painted("OfficeDoor", "#ff8fa3", var=0.05), coll=C)
    geo.box("OfficeWin", (0.06, 0.5, 0.5), (-6.93, 11.2, 1.6), mats.flat("OfficeGlass", "#2b4b66", rough=0.05, emission="#fff0d0", estr=0.6), coll=C)
    # posters with our own words (back wall, right wall, left wall)
    poster("PosterA", (-1.6, 12.95, 2.3), 0.0, ["OIL CHANGE", "$19", "DRIVE-IN"], C, bg="#ffd05a", fg="#e2424f", sizes=[0.13, 0.28, 0.1], art="wrench")
    poster("PosterB", (6.95, 7.5, 3.35), -math.pi / 2, ["BRAKES", "TIRES", "TUNE-UPS"], C, w=1.1, h=0.9, bg="#5ec8c0", fg="#fbf6ee", sizes=[0.14, 0.14, 0.14])
    poster("PosterC", (6.95, 5.6, 2.8), -math.pi / 2, ["SUNNY", "SPEED", "CLUB"], C, w=1.0, h=1.3, bg="#ff8fa3", fg="#2a2530",
           sizes=[0.15, 0.15, 0.15], art="car")
    poster("PosterD", (6.95, 9.4, 2.8), -math.pi / 2, ["NO SMOKING", "NEAR THE", "DRUMS"], C, w=1.0, h=0.7, bg="#fbf6ee", fg="#e2424f",
           sizes=[0.12, 0.1, 0.1])
    poster("PosterE", (-6.95, 4.0, 3.2), math.pi / 2, ["CALENDAR", "PALM PARTS CO", "JULY"], C, w=0.9, h=1.2, bg="#fbf6ee", fg="#2f5d55",
           sizes=[0.1, 0.07, 0.14], art="palm")
    poster("PosterF", (-0.2, 12.95, 2.4), 0.0, ["WE FIX", "WHAT YOUR", "COUSIN DID"], C, w=0.9, h=0.8, bg="#c8f07a", fg="#2a2530",
           sizes=[0.12, 0.09, 0.09])
    poster("PosterG", (6.95, 2.4, 2.4), -math.pi / 2, ["CASH ONLY", "TUESDAYS"], C, w=0.8, h=0.55, bg="#7fd3ff", fg="#203a5a", sizes=[0.1, 0.1])
    on = time in ("night", "golden")
    neon = mats.flat("NeonOpen", "#ff3f7a", emission="#ff3f7a", estr=10.0 if night else 3.0)
    geo.text("NeonOpen", "OPEN", size=0.35, loc=(5.9, 12.93, 2.7), rot=(math.pi / 2, 0, 0), mat=neon, font=kit.font("Bungee-Regular.ttf"), coll=C)
    # the medium's floor: a creeper with tools on it, an oil-stain decal, a drip tray
    geo.box("CreeperB", (0.5, 1.0, 0.06), (1.75, 6.6, 0.12), mats.flat("CreeperB", "#e2424f", rough=0.5), bevel=0.02, rot=(0, 0, 0.4), coll=C)
    for sx in (-1, 1):
        for sy in (-1, 1):
            geo.sphere(f"CreeperBW{sx}{sy}", 0.04, loc=(1.75 + sx * 0.2, 6.6 + sy * 0.4, 0.04), mat=mats.flat("Caster", "#2a2a30"), coll=C)
    for k in range(3):
        geo.box(f"CreeperTool{k}", (0.03, 0.26, 0.02), (1.65 + 0.1 * k, 6.5 + 0.05 * k, 0.165), mats.flat("ToolSteel", "#c9ced6", metal=1.0, rough=0.3),
                rot=(0, 0, 0.4 + 0.3 * k), coll=C)
    geo.box("CreeperRag", (0.25, 0.25, 0.03), (1.85, 6.85, 0.165), mats.flat("Rag2", "#7fd3ff", rough=0.95), rot=(0, 0, 0.2), coll=C)
    geo.sphere("HeroStain", 0.55, loc=(0.2, 6.1, 0.002), mat=mats.flat("OilStain", "#4a443c", rough=0.2, alpha=0.5), scale=(1.5, 1.0, 0.01),
               segs=16, rings=6, coll=C)
    geo.box("DripTray", (0.6, 0.4, 0.04), (-0.4, 6.4, 0.02), mats.flat("DripTray", "#3a3d45", metal=0.5), coll=C)
    # foreground clutter (the wide's bottom + around the main spot): a rolling stool, a parts cart, cones, a bucket
    props.cc0("metal_stool_01", (1.6, 6.2, 0.0), coll=C)
    cart = mats.flat("PartsCart", "#3d6fa8", rough=0.4, metal=0.4)
    for k, zz in enumerate((0.25, 0.85)):
        geo.box(f"CartTray{k}", (0.8, 0.5, 0.05), (4.6, 6.4, zz), cart, coll=C)
    for sx in (-1, 1):
        for sy in (-1, 1):
            geo.cyl(f"CartPost{sx}{sy}", 0.015, 0.85, (4.6 + sx * 0.37, 6.4 + sy * 0.22, 0.05), cart, segs=6, coll=C)
    for k in range(4):
        geo.cyl(f"OilBottle{k}", 0.05, 0.22, (4.35 + 0.15 * k, 6.35, 0.88), mats.flat(f"OilBottle{k % 2}", ("#ffd05a", "#e2424f")[k % 2], rough=0.3),
                segs=10, coll=C)
    geo.box("CartRag", (0.3, 0.3, 0.05), (4.5, 6.45, 0.29), mats.flat("Rag2", "#7fd3ff", rough=0.95), coll=C)
    for k, (x, y) in enumerate(((0.6, 1.0), (1.0, 10.6))):
        geo.cyl(f"GarCone{k}", 0.16, 0.5, (x, y, 0.0), mats.flat("Cone", "#ff7a3a", rough=0.5), r2=0.03, segs=16, coll=C)
        geo.cyl(f"GarConeB{k}", 0.1, 0.07, (x, y, 0.25), mats.flat("ConeBand", "#fbf6ee", rough=0.5), r2=0.075, segs=16, coll=C)
    props.cc0("wooden_bucket_01", (4.2, 2.7, 0.0), coll=C)
    tyre("FgTyre0", (2.5, 2.6, 0.0), C)
    tyre("FgTyre1", (3.6, 2.3, 0.0), C)
    tyre("FgTyre2", (3.6, 2.3, 0.24), C)
    drum("FgDrum", (1.2, 1.5, 0.0), C, color="#2fa89a", word="GEAR OIL")
    geo.box("FgToolbox", (0.55, 0.28, 0.25), (2.1, 2.3, 0.125), mats.flat("FgToolbox", "#e2424f", rough=0.35, coat=0.4), bevel=0.02, coll=C)
    geo.box("FgToolboxTray", (0.5, 0.24, 0.04), (2.1, 2.3, 0.27), mats.flat("Chrome", "#c9ced6", metal=1.0, rough=0.3), coll=C)
    for k in range(4):
        geo.box(f"FgSpanner{k}", (0.03, 0.22, 0.015), (1.7 + 0.1 * k, 1.9 + 0.05 * k, 0.01), mats.flat("ToolSteel", "#c9ced6", metal=1.0, rough=0.3),
                rot=(0, 0, 0.4 * k), coll=C)
    geo.tube("FgHose", [(4.6, 0.8, 0.02), (3.6, 1.1, 0.02), (2.9, 2.6, 0.02), (1.6, 3.3, 0.02), (0.6, 3.0, 0.02)], 0.02,
             mats.flat("AirHoseM", "#ffd05a"), C)
    props.cc0("plastic_crate_01", (5.6, 1.6, 0.0), rot=(0, 0, 0.3), coll=C)
    props.cc0("metal_trash_can", (-0.8, 12.3, 0.0), coll=C)
    # ceiling tubes (practicals) + the interior fills; a sun patch through the door by day
    tube = mats.flat("GarTube", "#ffffff", emission="#f4fbff", estr=8.0)
    for i, x in enumerate((-4.0, 0.0, 4.0)):
        for j, y in enumerate((2.6, 7.8)):
            off = night and j == 1                            # after hours: the back row is switched off
            geo.box(f"Tube{i}{j}", (0.16, 1.8, 0.05), (x, y, H - 0.75), mats.flat("GarTubeOff", "#d9dde0") if off else tube, coll=C)
            geo.box(f"TubeHood{i}{j}", (0.3, 1.9, 0.06), (x, y, H - 0.71), mats.flat("TubeHood", "#c9ccd3", metal=0.5), coll=C)
            for s in (-0.7, 0.7):
                geo.cyl(f"TubeChain{i}{j}{s}", 0.006, 0.6, (x, y + s, H - 0.7), truss, segs=4, coll=C)
    lt = bpy.data.lights.new("GarFill", "AREA")
    lt.energy = {"night": 80, "golden": 380}.get(time, 1100)
    lt.size, lt.size_y = 11, 10
    lt.color = (1.0, 0.97, 0.92)
    ob = bpy.data.objects.new("GarFill", lt)
    ob.location = (0, 6.0, H - 0.8)
    C.objects.link(ob)
    setkit.point_light("MainFill", (2.4, 3.6, 2.6), energy=25 if night else 110, color=(1.0, 0.95, 0.88), coll=C)
    setkit.point_light("BenchFill", (-4.0, 11.0, 2.2), energy=80, color=(1.0, 0.9, 0.78), coll=C)
    # a trouble light hanging under the lifted car (warm pool of light, strongest at night)
    geo.tube("TroubleCord", [(LX + 0.6, LY - 0.4, LZ - 0.2), (LX + 0.7, LY - 0.5, 1.2), (LX + 0.75, LY - 0.45, 0.95)], 0.008,
             mats.flat("Cord", "#ff9b3a"), C)
    geo.cyl("TroubleCage", 0.06, 0.26, (LX + 0.75, LY - 0.45, 0.7), mats.flat("TroubleLamp", "#fff3d0", emission="#ffcf8a", estr=6.0),
            segs=10, coll=C)
    setkit.point_light("TroubleLight", (LX + 0.75, LY - 0.45, 0.9), energy=220 if night else 40, color=(1.0, 0.7, 0.4), coll=C)
    if time == "golden":                                 # the low sun through the gap across the street: a long warm patch
        import core as _core
        sp = bpy.data.lights.new("DoorSun", "SPOT")
        sp.energy = 26000
        sp.color = (1.0, 0.55, 0.25)
        sp.spot_size = 0.36
        sp.spot_blend = 0.12
        sp.shadow_soft_size = 0.05
        spo = bpy.data.objects.new("DoorSun", sp)
        spo.location = (2.6, 17.5, 3.0)
        C.objects.link(spo)
        _core.look_at(spo, (0.3, 6.3, 0.0))
    if night:
        setkit.point_light("NeonGlow", (5.9, 12.4, 2.7), energy=70, color=(1.0, 0.3, 0.5), coll=C)
        setkit.point_light("NeonRim", (1.7, 6.8, 1.9), energy=30, color=(1.0, 0.35, 0.6), coll=C)     # the neon's pink spill on the hero
        dl = bpy.data.lights.new("DoorNight", "AREA")                       # cool blue spill from the dark street through the door
        dl.energy = 260
        dl.shape = "RECTANGLE"
        dl.size, dl.size_y = 5.0, 3.4
        dl.color = (0.45, 0.6, 1.0)
        dob = bpy.data.objects.new("DoorNight", dl)
        dob.location = (3.0, 12.7, 1.9)
        dob.rotation_euler = (math.pi / 2, 0, 0)                            # faces -Y, into the bay
        C.objects.link(dob)
    for o in C.objects:
        if o.type == "LIGHT" and o.name not in ("GarFill", "DoorSun"):
            o.data.use_shadow = False
    return {}
