# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Mr Miro
"""The marina: a main dock along the shore (y in [0, 2.5]) with three finger piers into the water (+Y), pastel boats
moored bow-in in the slips (their bows, cabins and windscreens face the cameras), two sailboats with tall masts, pilings
with dozing pelicans, a bait shack and a fuel pump with our own signs, the promenade (y < 0) with palms and lamps, the far
shore skyline across the water (lit windows at night). The cameras look north-west over the slips (the night sky's moon
glow sits to the north-east, out of every frame). Made-up words only."""
import math
import random

import bmesh

import geo
import kit
import mats
import props
import setkit

SUN = {"day": (-0.55, -0.7, 0.5), "golden": (-0.8, -0.45, 0.18)}
SPOTS = {
    "dock_main": dict(loc=(0.0, 1.25, 0.41), yaw=0.35, kind="stand"),
    "dock_left": dict(loc=(-1.4, 1.1, 0.41), yaw=0.45, kind="stand"),
    "dock_right": dict(loc=(1.4, 1.1, 0.41), yaw=-0.1, kind="stand"),
    "pier_end": dict(loc=(4.0, 8.2, 0.41), yaw=math.pi, kind="stand"),
    "fuel_pump": dict(loc=(2.9, 1.5, 0.41), yaw=0.4, kind="stand"),
    "bait_counter": dict(loc=(6.0, -1.3, 0.15), yaw=0.0, kind="stand"),
    "crate_sit": dict(loc=(-2.6, 1.9, 0.82), yaw=0.2, kind="sit"),
    "boat_deck": dict(loc=(-3.0, 8.3, 1.0), yaw=0.3, kind="stand"),
    "walk_in": dict(loc=(-11.0, 1.2, 0.41), yaw=-math.pi / 2, kind="walk_in", to=(0.0, 1.2, 0.41)),
    "walk_out": dict(loc=(0.0, 1.2, 0.41), yaw=-math.pi / 2, kind="walk_out", to=(11.0, 1.2, 0.41)),
}
CAMS = {
    "wide": ((4.2, -0.4, 3.4), (-2.6, 6.0, -1.0), 22),      # from above the dock's east end: gear, slips, boats, water, skyline
    "medium": ((1.5, -0.95, 1.5), (0.0, 1.25, 1.05), 40),      # knees-up: the bow-in yacht beside the figure, not behind the head
    "close": ((0.95, -0.05, 1.62), (0.0, 1.25, 1.32), 50),     # chest-up, face above the caption band
}


def _glow(name, col, estr):
    return mats.flat(f"{name}_{col}_{estr}", col, rough=0.4, emission=col, estr=estr)


def _rot(cx, cy, yaw, lx, ly):
    c, s = math.cos(yaw), math.sin(yaw)
    return cx + lx * c - ly * s, cy + lx * s + ly * c


def _boat(name, loc, yaw, L, W, hull, stripe, time, C, cabin=True, outboard=False, sail=False, name_word=None):
    """setkit.boat (bow toward +X before yaw) plus our extras: a sailboat rig, a hull name, cabin lights at night."""
    setkit.boat(name, loc, yaw=yaw, L=L, W=W, hull=hull, stripe=stripe, cabin=cabin, outboard=outboard, mast=False, coll=C)
    x, y, z = loc
    rail = mats.flat("Rail", "#d6dbe0", rough=0.25, metal=1.0)
    if sail:                                 # a tall mast, a boom with a furled sail, two stays and a pennant
        mx, my = _rot(x, y, yaw, L * 0.2, 0.0)
        geo.cyl(f"{name}_mast", 0.05, 9.0, (mx, my, 0.7), mats.flat("Mast", "#e9e6df", rough=0.3, metal=0.5), segs=12, coll=C)
        bx, by = _rot(x, y, yaw, -L * 0.38, 0.0)
        geo.tube(f"{name}_boom", [(mx, my, 1.9), (bx, by, 2.0)], 0.04, mats.flat("Mast", "#e9e6df", rough=0.3, metal=0.5), C)
        geo.tube(f"{name}_furl", [(mx, my, 2.05), ((mx + bx) / 2, (my + by) / 2, 2.12), (bx, by, 2.12)], 0.11,
                 mats.flat(f"SailCover_{stripe}", stripe, rough=0.7), C)
        fx, fy = _rot(x, y, yaw, L * 0.28 + W * 0.72, 0.0)
        sx, sy = _rot(x, y, yaw, -L * 0.48, 0.0)
        for a, b in (((fx, fy, 0.75), (mx, my, 9.5)), ((sx, sy, 1.0), (mx, my, 9.5))):
            geo.tube(f"{name}_stay{a[0]:.1f}", [a, b], 0.008, mats.flat("Stay", "#c9ccd3", metal=0.8), C)
        geo.box(f"{name}_pen", (0.03, 0.55, 0.22), (mx, my + 0.28, 9.4), mats.flat(f"Flag_{stripe}", stripe, rough=0.6), coll=C)
    if name_word:                            # the boat name on both sides of the bow quarter
        for s in (-1, 1):
            tx, ty = _rot(x, y, yaw, -L * 0.25, s * (W * 0.505 + 0.01))
            geo.text(f"{name}_name{s}", name_word, size=0.2, loc=(tx, ty, 0.12), rot=(math.pi / 2, 0, yaw + (0 if s < 0 else math.pi)),
                     mat=mats.flat(f"BoatName_{stripe}", stripe), font=kit.font("Bungee-Regular.ttf"), extrude=0.005, coll=C)
    for s in (-1, 1):                        # fenders over the side
        for k in range(2):
            fx2, fy2 = _rot(x, y, yaw, -L * 0.3 + k * L * 0.3, s * (W * 0.52))
            geo.cyl(f"{name}_fend{s}{k}", 0.09, 0.45, (fx2, fy2, 0.15), mats.flat("Fender", "#f6f3ec", rough=0.4), segs=12, coll=C)
    if cabin and time in ("night", "golden"):
        e = 1.4 if time == "night" else 0.4
        for s in (-1, 1):
            px, py = _rot(x, y, yaw, -L * 0.05, s * (W * 0.35 + 0.02))
            geo.box(f"{name}_portlit{s}", (L * 0.17, 0.02, 0.2), (px, py, 1.3), _glow("PortLit", "#ffc47a", e),
                    rot=(0, 0, yaw), coll=C)
        if time == "night":
            lx, ly = _rot(x, y, yaw, -L * 0.05, 0.0)
            setkit.point_light(f"{name}_cabinglow", (lx, ly, 1.25), energy=25, color=(1.0, 0.75, 0.45), coll=C)
            ax, ay = _rot(x, y, yaw, L * (0.2 if sail else -0.05), 0.0)
            geo.sphere(f"{name}_anchorlt", 0.05, loc=(ax, ay, 9.75 if sail else 1.75), mat=_glow("AnchorLt", "#fff6e0", 4.0),
                       segs=10, rings=6, coll=C)


def _skyline(prefix, x0, x1, y, C, seed, hmin, hmax, time):
    """kit.skyline plus (at night) about a third of the far windows lit, as one mesh."""
    kit.skyline(prefix, x0, x1, y, coll=C, seed=seed, hmin=hmin, hmax=hmax)
    if time != "night":
        return
    rnd = random.Random(seed)
    lr = random.Random(seed + 100)
    bm = bmesh.new()
    x = x0
    while x < x1:
        w = rnd.uniform(6, 14)
        h = rnd.uniform(hmin, hmax)
        rnd.randint(0, 5)
        cols = max(1, int((w - 1.0) / 1.8))
        for r in range(int((h - 2.5) / 2.6)):
            zz = 2.0 + r * 2.6
            for c in range(cols):
                if lr.random() > 0.35:
                    continue
                cx = x + 0.9 + (c + 0.5) * (w - 1.8) / cols
                vs = [bm.verts.new((cx + dx, y - 3.05, zz + dz)) for dx, dz in ((-0.45, -0.55), (0.45, -0.55), (0.45, 0.55),
                                                                               (-0.45, 0.55))]
                bm.faces.new(vs).material_index = lr.randint(0, 1)
        x += w + rnd.uniform(0.5, 4)
    geo.obj_from_bm(f"{prefix}_lit", bm, [_glow("FarWarm", "#ffc070", 1.3), _glow("FarCool", "#bfe0ff", 1.0)], coll=C)


def build(sc, time="day"):
    C = geo.collection("Set")
    rnd = random.Random(11)
    night = time == "night"
    # water, far shore
    kit.sea("Marina", -80, 80, 0, 160, z=0.0, coll=C, shallow="#3cc9c4", deep="#1d84b0")
    _skyline("MarFar", -90, 90, 120, C, 12, 8, 30, time)
    _skyline("MarFarW", -170, -95, 95, C, 13, 8, 24, time)                 # the shore bends round to the west
    # the promenade (land)
    kit.sidewalk("MarWalk", -30, 30, -9, 0, coll=C, color="#d8cbb3")
    geo.box("MarSeawall", (60, 0.5, 0.9), (0, 0.0, -0.3), mats.painted("Seawall", "#e8dccb", var=0.06), coll=C)
    kit.road("MarRoad", -40, 40, -17, -9, coll=C)
    # docks and piers
    setkit.dock("MainDock", -14, 14, 0.15, 2.5, coll=C)
    for k, x in enumerate((-5.5, -0.5, 4.5)):
        setkit.dock(f"Pier{k}", x - 0.6, x + 0.6, 2.5, 9.0, coll=C)
        for y in (3.5, 6.0, 8.6):
            for sx in (-1, 1):
                setkit.piling(f"Pil{k}_{y}_{sx}", (x + sx * 0.75, y, 0.4), coll=C)
        for y in (4.0, 7.0):
            setkit.cleat(f"Cleat{k}_{y}", (x + 0.5, y, 0.45), coll=C)
    for x in range(-13, 14, 3):
        if x == -1:                           # (it stood right behind the head in the medium and close)
            continue
        setkit.piling(f"PilMain{x}", (x, 2.6, 0.4), coll=C)
    # boats moored bow-in (bow toward the dock): bows, cabins and windscreens face the cameras; clear of the main dock
    bow = -math.pi / 2
    _boat("YachtA", (-3.0, 7.0, 0.0), bow, 7.0, 2.4, "#ffc4cf", "#2f5d55", time, C, name_word="KNOT TODAY")
    _boat("YachtB", (2.0, 6.9, 0.0), bow + 0.04, 6.5, 2.3, "#bfe8de", "#ff6f91", time, C, sail=True, name_word="TIDE POOL")
    _boat("Skiff", (7.2, 5.4, 0.0), bow - 0.1, 4.2, 1.6, "#ffd05a", "#3d6fa8", time, C, cabin=False, outboard=True)
    _boat("SailW", (-8.2, 6.6, 0.0), bow - 0.05, 6.8, 2.3, "#fbf8f1", "#3d6fa8", time, C, sail=True, name_word="SEA YA")
    _boat("Far1", (-14.0, 22.0, 0.0), 0.4, 8.0, 2.6, "#fbf8f1", "#3d6fa8", time, C)
    _boat("Far2", (12.0, 30.0, 0.0), -0.3, 9.0, 2.8, "#f6efe2", "#ff7a5c", time, C, sail=True)
    _boat("Far3", (-9.0, 34.0, 0.0), 2.6, 7.0, 2.4, "#ffe0c4", "#5ec8c0", time, C, sail=True)
    # dock life: life rings, rope coils, crates, an ice chest, rods, a fuel pump with our own word, buoys
    setkit.life_ring("RingA", (-4.3, 2.45, 1.1), coll=C)
    setkit.life_ring("RingB", (5.7, 2.45, 1.1), coll=C)
    for k, (x, y) in enumerate(((-2.6, 1.9), (-2.1, 2.1), (-2.4, 1.5))):
        props.cc0("wooden_crate_01", (x, y, 0.41), coll=C)
    kit.ice_chest("MarIce", (3.6, -1.4, 0.15), coll=C, word="BAIT")
    props.cc0("barrel_03", (8.9, -1.6, 0.15), coll=C)
    props.cc0("plastic_crate_02", (6.8, 1.9, 0.41), coll=C)
    props.cc0("wooden_bucket_01", (1.0, 2.15, 0.41), coll=C)
    pump = mats.flat("FuelPumpEnamel", "#ff8fa3", rough=0.3, coat=0.4)
    geo.box("FuelPump", (0.5, 0.4, 1.3), (3.4, 2.1, 1.06), pump, bevel=0.05, coll=C)
    geo.box("FuelPumpScr", (0.3, 0.02, 0.2), (3.4, 1.89, 1.45), mats.flat("PumpScr", "#20303a", emission="#9ff0e0", estr=0.6),
            coll=C)
    geo.box("FuelHolster", (0.1, 0.12, 0.2), (3.68, 2.05, 1.2), mats.flat("Holster", "#2a2a30"), coll=C)
    geo.tube("FuelHose", [(3.66, 2.2, 1.0), (3.85, 2.1, 0.62), (3.78, 1.98, 0.5), (3.72, 2.0, 1.12)], 0.025,
             mats.flat("Hose", "#1b1a1e"), C)
    kit.sign_board("FuelSign", (3.4, 2.3, 1.75), ["FUEL"], w=0.9, h=0.35, bg="#fbf6ec", fg="#e2424f", coll=C, posts=False,
                   sizes=[0.24])
    rod = mats.flat("Rod", "#2a2530", rough=0.3)
    for k in range(3):
        geo.cyl(f"Rod{k}", 0.008, 2.4, (4.1 + k * 0.12, -2.25, 0.15), rod, rot=(0.15, -0.1 + 0.08 * k, 0), segs=6, coll=C)
    for k, (x, y, col) in enumerate(((1.0, 12.0, "#ff6f91"), (-6.0, 14.0, "#ffd05a"), (8.0, 15.0, "#ff6f91"), (-1.5, 18.0, "#ffd05a"))):
        geo.sphere(f"Buoy{k}", 0.28, loc=(x, y, 0.08), mat=mats.flat(f"Buoy{col}", col, rough=0.4), coll=C, segs=16, rings=10)
    # the bait shack on the promenade (ours): clapboard box, awning, a hand-painted sign
    shack = mats.pbr("ShackPBR", "wood_planks", tint="#8fd3e0", tint_amt=0.7, scale=1.2)
    SX, SY = 9.6, -0.6                                     # the shack at the dock east end
    geo.box("Shack", (4.2, 2.8, 3.0), (SX, SY - 1.6, 1.65), shack, coll=C)
    geo.box("ShackRoof", (4.8, 3.4, 0.2), (SX, SY - 1.6, 3.25), mats.painted("ShackRoof", "#f2efe6", var=0.05), coll=C)
    geo.box("ShackWin", (0.06, 2.0, 1.1), (SX - 2.12, SY - 1.6, 1.85),
            _glow("ShackWinLit", "#ffc47a", 0.8) if night else mats.flat("ShackWin", "#25455a", rough=0.06, spec=0.8), coll=C)
    geo.box("ShackCounter", (0.5, 2.4, 0.12), (SX - 2.4, SY - 1.6, 1.15), mats.flat("ShackCtr", "#f6f1e6"), coll=C)
    for k in range(6):                                   # striped awning
        geo.box(f"Awn{k}", (1.2, 0.5, 0.05), (SX - 2.5, SY - 3.0 + k * 0.5 + 0.25, 2.55),
                mats.flat("AwnA" if k % 2 else "AwnB", "#ff8fa3" if k % 2 else "#fbf6ec"), rot=(0, -0.35, 0), coll=C)
    kit.sign_board("ShackSign", (SX - 2.15, SY - 1.6, 2.95), ["REEL GOOD", "BAIT & ICE"], w=3.4, h=0.8, bg="#ffd05a", fg="#2f5d55",
                   coll=C, posts=False, sizes=[0.26, 0.18], yaw=-math.pi / 2)
    # promenade dressing
    for k, x in enumerate((-15.0, -3.0, 9.0, 18.0)):
        kit.palm(f"MarPalm{k}", (x, -6.5, 0.15), h=rnd.uniform(6.0, 8.0), seed=k + 3, coll=C)
    for k, x in enumerate((-12.0, 8.5, 14.0)):          # off the camera axes
        kit.lamp_post(f"MarLamp{k}", (x, -0.6, 0.15), h=4.6, coll=C, arm=0.8, yaw=math.pi / 2)
        setkit.lamp_glow((x, 0.2, 4.6), time, f"MarLampL{k}", coll=C)
    kit.bench("MarBench", (-3.2, -1.3, 0.15), yaw=0.0, coll=C)
    kit.trash_can("MarBin", (-1.8, -1.2, 0.15), coll=C)
    kit.car("MarCar", (14.0, -13.0, 0.0), 0.0, "#c8b6f0", "sedan", C)
    for k, (x, y, z) in enumerate(((-2.5, 10.0, 6.0), (3.5, 9.0, 5.0), (-6.5, 13.0, 4.4))):     # gulls high over the slips (wide)
        if night:
            break
        kit.gull(f"MarGull{k}", (x, y, z), span=0.8, flap=0.2 + 0.1 * k, yaw=0.8 * k + 1.0, coll=C)
    for k, (x, y) in enumerate(((-6.25, 6.0), (0.25, 8.6), (-4.75, 3.5))):        # pelicans dozing on the pilings, off the head line
        setkit.pelican(f"Pelican{k}", (x, y, 1.62), yaw=0.6 * k - 0.4, coll=C)
    # gear on the dock (the wide's foreground and the medium's lower corners): rope coils, coolers, a folded net, a gas can,
    # a dock cart with a cooler and a tackle box, a crab trap, a bait bucket, rods, fenders, a life vest
    rope = mats.flat("RopeCoil", "#d8c49a", rough=0.9)
    for k, (cx, cy) in enumerate(((-3.0, 1.7), (3.75, 0.6), (-0.3, 0.45))):
        geo.tube(f"RopeCoil{k}", [(cx + 0.22 * math.cos(a) * (1 - a / 40), cy + 0.22 * math.sin(a) * (1 - a / 40), 0.45 + 0.004 * a)
                                  for a in [i * 0.45 for i in range(40)]], 0.025, rope, C)
    geo.box("DockCooler", (0.6, 0.4, 0.42), (-2.0, 0.6, 0.62), mats.flat("DockCooler", "#3d6fa8", rough=0.4), bevel=0.04, coll=C)
    geo.box("DockCoolerLid", (0.62, 0.42, 0.06), (-2.0, 0.6, 0.86), mats.flat("DockCoolerLid", "#fbf6ee", rough=0.4), bevel=0.02, coll=C)
    geo.box("DockNet", (0.8, 0.55, 0.12), (-0.9, 2.0, 0.47), mats.flat("Net", "#7fa8a0", rough=0.95), bevel=0.05, coll=C)
    geo.box("GasCan", (0.3, 0.18, 0.34), (-1.2, 2.1, 0.58), mats.flat("GasCan", "#e2424f", rough=0.4), bevel=0.03, coll=C)
    chrome = mats.flat("Chrome2", "#c9ced6", metal=1.0, rough=0.3)
    DX, DY = -4.3, 1.1                                     # the dock cart
    geo.box("DockCartBed", (1.1, 0.7, 0.35), (DX, DY, 0.8), mats.flat("DockCart", "#5ec8c0", rough=0.4, coat=0.3), bevel=0.03, coll=C)
    for s in (-1, 1):
        geo.cyl(f"DockCartW{s}", 0.2, 0.08, (DX - 0.3, DY + s * 0.4, 0.61), mats.flat("Tyre", "#2a2530"), rot=(math.pi / 2, 0, 0),
                origin="center", segs=18, coll=C)
        geo.cyl(f"DockCartLeg{s}", 0.02, 0.4, (DX + 0.45, DY + s * 0.28, 0.41), chrome, segs=8, coll=C)
    geo.tube("DockCartHandle", [(DX + 0.55, DY - 0.3, 0.95), (DX + 0.9, DY - 0.3, 1.15), (DX + 0.9, DY + 0.3, 1.15),
                                (DX + 0.55, DY + 0.3, 0.95)], 0.02, chrome, C)
    geo.box("CartCooler", (0.5, 0.36, 0.34), (DX - 0.15, DY, 1.15), mats.flat("CartCooler", "#fbf6ee", rough=0.4), bevel=0.03, coll=C)
    geo.box("CartCoolerLid", (0.52, 0.38, 0.06), (DX - 0.15, DY, 1.33), mats.flat("Cooler_ff8fa3", "#ff8fa3", rough=0.4), bevel=0.02,
            coll=C)
    geo.box("TackleBox", (0.36, 0.22, 0.18), (DX + 0.25, DY + 0.05, 1.07), mats.flat("Tackle", "#ffd05a", rough=0.4), bevel=0.02, coll=C)
    geo.box("TackleBox2", (0.34, 0.2, 0.16), (0.75, 0.55, 0.49), mats.flat("Tackle2", "#ff8fa3", rough=0.4), bevel=0.02,
            rot=(0, 0, 0.5), coll=C)
    geo.cyl("BaitBucket", 0.16, 0.34, (3.0, 1.0, 0.41), mats.flat("BaitBucket", "#fbf6ee", rough=0.4), r2=0.18, segs=18, coll=C)
    geo.cyl("BaitBucketBand", 0.172, 0.08, (3.0, 1.0, 0.6), mats.flat("Bucket_e2424f", "#e2424f", rough=0.4), segs=18, coll=C)
    for k in range(3):                                     # rods leaning on the light pole by the fuel pump
        geo.cyl(f"DockRod{k}", 0.01, 2.6, (5.75 - k * 0.1, 0.25, 0.41), rod, rot=(0.0, -0.22 + 0.05 * k, 0), segs=6, coll=C)
    geo.cyl("DockRodFlat", 0.012, 2.2, (-0.2, 0.15, 0.43), rod, rot=(0.0, math.pi / 2, 0.35), segs=6, coll=C)
    geo.box("LifeVest", (0.45, 0.3, 0.12), (4.3, 1.1, 0.48), mats.flat("LifeVest", "#ff7a3a", rough=0.6), bevel=0.04,
            rot=(0, 0, 0.4), coll=C)
    # string lights along the east edge of the middle pier, on two poles (the old run along the dock crossed the wide)
    setkit.string_lights("MarLights", (0.05, 2.65, 3.3), (0.05, 8.9, 3.3), n=16, time=time, coll=C)
    for y in (2.65, 8.9):
        geo.cyl(f"LightPole{y}", 0.05, 3.3, (0.05, y, 0.41), mats.flat("LightPole", "#e9e2d2"), segs=10, coll=C)
    if night:
        setkit.point_light("ShackGlow", (SX - 2.8, SY - 1.6, 2.2), energy=120, color=(1.0, 0.8, 0.55), coll=C)
        setkit.point_light("PumpGlow", (3.4, 1.4, 1.6), energy=30, color=(0.7, 1.0, 0.95), coll=C)
    return {}
