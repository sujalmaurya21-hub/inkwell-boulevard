# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Mr Miro
"""A gas station (ours): forecourt under a canopy with two pump islands, a deco mini-mart behind (y 9-16), a price
pylon with our own brand word, the road in front (y < -6). Made-up words only."""
import math
import random

import bmesh

import geo
import kit
import mats
import props
import setkit

SUN = {"day": (-0.6, -0.7, 0.5), "golden": (-0.85, -0.4, 0.18)}
SPOTS = {
    "pump_front": dict(loc=(-1.5, 0.7, 0.15), yaw=0.3, kind="stand"),
    "pump_back": dict(loc=(1.6, 3.4, 0.15), yaw=-0.3, kind="stand"),
    "car_door": dict(loc=(-3.0, 0.4, 0.15), yaw=0.6, kind="stand"),
    "store_door": dict(loc=(0.0, 8.3, 0.15), yaw=0.0, kind="stand"),
    "ice_chest": dict(loc=(-4.6, 8.0, 0.15), yaw=0.2, kind="stand"),
    "air_pump": dict(loc=(7.0, 5.6, 0.15), yaw=-0.5, kind="stand"),
    "curb_sit": dict(loc=(3.5, 8.1, 0.32), yaw=0.0, kind="sit"),
    "walk_in": dict(loc=(-14.0, -2.0, 0.15), yaw=-math.pi / 2, kind="walk_in", to=(-1.5, 0.7, 0.15)),
    "walk_out": dict(loc=(0.0, 8.3, 0.15), yaw=math.pi, kind="walk_out", to=(0.0, -4.0, 0.15)),
}
CAMS = {
    "wide": ((1.8, -4.3, 1.6), (-0.8, 3.6, 2.3), 20),
    "medium": ((0.2, -1.4, 1.5), (-1.5, 0.7, 1.0), 40),
    "close": ((-0.75, -0.55, 1.42), (-1.5, 0.7, 1.1), 50),     # chest-up, from the front-right (it was a profile)
}


def pump(name, loc, C, color="#ff8fa3"):
    """A pump island dispenser (ours): smooth enamel body and cap, screens and keypads on both faces, and on each face a
    hose that leaves the pump side, hangs in a soft loop and ends in a nozzle parked in its holster."""
    x, y, z = loc
    body = mats.flat(f"PumpEnamel_{color}", color, rough=0.28, coat=0.5, spec=0.5)
    white = mats.flat("PumpCapEnamel", "#f8f5ef", rough=0.25, coat=0.5, spec=0.5)
    band = mats.flat("PumpBand", "#2fa89a", rough=0.3, coat=0.4)
    hose = mats.flat("Hose", "#1b1a1e", rough=0.45)
    steel = mats.flat("NozzleSteel", "#c9ccd3", rough=0.25, metal=1.0)
    geo.box(f"{name}", (0.7, 0.5, 1.7), (x, y, z + 0.85), body, bevel=0.03, coll=C)
    geo.box(f"{name}_top", (0.74, 0.54, 0.3), (x, y, z + 1.85), white, bevel=0.03, coll=C)
    geo.box(f"{name}_band", (0.72, 0.52, 0.1), (x, y, z + 1.62), band, coll=C)
    geo.box(f"{name}_base", (0.76, 0.56, 0.12), (x, y, z + 0.06), mats.flat("PumpBase", "#5b5f66", rough=0.5), coll=C)
    for s_ in (-1, 1):
        geo.box(f"{name}_scr{s_}", (0.36, 0.02, 0.22), (x - 0.06, y + s_ * 0.26, z + 1.3),
                mats.flat("PumpScreen", "#1d2a30", emission="#a8ffe8", estr=0.5), coll=C)
        geo.box(f"{name}_keys{s_}", (0.3, 0.02, 0.16), (x - 0.06, y + s_ * 0.26, z + 1.0), mats.flat("PumpKeys", "#c9ccd3", metal=0.6),
                coll=C)
        for k, col in enumerate(("#ffd05a", "#ff8fa3", "#7fd3ff")):          # grade buttons
            geo.box(f"{name}_grade{s_}{k}", (0.07, 0.02, 0.07), (x - 0.16 + k * 0.1, y + s_ * 0.262, z + 0.72),
                    mats.flat(f"Grade_{col}", col, rough=0.4), coll=C)
        # the holster (a dark cup on the face, near the side) and the nozzle parked in it
        hx, hy = x + 0.25, y + s_ * 0.31
        geo.box(f"{name}_hold{s_}", (0.14, 0.12, 0.24), (hx, hy, z + 0.95), mats.flat("Holster", "#2a2a30", rough=0.5), coll=C)
        geo.box(f"{name}_grip{s_}", (0.06, 0.07, 0.22), (hx, hy + s_ * 0.05, z + 1.1), mats.flat("NozzleGrip", "#1f1e24", rough=0.4),
                rot=(s_ * 0.35, 0, 0), coll=C)
        geo.cyl(f"{name}_spout{s_}", 0.018, 0.2, (hx, hy + s_ * 0.02, z + 1.08), steel, rot=(s_ * 2.84, 0, 0), segs=10, coll=C)
        geo.tube(f"{name}_guard{s_}", [(hx - 0.03, hy + s_ * 0.06, z + 1.02), (hx - 0.03, hy + s_ * 0.12, z + 1.0),
                                       (hx - 0.03, hy + s_ * 0.11, z + 1.13)], 0.008, steel, C)
        # the hose: out of the pump side, down in a soft loop to just above the island, back up into the nozzle butt
        geo.tube(f"{name}_hose{s_}", [(x + 0.35, y + s_ * 0.1, z + 1.42), (x + 0.44, y + s_ * 0.16, z + 1.15),
                                      (x + 0.5, y + s_ * 0.26, z + 0.55), (x + 0.44, y + s_ * 0.36, z + 0.18),
                                      (x + 0.34, y + s_ * 0.4, z + 0.45), (hx + 0.01, hy + s_ * 0.09, z + 1.17)], 0.022, hose, C)
        geo.cyl(f"{name}_boot{s_}", 0.035, 0.08, (x + 0.35, y + s_ * 0.1, z + 1.42), mats.flat("HoseBoot", "#3a3a40"),
                rot=(0, math.pi / 2, 0), origin="center", segs=10, coll=C)


def _cone(name, loc, C):
    x, y, z = loc
    geo.box(f"{name}_base", (0.36, 0.36, 0.04), (x, y, z + 0.02), mats.flat("ConeBase", "#e8662e", rough=0.6), coll=C)
    geo.cyl(f"{name}", 0.15, 0.5, (x, y, z + 0.04), mats.flat("Cone", "#ff7a3a", rough=0.5), r2=0.025, segs=16, coll=C)
    geo.cyl(f"{name}_band", 0.098, 0.07, (x, y, z + 0.28), mats.flat("ConeBand", "#fbf6ee", rough=0.5), r2=0.075, segs=16, coll=C)


def _tyre(name, loc, C, rot=(0, 0, 0)):
    geo.cyl(name, 0.33, 0.22, loc, mats.flat("TyreRubber", "#232227", rough=0.8), rot=rot, origin="center", segs=24, coll=C)
    geo.cyl(f"{name}_rim", 0.2, 0.225, loc, mats.flat("TyreHole", "#121115", rough=0.9), rot=rot, origin="center", segs=20, coll=C)


def build(sc, time="day"):
    C = geo.collection("Set")
    rnd = random.Random(21)
    # ground: forecourt, road, verge
    geo.box("Forecourt", (34, 18, 0.15), (0, 2.5, 0.075), mats.pbr("ForecourtPBR", "concrete_floor_01", tint="#d8d2c8",
                                                                      tint_amt=0.4, scale=0.9), coll=C)
    for k in range(8):                                        # oil stains and patched slabs
        geo.box(f"Stain{k}", (rnd.uniform(0.4, 1.2), rnd.uniform(0.3, 0.8), 0.004),
                (rnd.uniform(-6, 6), rnd.uniform(-3, 6), 0.152), mats.flat("Stain", "#8f8a84", rough=0.95, alpha=0.5), coll=C)
    kit.road("GasRoad", -40, 40, -14, -6.4, coll=C, lanes=2)
    kit.sidewalk("GasWalk", -40, 40, -6.4, -6.0, coll=C)
    kit.grass_patch("GasVerge", 11, 17, -5.5, 8, coll=C, n=900)
    # canopy on four posts, a striped fascia with our own word, light panels underneath
    post = mats.painted("CanopyPost", "#f6f2ea", var=0.03)
    for x in (-5.0, 5.0):
        for y in (0.6, 4.4):
            geo.box(f"CPost{x}{y}", (0.4, 0.4, 4.4), (x, y, 2.35), post, bevel=0.05, coll=C)
    geo.box("Canopy", (15, 8, 0.5), (0, 2.5, 4.8), mats.painted("CanopyTop", "#fbf8f1", var=0.03), coll=C)
    # the underside catches the bright forecourt (bounce): a pale panel with a little glow, not a purple hole
    ue = {"night": 0.08, "golden": 0.25}.get(time, 0.35)
    geo.box("CanopyUnder", (14.9, 7.9, 0.02), (0, 2.5, 4.54), mats.flat(f"CanopyUnder{ue}", "#efeae2", rough=0.8, emission="#f3ece2",
                                                                       estr=ue), coll=C)
    # one teal fascia with a cream lip (a three-colour stripe on white echoed a real chain livery)
    geo.box("Fascia", (15.1, 8.1, 0.42), (0, 2.5, 4.8), mats.painted("FasciaTeal", "#2fa89a", var=0.04), coll=C)
    geo.box("FasciaLip", (15.2, 8.2, 0.07), (0, 2.5, 5.04), mats.flat("FasciaLip", "#fbf6ee", rough=0.5), coll=C)
    kit.sign_board("CanopySign", (0, -1.56, 4.42), ["FLAMINGAS"], w=5.0, h=0.7, bg="#fbf6ec", fg="#e2424f", coll=C, posts=False,
                   sizes=[0.5])
    on = time in ("night", "golden")
    panel = mats.unlit(f"CanopyPanel{time}", "#fff1dc", {"night": 0.8, "golden": 0.8}.get(time, 0.75))
    for x in (-4.5, -1.5, 1.5, 4.5):
        for y in (1.2, 3.8):
            geo.box(f"CPanel{x}{y}", (1.6, 0.8, 0.04), (x, y, 4.53), panel, coll=C)
            if time == "night":                    # (8 x 160 W blew the underside, the posts and the pump caps to white)
                setkit.point_light(f"CLight{x}{y}", (x, y, 3.5), energy=30 if abs(x) < 3 else 12, color=(1.0, 0.95, 0.88),
                                   radius=0.6, coll=C)
    # pump islands, bollards, buckets, a bin
    for k, x in enumerate((-2.6, 2.6)):
        geo.box(f"Island{k}", (1.2, 3.8, 0.2), (x, 2.5, 0.25), mats.painted("IslandCurb", "#e9e2d6", var=0.05), bevel=0.04, coll=C)
        pump(f"PumpA{k}", (x, 1.6, 0.35), C, color="#f3ead8")
        pump(f"PumpB{k}", (x, 3.4, 0.35), C, color="#f3ead8")
        for y in (0.45, 4.55):
            geo.cyl(f"Bollard{k}{y}", 0.1, 0.9, (x, y, 0.35), mats.flat("Bollard", "#ffd05a", rough=0.5), segs=14, coll=C)
        geo.cyl(f"Bucket{k}", 0.16, 0.32, (x + 0.45, 0.8, 0.35), mats.flat("Bucket", "#3d6fa8", rough=0.4), segs=16, coll=C)
        geo.cyl(f"Squeegee{k}", 0.012, 0.6, (x + 0.45, 0.8, 0.45), mats.flat("SqHandle", "#2a2a30"), rot=(0.25, 0, 0), segs=6, coll=C)
        kit.trash_can(f"GasBin{k}", (x - 0.45, 0.6, 0.35), coll=C, color="#2f5d55")
    kit.car("GasCar", (-4.4, 2.5, 0.15), math.pi / 2, "#7fd3c7", "sedan", C)
    # the mini-mart (ours): deco block with shop windows, a door, shelves inside, signs
    kit.deco_building("Mart", (-8, 9, 0.15), (16, 7, 5.2), wall="#f7e2c4", trim="#fdf8ee", accent="#ff8fa3", floors=1, coll=C,
                      seed=7, corner_round=False, openings=[(1.0, 6.4), (7.2, 8.8), (9.6, 15.0)], open_h=3.0)
    glass = mats.flat("MartGlass", "#9fd3e0", rough=0.06, spec=0.8, alpha=0.22)          # clear: the shop reads inside
    for k, (x0, x1) in enumerate(((-7.0, -1.6), (-0.8, 0.8), (1.6, 7.0))):
        geo.box(f"MartGlass{k}", (x1 - x0, 0.05, 2.9), ((x0 + x1) / 2, 9.02, 1.6), glass, coll=C)
    geo.box("MartFloorIn", (15.6, 3.0, 0.05), (0, 10.5, 0.17), mats.painted("MartFloor", "#eae4d8", var=0.05), coll=C)
    shelf = mats.painted("MartShelf", "#dfe6ea", var=0.04)
    cols = ["#e94f5c", "#ffd05a", "#4fb7e9", "#7ad07a", "#ff9b6a", "#c8b6f0"]
    for k, x in enumerate((-5.5, -3.0, 3.0, 5.5)):
        geo.box(f"MartShelf{k}", (1.8, 0.5, 1.6), (x, 11.0, 0.95), shelf, coll=C)
        for r in range(3):
            for c in range(6):
                geo.box(f"Goods{k}_{r}_{c}", (0.22, 0.25, 0.3), (x - 0.7 + c * 0.28, 10.8, 0.45 + r * 0.5),
                        mats.flat(f"Goods_{cols[(r + c + k) % 6]}", cols[(r + c + k) % 6], rough=0.6), coll=C)
    geo.box("MartLight", (14, 2, 0.05), (0, 10.8, 3.0), mats.unlit("MartPanelLit", "#fff3e0", 0.9), coll=C)
    setkit.point_light("MartFill", (0, 11.0, 2.6), energy=90 if time == "night" else 220, color=(1.0, 0.96, 0.9), coll=C)
    for k, (x, word, bg) in enumerate(((-5.6, "COLD SODA", "#ff6f91"), (-3.0, "SNACKS", "#ffd05a"), (3.3, "HOT DOGS", "#7fd3ff"),
                                       (5.8, "ICE 2 FOR 5", "#c8f07a"))):     # window posters, our own words
        kit.sign_board(f"Poster{k}", (x, 9.05, 1.9), [word], w=1.3, h=0.5, bg=bg, fg="#2a2530", coll=C, posts=False, sizes=[0.17])
    kit.sign_board("MartSign", (0, 8.9, 3.6), ["MINI MART"], w=5.2, h=0.9, bg="#5ec8c0", fg="#fbf6ec", coll=C, posts=False,
                   sizes=[0.55])
    kit.sign_board("MartOpen", (-4.0, 8.95, 2.5), ["OPEN"], w=1.1, h=0.4, bg="#ff6f91", fg="#fff6ea", coll=C, posts=False, sizes=[0.24])
    kit.sign_board("MartCold", (4.4, 8.95, 2.5), ["ICE COLD"], w=1.6, h=0.4, bg="#7fd3ff", fg="#203a5a", coll=C, posts=False,
                   sizes=[0.2])
    # forecourt dressing: ice chest, propane cage, air pump, news box, bench, oil display, palms, hedge, poles
    kit.ice_chest("GasIce", (-4.6, 8.6, 0.15), coll=C, word="ICE")
    cage = mats.flat("Cage", "#c9ccd3", rough=0.3, metal=0.9)
    geo.box("PropaneCage", (1.6, 0.8, 1.5), (-7.0, 8.4, 0.9), mats.flat("CageFrame", "#c9ccd3", rough=0.3, metal=0.9, alpha=0.25),
            coll=C)
    for k in range(6):
        geo.cyl(f"Propane{k}", 0.15, 0.55, (-7.55 + (k % 3) * 0.55, 8.2 + (k // 3) * 0.4, 0.2), mats.flat("PropaneT", "#f6f3ec",
                                                                                                         rough=0.4), segs=16, coll=C)
    geo.box("AirPump", (0.5, 0.4, 1.3), (7.6, 6.2, 0.8), mats.painted("AirPump", "#e2424f", var=0.05), bevel=0.05, coll=C)
    geo.tube("AirHose", [(7.6, 6.0, 1.2), (7.2, 5.6, 0.5), (7.0, 5.9, 0.2)], 0.02, mats.flat("Hose", "#1b1a1e"), C)
    kit.newsbox("GasNews", (2.2, 8.7, 0.15), coll=C, word="DAILY TIDE")
    kit.bench("GasBench", (3.6, 8.5, 0.15), yaw=0.0, coll=C)
    for k in range(3):
        geo.box(f"OilCase{k}", (0.6, 0.4, 0.3), (5.6, 8.5, 0.3 + 0.3 * k), mats.flat(f"Oil{k}", ("#ffd05a", "#3d6fa8", "#e2424f")[k],
                                                                                         rough=0.5), coll=C)
    for k, (x, y) in enumerate(((-11.5, 7.0), (12.0, 6.0), (-13.0, -2.0), (13.5, -3.0))):
        kit.palm(f"GasPalm{k}", (x, y, 0.15), h=rnd.uniform(6.5, 8.5), seed=k + 9, coll=C)
    kit.hedge("GasHedge", (-10.0, 2.0, 0.15), (1.2, 6.0, 0.8), coll=C)
    for k, x in enumerate((-22.0, -8.0, 6.0, 20.0)):
        kit.utility_pole(f"GasPole{k}", (x, -15.0, 0.0), coll=C)
    for a, b in ((-22.0, -8.0), (-8.0, 6.0), (6.0, 20.0)):
        kit.wire(f"GasWire{a}", (a, -15.0, 8.6), (b, -15.0, 8.6), sag=0.5, coll=C)
    # the price pylon (our brand word, plain digits)
    geo.box("PylonPost", (0.35, 0.35, 6.5), (-6.8, 6.5, 3.4), mats.painted("PylonPost", "#f6f2ea", var=0.03), coll=C)
    kit.sign_board("Pylon", (-6.8, 6.35, 5.4), ["FLAMINGAS", "REG 3.19", "PLUS 3.39"], w=2.4, h=1.9, bg="#fbf6ec", fg="#2f5d55",
                   coll=C, posts=False, sizes=[0.3, 0.28, 0.28])
    kit.skyline("GasFar", -80, 80, 60, coll=C, seed=31, hmin=6, hmax=22)
    # the near forecourt (the wide's lower third, x -1.5 .. 2.6, y -3 .. -1): the A-frame sign with our own words, cones,
    # painted bay lines and arrows, dark oil stains, a drain, a tyre stack, a mop bucket, a washer-fluid jug, a coffee cup
    AX, AY, AYAW = 1.55, -1.95, 0.3
    white = mats.painted("AFrame", "#fbf6ec", var=0.03)
    for s_ in (-1, 1):
        px, py = AX - math.sin(AYAW) * s_ * 0.18, AY + math.cos(AYAW) * s_ * 0.18
        geo.box(f"AFrame{s_}", (0.7, 0.04, 1.0), (px, py, 0.62), white, rot=(s_ * 0.18, 0, AYAW), coll=C)
    kit.sign_board("AFrameSign", (AX + math.sin(AYAW) * 0.22, AY - math.cos(AYAW) * 0.22, 0.4), ["CAR WASH", "$5"], w=0.62, h=0.55,
                   bg="#fbf6ec", fg="#e2424f", coll=C, posts=False, sizes=[0.12, 0.16], yaw=AYAW)
    for k, (x, y) in enumerate(((0.95, -2.75), (2.45, -2.4), (-0.85, -2.45), (0.75, -1.05), (-0.6, 0.3))):
        _cone(f"Cone{k}", (x, y, 0.15), C)
    line = mats.painted("BayLine", "#f4efe2", var=0.04, bump=0.02)
    for k, x in enumerate((-1.45, 3.05)):                 # bay lines either side of the near lane
        geo.box(f"BayLine{k}", (0.12, 5.2, 0.004), (x, -1.6, 0.152), line, coll=C)
    geo.box("BayStop", (4.5, 0.25, 0.004), (0.8, -0.3, 0.152), line, coll=C)
    for k, (x, y) in enumerate(((0.9, -1.0), (0.9, 2.0))):  # painted arrows toward the pumps
        geo.box(f"ArrowShaft{k}", (0.22, 1.0, 0.004), (x, y, 0.152), line, coll=C)
        bm = bmesh.new()
        vs = [bm.verts.new(v) for v in ((x - 0.4, y + 0.5, 0.153), (x + 0.4, y + 0.5, 0.153), (x, y + 1.05, 0.153))]
        bm.faces.new(vs)
        geo.obj_from_bm(f"ArrowHead{k}", bm, line, coll=C)
    geo.text("SlowWord", "SLOW", size=0.42, loc=(0.2, -2.35, 0.153), rot=(0, 0, 0.32), mat=line, font=kit.font("Bungee-Regular.ttf"),
             coll=C)
    stain = mats.flat("StainDark", "#7a746d", rough=0.9, alpha=0.45)
    for k, (x, y, sx, sy) in enumerate(((0.3, -1.4, 0.9, 0.6), (1.9, -1.2, 0.6, 0.45), (-1.0, 0.0, 0.8, 0.5),
                                        (-0.4, -1.0, 0.5, 0.35))):
        geo.cyl(f"StainD{k}", 0.5, 0.003, (x, y, 0.151), stain, segs=20, coll=C).scale = (sx, sy, 1.0)
    geo.box("Drain", (0.6, 0.35, 0.01), (-0.2, -2.0, 0.152), mats.flat("DrainIron", "#4a4750", metal=0.6, rough=0.5), coll=C)
    for j in range(6):
        geo.box(f"DrainSlot{j}", (0.035, 0.28, 0.004), (-0.45 + j * 0.1, -2.0, 0.158), mats.flat("DrainSlot", "#1d1b22"), coll=C)
    for j in range(3):                                     # a stack of used tyres
        _tyre(f"TyreStack{j}", (-1.35, -1.55, 0.27 + j * 0.23), C)
    _tyre("TyreLean", (-1.0, -1.25, 0.48), C, rot=(1.35, 0, 0.5))
    geo.cyl("MopBucket", 0.22, 0.36, (2.05, -1.05, 0.15), mats.flat("MopBucket", "#ffd05a", rough=0.4), r2=0.25, segs=20, coll=C)
    geo.cyl("MopHandle", 0.015, 1.3, (2.1, -1.0, 0.3), mats.flat("SqHandle", "#2a2a30"), rot=(0.2, -0.15, 0), segs=6, coll=C)
    geo.box("WasherJug", (0.2, 0.14, 0.3), (2.45, -1.35, 0.3), mats.flat("WasherJug", "#4fb7e9", rough=0.3, alpha=0.9), bevel=0.03,
            coll=C)
    geo.cyl("CoffeeCup", 0.04, 0.12, (0.05, -2.55, 0.15), mats.flat("CupWhite", "#fbf6ee"), r2=0.05, segs=12, coll=C)
    geo.cyl("CoffeeLid", 0.052, 0.015, (0.05, -2.55, 0.27), mats.flat("CupLid", "#e2424f"), segs=12, coll=C)
    kit.car("GasRoadCar", (-12.0, -11.8, 0.0), 0.0, "#ffd05a", "wagon", C)
    if time == "night":
        setkit.point_light("MartGlow", (0, 7.4, 2.8), energy=45, color=(1.0, 0.95, 0.85), coll=C)
    return {}
