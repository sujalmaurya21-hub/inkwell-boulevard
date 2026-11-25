# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Mr Miro
"""The lobby of the Coral Crown hotel (ours), art deco: a terrazzo floor with a brass-and-pastel inlaid star, a curved
reception desk with a bell, a guest book and key cubbies behind, our own name in brass letters with a sunburst, a lift
with a floor dial, potted palms in brass urns, ceiling fans in a coffered ceiling, stepped deco wall lamps, velvet club
chairs round a table, a brass luggage cart with suitcases, tall windows on the left wall to the sunny street.
Room x in [-5, 5], y in [0, 9], ceiling 3.8; the cameras look toward +Y. Made-up words only."""
import math
import random

import bpy

import core
import geo
import kit
import mats
import props
import setkit

W0, W1, D, H = -5.0, 5.0, 9.0, 3.8
DX, DY, DR = -0.9, 8.1, 2.1                  # the curved desk: centre, radius (it bulges toward -Y)
LX = 3.3                                     # the lift (back wall)
SUN = {"day": (-0.75, -0.45, 0.48), "golden": (-0.9, -0.3, 0.2)}
MAIN = "desk_front"
SPOTS = {
    "desk_front": dict(loc=(0.2, 5.0, 0.0), yaw=0.2, kind="stand"),          # a guest at the desk, turned to the camera
    "clerk": dict(loc=(-0.9, 7.55, 0.0), yaw=0.0, kind="stand"),             # behind the curved desk
    "lift_wait": dict(loc=(LX, 7.7, 0.0), yaw=math.pi, kind="stand"),        # waiting at the lift (facing it)
    "lift_out": dict(loc=(LX, 8.5, 0.0), yaw=0.0, kind="walk_out", to=(0.2, 4.0, 0.0)),
    "armchair_sit": dict(loc=(-3.35, 3.2, 0.45), yaw=-math.pi / 2 + 0.3, kind="sit"),
    "luggage_cart": dict(loc=(-2.2, 5.55, 0.0), yaw=0.4, kind="stand"),      # the bellhop by the cart
    "window": dict(loc=(-4.0, 5.6, 0.0), yaw=-math.pi / 2, kind="stand"),
    "walk_in": dict(loc=(-6.2, 1.3, 0.0), yaw=math.pi / 2, kind="walk_in", to=(0.2, 5.0, 0.0)),
}
CAMS = {
    "wide": ((2.6, 1.0, 1.8), (0.0, 7.5, -0.7), 29),
    "medium": ((1.0, 2.55, 1.32), (0.2, 5.0, 0.92), 40),
    "close": ((0.65, 3.55, 1.27), (0.2, 5.0, 0.96), 50),
}
FONT = "Bungee-Regular.ttf"


# ------------------------------------------------------------------ small helpers (own module, no shared edits)
def _f(color, rough=0.6, metal=0.0, **kw):
    return mats.flat(f"HL_{color}_{rough}_{metal}", color, rough=rough, metal=metal, **kw)


def _p(color, var=0.06, **kw):
    return mats.painted(f"HLp_{color}_{var}", color, var=var, **kw)


def _glow(color, estr, tag=""):
    return mats.flat(f"HLE_{color}_{estr}{tag}", color, emission=color, estr=estr)


_ROT = {"-y": (math.pi / 2, 0, 0), "+y": (math.pi / 2, 0, math.pi), "+x": (math.pi / 2, 0, math.pi / 2),
        "-x": (math.pi / 2, 0, -math.pi / 2), "up": (0, 0, 0)}


def _txt(C, name, s, size, loc, face="-y", color="#24172a", font=FONT, mat=None, extrude=0.0):
    return geo.text(name, s, size=size, loc=loc, rot=_ROT[face], mat=mat or _f(color, 0.5), font=kit.font(font),
                    extrude=extrude, coll=C)


def _pl(C, name, loc, energy=60, color=(1.0, 0.85, 0.6), radius=0.15, shadow=False):
    ob = setkit.point_light(name, loc, energy=energy, color=color, radius=radius, coll=C)
    ob.data.use_shadow = shadow
    return ob


def _area(C, name, loc, size, energy, color=(1.0, 0.95, 0.86), rot=(0, 0, 0)):
    lt = bpy.data.lights.new(name, "AREA")
    lt.energy = energy
    lt.shape = "RECTANGLE"
    lt.size, lt.size_y = size
    lt.color = color
    ob = bpy.data.objects.new(name, lt)
    ob.location = loc
    ob.rotation_euler = rot
    C.objects.link(ob)
    return ob


def _spot(C, name, loc, target, energy, color, size=0.6, blend=0.2, soft=0.05):
    sp = bpy.data.lights.new(name, "SPOT")
    sp.energy = energy
    sp.color = color
    sp.spot_size = size
    sp.spot_blend = blend
    sp.shadow_soft_size = soft
    ob = bpy.data.objects.new(name, sp)
    ob.location = loc
    C.objects.link(ob)
    core.look_at(ob, target)
    return ob


def _arc_box(C, name, cx, cy, r, a0, a1, n, size_r, h, z0, mat, rr=0.0):
    """n boxes along an arc (angles in radians), each size_r deep (radially), h tall, from z0."""
    for k in range(n):
        a = a0 + (a1 - a0) * (k + 0.5) / n
        seg = 2 * r * math.sin((a1 - a0) / n / 2) + 0.02
        x, y = cx + (r + rr) * math.cos(a), cy + (r + rr) * math.sin(a)
        geo.box(f"{name}{k}", (seg, size_r, h), (x, y, z0 + h / 2), mat, rot=(0, 0, a - math.pi / 2), coll=C)


def sconce(C, name, loc, face="-y", on=1.0):
    """A stepped deco wall lamp: brass ziggurat with frosted glowing glass."""
    x, y, z = loc
    n = {"-y": (0, -1), "+x": (1, 0), "-x": (-1, 0)}[face]
    brass = _f("#d9b24a", 0.3, 0.9)
    glass = _glow("#fff0d6", 3.0 * on, "sc") if on > 0 else _f("#fff0d6", 0.3)
    along = (1, 0) if face == "-y" else (0, 1)
    for k, (w, hh, dz) in enumerate(((0.36, 0.06, -0.2), (0.28, 0.32, 0.0), (0.2, 0.08, 0.2), (0.12, 0.08, 0.28))):
        sz = (w, 0.1, hh) if face == "-y" else (0.1, w, hh)
        geo.box(f"{name}_b{k}", sz, (x + n[0] * 0.05, y + n[1] * 0.05, z + dz), brass if k != 1 else glass, coll=C)
    for k in (-1, 1):
        sz = (0.015, 0.11, 0.3) if face == "-y" else (0.11, 0.015, 0.3)
        geo.box(f"{name}_r{k}", sz, (x + n[0] * 0.06 + along[0] * k * 0.07, y + n[1] * 0.06 + along[1] * k * 0.07, z), brass, coll=C)


def club_chair(C, name, loc, yaw, color):
    root = geo.empty(name, loc, C)
    vel = mats.painted(f"HL_Vel_{color}", color, var=0.12, rough=0.9, bump=0.08)
    ps = [geo.box(f"{name}_seat", (0.62, 0.62, 0.22), (0, -0.04, 0.34), vel, bevel=0.06, coll=C),
          geo.box(f"{name}_base", (0.86, 0.8, 0.26), (0, 0, 0.17), vel, bevel=0.08, coll=C),
          geo.box(f"{name}_back", (0.86, 0.2, 0.62), (0, 0.32, 0.62), vel, bevel=0.09, coll=C)]
    for s in (-1, 1):
        ps.append(geo.box(f"{name}_arm{s}", (0.18, 0.8, 0.52), (s * 0.36, 0, 0.42), vel, bevel=0.08, coll=C))
    for sx in (-1, 1):
        for sy in (-1, 1):
            ps.append(geo.cyl(f"{name}_leg{sx}{sy}", 0.025, 0.05, (sx * 0.34, sy * 0.3, 0.0), _f("#d9b24a", 0.3, 0.9), segs=8,
                              coll=C))
    for p in ps:
        p.parent = root
    root.rotation_euler = (0, 0, yaw)       # yaw 0: the chair faces -Y


def potted_palm(C, name, loc, seed=1, h=2.2):
    x, y, z = loc
    brass = _f("#d9b24a", 0.3, 0.9)
    geo.cyl(f"{name}_urn", 0.22, 0.55, (x, y, z), brass, r2=0.32, segs=24, coll=C)
    geo.cyl(f"{name}_band", 0.335, 0.05, (x, y, z + 0.5), _f("#1f5f58", 0.4), segs=24, coll=C)
    geo.cyl(f"{name}_soil", 0.3, 0.02, (x, y, z + 0.53), _p("#5a3d26", 0.15), segs=20, coll=C)
    kit.palm(f"{name}_palm", (x, y, z + 0.5), h=h, lean=(0.1, 0.05), seed=seed, fronds=9, frond_len=1.1, coll=C)


def build(sc, time="day"):
    C = geo.collection("Set")
    rnd = random.Random(23)
    night = time == "night"
    golden = time == "golden"
    brass = _f("#d9b24a", 0.28, 0.9)
    # ---------------------------------------------------------------- terrazzo floor with an inlaid star
    terr = mats.pbr("HL_Terrazzo", "terrazzo_tiles", tint="#f4e6d6", tint_amt=0.45, scale=1.4)
    geo.box("Floor", (W1 - W0 + 0.4, D + 0.4, 0.1), (0, D / 2, -0.05), terr, coll=C)
    border = mats.pbr("HL_TerrBorder", "terrazzo_tiles", tint="#1f5f58", tint_amt=0.7, scale=1.0)
    for nm, sz, loc in (("BorderB", (W1 - W0, 0.5, 0.004), (0, D - 0.45, 0.002)), ("BorderL", (0.5, D, 0.004), (W0 + 0.45, D / 2, 0.002)),
                        ("BorderR", (0.5, D, 0.004), (W1 - 0.45, D / 2, 0.002))):
        geo.box(nm, sz, loc, border, coll=C)
    for nm, sz, loc in (("StripB", (W1 - W0 - 1.4, 0.03, 0.005), (0, D - 0.75, 0.003)),
                        ("StripL", (0.03, D - 0.9, 0.005), (W0 + 0.75, D / 2 - 0.3, 0.003)),
                        ("StripR", (0.03, D - 0.9, 0.005), (W1 - 0.75, D / 2 - 0.3, 0.003))):
        geo.box(nm, sz, loc, brass, coll=C)
    SX, SY = 0.0, 3.1                         # the inlaid star medallion
    for k, (r, col) in enumerate(((1.7, "#1f5f58"), (1.6, "#f4e6d6"), (1.3, "#ff8fa3"), (1.2, "#f4e6d6"), (0.45, "#1f5f58"))):
        geo.cyl(f"Med{k}", r, 0.004 + 0.001 * k, (SX, SY, 0.0), mats.pbr(f"HL_Terr_{col}", "terrazzo_tiles", tint=col, tint_amt=0.6,
                                                                       scale=1.0), segs=64, coll=C)
    for k in range(16):
        a = k * math.pi / 8
        L = 1.2 if k % 2 == 0 else 0.8
        geo.box(f"Ray{k}", (L, 0.035 if k % 2 == 0 else 0.025, 0.008), (SX + math.cos(a) * (0.45 + L / 2), SY + math.sin(a) * (0.45 + L / 2), 0.004),
                brass, rot=(0, 0, a), coll=C)
    for k in range(8):                        # pastel star points
        a = k * math.pi / 4 + math.pi / 8
        geo.cyl(f"StarPt{k}", 0.16, 0.009, (SX + math.cos(a) * 0.95, SY + math.sin(a) * 0.95, 0.0),
                _f(("#5ec8c0", "#ffd05a")[k % 2], 0.4), segs=3, rot=(0, 0, a), coll=C)
    # ---------------------------------------------------------------- walls: peach plaster, teal marble wainscot, pilasters
    wall = mats.pbr("HL_Wall", "plastered_wall_04", tint="#f7dccb", tint_amt=0.8, scale=2.5)
    marble = mats.painted("HL_Marble", "#1f5f58", var=0.18, scale=2.0, detail_scale=12, rough=0.25, bump=0.02, base2="#4f9a8f")
    WY0, WY1 = 2.6, 7.4                       # the tall windows on the left wall (two openings)
    geo.box("WallBack", (W1 - W0 + 0.4, 0.2, H), (0, D + 0.1, H / 2), wall, coll=C)
    geo.box("WallR", (0.2, D + 0.4, H), (W1 + 0.1, D / 2, H / 2), wall, coll=C)
    geo.box("WallF", (W1 - W0 + 0.4, 0.2, H), (0, -0.1, H / 2), wall, coll=C)
    wins = ((2.7, 4.3), (5.4, 7.0))
    edges = [(-0.2, 0.6), (1.9, wins[0][0]), (wins[0][1], wins[1][0]), (wins[1][1], D + 0.2)]
    for k, (a, b) in enumerate(edges):
        geo.box(f"WL{k}", (0.2, b - a, H), (W0 - 0.1, (a + b) / 2, H / 2), wall, coll=C)
    for k, (a, b) in enumerate(wins):
        geo.box(f"WLlow{k}", (0.2, b - a, 0.6), (W0 - 0.1, (a + b) / 2, 0.3), wall, coll=C)
        geo.box(f"WLtop{k}", (0.2, b - a, 0.5), (W0 - 0.1, (a + b) / 2, H - 0.25), wall, coll=C)
    geo.box("WLdoorTop", (0.2, 1.3, H - 2.5), (W0 - 0.1, 1.25, 2.5 + (H - 2.5) / 2), wall, coll=C)
    for nm, sz, loc in (("WainB", (W1 - W0, 0.04, 1.0), (0, D - 0.02, 0.5)), ("WainR", (0.04, D, 1.0), (W1 - 0.02, D / 2, 0.5))):
        geo.box(nm, sz, loc, marble, coll=C)
    geo.box("WainL", (0.04, D, 0.6), (W0 + 0.02, D / 2, 0.3), marble, coll=C)
    for nm, sz, loc in (("CapB", (W1 - W0, 0.07, 0.05), (0, D - 0.04, 1.02)), ("CapR", (0.07, D, 0.05), (W1 - 0.04, D / 2, 1.02)),
                        ("CapL", (0.07, D, 0.05), (W0 + 0.04, D / 2, 0.62))):
        geo.box(nm, sz, loc, brass, coll=C)
    crown = _p("#fbf3e6", 0.03)
    for nm, sz, loc in (("CrownB", (W1 - W0, 0.16, 0.22), (0, D - 0.08, H - 0.11)), ("CrownR", (0.16, D, 0.22), (W1 - 0.08, D / 2, H - 0.11)),
                        ("CrownL", (0.16, D, 0.22), (W0 + 0.08, D / 2, H - 0.11))):
        geo.box(nm, sz, loc, crown, coll=C)
        geo.box(nm + "b", (sz[0] + (0.02 if sz[0] < 1 else 0), sz[1] + (0.02 if sz[1] < 1 else 0), 0.04), (loc[0], loc[1], H - 0.25),
                _f("#ff8fa3", 0.5), coll=C)
    for k, x in enumerate((-4.2, 4.2)):      # fluted pilasters on the back wall
        geo.box(f"Pil{k}", (0.5, 0.12, H), (x, D - 0.06, H / 2), crown, coll=C)
        for j in range(3):
            geo.box(f"PilF{k}{j}", (0.05, 0.14, H - 0.6), (x - 0.14 + j * 0.14, D - 0.06, H / 2), _p("#f0e2cf", 0.03), coll=C)
    # ---------------------------------------------------------------- coffered ceiling, cove light, fans
    geo.box("Ceiling", (W1 - W0 + 0.4, D + 0.4, 0.1), (0, D / 2, H + 0.05), _p("#fbf3e6", 0.03), coll=C)
    beam = _p("#f3e3d0", 0.04)
    for k in range(1, 4):
        geo.box(f"BeamX{k}", (W1 - W0, 0.25, 0.28), (0, k * D / 4, H - 0.14), beam, coll=C)
    for k in range(1, 3):
        geo.box(f"BeamY{k}", (0.25, D, 0.28), (W0 + k * (W1 - W0) / 3, D / 2, H - 0.14), beam, coll=C)
    cove = _glow("#ffe6c4", 1.6 if night else 0.5, "cove")
    flush = _glow("#fff0d6", 4.0 if night else 0.8, "flush")
    fan_at = {(1, 1), (0, 2), (2, 3)}
    import ambient
    for i in range(3):
        for j in range(4):
            cx, cy = W0 + (i + 0.5) * (W1 - W0) / 3, (j + 0.5) * D / 4
            cw, ch = (W1 - W0) / 3 - 0.25, D / 4 - 0.25
            geo.box(f"Coffer{i}{j}", (cw, ch, 0.02), (cx, cy, H - 0.01), _p("#f6cfc4", 0.05), coll=C)
            for s in (-1, 1):                   # a glowing cove strip round each coffer
                geo.box(f"CoveX{i}{j}{s}", (cw - 0.1, 0.05, 0.02), (cx, cy + s * (ch / 2 - 0.08), H - 0.03), cove, coll=C)
                geo.box(f"CoveY{i}{j}{s}", (0.05, ch - 0.1, 0.02), (cx + s * (cw / 2 - 0.08), cy, H - 0.03), cove, coll=C)
            geo.cyl(f"Rose{i}{j}", 0.55, 0.02, (cx, cy, H - 0.05), _f("#ff8fa3", 0.5), segs=40, coll=C)
            geo.cyl(f"RoseIn{i}{j}", 0.47, 0.025, (cx, cy, H - 0.055), _p("#fbf3e6", 0.03), segs=40, coll=C)
            if (i, j) in fan_at:
                fan = props.cc0("ceiling_fan", (cx, cy, H - 0.06), coll=C)
                if fan is not None:
                    ambient.spin(fan, "Z", speed=0.2 + 0.03 * j)
            else:                               # a deco flush light: brass ring, frosted glowing glass
                geo.cyl(f"Flush{i}{j}", 0.24, 0.05, (cx, cy, H - 0.1), brass, segs=32, coll=C)
                geo.cyl(f"FlushG{i}{j}", 0.2, 0.06, (cx, cy, H - 0.115), flush, segs=32, coll=C)
                geo.cyl(f"FlushT{i}{j}", 0.05, 0.05, (cx, cy, H - 0.16), brass, segs=12, coll=C)
    # ---------------------------------------------------------------- outside the left windows: the sunny street
    geo.box("OutWalk", (4.0, 30, 0.1), (W0 - 2.2, 4.0, -0.05), mats.pbr("HL_Walk", "concrete_pavement", tint="#e9d6c4", tint_amt=0.4,
                                                                         scale=2.0), coll=C)
    geo.box("OutRoad", (9.0, 30, 0.1), (W0 - 8.7, 4.0, -0.08), mats.pbr("HL_Asph", "asphalt_02", tint="#7a7a80", tint_amt=0.3, scale=3),
            coll=C)
    AX = W0 - 13.5
    geo.box("Across", (1.0, 30, 10.0), (AX, 4.0, 5.0), mats.pbr("HL_Across", "white_stucco_02", tint="#bfe2dc", tint_amt=0.85, scale=3.0),
            coll=C)
    for r in range(3):
        for k in range(9):
            geo.box(f"AcrWin{r}_{k}", (0.1, 1.1, 1.3), (AX + 0.55, -6 + k * 2.6, 2.0 + r * 3.0),
                    _glow("#ffcf8a", 2.0, "acr") if night and (r + k) % 3 == 0 else _f("#2b4b66", 0.08, spec=0.8), coll=C)
    for k in range(9):
        geo.box(f"AcrAwn{k}", (1.2, 1.4, 0.05), (AX + 1.1, -6 + k * 2.6, 3.0), _f(("#ff8fa3", "#fbf6ec", "#ffd05a")[k % 3], 0.6),
                rot=(0, 0.35, 0), coll=C)
    for k, y in enumerate((0.5, 6.0, 11.0)):
        kit.palm(f"OutPalm{k}", (W0 - 3.2, y, 0.0), h=7.0 + k * 0.5, lean=(-0.3, 0.2), seed=31 + k, coll=C)
    kit.car("OutCar", (W0 - 7.0, 4.5, 0.0), math.pi / 2, "#ff8fa3", "convertible", C)
    kit.car("OutCar2", (W0 - 10.5, 9.0, 0.0), -math.pi / 2, "#7fd3c7", "sedan", C)
    if not night:
        _area(C, "StreetBounce", (W0 - 5.0, 4.0, 4.0), (6.0, 14.0), 3000 if time == "day" else 1800,
              (1.0, 0.95, 0.85) if time == "day" else (1.0, 0.75, 0.55), rot=(0, math.pi / 2, 0))
    else:
        kit.lamp_post("OutLamp", (W0 - 3.6, 4.0, 0.0), h=4.6, coll=C, arm=0.8, yaw=0.0)
        _pl(C, "OutLampL", (W0 - 3.0, 4.0, 4.4), energy=400, color=(1.0, 0.75, 0.45), radius=0.3)
    # the windows: deco frames with a sunburst top, sheer curtains, a glass entrance door at the front
    glass = mats.flat("HL_WinGlass", "#d8eef2", rough=0.03, spec=0.8, alpha=0.15)
    for k, (a, b) in enumerate(wins):
        g = geo.box(f"WinGlass{k}", (0.02, b - a, H - 1.1), (W0 - 0.1, (a + b) / 2, 0.6 + (H - 1.1) / 2), glass, coll=C)
        g.visible_shadow = False
        c = (a + b) / 2
        for j in range(3):
            geo.box(f"WinMull{k}{j}", (0.08, 0.05, H - 1.1), (W0 - 0.1, a + (j + 1) * (b - a) / 4, 0.6 + (H - 1.1) / 2), brass, coll=C)
        for z in (1.6, 2.6):
            geo.box(f"WinTran{k}{z}", (0.08, b - a, 0.05), (W0 - 0.1, c, z), brass, coll=C)
        for j in range(7):
            ang = math.pi * (j + 0.5) / 7
            geo.box(f"WinSun{k}{j}", (0.06, 0.035, 0.55), (W0 - 0.1, c + math.cos(ang) * 0.3, 2.65 + math.sin(ang) * 0.3), brass,
                    rot=(ang - math.pi / 2, 0, 0), coll=C)
        geo.box(f"WinSill{k}", (0.3, b - a + 0.1, 0.06), (W0 + 0.05, c, 0.62), crown, coll=C)
        for s in (-1, 1):
            geo.box(f"Curtain{k}{s}", (0.08, 0.45, H - 0.7), (W0 + 0.15, c + s * ((b - a) / 2 + 0.05), (H - 0.7) / 2 + 0.3),
                    mats.pbr("HL_Curtain", "rough_linen", tint="#ff9fb0", tint_amt=0.75, scale=0.6), coll=C)
        geo.box(f"CurtRod{k}", (0.05, b - a + 1.2, 0.05), (W0 + 0.15, c, H - 0.35), brass, coll=C)
    gd = geo.box("DoorGlass", (0.03, 1.2, 2.4), (W0 - 0.1, 1.25, 1.2), glass, coll=C)
    gd.visible_shadow = False
    for nm, sz, loc in (("DoorFrA", (0.2, 0.08, 2.5), (W0 - 0.1, 0.62, 1.25)), ("DoorFrB", (0.2, 0.08, 2.5), (W0 - 0.1, 1.88, 1.25)),
                        ("DoorFrM", (0.2, 0.05, 2.4), (W0 - 0.1, 1.25, 1.2)), ("DoorFrT", (0.2, 1.3, 0.08), (W0 - 0.1, 1.25, 2.48))):
        geo.box(nm, sz, loc, brass, coll=C)
    for s in (-1, 1):
        geo.box(f"DoorPush{s}", (0.05, 0.04, 0.5), (W0 + 0.02, 1.25 + s * 0.1, 1.1), brass, coll=C)
    # ---------------------------------------------------------------- the curved reception desk
    a0, a1 = math.radians(195), math.radians(345)
    front = _p("#ff9fb0", 0.05)
    _arc_box(C, "DeskF", DX, DY, DR, a0, a1, 18, 0.12, 1.0, 0.08, front)
    _arc_box(C, "DeskKick", DX, DY, DR, a0, a1, 18, 0.1, 0.1, 0.0, marble, rr=-0.04)
    _arc_box(C, "DeskTop", DX, DY, DR, a0, a1, 18, 0.55, 0.06, 1.08, marble, rr=0.15)
    for z in (0.35, 0.65, 0.95):
        _arc_box(C, f"DeskBand{z}", DX, DY, DR, a0, a1, 18, 0.03, 0.035, z, brass, rr=-0.075)
    for k in range(17):                       # vertical brass flutes on the front
        a = a0 + (a1 - a0) * (k + 1) / 18
        geo.box(f"DeskFlute{k}", (0.03, 0.03, 0.9), (DX + (DR - 0.08) * math.cos(a), DY + (DR - 0.08) * math.sin(a), 0.55), brass,
                rot=(0, 0, a - math.pi / 2), coll=C)
    _arc_box(C, "DeskInner", DX, DY, DR - 0.5, a0, a1, 14, 0.06, 0.95, 0.0, _p("#8a5a3c", 0.06))
    kit.sign_board("DeskSign", (DX, DY - DR - 0.07, 0.75), ["RECEPTION"], w=1.1, h=0.2, bg="#1f5f58", fg="#ffd05a", coll=C,
                   posts=False, sizes=[0.12])
    top = 1.14
    bx, by = DX + 0.85, DY - DR + 0.35                    # the bell on the right end of the counter
    geo.cyl("BellBase", 0.06, 0.018, (bx, by, top), _f("#1d1418", 0.4), segs=20, coll=C)
    geo.sphere("BellDome", 0.055, loc=(bx, by, top + 0.02), mat=_f("#e9d38a", 0.15, 1.0), scale=(1, 1, 0.7), segs=20, rings=10, coll=C)
    geo.cyl("BellBtn", 0.01, 0.03, (bx, by, top + 0.05), _f("#e9d38a", 0.15, 1.0), segs=8, coll=C)
    geo.box("GuestBook", (0.42, 0.3, 0.035), (DX - 0.3, DY - DR + 0.3, top + 0.018), _f("#7a1f2c", 0.5), rot=(0, 0, 0.1), coll=C)
    geo.box("GuestBookP", (0.4, 0.28, 0.01), (DX - 0.3, DY - DR + 0.3, top + 0.04), _f("#fbf6ea", 0.7), rot=(0, 0, 0.1), coll=C)
    geo.box("GuestBookSp", (0.01, 0.29, 0.012), (DX - 0.3, DY - DR + 0.3, top + 0.045), _f("#7a1f2c", 0.5), rot=(0, 0, 0.1), coll=C)
    geo.cyl("Pen", 0.006, 0.16, (DX - 0.05, DY - DR + 0.35, top + 0.03), _f("#1d1418", 0.3), rot=(0, math.pi / 2, 0.5), segs=6, coll=C)
    geo.box("KeyOnDesk", (0.05, 0.1, 0.008), (DX + 0.4, DY - DR + 0.3, top + 0.005), brass, rot=(0, 0, 0.6), coll=C)
    lamp_on = night or golden
    for k, lx in enumerate((DX - 1.2, DX + 1.25)):          # deco desk lamps (green glass shades)
        ly = DY - DR * 0.72 + 0.25
        geo.cyl(f"DLampBase{k}", 0.07, 0.03, (lx, ly, top), brass, segs=16, coll=C)
        geo.cyl(f"DLampStem{k}", 0.012, 0.32, (lx, ly, top), brass, segs=8, coll=C)
        geo.sphere(f"DLampShade{k}", 0.13, loc=(lx, ly, top + 0.36), mat=_glow("#7fd8b0", 1.5, "dl") if lamp_on else _f("#3f9f78", 0.2),
                   scale=(1, 1, 0.55), segs=20, rings=10, coll=C)
        if lamp_on:
            _pl(C, f"DLampL{k}", (lx, ly - 0.1, top + 0.25), energy=30 if night else 10, color=(1.0, 0.85, 0.6), radius=0.1)
    geo.box("Phone", (0.2, 0.16, 0.08), (DX - 1.0, DY - DR * 0.7 + 0.5, top + 0.04), _f("#1d1418", 0.3), bevel=0.02, coll=C)
    geo.cyl("PhoneHandset", 0.025, 0.22, (DX - 1.0, DY - DR * 0.7 + 0.5, top + 0.1), _f("#1d1418", 0.3), rot=(0, math.pi / 2, 0),
            origin="center", segs=10, coll=C)
    # ---------------------------------------------------------------- key cubbies + the hotel name behind the desk
    wood = mats.pbr("HL_Wood", "wood_planks", tint="#6b3f2a", tint_amt=0.55, scale=0.8)
    CW, CH = 2.4, 1.3
    geo.box("CubbyBack", (CW + 0.2, 0.3, CH + 0.2), (DX, D - 0.17, 1.35 + CH / 2), wood, coll=C)
    nc, nr = 8, 4
    for i in range(nc):
        for j in range(nr):
            cx = DX - CW / 2 + (i + 0.5) * CW / nc
            cz = 1.35 + (j + 0.5) * CH / nr
            geo.box(f"Cubby{i}{j}", (CW / nc - 0.04, 0.02, CH / nr - 0.04), (cx, D - 0.33, cz), _f("#2b1d18", 0.8), coll=C)
            if (i * 3 + j * 5) % 7 < 5:
                geo.box(f"KeyTag{i}{j}", (0.04, 0.012, 0.1), (cx, D - 0.35, cz - 0.04), brass, coll=C)
                geo.tube(f"KeyRing{i}{j}", [(cx + 0.02 * math.cos(a), D - 0.35, cz + 0.03 + 0.02 * math.sin(a)) for a in
                                            [t / 8 * 2 * math.pi for t in range(8)]], 0.004, brass, C, cyclic=True)
            elif (i + j) % 2:
                geo.box(f"Letter{i}{j}", (0.18, 0.02, 0.12), (cx, D - 0.34, cz - 0.05), _f("#fbf6ea", 0.7), rot=(0.1, 0, 0), coll=C)
    for i in range(nc + 1):
        geo.box(f"CubV{i}", (0.03, 0.32, CH), (DX - CW / 2 + i * CW / nc, D - 0.18, 1.35 + CH / 2), wood, coll=C)
    for j in range(nr + 1):
        geo.box(f"CubH{j}", (CW, 0.32, 0.03), (DX, D - 0.18, 1.35 + j * CH / nr), wood, coll=C)
    for i in range(nc):
        _txt(C, f"CubN{i}", str(101 + i), 0.045, (DX - CW / 2 + (i + 0.5) * CW / nc, D - 0.35, 1.35 + CH - 0.06), mat=brass,
             font="Montserrat-Black.ttf")
    # the name: brass letters on a teal plaque above the cubbies, a half sunburst rising from the plaque
    PZ = 3.02
    geo.box("NamePlaque", (3.1, 0.06, 0.44), (DX, D - 0.05, PZ), _p("#1f5f58", 0.05), bevel=0.01, coll=C)
    geo.box("NamePlaqueRim", (3.18, 0.05, 0.5), (DX, D - 0.03, PZ), brass, coll=C)
    NZ = PZ + 0.22
    for k in range(13):
        ang = math.pi * k / 12
        L = 0.24 if k % 2 == 0 else 0.16
        geo.box(f"Burst{k}", (0.035, 0.02, L), (DX + math.cos(ang) * (0.15 + L / 2), D - 0.05, NZ + math.sin(ang) * (0.15 + L / 2)),
                brass, rot=(0, -(ang - math.pi / 2), 0), coll=C)
    geo.cyl("BurstSun", 0.13, 0.03, (DX, D - 0.05, NZ), _f("#ff8fa3", 0.4), rot=(math.pi / 2, 0, 0), origin="center", segs=32,
            coll=C)
    name_m = _glow("#ffd77a", 1.2 if night else 0.3, "name") if (night or golden) else _f("#e9c25a", 0.25, 0.9)
    _txt(C, "NameT", "CORAL CROWN", 0.22, (DX, D - 0.1, PZ + 0.06), mat=name_m, extrude=0.015)
    _txt(C, "NameT2", "H O T E L", 0.1, (DX, D - 0.1, PZ - 0.14), mat=_f("#fbf3e6", 0.4), font="Montserrat-Black.ttf", extrude=0.01)
    geo.box("BackCounter", (CW + 0.6, 0.45, 0.9), (DX, D - 0.25, 0.45), wood, coll=C)
    geo.box("BackCounterTop", (CW + 0.7, 0.5, 0.04), (DX, D - 0.25, 0.92), marble, coll=C)
    props.cc0("wooden_bucket_01", (DX + 1.1, D - 0.3, 0.94), coll=C, scale=0.4)
    for k in range(4):
        geo.box(f"Ledger{k}", (0.06, 0.25, 0.3), (DX - 1.2 + k * 0.07, D - 0.3, 1.09), _f(("#7a1f2c", "#1f5f58", "#d9a441", "#3d6fa8")[k], 0.5),
                coll=C)
    # ---------------------------------------------------------------- the lift with its floor dial
    LW = 1.3
    geo.box("LiftFrame", (LW + 0.4, 0.14, 2.75), (LX, D - 0.07, 1.375), brass, coll=C)
    for s in (-1, 1):
        geo.box(f"LiftDoor{s}", (LW / 2 - 0.02, 0.06, 2.3), (LX + s * LW / 4, D - 0.16, 1.15), _f("#c9a24a", 0.35, 0.8), coll=C)
        for j in range(4):                     # chevrons on each door leaf
            for t in (-1, 1):
                geo.box(f"LiftChev{s}{j}{t}", (0.32, 0.02, 0.03), (LX + s * LW / 4 + t * 0.13, D - 0.2, 0.6 + j * 0.45 + 0.0),
                        _f("#8a6a2a", 0.35, 0.8), rot=(0, t * 0.6, 0), coll=C)
    geo.box("LiftGap", (0.015, 0.07, 2.3), (LX, D - 0.17, 1.15), _f("#1d1418", 0.5), coll=C)
    DZ = 3.05                                 # the dial
    geo.cyl("DialRim", 0.48, 0.06, (LX, D - 0.12, DZ), brass, rot=(math.pi / 2, 0, 0), origin="center", segs=40, coll=C)
    geo.cyl("DialFace", 0.42, 0.065, (LX, D - 0.125, DZ), _f("#fbf3e6", 0.4), rot=(math.pi / 2, 0, 0), origin="center", segs=40, coll=C)
    geo.box("DialCut", (1.0, 0.12, 0.5), (LX, D - 0.12, DZ - 0.27), crown, coll=C)
    for k in range(7):
        ang = math.pi - math.pi * k / 6
        lab = "L" if k == 0 else str(k)
        _txt(C, f"DialN{k}", lab, 0.075, (LX + math.cos(ang) * 0.32, D - 0.16, DZ + math.sin(ang) * 0.32 + 0.02), mat=_f("#1d1418", 0.4),
             font="Montserrat-Black.ttf")
    ang = math.radians(130)
    geo.box("DialNeedle", (0.02, 0.01, 0.3), (LX + math.cos(ang) * 0.13, D - 0.17, DZ + math.sin(ang) * 0.13), _f("#e2424f", 0.4),
            rot=(0, -(ang - math.pi / 2), 0), coll=C)
    geo.cyl("DialHub", 0.03, 0.03, (LX, D - 0.17, DZ), brass, rot=(math.pi / 2, 0, 0), origin="center", segs=16, coll=C)
    geo.box("LiftBtnPlate", (0.14, 0.03, 0.3), (LX + LW / 2 + 0.38, D - 0.03, 1.2), brass, coll=C)
    for k, col in enumerate(("#fff0d6", "#fff0d6")):
        geo.cyl(f"LiftBtn{k}", 0.025, 0.02, (LX + LW / 2 + 0.38, D - 0.05, 1.27 - k * 0.12),
                _glow("#ffcf8a", 2.0, "btn") if k == 0 else _f(col, 0.3), rot=(math.pi / 2, 0, 0), origin="center", segs=12, coll=C)
    kit.sign_board("LiftSign", (LX, D - 0.15, 2.58), ["LIFT"], w=0.6, h=0.16, bg="#1f5f58", fg="#ffd05a", coll=C, posts=False, sizes=[0.1])
    # ---------------------------------------------------------------- wall lamps
    on = 1.0 if night else (0.6 if golden else 0.35)
    for k, (x, y, face) in enumerate(((1.55, D - 0.02, "-y"), (-3.4, D - 0.02, "-y"), (W1 - 0.02, 6.0, "-x"), (W1 - 0.02, 2.6, "-x"),
                                      (W0 + 0.02, 1.95, "+x"))):
        sconce(C, f"Sconce{k}", (x, y, 2.25), face, on)
        if night:
            n = {"-y": (0, -1), "+x": (1, 0), "-x": (-1, 0)}[face]
            _pl(C, f"SconceL{k}", (x + n[0] * 0.4, y + n[1] * 0.4, 2.3), energy=45, color=(1.0, 0.8, 0.55), radius=0.15)
    # ---------------------------------------------------------------- right wall: a sunset mural, a bench, a clock
    MZ = 2.2
    for k, (r, col) in enumerate(((1.4, "#ffd05a"), (1.15, "#ff9b6a"), (0.9, "#ff6f91"), (0.6, "#fbf3e6"))):
        geo.cyl(f"Mural{k}", r, 0.02 + 0.005 * k, (W1 - 0.01, 4.3, MZ - 0.6), _f(col, 0.7), rot=(0, -math.pi / 2, 0), origin="center",
                segs=48, coll=C)
    geo.box("MuralCut", (0.08, 3.2, 1.5), (W1 - 0.02, 4.3, MZ - 1.35), wall, coll=C)
    for k in range(4):
        geo.box(f"MuralWave{k}", (0.04, 2.8 - 0.3 * k, 0.06), (W1 - 0.03, 4.3, MZ - 0.55 - 0.1 * k), _f("#5ec8c0", 0.6), coll=C)
    geo.box("MuralFrame", (0.05, 3.0, 0.05), (W1 - 0.03, 4.3, MZ - 0.6), brass, coll=C)
    bench = mats.painted("HL_Vel_bench", "#5ec8c0", var=0.12, rough=0.9, bump=0.08)
    geo.box("Bench", (0.55, 2.2, 0.42), (W1 - 0.35, 4.3, 0.21), bench, bevel=0.06, coll=C)
    geo.box("BenchBase", (0.5, 2.1, 0.08), (W1 - 0.35, 4.3, 0.04), brass, coll=C)
    geo.cyl("ClockRim", 0.25, 0.05, (W1 - 0.03, 7.4, 2.55), brass, rot=(0, math.pi / 2, 0), origin="center", segs=32, coll=C)
    geo.cyl("ClockFace", 0.21, 0.055, (W1 - 0.035, 7.4, 2.55), _f("#fbf3e6", 0.4), rot=(0, math.pi / 2, 0), origin="center", segs=32,
            coll=C)
    geo.box("ClockH", (0.01, 0.02, 0.12), (W1 - 0.07, 7.4, 2.6), _f("#1d1418", 0.4), rot=(0.6, 0, 0), coll=C)
    geo.box("ClockM", (0.01, 0.015, 0.17), (W1 - 0.07, 7.43, 2.5), _f("#1d1418", 0.4), rot=(-2.0, 0, 0), coll=C)
    # ---------------------------------------------------------------- lounge: club chairs round a table on a rug, palms
    geo.cyl("Rug", 1.35, 0.012, (-3.1, 2.4, 0.0), mats.pbr("HL_Rug", "rough_linen", tint="#1f5f58", tint_amt=0.75, scale=0.5), segs=48,
            coll=C)
    geo.cyl("RugIn", 1.15, 0.014, (-3.1, 2.4, 0.0), mats.pbr("HL_RugIn", "rough_linen", tint="#f6d9b8", tint_amt=0.7, scale=0.5), segs=48,
            coll=C)
    geo.cyl("RugCore", 0.6, 0.016, (-3.1, 2.4, 0.0), mats.pbr("HL_RugCore", "rough_linen", tint="#ff8fa3", tint_amt=0.7, scale=0.5),
            segs=48, coll=C)
    club_chair(C, "ChairA", (-3.55, 3.25, 0.0), math.pi - 0.5 + math.pi, "#ff8fa3")
    club_chair(C, "ChairB", (-2.3, 1.75, 0.0), math.pi + 0.6 + math.pi, "#5ec8c0")
    club_chair(C, "ChairC", (-4.1, 1.5, 0.0), -0.9 + math.pi, "#ffd05a")
    props.cc0("coffee_table_round_01", (-3.15, 2.35, 0.0), coll=C, scale=0.6)
    tz = 0.3
    geo.cyl("Ashtray", 0.07, 0.025, (-3.05, 2.3, tz), _f("#c9a24a", 0.3, 0.8), segs=16, coll=C)
    for k in range(3):
        geo.box(f"Mag{k}", (0.22, 0.3, 0.01), (-3.3 + 0.05 * k, 2.45, tz + 0.005 + 0.01 * k), _f(("#ffd05a", "#5ec8c0", "#ff6f91")[k], 0.6),
                rot=(0, 0, 0.3 * k), coll=C)
    ck = props.cocktail("LoungeDrink", color="#ff8a3d", coll=C)
    ck.location = (-2.95, 2.5, tz + 0.05)
    for k, (x, y, s) in enumerate(((-4.4, 7.9, 3), (W1 - 0.55, 8.4, 5), (1.95, 8.5, 7), (-4.4, 0.4, 9))):
        potted_palm(C, f"Palm{k}", (x, y, 0.0), seed=s, h=1.9 if k != 3 else 1.6)
    props.cc0("potted_plant_02", (W1 - 0.5, 1.2, 0.0), coll=C)
    # a round velvet banquette with a palm in the middle (the wide's foreground)
    BX, BY_, BR = 0.1, 0.6, 0.8
    bvel = mats.painted("HL_Vel_banq", "#ff8fa3", var=0.12, rough=0.9, bump=0.08)
    geo.cyl("BanqBase", BR, 0.12, (BX, BY_, 0.0), brass, segs=48, coll=C)
    geo.cyl("BanqSeat", BR - 0.02, 0.3, (BX, BY_, 0.12), bvel, segs=48, coll=C)
    for k in range(12):                        # tufted cushion segments
        a = k * math.pi / 6
        geo.box(f"BanqTuft{k}", (0.04, 0.42, 0.02), (BX + math.cos(a) * (BR - 0.25), BY_ + math.sin(a) * (BR - 0.25), 0.425),
                mats.painted("HL_Vel_banq2", "#e9788e", var=0.1, rough=0.9), rot=(0, 0, a), coll=C)
    geo.cyl("BanqBack", 0.36, 0.5, (BX, BY_, 0.42), bvel, r2=0.32, segs=36, coll=C)
    geo.cyl("BanqBackBand", 0.37, 0.05, (BX, BY_, 0.95), brass, segs=36, coll=C)
    geo.cyl("BanqUrn", 0.3, 0.3, (BX, BY_, 0.97), _f("#1f5f58", 0.35), r2=0.36, segs=28, coll=C)
    props.cc0("potted_plant_02", (BX, BY_, 1.2), coll=C, scale=0.9)
    geo.box("BanqHat", (0.3, 0.3, 0.06), (BX - 0.45, BY_ - 0.5, 0.45), _f("#f3dfa8", 0.8), rot=(0.1, 0, 0.3), coll=C)
    geo.box("BanqPaper", (0.3, 0.42, 0.012), (BX + 0.55, BY_ - 0.35, 0.43), _f("#fbf6ea", 0.7), rot=(0, 0, 0.9), coll=C)
    # a guest's luggage left standing, and a deco floor lamp (the wide's lower right)
    for k, (x, y, w, h, col, yaw) in enumerate(((1.95, 2.2, 0.45, 0.62, "#ffd05a", 0.3), (2.4, 2.35, 0.38, 0.5, "#5ec8c0", -0.2))):
        geo.box(f"Suit{k}", (w, 0.2, h), (x, y, h / 2 + 0.03), _f(col, 0.45), bevel=0.03, rot=(0, 0, yaw), coll=C)
        geo.box(f"SuitBand{k}", (w + 0.01, 0.21, 0.05), (x, y, h * 0.6), _f("#5a3424", 0.6), rot=(0, 0, yaw), coll=C)
        geo.box(f"SuitHandle{k}", (0.14, 0.04, 0.04), (x, y, h + 0.05), _f("#5a3424", 0.6), rot=(0, 0, yaw), coll=C)
        for s in (-1, 1):
            geo.cyl(f"SuitWheel{k}{s}", 0.025, 0.03, (x + s * w * 0.35 * math.cos(yaw), y + s * w * 0.35 * math.sin(yaw), 0.025),
                    _f("#1d1418", 0.6), rot=(0, math.pi / 2, yaw), origin="center", segs=10, coll=C)
    geo.cyl("FloorLampBase", 0.16, 0.03, (4.25, 3.0, 0.0), brass, segs=20, coll=C)
    geo.cyl("FloorLampPole", 0.018, 1.55, (4.25, 3.0, 0.0), brass, segs=8, coll=C)
    for k, (r, z) in enumerate(((0.26, 1.55), (0.2, 1.67), (0.14, 1.77))):
        geo.cyl(f"FloorLampShade{k}", r, 0.1, (4.25, 3.0, z), _glow("#fff0d6", 1.5 if night else 0.5, "fl"), r2=r - 0.04, segs=24, coll=C)
    if night:
        _pl(C, "FloorLampL", (4.25, 3.0, 1.4), energy=35, color=(1.0, 0.8, 0.55), radius=0.15)
    # ---------------------------------------------------------------- the brass luggage cart with suitcases
    CX, CY = -2.9, 6.2
    geo.box("CartDeck", (1.1, 0.62, 0.05), (CX, CY, 0.2), _f("#7a1f2c", 0.6), coll=C)
    geo.box("CartDeckRim", (1.14, 0.66, 0.04), (CX, CY, 0.18), brass, coll=C)
    for sx in (-1, 1):
        for sy in (-1, 1):
            geo.cyl(f"CartWheel{sx}{sy}", 0.08, 0.04, (CX + sx * 0.48, CY + sy * 0.26, 0.08), _f("#1d1418", 0.6), rot=(math.pi / 2, 0, 0),
                    origin="center", segs=14, coll=C)
        geo.cyl(f"CartPost{sx}", 0.02, 1.6, (CX + sx * 0.52, CY, 0.2), brass, segs=10, coll=C)
    geo.tube("CartHoop", [(CX - 0.52, CY, 1.8), (CX - 0.4, CY, 2.05), (CX, CY, 2.15), (CX + 0.4, CY, 2.05), (CX + 0.52, CY, 1.8)],
             0.02, brass, C)
    geo.cyl("CartRail", 0.015, 1.04, (CX - 0.52, CY, 1.72), brass, rot=(0, math.pi / 2, 0), segs=8, coll=C)
    for k, (dx, w, d, h, col, yaw) in enumerate(((-0.2, 0.6, 0.42, 0.22, "#ff9b6a", 0.0), (0.2, 0.5, 0.36, 0.2, "#5ec8c0", 0.1),
                                                 (-0.05, 0.55, 0.36, 0.18, "#fbf3e6", -0.15), (0.25, 0.3, 0.3, 0.42, "#7a1f2c", 0.2))):
        z = 0.225 + (0.0 if k in (0, 1) else (0.22 if k == 2 else 0.2))
        if k == 3:
            z = 0.225 + 0.2
        geo.box(f"Case{k}", (w, d, h), (CX + dx, CY, z + h / 2), _f(col, 0.5), bevel=0.03, rot=(0, 0, yaw), coll=C)
        geo.box(f"CaseStrap{k}", (0.04, d + 0.01, h + 0.01), (CX + dx + 0.1, CY, z + h / 2), _f("#5a3424", 0.6), rot=(0, 0, yaw), coll=C)
        geo.box(f"CaseHandle{k}", (0.14, 0.03, 0.04), (CX + dx, CY, z + h + 0.02), _f("#5a3424", 0.6), rot=(0, 0, yaw), coll=C)
    geo.cyl("HatBox", 0.17, 0.2, (CX - 0.25, CY + 0.05, 0.67), _f("#ff8fa3", 0.5), segs=24, coll=C)
    geo.cyl("HatBoxLid", 0.18, 0.04, (CX - 0.25, CY + 0.05, 0.86), _f("#fbf3e6", 0.5), segs=24, coll=C)
    geo.box("GarmentBag", (0.5, 0.06, 1.0), (CX + 0.1, CY + 0.05, 1.2), _f("#1f5f58", 0.7), bevel=0.04, coll=C)
    geo.tube("Hanger", [(CX + 0.1, CY + 0.05, 1.7), (CX + 0.1, CY + 0.05, 1.75)], 0.008, brass, C)
    kit.sign_board("CartTag", (CX + 0.3, CY - 0.33, 0.45), ["ROOM 204"], w=0.24, h=0.08, bg="#fbf6ea", fg="#7a1f2c", coll=C, posts=False,
                   sizes=[0.04])
    # a velvet rope stand pair by the desk, a newspaper stand, an umbrella stand
    for k, x in enumerate((1.15, 1.85)):
        geo.cyl(f"RopePost{k}", 0.03, 0.9, (x, 5.6, 0.0), brass, segs=12, coll=C)
        geo.cyl(f"RopeBase{k}", 0.15, 0.04, (x, 5.6, 0.0), brass, segs=20, coll=C)
        geo.sphere(f"RopeKnob{k}", 0.05, loc=(x, 5.6, 0.93), mat=brass, segs=12, rings=8, coll=C)
    geo.tube("VelvetRope", [(1.15, 5.6, 0.85), (1.5, 5.6, 0.68), (1.85, 5.6, 0.85)], 0.025, _f("#a8323a", 0.8), C)
    geo.cyl("UmbStand", 0.13, 0.55, (W0 + 0.4, 2.15, 0.0), brass, segs=18, coll=C)
    for k in range(3):
        geo.cyl(f"Umbrella{k}", 0.025, 0.85, (W0 + 0.37 + 0.04 * k, 2.15 + 0.03 * (k - 1), 0.1), _f(("#1d1418", "#ff6f91", "#5ec8c0")[k],
                                                                                                    0.5), rot=(0.1 * (k - 1), 0.12, 0),
                segs=8, coll=C)
    kit.newsbox("Papers", (W1 - 0.4, 6.7, 0.0), coll=C, color="#1f5f58", word="MORNING TIDE")
    # ---------------------------------------------------------------- lights
    fill = {"day": (420, (1.0, 0.95, 0.88)), "golden": (260, (1.0, 0.84, 0.66)), "night": (45, (1.0, 0.8, 0.6))}[time]
    _area(C, "LobbyFill", (0, D / 2, H - 0.3), (8.5, 7.5), fill[0], fill[1])
    _pl(C, "DeskFill", (DX + 0.6, DY - DR - 1.0, 2.2), energy=60 if not night else 25, color=(1.0, 0.9, 0.78), radius=0.6)
    _pl(C, "LiftFill", (LX, D - 1.3, 2.6), energy=40 if not night else 30, color=(1.0, 0.88, 0.7), radius=0.5)
    _pl(C, "FrontFill", (1.0, 1.4, 2.6), energy=70 if time == "day" else (45 if golden else 12), color=(1.0, 0.93, 0.85), radius=0.6)
    if night:
        _pl(C, "NameGlow", (DX, D - 0.8, 2.8), energy=40, color=(1.0, 0.8, 0.45), radius=0.4)
        _pl(C, "LoungeGlow", (-3.1, 2.4, 1.8), energy=30, color=(1.0, 0.75, 0.5), radius=0.4)
    if golden:
        air = geo.box("LobbyAir", (W1 - W0 - 0.2, D - 0.2, H - 0.1), (0, D / 2, H / 2), mats.air_volume("HL_Air", 0.01), coll=C)
        air.hide_viewport = True
        bpy.context.scene.eevee.volumetric_end = 25.0
        for k, (a, b) in enumerate(wins):
            c = (a + b) / 2
            sp = _spot(C, f"WinSunG{k}", (W0 - 4.5, c - 1.6, 2.6), (W0 + 4.6, c + 1.4, 0.0), 60000, (1.0, 0.62, 0.34), size=0.6,
                       blend=0.1, soft=0.02)
            sp.data.volume_factor = 2.5
    elif time == "day":
        for k, (a, b) in enumerate(wins):
            c = (a + b) / 2
            _spot(C, f"WinSunD{k}", (W0 - 2.4, c - 0.8, 4.2), (W0 + 2.0, c + 0.6, 0.0), 14000, (1.0, 0.92, 0.78), size=0.6, blend=0.15,
                  soft=0.03)
    return {}
