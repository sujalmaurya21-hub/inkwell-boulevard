# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Mr Miro
"""A strip-mall parking lot (ours): PELICAN PLAZA, a row of five shop fronts under a tiled mansard (front face y = 14,
x -15 .. 15): LATHERLOO laundromat, NAIL IT! salon, DONUT DISCO (a spinning mirror ball on the roof), BUZZOWL FIX phone repair and
TAXES & RELAX, a covered walkway (y 11 .. 14), the lot with painted stalls (row A y 5.8 .. 11, aisle, row B y -5.2 .. 0),
parked cars (kit.car), shopping carts and a cart corral, tall lot lamps, palm islands and the pylon sign with our own
words. The street is at y < -6. Made-up words only."""
import math
import random

import bpy

import core
import geo
import kit
import mats
import props
import setkit

SUN = {"day": (-0.6, -0.7, 0.5), "golden": (-0.85, -0.4, 0.18)}
MAIN = "lot_main"
SPOTS = {
    "lot_main": dict(loc=(1.7, 8.3, 0.0), yaw=0.35, kind="stand"),
    "car_door": dict(loc=(3.35, 7.6, 0.0), yaw=-1.4, kind="stand"),
    "cart_corral": dict(loc=(6.0, 6.8, 0.0), yaw=0.7, kind="stand"),
    "donut_door": dict(loc=(0.0, 13.2, 0.15), yaw=0.0, kind="stand"),
    "laundro_bench": dict(loc=(-12.0, 13.25, 0.6), yaw=0.0, kind="sit"),
    "pylon": dict(loc=(-3.1, 5.4, 0.0), yaw=0.4, kind="stand"),
    "curb_sit": dict(loc=(-6.5, 11.3, 0.15), yaw=0.0, kind="sit"),
    "walk_in": dict(loc=(-14.0, 12.4, 0.15), yaw=math.pi / 2, kind="walk_in", to=(0.0, 12.4, 0.15)),
    "walk_out": dict(loc=(1.7, 8.3, 0.0), yaw=2.9, kind="walk_out", to=(2.5, -4.0, 0.0)),
}
CAMS = {
    "wide": ((3.2, 2.6, 1.3), (-1.5, 13.5, 2.6), 20),
    "medium": ((2.35, 6.1, 1.15), (1.7, 8.3, 1.2), 35),
    "close": ((2.08, 6.88, 1.4), (1.7, 8.3, 1.02), 50),
}

FONT = "Bungee-Regular.ttf"
SHOPS = [  # x0, name, sign bg, sign fg, wall tint, kind
    (-15.0, "LATHERLOO", "#7fd3ff", "#203a5a", "#d8eef6", "laundry"),
    (-9.0, "NAIL IT!", "#ff8fa3", "#fff6ea", "#f9d9e2", "nails"),
    (-3.0, "DONUT DISCO", "#ffd05a", "#5b2a4a", "#fff0d6", "donut"),
    (3.0, "BUZZOWL FIX", "#5ec8c0", "#fbf6ee", "#dff3ef", "phone"),
    (9.0, "TAXES & RELAX", "#c8b6f0", "#2a2530", "#ece6f6", "tax"),
]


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

    def text(self, body, size, loc, mat, rot=(math.pi / 2, 0, 0), **kw):
        return self._p(geo.text(f"{self.name}_{self.n}", body, size=size, loc=loc, rot=rot, mat=mat, font=kit.font(FONT),
                                coll=self.C, **kw))


def _glow(time, day=0.0, golden=0.6, night=3.0):
    return {"day": day, "golden": golden, "night": night}[time]


def _sign(name, loc, lines, w, h, bg, fg, time, C, sizes=None, yaw=0.0, lit=True, fill=0.84):
    """A sign box with letters that light up toward night (front = -Y before yaw). The letters are sized to fill the box
    (each line as tall as the box allows, then shrunk to `fill` of the width if it is too long)."""
    g = _G(name, loc, yaw, C)
    g.box((w, 0.18, h), (0, 0, 0), mats.painted(f"SignBg_{bg}", bg, var=0.04), bevel=0.03)
    g.box((w + 0.06, 0.2, 0.05), (0, 0, h / 2), mats.flat("SignTrim", "#fbf6ee", rough=0.5))
    g.box((w + 0.06, 0.2, 0.05), (0, 0, -h / 2), mats.flat("SignTrim", "#fbf6ee", rough=0.5))
    ink = mats.flat(f"SignInk_{fg}_{time}_{lit}", fg, rough=0.4, emission=fg if lit else None,
                    estr=_glow(time, 0.0, 0.5, 3.0) if lit else 0.0)
    n = len(lines)
    lh = h * 0.86 / n
    for i, t in enumerate(lines):
        ob = g.text(t, lh * 1.1, (0, -0.1, (n - 1) * lh * 0.5 - i * lh - lh * 0.04), ink, extrude=0.02)
        bpy.context.view_layer.update()
        dx = ob.dimensions.x
        if dx > fill * w:
            k = fill * w / dx
            ob.scale = (k, k, k)
    return g


def _cart(name, loc, yaw, C):
    """A shopping cart (ours): wire basket, handle with a red grip, a child seat flap, chassis and four casters."""
    g = _G(name, loc, yaw, C)
    wire = mats.flat("CartWire", "#c9ced6", rough=0.3, metal=0.9)
    red = mats.flat("CartRed", "#e2424f", rough=0.4)
    blk = mats.flat("CartBlack", "#2a2a30", rough=0.6)
    L0, L1, W, Z0, Z1 = -0.45, 0.45, 0.28, 0.42, 0.95
    for sx in (-1, 1):                                                       # basket: top + bottom rims, corner posts
        g.tube([(L0, sx * W, Z1), (L1, sx * (W - 0.04), Z1)], 0.01, wire)
        g.tube([(L0 + 0.12, sx * (W - 0.05), Z0), (L1, sx * (W - 0.06), Z0 + 0.05)], 0.01, wire)
        for x in (L0, L1):
            g.tube([(x + (0.12 if x == L0 else 0), sx * (W - 0.05), Z0 + (0.05 if x == L1 else 0)), (x, sx * (W - (0.04 if x == L1 else 0)), Z1)],
                   0.01, wire)
        for k in range(7):                                                   # side bars
            x = L0 + 0.06 + k * 0.13
            g.box((0.008, 0.008, Z1 - Z0 - 0.04), (x, sx * (W - 0.03), (Z0 + Z1) / 2 + 0.02), wire)
    for k in range(5):
        y = -W + 0.05 + k * (2 * W - 0.1) / 4
        g.box((L1 - L0, 0.008, 0.008), (0, y, Z1 - 0.01), wire)
        g.box((0.008, 0.008, Z1 - Z0), (L1, y, (Z0 + Z1) / 2 + 0.03), wire)
        g.box((0.008, 0.008, Z1 - Z0 - 0.1), (L0, y, (Z0 + Z1) / 2 + 0.05), wire)
    g.box((0.04, 2 * W + 0.05, 0.04), (L0 - 0.12, 0, Z1 + 0.06), red, bevel=0.015)                # handle grip
    for sx in (-1, 1):
        g.tube([(L0, sx * W, Z1), (L0 - 0.12, sx * (W + 0.02), Z1 + 0.06)], 0.012, wire)
        g.tube([(L0 - 0.05, sx * 0.22, 0.12), (L1 - 0.05, sx * 0.22, 0.12), (L1, sx * 0.2, Z0 + 0.05)], 0.012, wire)   # chassis
        g.tube([(L0 - 0.05, sx * 0.22, 0.12), (L0, sx * W, Z1)], 0.012, wire)
        for x in (L0 - 0.02, L1 - 0.08):
            g.cyl(0.05, 0.03, (x, sx * 0.22, 0.05), blk, rot=(math.pi / 2, 0, 0), origin="center", segs=12)
    g.box((0.04, 2 * W - 0.1, 0.25), (L0 + 0.02, 0, Z1 - 0.15), mats.flat("CartSeat", "#e2424f", rough=0.5), rot=(0, 0.2, 0))
    g.box((0.6, 0.4, 0.01), (0.05, 0, 0.18), wire)                         # bottom rack
    return g


def _lamp(name, loc, yaw, time, C, h=7.0, shadow=True):
    """A tall lot lamp: square pole on a round concrete base, a cobra head; sodium-orange pool at night."""
    x, y, z = loc
    pole = mats.flat("LotPole", "#8a9096", rough=0.45, metal=0.6)
    geo.cyl(f"{name}_base", 0.3, 0.7, (x, y, z), mats.painted("LampBase", "#d8d2c8", var=0.06), segs=20, coll=C)
    geo.box(f"{name}_pole", (0.16, 0.16, h), (x, y, z + 0.7 + h / 2), pole, coll=C)
    ax, ay = math.cos(yaw), math.sin(yaw)
    geo.tube(f"{name}_arm", [(x, y, z + h + 0.4), (x + ax * 0.7, y + ay * 0.7, z + h + 0.75), (x + ax * 1.4, y + ay * 1.4, z + h + 0.75)],
             0.05, pole, C)
    hd = geo.box(f"{name}_head", (0.8, 0.36, 0.2), (x + ax * 1.7, y + ay * 1.7, z + h + 0.72), pole, bevel=0.06, segs=3, coll=C)
    hd.rotation_euler = (0, 0, yaw)
    lens = geo.box(f"{name}_lens", (0.6, 0.28, 0.03), (x + ax * 1.7, y + ay * 1.7, z + h + 0.61),
                   mats.flat(f"LotLens{time}", "#fff1d6", emission="#ffb766", estr=_glow(time, 0.0, 1.5, 8.0)), coll=C)
    lens.rotation_euler = (0, 0, yaw)
    if time != "day":
        lt = setkit.point_light(f"{name}_L", (x + ax * 1.7, y + ay * 1.7, z + h + 0.4), energy={"golden": 150, "night": 1100}[time],
                                color=(1.0, 0.62, 0.32), radius=0.3, coll=C)
        lt.data.use_shadow = time == "night"
        if time == "night" and not shadow:
            lt.data.energy = 0.01


def _shop(C, x0, name, bg, fg, wall_tint, kind, time, rnd):
    """One shop front (6 m wide, front glass at y = 14) with a shallow lit interior behind the glass."""
    Y, Zf = 14.0, 0.15
    xc = x0 + 3.0
    glass = mats.flat("ShopGlass", "#9fc6d0", rough=0.04, spec=0.9, alpha=0.22)
    frame = mats.flat("StoreFrame", "#3a3f46", rough=0.4, metal=0.6)
    inside = mats.flat(f"ShopIn_{wall_tint}", wall_tint, rough=0.7)
    geo.box(f"{name}_inBack", (5.8, 0.1, 3.2), (xc, Y + 4.0, Zf + 1.6), inside, coll=C)
    geo.box(f"{name}_inFloor", (5.8, 4.0, 0.04), (xc, Y + 2.0, Zf + 0.02), mats.pbr("ShopInFloor", "square_tiles_03", tint="#ece6da",
            tint_amt=0.5, scale=0.8), coll=C)
    geo.box(f"{name}_inCeil", (5.8, 4.0, 0.05), (xc, Y + 2.0, Zf + 3.1), mats.flat("ShopInCeil", "#f3efe6"), coll=C)
    e = _glow(time, 3.0, 2.5, 1.2)
    for k in range(2):
        geo.box(f"{name}_tube{k}", (1.6, 0.3, 0.03), (xc - 1.4 + 2.8 * k, Y + 2.0, Zf + 3.06), mats.flat(f"ShopTube{time}", "#ffffff",
                emission="#fff6e6", estr=e), coll=C)
    for sx in (-1, 1):
        geo.box(f"{name}_inSide{sx}", (0.1, 4.0, 3.2), (xc + sx * 2.95, Y + 2.0, Zf + 1.6), mats.painted("MallStucco", "#f4e6d2", var=0.05), coll=C)
    # the glass front: a kick plate, glass panes, a door with a push bar, mullions
    geo.box(f"{name}_kick", (6.0, 0.12, 0.4), (xc, Y, Zf + 0.2), frame, coll=C)
    geo.box(f"{name}_glass", (6.0, 0.03, 2.5), (xc, Y, Zf + 1.65), glass, coll=C)
    for xx in (x0 + 0.05, x0 + 2.0, x0 + 3.2, x0 + 4.4, x0 + 5.95):
        geo.box(f"{name}_mul{xx:.1f}", (0.07, 0.12, 2.9), (xx, Y, Zf + 1.45), frame, coll=C)
    geo.box(f"{name}_transom", (6.0, 0.12, 0.08), (xc, Y, Zf + 2.9), frame, coll=C)
    geo.box(f"{name}_doorbar", (0.9, 0.06, 0.05), (x0 + 2.6, Y - 0.07, Zf + 1.05), mats.flat("Chrome", "#c9ced6", rough=0.32, metal=1.0), coll=C)
    geo.box(f"{name}_hours", (0.3, 0.01, 0.2), (x0 + 2.3, Y - 0.03, Zf + 1.5), mats.flat("Paper_#fbf8f0", "#fbf8f0"), coll=C)
    # the sign box on the mansard
    _sign(f"{name}_sign", (xc, Y - 2.9, 4.05), [name], 5.0, 0.9, bg, fg, time, C)
    ink = mats.flat("Ink_#2a2530", "#2a2530")
    if kind == "laundry":
        for k in range(5):                                                   # front-load washers + stacked dryers
            gx = x0 + 0.7 + k * 1.1
            geo.box(f"{name}_washer{k}", (0.75, 0.7, 0.95), (gx, Y + 2.2, Zf + 0.475), mats.flat("Washer", "#f6f6f2", rough=0.35), bevel=0.03,
                    coll=C)
            geo.cyl(f"{name}_wdoor{k}", 0.24, 0.04, (gx, Y + 1.84, Zf + 0.5), mats.flat("WasherDoor", "#3a5a6a", rough=0.1, spec=0.9),
                    rot=(math.pi / 2, 0, 0), origin="center", segs=24, coll=C)
            geo.cyl(f"{name}_wrim{k}", 0.27, 0.03, (gx, Y + 1.845, Zf + 0.5), mats.flat("Chrome", "#c9ced6", rough=0.32, metal=1.0),
                    rot=(math.pi / 2, 0, 0), origin="center", segs=24, coll=C)
            for j in range(2):
                geo.box(f"{name}_dryer{k}{j}", (0.8, 0.7, 0.85), (gx, Y + 3.6, Zf + 0.45 + j * 0.9), mats.flat("Dryer", "#e9e6de", rough=0.4),
                        bevel=0.02, coll=C)
                geo.cyl(f"{name}_ddoor{k}{j}", 0.26, 0.04, (gx, Y + 3.24, Zf + 0.45 + j * 0.9), mats.flat("DryerDoor", "#5a6a72", rough=0.1),
                        rot=(math.pi / 2, 0, 0), origin="center", segs=24, coll=C)
        geo.box(f"{name}_fold", (2.0, 0.6, 0.05), (xc, Y + 1.0, Zf + 0.85), mats.flat("FoldTop", "#ffd05a", rough=0.5), coll=C)
        geo.text(f"{name}_neon", "OPEN 24 HRS", size=0.2, loc=(x0 + 1.0, Y + 0.05, Zf + 2.3), rot=(math.pi / 2, 0, 0),
                 mat=mats.flat(f"NeonPink{time}", "#ff5f9f", emission="#ff5f9f", estr=_glow(time, 1.5, 3.0, 6.0)), font=kit.font(FONT), coll=C)
    elif kind == "nails":
        for k in range(3):
            tx = x0 + 1.0 + k * 1.9
            geo.box(f"{name}_table{k}", (1.0, 0.5, 0.06), (tx, Y + 2.0, Zf + 0.75), mats.flat("NailTable", "#fbf6ee", rough=0.3), coll=C)
            geo.box(f"{name}_tleg{k}", (0.9, 0.45, 0.7), (tx, Y + 2.0, Zf + 0.37), mats.flat("NailBase", "#ff8fa3", rough=0.4), coll=C)
            geo.cyl(f"{name}_tlamp{k}", 0.08, 0.1, (tx + 0.3, Y + 2.1, Zf + 1.05), mats.flat(f"NailLamp{time}", "#ffffff", emission="#ffffff",
                    estr=_glow(time, 2.0, 3.0, 5.0)), segs=12, coll=C)
            for j in range(6):
                col = ("#e2424f", "#ff6f91", "#c8b6f0", "#7fd3ff", "#ffd05a", "#2a2530")[j]
                geo.cyl(f"{name}_polish{k}{j}", 0.02, 0.07, (tx - 0.35 + j * 0.05, Y + 2.15, Zf + 0.78), mats.flat(f"Polish_{col}", col, rough=0.2),
                        segs=8, coll=C)
        props.cc0("bar_chair_round_01", (x0 + 1.0, Y + 1.4, Zf), coll=C)
        for k, (word, bg2) in enumerate((("GEL $25", "#fff6ea"), ("WALK-INS", "#ffd05a"))):
            geo.box(f"{name}_post{k}", (0.9, 0.01, 0.6), (x0 + 1.0 + k * 3.6, Y - 0.03, Zf + 1.4), mats.flat(f"Paper_{bg2}", bg2), coll=C)
            geo.text(f"{name}_postT{k}", word, size=0.13, loc=(x0 + 1.0 + k * 3.6, Y - 0.04, Zf + 1.4), mat=ink, font=kit.font(FONT), coll=C)
    elif kind == "donut":
        geo.box(f"{name}_case", (3.6, 0.8, 1.0), (xc + 0.4, Y + 2.4, Zf + 0.5), mats.flat("CaseBody", "#ff8fa3", rough=0.4), coll=C)
        geo.box(f"{name}_caseG", (3.6, 0.8, 0.4), (xc + 0.4, Y + 2.4, Zf + 1.2), mats.flat("CaseGlass", "#e9f6fb", rough=0.05, alpha=0.35), coll=C)
        for k in range(14):
            col = ("#ff6f91", "#fff6ea", "#7a4a2a", "#7fd3ff", "#ffd05a")[k % 5]
            geo.cyl(f"{name}_d{k}", 0.09, 0.05, (xc - 1.2 + (k % 7) * 0.5, Y + 2.25 + 0.3 * (k // 7), Zf + 1.04), mats.flat(f"Icing_{col}", col),
                    segs=14, coll=C)
        geo.box(f"{name}_menu", (3.0, 0.05, 0.9), (xc, Y + 3.9, Zf + 2.3), mats.flat(f"Menu{time}", "#2a2530", emission="#2a2530", estr=0.0),
                coll=C)
        for k, t in enumerate(("GLAZED  1.25", "SPRINKLE  1.50", "COFFEE  2.00")):
            geo.text(f"{name}_menuT{k}", t, size=0.13, loc=(xc, Y + 3.86, Zf + 2.6 - k * 0.25), mat=mats.flat(f"MenuInk{time}", "#ffd05a",
                     emission="#ffd05a", estr=_glow(time, 0.6, 1.2, 2.5)), font=kit.font(FONT), coll=C)
        # the roof icon (ours): a big mirror-tile disco ball on a striped mast, slowly turning
        mast = mats.flat("DiscoMast", "#5b2a4a", rough=0.4)
        geo.cyl(f"{name}_mast", 0.09, 1.7, (xc, Y - 1.6, 4.9), mast, segs=12, coll=C)
        for k in range(3):
            geo.cyl(f"{name}_mastBand{k}", 0.1, 0.12, (xc, Y - 1.6, 5.1 + k * 0.45), mats.flat("DiscoBand", "#ffd05a", rough=0.4), segs=12, coll=C)
        ball = geo.sphere(f"{name}_disco", 0.95, loc=(xc, Y - 1.6, 7.5), mat=mats.flat("DiscoMirror", "#c9d3e0", rough=0.06, metal=1.0),
                          segs=28, rings=16, coll=C)
        for poly in ball.data.polygons:                                      # flat facets read as mirror tiles
            poly.use_smooth = False
        grout = geo.sphere(f"{name}_discoGrout", 0.955, loc=(0, 0, 0), mat=mats.flat("DiscoGrout", "#2a2a34", rough=0.6), segs=28, rings=16,
                           coll=C)
        wf = grout.modifiers.new("Tiles", "WIREFRAME")
        wf.thickness = 0.025
        grout.parent = ball
        for k, col in enumerate(((1.0, 0.4, 0.7), (0.4, 0.8, 1.0))):         # coloured glints at night
            if time == "night":
                setkit.point_light(f"{name}_discoL{k}", (xc + (k - 0.5) * 1.6, Y - 2.4, 7.0), energy=60, color=col, radius=0.2,
                                   coll=C).data.use_shadow = False
        geo.cyl(f"{name}_discoCap", 0.18, 0.15, (xc, Y - 1.6, 8.4), mast, segs=12, coll=C)
        import ambient
        ambient.spin(ball, "Z", speed=0.12)
        # patio: two little tables with umbrellas
        for k, tx in enumerate((x0 + 0.9, x0 + 5.1)):
            props.cc0("outdoor_table_chair_set_01", (tx, 12.4, Zf), rot=(0, 0, 0.3 * k), coll=C)
    elif kind == "phone":
        for k in range(24):                                                  # a wall of phone cases
            col = ("#ff6f91", "#7fd3ff", "#ffd05a", "#c8f07a", "#2a2530", "#c8b6f0")[k % 6]
            geo.box(f"{name}_case{k}", (0.12, 0.03, 0.24), (x0 + 1.0 + (k % 12) * 0.35, Y + 3.92, Zf + 1.4 + (k // 12) * 0.45),
                    mats.flat(f"PCase_{col}", col, rough=0.4), coll=C)
        geo.box(f"{name}_counter", (3.0, 0.6, 1.0), (xc, Y + 2.0, Zf + 0.5), mats.flat("PhoneCtr", "#5ec8c0", rough=0.4), coll=C)
        for k in range(3):
            geo.box(f"{name}_ph{k}", (0.09, 0.17, 0.01), (xc - 0.6 + k * 0.5, Y + 2.0, Zf + 1.01), mats.flat(f"PhoneScr{time}", "#1d2b2a",
                    emission="#8fd8ff", estr=_glow(time, 0.6, 1.0, 2.0)), coll=C)
        geo.box(f"{name}_poster", (1.4, 0.01, 0.8), (x0 + 4.6, Y - 0.03, Zf + 1.5), mats.flat("Paper_#fff6ea", "#fff6ea"), coll=C)
        for k, t in enumerate(("CRACKED?", "WE FIX IT", "IN 1 HOUR")):
            geo.text(f"{name}_posterT{k}", t, size=0.13, loc=(x0 + 4.6, Y - 0.04, Zf + 1.72 - k * 0.2), mat=mats.flat("Ink_#e2424f", "#e2424f"),
                     font=kit.font(FONT), coll=C)
    elif kind == "tax":
        for k in range(10):                                                  # closed blinds + a FOR LEASE banner
            geo.box(f"{name}_blind{k}", (5.8, 0.02, 0.08), (xc, Y + 0.08, Zf + 0.6 + k * 0.22), mats.flat("BlindTax", "#ece6d6", rough=0.6),
                    rot=(0.4, 0, 0), coll=C)
        geo.box(f"{name}_banner", (2.4, 0.02, 0.6), (xc + 0.8, Y - 0.04, Zf + 1.9), mats.flat("BannerRed", "#e2424f", rough=0.6), coll=C)
        geo.text(f"{name}_bannerT", "NOW LEASING", size=0.2, loc=(xc + 0.8, Y - 0.055, Zf + 1.9), mat=mats.flat("Ink_#fbf6ee", "#fbf6ee"),
                 font=kit.font(FONT), coll=C)


def build(sc, time="day"):
    C = geo.collection("Set")
    rnd = random.Random(53)
    night, golden = time == "night", time == "golden"
    # ---------------------------------------------------------------- ground: the lot, stall lines, the street, the walkway
    asph = mats.pbr("LotAsphalt", "asphalt_02", tint="#8e8c92", tint_amt=0.3, scale=4.0)
    geo.box("Lot", (60, 17.2, 0.1), (0, 2.4, -0.05), asph, coll=C)
    paint = mats.flat("StallPaint", "#f6f1e2", rough=0.7)
    for k in range(-7, 9):                                                   # row A (head-in toward the shops)
        x = -2.25 + k * 2.7
        if -6.4 < x < -3.6:
            continue
        geo.box(f"StallA{k}", (0.12, 5.0, 0.008), (x, 8.4, 0.004), paint, coll=C)
        geo.box(f"StopA{k}", (1.8, 0.22, 0.14), (x + 1.35, 10.55, 0.07), mats.painted("CurbStop", "#d8d2c8", var=0.06), bevel=0.02, coll=C)
    for k in range(-7, 9):                                                   # row B
        x = -2.25 + k * 2.7
        geo.box(f"StallB{k}", (0.12, 5.0, 0.008), (x, -2.6, 0.004), paint, coll=C)
    geo.box("AisleLineA", (36, 0.12, 0.008), (0, 5.85, 0.004), paint, coll=C)
    geo.box("AisleLineB", (36, 0.12, 0.008), (0, -0.05, 0.004), paint, coll=C)
    for k, x in enumerate((-8.0, 0.5, 9.0)):                                 # direction arrows in the aisle
        geo.box(f"ArrowS{k}", (1.6, 0.18, 0.008), (x, 2.9, 0.004), paint, coll=C)
        for s in (-1, 1):
            geo.box(f"ArrowH{k}{s}", (0.6, 0.16, 0.008), (x + 0.65, 2.9 + s * 0.18, 0.004), paint, rot=(0, 0, -s * 0.7), coll=C)
    geo.text("SlowWord", "SLOW", size=0.7, loc=(0.4, 3.5, 0.006), rot=(0, 0, 0), mat=paint, font=kit.font(FONT), coll=C)
    geo.box("SpeedBump", (6.0, 0.4, 0.08), (-1.0, 4.3, 0.04), mats.flat("BumpYellow", "#ffd05a", rough=0.6), bevel=0.03, coll=C)
    stain = mats.flat("OilStain", "#4a484e", rough=0.95, alpha=0.45)
    for k in range(14):
        geo.box(f"Oil{k}", (rnd.uniform(0.3, 0.9), rnd.uniform(0.3, 0.7), 0.003), (rnd.uniform(-14, 14), rnd.choice((7.5, 8.5, 9.4, -2.5, -1.5)), 0.006),
                stain, rot=(0, 0, rnd.uniform(0, 3)), coll=C)
    for k in range(10):                                                      # patched cracks
        geo.box(f"Crack{k}", (rnd.uniform(0.8, 2.5), 0.04, 0.003), (rnd.uniform(-12, 12), rnd.uniform(-4, 10.5), 0.006),
                mats.flat("CrackSeal", "#3a383e", rough=0.8), rot=(0, 0, rnd.uniform(0, 3)), coll=C)
    kit.road("Street", -60, 60, -14.0, -6.2, coll=C)
    kit.sidewalk("StreetWalk", -60, 60, -6.2, -5.4, coll=C)
    walk = mats.pbr("MallWalk", "concrete_pavement", tint="#e3d6c4", tint_amt=0.45, scale=2.0)
    geo.box("Walkway", (32, 3.2, 0.15), (0, 12.6, 0.075), walk, coll=C)
    geo.box("WalkCurb", (32, 0.2, 0.16), (0, 11.0, 0.08), mats.painted("Curb", "#e8e2d6", var=0.05), coll=C)
    geo.box("FireLane", (10.0, 0.21, 0.02), (-9.0, 10.9, 0.16), mats.flat("FireRed", "#e2424f", rough=0.6), coll=C)
    geo.text("FireLaneT", "FIRE LANE", size=0.12, loc=(-9.0, 10.89, 0.08), rot=(math.pi / 2, 0, 0), mat=paint, font=kit.font(FONT), coll=C)
    # ---------------------------------------------------------------- the building: shops, mansard, walkway canopy, columns
    stucco = mats.pbr("MallStuccoPBR", "white_stucco_02", tint="#f4e2cc", tint_amt=0.85, scale=3.0)
    geo.box("MallBack", (32, 6.0, 5.0), (0, 21.0, 2.5), stucco, coll=C)
    geo.box("MallEndL", (1.0, 7.0, 4.8), (-15.5, 15.5, 2.4), stucco, coll=C)
    geo.box("MallEndR", (1.0, 7.0, 4.8), (15.5, 15.5, 2.4), stucco, coll=C)
    for k in range(6):                                                       # piers between the shops
        geo.box(f"Pier{k}", (0.4, 0.4, 3.3), (-15.0 + k * 6.0, 14.0, 1.65), stucco, coll=C)
    geo.box("Canopy", (32, 3.4, 0.25), (0, 12.7, 3.35), stucco, coll=C)
    geo.box("CanopyUnder", (31.8, 3.2, 0.02), (0, 12.7, 3.22), mats.flat(f"CanopyUnder{time}", "#efe6d8", rough=0.8,
            emission="#ffeed8", estr=_glow(time, 0.15, 0.2, 0.0)), coll=C)
    roof = mats.pbr("MansardTile", "clay_roof_tiles", tint="#d9785a", tint_amt=0.45, scale=1.2)
    geo.box("Mansard", (32.4, 0.25, 1.9), (0, 11.55, 4.15), roof, rot=(-0.3, 0, 0), coll=C)
    geo.box("MansardCap", (32.6, 0.6, 0.15), (0, 11.95, 5.05), mats.painted("MallTrim", "#fbf6ec", var=0.03), coll=C)
    geo.box("MansardBack", (32, 3.0, 1.9), (0, 13.5, 4.3), stucco, coll=C)
    geo.box("FasciaBand", (32.2, 0.1, 0.25), (0, 11.0, 3.38), mats.painted("MallTeal", "#2fa89a", var=0.04), coll=C)
    for k, x in enumerate([-15.0 + i * 3.0 for i in range(11)]):           # walkway columns
        geo.box(f"Col{k}", (0.35, 0.35, 3.2), (x, 11.35, 1.75), stucco, coll=C)
        geo.box(f"ColBase{k}", (0.45, 0.45, 0.3), (x, 11.35, 0.3), mats.painted("MallTeal", "#2fa89a", var=0.04), coll=C)
    for x0, nm, bg, fg, tint, kind in SHOPS:
        _shop(C, x0, nm, bg, fg, tint, kind, time, rnd)
    for k, x in enumerate([-13.5 + i * 3.0 for i in range(10)]):           # canopy downlights
        geo.cyl(f"Downlight{k}", 0.12, 0.03, (x, 12.6, 3.19), mats.flat(f"Downlight{time}", "#fff6e6", emission="#fff0d6",
                estr=_glow(time, 0.5, 3.0, 8.0)), segs=14, coll=C)
        if night:
            lt = setkit.point_light(f"DownL{k}", (x, 12.6, 3.0), energy=18, color=(1.0, 0.86, 0.68), radius=0.15, coll=C)
            lt.data.use_shadow = False
    # walkway dressing: a bench, a gumball machine and a kiddie ride at the laundromat, bins, a newsbox, a payphone-like pole
    kit.bench("WalkBench", (-12.0, 13.4, 0.15), yaw=0.0, coll=C, color="#5ec8c0")
    g = _G("Gumball", (-9.6, 13.2, 0.15), 0.0, C)
    g.cyl(0.04, 0.8, (0, 0, 0), mats.flat("GumRed", "#e2424f", rough=0.4), segs=10)
    g.box((0.3, 0.3, 0.25), (0, 0, 0.9), mats.flat("GumRed", "#e2424f", rough=0.4), bevel=0.03)
    g.sphere(0.22, (0, 0, 1.25), mats.flat("GumGlass", "#e9f6fb", rough=0.05, alpha=0.4))
    for k in range(14):
        a, b_ = rnd.uniform(0, 6.28), rnd.uniform(-1, 0.2)
        g.sphere(0.04, (0.14 * math.cos(a) * math.cos(b_), 0.14 * math.sin(a) * math.cos(b_), 1.25 + 0.14 * math.sin(b_)),
                 mats.flat(f"Gum{k % 4}", ("#ff6f91", "#ffd05a", "#7fd3ff", "#c8f07a")[k % 4]), segs=8, rings=6)
    ride = _G("KiddieRide", (-8.6, 13.0, 0.15), 0.4, C)                     # a coin ride: a pink seahorse-ish pony (ours)
    ride.box((0.9, 0.6, 0.25), (0, 0, 0.12), mats.flat("RideBase", "#5ec8c0", rough=0.4), bevel=0.05)
    pk = mats.flat("RidePink", "#ff8fa3", rough=0.3, coat=0.3)
    ride.sphere(0.32, (0, 0, 0.6), pk, scale=(1.4, 0.8, 0.9))
    ride.tube([(0.3, 0, 0.7), (0.45, 0, 1.0), (0.55, 0, 1.15)], 0.12, pk)
    ride.sphere(0.16, (0.62, 0, 1.18), pk, scale=(1.3, 0.9, 0.9))
    ride.box((0.06, 0.4, 0.06), (0.3, 0, 1.0), mats.flat("RideBar", "#ffd05a"))
    for k, x in enumerate((-4.0, 5.5)):
        kit.trash_can(f"WalkBin{k}", (x, 11.7, 0.15), coll=C, color="#2f5d55")
    kit.newsbox("WalkNews", (7.6, 13.4, 0.15), coll=C, color="#ffd05a", word="DAILY TIDE")
    props.cc0("plastic_monobloc_chair_01", (-1.8, 13.3, 0.15), rot=(0, 0, 0.4), coll=C)
    # ---------------------------------------------------------------- cars, carts and the corral
    for k, (x, y, yaw, col, kind) in enumerate(((-0.9, 8.5, math.pi / 2, "#ffc4cf", "sedan"), (4.5, 8.5, math.pi / 2, "#7fd3c7", "wagon"),
                                                (9.9, 8.5, math.pi / 2, "#ffd05a", "sedan"), (-8.9, 8.5, math.pi / 2, "#c8b6f0", "convertible"),
                                                (12.6, 8.5, math.pi / 2, "#f6f6f2", "sedan"), (7.2, -2.6, -math.pi / 2, "#ff9b6a", "sedan"),
                                                (-6.3, 2.6, 0.08, "#bfe8de", "wagon"))):
        kit.car(f"LotCar{k}", (x, y, 0.0), yaw, col, kind, C, plate=("SUN 845", "ZIP 202", "PLM 117", "FUN 999", "DNT 444", "HEY 321",
                                                                      "OK 7")[k])
    corral = _G("Corral", (7.2, 8.5, 0.0), 0.0, C)                           # the cart corral, in a stall
    pipe = mats.flat("CorralPipe", "#c9ced6", rough=0.35, metal=0.8)
    for sx in (-0.7, 0.7):
        corral.tube([(sx, -2.0, 0.05), (sx, -2.0, 1.0), (sx, 1.6, 1.0), (sx, 1.6, 0.05)], 0.035, pipe)
        corral.tube([(sx, -2.0, 0.55), (sx, 1.6, 0.55)], 0.03, pipe)
    corral.tube([(-0.7, 1.6, 1.0), (0.7, 1.6, 1.0)], 0.035, pipe)
    corral.box((1.2, 0.04, 0.4), (0, 1.62, 1.35), mats.flat("CorralSign", "#2fa89a", rough=0.5))
    corral.text("CARTS", 0.18, (0, 1.59, 1.35), mats.flat("Ink_#fbf6ee", "#fbf6ee"))
    for k in range(3):
        _cart(f"CorralCart{k}", (0, 0.6 - k * 0.32, 0.0), -math.pi / 2, C).root.parent = corral.root
    _cart("CartMain", (2.6, 8.9, 0.0), -math.pi / 2 + 0.4, C)
    _cart("CartStray", (2.3, 4.4, 0.0), 0.9, C)
    _cart("CartStray2", (-2.6, 10.3, 0.0), 2.4, C)
    for k in range(3):                                                       # groceries in the main cart
        col = ("#c49a63", "#fbf6ee", "#c49a63")[k]
        geo.box(f"Bag{k}", (0.28, 0.18, 0.34), (2.55 + 0.05 * k, 8.75 + 0.18 * k, 0.65), mats.flat(f"Bag_{col}", col, rough=0.8), coll=C)
    props.cc0("food_apple_01", (2.6, 9.05, 0.86), coll=C)
    props.cc0("plastic_bottle_gallon", (2.75, 8.6, 0.48), coll=C)
    # ---------------------------------------------------------------- islands, palms, lamps, the pylon sign
    curb = mats.painted("IslandCurb", "#e8e2d6", var=0.05)
    for k, (x0, x1, y0, y1) in enumerate(((-6.4, -3.6, 6.0, 10.8), (14.2, 17.0, 6.0, 10.8), (-6.4, -3.6, -5.0, -0.2))):
        geo.box(f"Island{k}", (x1 - x0, y1 - y0, 0.15), ((x0 + x1) / 2, (y0 + y1) / 2, 0.075), curb, coll=C)
        kit.grass_patch(f"IslandGrass{k}", x0 + 0.15, x1 - 0.15, y0 + 0.15, y1 - 0.15, z=0.15, n=700, coll=C, seed=k + 3)
        kit.palm(f"IslandPalm{k}", ((x0 + x1) / 2 - 0.6, y1 - 0.7, 0.15), h=rnd.uniform(6.5, 8.0), seed=k + 30, coll=C)
        kit.hedge(f"IslandHedge{k}", ((x0 + x1) / 2, y0 + 0.8, 0.15), (2.0, 0.8, 0.6), coll=C, seed=k + 5)
    for k, x in enumerate((-20.0, 20.0)):
        kit.palm(f"EndPalm{k}", (x, 12.0, 0.0), h=8.0, seed=k + 40, coll=C)
    for k, (x, y, yaw) in enumerate(((-4.2, 10.3, -math.pi / 2), (8.55, 6.2, math.pi), (-4.2, -4.4, math.pi / 2))):
        _lamp(f"LotLamp{k}", (x, y, 0.0 if k == 1 else 0.15), yaw, time, C, shadow=k < 2)
    # the pylon sign on the island: two posts, a cabinet with the plaza name and tenant panels (our own words)
    PX, PY = -5.0, 7.4
    post = mats.painted("PylonPost", "#f4e2cc", var=0.05)
    for sx in (-0.9, 0.9):
        geo.box(f"PylonPost{sx}", (0.4, 0.4, 7.0), (PX + sx, PY, 3.65), post, coll=C)
    geo.box("PylonBase", (2.6, 0.8, 0.6), (PX, PY, 0.45), mats.painted("MallTeal", "#2fa89a", var=0.04), coll=C)
    _sign("PylonTop", (PX, PY - 0.05, 6.6), ["PELICAN", "PLAZA"], 2.8, 1.4, "#ff8fa3", "#fff6ea", time, C)
    for k, (nm, bg, fg) in enumerate((("LATHERLOO", "#7fd3ff", "#203a5a"), ("NAIL IT!", "#fbf6ee", "#e2424f"),
                                      ("DONUT DISCO", "#ffd05a", "#5b2a4a"), ("BUZZOWL FIX", "#5ec8c0", "#fbf6ee"))):
        _sign(f"PylonPanel{k}", (PX, PY - 0.05, 5.35 - k * 0.5), [nm], 2.2, 0.42, bg, fg, time, C)
    geo.box("PylonSun", (0.02, 0.02, 0.02), (PX, PY, 8.0), post, coll=C)
    g = _G("PylonFin", (PX, PY - 0.05, 7.7), 0.0, C)
    g.sphere(0.45, (0, 0, 0), mats.flat(f"PylonSunM{time}", "#ffd05a", emission="#ffb84a", estr=_glow(time, 0.0, 0.8, 3.0)), scale=(1, 0.3, 1))
    for k in range(8):
        a = k * math.pi / 4
        g.box((0.12, 0.08, 0.3), (0.62 * math.cos(a), 0, 0.62 * math.sin(a)), mats.flat("PylonRay", "#ffd05a"), rot=(0, -a + math.pi / 2, 0))
    # ---------------------------------------------------------------- beyond: the street, far buildings, wires
    kit.skyline("SMFar", -90, 90, 60, coll=C, seed=77, hmin=8, hmax=24)
    for k, x in enumerate((-24.0, -8.0, 8.0, 24.0)):
        kit.utility_pole(f"SMPole{k}", (x, 26.0, 0.0), coll=C)
    for a, b in ((-24.0, -8.0), (-8.0, 8.0), (8.0, 24.0)):
        kit.wire(f"SMWire{a}", (a, 26.0, 8.6), (b, 26.0, 8.6), sag=0.5, coll=C)
    for k, (x, y, z) in enumerate(((-6.0, 16.0, 7.5), (4.0, 18.0, 8.2))):
        kit.gull(f"SMGull{k}", (x, y, z), span=0.8, flap=0.25 + 0.1 * k, yaw=0.7 * k, coll=C)
    for k, (x, y) in enumerate(((3.7, 5.0), (4.3, 5.3))):                      # cones round a pothole
        geo.cyl(f"Cone{k}", 0.16, 0.5, (x, y, 0.0), mats.flat("Cone", "#ff7a3a", rough=0.5), r2=0.03, segs=16, coll=C)
        geo.cyl(f"ConeBand{k}", 0.1, 0.07, (x, y, 0.25), mats.flat("ConeBand", "#fbf6ee", rough=0.5), r2=0.075, segs=16, coll=C)
        geo.box(f"ConeBase{k}", (0.36, 0.36, 0.03), (x, y, 0.015), mats.flat("Cone", "#ff7a3a", rough=0.5), coll=C)
    geo.cyl("Pothole", 0.35, 0.01, (4.0, 5.6, 0.0), mats.flat("Puddle", "#5a6f80", rough=0.05, spec=0.9), segs=20, coll=C)
    geo.box("DroppedBag", (0.3, 0.2, 0.34), (1.3, 3.9, 0.12), mats.flat("Bag_#c49a63", "#c49a63", rough=0.8), rot=(1.4, 0, 0.6), coll=C)
    for k in range(5):
        props.cc0("food_apple_01", (1.0 + 0.18 * k, 3.6 + 0.1 * (k % 2), 0.0), rot=(0, 0, k), coll=C)
    geo.cyl("CupNear", 0.045, 0.12, (1.8, 3.2, 0.0), mats.flat("PaperCup", "#ff8fa3", rough=0.6), r2=0.035, rot=(math.pi / 2, 0, 0.5),
            origin="center", segs=12, coll=C)
    if night:
        setkit.point_light("PylonGlow", (PX, PY - 1.2, 5.8), energy=110, color=(1.0, 0.75, 0.6), radius=0.6, coll=C).data.use_shadow = False
    return {}
