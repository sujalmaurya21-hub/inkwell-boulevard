# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Mr Miro
"""A mansion terrace by the sea (ours): travertine pavers, a big pool (x -5 .. 4, y 0.4 .. 5.4) with floats, a white
streamline-moderne house on the left (front face y = 9, rounded corner at x = -1) with tall sliding glass doors and a
lit living room behind them, loungers and umbrellas, a brass bar cart, statues of our own design (marble flamingos, a gold
bust of a round-headed tycoon in sunglasses, a big ring sculpture), palms, hedges and topiary, and a glass balustrade at
y = 12 with the open sea beyond. Made-up words only."""
import math
import random

import bpy

import bottles
import core
import geo
import kit
import mats
import props
import setkit

SUN = {"day": (-0.6, -0.65, 0.55), "golden": (-0.8, -0.45, 0.18)}
MAIN = "pool_edge"
SPOTS = {
    "pool_edge": dict(loc=(1.2, -0.75, 0.15), yaw=0.25, kind="stand"),
    "bar_cart": dict(loc=(2.75, -0.55, 0.15), yaw=-1.2, kind="stand"),
    "lounger_sit": dict(loc=(5.6, 1.5, 0.5), yaw=0.0, kind="sit"),
    "glass_doors": dict(loc=(-5.6, 8.3, 0.15), yaw=0.15, kind="stand"),
    "balustrade": dict(loc=(3.2, 11.3, 0.15), yaw=math.pi, kind="stand"),
    "statue": dict(loc=(-6.9, 1.8, 0.15), yaw=0.6, kind="stand"),
    "coping_sit": dict(loc=(-2.0, -0.05, 0.2), yaw=0.0, kind="sit"),
    "walk_in": dict(loc=(-5.6, 8.3, 0.15), yaw=-2.95, kind="walk_in", to=(1.2, -0.75, 0.15)),
    "walk_out": dict(loc=(1.2, -0.75, 0.15), yaw=math.pi / 2, kind="walk_out", to=(9.0, -0.75, 0.15)),
}
CAMS = {
    "wide": ((3.6, -4.7, 1.15), (0.2, 7.0, 1.3), 20),
    "medium": ((1.78, -2.95, 1.55), (1.2, -0.75, 1.0), 35),
    "close": ((1.5, -2.2, 1.5), (1.2, -0.75, 1.13), 50),
}

FONT = "Bungee-Regular.ttf"
Z = 0.15            # terrace top


class _G:
    def __init__(self, name, loc, yaw, C):
        self.root = geo.empty(name, loc, C)
        self.root.rotation_euler = (0, 0, yaw)
        self.name, self.C, self.n = name, C, 0

    def _p(self, ob):
        ob.parent = self.root
        self.n += 1
        return ob

    def box(self, size, loc, mat, **kw):
        return self._p(geo.box(f"{self.name}_{self.n}", size, loc, mat, coll=self.C, **kw))

    def cyl(self, r, h, loc, mat, **kw):
        return self._p(geo.cyl(f"{self.name}_{self.n}", r, h, loc, mat, coll=self.C, **kw))

    def sphere(self, r, loc, mat, **kw):
        return self._p(geo.sphere(f"{self.name}_{self.n}", r, loc=loc, mat=mat, coll=self.C, **kw))

    def tube(self, pts, r, mat, **kw):
        return self._p(geo.tube(f"{self.name}_{self.n}", pts, r, mat, self.C, **kw))


def _brass():
    return mats.flat("Brass", "#d9b25a", rough=0.28, metal=1.0)


def _marble():
    return mats.painted("StatueMarble", "#f4f1ea", var=0.06, scale=2.0, detail_scale=30, bump=0.03, rough=0.35, base2="#e6e1d6")


def _flamingo_statue(name, loc, yaw, C):
    """A marble flamingo on one leg on a fluted plinth (ours)."""
    g = _G(name, loc, yaw, C)
    m = _marble()
    g.box((0.6, 0.6, 0.9), (0, 0, 0.45), mats.painted("Plinth", "#e8dccb", var=0.05), bevel=0.02)
    g.box((0.7, 0.7, 0.08), (0, 0, 0.94), m, bevel=0.02)
    g.cyl(0.025, 0.75, (0, 0, 0.98), m, segs=8)
    g.tube([(0, 0, 1.4), (0.12, 0.0, 1.32), (0.15, 0, 1.25)], 0.02, m)               # the tucked leg
    g.sphere(0.2, (0, 0, 1.85), m, scale=(1.5, 0.85, 0.9))
    g.tube([(0.22, 0, 1.9), (0.32, 0, 2.15), (0.24, 0, 2.4), (0.3, 0, 2.55)], 0.04, m)
    g.sphere(0.08, (0.33, 0, 2.58), m)
    g.cyl(0.035, 0.18, (0.38, 0, 2.55), m, r2=0.012, rot=(0, 2.2, 0), segs=10)
    g.sphere(0.12, (-0.25, 0, 1.95), m, scale=(1.4, 0.5, 0.6))                         # tail feathers
    return g


def _bust(name, loc, yaw, C):
    """A gold bust of a round-headed tycoon in sunglasses on a column (ours)."""
    g = _G(name, loc, yaw, C)
    gold = mats.flat("BustGold", "#e3b84a", rough=0.22, metal=1.0)
    m = _marble()
    g.cyl(0.3, 1.0, (0, 0, 0), m, segs=24)
    g.box((0.7, 0.7, 0.08), (0, 0, 1.0), m, bevel=0.02)
    g.box((0.62, 0.36, 0.3), (0, 0, 1.23), gold, bevel=0.1, segs=3)                  # shoulders
    g.sphere(0.32, (0, 0, 1.7), gold, segs=32, rings=16)
    g.box((0.42, 0.05, 0.1), (0, -0.3, 1.74), mats.flat("BustShades", "#1b1a1e", rough=0.1, spec=0.9), bevel=0.03)
    g.sphere(0.12, (0, 0.02, 2.02), gold, scale=(1.6, 1.2, 0.5))                       # a quiff
    g.box((0.4, 0.04, 0.12), (0, -0.37, 1.07), _brass())
    return g


def build(sc, time="day"):
    C = geo.collection("Set")
    rnd = random.Random(31)
    night, golden = time == "night", time == "golden"
    # ---------------------------------------------------------------- the sea, the drop, the far shore
    kit.sea("MPSea", -150, 150, 13.0, 300, z=-0.7, coll=C, shallow="#46d6cf", deep="#1a86b8")
    kit.foam_line("MPFoam", -40, 40, 14.3, coll=C)
    for k, ob in enumerate([o for o in C.objects if o.name.startswith("MPFoam")]):
        ob.location.z = -0.68
    geo.box("Cliff", (60, 2.0, 1.1), (0, 13.1, -0.2), mats.pbr("CliffStone", "brushed_concrete", tint="#e3d2b8", tint_amt=0.6, scale=2.0),
            coll=C)
    setkit.boat("Yacht", (9.0, 30.0, -0.7), yaw=0.3, L=11.0, W=3.2, hull="#fbf8f1", stripe="#2f5d55", coll=C, mast=True)
    setkit.boat("Yacht2", (24.0, 60.0, -0.7), yaw=-0.5, L=9.0, W=2.8, hull="#ffc4cf", stripe="#3d6fa8", coll=C, mast=True)
    for k, (x, y, z) in enumerate(((6.0, 20.0, 5.0), (-3.0, 26.0, 6.5), (10.0, 16.0, 4.0))):
        kit.gull(f"MPGull{k}", (x, y, z), span=0.8, flap=0.2 + 0.1 * k, yaw=0.7 * k, coll=C)
    # ---------------------------------------------------------------- the terrace (travertine) around the pool
    # (night: the stone is shown in its dark-blue moonlit value so the deck goes dark around the warm and cyan pools of light)
    trav = mats.painted(f"TravertineClean_{time}", "#f3e9d8" if not night else "#8a8494", var=0.05, scale=1.2, detail_scale=26, bump=0.04,
                        rough=0.55, base2="#fbf4e8" if not night else "#948ea0")
    PX0, PX1, PY0, PY1 = -5.0, 4.0, 0.4, 5.4
    for nm, (x0, x1, y0, y1) in (("TerS", (-16, 14, -12, PY0)), ("TerN", (-16, 14, PY1, 12.0)), ("TerW", (-16, PX0, PY0, PY1)),
                                 ("TerE", (PX1, 14, PY0, PY1))):
        geo.box(nm, (x1 - x0, y1 - y0, Z), ((x0 + x1) / 2, (y0 + y1) / 2, Z / 2), trav, coll=C)
    joint = mats.flat("PaverJoint", "#cbb898", rough=0.9)
    for k in range(-16, 15):                                                # paver joints (1.2 m slabs)
        x = k * 1.2
        if PX0 < x < PX1:
            for y0, y1 in ((-12, PY0), (PY1, 12)):
                geo.box(f"PJx{k}{y0}", (0.03, y1 - y0, 0.004), (x, (y0 + y1) / 2, Z + 0.002), joint, coll=C)
        else:
            geo.box(f"PJx{k}", (0.03, 24, 0.004), (x, 0, Z + 0.002), joint, coll=C)
    for k in range(-10, 11):
        y = k * 1.2
        if PY0 < y < PY1:
            for x0, x1 in ((-16, PX0), (PX1, 14)):
                geo.box(f"PJy{k}{x0}", (x1 - x0, 0.03, 0.004), ((x0 + x1) / 2, y, Z + 0.002), joint, coll=C)
        else:
            geo.box(f"PJy{k}", (30, 0.03, 0.004), (-1, y, Z + 0.002), joint, coll=C)
    # ---------------------------------------------------------------- the pool: basin, mosaic band, coping, water, floats, ladder
    tile = mats.pbr("PoolTile", "square_tiles_03", tint="#8fd8e8", tint_amt=0.7, scale=0.6)
    geo.box("PoolFloor", (PX1 - PX0, PY1 - PY0, 0.1), ((PX0 + PX1) / 2, (PY0 + PY1) / 2, -1.45), tile, coll=C)
    for nm, size, loc in (("PoolWS", (PX1 - PX0, 0.1, 1.6), ((PX0 + PX1) / 2, PY0 - 0.05, -0.65)),
                          ("PoolWN", (PX1 - PX0, 0.1, 1.6), ((PX0 + PX1) / 2, PY1 + 0.05, -0.65)),
                          ("PoolWW", (0.1, PY1 - PY0, 1.6), (PX0 - 0.05, (PY0 + PY1) / 2, -0.65)),
                          ("PoolWE", (0.1, PY1 - PY0, 1.6), (PX1 + 0.05, (PY0 + PY1) / 2, -0.65))):
        geo.box(nm, size, loc, tile, coll=C)
    band = mats.flat("MosaicBand", "#2f7fb0", rough=0.3, spec=0.6)
    for nm, size, loc in (("BandS", (PX1 - PX0, 0.02, 0.12), ((PX0 + PX1) / 2, PY0 + 0.01, 0.02)),
                          ("BandN", (PX1 - PX0, 0.02, 0.12), ((PX0 + PX1) / 2, PY1 - 0.01, 0.02)),
                          ("BandW", (0.02, PY1 - PY0, 0.12), (PX0 + 0.01, (PY0 + PY1) / 2, 0.02)),
                          ("BandE", (0.02, PY1 - PY0, 0.12), (PX1 - 0.01, (PY0 + PY1) / 2, 0.02))):
        geo.box(nm, size, loc, band, coll=C)
    cop = mats.painted(f"Coping_{time}", "#fbf8f1" if not night else "#a8a6b8", var=0.04, rough=0.5)
    for nm, size, loc in (("CopS", (PX1 - PX0 + 0.8, 0.4, 0.06), ((PX0 + PX1) / 2, PY0 - 0.2, Z + 0.03)),
                          ("CopN", (PX1 - PX0 + 0.8, 0.4, 0.06), ((PX0 + PX1) / 2, PY1 + 0.2, Z + 0.03)),
                          ("CopW", (0.4, PY1 - PY0, 0.06), (PX0 - 0.2, (PY0 + PY1) / 2, Z + 0.03)),
                          ("CopE", (0.4, PY1 - PY0, 0.06), (PX1 + 0.2, (PY0 + PY1) / 2, Z + 0.03))):
        geo.box(nm, size, loc, cop, bevel=0.015, coll=C)
    wm = mats.water(f"PoolWater_{time}", shallow="#7fe8ec", deep="#2fb8dc", wave_scale=1.6)
    if night:                                                               # the pool lights glow under the water
        for nd in wm.node_tree.nodes:
            if nd.type == "BSDF_PRINCIPLED":
                nd.inputs["Emission Color"].default_value = (0.25, 0.85, 1.0, 1.0)
                nd.inputs["Emission Strength"].default_value = 0.12
    geo.plane("PoolWater", PX1 - PX0, PY1 - PY0, loc=((PX0 + PX1) / 2, (PY0 + PY1) / 2, 0.02), mat=wm, coll=C)
    g = _G("Ladder", (PX1 - 0.25, 2.2, Z), -math.pi / 2, C)                 # a chrome ladder on the east side
    chrome = mats.flat("Chrome", "#c9ced6", rough=0.32, metal=1.0)
    for sx in (-0.25, 0.25):
        g.tube([(sx, 0.35, 0.0), (sx, 0.3, 0.6), (sx, 0.0, 0.75), (sx, -0.2, 0.5), (sx, -0.25, -0.6)], 0.022, chrome)
    for k in range(3):
        g.box((0.5, 0.08, 0.03), (0, -0.25, -0.1 - k * 0.25), chrome)
    # floats: a pink flamingo ring, a donut ring, a lilo
    fl = _G("FlamFloat", (-1.6, 3.2, 0.06), 0.6, C)
    pk = mats.flat("FloatPink", "#ff6f91", rough=0.25, spec=0.7, coat=0.4)
    for k in range(12):
        a = k * math.pi / 6
        fl.sphere(0.2, (0.45 * math.cos(a), 0.45 * math.sin(a), 0.0), pk, scale=(1, 1, 0.8), segs=16, rings=8)
    fl.tube([(0.55, 0, 0.1), (0.75, 0, 0.5), (0.62, 0, 0.85), (0.72, 0, 0.95)], 0.07, pk)
    fl.sphere(0.12, (0.75, 0, 0.98), pk)
    fl.cyl(0.04, 0.16, (0.85, 0, 0.96), mats.flat("FloatBill", "#2a2530"), r2=0.015, rot=(0, 2.0, 0), segs=10)
    dn = _G("DonutFloat", (2.0, 4.1, 0.06), 0.0, C)
    for k in range(12):
        a = k * math.pi / 6
        dn.sphere(0.17, (0.38 * math.cos(a), 0.38 * math.sin(a), 0.0), mats.flat("FloatTan", "#f2c27a", rough=0.3, coat=0.3), scale=(1, 1, 0.8),
                  segs=14, rings=8)
        dn.sphere(0.13, (0.38 * math.cos(a), 0.38 * math.sin(a), 0.07), mats.flat("FloatIcing", "#ff9fc8", rough=0.25, coat=0.4),
                  scale=(1, 1, 0.6), segs=14, rings=8)
    geo.box("Lilo", (0.8, 1.9, 0.14), (-3.6, 1.8, 0.09), mats.flat("LiloMint", "#7fe0c0", rough=0.3, coat=0.4), bevel=0.06, segs=3,
            rot=(0, 0, 0.3), coll=C)
    for k in range(5):
        geo.box(f"LiloRib{k}", (0.82, 0.04, 0.15), (-3.6 - 0.3 * math.sin(0.3) * (k - 2) * 1.0, 1.8 + 0.33 * (k - 2) * math.cos(0.3), 0.1),
                mats.flat("LiloRib", "#5fc8a8", rough=0.3), rot=(0, 0, 0.3), coll=C)
    geo.sphere("BeachBall", 0.18, loc=(0.4, 1.5, 0.12), mat=mats.flat("BallWhite", "#fff6ea", rough=0.3), coll=C)
    for k, col in enumerate(("#ff6f91", "#ffd05a", "#5ec8c0")):
        geo.sphere(f"BeachBallP{k}", 0.181, loc=(0.4, 1.5, 0.12), mat=mats.flat(f"BallP_{col}", col, rough=0.3), coll=C,
                   scale=(0.35 if k == 0 else 1.0, 1.0 if k == 0 else 0.35, 1.0) if k < 2 else (0.7, 0.7, 1.0))
    # ---------------------------------------------------------------- the house: streamline moderne, white, glass doors
    white = mats.pbr(f"HouseStucco_{time}", "white_stucco_02", tint="#fbf7ef" if not night else "#a9a6bc", tint_amt=0.85, scale=3.0)
    mint = mats.painted("HouseMint", "#7fd3c7", var=0.04)
    HX0, HX1, HY = -16.0, -1.0, 9.0
    geo.box("HouseBack", (HX1 - HX0, 6.0, 7.2), ((HX0 + HX1) / 2, HY + 4.0, 3.6), white, coll=C)
    geo.box("HouseFloor", (HX1 - HX0, 6.0, 0.1), ((HX0 + HX1) / 2, HY + 3.0, Z + 0.05), mats.pbr("HouseFloorT", "terrazzo_tiles", tint="#f3ece0",
            tint_amt=0.5, scale=1.6), coll=C)
    geo.box("HouseUpper", (HX1 - HX0, 1.2, 3.4), ((HX0 + HX1) / 2, HY + 0.6, 5.5), white, coll=C)       # upper storey face
    geo.box("HouseSlab", (HX1 - HX0 + 1.2, 2.8, 0.3), ((HX0 + HX1) / 2 - 0.6, HY - 0.6, 3.75), white, coll=C)   # the deep overhang
    geo.box("HouseRoof", (HX1 - HX0 + 1.6, 3.0, 0.3), ((HX0 + HX1) / 2 - 0.8, HY - 0.1, 7.35), white, coll=C)
    for k in range(3):                                                      # speed lines on the slab edge
        geo.box(f"Speed{k}", (HX1 - HX0 + 1.25, 0.04, 0.05), ((HX0 + HX1) / 2 - 0.6, HY - 2.0, 3.65 + k * 0.1 - 0.1), mint, coll=C)
    geo.cyl("HouseCorner", 2.2, 7.2, (HX1, HY + 2.2, 0.0), white, segs=48, coll=C)
    for k in range(3):
        geo.cyl(f"CornerBand{k}", 2.23, 0.06, (HX1, HY + 2.2, 4.6 + k * 0.18), mint, segs=48, coll=C)
    for k, a in enumerate((-0.4, 0.2, 0.8)):                                # porthole windows on the curve
        x, y = HX1 + 2.21 * math.cos(a), HY + 2.2 + 2.21 * math.sin(a) * -1
        geo.cyl(f"Port{k}", 0.32, 0.1, (x, y, 5.6), mats.flat("PortGlass", "#2a4b5c", rough=0.05, spec=0.9), rot=(math.pi / 2, 0, math.pi / 2 - a),
                origin="center", segs=24, coll=C)
        geo.cyl(f"PortRim{k}", 0.38, 0.08, (x, y, 5.6), _brass(), rot=(math.pi / 2, 0, math.pi / 2 - a), origin="center", segs=24, coll=C)
    # ground floor: tall sliding glass doors with thin frames, the living room lit behind
    frame = mats.flat("DoorFrame", "#f6f3ec", rough=0.35, metal=0.2)
    glass = mats.flat("DoorGlass", "#7fa6b6", rough=0.04, spec=0.9, alpha=0.32)
    for k in range(8):
        x = HX0 + 1.2 + k * 1.7
        geo.box(f"DGlass{k}", (1.62, 0.04, 3.3), (x, HY, Z + 1.65), glass, coll=C)
        geo.box(f"DFrame{k}", (0.06, 0.12, 3.3), (x - 0.83, HY, Z + 1.65), frame, coll=C)
        geo.box(f"DHandle{k}", (0.03, 0.06, 0.5), (x + 0.65, HY - 0.06, Z + 1.1), _brass(), coll=C)
    geo.box("DFrameT", (HX1 - HX0, 0.14, 0.08), ((HX0 + HX1) / 2, HY, Z + 3.32), frame, coll=C)
    geo.box("DFrameB", (HX1 - HX0, 0.14, 0.05), ((HX0 + HX1) / 2, HY, Z + 0.025), frame, coll=C)
    room_e = {"day": 0.25, "golden": 0.7, "night": 2.2}[time]
    geo.box("LivingWall", (HX1 - HX0, 0.1, 3.4), ((HX0 + HX1) / 2, HY + 5.6, Z + 1.7), mats.flat(f"LivingWall{time}", "#f7d9c4",
            emission="#ffd9b0", estr=room_e * 0.35), coll=C)
    sofa = mats.pbr("SofaFab", "rough_linen", tint="#ff8fa3", tint_amt=0.8, scale=0.4)
    geo.box("Sofa", (3.6, 1.0, 0.45), (-9.0, HY + 3.0, Z + 0.33), sofa, bevel=0.08, segs=3, coll=C)
    geo.box("SofaBack", (3.6, 0.3, 0.6), (-9.0, HY + 3.45, Z + 0.75), sofa, bevel=0.08, segs=3, coll=C)
    props.cc0("coffee_table_round_01", (-9.0, HY + 1.8, Z + 0.1), coll=C)
    for k, (x, col) in enumerate(((-12.5, "#5ec8c0"), (-5.0, "#ffd05a"))):           # big abstract canvases inside
        geo.box(f"Canvas{k}", (1.6, 0.04, 1.2), (x, HY + 5.53, Z + 1.9), mats.flat(f"Canvas_{col}", col, rough=0.7), coll=C)
        geo.sphere(f"CanvasDot{k}", 0.3, loc=(x + 0.2, HY + 5.5, Z + 1.95), mat=mats.flat("CanvasPink", "#ff6f91"), scale=(1, 0.1, 1), coll=C)
    for k, x in enumerate((-13.0, -6.0)):                                    # floor lamps (glow in the evening)
        geo.cyl(f"FLampPole{k}", 0.02, 1.6, (x, HY + 4.5, Z), _brass(), segs=8, coll=C)
        geo.cyl(f"FLampShade{k}", 0.25, 0.35, (x, HY + 4.5, Z + 1.5), mats.flat(f"Shade{time}", "#fff3dc", emission="#ffd9a0",
                estr=room_e * 2), r2=0.18, segs=20, coll=C)
        if time != "day":
            setkit.point_light(f"FLampL{k}", (x, HY + 4.2, Z + 1.5), energy={"golden": 60, "night": 90}[time], color=(1.0, 0.75, 0.5),
                               radius=0.3, coll=C).data.use_shadow = False
    props.cc0("ceiling_fan", (-9.0, HY + 3.0, 3.55), coll=C)
    # upper storey: a long band window + a glass-railed balcony
    geo.box("UpWin", (10.0, 0.1, 1.2), (-9.5, HY + 0.02, 5.4), mats.flat("UpGlass", "#2a4b5c", rough=0.05, spec=0.9), coll=C)
    geo.box("UpWinFr", (10.2, 0.12, 0.06), (-9.5, HY - 0.02, 6.03), frame, coll=C)
    geo.box("UpWinFrB", (10.2, 0.12, 0.06), (-9.5, HY - 0.02, 4.77), frame, coll=C)
    for k in range(9):
        geo.box(f"UpMul{k}", (0.05, 0.12, 1.2), (-14.5 + k * 1.25, HY - 0.02, 5.4), frame, coll=C)
    geo.box("BalcGlass", (HX1 - HX0 + 1.0, 0.03, 0.9), ((HX0 + HX1) / 2 - 0.5, HY - 1.95, 4.35), mats.flat("BalcGlass", "#cfe8ec",
            rough=0.03, alpha=0.2), coll=C)
    geo.box("BalcRail", (HX1 - HX0 + 1.0, 0.06, 0.05), ((HX0 + HX1) / 2 - 0.5, HY - 1.95, 4.82), _brass(), coll=C)
    # house-front planting: a low hedge band and boxwood balls in white planters, two marble flamingos at the doors
    kit.hedge("HouseHedge", (-14.0, HY - 0.6, Z), (3.5, 0.8, 0.7), coll=C, seed=3)
    for k, x in enumerate((-10.6, -2.6)):
        _flamingo_statue(f"FlamStatue{k}", (x, HY - 0.9, Z), 0.3 if k == 0 else -0.3, C)
    for k, (x, y) in enumerate(((-7.6, HY - 0.8), (-3.6, HY - 0.8), (-0.3, 7.5))):
        geo.box(f"Planter{k}", (0.8, 0.8, 0.7), (x, y, Z + 0.35), mats.painted("PlanterWhite", "#fbf8f1", var=0.03), bevel=0.04, coll=C)
        geo.sphere(f"Topiary{k}", 0.5, loc=(x, y, Z + 1.15), mat=mats.painted("Hedge", "#3e7f35", var=0.25, scale=3, detail_scale=30,
                   bump=0.6, rough=0.85, base2="#6fb043"), coll=C, segs=20, rings=12)
    # ---------------------------------------------------------------- statues by the pool + the ring sculpture by the sea
    _bust("Bust", (-6.4, 3.0, Z), 0.9, C)
    ring = _G("RingSculpt", (7.0, 10.6, Z), -0.5, C)
    ring.box((1.4, 0.8, 0.4), (0, 0, 0.2), _marble(), bevel=0.03)
    ring.tube([(1.0 * math.cos(a), 0, 1.45 + 1.0 * math.sin(a)) for a in [i / 24 * 2 * math.pi for i in range(24)]], 0.1,
              mats.flat("RingGold", "#e3b84a", rough=0.25, metal=1.0), cyclic=True)
    # ---------------------------------------------------------------- the glass balustrade at the terrace edge
    for k in range(-1, 14):
        x = -1.0 + k * 1.0
        geo.box(f"BalPost{k}", (0.06, 0.06, 1.05), (x, 11.9, Z + 0.52), mats.flat("Chrome", "#c9ced6", rough=0.32, metal=1.0), coll=C)
    geo.box("BalGlass", (14.0, 0.02, 0.95), (5.5, 11.9, Z + 0.5), mats.flat("BalcGlass", "#cfe8ec", rough=0.03, alpha=0.2), coll=C)
    geo.box("BalTop", (14.1, 0.08, 0.05), (5.5, 11.9, Z + 1.06), _brass(), coll=C)
    # ---------------------------------------------------------------- loungers, umbrellas, towels, the bar cart, side tables
    for k, (x, y, col) in enumerate(((5.6, 2.0, "#5ec8c0"), (7.0, 2.0, "#ff8fa3"), (8.4, 2.0, "#5ec8c0"),
                                     (-2.6, 7.4, "#ffd05a"), (-0.4, 9.2, "#ffd05a"))):
        props.lounger(f"Lounger{k}", (x, y, Z), yaw=0.0 if k < 3 else math.pi + 0.3, coll=C, color=col)
    kit.towel("TowelA", (7.0, 1.9, Z + 0.4), color="#fff6ea", stripe="#ff6f91", coll=C)
    kit.umbrella("UmbA", (6.3, 3.4, Z), color="#ff8fa3", coll=C)
    kit.umbrella("UmbB", (-1.6, 8.6, Z), color="#5ec8c0", coll=C)
    for k, (x, y) in enumerate(((6.3, 1.2), (7.7, 1.2))):
        props.side_table(f"SideT{k}", (x, y, Z), coll=C)
    for k, (x, y, col) in enumerate(((6.4, 1.15, "#ff8a3d"), (7.65, 1.25, "#7fd3ff"))):
        c_ = props.cocktail(f"Cocktail{k}", col, coll=C)
        c_.location = (x, y, Z + 0.6)
    cart = _G("BarCart", (2.55, -1.55, Z), -0.35, C)                            # the brass bar cart
    for z in (0.28, 0.78):
        cart.box((0.9, 0.5, 0.025), (0, 0, z), mats.flat("CartGlass", "#cfe8ec", rough=0.05, alpha=0.4))
        cart.tube([(-0.45, -0.25, z), (0.45, -0.25, z), (0.45, 0.25, z), (-0.45, 0.25, z)], 0.012, _brass(), cyclic=True)
    for sx in (-0.45, 0.45):
        for sy in (-0.25, 0.25):
            cart.cyl(0.012, 0.85, (sx, sy, 0.1), _brass(), segs=8)
        cart.cyl(0.1, 0.03, (sx, -0.27, 0.1), mats.flat("CartWheel", "#2a2530"), rot=(0, math.pi / 2, 0), origin="center", segs=16)
    cart.tube([(0.45, -0.25, 0.95), (0.62, 0.0, 0.95), (0.45, 0.25, 0.95)], 0.014, _brass())
    for k in range(5):
        bottles.place((1, 4, 7, 2, 9)[k], (-0.35 + k * 0.17, 0.05, 0.8), rot_z=0.3 * k, coll=C, name=f"CartBtl{k}").parent = cart.root
    cart.cyl(0.1, 0.18, (0.25, -0.05, 0.29), mats.flat("IceBucket", "#d9dee4", rough=0.2, metal=0.9), segs=20)
    for k in range(4):
        cart.sphere(0.03, (0.22 + 0.04 * (k % 2), -0.07 + 0.04 * (k // 2), 0.47), mats.flat("Ice", "#e9f6fb", rough=0.05, alpha=0.7))
    for k in range(3):
        cart.cyl(0.035, 0.1, (-0.3 + k * 0.1, -0.1, 0.29), mats.flat("Tumbler", "#e9f6fb", rough=0.05, alpha=0.45), segs=12)
    for k in range(3):
        props.cc0("food_lime_01", (2.4 + 0.05 * k, -1.65, Z + 0.82), coll=C)
    # ---------------------------------------------------------------- palms, hedges, the near-terrace dressing
    for k, (x, y, h) in enumerate(((9.5, 6.0, 7.5), (11.5, 0.0, 8.0), (-12.5, 3.0, 8.5), (10.0, 10.5, 6.5), (-7.5, -4.0, 7.0),
                                   (4.8, 7.2, 6.2))):
        kit.palm(f"MPPalm{k}", (x, y, Z), h=h, lean=(rnd.uniform(-0.6, 0.6), rnd.uniform(-0.3, 0.5)), seed=k + 90, coll=C)
        geo.cyl(f"PalmRing{k}", 0.55, 0.12, (x, y, Z), mats.painted("PlanterWhite", "#fbf8f1", var=0.03), segs=24, coll=C)
    kit.hedge("SideHedge", (12.5, 4.0, Z), (1.2, 14.0, 1.4), coll=C, seed=7)
    kit.hedge("SideHedgeW", (-15.0, 2.0, Z), (1.2, 12.0, 1.4), coll=C, seed=8)
    kit.hedge("FrontHedge", (10.5, -2.5, Z), (4.0, 1.0, 1.0), coll=C, seed=9)
    for k, (x, y) in enumerate(((0.0, -3.9), (-2.6, -1.6))):                 # near planters (the wide's foreground)
        geo.cyl(f"NearPot{k}", 0.4, 0.6, (x, y, Z), mats.painted("PlanterWhite", "#fbf8f1", var=0.03), r2=0.48, segs=28, coll=C)
        geo.sphere(f"NearTop{k}", 0.55, loc=(x, y, Z + 1.15), mat=mats.painted("Hedge", "#3e7f35"), coll=C, segs=20, rings=12)
    kit.towel("TowelB", (-0.3, -2.9, Z + 0.005), color="#ffd05a", stripe="#5ec8c0", yaw=0.4, coll=C)
    for k, (x, col) in enumerate(((0.25, "#ff8fa3"), (-1.15, "#5ec8c0"))):       # two loungers facing the pool (foreground)
        props.lounger(f"NearLounger{k}", (x, -1.9, Z), yaw=math.pi, coll=C, color=col)
    props.side_table("NearSideT", (-0.45, -2.35, Z), coll=C)
    c_ = props.cocktail("NearCocktail", "#ff6f91", coll=C)
    c_.location = (-0.45, -2.35, Z + 0.6)
    geo.box("NearShades", (0.14, 0.05, 0.03), (-0.35, -2.25, Z + 0.56), mats.flat("BustShades", "#1b1a1e", rough=0.1, spec=0.9), coll=C)
    kit.towel("TowelC", (0.25, -1.8, Z + 0.42), color="#fff6ea", stripe="#5ec8c0", coll=C)
    # the medium's near deck: a towel, flip-flops, a drink and a paperback beside the main spot
    kit.towel("TowelD", (0.45, -1.45, Z + 0.005), color="#7fd3ff", stripe="#fff6ea", yaw=-0.35, coll=C)
    kit.flipflop("FlopC", (1.75, -1.55, Z + 0.01), 0.3, "#ffd05a", C)
    kit.flipflop("FlopD", (1.9, -1.7, Z + 0.01), 0.8, "#ffd05a", C)
    c_ = props.cocktail("DeckCocktail", "#ff8a3d", coll=C)
    c_.location = (0.75, -1.25, Z + 0.05)
    geo.box("Paperback", (0.15, 0.22, 0.03), (0.3, -1.7, Z + 0.02), mats.flat("BookCover", "#ff6f91", rough=0.6), rot=(0, 0, 0.5), coll=C)
    geo.text("PaperbackT", "SUN", size=0.05, loc=(0.3, -1.7, Z + 0.036), rot=(0, 0, 0.5), mat=mats.flat("Ink_#fbf6ee", "#fbf6ee"),
             font=kit.font(FONT), coll=C)
    # the wide's near deck: a lounger facing the pool, a striped beach towel, a tray of lemonade, sunscreen
    props.lounger("NearLounger2", (4.25, -2.3, Z), yaw=math.pi, coll=C, color="#ffd05a")
    kit.towel("TowelE", (3.15, -3.65, Z + 0.005), color="#ff8fa3", stripe="#fff6ea", yaw=1.2, coll=C)
    geo.cyl("Tray", 0.3, 0.02, (2.4, -3.3, Z), mats.flat("TrayGold", "#d9b25a", rough=0.3, metal=0.9), segs=24, coll=C)
    geo.cyl("Jug", 0.08, 0.24, (2.35, -3.3, Z + 0.02), mats.flat("Lemonade", "#ffe58a", rough=0.05, alpha=0.7), segs=16, coll=C)
    for k in range(2):
        geo.cyl(f"Glass{k}", 0.04, 0.12, (2.53 + 0.02 * k, -3.4 + 0.15 * k, Z + 0.02), mats.flat("Lemonade", "#ffe58a", rough=0.05, alpha=0.7),
                segs=12, coll=C)
    geo.cyl("Sunscreen", 0.03, 0.16, (3.5, -3.4, Z), mats.flat("Sunscreen", "#ff9b3d", rough=0.4), segs=12, coll=C)
    kit.flipflop("FlopA", (1.0, -2.9, Z + 0.01), 0.4, "#ff6f91", C)
    kit.flipflop("FlopB", (1.15, -3.05, Z + 0.01), 0.9, "#ff6f91", C)
    geo.box("Magazine", (0.22, 0.3, 0.01), (-0.1, -2.75, Z + 0.02), mats.flat("Mag_#7fd3ff", "#7fd3ff", rough=0.5), rot=(0, 0, 0.3), coll=C)
    props.cc0("boombox", (3.4, -2.3, Z), rot=(0, 0, -0.6), coll=C)
    # the near terrace (the wide's foreground): a towel basket, a cooler, pool noodles, a ring, a sun hat
    props.cc0("wicker_basket_01", (2.15, -3.05, Z), rot=(0, 0, 0.4), coll=C)
    for k, col in enumerate(("#fff6ea", "#ff8fa3", "#5ec8c0")):
        geo.box(f"BasketTowel{k}", (0.26, 0.18, 0.06), (2.15, -3.05, Z + 0.14 + 0.06 * k), mats.pbr(f"TowelT_{col}", "terry_cloth", tint=col,
                tint_amt=0.75, scale=0.5), bevel=0.02, rot=(0, 0, 0.4 + 0.2 * k), coll=C)
    geo.box("Cooler", (0.6, 0.4, 0.42), (3.05, -3.0, Z + 0.21), mats.flat("CoolerRed", "#e2424f", rough=0.4), bevel=0.04, coll=C)
    geo.box("CoolerLid", (0.62, 0.42, 0.06), (3.05, -3.0, Z + 0.45), mats.flat("CoolerLid", "#fbf6ee", rough=0.4), bevel=0.02, coll=C)
    for k, (col, a) in enumerate((("#ffd05a", 0.3), ("#7fe0c0", 0.5))):
        geo.cyl(f"Noodle{k}", 0.05, 1.6, (1.0 + 0.15 * k, -3.8, Z + 0.05), mats.flat(f"Noodle_{col}", col, rough=0.4), rot=(0, math.pi / 2, a),
                origin="center", segs=14, coll=C)
    ring_m = mats.flat("RingFloatY", "#ffd05a", rough=0.3, coat=0.3)
    for k in range(10):
        a = k * math.pi / 5
        geo.sphere(f"GroundRing{k}", 0.13, loc=(2.75 + 0.32 * math.cos(a), -1.95 + 0.32 * math.sin(a), Z + 0.1), mat=ring_m, scale=(1, 1, 0.7),
                   coll=C, segs=12, rings=8)
    geo.cyl("SunHat", 0.28, 0.02, (0.3, -1.75, Z + 0.42), mats.pbr("Straw", "wood_planks", tint="#e9cf8f", tint_amt=0.7, scale=0.2), segs=24, coll=C)
    geo.sphere("SunHatTop", 0.14, loc=(0.3, -1.75, Z + 0.45), mat=mats.pbr("Straw", "wood_planks", tint="#e9cf8f", tint_amt=0.7, scale=0.2),
               scale=(1, 1, 0.7), coll=C)
    geo.cyl("SunHatBand", 0.145, 0.03, (0.3, -1.75, Z + 0.46), mats.flat("HatBand", "#ff6f91"), segs=24, coll=C)
    kit.sign_board("PoolRules", (4.9, -0.3, Z), ["NO RUNNING", "NO SPLASHING", "THE BOSS"], w=0.9, h=0.6, bg="#fbf6ec", fg="#2f6f64",
                   coll=C, posts=True, post_h=0.8, sizes=[0.09, 0.07, 0.07], yaw=-0.35)
    # garden lights: bollards round the pool (practicals at night)
    for k, (x, y) in enumerate(((-5.6, -0.4), (4.6, -0.4), (-5.6, 6.2), (4.6, 6.2), (0.0, -1.2), (-3.0, 6.3))):
        geo.cyl(f"Bollard{k}", 0.09, 0.6, (x, y, Z), mats.flat("BollardDark", "#2a2a30", rough=0.4), segs=16, coll=C)
        geo.cyl(f"BollardGlow{k}", 0.085, 0.1, (x, y, Z + 0.45), mats.flat(f"BollardGlow{time}", "#fff3dc", emission="#ffd9a0",
                estr={"day": 0.0, "golden": 1.5, "night": 6.0}[time]), segs=16, coll=C)
        setkit.lamp_glow((x, y, Z + 0.75), time, f"BollardL{k}", energy=70, coll=C)
    setkit.string_lights("MPLights", (-1.0, 8.0, 3.4), (9.0, 8.0, 3.2), n=18, sag=0.5, time=time, coll=C)
    for x, h in ((-1.0, 3.4), (9.0, 3.2)):
        geo.cyl(f"LightPole{x}", 0.04, h, (x, 8.0, Z), mats.flat("LightPole", "#e9e2d2"), segs=10, coll=C)
    if night:
        setkit.point_light("PoolGlowA", (-2.5, 2.9, -0.4), energy=160, color=(0.3, 0.85, 1.0), radius=1.0, coll=C).data.use_shadow = False
        setkit.point_light("PoolGlowB", (2.0, 2.9, -0.4), energy=160, color=(0.3, 0.85, 1.0), radius=1.0, coll=C).data.use_shadow = False
        setkit.point_light("DoorSpill", (-8.0, HY - 0.6, 1.2), energy=120, color=(1.0, 0.72, 0.45), radius=1.5, coll=C).data.use_shadow = False
        setkit.point_light("CartGlow", (2.4, -1.2, 1.6), energy=60, color=(1.0, 0.8, 0.55), radius=0.3, coll=C)
    return {}
