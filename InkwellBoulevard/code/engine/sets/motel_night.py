# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Mr Miro
"""The Sea Spray motel at night: two storeys around a lit pool; a balcony walkway with doors and numbers; loungers,
a side table, palms, a neon sign, string lights, an ice machine; moonlit sky. Pool centre (0, 0); building at y >= 7."""
import math

import bpy

import geo
import kit
import mats
import props


def _point(C, name, loc, energy, color, r=0.2):
    lt = bpy.data.lights.new(name, "POINT")
    lt.energy = energy
    lt.color = color
    lt.shadow_soft_size = r
    o = bpy.data.objects.new(name, lt)
    o.location = loc
    C.objects.link(o)
    return o


def build(sc):
    C = geo.collection("Set")
    wall = mats.pbr("MotelWallPBR", "white_stucco_02", tint="#f3c9b6", tint_amt=0.85, scale=3.0, bump=0.6)
    trim = mats.painted("MotelTrim", "#fdf8ee", var=0.04)
    door = mats.painted("MotelDoor", "#5ec8c0", var=0.05)
    deck = mats.pbr("PoolDeckPBR", "concrete_pavement", tint="#e9dfcd", tint_amt=0.4, scale=2.4)
    geo.box("Deck", (40, 30, 0.1), (0, 2, -0.05), deck, coll=C)
    geo.box("PoolWater", (8.0, 4.4, 0.05), (0, 0, -0.03),
            mats.flat("PoolWater", "#29c9e0", rough=0.05, emission="#2bd7ff", estr=0.9), coll=C)
    for nm, sz, loc in (("PoolN", (8.4, 0.3, 0.12), (0, 2.35, 0.0)), ("PoolS", (8.4, 0.3, 0.12), (0, -2.35, 0.0)),
                        ("PoolE", (0.3, 4.4, 0.12), (4.15, 0, 0.0)), ("PoolW", (0.3, 4.4, 0.12), (-4.15, 0, 0.0))):
        geo.box(nm, sz, loc, mats.flat("PoolEdge", "#f6f3ea", rough=0.5), coll=C)
    pl = bpy.data.lights.new("PoolGlow", "AREA")
    pl.energy = 180
    pl.size, pl.size_y = 7.5, 4.0
    pl.color = (0.4, 0.9, 1.0)
    ob = bpy.data.objects.new("PoolGlow", pl)
    ob.location = (0, 0, 0.05)
    C.objects.link(ob)
    ob.rotation_euler = (0, 0, 0)
    # two-storey block (front face at y = 7)
    geo.box("Block", (30, 5, 6.4), (0, 9.5, 3.2), wall, coll=C)
    geo.box("Walkway", (30, 1.8, 0.2), (0, 6.1, 3.2), mats.pbr("WalkwayPBR", "brushed_concrete", tint="#d9cfe6", tint_amt=0.6,
                                                             scale=2.0), coll=C)
    # life on the balcony outside Nova's door (what her POV looks down onto)
    props.cc0("plastic_monobloc_chair_01", (3.3, 6.35, 3.3), rot=(0, 0, 3.6), coll=C)
    props.cc0("potted_plant_02", (0.6, 6.6, 3.3), coll=C)
    props.cc0("planter_pot_clay", (4.2, 6.7, 3.3), coll=C)
    props.cc0("potted_plant_04", (3.2, 6.65, 3.3), coll=C)
    for i, (dx, col) in enumerate(((-0.25, "#ff6f91"), (-0.1, "#ff6f91"))):
        kit.flipflop(f"BalcFlop{i}", (1.3 + dx, 6.2, 3.31), 0.25 + 0.2 * i, col, C)
    geo.box("BalcTowel", (0.9, 0.04, 0.55), (1.0, 5.22, 4.0), mats.pbr("TowelPBR", "terry_cloth", tint="#ffd05a", tint_amt=0.7,
                                                                      scale=0.6), rot=(0.1, 0, 0), coll=C)
    geo.box("BalcMat", (0.9, 0.55, 0.012), (2.0, 6.5, 3.306), mats.flat("DoorMatP", "#ff8fa3", rough=0.9), coll=C)
    # her own door (room 205), seen in her POV: a brass knob, a hanger card on it, her sneakers by the mat
    brass = mats.flat("DoorBrass", "#d2a44a", rough=0.25, metal=1.0)
    geo.sphere("Knob205", 0.032, loc=(2.25, 6.92, 4.3), mat=brass, coll=C, segs=14, rings=8)
    geo.box("Plate205", (0.06, 0.012, 0.16), (2.25, 6.945, 4.3), brass, coll=C)
    geo.box("Hanger205", (0.1, 0.008, 0.22), (2.25, 6.9, 4.12), mats.flat("HangerCard", "#ffd05a", rough=0.6), coll=C)
    geo.box("HangerStripe", (0.1, 0.004, 0.035), (2.25, 6.895, 4.06), mats.flat("HangerStripe", "#ff6f91"), coll=C)
    for k, (sx, yaw) in enumerate(((2.62, 0.25), (2.76, -0.1))):
        geo.box(f"Sneaker{k}", (0.11, 0.26, 0.08), (sx, 6.62, 3.345), mats.flat("SneakerW", "#f6f3ee", rough=0.5), bevel=0.03,
                rot=(0, 0, yaw), coll=C)
        geo.box(f"SneakerStripe{k}", (0.115, 0.12, 0.02), (sx, 6.6, 3.35), mats.flat("SneakerP", "#ff6f91", rough=0.5),
                rot=(0, 0, yaw), coll=C)
        geo.box(f"SneakerSole{k}", (0.12, 0.27, 0.02), (sx, 6.62, 3.31), mats.flat("SneakerSole", "#ff9b6a", rough=0.6),
                rot=(0, 0, yaw), coll=C)
    kit.flipflop("BalcFlopF0", (1.75, 5.55, 3.31), 0.4, "#5ec8c0", C)
    kit.flipflop("BalcFlopF1", (1.9, 5.5, 3.31), 0.7, "#5ec8c0", C)
    geo.box("BalcMag", (0.22, 0.3, 0.01), (2.35, 5.6, 3.31), mats.flat("MagN", "#ffd05a", rough=0.7), rot=(0, 0, 0.5), coll=C)
    geo.cyl("BalcGlass", 0.035, 0.11, (2.55, 5.75, 3.3), mats.flat("GlassN", "#e9f6fb", rough=0.05, alpha=0.45), segs=14, coll=C)
    geo.cyl("BalcDrink", 0.03, 0.07, (2.55, 5.75, 3.305), mats.flat("DrinkN", "#ff5c8a", rough=0.2), segs=14, coll=C)
    geo.box("Roof", (30.6, 7.4, 0.3), (0, 8.8, 6.55), mats.painted("MotelRoof", "#5ec8c0", var=0.05), coll=C)
    rail = mats.flat("Rail", "#fdf8ee", rough=0.4)
    geo.box("RailTop", (30, 0.06, 0.06), (0, 5.25, 4.25), rail, coll=C)
    for i in range(61):
        geo.box(f"Baluster{i}", (0.04, 0.04, 1.0), (-15 + i * 0.5, 5.25, 3.8), rail, coll=C)
    for i in range(11):
        geo.box(f"Post{i}", (0.18, 0.18, 3.2), (-15 + i * 3, 5.3, 1.6), trim, coll=C)
    lamp = mats.flat("WallLamp", "#fff1d0", emission="#ffd59a", estr=1.0)
    for fl, z in ((0, 0.0), (1, 3.3)):
        for i in range(8):
            x = -12.5 + i * 3.6
            geo.box(f"Door{fl}{i}", (0.95, 0.06, 2.1), (x, 6.98, z + 1.05), door, coll=C)
            lit = (i + fl) % 3 != 0
            geo.box(f"Win{fl}{i}", (1.2, 0.06, 0.9), (x + 1.5, 6.98, z + 1.5),
                    mats.flat("MotelWinLit" if lit else "MotelWinDark", "#ffd59a" if lit else "#2a3550",
                              emission="#ffcf8a" if lit else None, estr=1.6 if lit else 0.0), coll=C)
            if lit:                       # slatted blinds: a lit window reads as a room, not a blank panel
                for sl in range(6):
                    geo.box(f"Slat{fl}{i}_{sl}", (1.16, 0.02, 0.035), (x + 1.5, 6.94, z + 1.12 + sl * 0.15),
                            mats.flat("Slat", "#c99a5e", rough=0.6), coll=C)
            geo.text(f"Num{fl}{i}", str((fl + 1) * 100 + i + 1), size=0.16, loc=(x, 6.94, z + 2.25),
                     mat=mats.flat("NumBrass", "#d9a441", metal=0.8), font=kit.font("Bungee-Regular.ttf"), coll=C)
            geo.box(f"WL{fl}{i}", (0.14, 0.08, 0.22), (x - 0.75, 6.92, z + 2.15), lamp, bevel=0.02, coll=C)
    for i in range(4):
        _point(C, f"Porch{i}", (-10 + i * 7.2, 6.4, 2.6), 80, (1.0, 0.86, 0.7))
        _point(C, f"PorchUp{i}", (-10 + i * 7.2, 6.4, 5.9), 60, (1.0, 0.86, 0.7))
    # warm practical keys on the cast (window/door light, the string lights, a candle by the loungers): the cel cast keeps
    # its own colours against the cool night instead of one lavender wash
    _point(C, "KeyBalcDoor", (2.0, 6.5, 4.6), 16, (0.95, 0.75, 0.6), r=0.15)      # (it warmed the balcony into dusk)
    _point(C, "KeyBalcFront", (2.3, 4.6, 4.9), 22, (1.0, 0.75, 0.5), r=0.2)
    _point(C, "KeyPool", (2.9, -4.5, 1.35), 70, (1.0, 0.74, 0.5), r=0.3)
    for k in range(16):
        geo.box(f"Stair{k}", (1.2, 0.3, 0.2), (14.2, 6.6 - k * 0.0, 0.1 + k * 0.2), trim, coll=C)
    # neon sign on a pole (a practical at night)
    geo.box("SignPole", (0.25, 0.25, 7.0), (-11.5, -6.0, 3.5), trim, coll=C)
    geo.box("SignBox", (0.3, 4.2, 1.6), (-11.5, -6.0, 6.6), mats.painted("SignBoxM", "#203a5a", var=0.04), coll=C)
    geo.text("SignNeon", "Sea Spray", size=0.62, loc=(-11.32, -6.0, 6.85), rot=(math.pi / 2, 0, math.pi / 2),
             mat=mats.unlit("NeonPink", "#ff6fa8", 3.0), font=kit.font("Pacifico-Regular.ttf"), coll=C)
    geo.text("SignNeon2", "MOTEL", size=0.42, loc=(-11.32, -6.0, 6.2), rot=(math.pi / 2, 0, math.pi / 2),
             mat=mats.unlit("NeonCyan", "#6ff3ff", 3.0), font=kit.font("Bungee-Regular.ttf"), coll=C)
    _point(C, "SignGlow", (-10.6, -6.0, 6.6), 260, (1.0, 0.45, 0.75), r=1.0)
    import ambient
    ambient.flicker(bpy.data.lights["SignGlow"], depth=0.35, seed=2.0) if "SignGlow" in bpy.data.lights else None
    # loungers + table + umbrella by the pool
    props.lounger("LoungerRay", (1.8, -3.6, 0.0), yaw=0.0, coll=C)
    # (LoungerB stood in the pool: its seat reaches 0.75 m forward and the pool spans y -2.2..2.2) -> on the deck
    props.lounger("LoungerB", (-1.1, -3.6, 0.0), yaw=0.0, coll=C, color="#ff8fa3")
    kit.towel("DeckTowelR", (4.6, -3.9, 0.01), color="#5ec8c0", stripe="#fff6ea", yaw=1.3, coll=C)   # was a flat slab in front of the lens (shot 10)
    kit.ice_chest("CoolerR", (5.4, -2.7, 0.0), coll=C)
    props.cc0("potted_plant_02", (4.7, -5.4, 0.0), coll=C)
    props.cc0("planter_pot_clay", (-0.6, -5.6, 0.0), coll=C)
    for i, (dx, col) in enumerate(((-0.12, "#ff6f91"), (0.06, "#ff6f91"))):
        kit.flipflop(f"DeckFlop{i}", (2.2 + dx, -4.75, 0.012), 0.2 + 0.3 * i, col, C)
    ring = geo.tube("PoolRing", [(0.42 * math.cos(a), 0.42 * math.sin(a), 0) for a in [k / 24 * 2 * math.pi for k in range(24)]],
                    0.11, mats.flat("RingPink", "#ff8fa3", rough=0.35), C, cyclic=True)
    ring.location = (1.6, 0.6, 0.06)
    for k, (fx_, fy_, col) in enumerate(((-2.2, -0.8, "#5ec8c0"), (-0.4, 1.3, "#ffd05a"))):
        fr = geo.tube(f"PoolRing{k}", [(0.38 * math.cos(a), 0.38 * math.sin(a), 0) for a in [q / 24 * 2 * math.pi for q in range(24)]],
                      0.1, mats.flat(f"Ring_{col}", col, rough=0.35), C, cyclic=True)
        fr.location = (fx_, fy_, 0.06)
        ambient.bob(fr, amp=0.02, freq=0.07 + 0.01 * k, phase=k * 1.7, roll=0.04)
    for k, lx in enumerate((-4.2, 0.3)):
        kit.towel(f"LoungeTowel{k}", ((-4.2, -1.1)[k], -3.75, 0.43), color=("#ff8fa3", "#7fd3ff")[k], stripe="#fff6ea", yaw=0.0, coll=C)
    kit.car("LotCar", (-9.0, -7.5, 0.0), 0.2, "#c8b6f0", "sedan", C, plate="SPR 512")
    import ambient
    ambient.bob(ring, amp=0.025, freq=0.06, roll=0.04)
    # pool-deck life seen from the balcony POV: towels on two more loungers and a basket
    props.lounger("LoungerD", (3.6, 3.6, 0.0), yaw=0.0, coll=C, color="#5ec8c0")       # across the pool, facing it
    props.lounger("LoungerE", (0.6, 3.6, 0.0), yaw=0.0, coll=C, color="#ffd05a")
    kit.towel("PoolTowelA", (3.6, 3.45, 0.43), color="#ff8fa3", stripe="#fff6ea", yaw=0.0, coll=C)
    props.cc0("wicker_basket_01", (2.1, 3.9, 0.0), coll=C)
    props.cc0("potted_plant_04", (5.0, 3.2, 0.0), coll=C)
    props.lounger("LoungerC", (-4.2, -3.6, 0.0), yaw=0.0, coll=C)
    props.side_table("Table", (2.45, -3.95, 0.0), coll=C)
    kit.umbrella("UmbM", (-2.7, -4.6, 0.0), color="#5ec8c0", coll=C)
    kit.ice_chest("IceM", (8.0, 6.3, 0.0), coll=C)
    props.cc0("outdoor_table_chair_set_01", (-6.0, -4.0, 0.0), rot=(0, 0, 0.4), coll=C)
    props.cc0("plastic_monobloc_chair_01", (5.0, -3.8, 0.0), rot=(0, 0, 2.6), coll=C)
    props.cc0("potted_plant_01", (4.6, 6.4, 0.0), coll=C)
    props.cc0("potted_plant_04", (-4.6, 6.4, 0.0), coll=C)
    geo.box("Vend", (1.0, 0.8, 1.9), (9.4, 6.4, 0.95), mats.flat("Vend", "#e2424f", emission="#ff8a8a", estr=0.4), coll=C)
    for i, (x, y) in enumerate(((-7.5, -1.0), (7.5, -1.5), (-15, -4), (15, -3))):
        kit.palm(f"MPalm{i}", (x, y, 0), h=7.5, lean=(0.4 - 0.25 * i, 0.3), seed=60 + i, coll=C)
        kit.grass_patch(f"PalmBed{i}", x - 1.3, x + 1.3, y - 1.3, y + 1.3, z=0.0, n=900, h=0.18, seed=70 + i, coll=C)
    bulb = mats.unlit("Bulb", "#ffd9a0", 2.2)
    for line, (ax, bx) in enumerate(((-7.5, 7.5), (-7.5, 7.0))):
        a = (ax, -1.0 + line * 2.5, 5.2)
        b = (bx, 6.0, 5.6)
        kit.wire(f"String{line}", a, b, sag=0.8, coll=C)
        for k in range(14):
            t = (k + 0.5) / 14
            x = a[0] + (b[0] - a[0]) * t
            y = a[1] + (b[1] - a[1]) * t
            z = a[2] + (b[2] - a[2]) * t - 0.8 * 4 * t * (1 - t)
            geo.sphere(f"Bulb{line}_{k}", 0.06, loc=(x, y, z - 0.08), mat=bulb, coll=C, segs=20, rings=12)
    for i in range(8):
        x = -12.5 + i * 3.6
        geo.box(f"AC{i}", (0.7, 0.45, 0.45), (x + 2.6, 6.75, 0.55), mats.painted("ACUnit", "#d9d6cf", var=0.08), bevel=0.02, coll=C)
        geo.box(f"Vent{i}", (0.35, 0.05, 0.25), (x - 0.9, 6.97, 2.6), mats.flat("Vent", "#c9c2b6"), coll=C)
        if i != 3:              # (pipe 3 ran down the wall right behind Nova's cap)
            geo.cyl(f"Pipe{i}", 0.04, 6.4, (x + 3.3, 6.95, 0.0), mats.flat("Pipe", "#e9e2d6", rough=0.4), segs=8, coll=C)
        kit.flower_pot(f"MPot{i}", (x + 1.0, 6.6, 0.0), coll=C)
        geo.box(f"Mat{i}", (0.8, 0.5, 0.01), (x, 6.55, 0.005), mats.flat("DoorMat", ("#5ec8c0", "#ff8fa3")[i % 2], rough=0.9), coll=C)
    geo.box("MotelBand", (30, 0.06, 0.35), (0, 6.96, 3.05), mats.painted("MotelBandM", "#5ec8c0", var=0.04), coll=C)
    for i, x in enumerate((-20, -9, 3, 14, 24)):
        kit.palm(f"BackPalm{i}", (x, 16 + (i % 2) * 3, 0), h=11 + (i % 3), lean=(0.3, 0.2), seed=70 + i, coll=C)
    return C
