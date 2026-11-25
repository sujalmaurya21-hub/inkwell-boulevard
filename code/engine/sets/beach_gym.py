# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Mr Miro
"""Outdoor gym on the beach: rubber mats on white sand, bench press, dumbbell rack, pull-up bars, kettlebells,
a lifeguard tower, umbrellas, towels, turquoise sea with foam, palms, a pastel boardwalk with hotels behind.
Shore runs along X; sea at y > 14; gym at y in [-3, 4]; boardwalk at y < -8 (behind the camera in most framings)."""
import math
import random

from mathutils import Matrix, Vector

import char
import geo
import kit
import mats


def build(sc, with_extras=True):
    C = geo.collection("Set")
    kit.sand("Beach", -70, 70, -12, 22, coll=C, amp=0.05, res=110)
    # dune grass tufts at the back of the beach (tall, sun-bleached)
    for i, (gx0, gx1, gy0, gy1) in enumerate(((-34, -20, 14, 19), (-10, 3, 15, 20), (11, 27, 14, 19), (44, 52, 12, 17), (-60, -48, 13, 18))):
        kit.grass_patch(f"Dune{i}", gx0, gx1, gy0, gy1, z=0.02, n=int((gx1 - gx0) * (gy1 - gy0) * 22), h=0.45, seed=51 + i,
                        coll=C, root="#6f7a3a", tip="#d9cf8a")
    kit.sea("Sea", -400, 400, 18, 600, z=-0.02, coll=C)
    kit.foam_line("Foam", -70, 70, 18.4, coll=C)
    kit.foam_line("Foam2", -70, 70, 21.5, coll=C, seed=9)
    geo.plane("WetSand", 140, 2.2, loc=(0, 17.4, 0.0), mat=mats.painted("WetSand", "#d8c39a", var=0.05, rough=0.35), coll=C)
    # gym pad
    kit.rubber_mat("MatA", (-1.0, 0.5, 0.0), (9.0, 6.5), coll=C, color="#a7b2bf")
    kit.towel("GymTowelA", (-2.6, 1.6, 0.05), color="#ffd05a", stripe="#fff6ea", yaw=0.4, coll=C)
    kit.towel("GymTowelB", (2.9, 2.2, 0.05), color="#7fd3ff", stripe="#fff6ea", yaw=-0.3, coll=C)
    for k, (bx, by) in enumerate(((-1.9, 1.2), (2.3, 1.7), (3.1, 0.6))):
        geo.cyl(f"GymBottle{k}", 0.035, 0.2, (bx, by, 0.05), mats.flat(f"GymBottle{k}", ("#5ec8c0", "#ff6f91", "#ffd05a")[k], rough=0.3),
                segs=14, coll=C)
        geo.cyl(f"GymCap{k}", 0.02, 0.04, (bx, by, 0.25), mats.flat("GymCap", "#f4f1ea"), segs=10, coll=C)
    border = mats.painted("Timber", "#c98f5a", var=0.12, detail_scale=40, bump=0.2)
    for nm, sz, loc in (("BordF", (9.4, 0.2, 0.16), (-1.0, -2.75, 0.08)), ("BordB", (9.4, 0.2, 0.16), (-1.0, 3.75, 0.08)),
                        ("BordL", (0.2, 6.7, 0.16), (-5.6, 0.5, 0.08)), ("BordR", (0.2, 6.7, 0.16), (3.6, 0.5, 0.08))):
        geo.box(nm, sz, loc, border, coll=C)
    kit.bench_press("BenchA", (-2.4, 0.4, 0.04), yaw=math.pi / 2 * 0, coll=C)
    bb = kit.barbell("BarRack", C)
    bb.location = (-2.4, -0.2, 1.1)
    kit.db_rack("Rack", (1.6, 2.6, 0.04), coll=C)
    kit.pullup_bars("Bars", (-9.4, 3.0, 0.04), coll=C, n=3, w=1.3)
    # gear spread on the mat (fills the foreground)
    for i, (x, y, col, sc_) in enumerate(((-1.9, -1.9, "#2f9fd8", 1.1), (-1.6, -2.2, "#2f9fd8", 1.1),
                                          (1.3, -1.6, "#f2c230", 0.9))):
        d = kit.dumbbell(f"FloorDB{i}", C, col, sc_)
        d.location = (x, y, 0.1)
        d.rotation_euler = (0, 0, 0.4 * i)
    geo.box("YogaMat", (0.7, 1.8, 0.015), (2.2, -0.9, 0.05), mats.flat("YogaPink", "#ff8fa3", rough=0.8), rot=(0, 0, 0.2),
            coll=C)
    geo.box("Bottle", (0.08, 0.08, 0.24), (-0.2, -2.1, 0.16), mats.flat("BottleBlue", "#4fb7e9", rough=0.2), bevel=0.03,
            coll=C)
    geo.box("JumpRope", (0.5, 0.02, 0.012), (1.6, -1.1, 0.05), mats.flat("RopeRed", "#e2424f"), rot=(0, 0, 0.7), coll=C)
    for i, (x, y) in enumerate(((1.6, -0.4), (2.0, -0.7), (2.6, -1.2))):        # (two sat right in front of the lens)
        kit.kettlebell(f"KB{i}", (x, y, 0.04), color=("#23222a", "#e2424f", "#2f9fd8")[i], coll=C)
    # loose plates leaning on a post
    for i in range(3):
        geo.cyl(f"LoosePlate{i}", 0.22 - i * 0.03, 0.045, (3.0 - i * 0.06, 0.6, 0.24 - i * 0.03),
                mats.flat("PlateBlack", "#23222a", rough=0.5), rot=(0.25, math.pi / 2, 0), origin="center", segs=24, coll=C)
    kit.sign_board("GymSign", (-1.0, 4.4, 0.0), ["SANDBAR", "IRON CLUB"], w=3.6, h=1.3, bg="#ffcf5a", fg="#e2424f",
                   coll=C, sizes=[0.78, 0.46], post_h=2.1)
    # water cooler, towel rail, speaker crate
    geo.box("CoolerBox", (0.5, 0.4, 0.45), (3.2, -2.2, 0.27), mats.flat("CoolerBlue", "#2f7fd0", rough=0.4), bevel=0.03,
            coll=C)
    geo.box("CoolerLid", (0.52, 0.42, 0.08), (3.2, -2.2, 0.53), mats.flat("White", "#ffffff"), bevel=0.02, coll=C)
    for i, col in enumerate(("#ff6f91", "#ffd05a", "#5ec8c0")):
        geo.box(f"RailTowel{i}", (0.5, 0.03, 0.7), (-4.3 + i * 0.6, 2.2, 0.75), mats.flat(f"Towel_{col}", col, rough=0.9),
                coll=C)
    geo.cyl("TowelRail", 0.02, 2.0, (-4.95, 2.2, 1.1), mats.flat("Steel", "#c9ccd3", rough=0.25, metal=1.0),
            rot=(0, math.pi / 2, 0), segs=10, coll=C)
    for x in (-5.0, -3.0):
        geo.cyl(f"RailPost{x}", 0.025, 1.1, (x, 2.2, 0.0), mats.flat("Steel", "#c9ccd3", rough=0.25, metal=1.0), segs=8,
                coll=C)
    # beach life
    kit.lifeguard_tower("Tower", (9.0, 11.0, 0.0), coll=C)
    for i, (x, y, c1) in enumerate(((-9, 9, "#ff7a8a"), (-14, 12, "#5ec8c0"), (6, 14, "#ffd05a"), (14, 8, "#7a6cf0"),
                                    (-20, 7, "#ff9b6a"))):
        kit.umbrella(f"Umb{i}", (x, y, 0.0), color=c1, coll=C)
        kit.towel(f"Towel{i}", (x + 0.8, y - 0.6, 0.02), color=("#ffd05a", "#ff6f91", "#7fd3ff", "#c8f07a", "#fbf6ec")[i],
                  yaw=0.3 * i, coll=C)
    kit.palm("PalmG1", (-7.5, -4.5, 0.0), h=7.8, lean=(-1.0, -0.2), seed=3, coll=C)
    kit.palm("PalmG2", (6.0, -5.0, 0.0), h=8.6, lean=(0.8, 0.3), seed=6, coll=C)
    kit.palm("PalmG3", (16.0, 2.0, 0.0), h=7.0, lean=(0.5, 0.5), seed=12, coll=C)
    kit.palm("PalmG4", (-18.0, 1.0, 0.0), h=8.0, lean=(-0.6, 0.4), seed=14, coll=C)
    # volleyball net
    for x in (-16.0, -10.0):
        geo.cyl(f"VNetPost{x}", 0.05, 2.4, (x, 5.0, 0.0), mats.flat("PostWhite", "#f4f1ea"), segs=8, coll=C)
    geo.box("VNet", (6.0, 0.02, 0.9), (-13.0, 5.0, 1.95), mats.flat("Net", "#2b2b33", alpha=0.6), coll=C)
    geo.box("VNetTop", (6.0, 0.04, 0.06), (-13.0, 5.0, 2.4), mats.flat("White", "#ffffff"), coll=C)
    # boats on the water + far islands
    for i, (x, y) in enumerate(((-30, 60), (12, 90), (40, 70))):
        geo.box(f"Boat{i}", (5, 1.6, 0.8), (x, y, 0.35), mats.flat("BoatWhite", "#fbfbf6", rough=0.3), bevel=0.3, coll=C)
        geo.cyl(f"Mast{i}", 0.06, 7, (x, y, 0.7), mats.flat("Steel", "#c9ccd3", metal=1.0), segs=8, coll=C)
        geo.box(f"Sail{i}", (0.03, 2.6, 5.2), (x + 0.3, y, 4.0), mats.flat("Sail", "#fff8ef", rough=0.7), rot=(0, 0, 0.3),
                coll=C)
    # behind the camera side: a boardwalk with hotels (seen in reverse shots)
    kit.deco_building("BeachHotelA", (-30, -30, 0), (16, 10, 14), wall="#ffd8c2", trim="#fffaf0", accent="#5ec8c0", floors=4,
                      coll=C, seed=21, corner_round=False, fin_text="PELLAMAR", face=1)
    kit.deco_building("BeachHotelB", (-10, -30, 0), (14, 10, 18), wall="#cfeee6", trim="#fffaf0", accent="#ff8fa3", floors=5,
                      coll=C, seed=22, corner_round=True, face=1)
    for i, p in enumerate(((-6, 9, 10), (2, 14, 12), (10, 20, 14), (-14, 16, 11))):
        kit.gull(f"Gull{i}", p, span=0.9, flap=0.2 + 0.1 * i, yaw=0.6 * i, coll=C)
    extras = []
    if with_extras:
        specs = (("extra1", (-8.5, 10.5, 0.0), 2.6, dict(hands={"L": "up", "R": "up"})),
                 ("extra3", (5.2, 9.0, 0.0), 0.4, dict(sit=0.02, hands={})),
                 ("extra2", (-4.2, 3.0, 0.04), 0.0, dict(hands={"L": ("local", (-0.25, -0.05, 1.78)),
                                                                  "R": ("local", (0.25, -0.05, 1.78))}, crouch=-0.25)))
        for i, (k, loc, yaw, kw) in enumerate(specs):
            f = char.Figure(f"bb{i}", char.CAST[k])
            f.pose(loc=loc, yaw=yaw, **kw)
            f.set_face(eyes="open" if i != 2 else "squint", mouth="smile" if i != 2 else "grit",
                       brows="neutral" if i != 2 else "angry")
            extras.append(f)
    return C
