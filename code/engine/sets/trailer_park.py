# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Mr Miro
"""The trailer park (ours): a sunny gravel lane running along +Y (x -2.2 .. 2.2), pastel single-wide trailers on both
sides with decks, awnings, lawn chairs, plastic flamingos, a kettle grill, laundry lines and a picnic table in the yards,
a wooden fence around the lot, palms, and our "WOBBLY PELICAN" office trailer closing the end of the lane (y ~ 31).
Made-up words only."""
import math
import random

import bpy

import geo
import kit
import mats
import props
import setkit

SUN = {"day": (-0.55, -0.7, 0.5), "golden": (-0.32, -0.92, 0.14)}
MAIN = "yard_main"
GZ = 0.05                                        # ground / gravel top
SPOTS = {
    "yard_main": dict(loc=(2.9, 2.2, GZ), yaw=0.0, kind="stand"),
    "lane_mid": dict(loc=(0.2, 6.0, GZ), yaw=0.0, kind="stand"),
    "deck_door": dict(loc=(3.4, 5.6, 0.67), yaw=-1.2, kind="stand"),
    "lawn_chair": dict(loc=(3.5, 4.8, 1.09), yaw=-1.2, kind="sit"),
    "picnic_sit": dict(loc=(3.0, 10.1, 0.5), yaw=-1.57, kind="sit"),
    "laundry": dict(loc=(-2.0, 4.4, GZ), yaw=0.5, kind="stand"),
    "office_door": dict(loc=(1.6, 28.0, GZ), yaw=0.0, kind="stand"),
    "walk_in": dict(loc=(0.4, -12.0, GZ), yaw=math.pi, kind="walk_in", to=(2.9, 2.2, GZ)),
    "walk_out": dict(loc=(2.9, 2.2, GZ), yaw=0.0, kind="walk_out", to=(0.5, 26.0, GZ)),
}
CAMS = {
    "wide": ((0.0, -3.2, 1.3), (1.5, 14.0, 1.2), 26),
    "medium": ((3.25, -0.2, GZ + 1.09), (2.9, 2.2, GZ + 0.64), 40),
    "close": ((3.15, 0.8, GZ + 1.21), (2.9, 2.2, GZ + 0.91), 50),
}


def _toon(name, color, shade=0.75, gloss=0.4):
    import char
    return char.toon_flat(name, color, shade_mult=shade, gloss=gloss)


def trailer(name, loc, yaw, C, time, L=13.0, color="#bfe8de", band="#ff8fa3", door_x=1.5, deck=True, awning="#5ec8c0",
            dish=False, seed=1):
    """A single-wide trailer (front long side facing local -Y, centred at local x = 0): a body with a colour band and
    siding lines, a rounded roof, a lattice skirt, windows (lit at night), a door with a wooden deck + steps + rail, a
    striped metal awning on posts, an AC box, a hitch at the +X end, an optional satellite dish."""
    rnd = random.Random(seed)
    root = geo.empty(name, loc, C)
    W, H, Z0 = 3.6, 2.6, 0.62
    night = time == "night"
    on = time in ("night", "golden")
    body = mats.painted(f"Trailer_{color}", color, var=0.05, bump=0.06, rough=0.55)
    bandm = mats.painted(f"TrailerBand_{band}", band, var=0.04, rough=0.5)
    trim = mats.painted("TrailerTrim", "#fbf6ee", var=0.03)
    line = mats.flat(f"Siding_{color}", color, rough=0.6)
    ps = [geo.box(f"{name}_body", (L, W, H), (0, W / 2, Z0 + H / 2), body, bevel=0.08, coll=C)]
    ps.append(geo.box(f"{name}_band", (L + 0.02, W + 0.02, 0.32), (0, W / 2, Z0 + 1.15), bandm, coll=C))
    ps.append(geo.box(f"{name}_bandb", (L + 0.02, W + 0.02, 0.08), (0, W / 2, Z0 + 0.55), bandm, coll=C))
    for k in range(5):
        ps.append(geo.box(f"{name}_sid{k}", (L - 0.1, 0.02, 0.02), (0, -0.005, Z0 + 1.55 + k * 0.22),
                          mats.flat("SidingLine", "#000000", alpha=0.08), coll=C))
    roof = geo.cyl(f"{name}_roof", W / 2 + 0.05, L + 0.06, (0, W / 2, Z0 + H - 0.02), trim, rot=(0, math.pi / 2, 0), origin="center",
                   segs=28, coll=C)
    roof.scale = (0.14, 1.0, 1.0)
    ps.append(roof)
    ps.append(geo.box(f"{name}_drip", (L + 0.12, W + 0.12, 0.06), (0, W / 2, Z0 + H), trim, coll=C))
    lattice = mats.patterned("Lattice", "#f3ead8", pattern="tiles", scale=0.12, line="#6b5a4a", var=0.04, mortar=0.18)
    ps.append(geo.box(f"{name}_skirt", (L - 0.1, W - 0.1, Z0), (0, W / 2, Z0 / 2), lattice, coll=C))
    for s_ in (-1, 1):                                    # rounded vintage ends (body + colour band wrap round)
        cap = geo.cyl(f"{name}_end{s_}", W / 2, H - 0.1, (s_ * L / 2, W / 2, Z0 + 0.02), body, segs=24, coll=C)
        cap.scale = (0.32, 1.0, 1.0)
        ps.append(cap)
        bc = geo.cyl(f"{name}_endband{s_}", W / 2 + 0.01, 0.32, (s_ * L / 2, W / 2, Z0 + 0.99), bandm, segs=24, coll=C)
        bc.scale = (0.33, 1.0, 1.0)
        ps.append(bc)
        rc = geo.cyl(f"{name}_endroof{s_}", W / 2 + 0.05, 0.08, (s_ * L / 2, W / 2, Z0 + H - 0.08), trim, segs=24, coll=C)
        rc.scale = (0.36, 1.0, 1.0)
        ps.append(rc)
    tyre_m = mats.flat("TrTyre", "#26252b", rough=0.8)
    for k, wx in enumerate((L * 0.12 - 0.45, L * 0.12 + 0.45)):   # the running gear peeking out of the skirt
        ps.append(geo.cyl(f"{name}_tyre{k}", 0.33, 0.22, (wx, 0.02, 0.33), tyre_m, rot=(math.pi / 2, 0, 0), origin="center", segs=20,
                          coll=C))
        ps.append(geo.cyl(f"{name}_hubc{k}", 0.17, 0.02, (wx, -0.1, 0.33), mats.flat("Chrome", "#c9ced6", rough=0.32, metal=1.0),
                          rot=(math.pi / 2, 0, 0), origin="center", segs=16, coll=C))
    ps.append(geo.box(f"{name}_wellgap", (1.9, 0.02, Z0), (L * 0.12, -0.01, Z0 / 2), mats.flat("WellGap", "#1f1d22"), coll=C))
    glass = mats.flat(f"TrGlass{night}", "#2b4b66", rough=0.08, spec=0.7, emission="#ffd39a" if night else None, estr=1.4 if night else 0)
    curt = ["#ffd05a", "#ff8fa3", "#fbf6ee", "#7fd3ff"]
    for k, wx in enumerate([v for v in (-L / 2 + 1.4, -L / 2 + 3.8, door_x - 2.2, door_x + 2.4, L / 2 - 1.5) if abs(v - door_x) > 1.2]):
        ps.append(geo.box(f"{name}_win{k}", (1.2, 0.05, 0.9), (wx, -0.02, Z0 + 1.75), glass, coll=C))
        ps.append(geo.box(f"{name}_winf{k}", (1.32, 0.04, 1.02), (wx, 0.0, Z0 + 1.75), trim, coll=C))
        ps.append(geo.box(f"{name}_cur{k}", (0.32, 0.03, 0.85), (wx - 0.42, -0.045, Z0 + 1.76), mats.flat(f"Curtain{k % 4}", curt[(k + seed) % 4]),
                          coll=C))
        if (k + seed) % 3 == 0:
            ps.append(geo.box(f"{name}_ac{k}", (0.6, 0.5, 0.4), (wx, -0.27, Z0 + 1.45), mats.painted("ACUnit", "#d9d6cf", var=0.08),
                              bevel=0.02, coll=C))
    # door, deck, steps, rail
    ps.append(geo.box(f"{name}_door", (0.85, 0.05, 1.95), (door_x, -0.02, Z0 + 1.0), mats.painted("TrDoor", "#fbf6ee", var=0.04), coll=C))
    ps.append(geo.box(f"{name}_doorwin", (0.4, 0.04, 0.4), (door_x, -0.05, Z0 + 1.55), glass, coll=C))
    ps.append(geo.sphere(f"{name}_knob", 0.035, loc=(door_x + 0.3, -0.07, Z0 + 0.95), mat=mats.flat("Brass", "#d2a44a", metal=1.0, rough=0.3),
                         segs=10, rings=6, coll=C))
    wood = mats.pbr("TrDeck", "wood_floor_deck", tint="#b89878", tint_amt=0.4, scale=1.2)
    if deck:
        ps.append(geo.box(f"{name}_deck", (2.8, 1.8, 0.1), (door_x, -0.95, Z0 - 0.05), wood, coll=C))
        for sx in (-1, 1):
            for sy in (-1, 1):
                ps.append(geo.box(f"{name}_dleg{sx}{sy}", (0.1, 0.1, Z0), (door_x + sx * 1.3, -0.95 + sy * 0.8, Z0 / 2 - 0.05), wood, coll=C))
        for k in range(3):
            ps.append(geo.box(f"{name}_stp{k}", (0.3, 1.0, 0.06), (door_x + 1.55 + 0.3 * k, -1.2, Z0 - 0.2 - 0.18 * k), wood, coll=C))
        rail = mats.painted("DeckRail", "#fbf6ee", var=0.03)
        ps.append(geo.box(f"{name}_rail", (2.8, 0.06, 0.06), (door_x, -1.83, Z0 + 0.9), rail, coll=C))
        ps.append(geo.box(f"{name}_railL", (0.06, 1.8, 0.06), (door_x - 1.4, -0.95, Z0 + 0.9), rail, coll=C))
        for k in range(10):
            ps.append(geo.box(f"{name}_bal{k}", (0.04, 0.04, 0.9), (door_x - 1.35 + k * 0.3, -1.83, Z0 + 0.45), rail, coll=C))
    if awning:
        aw = [mats.flat(f"Awn_{awning}", awning, rough=0.5, metal=0.3), mats.flat("AwnW", "#fbf6ec", rough=0.5, metal=0.3)]
        for k in range(14):
            ps.append(geo.box(f"{name}_awn{k}", (0.35, 2.4, 0.04), (door_x - 2.3 + k * 0.35, -1.1, Z0 + 2.45), aw[k % 2],
                              rot=(-0.12, 0, 0), coll=C))
        for sx in (-1, 1):
            ps.append(geo.cyl(f"{name}_apost{sx}", 0.04, Z0 + 2.3, (door_x + sx * 2.3, -2.2, 0.0), mats.flat("AwnPost", "#e9e2d2", metal=0.4),
                              segs=8, coll=C))
        if on:
            for k in range(10):
                ps.append(geo.sphere(f"{name}_bulb{k}", 0.04, loc=(door_x - 2.2 + k * 0.49, -2.25, Z0 + 2.15 - 0.12 * math.sin(k / 9 * math.pi)),
                                     mat=mats.flat("TrBulb", "#fff1d0", emission="#ffd59a", estr=2.5), segs=8, rings=6, coll=C))
    # hitch at the +X end, a gas meter, a propane tank pair
    ps.append(geo.tube(f"{name}_hitch", [(L / 2, 0.6, 0.4), (L / 2 + 1.1, W / 2, 0.35), (L / 2, W - 0.6, 0.4)], 0.05,
                       mats.flat("Hitch", "#3a3d45", metal=0.5), C))
    ps.append(geo.box(f"{name}_meter", (0.25, 0.15, 0.35), (-L / 2 + 0.6, -0.1, Z0 + 0.6), mats.flat("Meter", "#b9bec4", metal=0.6), coll=C))
    for k in range(2):
        ps.append(geo.cyl(f"{name}_propane{k}", 0.17, 0.75, (L / 2 + 0.5, 0.6 + 0.4 * k, 0.0), mats.flat("Propane", "#f6f3ec", rough=0.4),
                          segs=16, coll=C))
        ps.append(geo.sphere(f"{name}_ptop{k}", 0.17, loc=(L / 2 + 0.5, 0.6 + 0.4 * k, 0.75), mat=mats.flat("Propane", "#f6f3ec", rough=0.4),
                             scale=(1, 1, 0.5), segs=14, rings=8, coll=C))
    if dish:
        ps.append(geo.sphere(f"{name}_dish", 0.4, loc=(-L / 2 + 2.0, W / 2, Z0 + H + 0.75), mat=mats.flat("Dish", "#e9eef2", rough=0.4),
                             scale=(0.25, 1, 1), segs=16, rings=10, coll=C))
        ps.append(geo.cyl(f"{name}_dishp", 0.03, 0.6, (-L / 2 + 2.0, W / 2, Z0 + H + 0.1), mats.flat("DishPole", "#b9bec4", metal=0.6),
                          segs=8, coll=C))
    for p_ in ps:
        if p_ is not None:
            p_.parent = root
    root.rotation_euler = (0, 0, yaw)
    if night:
        lt = setkit.point_light(f"{name}_porch", (0, 0, 0), energy=35, color=(1.0, 0.82, 0.55), coll=C)
        lt.parent = root
        lt.location = (door_x, -2.8, Z0 + 2.0)
    return root


def flamingo(name, loc, yaw, C, head_down=False):
    """A plastic lawn flamingo: glossy pink body, an S neck, a small head with a black-tipped bent bill, two wire legs."""
    root = geo.empty(name, loc, C)
    pink = mats.flat("FlamingoPink", "#ff6fa0", rough=0.25, coat=0.6, spec=0.6)
    dark = mats.flat("FlamingoBill", "#1f1d22", rough=0.4)
    wire = mats.flat("FlamingoLeg", "#3a3d45", rough=0.4, metal=0.7)
    ps = []
    b = geo.sphere(f"{name}_body", 0.16, loc=(0, 0, 0.72), mat=pink, scale=(1.6, 0.75, 0.85), segs=18, rings=10, coll=C)
    ps.append(b)
    ps.append(geo.sphere(f"{name}_tail", 0.08, loc=(-0.25, 0, 0.78), mat=pink, scale=(1.3, 0.6, 0.5), segs=10, rings=6, coll=C))
    ps.append(geo.sphere(f"{name}_wing", 0.12, loc=(-0.02, 0.09, 0.75), mat=mats.flat("FlamingoWing", "#ff4f8a", rough=0.25, coat=0.5),
                         scale=(1.5, 0.3, 0.7), segs=12, rings=8, coll=C))
    if head_down:
        neck = [(0.2, 0, 0.75), (0.32, 0, 0.62), (0.36, 0, 0.42), (0.3, 0, 0.3)]
        hx, hz = 0.3, 0.28
    else:
        neck = [(0.2, 0, 0.78), (0.3, 0, 0.92), (0.18, 0, 1.08), (0.24, 0, 1.22)]
        hx, hz = 0.27, 1.25
    ps.append(geo.tube(f"{name}_neck", neck, 0.03, pink, C))
    ps.append(geo.sphere(f"{name}_head", 0.055, loc=(hx, 0, hz), mat=pink, segs=12, rings=8, coll=C))
    ps.append(geo.tube(f"{name}_bill", [(hx + 0.04, 0, hz), (hx + 0.1, 0, hz - 0.02), (hx + 0.12, 0, hz - 0.07)], 0.016,
                       mats.flat("FlamingoBillW", "#fbf6ee"), C))
    ps.append(geo.sphere(f"{name}_tip", 0.018, loc=(hx + 0.12, 0, hz - 0.08), mat=dark, segs=8, rings=6, coll=C))
    ps.append(geo.sphere(f"{name}_eye", 0.012, loc=(hx + 0.02, -0.045, hz + 0.015), mat=dark, segs=6, rings=4, coll=C))
    for s in (-1, 1):
        ps.append(geo.cyl(f"{name}_leg{s}", 0.007, 0.65, (0.0, s * 0.04, -0.05), wire, segs=6, coll=C))
    for p_ in ps:
        p_.parent = root
    root.rotation_euler = (0, 0, yaw)
    return root


def lawn_chair(name, loc, yaw, C, color="#5ec8c0", color2="#fbf6ee"):
    """A folding aluminium lawn chair with woven webbing straps."""
    root = geo.empty(name, loc, C)
    alu = mats.flat("ChairAlu", "#d3d8dd", rough=0.3, metal=1.0)
    w1 = mats.flat(f"Web_{color}", color, rough=0.6)
    w2 = mats.flat(f"Web_{color2}", color2, rough=0.6)
    ps = []
    for s in (-1, 1):
        ps.append(geo.tube(f"{name}_side{s}", [(0.3, s * 0.28, 0.0), (-0.05, s * 0.28, 0.4), (-0.3, s * 0.28, 0.0)], 0.015, alu, C))
        ps.append(geo.tube(f"{name}_arm{s}", [(0.25, s * 0.29, 0.6), (-0.1, s * 0.29, 0.6)], 0.018, alu, C))
        ps.append(geo.tube(f"{name}_back{s}", [(-0.12, s * 0.27, 0.4), (-0.3, s * 0.27, 0.95)], 0.015, alu, C))
        ps.append(geo.tube(f"{name}_armp{s}", [(0.22, s * 0.29, 0.6), (0.2, s * 0.29, 0.2)], 0.013, alu, C))
    for k in range(5):
        ps.append(geo.box(f"{name}_seat{k}", (0.06, 0.55, 0.008), (0.2 - k * 0.075, 0, 0.42), w1 if k % 2 else w2, coll=C))
        ps.append(geo.box(f"{name}_bweb{k}", (0.006, 0.55, 0.07), (-0.14 - k * 0.032, 0, 0.47 + k * 0.1), w1 if k % 2 else w2,
                          rot=(0, -0.32, 0), coll=C))
    for p_ in ps:
        p_.parent = root
    root.rotation_euler = (0, 0, yaw)
    return root


def kettle_grill(name, loc, C, time):
    x, y, z = loc
    blk = mats.flat("GrillBlack", "#1e1e24", rough=0.35, metal=0.3)
    geo.sphere(f"{name}_bowl", 0.3, loc=(x, y, z + 0.78), mat=blk, scale=(1, 1, 0.75), segs=20, rings=10, coll=C)
    lid = geo.sphere(f"{name}_lid", 0.3, loc=(x + 0.25, y, z + 0.95), mat=blk, scale=(0.75, 1, 1), segs=20, rings=10, coll=C)
    lid.rotation_euler = (0, 0.4, 0)
    geo.cyl(f"{name}_grate", 0.29, 0.01, (x, y, z + 0.9), mats.flat("Grate", "#8a8f96", metal=0.8), segs=20, coll=C)
    for k in range(3):
        geo.box(f"{name}_dog{k}", (0.16, 0.035, 0.035), (x - 0.08 + 0.08 * k, y - 0.1 + 0.1 * k, z + 0.93),
                mats.flat("HotDogG", "#b4503a", rough=0.4), coll=C)
    for k in range(3):
        a = k * 2 * math.pi / 3
        geo.cyl(f"{name}_leg{k}", 0.015, 0.7, (x + 0.2 * math.cos(a), y + 0.2 * math.sin(a), z), mats.flat("GrillLeg", "#c9ccd3", metal=0.8),
                rot=(0.15 * math.sin(a), -0.15 * math.cos(a), 0), segs=6, coll=C)
    geo.tube(f"{name}_smoke", [(x, y, z + 1.0), (x + 0.1, y + 0.05, z + 1.4), (x - 0.05, y + 0.12, z + 1.8), (x + 0.12, y + 0.2, z + 2.2)],
             0.06, mats.flat("Smoke", "#e9eef2", rough=0.9, alpha=0.35), C, taper=[0.6, 1.0, 1.3, 1.6])
    if time != "day":
        setkit.point_light(f"{name}_coals", (x, y, z + 1.0), energy=15 if time == "night" else 4, color=(1.0, 0.5, 0.2), coll=C)


def picnic_table(name, loc, yaw, C):
    root = geo.empty(name, loc, C)
    wood = mats.pbr("PicnicWood", "wood_planks", tint="#c49a6c", tint_amt=0.45, scale=0.9)
    ps = []
    for k in range(4):
        ps.append(geo.box(f"{name}_top{k}", (1.9, 0.18, 0.05), (0, -0.3 + k * 0.2, 0.75), wood, coll=C))
    for s in (-1, 1):
        for k in range(2):
            ps.append(geo.box(f"{name}_seat{s}{k}", (1.9, 0.14, 0.045), (0, s * (0.62 + k * 0.15), 0.45), wood, coll=C))
        for sx in (-1, 1):
            ps.append(geo.box(f"{name}_leg{s}{sx}", (0.08, 0.08, 1.0), (sx * 0.7, s * 0.4, 0.4), wood, rot=(s * 0.62, 0, 0), coll=C))
    for sx in (-1, 1):
        ps.append(geo.box(f"{name}_brace{sx}", (0.07, 1.6, 0.07), (sx * 0.7, 0, 0.4), wood, coll=C))
    # a checked cloth, a pitcher, cups, a bowl of chips
    ps.append(geo.box(f"{name}_cloth", (1.0, 0.75, 0.005), (0.3, 0, 0.778), mats.patterned("Gingham", "#ff6f91", pattern="tiles", scale=0.12,
                                                                                       line="#fbf6ee", mortar=0.25, var=0.02), coll=C))
    ps.append(geo.cyl(f"{name}_pitcher", 0.08, 0.24, (0.4, 0.1, 0.78), mats.flat("Pitcher", "#fff1a0", rough=0.1, alpha=0.75), segs=14, coll=C))
    ps.append(geo.cyl(f"{name}_bowl", 0.14, 0.07, (0.0, -0.15, 0.78), mats.flat("ChipBowl", "#5ec8c0"), r2=0.17, segs=16, coll=C))
    for k in range(3):
        ps.append(geo.cyl(f"{name}_cup{k}", 0.04, 0.1, (-0.4 + 0.15 * k, 0.15, 0.78), mats.flat("RedCup", "#e2424f"), r2=0.05, segs=10, coll=C))
    for p_ in ps:
        p_.parent = root
    root.rotation_euler = (0, 0, yaw)
    return root


def laundry_line(name, a, b, C, seed=2):
    """Two T-posts with three lines and pegged clothes (shirts, towels, a sheet) hanging with a little sway."""
    rnd = random.Random(seed)
    post = mats.flat("LaundryPost", "#b9bec4", metal=0.6, rough=0.4)
    ax, ay = a
    bx, by = b
    for nm, (x, y) in (("a", a), ("b", b)):
        geo.cyl(f"{name}_post{nm}", 0.04, 2.0, (x, y, 0.0), post, segs=8, coll=C)
        geo.box(f"{name}_t{nm}", (0.9, 0.06, 0.06), (x, y, 2.0), post, coll=C)
    cols = ["#ff8fa3", "#7fd3ff", "#ffd05a", "#fbf6ee", "#c8f07a", "#b9a5f0", "#ff9b6a"]
    L = math.hypot(bx - ax, by - ay)
    yaw = math.atan2(by - ay, bx - ax)
    for li, off in enumerate((-0.35, 0.0, 0.35)):
        ox, oy = -math.sin(yaw) * off, math.cos(yaw) * off
        kit.wire(f"{name}_line{li}", (ax + ox, ay + oy, 1.98), (bx + ox, by + oy, 1.98), sag=0.15, coll=C)
        if li == 1:
            continue
        t = 0.08
        k = 0
        while t < 0.9:
            kind = rnd.choice(("shirt", "towel", "sheet", "sock"))
            w = {"shirt": 0.55, "towel": 0.5, "sheet": 1.2, "sock": 0.12}[kind]
            h = {"shirt": 0.6, "towel": 0.75, "sheet": 1.1, "sock": 0.3}[kind]
            tt = t + w / L / 2
            sag = 0.15 * 4 * tt * (1 - tt)
            cx, cy = ax + (bx - ax) * tt + ox, ay + (by - ay) * tt + oy
            col = cols[rnd.randrange(len(cols))]
            m = mats.pbr(f"Cloth_{col}", "cotton_jersey", tint=col, tint_amt=0.8, scale=0.5)
            ob = geo.box(f"{name}_c{li}{k}", (w, 0.02, h), (cx, cy, 1.98 - sag - h / 2), m, rot=(rnd.uniform(-0.06, 0.06), 0, yaw), coll=C)
            if kind == "shirt":
                for s in (-1, 1):
                    geo.box(f"{name}_sl{li}{k}{s}", (0.2, 0.02, 0.25), (cx + math.cos(yaw) * s * 0.33, cy + math.sin(yaw) * s * 0.33,
                                                                       1.98 - sag - 0.15), m, rot=(0, s * 0.5, yaw), coll=C)
            for s in (-1, 1):
                geo.box(f"{name}_peg{li}{k}{s}", (0.02, 0.03, 0.07), (cx + math.cos(yaw) * s * w * 0.4, cy + math.sin(yaw) * s * w * 0.4,
                                                                     1.98 - sag), mats.flat("Peg", "#e9d6a8"), coll=C)
            t += w / L + 0.03
            k += 1


def tiki_torch(name, loc, time, C):
    x, y, z = loc
    geo.cyl(f"{name}_pole", 0.025, 1.6, (x, y, z), mats.painted("Bamboo", "#c9a26a", var=0.1), segs=8, coll=C)
    geo.cyl(f"{name}_can", 0.06, 0.2, (x, y, z + 1.6), mats.painted("TikiCan", "#8a5a3c", var=0.1), r2=0.08, segs=10, coll=C)
    if time != "day":
        geo.sphere(f"{name}_flame", 0.05, loc=(x, y, z + 1.9), mat=mats.unlit("TikiFlame", "#ffb347", 4.0), scale=(1, 1, 2.0), coll=C,
                   segs=10, rings=6)
        setkit.point_light(f"{name}_light", (x, y, z + 1.95), energy=14 if time == "night" else 5, color=(1.0, 0.6, 0.3), coll=C)


def wood_fence(prefix, a, b, C, h=1.8):
    wood = mats.pbr("FenceWood", "wood_planks", tint="#b08a62", tint_amt=0.45, scale=0.8)
    ax, ay = a
    bx, by = b
    L = math.hypot(bx - ax, by - ay)
    yaw = math.atan2(by - ay, bx - ax)
    n = max(1, int(L / 2.4))
    for i in range(n):
        t = (i + 0.5) / n
        geo.box(f"{prefix}_{i}", (L / n - 0.03, 0.05, h), (ax + (bx - ax) * t, ay + (by - ay) * t, h / 2), wood, rot=(0, 0, yaw), coll=C)
    for i in range(n + 1):
        t = i / n
        geo.box(f"{prefix}_p{i}", (0.12, 0.12, h + 0.1), (ax + (bx - ax) * t, ay + (by - ay) * t, (h + 0.1) / 2), wood, rot=(0, 0, yaw), coll=C)


def build(sc, time="day"):
    C = geo.collection("Set")
    rnd = random.Random(71)
    night = time == "night"
    on = time in ("night", "golden")
    # ground: dry lawn, the gravel lane, gravel pads
    lot = mats.painted("DryLawn", "#a9b46a", var=0.25, scale=0.8, detail_scale=40, bump=0.3, rough=0.95, base2="#c9c48a")
    geo.box("Lot", (80, 80, 0.1), (0, 20, 0.0), lot, coll=C)
    gravel = mats.painted("Gravel", "#cdc3b2", var=0.35, scale=6, detail_scale=160, bump=0.9, rough=0.95, base2="#ebe3d3")
    geo.box("Lane", (4.4, 44, 0.03), (0, 13, GZ + 0.0), gravel, coll=C)
    geo.box("OfficePad", (14, 6, 0.03), (0.5, 27.0, GZ), gravel, coll=C)
    peb = [mats.flat(f"Pebble{k}", c, rough=0.9) for k, c in enumerate(("#a89f90", "#d9d1c2", "#8f877a", "#efe8da"))]
    for k in range(240):
        x, y = rnd.uniform(-2.2, 2.2), rnd.uniform(-9.0, 9.0)
        geo.sphere(f"Peb{k}", rnd.uniform(0.02, 0.045), loc=(x, y, GZ + 0.02), mat=peb[k % 4], scale=(1.3, 1.0, 0.5), segs=6, rings=4,
                   coll=C)
    for k, (x0, x1, y0, y1) in enumerate(((2.4, 4.3, -6, 10.5), (-4.3, -2.4, -6, 13), (2.4, 4.4, 13, 25), (-11, -8.3, -6, 25), (8.3, 11, -6, 25))):
        kit.grass_patch(f"Grass{k}", x0, x1, y0, y1, z=GZ, n=1600, h=0.14, seed=k + 2, coll=C, root="#5f7a35", tip="#c4c46a")
    for k in range(6):                                     # bare dirt patches
        geo.box(f"Dirt{k}", (rnd.uniform(0.8, 1.6), rnd.uniform(0.6, 1.4), 0.004), (rnd.choice((-1, 1)) * rnd.uniform(2.6, 3.8),
                                                                                    rnd.uniform(-5, 20), GZ + 0.002),
                mats.flat("DirtPatch", "#b39a74", rough=0.95, alpha=0.7), rot=(0, 0, rnd.uniform(0, 3)), coll=C)
    # trailers
    trailer("TrR0", (4.3, 4.2, GZ), -math.pi / 2, C, time, L=13.0, color="#bfe8de", band="#ff8fa3", door_x=-1.4, awning="#ff8fa3",
            dish=True, seed=1)
    trailer("TrR1", (4.3, 19.5, GZ), -math.pi / 2, C, time, L=12.0, color="#fbe3b0", band="#3d6fa8", door_x=0.5, awning="#3d6fa8", seed=2)
    trailer("TrL0", (-4.3, 0.5, GZ), math.pi / 2, C, time, L=12.5, color="#ffd0d8", band="#2fa89a", door_x=1.0, awning="#5ec8c0", seed=3)
    trailer("TrL1", (-4.3, 16.0, GZ), math.pi / 2, C, time, L=12.0, color="#d8d0f0", band="#ff9b6a", door_x=-1.0, awning="#ffd05a",
            dish=True, seed=4)
    # the office trailer closing the lane, with our own sign
    trailer("Office", (0.5, 29.5, GZ), 0.0, C, time, L=11.0, color="#fbf6ec", band="#5ec8c0", door_x=1.1, awning="#ff6f91", seed=5)
    kit.sign_board("OfficeSign", (0.5, 29.35, 3.35), ["WOBBLY PELICAN", "TRAILER COURT"], w=6.0, h=1.4, bg="#ff6f91", fg="#fbf6ee", coll=C,
                   posts=False, sizes=[0.55, 0.32])
    kit.sign_board("OfficeWord", (-2.6, 29.2, 1.6), ["OFFICE", "RING BELL"], w=1.4, h=0.65, bg="#ffd05a", fg="#2a2530", coll=C, posts=False,
                   sizes=[0.22, 0.13])
    if on:
        geo.box("OfficeSignGlow", (6.0, 0.05, 0.06), (0.5, 29.1, 4.15), mats.flat("SignTube", "#ffffff", emission="#ffe2ea", estr=7.0), coll=C)
    # the entrance: a sign on posts, a mailbox cluster, a speed bump
    kit.sign_board("EntrySign", (-3.4, -8.5, GZ), ["WOBBLY PELICAN", "SLOW 5 MPH"], w=2.4, h=0.9, bg="#5ec8c0", fg="#fbf6ee", coll=C,
                   posts=True, sizes=[0.28, 0.16], post_h=1.2, yaw=0.35)
    geo.box("MailCluster", (1.4, 0.5, 1.0), (3.2, -7.0, GZ + 1.0), mats.painted("MailCl", "#c9ccd3", var=0.04, metal=0.6), bevel=0.02, coll=C)
    geo.box("MailClPost", (0.15, 0.15, 0.5), (3.2, -7.0, GZ + 0.25), mats.flat("MailClPost", "#5f646c", metal=0.5), coll=C)
    for k in range(8):
        geo.box(f"MailDoor{k}", (0.3, 0.02, 0.2), (2.75 + (k % 4) * 0.31, -7.26, GZ + 1.25 - (k // 4) * 0.42), mats.flat("MailDoor", "#e9edf0",
                                                                                                                       metal=0.5), coll=C)
    geo.box("SpeedBump", (4.4, 0.4, 0.08), (0, -0.8, GZ + 0.03), mats.flat("Bump", "#ffd05a", rough=0.6), bevel=0.03, coll=C)
    for k in range(5):
        geo.box(f"BumpStripe{k}", (0.35, 0.41, 0.081), (-1.8 + k * 0.9, -0.8, GZ + 0.03), mats.flat("BumpBlk", "#2a2530", rough=0.6),
                coll=C)
    kit.trash_can("TPBin0", (-2.0, -1.8, GZ), coll=C, color="#2f5d55")
    kit.trash_can("TPBin1", (-2.05, -1.1, GZ), coll=C, color="#3d6fa8")
    props.cc0("plastic_crate_03", (-1.95, 0.4, GZ), rot=(0, 0, 0.3), coll=C)
    props.cc0("cardboard_box_01", (-2.1, 1.0, GZ), rot=(0, 0, -0.2), coll=C)
    kit.flipflop("TPFlop0", (0.9, 0.8, GZ + 0.03), 0.4, "#ffd05a", C)
    kit.flipflop("TPFlop1", (1.1, 0.7, GZ + 0.03), 0.9, "#ffd05a", C)
    geo.sphere("LaneBall", 0.15, loc=(-0.9, 1.6, GZ + 0.15), mat=_toon("LaneBall", "#ff6f91"), segs=16, rings=10, coll=C)
    # the main yard (right, in front of TrR0): lawn chairs under the awning, flamingos, the grill, a cooler, a kiddie pool
    lawn_chair("ChairA", (3.55, 4.8, GZ + 0.62), math.pi - 0.5, C, color="#5ec8c0")
    lawn_chair("ChairB", (3.5, 6.5, GZ + 0.62), math.pi + 0.3, C, color="#ff8fa3")
    props.cc0("plastic_monobloc_chair_01", (3.5, 8.0, GZ), rot=(0, 0, 2.6), coll=C)
    props.cc0("side_table_01", (3.7, 5.65, GZ + 0.62), coll=C)
    for k, (x, y, yaw, down) in enumerate(((1.5, 3.6, 2.6, False), (1.75, 4.3, 2.2, True), (1.9, 8.4, 3.4, False), (-2.3, 3.4, -0.5, False),
                                           (-2.6, 4.0, 0.2, True))):
        flamingo(f"Flamingo{k}", (x, y, GZ + 0.05), yaw, C, head_down=down)
    kettle_grill("Grill", (4.0, 2.7, GZ), C, time)
    geo.box("Cooler", (0.65, 0.42, 0.4), (3.3, 3.65, GZ + 0.2), mats.flat("TPCooler", "#3d6fa8", rough=0.4), bevel=0.04, coll=C)
    geo.box("CoolerLid", (0.67, 0.44, 0.06), (3.3, 3.65, GZ + 0.42), mats.flat("TPCoolerLid", "#fbf6ee", rough=0.4), bevel=0.02, coll=C)
    geo.cyl("KiddiePool", 0.8, 0.25, (3.3, 14.7, GZ), mats.flat("Pool", "#7fd3ff", rough=0.4), segs=28, coll=C)
    geo.cyl("KiddieWater", 0.74, 0.02, (3.3, 14.7, GZ + 0.2), mats.water("KiddieW", shallow="#8fe8f0", deep="#3fbfe0", wave_scale=10), segs=28, coll=C)
    geo.sphere("BeachBall", 0.18, loc=(2.6, 15.6, GZ + 0.18), mat=_toon("BeachBall", "#ffd05a"), segs=16, rings=10, coll=C)
    picnic_table("Picnic", (3.0, 9.6, GZ), math.pi / 2, C)
    for k, (x, y) in enumerate(((1.3, 2.6), (2.35, 8.9), (-2.45, 6.5), (-2.45, 11.0))):
        tiki_torch(f"Tiki{k}", (x, y, GZ), time, C)
    # potted plants, a wind spinner, a gnome on the left yard; a laundry line between the left trailers
    for k, (x, y) in enumerate(((2.45, 2.9), (-2.6, 9.5), (2.5, 13.5))):
        props.cc0(("potted_plant_01", "potted_plant_02", "planter_pot_clay")[k], (x, y, GZ), coll=C)
    geo.cyl("SpinPole", 0.012, 1.3, (-2.7, 7.6, GZ), mats.flat("SpinPole", "#c9ccd3", metal=0.8), segs=6, coll=C)
    for k in range(6):
        a = k / 6 * 2 * math.pi
        geo.box(f"Spin{k}", (0.03, 0.22, 0.08), (-2.7, 7.6 + 0.12 * math.cos(a), GZ + 1.3 + 0.12 * math.sin(a)),
                mats.flat(f"Spin{k % 3}", ("#ff6f91", "#ffd05a", "#7fd3ff")[k % 3]), rot=(a, 0.5, 0), coll=C)
    gnome_b = _toon("GnomeBlue", "#3d6fa8")
    geo.cyl("GnomeBody", 0.09, 0.2, (-2.4, 4.6, GZ), gnome_b, r2=0.06, segs=12, coll=C)
    geo.sphere("GnomeHead", 0.06, loc=(-2.4, 4.6, GZ + 0.25), mat=_toon("GnomeFace", "#f0c9a0"), segs=12, rings=8, coll=C)
    geo.cyl("GnomeHat", 0.065, 0.18, (-2.4, 4.6, GZ + 0.28), _toon("GnomeHat", "#e2424f"), r2=0.0, segs=12, coll=C)
    geo.sphere("GnomeBeard", 0.05, loc=(-2.4, 4.55, GZ + 0.2), mat=_toon("GnomeBeard", "#fbf6ee"), scale=(1, 0.6, 1.2), segs=10, rings=6, coll=C)
    laundry_line("Laundry", (-2.3, 5.4), (-4.4, 5.6), C)
    laundry_line("Laundry3", (-2.6, 8.0), (-7.6, 8.6), C, seed=9)
    laundry_line("Laundry2", (7.4, 12.6), (2.6, 12.1), C, seed=5)
    # cars and a golf cart, palms, the fence round the lot, park lamps
    kit.car("TPCar", (-1.0, 22.5, GZ), math.pi / 2, "#ff9b6a", "wagon", C, plate="PLM 818")
    kit.car("TPCar2", (9.2, 12.6, GZ), math.pi / 2, "#7fd3c7", "sedan", C, plate="SUN 551")
    cart = mats.painted("GolfCart", "#fbf6ee", var=0.03)
    geo.box("GolfBody", (1.2, 2.2, 0.5), (-3.0, -2.5, GZ + 0.55), cart, bevel=0.08, coll=C)
    geo.box("GolfSeat", (1.1, 0.5, 0.15), (-3.0, -2.7, GZ + 0.9), mats.flat("GolfSeat", "#5ec8c0"), bevel=0.04, coll=C)
    geo.box("GolfRoof", (1.25, 1.6, 0.06), (-3.0, -2.6, GZ + 2.0), cart, coll=C)
    for sx in (-1, 1):
        for sy in (-1, 1):
            geo.cyl(f"GolfPost{sx}{sy}", 0.025, 1.1, (-3.0 + sx * 0.55, -2.6 + sy * 0.7, GZ + 0.9), mats.flat("GolfPost", "#c9ccd3", metal=0.8),
                    segs=6, coll=C)
            geo.cyl(f"GolfWheel{sx}{sy}", 0.2, 0.15, (-3.0 + sx * 0.55, -2.5 + sy * 0.8, GZ + 0.2), mats.flat("Tyre", "#2a2530"),
                    rot=(0, math.pi / 2, 0), origin="center", segs=14, coll=C)
    for k, (x, y, h) in enumerate(((9.5, -4.0, 7.5), (9.5, 12.0, 8.5), (-9.5, 8.0, 8.0), (-9.6, 24.0, 7.2), (6.8, 27.5, 8.8), (-6.0, 30.5, 7.8),
                                   (10.0, 30.0, 9.0), (-9.8, -6.0, 7.0))):
        kit.palm(f"TPPalm{k}", (x, y, GZ), h=h, seed=k + 101, coll=C)
    for k, (a, b) in enumerate((((-11.5, -9.0), (-11.5, 34.0)), ((11.5, -9.0), (11.5, 34.0)), ((-11.5, 34.0), (11.5, 34.0)))):
        wood_fence(f"Fence{k}", a, b, C)
    for k, (x, y) in enumerate(((-2.5, -1.5), (2.5, 15.0), (-2.5, 22.0))):
        kit.lamp_post(f"TPLamp{k}", (x, y, GZ), h=4.2, coll=C, arm=0.7, yaw=0.0 if x < 0 else math.pi)
        setkit.lamp_glow((x + (0.7 if x < 0 else -0.7), y, 4.1), time, f"TPLampL{k}", energy=180, coll=C)
    for k, (x, y, z) in enumerate(((-2.0, 18.0, 9.0), (3.0, 24.0, 11.0))):
        if time != "night":
            kit.gull(f"TPGull{k}", (x, y, z), span=0.8, flap=0.25, yaw=0.6 * k, coll=C)
    # a palm cluster on the left and a power line across the lane (with a pair of sneakers) give the wide's sky a subject
    for k, (x, y, h) in enumerate(((-2.9, 9.3, 8.6), (-3.5, 9.9, 7.4), (-3.1, 10.6, 9.4))):
        kit.palm(f"LanePalm{k}", (x, y, GZ), h=h, lean=(0.5 - 0.4 * k, -0.3), seed=k + 131, coll=C)
    for k, (x, y) in enumerate(((2.4, -1.2), (-2.5, 12.0), (2.6, 26.0))):
        kit.utility_pole(f"TPPole{k}", (x, y, GZ), h=7.8, coll=C)
    kit.wire("PowerA", (2.4, -1.2, 7.6), (-2.5, 12.0, 7.6), sag=0.9, coll=C)
    kit.wire("PowerA2", (2.4, -1.2, 7.3), (-2.5, 12.0, 7.3), sag=0.9, coll=C)
    kit.wire("PowerB", (-2.5, 12.0, 7.6), (2.6, 26.0, 7.6), sag=0.9, coll=C)
    sx_, sy_, sz_ = (2.4 - 2.5) / 2, (-1.2 + 12.0) / 2, 7.6 - 0.9
    shoe = mats.flat("HangSneaker", "#fbf6ee", rough=0.5)
    for k, dx in enumerate((-0.12, 0.12)):
        geo.tube(f"Lace{k}", [(sx_, sy_, sz_), (sx_ + dx, sy_, sz_ - 0.25)], 0.006, mats.flat("Lace", "#2a2530"), C)
        geo.box(f"HangShoe{k}", (0.12, 0.3, 0.12), (sx_ + dx, sy_, sz_ - 0.33), shoe, rot=(0.5, 0, 0.3 * k), bevel=0.04, coll=C)
        geo.box(f"HangSole{k}", (0.13, 0.31, 0.03), (sx_ + dx, sy_ - 0.05, sz_ - 0.4), mats.flat("SneakSole", "#ff6f91"), rot=(0.5, 0, 0.3 * k),
                coll=C)
    setkit.string_lights("YardLights", (2.1, 3.3, GZ + 2.9), (-2.1, 3.8, GZ + 2.9), n=14, sag=0.35, time=time, coll=C)
    setkit.string_lights("YardLights2", (2.1, 15.3, GZ + 2.9), (-2.1, 13.0, GZ + 2.9), n=14, sag=0.35, time=time, coll=C)
    if night:
        setkit.point_light("MainFill", (2.2, 0.6, 2.4), energy=12, color=(1.0, 0.85, 0.65), coll=C)
        setkit.point_light("OfficeGlow", (0.5, 27.6, 3.2), energy=200, color=(1.0, 0.85, 0.9), coll=C)
    if night:
        for nm, e in (("YardLights_glow", 35), ("YardLights2_glow", 35), ("TPLampL0", 90), ("TPLampL1", 90), ("TPLampL2", 90)):
            ob = C.objects.get(nm)
            if ob is not None:
                ob.data.energy = e
    for ob in C.objects:
        if ob.type == "LIGHT" and ob.name not in ("TPLampL0", "YardLights_glow"):
            ob.data.use_shadow = False
    return {}
