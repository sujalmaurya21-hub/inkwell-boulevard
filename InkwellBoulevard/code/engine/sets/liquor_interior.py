# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Mr Miro
"""Inside the Lucky Pelican by day: counter + register on the left, aisles of shelves, lit coolers at the back,
ceiling tubes, front windows (y = 0) with the sunny street outside and posters. Room x in [-6, 6], y in [0, 8]."""
import math
import random

import bpy

import geo
import kit
import mats
import props
import bottles


def build(sc):
    C = geo.collection("Set")
    rnd = random.Random(3)
    floor = mats.painted("ShopTile", "#efe6d6", var=0.08, scale=6, detail_scale=40, bump=0.06, rough=0.5)
    geo.box("Floor", (12.4, 8.4, 0.1), (0, 4, -0.05), floor, coll=C)
    # checker accents on the floor tiles
    acc = mats.flat("TileMint", "#8ed8c8", rough=0.5)
    for i in range(-6, 6):
        for j in range(0, 8):
            if (i + j) % 2 == 0:
                geo.box(f"Tile{i}_{j}", (0.98, 0.98, 0.004), (i + 0.5, j + 0.5, 0.002), acc, coll=C)
    wall = mats.pbr("ShopWallPBR", "plastered_wall_04", tint="#f6dccb", tint_amt=0.75, scale=2.5)
    geo.box("WallBack", (12.4, 0.2, 3.4), (0, 8.1, 1.7), wall, coll=C)
    geo.box("WallL", (0.2, 8.4, 3.4), (-6.1, 4, 1.7), wall, coll=C)
    geo.box("WallR", (0.2, 8.4, 3.4), (6.1, 4, 1.7), wall, coll=C)
    geo.box("Ceiling", (12.4, 8.4, 0.12), (0, 4, 3.45), mats.painted("ShopCeil", "#f3efe6", var=0.05), coll=C)
    tbar = mats.flat("CeilTBar", "#d9d4ca", rough=0.5, metal=0.2)
    for k in range(21):
        geo.box(f"TBarX{k}", (0.025, 8.3, 0.02), (-6.0 + k * 0.6, 4.0, 3.385), tbar, coll=C)
    for k in range(14):
        geo.box(f"TBarY{k}", (12.3, 0.025, 0.02), (0.0, 0.1 + k * 0.6, 3.385), tbar, coll=C)
    stain = mats.flat("CeilStain", "#e2d8c2", rough=0.9)
    for k, (tx, ty) in enumerate(((-3.3, 2.5), (1.5, 5.5), (4.2, 1.3), (-0.9, 6.7))):
        geo.box(f"CeilTileStain{k}", (0.56, 0.56, 0.005), (tx, ty, 3.388), stain, coll=C)
    vent = mats.flat("CeilVent", "#c8ccd0", rough=0.45, metal=0.5)
    for k, (tx, ty) in enumerate(((-2.1, 3.7), (2.7, 4.9))):
        geo.box(f"CeilVent{k}", (0.56, 0.56, 0.02), (tx, ty, 3.385), vent, coll=C)
        for j in range(5):
            geo.box(f"CeilVentSlat{k}_{j}", (0.5, 0.02, 0.012), (tx, ty - 0.2 + j * 0.1, 3.372), tbar, coll=C)
    # front wall with windows and the door (y = 0)
    for nm, (x0, x1) in (("FWa", (-6.2, -5.4)), ("FWb", (-1.6, -0.6)), ("FWc", (2.6, 3.0)), ("FWd", (5.6, 6.2))):
        geo.box(nm, (x1 - x0, 0.25, 3.4), ((x0 + x1) / 2, 0, 1.7), wall, coll=C)
    geo.box("FWtop", (12.4, 0.25, 0.9), (0, 0, 2.95), wall, coll=C)
    geo.box("FWlow", (12.4, 0.25, 0.6), (0, 0, 0.3), mats.painted("Kick", "#5cc3b4", var=0.05), coll=C)
    glass = mats.flat("WinGlassTint", "#7f9aa6", rough=0.03, alpha=0.55)
    for nm, (x0, x1) in (("GA", (-5.4, -1.6)), ("GB", (3.0, 5.6))):
        gob = geo.box(nm, (x1 - x0, 0.03, 1.9), ((x0 + x1) / 2, 0.02, 1.55), glass, coll=C)
        gob.visible_shadow = False
    # posters on the glass (inside, reversed words would read wrong: posters face in)
    for i, (x, a, col) in enumerate(((-4.6, "ICE COLD", "#ffd05a"), (-2.4, "SNACKS", "#c8f07a"), (4.3, "2 FOR 5", "#ff9b6a"))):
        geo.box(f"Poster{i}", (0.8, 0.02, 0.7), (x, 0.06, 1.2), mats.flat(f"Poster_{col}", col, rough=0.8), coll=C)
        geo.text(f"PosterT{i}", a, size=0.15, loc=(x, 0.075, 1.2), rot=(math.pi / 2, 0, math.pi), mat=mats.flat("PosterInk", "#24172a"),
                 font=kit.font("Bungee-Regular.ttf"), coll=C)
    # outside: bright street (far facades, palms, a parked car) seen through the windows
    for i, (x, col) in enumerate(((-9, "#bfe8dc"), (-1, "#f5e1a8"), (7, "#e9d4ec"))):
        kit.deco_building(f"Across{i}", (x - 4, -26, 0), (8, 6, 9), wall=col, floors=2, seed=40 + i, corner_round=False,
                          coll=C, face=1)
    kit.road("StreetOut", -40, 40, -16, -6, coll=C)
    kit.sidewalk("WalkOut", -40, 40, -6, -0.2, coll=C)
    kit.palm("OutPalm", (-3.0, -5.2, 0.15), h=7.0, lean=(0.5, -0.3), seed=4, coll=C)
    kit.car("OutCar", (2.0, -8.0, 0), 0.0, "#79d1c3", "sedan", C)
    # counter + register on the left, facing +X (customers stand at x ≈ -2.6)
    ctr = mats.painted("CounterM", "#5cc3b4", var=0.05)
    geo.box("Counter", (1.0, 3.2, 0.7), (-4.0, 3.0, 0.35), ctr, bevel=0.02, coll=C)
    geo.box("CounterTop", (1.15, 3.35, 0.06), (-4.0, 3.0, 0.73), mats.pbr("CounterWood", "wood_planks", tint="#c9a27a", tint_amt=0.35, scale=1.2), coll=C)
    geo.box("Register", (0.45, 0.5, 0.32), (-4.05, 4.2, 0.92), mats.flat("RegisterM", "#3a3946", rough=0.4), bevel=0.03, coll=C)
    geo.box("RegDrawer", (0.12, 0.42, 0.1), (-3.75, 4.2, 0.81), mats.flat("RegDrawer", "#51505e"), coll=C)
    geo.box("RegScreen", (0.05, 0.3, 0.18), (-4.05, 4.2, 1.2), mats.flat("RegScr", "#9fe6c8", emission="#9fe6c8", estr=0.8),
            coll=C)
    for k in range(5):
        col = ("#ff9b6a", "#ffd05a", "#ff6f91", "#7fd3ff", "#c8f07a")[k]
        gy_ = 4.55 + k * 0.14
        geo.box(f"Gum{k}", (0.12, 0.12, 0.07), (-3.65, gy_, 0.795), mats.flat("GumBox", "#c49a63", rough=0.7), coll=C)
        for q in range(4):
            geo.box(f"GumPk{k}{q}", (0.022, 0.1, 0.05), (-3.69 + q * 0.026, gy_, 0.85), mats.flat(f"Snack_{col}", col, rough=0.5),
                    rot=(0.0, -0.25, 0.0), coll=C)
    geo.box("TipJar", (0.14, 0.14, 0.2), (-3.75, 4.35, 0.86), mats.flat("Jar", "#e9f6fb", rough=0.05, alpha=0.5), coll=C)
    # behind the counter: a wall of bottles
    _bottle_wall(C, x=-5.85, y0=1.0, y1=5.2, rot=math.pi / 2, rnd=rnd)
    # aisles of shelves
    for k, x in enumerate((-0.8, 1.6, 4.0)):
        _gondola(C, f"Gon{k}", x, 3.2, 6.2, rnd)
    # coolers at the back wall
    glass = mats.flat("CoolerGlass", "#d8eef6", rough=0.05, spec=0.9, alpha=0.18)
    chrome = mats.flat("CoolerChrome", "#cfd4da", rough=0.25, metal=1.0)
    shelfm = mats.flat("CoolerShelf", "#c9ced4", rough=0.4, metal=0.6)
    for i in range(8):
        x = -4.2 + i * 1.05
        body_m = mats.flat("CoolerBody", "#dfe6ea", rough=0.4)
        geo.box(f"CoolBack{i}", (1.0, 0.06, 2.4), (x, 7.92, 1.2), body_m, coll=C)
        geo.box(f"CoolTop{i}", (1.0, 0.7, 0.14), (x, 7.6, 2.33), body_m, coll=C)
        geo.box(f"CoolBase{i}", (1.0, 0.7, 0.16), (x, 7.6, 0.08), body_m, coll=C)
        for sx in (-1, 1):
            geo.box(f"CoolSide{i}{sx}", (0.05, 0.7, 2.4), (x + sx * 0.475, 7.6, 1.2), body_m, coll=C)
        geo.box(f"CoolLit{i}", (0.86, 0.02, 2.0), (x, 7.88, 1.25), mats.flat("CoolerLight", "#e8fbff", emission="#dff6ff", estr=0.9),
                coll=C)
        geo.box(f"CoolLamp{i}", (0.86, 0.04, 0.03), (x, 7.3, 2.24), mats.flat("CoolerLamp", "#ffffff", emission="#eefbff", estr=4.0),
                coll=C)
        for r in range(5):
            z = 0.28 + r * 0.42
            geo.box(f"CoolShelf{i}_{r}", (0.86, 0.5, 0.015), (x, 7.55, z), shelfm, coll=C)
            kind = (i * 3 + r * 5) % 12
            for c in range(4):
                if (r + i) % 3 == 0:          # a row of cans
                    col = ("#e94f5c", "#ffd05a", "#4fb7e9", "#7ad07a", "#ff9b6a")[(r + c + i) % 5]
                    geo.cyl(f"Can{i}_{r}_{c}", 0.033, 0.12, (x - 0.3 + c * 0.2, 7.42, z + 0.01), mats.flat(f"Can_{col}", col, rough=0.3, metal=0.4),
                            segs=12, coll=C)
                else:
                    bottles.place(kind, (x - 0.3 + c * 0.2, 7.42, z + 0.01), rot_z=math.pi + 0.15 * (c - 1.5), coll=C, scale=0.95,
                                  name=f"CoolB{i}_{r}_{c}")
        geo.box(f"CoolDoor{i}", (0.9, 0.02, 2.14), (x, 7.24, 1.25), glass, coll=C)
        for sx in (-1, 1):
            geo.box(f"CoolFrame{i}{sx}", (0.035, 0.03, 2.16), (x + sx * 0.45, 7.23, 1.25), chrome, coll=C)
        geo.box(f"CoolFrameT{i}", (0.93, 0.03, 0.035), (x, 7.23, 2.32), chrome, coll=C)
        geo.cyl(f"CoolHandle{i}", 0.012, 0.5, (x + 0.36, 7.19, 1.0), chrome, segs=8, coll=C)
    # ceiling dressing: a convex security mirror, a camera dome, promo banners, a flamingo poster
    geo.sphere("SecMirror", 0.32, loc=(-5.7, 0.4, 3.0), mat=mats.flat("Mirror", "#dfe4ea", rough=0.02, metal=1.0), coll=C,
               scale=(0.35, 1.0, 1.0))
    geo.sphere("CamDome", 0.12, loc=(-5.4, 7.6, 3.38), mat=mats.flat("DomeBlack", "#18181c", rough=0.1, spec=0.9), coll=C,
               scale=(1, 1, 0.6))
    for k, (x, y, words, bg, fg) in enumerate(((-2.4, 5.6, ["OPEN", "24 HRS"], "#ff6f91", "#fff6ea"),
                                               (2.6, 2.4, ["ICE COLD", "2 FOR 5"], "#7fd3ff", "#203a5a"))):
        kit.sign_board(f"Banner{k}", (x, y, 2.75), words, w=1.5, h=0.62, bg=bg, fg=fg, coll=C, posts=False,
                       sizes=[0.3, 0.2], face=-1)
        for sx in (-1, 1):
            geo.cyl(f"BannerWire{k}{sx}", 0.004, 0.42, (x + sx * 0.6, y, 3.04), mats.flat("Wire", "#2a2a30"), segs=6, coll=C)
    import os
    pth = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "assets", "tex", "poster_flamingo.png")
    if os.path.exists(pth):
        img_ = bpy.data.images.load(os.path.abspath(pth), check_existing=True)
        geo.plane("FlamingoPoster", 0.8, 1.15, loc=(5.93, 2.4, 1.8), mat=mats.image_mat("FlamingoPosterM", img_, rough=0.7, alpha=False),
                  rot=(math.pi / 2, 0, -math.pi / 2), coll=C)
    # ceiling tubes (practicals)
    for i, x in enumerate((-3.5, 0.5, 4.0)):
        for j, y in enumerate((2.0, 5.0)):
            geo.box(f"Tube{i}{j}", (1.6, 0.16, 0.05), (x, y, 3.37), mats.flat("Tube", "#ffffff", emission="#fff6e6", estr=7.0), coll=C)
    lt = bpy.data.lights.new("ShopFill", "AREA")
    lt.energy = 900
    lt.size, lt.size_y = 10, 6
    lt.color = (1.0, 0.95, 0.86)
    ob = bpy.data.objects.new("ShopFill", lt)
    ob.location = (0, 4, 3.3)
    C.objects.link(ob)
    # hanging aisle signs, product labels, a hot-dog roller on the counter
    for i, (x, word, col) in enumerate(((-0.8, "SNACKS", "#ffd05a"), (1.6, "CANDY", "#ff8fa3"), (4.0, "COLD DRINKS", "#7fd3ff"))):
        geo.box(f"Hang{i}", (1.6, 0.05, 0.42), (x, 4.7, 2.85), mats.flat(f"HangB_{col}", col, rough=0.7), coll=C)
        geo.text(f"HangTf{i}", word, size=0.2, loc=(x, 4.67, 2.85), rot=(math.pi / 2, 0, 0),
                 mat=mats.flat("HangInk", "#24172a"), font=kit.font("Bungee-Regular.ttf"), coll=C)
        geo.text(f"HangTb{i}", word, size=0.2, loc=(x, 4.73, 2.85), rot=(math.pi / 2, 0, math.pi),
                 mat=mats.flat("HangInk", "#24172a"), font=kit.font("Bungee-Regular.ttf"), coll=C)
        for sx in (-0.6, 0.6):
            geo.cyl(f"HangW{i}{sx}", 0.006, 0.4, (x + sx, 4.7, 3.06), mats.flat("Wire", "#1f1d22"), segs=6, coll=C)
    geo.box("Roller", (0.4, 0.3, 0.12), (-4.25, 1.55, 0.8), mats.flat("Steel", "#c9ccd3", rough=0.25, metal=1.0), coll=C)
    # counter clutter (foreground of the close shots): candy jar, gum stand, a bottle display, a cash tray, napkins
    geo.cyl("CandyJar", 0.09, 0.22, (-3.75, 3.95, 0.76), mats.flat("Jar", "#e9f6fb", rough=0.05, alpha=0.5), segs=16, coll=C)
    for k in range(6):
        geo.sphere(f"Candy{k}", 0.025, loc=(-3.75 + 0.03 * (k % 3 - 1), 3.94 + 0.02 * (k // 3 % 2), 0.79 + 0.016 * k),
                   mat=mats.flat(f"Candy{k % 3}", ("#ff6f91", "#ffd05a", "#7fd3ff")[k % 3]), coll=C)
    for k in range(4):
        bottles.place((0, 7, 3, 1)[k], (-3.66 + 0.12 * k, 3.5 + 0.05 * (k % 2), 0.76), rot_z=math.pi / 2 + 0.2 * (k - 1.5), coll=C,
                      name=f"PromoB{k}")
    geo.box("CashTray", (0.3, 0.22, 0.03), (-3.8, 1.75, 0.75), mats.flat("Tray", "#2f3a47", rough=0.4), coll=C)
    geo.box("Napkins", (0.14, 0.14, 0.1), (-3.65, 4.4, 0.78), mats.flat("NapkinW", "#fbf8f2"), coll=C)
    # a sun patch through the open door (a real sun-coloured spot, no fake glow)
    sp = bpy.data.lights.new("DoorSun", "SPOT")
    sp.energy = 1800
    sp.color = (1.0, 0.86, 0.66)
    sp.spot_size = 0.7
    sp.spot_blend = 0.25
    sp.shadow_soft_size = 0.15
    spo = bpy.data.objects.new("DoorSun", sp)
    spo.location = (-4.5, -3.0, 4.0)
    C.objects.link(spo)
    import core as _core
    _core.look_at(spo, (-2.6, 2.6, 0.0))
    # dusty air: the window suns draw visible shafts (reference: light beams through a cell window)
    air = geo.box("StoreAir", (11.8, 7.8, 3.3), (0, 4.0, 1.68), mats.air_volume("StoreAirM", 0.007), coll=C)
    air.hide_viewport = True          # invisible to ray casts (dresser, validator); rendered as volume only
    bpy.context.scene.eevee.volumetric_end = 30.0
    # sun patches through the front windows: crisp-edged warm light on the floor (the shadows stay cool by the ambient)
    for wi, wx in enumerate((-1.2, 1.6, 4.2)):
        ws = bpy.data.lights.new(f"WinSun{wi}", "SPOT")
        ws.energy = 1600
        ws.color = (1.0, 0.88, 0.7)
        ws.spot_size = 0.55
        ws.spot_blend = 0.08
        ws.shadow_soft_size = 0.03
        ws.volume_factor = 7.0            # the shafts read in the dusty air; the room's general haze stays thin
        wo = bpy.data.objects.new(f"WinSun{wi}", ws)
        wo.location = (wx - 1.2, 0.25, 3.2)
        C.objects.link(wo)
        _core.look_at(wo, (wx, 3.0, 0.0))
    for k in range(5):
        geo.cyl(f"HotDog{k}", 0.025, 0.26, (-4.38, 1.45 + k * 0.055, 0.88), mats.flat("Sausage", "#c0563a", rough=0.4),
                rot=(0, math.pi / 2, 0), segs=10, coll=C, origin="center")
    wire = mats.flat("RackWire", "#d8dce2", rough=0.35, metal=0.8)
    hdr = mats.flat("RackRed", "#e2424f", rough=0.5)
    for sx in (-1, 1):
        for sy in (-1, 1):
            geo.cyl(f"ChipPost{sx}{sy}", 0.012, 1.4, (-2.0 + sx * 0.24, 0.6 + sy * 0.18, 0.0), wire, segs=8, coll=C)
    geo.box("ChipHeader", (0.52, 0.4, 0.14), (-2.0, 0.6, 1.42), hdr, bevel=0.02, coll=C)
    for r in range(4):
        geo.box(f"ChipShelf{r}", (0.5, 0.38, 0.012), (-2.0, 0.6, 0.18 + r * 0.3), wire, coll=C)
        for side in (-1, 1):
            for c in range(2):
                col = ("#ffd05a", "#ff9b6a", "#7fd3ff", "#c8f07a", "#ff6f91")[(r + c + (side > 0)) % 5]
                bag_ = geo.box(f"Chip{r}{c}{side}", (0.19, 0.05, 0.25), (-2.1 + c * 0.21, 0.6 + side * 0.14, 0.31 + r * 0.3),
                               mats.flat(f"Pack_{col}", col, rough=0.45, spec=0.6), bevel=0.02, rot=(side * 0.18, 0, 0), coll=C)
                geo.box(f"ChipLab{r}{c}{side}", (0.13, 0.052, 0.07), (-2.1 + c * 0.21, 0.6 + side * 0.143, 0.33 + r * 0.3),
                        mats.flat("PackLabel", "#fff6ea", rough=0.6), rot=(side * 0.18, 0, 0), coll=C)
    # wall sign behind the counter
    geo.box("InSign", (0.1, 2.6, 0.5), (-6.0, 3.0, 2.75), mats.painted("SignMint", "#5cc3b4", var=0.04), coll=C)
    geo.text("InSignT", "LUCKY PELICAN", size=0.26, loc=(-5.94, 3.0, 2.75), rot=(math.pi / 2, 0, -math.pi / 2),
             mat=mats.flat("SignPink", "#ff6f91"), font=kit.font("Bungee-Regular.ttf"), coll=C)
    # security mirror + camera dome, a mop bucket, a stack of boxes
    geo.sphere("SecMirror", 0.25, loc=(5.9, 7.7, 3.0), mat=mats.flat("Mirror", "#dfe8f0", rough=0.02, metal=1.0), coll=C,
               scale=(0.4, 1, 1))
    for k in range(3):
        if props.cc0("cardboard_box_01", (5.3, 1.2 + k * 0.05, k * 0.42), rot=(0, 0, 0.1 * k), coll=C) is None:
            geo.box(f"Box{k}", (0.6, 0.45, 0.4), (5.3, 1.2 + k * 0.05, 0.2 + k * 0.4), mats.painted("Cardboard", "#c49a63", var=0.08),
                    rot=(0, 0, 0.1 * k), coll=C)
    props.cc0("plastic_crate_01", (1.0, 7.0, 0.0), coll=C)
    props.cc0("plastic_crate_01", (1.0, 7.0, 0.32), rot=(0, 0, 0.2), coll=C)
    props.cc0("wine_bottles_01", (-4.1, 3.6, 0.74), coll=C)
    props.cc0("wicker_basket_01", (-1.6, 1.3, 0.0), coll=C)
    # more real stock: steel stock shelves with crates at the back corner, limes and apples on the counter, a ceiling fan
    props.cc0("steel_frame_shelves_01", (5.2, 6.9, 0.0), rot=(0, 0, math.pi), coll=C)
    props.cc0("plastic_crate_02", (4.6, 6.6, 0.0), rot=(0, 0, 0.3), coll=C)
    props.cc0("plastic_crate_03", (4.65, 6.6, 0.33), rot=(0, 0, -0.2), coll=C)
    props.cc0("wooden_bucket_01", (-3.72, 4.15, 0.76), coll=C, scale=0.6)
    for k in range(5):
        props.cc0("food_lime_01", (-3.74 + 0.04 * (k % 3), 4.13 + 0.04 * (k // 3), 0.9 + 0.01 * k), rot=(0.3 * k, 0, k), coll=C)
    for k in range(3):
        props.cc0("food_apple_01", (-3.65 + 0.06 * k, 4.35, 0.76), rot=(0, 0, k), coll=C)
    fan = props.cc0("ceiling_fan", (0.0, 4.0, 3.39), coll=C)
    if fan is not None:
        import ambient
        ambient.spin(fan, "Z", speed=0.22)
    return C


def _bottle_wall(C, x, y0, y1, rot, rnd):
    wood = mats.painted("ShelfWood", "#8a5a3c", var=0.1)
    cols = ["#7a2f2a", "#2f6b3f", "#c9a24a", "#e9e2d0", "#3b4f8f", "#a8372f", "#d98c2f", "#5b2a4a"]
    geo.box("BWBack", (0.1, y1 - y0, 2.4), (x, (y0 + y1) / 2, 1.5), wood, coll=C)
    for row in range(5):
        z = 0.55 + row * 0.45
        geo.box(f"BWShelf{row}", (0.4, y1 - y0, 0.04), (x + 0.2, (y0 + y1) / 2, z), wood, coll=C)
        n = int((y1 - y0) / 0.2)
        kind = rnd.randint(0, 11)
        for b in range(n):
            if rnd.random() < 0.3:
                kind = rnd.randint(0, 11)          # runs of the same product, like a real shelf
            y = y0 + 0.1 + b * 0.2
            bottles.place(kind, (x + 0.2 + rnd.uniform(-0.03, 0.03), y, z + 0.02), rot_z=math.pi / 2 + rnd.uniform(-0.25, 0.25),
                          coll=C, name=f"BW{row}_{b}")
            if rnd.random() < 0.6:                 # a second bottle behind (depth on the shelf)
                bottles.place(kind, (x + 0.08, y + 0.05, z + 0.02), rot_z=math.pi / 2 + rnd.uniform(-0.4, 0.4), coll=C,
                              name=f"BWb{row}_{b}")


def _gondola(C, name, x, y0, y1, rnd):
    frame = mats.flat("GonFrame", "#e9ecef", rough=0.4)
    geo.box(f"{name}_spine", (0.08, y1 - y0, 1.6), (x, (y0 + y1) / 2, 0.8), frame, coll=C)
    cols = ["#ff6f91", "#ffd05a", "#7fd3ff", "#c8f07a", "#ff9b6a", "#b9a5f0", "#f6f1e6"]
    for side in (-1, 1):
        for row in range(4):
            z = 0.15 + row * 0.4
            geo.box(f"{name}_sh{side}{row}", (0.45, y1 - y0, 0.03), (x + side * 0.25, (y0 + y1) / 2, z), frame, coll=C)
            n = int((y1 - y0) / 0.22)
            for k in range(n):
                col = cols[rnd.randint(0, len(cols) - 1)]
                hh = rnd.uniform(0.2, 0.3)
                xx, yy = x + side * 0.27, y0 + 0.12 + k * 0.22
                if (row + k) % 3 == 0:      # snack bags with a label band
                    geo.box(f"{name}_p{side}{row}{k}", (0.14, 0.16, hh), (xx, yy, z + 0.02 + hh / 2),
                            mats.flat(f"Pack_{col}", col, rough=0.6), coll=C)
                    geo.box(f"{name}_pl{side}{row}{k}", (0.145, 0.12, hh * 0.3), (xx, yy, z + 0.02 + hh * 0.55),
                            mats.flat("LabelCream", "#f3ead6", rough=0.6), coll=C)
                else:                        # bottles with a label and a cap
                    kind = (row * 7 + k // 2) % 12
                    for j in (-0.055, 0.055):
                        bottles.place(kind, (xx, yy + j, z + 0.02), rot_z=side * math.pi / 2 + rnd.uniform(-0.3, 0.3), coll=C,
                                      name=f"{name}_b{side}{row}{k}{j}")
