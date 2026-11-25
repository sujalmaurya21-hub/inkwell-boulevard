# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Mr Miro
"""Extra beach areas for Short 07: the beach bar and the meditation retreat (built next to the beach base)."""
import math

import geo
import kit
import mats
import props


def beach_bar(C, x0=40.0):
    """A thatched beach bar on the sand at x = x0: counter, stools, bottles, a sign with our own words."""
    thatch = mats.pbr("ThatchPlanks", "wood_planks", tint="#e8c48a", tint_amt=0.55, scale=0.9)
    thatch.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.35   # bounce from the sand
    thatch.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (0.85, 0.66, 0.38, 1.0)
    wood = mats.painted("BarWood", "#9a6a44", var=0.12, detail_scale=40, bump=0.2)
    teal = mats.painted("BarTeal", "#5ec8c0", var=0.05)
    geo.box("BarCounter", (4.2, 0.9, 1.1), (x0, 1.2, 0.55), teal, bevel=0.03, coll=C)
    geo.box("BarTop", (4.4, 1.1, 0.08), (x0, 1.2, 1.14), wood, coll=C)
    for sx in (-2.0, 2.0):
        for sy in (0.9, 3.4):
            geo.cyl(f"BarPost{sx}{sy}", 0.08, 2.9, (x0 + sx, sy, 0), wood, segs=10, coll=C)
    roof = geo.cyl("BarRoof", 3.6, 0.9, (x0, 2.2, 2.85), thatch, r2=0.15, segs=16, coll=C)
    roof.data.materials.append(mats.pbr("CanopyStripe", "rough_linen", tint="#ff6f91", tint_amt=0.85, scale=0.35))
    ribm = mats.flat("CanopyRib", "#7a5332", rough=0.6)
    for k in range(16):
        a_ = 2 * math.pi * (k + 0.5) / 16
        geo.tube(f"BarRib{k}", [(x0 + 0.15 * math.cos(a_), 2.2 + 0.15 * math.sin(a_), 3.7),
                               (x0 + 3.5 * math.cos(a_), 2.2 + 3.5 * math.sin(a_), 2.82)], 0.018, ribm, C)
    for k, poly in enumerate(roof.data.polygons):
        if abs(poly.normal.z) < 0.95 and k % 2 == 0:
            poly.material_index = 1
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(roof.data)
    bmesh.ops.delete(bm, geom=[fc for fc in bm.faces if fc.normal.z < -0.95], context="FACES_ONLY")   # open underside: stripes + ribs show
    bm.to_mesh(roof.data)
    bm.free()
    bulb = mats.unlit("BarBulb", "#ffd9a0", 2.0)
    for k in range(22):                                   # string bulbs round the eave
        a_ = 2 * math.pi * k / 22
        bx, by = x0 + 3.3 * math.cos(a_), 2.2 + 3.3 * math.sin(a_)
        geo.sphere(f"BarBulb{k}", 0.05, loc=(bx, by, 2.78 - 0.08 * (k % 2)), mat=bulb, coll=C, segs=14, rings=8)
    _fan = None
    if _fan is not None:
        import ambient
        ambient.spin(_fan, "Z", speed=0.25)
    geo.box("BarBackShelf", (3.6, 0.3, 1.4), (x0, 3.2, 1.3), wood, coll=C)
    import bottles
    for row in range(2):
        for b in range(14):
            bottles.place((b * 5 + row * 3) % 12, (x0 - 1.6 + b * 0.24, 3.05, 1.2 + row * 0.5), rot_z=0.25 * math.sin(b * 1.7 + row),
                          coll=C, name=f"BarB{row}_{b}")
    kit.sign_board("BarSign", (x0, 3.45, 2.0), ["TIKI TIDE"], w=2.4, h=0.55, bg="#ff6f91", fg="#fff8ea", coll=C,
                   posts=False, sizes=[0.36])
    for i, sx in enumerate((-0.55, 0.55, 1.75, -1.75)):
        if props.cc0("bar_chair_round_01", (x0 + sx, 0.25, 0.0), coll=C) is None:
            props.stool(f"Stool{i}", (x0 + sx, 0.25, 0.0), coll=C)
    props.cc0("boombox", (x0 + 2.6, -0.6, 0.0), rot=(0, 0, 0.5), coll=C)
    props.cc0("plastic_crate_01", (x0 - 2.6, 2.0, 0.0), coll=C)
    props.cc0("wine_bottles_01", (x0 + 1.0, 1.25, 1.18), coll=C)
    for i in range(3):
        geo.sphere(f"Lime{i}", 0.04, loc=(x0 + 1.4 + i * 0.09, 1.25, 1.2), mat=mats.flat("Lime", "#9ad14a"), coll=C)
    geo.cyl("Blender", 0.09, 0.35, (x0 - 1.5, 1.3, 1.18), mats.flat("BlenderGlass", "#e9f6fb", rough=0.05, alpha=0.5),
            segs=14, coll=C)
    for i, (x, y) in enumerate(((x0 + 5.5, -2.0), (x0 - 5.0, -1.0))):
        kit.palm(f"BarPalm{i}", (x, y, 0), h=7.5, lean=(0.5 - i, 0.3), seed=30 + i, coll=C)


def retreat(C, x0=-40.0):
    """A wooden meditation deck by the sea at x = x0: mats, candles, a gong, a bamboo screen, potted plants."""
    deck = mats.pbr("DeckPBR", "wood_floor_deck", tint="#d9a06a", tint_amt=0.35, scale=2.2)
    geo.box("Deck", (7.0, 6.0, 0.25), (x0, 2.0, 0.12), deck, coll=C)
    for i in range(14):
        geo.box(f"DeckGap{i}", (7.0, 0.015, 0.005), (x0, -0.95 + i * 0.43, 0.252), mats.flat("Gap", "#7a5332"), coll=C)
    props.yoga_mat("MatRay", (x0 - 0.8, 1.6, 0.25), "#9fd9f0", coll=C)
    props.yoga_mat("MatNova", (x0 + 0.8, 1.6, 0.25), "#ffb3cd", coll=C)
    for i, (dx, dy) in enumerate(((-2.6, 0.2), (-2.4, 0.5), (2.5, 0.3), (2.7, 0.6), (-1.6, 3.8), (1.7, 3.9))):
        props.candle(f"Cand{i}", (x0 + dx, dy, 0.25), coll=C)
    gm = mats.flat("Brass", "#d9a441", rough=0.25, metal=1.0)
    geo.cyl("Gong", 0.5, 0.05, (x0 + 2.6, 3.8, 1.3), gm, rot=(math.pi / 2, 0, 0), origin="center", segs=32, coll=C)
    wood = mats.painted("GongFrame", "#7a5332", var=0.1)
    for sx in (-0.65, 0.65):
        geo.box(f"GongPost{sx}", (0.08, 0.08, 2.0), (x0 + 2.6 + sx, 3.8, 1.25), wood, coll=C)
    geo.box("GongBar", (1.5, 0.1, 0.1), (x0 + 2.6, 3.8, 2.2), wood, coll=C)
    bam = mats.painted("Bamboo", "#c9b56a", var=0.15, detail_scale=20, bump=0.3)
    for i in range(18):
        geo.cyl(f"Bam{i}", 0.04, 2.2, (x0 - 3.4 + i * 0.4, 5.0, 0.25), bam, segs=8, coll=C)
    for i, dx in enumerate((-3.2, 3.2)):
        kit.flower_pot(f"RetPot{i}", (x0 + dx, 4.2, 0.25), coll=C)
    for i, (dx, dy, col) in enumerate(((-2.3, -1.6, "#ffd05a"), (2.4, -1.4, "#7fd3ff"))):
        kit.towel(f"RetTowel{i}", (x0 + dx, dy, 0.02), color=col, stripe="#ff6f91", yaw=0.3 - 0.6 * i, coll=C)
    for i, dx in enumerate((-1.1, -0.9, 1.0, 1.2)):
        geo.box(f"Sandal{i}", (0.1, 0.25, 0.03), (x0 + dx, -0.75, 0.27), mats.flat("Sandal", ("#ff6f91", "#5ec8c0")[i // 2]),
                rot=(0, 0, 0.2 * i), coll=C)
    for i, dx in enumerate((-0.35, 0.35)):
        import bottles
        props.cc0("potted_plant_04", (x0 + dx * 2.4, 0.4, 0.25), coll=C)          # plants, not bottles, by the mats
    for i in range(4):
        geo.box(f"Surf{i}", (0.5, 0.08, 2.0), (x0 - 4.2 + i * 0.55, 3.5, 1.0), mats.flat(f"Surf{i}", ("#ff9b6a", "#5ec8c0", "#ffd05a", "#ff6f91")[i], rough=0.3),
                bevel=0.04, rot=(0.15, 0, 0), coll=C)
    for i, (dx, dy, col) in enumerate(((-7.0, 9.0, "#ff7a8a"), (6.5, 10.0, "#5ec8c0"), (-1.0, 12.0, "#ffd05a"))):
        kit.umbrella(f"RetUmb{i}", (x0 + dx, dy, 0.0), color=col, coll=C)
    props.cc0("potted_plant_02", (x0 - 3.2, 3.6, 0.25), coll=C)
    props.cc0("potted_plant_04", (x0 + 3.1, 3.4, 0.25), coll=C)
    props.cc0("wicker_basket_01", (x0 + 2.4, -0.3, 0.25), coll=C)
    kit.palm("RetPalmA", (x0 - 5, 6, 0), h=8.2, lean=(-0.6, 0.4), seed=41, coll=C)
    kit.palm("RetPalmB", (x0 + 5.5, 5, 0), h=7.4, lean=(0.7, 0.2), seed=42, coll=C)
