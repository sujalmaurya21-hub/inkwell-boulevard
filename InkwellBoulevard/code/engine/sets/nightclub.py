# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Mr Miro
"""Inside the Club Pinkapple (ours): an LED dance floor (centre, y 2.25-8.65) under a mirror ball and a lighting truss, the DJ
booth on a riser at the back (y 10.5-14) with decks, a mixer and speaker stacks under the Pinkapple wall sign, the bar
along the right wall (x 4.6-8) with backlit bottle shelves and stools, the VIP booth on the left (x -8 .. -4.8) behind
a velvet rope, high-top tables near the entrance (y 0-2). Room x in [-8, 8], y in [0, 14], ceiling 4.6 m.
Day / golden: house lights up + some colour (a club before opening, a soundcheck); night: house down, coloured beams
in the haze, the floor and the shelves glowing. Made-up words only."""
import math
import random

import bpy

import geo
import kit
import mats
import props
import setkit
import bottles

SUN = {"day": (-0.55, -0.7, 0.5), "golden": (-0.8, -0.45, 0.2)}
MAIN = "dance_main"
SPOTS = {
    "dance_main": dict(loc=(0.0, 4.3, 0.08), yaw=0.0, kind="stand"),
    "dance_left": dict(loc=(-1.5, 5.1, 0.08), yaw=0.35, kind="stand"),
    "dance_right": dict(loc=(1.5, 5.3, 0.08), yaw=-0.35, kind="stand"),
    "dj_booth": dict(loc=(0.0, 12.75, 0.45), yaw=0.0, kind="stand"),
    "bar_lean": dict(loc=(4.0, 4.2, 0.0), yaw=-0.6, kind="stand"),
    "bar_stool": dict(loc=(4.15, 6.4, 0.78), yaw=-0.9, kind="sit"),
    "bartender": dict(loc=(6.3, 5.6, 0.0), yaw=-math.pi / 2, kind="stand"),
    "vip_sit": dict(loc=(-6.75, 5.4, 0.62), yaw=math.pi / 2, kind="sit"),
    "vip_rope": dict(loc=(-4.1, 3.4, 0.0), yaw=0.4, kind="stand"),
    "walk_in": dict(loc=(-6.4, 0.6, 0.0), yaw=-0.9, kind="walk_in", to=(-0.6, 4.6, 0.08)),
}
CAMS = {
    "wide": ((1.3, 1.7, 1.2), (-0.6, 9.5, 2.0), 17),         # from the floor edge: dance floor, booth, ball, VIP + bar at the sides
    "medium": ((0.7, 1.65, 1.12), (0.0, 4.3, 0.92), 40),        # knees-up on the dance floor, the whole mirror ball + booth behind
    "close": ((0.45, 2.75, 1.2), (0.0, 4.3, 0.98), 50),         # chest-up, face above the caption band
}

PINK, TEAL, VIOLET, MANGO, LIME = "#ff5fa2", "#3fe0d0", "#9a6bff", "#ffb347", "#c8f07a"


def _lv(time):
    """(house light, club colour, glow) per time. The room has no windows, so the times are three moments of the club:
    day = closed, cleaning under white work lights (LED floor and beams off, stools up, a mop, a ladder);
    golden = opening at sunset under warm amber house lights (LEDs half up, a few beams); night = the party."""
    return {"day": (1.0, 0.0, 0.12), "golden": (0.5, 0.55, 0.8), "night": (0.06, 1.0, 1.4)}[time]


def _spot(name, loc, target, energy, color, size=0.35, blend=0.3, vol=1.0, shadow=False, C=None, radius=0.05):
    import core
    ld = bpy.data.lights.new(name, "SPOT")
    ld.energy = energy
    ld.color = color
    ld.spot_size = size
    ld.spot_blend = blend
    ld.shadow_soft_size = radius
    ld.use_shadow = shadow
    ld.volume_factor = vol
    ob = bpy.data.objects.new(name, ld)
    ob.location = loc
    C.objects.link(ob)
    core.look_at(ob, target)
    return ob


def _area(name, loc, size, energy, color, C, rot=(0, 0, 0)):
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy = energy
    ld.shape = "RECTANGLE"
    ld.size, ld.size_y = size
    ld.color = color
    ob = bpy.data.objects.new(name, ld)
    ob.location = loc
    ob.rotation_euler = rot
    C.objects.link(ob)
    return ob


def _pl(name, loc, energy, color, radius=0.2, C=None, shadow=False):
    ob = setkit.point_light(name, loc, energy=energy, color=color, radius=radius, coll=C)
    ob.data.use_shadow = shadow
    return ob


def _mix(a, b, t):
    ca, cb = _rgb(a), _rgb(b)
    return "#" + "".join(f"{int(255 * (x + (y - x) * t)):02x}" for x, y in zip(ca, cb))


def _rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def _txt(name, s, size, loc, rot, mat, C, font="Bungee-Regular.ttf", extrude=0.0):
    return geo.text(name, s, size=size, loc=loc, rot=rot, mat=mat, font=kit.font(font), extrude=extrude, coll=C)


def build(sc, time="day"):
    C = geo.collection("Set")
    rnd = random.Random(7)
    house, colr, glow = _lv(time)
    night = time == "night"
    # ---------------------------------------------------------------- shell: floor, walls, ceiling
    geo.box("ClubFloor", (16.4, 14.4, 0.1), (0, 7, -0.05), mats.pbr("ClubFloorPBR", "terrazzo_tiles", tint="#5d4a6e", tint_amt=0.6,
                                                                     scale=1.6), coll=C)
    wall = mats.pbr("ClubWallPBR", "plastered_wall_04", tint="#5a3f78", tint_amt=0.8, scale=2.5)
    geo.box("WallBack", (16.4, 0.2, 4.8), (0, 14.1, 2.4), wall, coll=C)
    geo.box("WallL", (0.2, 14.4, 4.8), (-8.1, 7, 2.4), wall, coll=C)
    geo.box("WallR", (0.2, 14.4, 4.8), (8.1, 7, 2.4), wall, coll=C)
    geo.box("WallFront", (16.4, 0.2, 4.8), (0, -0.6, 2.4), wall, coll=C)
    geo.box("Ceiling", (16.4, 14.8, 0.15), (0, 6.8, 4.68), mats.pbr("ClubCeilPBR", "plastered_wall_04", tint="#3e3252", tint_amt=0.85, scale=2.0), coll=C)
    base = mats.flat("Baseboard", "#ff8fb8", rough=0.4, emission="#ff5fa2", estr=0.3 * glow)       # a glowing pink kick strip
    for nm, sz, lc in (("BaseL", (0.04, 14.0, 0.08), (-7.98, 7, 0.06)), ("BaseR", (0.04, 14.0, 0.08), (7.98, 7, 0.06))):
        geo.box(nm, sz, lc, base, coll=C)
    # ceiling: black ducts, house light panels, a lighting truss with moving heads over the floor
    duct = mats.flat("Duct", "#3a3444", rough=0.4, metal=0.6)
    for k, x in enumerate((-5.5, 5.5)):
        geo.cyl(f"Duct{k}", 0.3, 14.0, (x, 0.0, 4.2), duct, rot=(-math.pi / 2, 0, 0), segs=18, coll=C)
        for j in range(5):
            geo.cyl(f"DuctBand{k}{j}", 0.31, 0.06, (x, 1.5 + j * 2.8, 4.2), mats.flat("DuctBand", "#4a4454", metal=0.6, rough=0.4),
                    rot=(-math.pi / 2, 0, 0), segs=18, coll=C)
    hp = mats.flat(f"HousePanel{time}", "#f2eef6", emission="#fff2e0", estr=4.0 * house + 0.05)
    for x in (-4.0, 0.0, 4.0):
        for y in (5.8, 10.0):
            geo.box(f"House{x}{y}", (1.4, 0.6, 0.04), (x, y, 4.6), hp, coll=C)
            geo.box(f"HouseTrim{x}{y}", (1.56, 0.76, 0.05), (x, y, 4.61), mats.flat("HouseTrim", "#c9ccd3", metal=0.6, rough=0.3), coll=C)
    house_col = {"day": (1.0, 0.95, 0.9), "golden": (1.0, 0.72, 0.5)}.get(time, (0.75, 0.6, 1.0))
    _area("HouseFill", (0, 7, 4.5), (13, 11), 2400 * house + 120, house_col, C)
    truss = mats.flat("Truss", "#c9ccd3", rough=0.3, metal=0.9)
    for ty in (4.0, 7.6):
        for dz in (0.0, 0.3):
            for dy in (-0.15, 0.15):
                geo.cyl(f"Truss{ty}_{dz}_{dy}", 0.025, 9.0, (-4.5, ty + dy, 3.75 + dz), truss, rot=(0, math.pi / 2, 0), segs=8, coll=C)
        for k in range(16):
            x = -4.4 + k * 0.58
            geo.tube(f"TrussZ{ty}_{k}", [(x, ty - 0.15, 3.75), (x + 0.29, ty - 0.15, 4.05), (x + 0.58, ty - 0.15, 3.75)], 0.012, truss, C)
        for k in range(2):
            geo.cyl(f"TrussHang{ty}{k}", 0.015, 0.6, (-3.0 + 6.0 * k, ty, 4.05), truss, segs=6, coll=C)
    # a canopy over the front of the room: pastel fabric swags + sagging strands of coloured party bulbs
    for k, y in enumerate((10.6,)):                         # a swag over the riser only (near ones read as stray bands)
        col = (TEAL,)[k]
        sw = geo.tube(f"Swag{k}", [(-7.9, y, 4.4), (-4.0, y, 3.75), (0.0, y, 4.4), (4.0, y, 3.75), (7.9, y, 4.4)], 0.16,
                      mats.pbr(f"Swag_{col}", "cotton_jersey", tint=col, tint_amt=0.85, scale=0.4), C)
        sw.scale = (1.0, 1.0, 0.35)
        sw.location = (0, 0, 4.4 * 0.65)
    for k, y in enumerate((0.85, 1.75, 2.65, 3.55, 9.2, 10.1)):
        a, b = (-7.8, y, 4.25), (7.8, y, 4.25)
        kit.wire(f"Strand{k}", a, b, sag=0.6, coll=C)
        for i in range(1, 26):
            t = i / 26
            col = (PINK, TEAL, MANGO, LIME, VIOLET)[(i + k) % 5]
            geo.sphere(f"Party{k}_{i}", 0.04, loc=(-7.8 + 15.6 * t, y, 4.25 - 0.6 * 4 * t * (1 - t) - 0.05),
                       mat=mats.flat(f"PartyB_{col}{time}", col, emission=col, estr=2.5 * glow + 0.5), segs=10, rings=6, coll=C)
    heads = []
    beam_cols = [PINK, TEAL, VIOLET, MANGO, PINK, TEAL]
    for k, x in enumerate((-3.6, -2.2, -0.8, 0.8, 2.2, 3.6)):
        for j, ty in enumerate((4.0, 7.6)):
            hx = x + (0.35 if j else 0.0)
            yoke = mats.flat("Yoke", "#24212b", rough=0.4, metal=0.4)
            geo.box(f"Yoke{k}{j}", (0.3, 0.06, 0.2), (hx, ty, 3.6), yoke, coll=C)
            geo.cyl(f"Head{k}{j}", 0.12, 0.3, (hx, ty, 3.38), yoke, rot=(0.35 * (1 if j else -1), 0.2 * (k - 2.5), 0), segs=14, coll=C)
            col = beam_cols[(k + j) % 6]
            geo.cyl(f"Lens{k}{j}", 0.09, 0.02, (hx, ty, 3.37), mats.flat(f"Lens_{col}", col, emission=col, estr=4.0 * colr), segs=14,
                    rot=(0.35 * (1 if j else -1), 0.2 * (k - 2.5), 0), coll=C)
            heads.append((hx, ty, col))
    # ---------------------------------------------------------------- the LED dance floor + a stage edge
    geo.box("DanceBase", (7.0, 6.4, 0.08), (0, 5.45, 0.04), mats.flat("DanceBase", "#1d1824", rough=0.3), coll=C)
    tile_cols = [PINK, TEAL, VIOLET, MANGO, "#7fd3ff", LIME]
    for i in range(7):
        for j in range(6):
            col = tile_cols[(i * 2 + j * 3 + (i * j) % 4) % len(tile_cols)]
            if time == "day":                                # LEDs off: smoked glass with a hint of colour
                col = _mix(col, "#2a2433", 0.72)
            m = mats.flat(f"Tile_{col}_{time}", col, rough=0.25, spec=0.35, emission=col, estr=0.55 * glow)
            geo.box(f"DTile{i}_{j}", (0.94, 0.98, 0.02), (-3.0 + i, 2.85 + j * 1.04, 0.085), m, bevel=0.01, coll=C)
            mi = mats.flat(f"TileIn_{col}_{time}", col, rough=0.3, spec=0.3, emission=col, estr=0.95 * glow)
            geo.box(f"DTileIn{i}_{j}", (0.62, 0.66, 0.02), (-3.0 + i, 2.85 + j * 1.04, 0.09), mi, coll=C)
    chrome = mats.flat("Chrome", "#d8dde4", rough=0.18, metal=1.0)
    for nm, sz, lc in (("DanceEdgeF", (7.1, 0.06, 0.1), (0, 2.25, 0.05)), ("DanceEdgeB", (7.1, 0.06, 0.1), (0, 8.65, 0.05)),
                       ("DanceEdgeL", (0.06, 6.5, 0.1), (-3.53, 5.45, 0.05)), ("DanceEdgeR", (0.06, 6.5, 0.1), (3.53, 5.45, 0.05))):
        geo.box(nm, sz, lc, chrome, coll=C)
    # a two-tone checker of terrazzo slabs round the dance floor (no plain floor)
    chk = mats.pbr("ClubChkPBR", "terrazzo_tiles", tint="#2e2540", tint_amt=0.7, scale=1.2)
    for i in range(16):
        for j in range(14):
            x, y = -7.5 + i, 0.5 + j
            if (i + j) % 2 or (-3.6 < x < 3.6 and 2.2 < y < 8.7) or (x > 4.4 and 2.0 < y < 10.0):
                continue
            geo.box(f"Chk{i}_{j}", (0.99, 0.99, 0.006), (x, y, 0.003), chk, coll=C)
    # the mirror ball: a faceted chrome sphere on a chain, small light flecks scattered on the walls / floor
    ball = geo.sphere("MirrorBall", 0.42, loc=(0.0, 6.0, 3.25), mat=mats.flat("MirrorFacet", "#eef2f6", rough=0.04, metal=1.0),
                      segs=28, rings=16, coll=C)
    ball.data.shade_flat()
    geo.cyl("BallChain", 0.012, 1.0, (0.0, 6.0, 3.65), truss, segs=6, coll=C)
    geo.cyl("BallMotor", 0.08, 0.1, (0.0, 6.0, 4.55), yoke, segs=12, coll=C)
    import ambient
    ambient.spin(ball, "Z", speed=0.05)
    fleck = mats.flat(f"Fleck{time}", "#ffffff", emission="#fff6ee", estr=3.0 * glow)
    for k in range(70):
        a = rnd.uniform(0, 2 * math.pi)
        side = rnd.random()
        if side < 0.35:
            loc = (-7.98, rnd.uniform(1, 13), rnd.uniform(0.8, 4.2))
            rot = (0, math.pi / 2, 0)
        elif side < 0.6:
            loc = (rnd.uniform(-7.5, 4.0), 13.98, rnd.uniform(2.4, 4.3))
            rot = (math.pi / 2, 0, 0)
        else:
            loc = (rnd.uniform(-4.0, 4.0), rnd.uniform(1.0, 10.0), 4.6)
            rot = (0, 0, a)
        geo.plane(f"Fleck{k}", 0.05, 0.05, loc=loc, mat=fleck, rot=rot, coll=C)
    # ---------------------------------------------------------------- the DJ booth on its riser
    riser = mats.pbr("RiserPBR", "wood_floor_deck", tint="#3a2f44", tint_amt=0.7, scale=1.2)
    geo.box("Riser", (8.0, 3.6, 0.45), (0, 12.2, 0.225), riser, coll=C)
    stripm = mats.flat(f"RiserStrip{time}", "#3fe0d0", emission="#3fe0d0", estr=2.0 * glow)
    geo.box("RiserStrip", (8.0, 0.03, 0.04), (0, 10.39, 0.4), stripm, coll=C)
    for k in range(3):
        geo.box(f"RiserStep{k}", (1.6, 0.3, 0.15 * (k + 1)), (-3.0, 10.25 - (2 - k) * 0.3, 0.075 * (k + 1)), riser, coll=C)
    booth = mats.painted("BoothBody", "#2b2235", var=0.06, rough=0.4)
    geo.box("Booth", (3.0, 0.9, 1.05), (0, 12.0, 0.45 + 0.525), booth, bevel=0.03, coll=C)
    geo.box("BoothTop", (3.2, 1.0, 0.06), (0, 12.05, 1.52), mats.flat("BoothTop", "#f4efe6", rough=0.35), bevel=0.01, coll=C)
    face = mats.flat(f"BoothFace{time}", "#ff8fb8", emission=PINK, estr=1.2 * glow)
    geo.box("BoothFace", (2.9, 0.02, 0.9), (0, 11.54, 0.98), mats.flat("BoothFaceBg", "#1a1520", rough=0.3), coll=C)
    for k in range(9):                                      # a sunset of glowing bars on the booth front
        geo.box(f"BoothBar{k}", (2.7 - k * 0.22, 0.02, 0.045), (0, 11.52, 0.6 + k * 0.09), face if k % 2 == 0 else
                mats.flat(f"BoothFace2{time}", MANGO, emission=MANGO, estr=1.2 * glow), coll=C)
    _txt("BoothLogo", "Pinkapple", 0.24, (0, 11.505, 1.3), (math.pi / 2, 0, 0), mats.flat("BoothLogoInk", "#fff6ea", emission="#fff6ea",
                                                                                           estr=1.0 * glow), C, font="Pacifico-Regular.ttf")
    deck_m = mats.flat("DeckBody", "#3a3742", rough=0.35, metal=0.4)
    plat = mats.flat("Platter", "#1a1a1e", rough=0.5)
    for s in (-1, 1):
        x = s * 0.9
        geo.box(f"Deck{s}", (0.62, 0.5, 0.08), (x, 12.1, 1.59), deck_m, bevel=0.015, coll=C)
        geo.cyl(f"Platter{s}", 0.2, 0.02, (x - 0.05, 12.1, 1.63), plat, segs=28, coll=C)
        geo.cyl(f"Label{s}", 0.06, 0.022, (x - 0.05, 12.1, 1.63), mats.flat(f"RecLabel{s}", PINK if s < 0 else TEAL), segs=18, coll=C)
        geo.tube(f"Tonearm{s}", [(x + 0.24, 12.25, 1.66), (x + 0.2, 12.05, 1.67), (x + 0.08, 11.95, 1.65)], 0.007, chrome, C)
    geo.box("Mixer", (0.42, 0.45, 0.09), (0, 12.1, 1.6), deck_m, bevel=0.01, coll=C)
    knob = mats.flat("Knob", "#f4efe6", rough=0.4)
    for i in range(4):
        for j in range(3):
            geo.cyl(f"Knob{i}{j}", 0.014, 0.025, (-0.14 + i * 0.093, 12.2 - j * 0.07, 1.645), knob, segs=10, coll=C)
        geo.box(f"Fader{i}", (0.02, 0.03, 0.02), (-0.14 + i * 0.093, 11.96, 1.65), mats.flat("Fader", LIME, emission=LIME, estr=1.0),
                coll=C)
    geo.box("Laptop", (0.34, 0.24, 0.015), (1.25, 12.3, 1.56), mats.flat("LaptopAl", "#c9ccd3", metal=0.8, rough=0.3), coll=C)
    geo.box("LaptopScr", (0.34, 0.012, 0.22), (1.25, 12.43, 1.68), mats.flat("LaptopScr", "#203040", emission="#7fd3ff", estr=1.2),
            rot=(-0.25, 0, 0), coll=C)
    geo.tube("Headphones", [(-1.45, 12.0, 1.56), (-1.45, 12.06, 1.66), (-1.45, 12.2, 1.66), (-1.45, 12.26, 1.56)], 0.012,
             mats.flat("Phones", "#1b1a1e"), C)
    # speaker stacks either side of the booth, each with cones
    spk = mats.painted("SpeakerBox", "#1e1b24", var=0.05, rough=0.6)
    cone = mats.flat("Cone", "#2c2a32", rough=0.7)
    ring = mats.flat("ConeRing", "#c9ccd3", rough=0.3, metal=0.9)
    for s in (-1, 1):
        x = s * 2.6
        for lvl, (h, r) in enumerate(((1.0, 0.32), (0.8, 0.22))):
            z0 = 0.45 + (0.0 if lvl == 0 else 1.0)
            geo.box(f"Spk{s}{lvl}", (0.95, 0.75, h), (x, 12.2, z0 + h / 2), spk, bevel=0.02, coll=C)
            for q in range(1 if lvl == 0 else 2):
                cz = z0 + h / 2 + (0 if lvl == 0 else (q - 0.5) * 0.4)
                geo.cyl(f"SpkCone{s}{lvl}{q}", r if lvl == 0 else 0.15, 0.03, (x, 11.81, cz), cone, rot=(math.pi / 2, 0, 0), segs=24,
                        coll=C, origin="center")
                geo.cyl(f"SpkRing{s}{lvl}{q}", (r if lvl == 0 else 0.15) + 0.02, 0.02, (x, 11.82, cz), ring, rot=(math.pi / 2, 0, 0),
                        segs=24, coll=C, origin="center")
    # the back wall: a glowing sign and a sunset of neon tubes, acoustic panels
    _txt("WallSign", "Pinkapple", 1.0, (0, 13.95, 3.25), (math.pi / 2, 0, 0),
         mats.flat(f"WallSignInk{time}", "#ffd3e4", emission=PINK, estr=1.5 * glow + 0.6), C, font="Pacifico-Regular.ttf")
    _txt("WallSub", "CLUB  *  EST. 1986", 0.22, (0, 13.95, 2.35), (math.pi / 2, 0, 0),
         mats.flat(f"WallSubInk{time}", "#e9fffb", emission=TEAL, estr=2.0 * glow + 0.4), C)
    for k, (col, r) in enumerate(((MANGO, 2.9), (PINK, 3.2), (VIOLET, 3.5))):
        pts = [(r * math.cos(a), 13.96, 1.0 + r * 0.55 * math.sin(a)) for a in [math.pi * (0.08 + 0.84 * i / 12) for i in range(13)]]
        geo.tube(f"Neon{k}", pts, 0.025, mats.flat(f"Neon_{col}{time}", col, emission=col, estr=4.0 * glow + 0.5), C)
    pad_cols = ["#463063", "#3d2a57"]
    for side, x in ((-1, -7.97), (1, 7.97)):
        for i in range(10):
            for j in range(2):
                if side > 0 and 1.8 < 1.0 + i * 1.3 < 10.5:
                    continue                                   # (the bar's back shelves own the right wall there)
                geo.box(f"Pad{side}{i}{j}", (0.06, 1.1, 0.9), (x - side * 0.03, 1.0 + i * 1.3, 1.6 + j * 1.0),
                        mats.painted(f"Pad{j}", pad_cols[(i + j) % 2], var=0.08, bump=0.3), bevel=0.04, coll=C)
    # ---------------------------------------------------------------- the bar (right wall)
    bx = 4.9
    front = mats.pbr("BarFront", "leather_white", tint="#ff8fb8", tint_amt=0.75, scale=0.4)
    geo.box("BarBody", (0.7, 7.4, 1.05), (bx, 6.0, 0.525), front, bevel=0.03, coll=C)
    for k in range(9):                                         # tufted padding buttons in rows
        for j in range(2):
            geo.sphere(f"Tuft{k}{j}", 0.025, loc=(bx - 0.355, 2.7 + k * 0.82, 0.35 + j * 0.4), mat=mats.flat("Tuft", "#c94f86"),
                       segs=8, rings=6, coll=C)
    geo.box("BarTop", (0.9, 7.6, 0.07), (bx + 0.05, 6.0, 1.08), mats.pbr("BarTopPBR", "terrazzo_tiles", tint="#f6efe6", tint_amt=0.4,
                                                                         scale=0.8), bevel=0.015, coll=C)
    barglow = mats.flat(f"BarGlow{time}", "#ffd3e4", emission=PINK, estr=2.5 * glow)
    geo.box("BarUnderGlow", (0.02, 7.4, 0.03), (bx - 0.4, 6.0, 1.02), barglow, coll=C)
    geo.cyl("FootRail", 0.025, 7.2, (bx - 0.45, 2.4, 0.22), chrome, rot=(-math.pi / 2, 0, 0), segs=10, coll=C)
    for k in range(6):
        props.stool(f"BarStool{k}", (4.15, 2.9 + k * 1.2, 0.0), coll=C, h=0.72)
    # back bar: three glowing shelves of bottles, a mirror strip, a neon BAR word
    geo.box("BackBar", (0.6, 7.4, 1.0), (7.6, 6.0, 0.5), mats.painted("BackBarBody", "#2b2235", var=0.06), coll=C)
    geo.box("BackBarTop", (0.65, 7.4, 0.05), (7.6, 6.0, 1.02), mats.flat("BackBarTop", "#f4efe6", rough=0.35), coll=C)
    lit = mats.flat(f"ShelfLit{time}", "#fff0f6", emission="#ffc6dc", estr=1.4 * glow + 0.6)
    geo.box("ShelfBacklight", (0.04, 7.0, 1.7), (7.97, 6.0, 2.05), lit, coll=C)
    shelf_m = mats.flat("GlassShelf", "#dff3f6", rough=0.05, spec=0.8, alpha=0.6)
    k = 0
    for row in range(3):
        z = 1.25 + row * 0.55
        geo.box(f"Shelf{row}", (0.35, 7.0, 0.025), (7.78, 6.0, z), shelf_m, coll=C)
        geo.box(f"ShelfLED{row}", (0.02, 7.0, 0.015), (7.62, 6.0, z - 0.02), mats.flat(f"ShelfLED{time}", TEAL, emission=TEAL,
                                                                                        estr=3.0 * glow), coll=C)
        for b in range(30):
            y = 2.75 + b * 0.225
            kind = (b // 3 + row * 5) % 12
            bottles.place(kind, (7.78 + rnd.uniform(-0.03, 0.03), y, z + 0.015), rot_z=-math.pi / 2 + rnd.uniform(-0.3, 0.3), coll=C,
                          name=f"BarB{row}_{b}")
            k += 1
    _txt("BarNeon", "Last Call", 0.42, (7.95, 6.0, 3.55), (math.pi / 2, 0, -math.pi / 2),
         mats.flat(f"BarNeonInk{time}", "#fff0c8", emission=MANGO, estr=3.5 * glow + 0.5), C, font="Pacifico-Regular.ttf")
    # on the bar: cocktails, a shaker, napkins, a tip jar, limes
    for k, (y, col) in enumerate(((3.1, "#ff8a3d"), (4.0, "#7fd3ff"), (5.3, PINK), (6.9, LIME), (8.2, "#ffd05a"))):
        ck = props.cocktail(f"BarDrink{k}", col, C)
        ck.location = (bx - 0.15, y, 1.165)
    geo.cyl("Shaker", 0.045, 0.22, (bx + 0.15, 4.6, 1.115), chrome, r2=0.035, segs=16, coll=C)
    geo.box("Napkins", (0.14, 0.14, 0.05), (bx + 0.1, 3.6, 1.14), mats.flat("NapkinPink", "#ffd3e4"), coll=C)
    geo.cyl("TipJar", 0.07, 0.18, (bx + 0.1, 7.6, 1.115), mats.flat("Jar", "#e9f6fb", rough=0.05, alpha=0.45), segs=16, coll=C)
    for k in range(4):
        props.cc0("food_lime_01", (bx + 0.2 + 0.04 * (k % 2), 5.9 + 0.05 * k, 1.12), rot=(0.4 * k, 0, k), coll=C)
    for k in range(3):                                     # pendant lamps over the bar
        y = 3.5 + k * 2.5
        geo.cyl(f"PendW{k}", 0.006, 1.8, (bx, y, 2.85), mats.flat("Wire", "#1f1d22"), segs=6, coll=C)
        geo.cyl(f"PendShade{k}", 0.05, 0.25, (bx, y, 2.6), mats.flat("PendShade", "#ffb347", rough=0.4, metal=0.5), r2=0.2, segs=20,
                coll=C)
        geo.sphere(f"PendBulb{k}", 0.06, loc=(bx, y, 2.62), mat=mats.flat("PendBulb", "#fff4dc", emission="#ffd59a", estr=8.0), coll=C)
        _pl(f"PendL{k}", (bx, y, 2.45), 70 + 50 * (1 - house), (1.0, 0.78, 0.55), radius=0.08, C=C)
    # ---------------------------------------------------------------- the VIP booth (left) behind a velvet rope
    geo.box("VipDeck", (3.3, 6.0, 0.18), (-6.45, 5.6, 0.09), riser, coll=C)
    velvet = mats.pbr("Velvet", "cotton_jersey", tint="#9c1f4d", tint_amt=0.85, scale=0.35)
    gold = mats.flat("Brass", "#e2b84a", rough=0.25, metal=1.0)
    geo.box("VipSeat", (0.8, 4.4, 0.44), (-7.45, 5.6, 0.4), velvet, bevel=0.06, coll=C)
    geo.box("VipBack", (0.25, 4.4, 1.0), (-7.85, 5.6, 0.95), velvet, bevel=0.08, coll=C)
    for j in range(7):                                        # channel tufting on the tall back
        geo.cyl(f"VipRoll{j}", 0.11, 0.95, (-7.72, 3.6 + j * 0.66, 0.5), velvet, segs=14, coll=C)
    for s in (-1, 1):
        geo.box(f"VipArm{s}", (1.8, 0.6, 0.44), (-6.85, 5.6 + s * 2.4, 0.4), velvet, bevel=0.06, coll=C)
        geo.box(f"VipArmBack{s}", (1.8, 0.22, 0.8), (-6.85, 5.6 + s * 2.62, 0.85), velvet, bevel=0.07, coll=C)
    geo.cyl("VipTable", 0.55, 0.04, (-6.0, 5.6, 0.68), mats.pbr("VipTableTop", "terrazzo_tiles", tint="#f6efe6", tint_amt=0.3, scale=0.6),
            segs=32, coll=C)
    geo.cyl("VipTableLeg", 0.06, 0.5, (-6.0, 5.6, 0.18), gold, segs=12, coll=C)
    geo.cyl("IceBucket", 0.11, 0.2, (-6.05, 5.45, 0.72), chrome, r2=0.13, segs=20, coll=C)
    bottles.place(3, (-6.05, 5.45, 0.78), rot_z=0.3, coll=C, name="VipBottle")
    for k in range(3):
        ck = props.cocktail(f"VipGlass{k}", ("#ffd05a", PINK, "#ffd05a")[k], C)
        ck.location = (-5.75 + 0.1 * k, 5.8 - 0.25 * k, 0.765)
    geo.box("VipCurtain", (0.05, 5.6, 3.2), (-7.95, 5.6, 2.6), velvet, coll=C)
    for j in range(22):
        geo.cyl(f"Pleat{j}", 0.07, 3.2, (-7.9, 2.95 + j * 0.25, 1.0), velvet, segs=8, coll=C)
    _txt("VipSign", "V.I.P.", 0.55, (-7.82, 5.6, 3.8), (math.pi / 2, 0, math.pi / 2),
         mats.flat(f"VipInk{time}", "#fff0c8", emission="#ffd05a", estr=3.0 * glow + 0.4), C)
    for k, y in enumerate((2.2, 3.7, 5.2, 6.7, 8.2)):           # brass stanchions + sagging velvet ropes
        x = -4.6
        geo.cyl(f"Stan{k}", 0.16, 0.03, (x, y, 0.0), gold, segs=20, coll=C)
        geo.cyl(f"StanPost{k}", 0.025, 0.95, (x, y, 0.0), gold, segs=10, coll=C)
        geo.sphere(f"StanBall{k}", 0.05, loc=(x, y, 0.98), mat=gold, segs=12, rings=8, coll=C)
        if k < 4:
            geo.tube(f"Rope{k}", [(x, y + 0.05, 0.9), (x, y + 0.75, 0.66), (x, y + 1.45, 0.9)], 0.028, velvet, C)
    for k, y in enumerate((3.2, 8.0)):
        props.cc0("potted_plant_02", (-7.4, y, 0.18), coll=C)
    # ---------------------------------------------------------------- the near floor: high-tops, a coat check sign, posters
    for k, (x, y) in enumerate(((-2.0, 1.4), (2.6, 1.0))):
        geo.cyl(f"HiTop{k}", 0.35, 0.04, (x, y, 1.05), mats.flat("HiTopTop", "#f4efe6", rough=0.3), segs=28, coll=C)
        geo.cyl(f"HiTopLeg{k}", 0.04, 1.05, (x, y, 0.0), chrome, segs=10, coll=C)
        geo.cyl(f"HiTopFoot{k}", 0.25, 0.03, (x, y, 0.0), chrome, segs=20, coll=C)
        for q in range(2):
            ck = props.cocktail(f"HiTopDrink{k}{q}", (PINK, "#7fd3ff", MANGO, LIME)[k * 2 + q], C)
            ck.location = (x - 0.1 + 0.2 * q, y + 0.05 * q, 1.135)
        geo.cyl(f"HiTopCandle{k}", 0.035, 0.07, (x + 0.05, y - 0.12, 1.07), mats.flat("CandleCup", "#ff8fb8", emission="#ffb347",
                                                                                       estr=2.0 * glow, alpha=0.8), segs=12, coll=C)
    for k, (x, y) in enumerate(((3.1, 1.2),)):
        for q in range(3):
            props.cc0("bar_chair_round_01", (x + q * 0.5, y + 0.3 * q, 0.0), rot=(0, 0, 0.5 * q), coll=C)
    posters = [("FOAM NIGHT", "FRIDAYS", PINK), ("DJ LULU KAY", "LIVE SAT", TEAL), ("NEON", "PROM", MANGO)]
    for k, (a, b, col) in enumerate(posters):
        y = 1.0 + k * 1.3 if k < 2 else 11.2
        geo.box(f"Poster{k}", (0.02, 0.85, 1.15), (-7.92, y, 1.8), mats.flat(f"Poster_{col}", col, rough=0.8), coll=C)
        _txt(f"PosterA{k}", a, 0.13, (-7.9, y, 2.05), (math.pi / 2, 0, math.pi / 2), mats.flat("PosterInk", "#24172a"), C)
        _txt(f"PosterB{k}", b, 0.11, (-7.9, y, 1.75), (math.pi / 2, 0, math.pi / 2), mats.flat("PosterInk2", "#fff6ea"), C)
    _txt("Exit", "EXIT", 0.14, (-6.4, -0.48, 2.7), (math.pi / 2, 0, math.pi),
         mats.flat("ExitInk", "#c8f07a", emission="#7fe08a", estr=2.0), C)
    # ---------------------------------------------------------------- light: coloured beams in the haze, fills
    for k, (hx, hy, col) in enumerate(heads if colr > 0 else []):
        tx = rnd.uniform(-2.8, 2.8)
        ty = rnd.uniform(4.0, 8.0)
        _spot(f"Beam{k}", (hx, hy, 3.3), (tx, ty, 0.0), (900 if night else 450) * colr, _rgb(col), size=0.22, blend=0.15,
              vol=6.0 if night else 3.0, C=C)
    _spot("BallKey", (3.0, 2.0, 4.4), (0.0, 6.0, 3.25), 600 * colr + 150, (1.0, 0.95, 0.9), size=0.12, blend=0.2, vol=4.0, C=C)
    _spot("BoothWash", (0.0, 9.0, 4.3), (0.0, 12.4, 1.2), 700 + 500 * colr, _rgb("#ffb0d0"), size=0.9, blend=0.4, shadow=True, C=C)
    _spot("FloorKey", (-2.5, 2.0, 4.3), (0.0, 5.5, 0.5), 300 + 600 * house, (1.0, 0.9, 0.85) if house > 0.5 else (1.0, 0.55, 0.85),
          size=0.8, blend=0.5, shadow=True,
          vol=1.0, C=C)
    _pl("BarFill", (6.2, 6.0, 2.6), 250 + 250 * house, (1.0, 0.7, 0.85), radius=0.4, C=C)
    _pl("VipFill", (-6.0, 5.6, 2.6), 200 + 200 * house, (1.0, 0.75, 0.55), radius=0.4, C=C)
    _pl("FloorUp", (0.0, 6.0, 0.6), 120 * glow, (0.9, 0.6, 1.0), radius=1.0, C=C)
    _pl("SignGlow", (0.0, 13.3, 3.2), 300 * glow, (1.0, 0.5, 0.75), radius=0.8, C=C)
    _dressing(C, rnd, time, glow)
    _floor_back(C, time, glow)
    if time == "day":
        _cleaning(C)
    air = geo.box("ClubHaze", (15.8, 14.0, 4.4), (0, 7.0, 2.3), mats.air_volume(f"ClubHaze{time}", 0.011 if night else 0.005,
                                                                                    color="#f4e8ff"), coll=C)
    air.hide_viewport = True
    sc.eevee.volumetric_end = 30.0
    return {}


def _dressing(C, rnd, time, glow):
    """Party clutter that fills the floor and the frame edges: confetti, balloon bunches, a lounge sofa by the entrance,
    a smoke machine, glow sticks, a neon palm on the left wall, a cash-free sign by the bar."""
    cols = [PINK, TEAL, VIOLET, MANGO, LIME, "#7fd3ff", "#fff6ea"]
    for k in range(320):                                  # confetti everywhere
        x, y = rnd.uniform(-7.5, 4.2), rnd.uniform(0.2, 10.2)
        z = 0.004 + (0.18 if x < -4.8 and 2.6 < y < 8.6 else 0.0)
        if -3.5 < x < 3.5 and 2.25 < y < 8.65:
            z = 0.102
        col = cols[k % len(cols)]
        geo.plane(f"Confetti{k}", 0.06, 0.035, loc=(x, y, z),
                  mat=mats.flat(f"Conf_{col}", col, rough=0.5), rot=(0, 0, rnd.uniform(0, 3.1)), coll=C)
    for k in range(6):
        col = (PINK, TEAL, LIME, MANGO, VIOLET, "#7fd3ff")[k]
        geo.cyl(f"GlowStick{k}", 0.008, 0.16, (rnd.uniform(-3.0, 2.5), rnd.uniform(0.5, 3.0), 0.01),
                mats.flat(f"Glow_{col}{time}", col, emission=col, estr=3.0 * glow), rot=(math.pi / 2, 0, rnd.uniform(0, 3)), segs=8,
                coll=C, origin="center")
    for b, (bx, by, bz) in enumerate(((-4.2, 9.9, 0.0), (3.9, 9.9, 0.0), (-4.7, 1.8, 0.0))):   # balloon bunches on weights
        geo.cyl(f"BalWeight{b}", 0.06, 0.08, (bx, by, bz), mats.flat("BalWeight", "#e2b84a", metal=0.8, rough=0.3), segs=12, coll=C)
        for k in range(5):
            a = k * 1.26 + b
            top = (bx + 0.22 * math.cos(a), by + 0.22 * math.sin(a), 2.0 + 0.25 * (k % 3))
            col = (PINK, "#fff6ea", MANGO, TEAL, VIOLET)[(k + b) % 5]
            geo.tube(f"BalStr{b}{k}", [(bx, by, bz + 0.08), (top[0], top[1], top[2] - 0.2)], 0.003, mats.flat("BalString", "#f4efe6"), C)
            bal = geo.sphere(f"Bal{b}{k}", 0.17, loc=top, mat=mats.flat(f"Bal_{col}", col, rough=0.15, spec=0.7, coat=0.6), segs=16,
                             rings=10, coll=C, )
            bal.scale = (1.0, 1.0, 1.2)
    for k, (x, y, col) in enumerate(((1.9, 3.6, PINK), (-2.2, 3.1, TEAL), (2.9, 7.9, MANGO))):   # loose balloons on the floor
        bal = geo.sphere(f"LooseBal{k}", 0.17, loc=(x, y, 0.27), mat=mats.flat(f"Bal_{col}", col, rough=0.15, spec=0.7, coat=0.6),
                         segs=16, rings=10, coll=C)
        bal.scale = (1.0, 1.0, 1.2)
        bal.rotation_euler = (0.6, 0.3 * k, 0)
    # on the floor in front of the dancer (medium / close foreground): glow sticks, two loose balloons
    for k in range(10):
        col = (PINK, TEAL, LIME, MANGO, VIOLET)[k % 5]
        geo.cyl(f"FloorStick{k}", 0.008, 0.16, (rnd.uniform(-0.9, 1.0), rnd.uniform(2.4, 3.9), 0.11),
                mats.flat(f"Glow_{col}{time}", col, emission=col, estr=0.3 + 3.0 * glow), rot=(math.pi / 2, 0, rnd.uniform(0, 3)),
                segs=8, coll=C, origin="center")
    for k, (x, y, col) in enumerate(((-0.95, 3.4, VIOLET), (1.15, 4.1, LIME))):
        bal = geo.sphere(f"FloorBal{k}", 0.17, loc=(x, y, 0.29), mat=mats.flat(f"Bal_{col}", col, rough=0.15, spec=0.7, coat=0.6),
                         segs=16, rings=10, coll=C)
        bal.scale = (1.0, 1.0, 1.2)
        bal.rotation_euler = (0.5, 0.4 * k, 0)
    # a lounge sofa + a low table by the entrance (the wide's left foreground)
    vel = mats.pbr("SofaVelvet", "cotton_jersey", tint="#3fb7a8", tint_amt=0.85, scale=0.35)
    geo.box("Sofa", (2.0, 0.8, 0.42), (-3.4, 0.55, 0.21), vel, bevel=0.06, coll=C)
    geo.box("SofaBack", (2.0, 0.22, 0.5), (-3.4, 0.2, 0.62), vel, bevel=0.08, coll=C)
    for s_ in (-1, 1):
        geo.box(f"SofaArm{s_}", (0.2, 0.8, 0.6), (-3.4 + s_ * 1.0, 0.55, 0.3), vel, bevel=0.07, coll=C)
    for k, col in enumerate((PINK, MANGO)):
        geo.box(f"Cushion{k}", (0.4, 0.14, 0.36), (-3.9 + k * 0.9, 0.38, 0.6), mats.pbr(f"Cush_{col}", "cotton_jersey", tint=col,
                                                                                         tint_amt=0.8, scale=0.3),
                bevel=0.05, rot=(0.25, 0, 0.2 * (k - 0.5)), coll=C)
    geo.cyl("LowTable", 0.38, 0.05, (-3.4, 1.45, 0.38), mats.flat("LowTableTop", "#f4efe6", rough=0.3), segs=28, coll=C)
    geo.cyl("LowTableLeg", 0.18, 0.38, (-3.4, 1.45, 0.0), mats.flat("Brass", "#e2b84a", rough=0.25, metal=1.0), r2=0.08, segs=20, coll=C)
    for q in range(2):
        ck = props.cocktail(f"LowDrink{q}", (TEAL, PINK)[q], C)
        ck.location = (-3.55 + 0.3 * q, 1.4 + 0.08 * q, 0.475)
    # a smoke machine on the riser, a neon palm on the left wall, a small sign on the bar end
    geo.box("SmokeMachine", (0.5, 0.35, 0.3), (-1.9, 11.2, 0.6), mats.flat("SmokeBox", "#2c2a32", rough=0.4, metal=0.3), bevel=0.03,
            coll=C)
    geo.cyl("SmokeNozzle", 0.04, 0.12, (-1.9, 10.98, 0.62), mats.flat("Chrome", "#d8dde4", rough=0.18, metal=1.0),
            rot=(math.pi / 2, 0, 0), segs=12, coll=C)
    neon = mats.flat(f"NeonPalm{time}", "#d8ffe0", emission="#5fe08a", estr=3.5 * glow + 0.4)
    px, py = -7.94, 9.6
    geo.tube("NeonTrunk", [(px, py, 1.4), (px, py + 0.1, 2.0), (px, py + 0.25, 2.7)], 0.02, neon, C)
    for k in range(5):
        a = math.pi * (0.1 + 0.2 * k)
        geo.tube(f"NeonFrond{k}", [(px, py + 0.25, 2.7), (px, py + 0.25 + 0.35 * math.cos(a), 2.85 + 0.25 * math.sin(a)),
                                   (px, py + 0.25 + 0.7 * math.cos(a), 2.7 + 0.15 * math.sin(a))], 0.02, neon, C)
    kit.sign_board("BarEndSign", (4.9, 2.22, 1.12), ["DRINKS 2 FOR 1", "TIL 11"], w=0.62, h=0.32, bg="#2b2235", fg="#ffd05a", coll=C,
                   posts=False, sizes=[0.06, 0.05])


def _floor_back(C, time, glow):
    """What the medium and close see behind the dancer: front-of-house speakers on tripods, high-tops with drinks between
    the floor and the riser, uplight cans along the riser, promo standees, LED bars + two video panels on the back wall."""
    chrome = mats.flat("Chrome", "#d8dde4", rough=0.18, metal=1.0)
    spk = mats.painted("SpeakerBox", "#1e1b24", var=0.05, rough=0.6)
    for s_ in (-1, 1):
        x = s_ * 3.05
        for q in range(3):
            a = q * 2.09
            geo.cyl(f"FohLeg{s_}{q}", 0.015, 1.4, (x + 0.35 * math.cos(a), 9.1 + 0.35 * math.sin(a), 0.0), chrome,
                    rot=(-0.24 * math.sin(a), 0.24 * math.cos(a), 0), segs=6, coll=C)
        geo.box(f"Foh{s_}", (0.55, 0.45, 0.85), (x, 9.1, 1.85), spk, bevel=0.02, coll=C)
        for q, (r, z) in enumerate(((0.18, 1.72), (0.07, 2.12))):
            geo.cyl(f"FohCone{s_}{q}", r, 0.02, (x, 8.87, z), mats.flat("Cone", "#2c2a32", rough=0.7), rot=(math.pi / 2, 0, 0), segs=20,
                    coll=C, origin="center")
    for k, x in enumerate((-1.9, 1.9)):                      # high-tops behind the floor
        geo.cyl(f"BackTop{k}", 0.32, 0.04, (x, 9.55, 1.05), mats.flat("HiTopTop", "#f4efe6", rough=0.3), segs=24, coll=C)
        geo.cyl(f"BackTopLeg{k}", 0.035, 1.05, (x, 9.55, 0.0), chrome, segs=10, coll=C)
        geo.cyl(f"BackTopFoot{k}", 0.22, 0.03, (x, 9.55, 0.0), chrome, segs=20, coll=C)
        for q in range(2):
            ck = props.cocktail(f"BackDrink{k}{q}", (PINK, TEAL, MANGO, LIME)[k * 2 + q], C)
            ck.location = (x - 0.1 + 0.2 * q, 9.5 + 0.06 * q, 1.135)
        if time != "day":
            props.stool(f"BackStool{k}", (x + 0.45 * (1 if k else -1), 9.6, 0.0), coll=C, h=0.7)
    for k in range(7):                                       # uplight cans on the riser front
        x = -3.6 + k * 1.2
        col = (PINK, TEAL, VIOLET, MANGO, VIOLET, TEAL, PINK)[k]
        geo.cyl(f"UpCan{k}", 0.09, 0.2, (x, 10.25, 0.0), mats.flat("CanBody", "#24212b", metal=0.4, rough=0.4), segs=14, coll=C)
        geo.cyl(f"UpLens{k}", 0.075, 0.01, (x, 10.25, 0.2), mats.flat(f"Lens_{col}{time}", col, emission=col, estr=0.2 + 3.0 * glow),
                segs=14, coll=C)
    for k, (x, a, b, col) in enumerate(((-2.75, "DJ LULU", "KAY", PINK), (2.75, "FOAM", "FRIDAY", TEAL))):   # promo standees
        geo.box(f"Standee{k}", (0.9, 0.04, 1.6), (x, 9.95, 0.82), mats.flat(f"Standee_{col}", col, rough=0.7), rot=(0.08, 0, 0), coll=C)
        geo.sphere(f"StandeeHead{k}", 0.22, loc=(x, 9.92, 1.35), mat=mats.flat("StandeeFace", "#ffd9b8", rough=0.7), scale=(1, 0.15, 1),
                   segs=16, rings=8, coll=C)
        geo.sphere(f"StandeeShades{k}", 0.1, loc=(x, 9.88, 1.38), mat=mats.flat("Shades", "#2a2238", rough=0.1), scale=(1.6, 0.2, 0.5),
                   segs=12, rings=6, coll=C)
        _txt(f"StandeeA{k}", a, 0.13, (x, 9.91, 0.85), (math.pi / 2 + 0.08, 0, 0), mats.flat("StandeeInk", "#fff6ea"), C)
        _txt(f"StandeeB{k}", b, 0.13, (x, 9.91, 0.65), (math.pi / 2 + 0.08, 0, 0), mats.flat("StandeeInk2", "#24172a"), C)
        geo.box(f"StandeeFoot{k}", (0.5, 0.3, 0.03), (x, 10.05, 0.015), mats.flat("StandeeFoot", "#2a2730"), coll=C)
    # back wall: vertical LED bars + two video panels with a sunset graphic
    for s_ in (-1, 1):
        for k in range(5):
            x = s_ * (4.3 + k * 0.55)
            col = (PINK, VIOLET, TEAL, VIOLET, PINK)[k]
            geo.box(f"LedBar{s_}{k}", (0.08, 0.04, 2.6), (x, 13.97, 2.4), mats.flat(f"LedBar_{col}{time}", col, emission=col,
                                                                                      estr=0.3 + 2.5 * glow), coll=C)
        geo.box(f"Video{s_}", (1.7, 0.06, 1.0), (s_ * 5.4, 13.93, 3.95), mats.flat("VideoFrame", "#1a1520", rough=0.3), coll=C)
        for k, col in enumerate(("#ffb347", "#ff7fa6", "#b98cff")):
            geo.box(f"VideoBand{s_}{k}", (1.6, 0.02, 0.3), (s_ * 5.4, 13.9, 4.25 - k * 0.3),
                    mats.flat(f"Video_{col}{time}", col, emission=col, estr=0.2 + 1.6 * glow), coll=C)
        geo.cyl(f"VideoSun{s_}", 0.22, 0.02, (s_ * 5.4, 13.88, 4.0), mats.flat(f"VideoSun{time}", "#fff0b0", emission="#fff0b0",
                                                                               estr=0.3 + 2.0 * glow), rot=(math.pi / 2, 0, 0), segs=20,
                coll=C, origin="center")


def _cleaning(C):
    """Day: the club is closed and being cleaned: stools upside down on the high-tops, a mop in a bucket on the floor,
    a stepladder under the truss, a work light on a stand."""
    for k, (x, y) in enumerate(((-2.0, 1.4), (2.6, 1.0), (-1.9, 9.55), (1.9, 9.55))):
        for q in range(2):
            st = geo.empty(f"UpStool{k}{q}", (x - 0.12 + 0.24 * q, y, 1.07 + 0.78), C)
            parts = [geo.cyl(f"UpStoolSeat{k}{q}", 0.17, 0.07, (0, 0, -0.07), mats.painted("StoolSeat", "#ff6f91", var=0.05), segs=18,
                             coll=C),
                     geo.cyl(f"UpStoolPost{k}{q}", 0.025, 0.7, (0, 0, 0.0), mats.flat("StoolSteel", "#c9ccd3", rough=0.3, metal=0.9), segs=8,
                             coll=C)]
            for p_ in parts:
                p_.parent = st
            st.rotation_euler = (math.pi, 0.15 * (q - 0.5), 0)
    bucket = mats.flat("MopBucket", "#ffd05a", rough=0.4)
    geo.cyl("MopBucket", 0.2, 0.3, (-1.0, 6.2, 0.1), bucket, r2=0.23, segs=18, coll=C)
    geo.cyl("MopWater", 0.21, 0.01, (-1.0, 6.2, 0.36), mats.flat("MopWater", "#9ad0d8", rough=0.1), segs=18, coll=C)
    geo.cyl("MopStick", 0.015, 1.4, (-1.0, 6.2, 0.22), mats.flat("MopStick", "#5ec8c0"), rot=(0.25, -0.15, 0), segs=8, coll=C)
    alu = mats.flat("Alu", "#c9ccd3", rough=0.35, metal=0.8)
    for s_ in (-1, 1):
        geo.box(f"Ladder{s_}", (0.05, 0.08, 2.6), (1.25 + s_ * 0.25, 7.3, 1.3), alu, rot=(0.12, 0, 0), coll=C)
        geo.box(f"LadderB{s_}", (0.05, 0.08, 2.6), (1.25 + s_ * 0.25, 7.9, 1.3), alu, rot=(-0.12, 0, 0), coll=C)
    for k in range(6):
        geo.box(f"Rung{k}", (0.5, 0.06, 0.03), (1.25, 7.32 + k * 0.03, 0.35 + k * 0.38), alu, coll=C)
    geo.box("LadderTop", (0.6, 0.5, 0.06), (1.25, 7.6, 2.6), mats.flat("LadderTop", "#ff8a3d", rough=0.5), coll=C)
    for q in range(3):                                         # a work light on a tripod
        a = q * 2.09
        geo.cyl(f"WorkLeg{q}", 0.012, 1.7, (-3.2 + 0.3 * math.cos(a), 9.3 + 0.3 * math.sin(a), 0.0), mats.flat("WorkLeg", "#ffd05a"),
                rot=(-0.17 * math.sin(a), 0.17 * math.cos(a), 0), segs=6, coll=C)
    geo.box("WorkLamp", (0.35, 0.15, 0.28), (-3.2, 9.3, 1.85), mats.flat("WorkLamp", "#ffd05a", rough=0.4), rot=(0.4, 0, 0.5), coll=C)
    geo.box("WorkLens", (0.3, 0.02, 0.22), (-3.17, 9.22, 1.83), mats.flat("WorkLens", "#ffffff", emission="#ffffff", estr=8.0),
            rot=(0.4, 0, 0.5), coll=C)
    _spot("WorkBeam", (-3.15, 9.2, 1.85), (0.0, 5.0, 0.0), 900, (1.0, 0.97, 0.92), size=1.2, blend=0.5, C=C)
