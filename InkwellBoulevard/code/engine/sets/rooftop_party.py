# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Mr Miro
"""A rooftop pool party (ours): a wooden roof deck (x -9 .. 9, y -4 .. 14) with a turquoise pool (x -6.4 .. -0.6,
y 3.6 .. 10.4) and floats, loungers with towels and umbrellas along its right side, a chrome bar cart, a DJ table with
speakers under a 'SPLASH' banner at the back right, a stair bulkhead with a 'SKY DECK' sign at the back left, potted
palms and planters, string lights on poles, a glass railing, and our own skyline beyond (building tops, water
towers, a deco crown with our own name). Made-up words only."""
import math
import random

import bpy

import geo
import kit
import mats
import props
import setkit
import bottles

SUN = {"day": (-0.55, -0.7, 0.5), "golden": (-0.82, -0.5, 0.12)}       # golden: low, long palm shadows across the deck
MAIN = "deck_main"
SPOTS = {
    "deck_main": dict(loc=(1.0, 3.2, 0.0), yaw=0.1, kind="stand"),
    "pool_edge": dict(loc=(-2.6, 2.9, 0.0), yaw=0.3, kind="stand"),
    "lounger_a": dict(loc=(1.35, 5.0, 0.42), yaw=0.0, kind="sit"),
    "lounger_b": dict(loc=(1.35, 7.1, 0.42), yaw=0.0, kind="sit"),
    "bar_cart": dict(loc=(2.6, 2.7, 0.0), yaw=-0.6, kind="stand"),
    "dj": dict(loc=(5.4, 12.3, 0.25), yaw=0.0, kind="stand"),
    "railing_lean": dict(loc=(-4.0, 13.2, 0.0), yaw=math.pi, kind="stand"),
    "in_pool": dict(loc=(-3.2, 6.8, -0.95), yaw=0.2, kind="stand"),        # standing in the water (chest deep)
    "walk_in": dict(loc=(-7.2, 9.0, 0.0), yaw=-math.pi / 2, kind="walk_in", to=(0.4, 3.4, 0.0)),
}
CAMS = {
    "wide": ((2.4, 0.75, 1.75), (0.6, 12.0, 1.1), 17),         # cart, pool, loungers, the DJ + SPLASH banner, lights, skyline
    "medium": ((1.6, 0.6, 1.4), (1.0, 3.2, 1.0), 40),           # knees-up, the pool and the skyline behind
    "close": ((1.35, 1.65, 1.3), (1.0, 3.2, 1.02), 50),         # chest-up, face above the caption band
}
PINK, TEAL, MANGO, LIME, CREAM = "#ff6f91", "#5ec8c0", "#ffd05a", "#c8f07a", "#fff6ea"


def build(sc, time="day"):
    C = geo.collection("Set")
    rnd = random.Random(23)
    night = time == "night"
    on = {"day": 0.0, "golden": 0.5, "night": 1.0}[time]
    # ---------------------------------------------------------------- deck, pool, parapet + glass railing
    deck = mats.pbr("RoofDeck", "wood_floor_deck", tint="#e6c79e", tint_amt=0.6, scale=1.3)
    pav = mats.pbr("PoolPavers", "terrazzo_tiles", tint="#f4ece0", tint_amt=0.4, scale=1.0)
    PX0, PX1, PY0, PY1 = -6.4, -0.6, 3.6, 10.4
    for nm, x0, x1, y0, y1 in (("DeckFront", -9, 9, -4, PY0 - 0.8), ("DeckBack", -9, 9, PY1 + 0.8, 14), ("DeckL", -9, PX0 - 0.8, PY0 - 0.8, PY1 + 0.8),
                               ("DeckR", PX1 + 0.8, 9, PY0 - 0.8, PY1 + 0.8)):
        geo.box(nm, (x1 - x0, y1 - y0, 0.2), ((x0 + x1) / 2, (y0 + y1) / 2, -0.1), deck, coll=C)
    for nm, x0, x1, y0, y1 in (("PavF", PX0 - 0.8, PX1 + 0.8, PY0 - 0.8, PY0), ("PavB", PX0 - 0.8, PX1 + 0.8, PY1, PY1 + 0.8),
                               ("PavL", PX0 - 0.8, PX0, PY0, PY1), ("PavR", PX1, PX1 + 0.8, PY0, PY1)):
        geo.box(nm, (x1 - x0, y1 - y0, 0.22), ((x0 + x1) / 2, (y0 + y1) / 2, -0.1), pav, coll=C)
    coping = mats.flat("Coping", "#fbf8f1", rough=0.5)
    for nm, sz, lc in (("CopF", (PX1 - PX0 + 0.3, 0.3, 0.06), ((PX0 + PX1) / 2, PY0 - 0.05, 0.02)),
                       ("CopB", (PX1 - PX0 + 0.3, 0.3, 0.06), ((PX0 + PX1) / 2, PY1 + 0.05, 0.02)),
                       ("CopL", (0.3, PY1 - PY0, 0.06), (PX0 - 0.05, (PY0 + PY1) / 2, 0.02)),
                       ("CopR", (0.3, PY1 - PY0, 0.06), (PX1 + 0.05, (PY0 + PY1) / 2, 0.02))):
        geo.box(nm, sz, lc, coping, bevel=0.015, coll=C)
    tile = mats.patterned("PoolTile", "#bfeef0", pattern="tiles", scale=0.25, line="#7fc8d0", var=0.05, rough=0.3)
    geo.box("PoolFloor", (PX1 - PX0, PY1 - PY0, 0.1), ((PX0 + PX1) / 2, (PY0 + PY1) / 2, -1.05), tile, coll=C)
    for nm, sz, lc in (("PoolWF", (PX1 - PX0, 0.1, 1.0), ((PX0 + PX1) / 2, PY0 + 0.05, -0.5)),
                       ("PoolWB", (PX1 - PX0, 0.1, 1.0), ((PX0 + PX1) / 2, PY1 - 0.05, -0.5)),
                       ("PoolWL", (0.1, PY1 - PY0, 1.0), (PX0 + 0.05, (PY0 + PY1) / 2, -0.5)),
                       ("PoolWR", (0.1, PY1 - PY0, 1.0), (PX1 - 0.05, (PY0 + PY1) / 2, -0.5))):
        geo.box(nm, sz, lc, tile, coll=C)
    water = geo.plane("PoolWater", PX1 - PX0 - 0.1, PY1 - PY0 - 0.1, loc=((PX0 + PX1) / 2, (PY0 + PY1) / 2, -0.12),
                      mat=mats.flat("PoolWaterM", "#4fd6dc", rough=0.03, spec=0.7, alpha=0.55, transmission=0.0), coll=C)
    water.visible_shadow = False
    for k in range(3):                                         # pool lights in the wall (glow at night)
        geo.cyl(f"PoolLamp{k}", 0.12, 0.02, (PX0 + 1.5 + k * 1.6, PY0 + 0.11, -0.6), mats.flat(f"PoolLamp{time}", "#e9fbff",
                                                                                             emission="#9ff0ff", estr=0.3 + 5.0 * on),
                rot=(math.pi / 2, 0, 0), segs=16, coll=C, origin="center")
    if on > 0:
        for k in range(2):
            ob = setkit.point_light(f"PoolGlow{k}", (PX0 + 2.0 + k * 2.4, 7.0, -0.5), energy=120 * on, color=(0.5, 0.95, 1.0), radius=1.0,
                                    coll=C)
            ob.data.use_shadow = False
    chrome = mats.flat("Chrome", "#d8dde4", rough=0.18, metal=1.0)
    for s in (-0.35, 0.35):                                    # pool ladder
        geo.tube(f"Ladder{s}", [(PX1 - 0.3 + s * 0.0, PY1 - 1.2 + s, -0.9), (PX1 - 0.15, PY1 - 1.2 + s, 0.3), (PX1 + 0.25, PY1 - 1.2 + s, 0.45),
                                (PX1 + 0.35, PY1 - 1.2 + s, 0.05)], 0.025, chrome, C)
    # floats: a flamingo ring (ours), a donut, a beach ball, a lilo
    pink = mats.flat("FloatPink", "#ff8fb8", rough=0.2, coat=0.5)
    fl = geo.tube("FlamRing", [(-3.0 + 0.45 * math.cos(a), 7.4 + 0.45 * math.sin(a), -0.05) for a in [i / 16 * 2 * math.pi for i in range(16)]],
                  0.16, pink, C, cyclic=True)
    geo.tube("FlamNeck", [(-3.0, 7.85, 0.05), (-3.0, 7.95, 0.5), (-3.0, 7.8, 0.75)], 0.07, pink, C)
    geo.sphere("FlamHead", 0.1, loc=(-3.0, 7.75, 0.78), mat=pink, segs=14, rings=8, coll=C)
    geo.cyl("FlamBeak", 0.04, 0.14, (-3.0, 7.66, 0.75), mats.flat("Beak", "#2a2238"), r2=0.01, rot=(1.9, 0, 0), segs=10, coll=C)
    geo.tube("Donut", [(-4.8 + 0.4 * math.cos(a), 5.2 + 0.4 * math.sin(a), -0.06) for a in [i / 16 * 2 * math.pi for i in range(16)]], 0.15,
             mats.flat("DonutIcing", MANGO, rough=0.25, coat=0.5), C, cyclic=True)
    geo.box("Lilo", (0.8, 1.9, 0.14), (-1.8, 5.4, -0.06), mats.flat("Lilo", TEAL, rough=0.25, coat=0.5), bevel=0.06, rot=(0, 0, 0.3), coll=C)
    for k in range(5):
        geo.box(f"LiloRib{k}", (0.82, 0.03, 0.15), (-1.8 - 0.3 * math.sin(0.3) * (k - 2) * 1.0, 5.4 + 0.35 * (k - 2) * math.cos(0.3), -0.05),
                mats.flat("LiloRib", "#4fb0a8", rough=0.3), rot=(0, 0, 0.3), coll=C)
    _ball(C, "PoolBall", (-4.2, 8.9, 0.0))
    _ball(C, "DeckBall", (2.6, 0.6, 0.2))
    # parapet + glass railing on three sides
    para = mats.pbr("Parapet", "white_stucco_02", tint="#f7d5c2", tint_amt=0.85, scale=2.0)
    glass = mats.flat("RailGlass", "#d8f0f4", rough=0.04, spec=0.8, alpha=0.2)
    for nm, sz, lc in (("ParaB", (18.4, 0.3, 0.45), (0, 14.1, 0.22)), ("ParaL", (0.3, 18.2, 0.45), (-9.1, 5.0, 0.22)),
                       ("ParaR", (0.3, 18.2, 0.45), (9.1, 5.0, 0.22))):
        geo.box(nm, sz, lc, para, coll=C)
    for nm, sz, lc in (("GlassB", (18.2, 0.03, 0.75), (0, 14.1, 0.85)), ("GlassL", (0.03, 18.0, 0.75), (-9.1, 5.0, 0.85)),
                       ("GlassR", (0.03, 18.0, 0.75), (9.1, 5.0, 0.85))):
        g = geo.box(nm, sz, lc, glass, coll=C)
        g.visible_shadow = False
    for nm, sz, lc in (("RailB", (18.3, 0.08, 0.05), (0, 14.1, 1.24)), ("RailL", (0.08, 18.1, 0.05), (-9.1, 5.0, 1.24)),
                       ("RailR", (0.08, 18.1, 0.05), (9.1, 5.0, 1.24))):
        geo.box(nm, sz, lc, chrome, coll=C)
    for k in range(10):
        geo.cyl(f"RailPostB{k}", 0.025, 0.8, (-9 + k * 2.0, 14.1, 0.45), chrome, segs=8, coll=C)
    # ---------------------------------------------------------------- loungers, umbrellas, towels, side tables
    for k, (y, col, tcol) in enumerate(((5.0, TEAL, MANGO), (7.1, PINK, TEAL), (9.2, MANGO, PINK))):
        props.lounger(f"Lounger{k}", (1.35, y, 0.0), yaw=0.0, coll=C, color=col)
        kit.towel(f"Towel{k}", (1.35, y - 0.2, 0.41), color=tcol, stripe=CREAM, coll=C)
        if k < 2:
            props.side_table(f"LTable{k}", (2.35, y + 1.05, 0.0), coll=C)
            ck = props.cocktail(f"LDrink{k}", (PINK, "#ff8a3d")[k], C)
            ck.location = (2.3, y + 1.05, 0.6)
    kit.umbrella("UmbA", (2.4, 6.0, 0.0), color=TEAL, coll=C, tilt=0.1)
    kit.umbrella("UmbB", (2.4, 10.3, 0.0), color=PINK, coll=C, tilt=0.1)
    for k, (x, y) in enumerate(((0.6, 4.2), (0.3, 8.4))):
        kit.flipflop(f"Flop{k}a", (x, y, 0.01), 0.3 + k, (MANGO, PINK)[k], C)
        kit.flipflop(f"Flop{k}b", (x + 0.12, y + 0.05, 0.01), 0.5 + k, (MANGO, PINK)[k], C)
    # ---------------------------------------------------------------- the bar cart (front right: the wide's foreground)
    cx, cy = 3.3, 2.25
    for s in (-1, 1):
        for t in (-1, 1):
            geo.cyl(f"CartLeg{s}{t}", 0.018, 0.9, (cx + s * 0.42, cy + t * 0.25, 0.08), chrome, segs=8, coll=C)
            geo.cyl(f"CartWheel{s}{t}", 0.07, 0.03, (cx + s * 0.42, cy + t * 0.25, 0.07), mats.flat("CartTyre", "#2a2730"),
                    rot=(0, math.pi / 2, 0), segs=14, coll=C, origin="center")
    for k, z in enumerate((0.3, 0.95)):
        geo.box(f"CartShelf{k}", (0.95, 0.6, 0.03), (cx, cy, z), mats.flat("CartGlass", "#f4e6c8", rough=0.2, metal=0.6), coll=C)
    geo.tube("CartHandle", [(cx - 0.48, cy - 0.3, 0.95), (cx - 0.62, cy, 1.0), (cx - 0.48, cy + 0.3, 0.95)], 0.015, chrome, C)
    for k in range(6):
        bottles.place(k * 2 + 1, (cx - 0.35 + k * 0.13, cy + 0.12 * (k % 2), 0.965), rot_z=-0.4 + 0.2 * k, coll=C, name=f"CartBottle{k}")
    for k in range(4):
        bottles.place((3, 8, 0, 5)[k], (cx - 0.3 + k * 0.2, cy, 0.315), rot_z=0.3 * k, coll=C, name=f"CartLow{k}")
    geo.cyl("IceBucket", 0.12, 0.2, (cx + 0.3, cy - 0.15, 0.965), chrome, r2=0.14, segs=20, coll=C)
    for k in range(5):
        geo.box(f"Ice{k}", (0.05, 0.05, 0.05), (cx + 0.28 + 0.04 * (k % 3), cy - 0.16 + 0.03 * k, 1.16), mats.flat("IceCube", "#e9fbff",
                                                                                                                  rough=0.05, alpha=0.7),
                rot=(k, k * 0.5, 0), coll=C)
    for k in range(3):
        ck = props.cocktail(f"CartDrink{k}", (PINK, MANGO, LIME)[k], C)
        ck.location = (cx - 0.2 + k * 0.16, cy - 0.2, 1.03)
    for k in range(4):
        props.cc0("food_lime_01", (cx + 0.05 + 0.04 * k, cy + 0.2, 0.99), rot=(0.4 * k, 0, k), coll=C)
    kit.sign_board("CartSign", (cx, cy - 0.31, 0.55), ["PUNCH", "FREE"], w=0.5, h=0.32, bg=PINK, fg=CREAM, coll=C, posts=False,
                   sizes=[0.09, 0.07])
    # the near deck (the wide's foreground): an outdoor rug, a cooler, pool noodles, a towel pile, a boombox, sandals
    geo.box("DeckRug", (3.0, 2.2, 0.012), (1.4, 1.5, 0.006), mats.painted("DeckRug", "#fff0dc", var=0.06, bump=0.3, rough=0.95), coll=C)
    for k, col in enumerate((TEAL, PINK, MANGO, TEAL)):
        geo.box(f"DeckRugS{k}", (0.16, 2.2, 0.014), (0.3 + k * 0.7, 1.5, 0.007), mats.painted(f"DRS_{col}", col, var=0.08, bump=0.3, rough=0.95),
                coll=C)
    kit.ice_chest("Cooler", (0.1, 1.9, 0.0), coll=C, word="CHILL")
    for ob in [o for o in bpy.data.objects if o.name.startswith("Cooler")]:
        ob.scale = (0.45, 0.6, 0.38)
        ob.location = (0.1 + (ob.location.x - 0.1) * 0.45, 1.9 + (ob.location.y - 1.9) * 0.6, ob.location.z * 0.38)
    for k, col in enumerate((PINK, LIME, MANGO, TEAL)):
        geo.cyl(f"Noodle{k}", 0.05, 1.5, (4.3 + 0.11 * k, 3.4 + 0.05 * k, 0.05), mats.flat(f"Noodle_{col}", col, rough=0.5),
                rot=(math.pi / 2, 0, 0.1 * k),                 # lying on the deck
                segs=10, coll=C)
    for k, col in enumerate((TEAL, PINK, MANGO)):
        geo.box(f"TowelPile{k}", (0.5, 0.35, 0.07), (0.2, 0.6, 0.04 + k * 0.07), mats.pbr(f"TowelT_{col}", "terry_cloth", tint=col, tint_amt=0.75,
                                                                                            scale=0.5), bevel=0.03, rot=(0, 0, 0.15 * k), coll=C)
    props.cc0("boombox", (0.9, 0.35, 0.0), rot=(0, 0, 0.3), coll=C, scale=1.0)
    kit.flipflop("RugFlopA", (1.9, 2.2, 0.015), 0.5, PINK, C)
    kit.flipflop("RugFlopB", (2.05, 2.25, 0.015), 0.8, PINK, C)
    # a bistro set near the front-left
    geo.cyl("Bistro", 0.4, 0.04, (-1.6, 1.0, 0.72), mats.flat("BistroTop", TEAL, rough=0.3), segs=24, coll=C)
    geo.cyl("BistroLeg", 0.035, 0.72, (-1.6, 1.0, 0.0), chrome, segs=8, coll=C)
    for k in range(2):
        props.cc0("plastic_monobloc_chair_01", (-1.6 + (k * 2 - 1) * 0.7, 1.0, 0.0), rot=(0, 0, (k * 2 - 1) * math.pi / 2 + math.pi), coll=C)
    ck = props.cocktail("BistroDrink", "#ff8a3d", C)
    ck.location = (-1.5, 1.05, 0.81)
    # ---------------------------------------------------------------- the DJ table under a banner
    geo.box("DJRiser", (3.4, 2.2, 0.25), (5.4, 12.4, 0.125), mats.pbr("DJRiser", "wood_planks", tint="#3a3046", tint_amt=0.6, scale=0.8), coll=C)
    geo.box("DJTable", (1.9, 0.7, 0.05), (5.4, 11.85, 1.0), mats.flat("DJTop", "#2a2730", rough=0.4), coll=C)
    geo.box("DJSkirt", (1.9, 0.02, 0.72), (5.4, 11.5, 0.62), mats.pbr("DJSkirt", "cotton_jersey", tint=PINK, tint_amt=0.85, scale=0.4), coll=C)
    geo.text("DJSkirtTxt", "DJ KOKO", size=0.16, loc=(5.4, 11.48, 0.65), mat=mats.flat("DJInk", CREAM), font=kit.font("Bungee-Regular.ttf"), coll=C)
    deck_m = mats.flat("DeckBody", "#3a3742", rough=0.35, metal=0.4)
    for s in (-1, 1):
        geo.box(f"Turn{s}", (0.45, 0.4, 0.07), (5.4 + s * 0.55, 11.85, 1.06), deck_m, bevel=0.01, coll=C)
        geo.cyl(f"Platter{s}", 0.15, 0.02, (5.4 + s * 0.55, 11.85, 1.095), mats.flat("Platter", "#1a1a1e"), segs=24, coll=C)
        geo.cyl(f"RecL{s}", 0.05, 0.022, (5.4 + s * 0.55, 11.85, 1.095), mats.flat(f"RecL{s}", (TEAL, MANGO)[s > 0]), segs=14, coll=C)
    geo.box("Mixer", (0.3, 0.35, 0.08), (5.4, 11.85, 1.065), deck_m, coll=C)
    for s in (-1, 1):                                          # speakers on tripods
        x = 5.4 + s * 1.5
        for q in range(3):
            a = q * 2.09
            geo.cyl(f"Tripod{s}{q}", 0.015, 1.3, (x + 0.3 * math.cos(a), 12.2 + 0.3 * math.sin(a), 0.25), chrome,
                    rot=(-0.22 * math.sin(a), 0.22 * math.cos(a), 0), segs=6, coll=C)
        geo.box(f"Spk{s}", (0.45, 0.4, 0.7), (x, 12.2, 1.85), mats.painted("SpkBox", "#1e1b24", var=0.05), bevel=0.02, coll=C)
        geo.cyl(f"SpkCone{s}", 0.15, 0.02, (x, 11.995, 1.75), mats.flat("Cone", "#2c2a32"), rot=(math.pi / 2, 0, 0), segs=20, coll=C,
                origin="center")
        geo.cyl(f"SpkTw{s}", 0.06, 0.02, (x, 11.995, 2.07), mats.flat("Cone", "#2c2a32"), rot=(math.pi / 2, 0, 0), segs=14, coll=C,
                origin="center")
    for s in (-1, 1):
        geo.cyl(f"BanPole{s}", 0.05, 4.0, (5.4 + s * 2.45, 13.4, 0.25), chrome, segs=10, coll=C)
    kit.sign_board("Banner", (5.4, 13.35, 2.55), ["ROOFTOP SPLASH", "SAT * NOON TIL LATE"], w=4.8, h=1.5, bg=PINK, fg=CREAM, coll=C,
                   posts=False, sizes=[0.5, 0.24])
    # ---------------------------------------------------------------- the stair bulkhead (back left) with a sign + door
    bw = mats.pbr("Bulkhead", "white_stucco_02", tint="#bfe2dc", tint_amt=0.85, scale=2.0)
    geo.box("Bulkhead", (3.2, 3.0, 2.9), (-7.3, 11.9, 1.45), bw, coll=C)
    geo.box("BulkCap", (3.4, 3.2, 0.15), (-7.3, 11.9, 2.95), mats.flat("BulkCap", "#fbf8f1"), coll=C)
    geo.box("BulkDoor", (0.05, 1.0, 2.1), (-5.68, 11.3, 1.05), mats.painted("BulkDoor", PINK, var=0.05), coll=C)
    geo.sphere("BulkKnob", 0.04, loc=(-5.64, 10.95, 1.0), mat=chrome, segs=10, rings=6, coll=C)
    kit.sign_board("SkyDeck", (-5.66, 11.9, 2.4), ["SKY DECK"], w=2.2, h=0.5, bg=CREAM, fg=PINK, coll=C, posts=False, sizes=[0.3],
                   yaw=-math.pi / 2)
    geo.box("AC", (1.2, 0.8, 0.9), (-7.8, 9.4, 0.45), mats.painted("ACUnit", "#d9d6cf", var=0.08), bevel=0.03, coll=C)
    for k in range(6):
        geo.box(f"ACGrille{k}", (1.1, 0.02, 0.04), (-7.8, 8.99, 0.2 + k * 0.12), mats.flat("Grille", "#8a8f96"), coll=C)
    # ---------------------------------------------------------------- planters, potted palms, string lights on poles
    pot = mats.pbr("Planter", "white_stucco_02", tint="#f3e3cf", tint_amt=0.85, scale=1.0)
    for k, (x, y, h) in enumerate(((-8.2, 1.0, 3.6), (8.2, 1.2, 3.4), (8.2, 8.0, 3.8), (-0.2, 12.9, 3.2), (3.3, 12.9, 3.0), (5.0, 4.9, 4.2),
                                   (-7.6, 6.5, 4.0), (-1.3, 2.4, 4.4))):
        geo.cyl(f"PalmPot{k}", 0.42, 0.6, (x, y, 0.0), pot, r2=0.5, segs=20, coll=C)
        geo.cyl(f"PalmSoil{k}", 0.46, 0.02, (x, y, 0.58), mats.painted("Soil", "#5a3e2a", var=0.2), segs=20, coll=C)
        kit.palm(f"PotPalm{k}", (x, y, 0.58), h=h, lean=(0.15, 0.1), seed=40 + k, fronds=9, frond_len=1.5, coll=C)
    for k, (x, y) in enumerate(((-8.4, 4.5), (8.4, 4.8))):
        props.cc0("planter_box_01", (x, y, 0.0), rot=(0, 0, math.pi / 2), coll=C)
    props.cc0("potted_plant_02", (-0.4, 2.0, 0.0), coll=C)
    poles = [(-8.6, -0.5), (8.6, -0.5), (-8.6, 13.6), (8.6, 13.6), (0.0, 13.6), (0.0, -0.5)]
    for k, (x, y) in enumerate(poles):
        geo.cyl(f"LightPole{k}", 0.05, 3.4, (x, y, 0.0), mats.flat("LightPole", "#f4f1ea"), segs=10, coll=C)
    for k, (a, b) in enumerate((((-8.6, -0.5, 3.35), (8.6, 13.6, 3.35)), ((8.6, -0.5, 3.35), (-8.6, 13.6, 3.35)),
                                ((-8.6, 13.6, 3.35), (8.6, 13.6, 3.35)), ((0.0, -0.5, 3.35), (0.0, 13.6, 3.35)))):
        setkit.string_lights(f"Lights{k}", a, b, n=30, sag=0.7, time=time, coll=C)
    _skyline(C, time, rnd)
    # a little plane towing a banner with our own words, gulls (the wide's sky)
    pl = geo.empty("BannerPlane", (-9.0, 40.0, 26.0), C)
    pw = mats.flat("PlaneYellow", "#ffd05a", rough=0.4)
    parts = [geo.box("PlaneBody", (2.6, 0.5, 0.5), (0, 0, 0), pw, bevel=0.2, coll=C),
             geo.box("PlaneWing", (0.7, 4.2, 0.08), (0.2, 0, 0.18), pw, bevel=0.03, coll=C),
             geo.box("PlaneTail", (0.4, 1.2, 0.06), (-1.2, 0, 0.1), pw, coll=C),
             geo.box("PlaneFin", (0.4, 0.06, 0.6), (-1.2, 0, 0.35), mats.flat("PlaneFin", PINK), coll=C),
             geo.tube("TowLine", [(-1.3, 0, 0), (-4.5, 0, -0.4)], 0.02, mats.flat("Wire", "#1f1d22"), C),
             geo.box("TowBanner", (9.0, 0.05, 1.6), (-9.2, 0, -0.5), mats.flat("BannerCloth", CREAM, rough=0.8), coll=C),
             geo.text("TowText", "ROOFTOP SPLASH SAT", size=1.0, loc=(-9.2, 0.06, -0.5), rot=(math.pi / 2, 0, math.pi), mat=mats.flat("BannerInk", "#e2424f"),
                      font=kit.font("Bungee-Regular.ttf"), coll=C)]
    for p_ in parts:
        p_.parent = pl
    pl.rotation_euler = (0, 0, math.pi)
    pl.scale = (1.6, 1.6, 1.6)
    import ambient
    ambient.drift(pl, (-0.25, 0.0, 0.0), wrap=(0, -80.0, 80.0))
    for k, (x, y, z) in enumerate(((-3.0, 25.0, 9.0), (2.0, 30.0, 11.0), (-6.0, 35.0, 13.0))):
        kit.gull(f"RoofGull{k}", (x, y, z), span=0.9, flap=0.25 + 0.1 * k, yaw=0.7 * k, coll=C)
    # night practicals: DJ uplights, cart glow
    if on > 0:
        for s in (-1, 1):
            ob = setkit.point_light(f"DJUp{s}", (5.4 + s * 1.5, 11.7, 0.4), energy=160 * on, color=(1.0, 0.4, 0.8) if s < 0 else (0.4, 0.9, 1.0),
                                    radius=0.2, coll=C)
            ob.data.use_shadow = False
        ob = setkit.point_light("CartGlow", (cx, cy - 0.6, 1.6), energy=60 * on, color=(1.0, 0.8, 0.55), radius=0.3, coll=C)
        ob.data.use_shadow = False
    return {}


def _ball(C, name, loc):
    cols = [PINK, CREAM, TEAL, CREAM, MANGO, CREAM]
    x, y, z = loc
    r = 0.2
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=12, radius=r)
    for f in bm.faces:
        c = f.calc_center_median()
        a = math.atan2(c.y, c.x) % (2 * math.pi)
        f.material_index = int(a / (2 * math.pi) * 6) % 6
    ob = geo.obj_from_bm(name, bm, [mats.flat(f"Ball_{c}", c, rough=0.3, coat=0.4) for c in cols], smooth=True, coll=C)
    ob.location = (x, y, z + r)
    ob.rotation_euler = (0.4, 0.2, 0.0)
    return ob


def _skyline(C, time, rnd):
    """Our own skyline seen over the railing: building tops (bases 45 m below the deck), crowns, rooftop pools with cabanas, a deco
    tower with our name; lit windows at night."""
    pal = ["#f3c7c1", "#f6e2b8", "#bfe2dc", "#e9d4ec", "#fbefe0", "#cfe0f2"]
    Z0 = -45.0
    k = 0
    lit = mats.flat("SkyLit", "#ffe2a8", emission="#ffcf80", estr=3.0)
    for row, (y, hmin, hmax) in enumerate(((40.0, -8.0, 14.0), (70.0, 0.0, 30.0), (110.0, 8.0, 45.0))):
        x = -140.0 + row * 7
        while x < 140.0:
            w = rnd.uniform(7, 15) * (1 + 0.3 * row)
            top = rnd.uniform(hmin, hmax)
            h = top - Z0
            col = pal[rnd.randint(0, 5)]
            geo.box(f"Sky{k}", (w, 8, h), (x + w / 2, y, Z0 + h / 2), mats.facade(f"Far_{col}", col), coll=C)
            geo.box(f"Sky{k}_band", (w + 0.1, 8.1, 0.6), (x + w / 2, y, top - 0.8), mats.flat("FarBand", ("#5ec8c0", "#ff8fa3", "#ffd05a")[k % 3],
                                                                                              rough=0.6), coll=C)
            if rnd.random() < 0.35:
                geo.box(f"Sky{k}_crown", (w * 0.55, 5, 2.0), (x + w / 2, y, top + 1.0), mats.painted(f"Far_{col}c", col, var=0.04), coll=C)
            if rnd.random() < 0.3 and row < 2:                 # a rooftop pool with a little cabana (no water towers here)
                tx = x + w * 0.35
                geo.box(f"RPool{k}", (w * 0.4, 3.0, 0.3), (tx, y - 1.0, top + 0.15), mats.flat("RPoolEdge", "#fbf8f1"), coll=C)
                geo.box(f"RPoolW{k}", (w * 0.36, 2.6, 0.05), (tx, y - 1.0, top + 0.3), mats.flat("RPoolWater", "#4fd6dc", rough=0.1), coll=C)
                geo.box(f"RCabana{k}", (2.0, 2.0, 2.2), (x + w * 0.78, y, top + 1.1), mats.painted(f"Far_{col}c", col, var=0.04), coll=C)
                geo.box(f"RCabanaRoof{k}", (2.4, 2.4, 0.2), (x + w * 0.78, y, top + 2.3), mats.flat("FarBand", ("#5ec8c0", "#ff8fa3", "#ffd05a")[k % 3],
                                                                                                    rough=0.6), coll=C)
            if rnd.random() < 0.2:
                geo.cyl(f"Ant{k}", 0.08, 6.0, (x + w * 0.7, y, top), mats.flat("Antenna", "#c9ccd3", metal=0.8), segs=6, coll=C)
                geo.sphere(f"AntL{k}", 0.25, loc=(x + w * 0.7, y, top + 6.0), mat=mats.flat("AntLamp", "#ff3040", emission="#ff3040",
                                                                                           estr=1.0 if time != "night" else 6.0), coll=C)
            if time == "night":
                for q in range(int(w / 3)):
                    for j in range(3):
                        if rnd.random() < 0.4:
                            geo.box(f"SkyLit{k}_{q}_{j}", (1.2, 0.05, 1.0), (x + 1.5 + q * 3.0, y - 4.03, top - 3.0 - j * 3.2), lit, coll=C)
            x += w + rnd.uniform(1.0, 5.0)
            k += 1
    # a deco tower with our own name, centre-left (the skyline's landmark)
    kit.deco_building("Tower", (-26.0, 55.0, Z0), (14.0, 10.0, 80.0), wall="#f7c6b4", accent="#5cc3b4", floors=12, coll=C, seed=99,
                      fin_text="MIRALUNA")
