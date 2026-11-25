# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Mr Miro
"""The ice-cream street (ours): a pastel residential street running along +Y (road x -4 .. 4), sidewalks, lawns and
small ranch houses on both sides (right fronts at x = 11, left at x = -11), our "FROSTY FLAMINGO" ice-cream truck parked
at the right curb with its serving window toward the sidewalk, kids' bikes, a sprinkler, mailboxes, palms. Made-up
words only."""
import math
import random

import bmesh
import bpy

import geo
import kit
import mats
import props
import setkit

SUN = {"day": (0.5, -0.75, 0.5), "golden": (0.12, -0.98, 0.15)}
MAIN = "truck_window"
SZ = 0.15                                        # sidewalk top
SPOTS = {
    "truck_window": dict(loc=(4.9, 5.6, SZ), yaw=0.5, kind="stand"),
    "queue_back": dict(loc=(5.1, 4.1, SZ), yaw=0.35, kind="stand"),
    "curb_sit": dict(loc=(4.25, 2.4, 0.17), yaw=0.2, kind="sit"),
    "lawn_sprinkler": dict(loc=(8.2, 0.6, 0.12), yaw=0.4, kind="stand"),
    "mailbox": dict(loc=(5.4, -1.8, SZ), yaw=0.3, kind="stand"),
    "porch": dict(loc=(10.0, 2.0, 0.42), yaw=1.2, kind="stand"),
    "walk_in": dict(loc=(5.0, -14.0, SZ), yaw=math.pi, kind="walk_in", to=(4.9, 5.6, SZ)),
    "walk_out": dict(loc=(4.9, 5.6, SZ), yaw=0.0, kind="walk_out", to=(5.0, 22.0, SZ)),
}
CAMS = {
    "wide": ((5.45, 0.1, 1.3), (2.2, 14.0, 1.0), 28),
    "medium": ((6.33, 3.55, SZ + 1.09), (4.9, 5.6, SZ + 0.64), 40),
    "close": ((5.75, 4.4, SZ + 1.21), (4.9, 5.6, SZ + 0.91), 50),
}
TRUCK = (2.55, 7.3)                               # truck centre (bow +Y)


def _toon(name, color, shade=0.75, gloss=0.4):
    import char
    return char.toon_flat(name, color, shade_mult=shade, gloss=gloss)


# ------------------------------------------------------------------ the truck (ours)
def icecream_truck(name, loc, yaw, C, time):
    """A rounded step-van: cab + tall body in pink with a mint skirt, a serving window with a striped awning on the
    local -Y side, menu panels, a giant cone with scoops and a cherry on the roof. Bow along local +X."""
    root = geo.empty(name, loc, C)
    pink = mats.painted("TruckPink", "#ffb3c7", var=0.04, bump=0.04, rough=0.45, coat=0.2)
    mint = mats.painted("TruckMint", "#7fdcc8", var=0.04, bump=0.04, rough=0.45, coat=0.2)
    cream = mats.painted("TruckCream", "#fff4e2", var=0.03, rough=0.5)
    chrome = mats.flat("Chrome", "#c9ced6", rough=0.32, metal=1.0)
    glass = mats.flat("TruckGlass", "#2a4b5c", rough=0.05, spec=0.8, alpha=0.6)
    rubber = mats.flat("Rubber", "#1b1a1e", rough=0.8)
    on = time in ("night", "golden")
    night = time == "night"
    ps = []
    W = 2.3
    ps.append(geo.box(f"{name}_body", (4.3, W, 2.45), (-0.55, 0, 2.0), pink, bevel=0.14, segs=3, coll=C))
    ps.append(geo.box(f"{name}_nameband", (4.1, W + 0.03, 0.64), (-0.55, 0, 2.82), cream, bevel=0.04, coll=C))
    ps.append(geo.box(f"{name}_skirt", (4.36, W + 0.04, 0.55), (-0.55, 0, 1.0), mint, bevel=0.08, coll=C))
    ps.append(geo.box(f"{name}_roofcap", (4.2, W - 0.1, 0.12), (-0.55, 0, 3.24), cream, bevel=0.05, coll=C))
    ps.append(geo.box(f"{name}_cab", (1.4, W - 0.04, 1.7), (2.3, 0, 1.55), pink, bevel=0.16, segs=3, coll=C))
    ps.append(geo.box(f"{name}_hood", (0.75, W - 0.1, 0.75), (3.25, 0, 1.0), pink, bevel=0.16, segs=3, coll=C))
    ps.append(geo.box(f"{name}_ws", (0.06, W - 0.3, 0.75), (2.98, 0, 1.95), glass, rot=(0, -0.25, 0), coll=C))
    for s in (-1, 1):
        ps.append(geo.box(f"{name}_sidewin{s}", (0.9, 0.04, 0.6), (2.3, s * (W / 2 - 0.01), 1.95), glass, coll=C))
        ps.append(geo.box(f"{name}_mirror{s}", (0.08, 0.12, 0.25), (3.0, s * (W / 2 + 0.22), 1.85), chrome, bevel=0.02, coll=C))
        ps.append(geo.box(f"{name}_head{s}", (0.04, 0.26, 0.2), (3.63, s * 0.75, 1.05), mats.flat("HeadLamp", "#fff7e0", rough=0.1,
                                                                                            emission="#fff4d8", estr=3.0 if night else 0.25),
                          bevel=0.03, coll=C))
    ps.append(geo.box(f"{name}_grille", (0.04, 1.0, 0.4), (3.63, 0, 0.95), chrome, bevel=0.02, coll=C))
    for sx in (-1, 1):
        ps.append(geo.cyl(f"{name}_bumper{sx}", 0.08, W, (sx * 0.0 + (3.68 if sx > 0 else -2.8), 0, 0.62), chrome, rot=(math.pi / 2, 0, 0),
                          origin="center", segs=16, coll=C))
    for ax in (2.4, -1.7):
        for s in (-1, 1):
            ps.append(geo.cyl(f"{name}_tyre{ax}{s}", 0.42, 0.3, (ax, s * (W / 2 - 0.12), 0.42), rubber, rot=(math.pi / 2, 0, 0),
                              origin="center", segs=24, coll=C))
            ps.append(geo.cyl(f"{name}_hub{ax}{s}", 0.22, 0.02, (ax, s * (W / 2 + 0.04), 0.42), chrome, rot=(math.pi / 2, 0, 0),
                              origin="center", segs=16, coll=C))
            ps.append(geo.cyl(f"{name}_arch{ax}{s}", 0.5, 0.03, (ax, s * (W / 2 + 0.005), 0.55), mats.flat("Arch", "#2a2530"),
                              rot=(math.pi / 2, 0, 0), origin="center", segs=24, coll=C))
    # the serving window (local -Y side): a lit recess, a counter, an awning, menu panels, words
    wy = -W / 2
    ps.append(geo.box(f"{name}_winhole", (1.6, 0.06, 0.95), (0.2, wy - 0.005, 2.0), mats.flat(f"WinIn{night}", "#8fd8c8",
                                                                                         emission="#fff0d8" if night else None,
                                                                                         estr=0.35 if night else 0.0), coll=C))
    for k in range(2):                                       # shelves of tubs on the back wall of the window
        ps.append(geo.box(f"{name}_wshelf{k}", (1.5, 0.08, 0.03), (0.2, wy - 0.04, 1.85 + k * 0.3), chrome, coll=C))
        for j in range(7):
            col = ("#ffb3cf", "#b9f0d8", "#fff2c8", "#8a5a3c", "#ffd05a", "#c8b6f0", "#ff9b6a")[(j + k) % 7]
            ps.append(geo.cyl(f"{name}_tub{k}{j}", 0.07, 0.12, (-0.4 + j * 0.2, wy - 0.07, 1.865 + k * 0.3), mats.flat(f"Tub{col}", col,
                                                                                                                rough=0.4),
                              rot=(math.pi / 2, 0, 0), origin="center", segs=12, coll=C))
    for k in range(3):                                       # sliding window frame bars
        ps.append(geo.box(f"{name}_wbar{k}", (0.04, 0.05, 0.95), (-0.6 + k * 0.8, wy - 0.05, 2.0), chrome, coll=C))
    ps.append(geo.box(f"{name}_winframe", (1.75, 0.07, 0.08), (0.2, wy - 0.02, 2.5), chrome, coll=C))
    ps.append(geo.box(f"{name}_counter", (1.8, 0.32, 0.06), (0.2, wy - 0.14, 1.5), chrome, coll=C))
    for k in range(4):                                       # cones and a soft-serve machine behind the counter
        ps.append(geo.cyl(f"{name}_cone{k}", 0.05, 0.16, (-0.35 + 0.15 * k, wy - 0.18, 1.53), mats.flat("Waffle", "#d9a25a"), r2=0.0,
                          rot=(math.pi, 0, 0), segs=10, coll=C))
        ps.append(geo.sphere(f"{name}_scoop{k}", 0.055, loc=(-0.35 + 0.15 * k, wy - 0.18, 1.72),
                             mat=_toon(f"Scoop{k}", ("#ffb3cf", "#b9f0d8", "#fff2c8", "#8a5a3c")[k]), segs=12, rings=8, coll=C))
        ps.append(geo.cyl(f"{name}_conest{k}", 0.05, 0.16, (-0.35 + 0.15 * k, wy - 0.18, 1.66), mats.flat("Waffle", "#d9a25a"), r2=0.07,
                          segs=10, coll=C))
    ps.append(geo.box(f"{name}_machine", (0.45, 0.35, 0.6), (0.75, wy + 0.25, 1.85), chrome, bevel=0.03, coll=C))
    ps.append(geo.box(f"{name}_napkin", (0.12, 0.1, 0.14), (0.9, wy - 0.18, 1.6), mats.flat("Napkin", "#fbf8f2"), coll=C))
    for k in range(7):                                       # striped awning
        ps.append(geo.box(f"{name}_awn{k}", (0.26, 0.6, 0.03), (-0.58 + k * 0.26, wy - 0.28, 2.66), mats.flat("AwnW" if k % 2 else "AwnM",
                                                                                                        "#fbf6ec" if k % 2 else "#5ec8c0"),
                          rot=(0.32, 0, 0), coll=C))
    f = kit.font("Bungee-Regular.ttf")
    pac = kit.font("Pacifico-Regular.ttf")
    for side in (-1, 1):
        rz = 0 if side < 0 else math.pi
        if side > 0:
            ps.append(geo.text(f"{name}_brand{side}", "Frosty Flamingo", size=0.32, loc=(-0.55, side * (W / 2 + 0.04), 2.85),
                               rot=(math.pi / 2, 0, rz), mat=mats.flat("BrandInk", "#e2427a"), font=pac, extrude=0.01, coll=C))
        else:                                                # window side: two lines left of the awning, inside the medium
            for li, (word, zz) in enumerate((("Frosty", 2.84), ("Flamingo", 2.53))):
                ps.append(geo.text(f"{name}_brand{side}{li}", word, size=0.3, loc=(-1.55, side * (W / 2 + 0.04), zz),
                                   rot=(math.pi / 2, 0, rz), mat=mats.flat("BrandInk", "#e2427a"), font=pac, extrude=0.01, coll=C))
        ps.append(geo.text(f"{name}_tag{side}", "SOFT SERVE * SHAKES * SUNDAES", size=0.1, loc=(-0.55, side * (W / 2 + 0.03), 0.95),
                           rot=(math.pi / 2, 0, rz), mat=mats.flat("TagInk", "#1f4a44"), font=f, coll=C))
    # menu panels with pictures beside the window
    pics = [("#ff6f91", "#fbf6ee"), ("#7fd3ff", "#fbf6ee"), ("#ffd05a", "#fbf6ee"), ("#c8f07a", "#fbf6ee")]
    for k, (col, bg) in enumerate(pics):
        px = -1.55 + (k % 2) * 0.42
        pz = 2.08 - (k // 2) * 0.52
        ps.append(geo.box(f"{name}_menu{k}", (0.38, 0.03, 0.48), (px, wy - 0.01, pz), mats.flat("MenuBg", bg), coll=C))
        ps.append(geo.box(f"{name}_pop{k}", (0.12, 0.035, 0.22), (px, wy - 0.02, pz + 0.05), mats.flat(f"Pop{col}", col, rough=0.4),
                          bevel=0.04, coll=C))
        ps.append(geo.box(f"{name}_stick{k}", (0.025, 0.035, 0.1), (px, wy - 0.02, pz - 0.12), mats.flat("Stick", "#e9d6a8"), coll=C))
        ps.append(geo.text(f"{name}_price{k}", ("$2", "$3", "$2", "$4")[k], size=0.07, loc=(px, wy - 0.04, pz - 0.19),
                           mat=mats.flat("PriceInk", "#e2424f"), font=f, coll=C))
    ps.append(geo.box(f"{name}_menuR", (0.6, 0.03, 0.9), (1.38, wy - 0.01, 2.0), mats.flat(f"MenuR{night}", "#fff6e0", emission="#fff0d0" if night else None,
                                                                                         estr=0.4 if night else 0), coll=C))
    for k, word in enumerate(("CONES", "BARS", "SHAKES", "SUNDAES")):
        ps.append(geo.text(f"{name}_mw{k}", word, size=0.075, loc=(1.38, wy - 0.035, 2.32 - k * 0.2), mat=mats.flat("MenuInk", "#2f5d55"),
                           font=f, coll=C))
    # the giant cone on the roof, a speaker horn, a rear "KIDS" sign
    cz = 3.3
    ps.append(geo.cyl(f"{name}_bigcone", 0.42, 1.0, (-0.6, 0, cz + 1.05), mats.painted("WaffleBig", "#d9a25a", var=0.12, scale=8,
                                                                                         detail_scale=60, bump=0.5),
                      r2=0.04, rot=(math.pi, 0, 0), segs=24, coll=C))
    sc_m = [_toon("BigScoopPink", "#ffb3cf"), _toon("BigScoopMint", "#b9f0d8"), _toon("BigScoopVan", "#fff2c8")]
    for k, (dx, dz, r) in enumerate(((-0.6, 1.25, 0.45), (-0.72, 1.62, 0.36), (-0.5, 1.9, 0.28))):
        sp = geo.sphere(f"{name}_bigscoop{k}", r, loc=(dx, 0, cz + dz), mat=sc_m[k], segs=24, rings=14, coll=C)
        geo.add_outline(sp, 0.012, mats.outline_mat())
        ps.append(sp)
    ch = geo.sphere(f"{name}_cherry", 0.1, loc=(-0.48, 0, cz + 2.25), mat=_toon("Cherry", "#e2424f", gloss=0.8), segs=16, rings=10, coll=C)
    geo.add_outline(ch, 0.008, mats.outline_mat())
    ps.append(ch)
    ps.append(geo.tube(f"{name}_cstem", [(-0.48, 0, cz + 2.32), (-0.45, 0.02, cz + 2.45), (-0.38, 0.03, cz + 2.52)], 0.012,
                       mats.flat("Stem", "#4f8a3a"), C))
    for s in (-1, 1):
        ps.append(geo.cyl(f"{name}_horn{s}", 0.08, 0.35, (1.2, s * 0.6, cz + 0.1), chrome, r2=0.16, rot=(0, math.pi / 2, 0), segs=14,
                          coll=C))
    ps.append(geo.box(f"{name}_rear", (0.03, 1.5, 0.45), (-2.74, 0, 2.2), mats.flat("RearSign", "#ffd05a"), coll=C))
    ps.append(geo.text(f"{name}_reart", "WATCH FOR KIDS", size=0.14, loc=(-2.76, 0, 2.2), rot=(math.pi / 2, 0, -math.pi / 2),
                       mat=mats.flat("RearInk", "#2a2530"), font=f, coll=C))
    if on:
        ps.append(geo.box(f"{name}_runlights", (4.2, W + 0.06, 0.04), (-0.55, 0, 3.17), mats.flat("RunLights", "#ffffff",
                                                                                                emission="#ffd6ea", estr=2.5), coll=C))
    for p_ in ps:
        p_.parent = root
    root.rotation_euler = (0, 0, yaw)
    if night:
        lt = setkit.point_light(f"{name}_winglow", (0, 0, 0), energy=18, color=(1.0, 0.9, 0.78), coll=C)
        lt.parent = root
        lt.location = (0.2, -W / 2 - 0.9, 2.1)
        lt2 = setkit.point_light(f"{name}_coneglow", (0, 0, 0), energy=12, color=(1.0, 0.75, 0.85), coll=C)
        lt2.parent = root
        lt2.location = (-0.6, 0, cz + 2.8)
    return root


# ------------------------------------------------------------------ street pieces
def house(name, loc, yaw, C, time, wall="#f7d6c4", trim="#fbf6ec", door="#5ec8c0", roof="#c96f5a", seed=1, L=8.6, D=7.0):
    """A small ranch house (front facing local -Y, centred on local x): stucco walls, a tiled gable roof, a front door
    with a porch, shuttered windows, a garage door at the +X end, a porch light, a number."""
    rnd = random.Random(seed)
    root = geo.empty(name, loc, C)
    wm = mats.pbr(f"HouseStucco_{wall}", "white_stucco_02", tint=wall, tint_amt=0.85, scale=3.0, bump=0.6)
    tm = mats.painted(f"HouseTrim_{trim}", trim, var=0.03)
    dm = mats.painted(f"HouseDoor_{door}", door, var=0.05)
    rm = mats.pbr(f"HouseRoof_{roof}", "clay_roof_tiles", tint=roof, tint_amt=0.55, scale=2.0)
    night = time == "night"
    on = time in ("night", "golden")
    glass = mats.flat(f"HouseGlass{night}", "#2b4b66", rough=0.08, spec=0.7, emission="#ffd8a0" if night else None,
                      estr=1.6 if night else 0.0)
    H = 2.9
    ps = [geo.box(f"{name}_walls", (L, D, H), (0, D / 2, H / 2 + 0.1), wm, coll=C),
          geo.box(f"{name}_base", (L + 0.06, D + 0.06, 0.3), (0, D / 2, 0.15), mats.painted("HouseBase", "#d9cbb8", var=0.05), coll=C)]
    pitch = 0.42
    rise = math.tan(pitch) * D / 2
    sl = (D / 2 + 0.5) / math.cos(pitch)
    for s in (-1, 1):
        ps.append(geo.box(f"{name}_roof{s}", (L + 0.7, sl, 0.14), (0, D / 2 + s * (D / 4 + 0.12), H + 0.1 + rise / 2 - 0.05), rm,
                          rot=(s * pitch, 0, 0), coll=C))
        bm = bmesh.new()
        v = [bm.verts.new((s * L / 2, 0, H + 0.1)), bm.verts.new((s * L / 2, D, H + 0.1)), bm.verts.new((s * L / 2, D / 2, H + 0.1 + rise))]
        bm.faces.new(v)
        g = geo.obj_from_bm(f"{name}_gable{s}", bm, wm, coll=C)
        g.data.materials[0].use_backface_culling = False
        ps.append(g)
    ps.append(geo.box(f"{name}_fascia", (L + 0.7, 0.08, 0.2), (0, -0.48, H + 0.05), tm, coll=C))
    # door + porch
    dx = -0.6
    ps.append(geo.box(f"{name}_door", (0.95, 0.08, 2.05), (dx, -0.03, 1.27), dm, coll=C))
    ps.append(geo.box(f"{name}_doorfr", (1.15, 0.06, 2.2), (dx, -0.01, 1.3), tm, coll=C))
    ps.append(geo.sphere(f"{name}_knob", 0.035, loc=(dx + 0.33, -0.09, 1.25), mat=mats.flat("Brass", "#d2a44a", rough=0.25, metal=1.0),
                         segs=10, rings=6, coll=C))
    ps.append(geo.box(f"{name}_porch", (2.4, 1.5, 0.27), (dx, -0.75, 0.14), mats.painted("Porch", "#e9dfcf", var=0.05), coll=C))
    ps.append(geo.box(f"{name}_step", (1.2, 0.4, 0.13), (dx, -1.7, 0.07), mats.painted("Porch", "#e9dfcf", var=0.05), coll=C))
    for s in (-1, 1):
        ps.append(geo.box(f"{name}_ppost{s}", (0.14, 0.14, 2.6), (dx + s * 1.1, -1.4, 1.57), tm, coll=C))
    ps.append(geo.box(f"{name}_proof", (2.6, 1.6, 0.1), (dx, -0.75, 2.88), tm, rot=(-0.12, 0, 0), coll=C))
    ps.append(geo.box(f"{name}_mat", (0.8, 0.5, 0.01), (dx, -0.55, 0.285), mats.flat("DoorMat", "#c49a63", rough=0.95), coll=C))
    ps.append(geo.text(f"{name}_num", str(100 + seed * 12), size=0.18, loc=(dx + 0.8, -0.06, 2.2), mat=mats.flat("NumInk", "#2a2530"),
                       font=kit.font("Bungee-Regular.ttf"), coll=C))
    ps.append(geo.sphere(f"{name}_plamp", 0.07, loc=(dx - 0.75, -0.1, 2.25), mat=mats.flat(f"PorchLamp{on}", "#fff1d0",
                                                                                          emission="#ffd59a" if on else None,
                                                                                          estr=6.0 if on else 0), segs=10, rings=6, coll=C))
    # windows with shutters, window boxes with flowers
    shut = mats.painted(f"Shutter_{door}", door, var=0.05)
    for k, wx in enumerate((-2.9, 1.0)):
        ps.append(geo.box(f"{name}_win{k}", (1.3, 0.06, 1.1), (wx, -0.02, 1.65), glass, coll=C))
        ps.append(geo.box(f"{name}_winfr{k}", (1.45, 0.05, 1.25), (wx, 0.0, 1.65), tm, coll=C))
        ps.append(geo.box(f"{name}_mull{k}", (0.05, 0.08, 1.1), (wx, -0.04, 1.65), tm, coll=C))
        for s in (-1, 1):
            ps.append(geo.box(f"{name}_sh{k}{s}", (0.4, 0.06, 1.2), (wx + s * 0.95, -0.04, 1.65), shut, coll=C))
        ps.append(geo.box(f"{name}_wbox{k}", (1.3, 0.25, 0.2), (wx, -0.15, 0.98), tm, coll=C))
        for j in range(6):
            ps.append(geo.sphere(f"{name}_fl{k}{j}", 0.07, loc=(wx - 0.5 + j * 0.2, -0.15, 1.12),
                                 mat=mats.flat(f"Bloom{j % 3}", ("#ff5f8f", "#ffd05a", "#ffffff")[j % 3], rough=0.5), segs=8, rings=6,
                                 coll=C))
    # garage door at the +X end
    gx = L / 2 - 1.5
    ps.append(geo.box(f"{name}_garage", (2.5, 0.08, 2.1), (gx, -0.03, 1.15), mats.pbr("GarageDoorPBR", "painted_metal_shutter",
                                                                                     tint=trim, tint_amt=0.6, scale=1.5), coll=C))
    ps.append(geo.box(f"{name}_garfr", (2.7, 0.06, 2.25), (gx, -0.01, 1.2), tm, coll=C))
    for p_ in ps:
        p_.parent = root
    root.rotation_euler = (0, 0, yaw)
    if night:
        lt = setkit.point_light(f"{name}_porchglow", (0, 0, 0), energy=90, color=(1.0, 0.82, 0.55), coll=C)
        lt.parent = root
        lt.location = (dx - 0.75, -0.6, 2.3)
    return root


def mailbox(name, loc, yaw, C, color="#3d6fa8", word=None):
    root = geo.empty(name, loc, C)
    post = mats.painted("MailPost", "#fbf6ec", var=0.03)
    m = mats.flat(f"Mailbox_{color}", color, rough=0.4, metal=0.3)
    ps = [geo.box(f"{name}_post", (0.1, 0.1, 1.05), (0, 0, 0.52), post, coll=C),
          geo.box(f"{name}_arm", (0.3, 0.55, 0.05), (0, 0, 1.06), post, coll=C),
          geo.box(f"{name}_box", (0.24, 0.48, 0.18), (0, 0, 1.18), m, coll=C),
          geo.cyl(f"{name}_top", 0.12, 0.48, (0, 0, 1.27), m, rot=(math.pi / 2, 0, 0), origin="center", segs=16, coll=C),
          geo.box(f"{name}_flag", (0.02, 0.06, 0.26), (0.13, 0.06, 1.3), mats.flat("MailFlag", "#e2424f"), coll=C),
          geo.box(f"{name}_flagt", (0.02, 0.12, 0.07), (0.13, 0.12, 1.4), mats.flat("MailFlag", "#e2424f"), coll=C)]
    for p_ in ps:
        p_.parent = root
    root.rotation_euler = (0, 0, yaw)
    return root


def kid_bike(name, loc, yaw, C, color="#ff6f91", lying=False):
    """A small kid's bike with training wheels, streamers and a basket. Along local X, wheels on the ground."""
    root = geo.empty(name, loc, C)
    fm = mats.flat(f"KidBike_{color}", color, rough=0.4, coat=0.3)
    tyre = mats.flat("BikeTyre", "#2a2530", rough=0.8)
    chrome = mats.flat("Chrome", "#c9ced6", rough=0.32, metal=1.0)
    R = 0.24
    ps = []
    for k, wx in enumerate((-0.42, 0.42)):
        ps.append(geo.tube(f"{name}_w{k}", [(wx + R * math.cos(a), 0, R + R * math.sin(a)) for a in [i / 18 * 2 * math.pi for i in range(18)]],
                           0.035, tyre, C, cyclic=True))
        ps.append(geo.cyl(f"{name}_hub{k}", 0.05, 0.08, (wx, 0, R), chrome, rot=(math.pi / 2, 0, 0), origin="center", segs=10, coll=C))
    ps.append(geo.tube(f"{name}_f0", [(-0.42, 0, R), (-0.08, 0, 0.55), (0.32, 0, 0.6)], 0.025, fm, C))
    ps.append(geo.tube(f"{name}_f1", [(-0.42, 0, R), (0.0, 0, R + 0.03), (0.32, 0, 0.6)], 0.025, fm, C))
    ps.append(geo.tube(f"{name}_fork", [(0.42, 0, R), (0.36, 0, 0.55), (0.33, 0, 0.75)], 0.022, fm, C))
    ps.append(geo.tube(f"{name}_bar", [(0.3, -0.25, 0.8), (0.33, 0, 0.75), (0.3, 0.25, 0.8)], 0.018, chrome, C))
    for s in (-1, 1):
        ps.append(geo.cyl(f"{name}_grip{s}", 0.025, 0.1, (0.3, s * 0.27, 0.8), mats.flat("Grip", "#fbf6ee"), rot=(math.pi / 2, 0, 0),
                          origin="center", segs=8, coll=C))
        for j in range(3):
            ps.append(geo.box(f"{name}_str{s}{j}", (0.01, 0.015, 0.2), (0.3, s * (0.31 + 0.01 * j), 0.7), mats.flat(f"Streamer{j}",
                                                                                                         ("#ff6f91", "#ffd05a", "#7fd3ff")[j]),
                              rot=(s * 0.2 * j, 0, 0), coll=C))
        ps.append(geo.tube(f"{name}_tw{s}", [(-0.55 + 0.1 * math.cos(a), s * 0.22, 0.1 + 0.1 * math.sin(a)) for a in
                                             [i / 12 * 2 * math.pi for i in range(12)]], 0.015, tyre, C, cyclic=True))
        ps.append(geo.tube(f"{name}_twa{s}", [(-0.42, 0, R), (-0.55, s * 0.22, 0.1)], 0.012, chrome, C))
    ps.append(geo.box(f"{name}_seat", (0.22, 0.12, 0.05), (-0.08, 0, 0.62), mats.flat("BikeSeat", "#fbf6ee"), bevel=0.02, coll=C))
    ps.append(geo.box(f"{name}_basket", (0.2, 0.26, 0.16), (0.48, 0, 0.72), mats.flat("Basket", "#fbf6ee", rough=0.7), coll=C))
    for p_ in ps:
        p_.parent = root
    root.rotation_euler = (math.pi / 2 - 0.08 if lying else 0, 0, yaw)
    return root


def sprinkler(name, loc, C, time):
    """An oscillating lawn sprinkler: a yellow base, a bar, a fan of water arcs (droplet streaks), a wet patch, a hose."""
    x, y, z = loc
    geo.box(f"{name}_base", (0.5, 0.12, 0.06), (x, y, z + 0.03), mats.flat("SprinklerBase", "#ffd05a", rough=0.4), bevel=0.02, coll=C)
    geo.cyl(f"{name}_bar", 0.025, 0.42, (x - 0.21, y, z + 0.1), mats.flat("SprinklerBar", "#c9ccd3", metal=0.8), rot=(0, math.pi / 2, 0),
            segs=8, coll=C)
    water = mats.flat("SprayWater", "#d8f6ff", rough=0.05, emission="#e8fbff", estr=0.3, alpha=0.45)
    for k in range(11):
        xx = x - 0.2 + k * 0.04
        tilt = -0.55 + 0.11 * k
        pts = []
        for i in range(9):
            t = i / 8
            pts.append((xx + 0.2 * tilt * t * 4, y + 1.6 * t * math.sin(0.35) * 0.3, z + 0.1 + 2.6 * t - 2.4 * t * t))
        pts = [(px + 0.9 * tilt * (i / 8) * 1.5, y + 0.15 * (i / 8), pz) for i, (px, py, pz) in enumerate(pts)]
        geo.tube(f"{name}_arc{k}", pts, 0.008, water, C)
        for j in range(5):
            t = 0.2 + j * 0.17
            px = xx + 0.2 * tilt * t * 4 + 0.9 * tilt * t * 1.5
            geo.sphere(f"{name}_drop{k}{j}", 0.018, loc=(px, y + 0.15 * t + 0.05, z + 0.1 + 2.6 * t - 2.4 * t * t - 0.05), mat=water,
                       segs=6, rings=4, coll=C)
    geo.cyl(f"{name}_wet", 1.4, 0.004, (x, y, z + 0.002), mats.flat("WetGrass", "#2f5a2a", rough=0.15, alpha=0.5), segs=24, coll=C)
    geo.tube(f"{name}_hose", [(x + 0.25, y, z + 0.03), (x + 0.9, y - 0.6, z + 0.02), (x + 1.6, y - 0.4, z + 0.02), (x + 2.4, y + 0.6, z + 0.02)],
             0.022, mats.flat("GardenHose", "#4fb34a", rough=0.5), C)


def palm_bed(name, loc, C, seed, h=6.8):
    kit.palm(name, loc, h=h, seed=seed, coll=C)
    geo.cyl(f"{name}_ring", 0.7, 0.06, loc, mats.painted("Mulch", "#8a5a3c", var=0.2, bump=0.4, rough=0.95), segs=20, coll=C)


def build(sc, time="day"):
    C = geo.collection("Set")
    rnd = random.Random(53)
    night = time == "night"
    on = time in ("night", "golden")
    # the road along +Y, sidewalks, lawns
    asph = mats.pbr("RoadPBR", "road_damaged_clean", tint="#8c8a90", tint_amt=0.25, scale=5.0)
    geo.box("Road", (8.0, 140, 0.1), (0, 25, -0.05), asph, coll=C)
    yel = mats.flat("RoadYellow", "#f2c230", rough=0.7)
    for k in range(-6, 30):
        geo.box(f"RoadDash{k}", (0.12, 2.0, 0.012), (0, k * 4.0, 0.006), yel, coll=C)
    for k in range(9):                                      # patched asphalt
        geo.box(f"Patch{k}", (rnd.uniform(0.6, 1.6), rnd.uniform(0.6, 2.0), 0.006), (rnd.uniform(-3.5, 3.5), rnd.uniform(-8, 40), 0.003),
                mats.flat("Patch", "#5f5e66", rough=0.95, alpha=0.6), coll=C)
    walk = mats.pbr("WalkPBR_ice", "concrete_pavement", tint="#e3d6c4", tint_amt=0.45, scale=2.4)
    curb = mats.painted("Curb", "#e8e2d6", var=0.05)
    joint = mats.flat("Joint", "#a59d90", rough=0.9)
    lawn = mats.painted("LawnBase", "#5f9a3e", var=0.2, scale=1.0, detail_scale=30, bump=0.3, rough=0.9, base2="#86b84e")
    for s in (-1, 1):
        geo.box(f"Walk{s}", (1.8, 140, SZ), (s * 4.9, 25, SZ / 2), walk, coll=C)
        geo.box(f"Curb{s}", (0.18, 140, SZ + 0.02), (s * 4.09, 25, (SZ + 0.02) / 2), curb, coll=C)
        for k in range(-30, 90):
            geo.box(f"WJ{s}_{k}", (1.8, 0.025, 0.004), (s * 4.9, k * 1.5, SZ + 0.002), joint, coll=C)
        geo.box(f"Lawn{s}", (12, 140, 0.12), (s * 11.8, 25, 0.06), lawn, coll=C)
    kit.grass_patch("GrassR", 5.85, 10.6, -9.0, 14.0, z=0.12, n=4500, h=0.12, seed=3, coll=C, tufts=False)
    kit.grass_patch("GrassL", -10.6, -5.85, -4.0, 16.0, z=0.12, n=3200, h=0.12, seed=4, coll=C, tufts=False)
    # houses on both sides
    walls = [("#f7d6c4", "#5ec8c0", "#c96f5a"), ("#cfe8e0", "#ff8fa3", "#b9736a"), ("#f6e7b8", "#3d6fa8", "#c9785a"),
             ("#e9d4ec", "#2fa89a", "#a8665a"), ("#fbefe0", "#ff9b6a", "#c96f5a"), ("#d6ecf6", "#e2427a", "#b06a5a")]
    for k, yc in enumerate((-3.0, 8.0, 19.0, 30.0, 41.0)):
        w, d, r = walls[k % 6]
        house(f"HouseR{k}", (11.0, yc, 0.12), -math.pi / 2, C, time, wall=w, door=d, roof=r, seed=k + 1)
        geo.box(f"DriveR{k}", (6.9, 2.8, 0.02), (7.55, yc - 2.8, 0.13), mats.painted("DrivePaint", "#ddd6ca", var=0.06, bump=0.1), coll=C)
        geo.box(f"PathR{k}", (5.0, 1.0, 0.02), (8.5, yc + 0.6, 0.13), mats.painted("PathPavers", "#d9c4a8", var=0.1), coll=C)
        mailbox(f"MailR{k}", (6.1, yc - 1.0, 0.12), 0.0, C, color=("#3d6fa8", "#ff6f91", "#2f5d55", "#ffd05a", "#7fd3ff")[k])
        kit.hedge(f"HedgeR{k}", (10.3, yc + 3.0, 0.12), (1.8, 0.8, 0.9), coll=C, seed=k)
        palm_bed(f"PalmR{k}", (7.6, yc + 3.4, 0.12), C, seed=60 + k, h=6.5 + (k % 3) * 0.8)
    for k, yc in enumerate((2.0, 13.0, 24.0, 35.0)):
        w, d, r = walls[(k + 3) % 6]
        house(f"HouseL{k}", (-11.0, yc, 0.12), math.pi / 2, C, time, wall=w, door=d, roof=r, seed=k + 7)
        geo.box(f"DriveL{k}", (6.9, 2.8, 0.02), (-7.55, yc + 2.8, 0.13), mats.painted("DrivePaint", "#ddd6ca", var=0.06, bump=0.1), coll=C)
        mailbox(f"MailL{k}", (-6.1, yc + 1.0, 0.12), math.pi, C, color=("#ff8fa3", "#3d6fa8", "#5ec8c0", "#ffd05a")[k])
        palm_bed(f"PalmL{k}", (-7.4, yc - 3.2, 0.12), C, seed=70 + k, h=6.8 + (k % 2) * 0.9)
        kit.hedge(f"HedgeL{k}", (-10.3, yc - 3.4, 0.12), (1.8, 0.8, 0.9), coll=C, seed=k + 5)
    palm_bed("CurbPalmL", (-5.2, 6.5, SZ), C, seed=91, h=7.6)
    palm_bed("CurbPalmL2", (-5.2, 20.0, SZ), C, seed=92, h=8.2)
    # picket fences along the right lawns
    picket = mats.painted("Picket", "#fbf8f0", var=0.03)
    for k, (y0, y1) in enumerate(((-12.0, -7.5), (11.0, 15.0))):
        n = int((y1 - y0) / 0.18)
        for i in range(n):
            geo.box(f"Picket{k}_{i}", (0.03, 0.09, 0.8), (5.95, y0 + i * 0.18, 0.52), picket, coll=C)
        for zz in (0.35, 0.7):
            geo.box(f"PicketRail{k}{zz}", (0.03, y1 - y0, 0.06), (5.98, (y0 + y1) / 2, zz), picket, coll=C)
    # cars in a couple of driveways, one parked across the street
    kit.car("DriveCar", (8.2, 16.2, 0.13), math.pi, "#c8b6f0", "wagon", C, plate="SUN 112")
    kit.car("StreetCarL", (-2.6, 18.0, 0.0), -math.pi / 2, "#7fd3c7", "sedan", C, plate="PLM 404")
    kit.car("DriveCarL", (-8.0, 15.8, 0.13), 0.0, "#ffd05a", "convertible", C, plate="SUN 290")
    # the truck
    icecream_truck("Truck", (TRUCK[0], TRUCK[1], 0.0), math.pi / 2, C, time)
    # kids' stuff: bikes, a wagon, a ball, chalk on the sidewalk, a sprinkler on the lawn
    kid_bike("BikeA", (5.3, 8.6, SZ), math.pi / 2 + 0.2, C, color="#ff6f91")
    kid_bike("BikeB", (7.6, 2.6, 0.13), 0.9, C, color="#7fd3ff", lying=True)
    kid_bike("BikeC", (5.6, -3.5, SZ), -0.4, C, color="#c8f07a")
    wag = mats.flat("Wagon", "#e2424f", rough=0.4)
    geo.box("Wagon", (0.9, 0.5, 0.25), (6.9, -0.6, 0.35), wag, bevel=0.03, coll=C)
    for sx in (-1, 1):
        for sy in (-1, 1):
            geo.cyl(f"WagonW{sx}{sy}", 0.1, 0.05, (6.9 + sx * 0.32, -0.6 + sy * 0.27, 0.22), mats.flat("Tyre", "#2a2530"),
                    rot=(math.pi / 2, 0, 0), origin="center", segs=12, coll=C)
    geo.tube("WagonHandle", [(7.35, -0.6, 0.3), (7.8, -0.5, 0.15)], 0.015, mats.flat("Rail", "#2a2530"), C)
    geo.sphere("Ball", 0.16, loc=(8.6, 3.6, 0.28), mat=_toon("Ball", "#ff6f91"), segs=16, rings=10, coll=C)
    chalk = [("#ff8fa3", 0), ("#7fd3ff", 1), ("#ffd05a", 2), ("#c8f07a", 3), ("#ff8fa3", 4), ("#b9a5f0", 5)]
    for col, k in chalk:                                    # hopscotch squares
        geo.box(f"Hop{k}", (0.5, 0.5, 0.003), (4.9 + (0.28 if k in (2, 3) and k % 2 else (-0.28 if k in (2, 3) else 0)),
                                               3.6 - k * 0.55 if k < 2 else 3.6 - (2 if k < 4 else k - 1) * 0.55, SZ + 0.003),
                mats.flat(f"Chalk{col}", col, rough=0.95, alpha=0.75), coll=C)
    geo.text("ChalkWord", "HI!", size=0.35, loc=(4.7, 4.5, SZ + 0.004), rot=(0, 0, 0.3), mat=mats.flat("ChalkInk", "#ff6f91", alpha=0.8),
             font=kit.font("Bungee-Regular.ttf"), coll=C)
    # by the queue: a dropped cone, a kid's scooter, an A-board with today's flavour, a napkin bin on a post
    geo.cyl("DropCone", 0.05, 0.16, (4.35, 6.5, SZ + 0.05), mats.flat("Waffle", "#d9a25a"), r2=0.0, rot=(math.pi / 2, 0, 0.6), origin="center",
            segs=10, coll=C)
    geo.sphere("DropScoop", 0.07, loc=(4.32, 6.62, SZ + 0.04), mat=_toon("Scoop0", "#ffb3cf"), scale=(1.3, 1.3, 0.5), segs=12, rings=8, coll=C)
    geo.box("ScooterDeck", (0.14, 0.62, 0.05), (5.55, 7.6, SZ + 0.08), mats.flat("Scooter", "#7fd3ff", rough=0.4), bevel=0.02, coll=C)
    geo.cyl("ScooterStem", 0.02, 0.75, (5.55, 7.88, SZ + 0.1), mats.flat("Chrome", "#c9ced6", rough=0.32, metal=1.0), segs=8, coll=C)
    geo.box("ScooterBar", (0.4, 0.03, 0.03), (5.55, 7.88, SZ + 0.85), mats.flat("Grip", "#fbf6ee"), coll=C)
    for k, yy in enumerate((7.35, 7.85)):
        geo.cyl(f"ScooterW{k}", 0.06, 0.04, (5.55, yy, SZ + 0.06), mats.flat("Tyre", "#2a2530"), rot=(0, math.pi / 2, 0), origin="center",
                segs=12, coll=C)
    for s_ in (-1, 1):
        geo.box(f"ABoard{s_}", (0.62, 0.04, 0.85), (4.55, 9.2 + s_ * 0.16, SZ + 0.42), mats.painted("ABoard", "#2a2530", var=0.03),
                rot=(s_ * 0.18, 0, 0), coll=C)
    kit.sign_board("ABoardT", (4.55, 9.02, SZ + 0.25), ["TODAY", "MANGO", "SWIRL"], w=0.5, h=0.6, bg="#2a2530", fg="#ffd05a", coll=C,
                   posts=False, sizes=[0.09, 0.12, 0.12])
    geo.cyl("NapkinPost", 0.03, 0.9, (4.3, 8.1, SZ), mats.flat("PoleGreen", "#2f5d55", metal=0.4), segs=8, coll=C)
    geo.box("NapkinBin", (0.3, 0.25, 0.35), (4.3, 8.1, SZ + 1.05), mats.flat("NapkinBin", "#ff8fa3", rough=0.4), bevel=0.03, coll=C)
    sprinkler("Sprinkler", (8.6, 0.0, 0.12), C, time)
    geo.cyl("HoseReel", 0.25, 0.1, (10.2, -1.6, 0.4), mats.flat("HoseReel", "#4fb34a"), rot=(0, math.pi / 2, 0), origin="center",
            segs=16, coll=C)
    # kerbside: bins, a hydrant, a "slow" sign, street lamps
    for k, (x, y, col) in enumerate(((5.4, -6.5, "#3d6fa8"), (5.4, -6.0, "#5ec8c0"), (-5.4, 9.0, "#3d6fa8"))):
        kit.trash_can(f"Bin{k}", (x, y, SZ), coll=C, color=col)
    kit.hydrant("Hydrant", (5.4, 11.5, SZ), coll=C)
    kit.sign_board("SlowSign", (5.5, -9.0, SZ), ["SLOW", "KIDS & DOGS"], w=0.8, h=0.6, bg="#ffd05a", fg="#2a2530", coll=C,
                   posts=True, sizes=[0.2, 0.1], post_h=1.8, yaw=0.0)
    for k, (x, y) in enumerate(((5.5, 15.0), (-5.5, -2.0), (-5.5, 28.0), (5.5, 36.0))):
        kit.lamp_post(f"Lamp{k}", (x, y, SZ), h=5.0, coll=C, arm=1.0, yaw=math.pi if x > 0 else 0.0)
        setkit.lamp_glow((x + (-1.0 if x > 0 else 1.0), y, 4.9), time, f"LampL{k}", energy=120, coll=C)
    for k, (a, b) in enumerate((((12.5, -14.0, 7.5), (12.5, 40.0, 7.5)),)):
        kit.wire(f"Wire{k}", a, b, sag=0.6, coll=C)
    for k, y in enumerate((-14.0, 13.0, 40.0)):
        kit.utility_pole(f"Pole{k}", (12.5, y, 0.12), h=8.0, coll=C)
    kit.skyline("IceFar", -60, 60, 95, coll=C, seed=57, hmin=6, hmax=18)
    for k in range(6):
        kit.palm(f"FarPalm{k}", (rnd.choice((-1, 1)) * rnd.uniform(6.5, 9.0), 46 + k * 6, 0.12), h=rnd.uniform(7, 9), seed=80 + k, coll=C)
    for k, (x, y, z) in enumerate(((1.0, 16.0, 8.0), (-3.0, 22.0, 10.0))):
        if time != "night":
            kit.gull(f"IceGull{k}", (x, y, z), span=0.8, flap=0.25, yaw=0.6 * k, coll=C)
    if night:
        setkit.point_light("MainFill", (5.9, 4.6, 2.4), energy=10, color=(1.0, 0.9, 0.8), coll=C)
    for ob in C.objects:
        if ob.type == "LIGHT" and ob.name not in ("Truck_winglow", "LampL0", "LampL1"):
            ob.data.use_shadow = False
    return {}
