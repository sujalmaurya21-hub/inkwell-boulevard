# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Mr Miro
"""The front seats of the 'Sundrift' (ours: a seafoam 80s convertible, no real model), seen from inside, cruising up a
palm boulevard. The car stands still at the origin facing +Y (driver on the left, x = -0.42); the whole outside world
(road, lane dashes, a palm median, sidewalks, lamps, parked cars, deco blocks, billboards) is parented to the empty
"WorldMover" and slides toward -Y every frame (ambient.add, like shots07's WorldMover), wrapping on a 36 m period so it
can run forever. Static on a still: dashes, palms and the car ahead are placed so it still reads as driving.
Car floor (footwell) z = 0.45; seat cushions at z 0.83. Sit spots: loc = the floor point under the hips (the footwell
level), plus `sit` (hip height above loc) and `feet_z` for Figure.pose(loc=..., yaw=..., sit=..., feet_z=...).
Made-up words only."""
import math
import random

import bpy
from mathutils import Vector

import geo
import kit
import mats
import setkit

F = 0.45                       # footwell floor
S = F + 0.38                   # seat cushion top
P = 36.0                       # the outside world repeats every 36 m
SPEED = 12.0                   # m/s
# (high day sun / side golden sun: the medium and close look back toward -Y, so a -y sun put a blown disc over the driver)
SUN = {"day": (-0.45, 0.35, 0.82), "golden": (-0.95, 0.15, 0.25)}
MAIN = "driver_seat"
SPOTS = {
    "driver_seat": dict(loc=(-0.42, 0.0, F), yaw=math.pi, kind="sit", sit=0.41, feet_z=0.06,
                        hands={"L": (-0.585, 0.665, 1.313), "R": (-0.255, 0.665, 1.313)}),     # world points on the rim (10 and 2)
    "passenger_seat": dict(loc=(0.42, 0.0, F), yaw=math.pi, kind="sit", sit=0.41, feet_z=0.06),
    "back_left": dict(loc=(-0.45, -1.15, F), yaw=math.pi, kind="sit", sit=0.41, feet_z=0.06),
    "back_right": dict(loc=(0.45, -1.15, F), yaw=math.pi, kind="sit", sit=0.41, feet_z=0.06),
    "back_middle": dict(loc=(0.0, -1.15, F), yaw=math.pi, kind="sit", sit=0.41, feet_z=0.06),
    "back_stand": dict(loc=(0.05, -0.75, F), yaw=math.pi, kind="stand"),          # standing up in the back, wind in the hair
    "curb_wave": dict(loc=(3.4, 14.0, 0.15), yaw=-2.6, kind="stand"),             # on the moving sidewalk (parent to WorldMover)
}
CAMS = {
    "wide": ((0.15, -1.25, 1.95), (-0.1, 3.0, 0.65), 19),     # from over the back seat: seats, dash, wheel, windshield, the road
    "medium": ((-0.12, 1.2, 1.62), (-0.42, 0.0, 1.28), 19),     # from the dash top: the driver behind his wheel, the road behind
    "close": ((-0.32, 1.22, 1.6), (-0.42, 0.0, 1.33), 38),      # same axis, chest-up over the wheel rim
}
PAINT, CREAM, CORAL, CHROME_C = "#7fd8c4", "#e8d8bc", "#ff8a7a", "#d4d9e0"


def _lv(time):
    return {"day": 0.0, "golden": 0.25, "night": 1.0}[time]


def build(sc, time="day"):
    C = geo.collection("Set")
    rnd = random.Random(5)
    night = _lv(time)
    _car(C, time, night)
    mover = geo.empty("WorldMover", (0, 0, 0), C)
    before = set(bpy.data.objects)
    _world(C, time, rnd)
    for ob in set(bpy.data.objects) - before:
        if ob.parent is None and ob is not mover:
            ob.parent = mover
    import ambient
    ambient.add(lambda f: setattr(mover, "location", (0.0, -((f * SPEED / 30.0) % P), 0.0)))
    # far skyline straight ahead (static: too far to move) + the car ahead in our lane (keeps pace, bobs)
    kit.skyline("CarFar", -160, 160, 330, coll=C, seed=52, hmin=14, hmax=40)
    ahead = kit.car("AheadCar", (0.1, 17.0, 0.0), math.pi / 2, "#ffd05a", "sedan", C, plate="SUN 112")
    ambient.bob(ahead, amp=0.01, freq=0.4, roll=0.004)
    if time == "night":
        hl = bpy.data.lights.new("HeadBeam", "SPOT")
        hl.energy = 2500
        hl.color = (1.0, 0.93, 0.8)
        hl.spot_size = 0.9
        hl.spot_blend = 0.5
        ob = bpy.data.objects.new("HeadBeam", hl)
        ob.location = (0, 2.7, 0.7)
        C.objects.link(ob)
        import core
        core.look_at(ob, (0, 16, 0))
    return {"mover": mover}


# ------------------------------------------------------------------ the car (static, at the origin, front +Y)
def _car(C, time, night):
    paint = mats.flat("SeaPaint", PAINT, rough=0.35, coat=0.4, spec=0.5)
    chrome = mats.flat("SeaChrome", CHROME_C, rough=0.18, metal=1.0)
    leather = mats.pbr("SeaLeather", "leather_white", tint=CREAM, tint_amt=0.6, scale=0.45)
    coral = mats.pbr("SeaLeatherCoral", "leather_white", tint=CORAL, tint_amt=0.75, scale=0.45)
    carpet = mats.pbr("SeaCarpet", "rough_linen", tint="#c07a88", tint_amt=0.85, scale=0.35)
    dark = mats.flat("SeaDark", "#2a2730", rough=0.5)
    rubber = mats.flat("SeaRubber", "#1b1a1e", rough=0.8)
    glass = mats.flat("SeaGlass", "#cfe9f0", rough=0.03, spec=0.8, alpha=0.18)
    # the tub: floor, sills, firewall, the rear deck
    geo.box("Tub", (1.86, 4.7, 0.3), (0, 0.25, F - 0.15), paint, bevel=0.06, coll=C)
    geo.box("FloorCarpet", (1.66, 2.9, 0.02), (0, -0.35, F + 0.01), carpet, coll=C)
    for s in (-1, 1):
        geo.box(f"FootMat{s}", (0.5, 0.55, 0.012), (s * 0.42, 0.55, F + 0.025), rubber, coll=C)
    # doors / quarter panels: painted outside, upholstered inside, chrome caps
    for s in (-1, 1):
        x = s * 0.88
        geo.box(f"Side{s}", (0.12, 4.6, 0.72), (x, 0.25, F + 0.32), paint, bevel=0.04, coll=C)
        geo.box(f"DoorCard{s}", (0.03, 1.15, 0.5), (x - s * 0.07, 0.25, F + 0.36), leather, bevel=0.01, coll=C)
        for k in range(5):
            geo.cyl(f"DoorPleat{s}{k}", 0.022, 1.05, (x - s * 0.085, -0.27, F + 0.2 + k * 0.07), coral if k % 2 else leather,
                    rot=(-math.pi / 2, 0, 0), segs=10, coll=C)
        geo.box(f"ArmRest{s}", (0.1, 0.5, 0.06), (x - s * 0.12, 0.1, F + 0.5), coral, bevel=0.02, coll=C)
        geo.box(f"DoorHandle{s}", (0.02, 0.12, 0.03), (x - s * 0.09, 0.6, F + 0.55), chrome, bevel=0.008, coll=C)
        geo.cyl(f"Crank{s}", 0.008, 0.08, (x - s * 0.09, 0.35, F + 0.42), chrome, rot=(0, s * math.pi / 2, 0), segs=8, coll=C)
        geo.cyl(f"Speaker{s}", 0.07, 0.01, (x - s * 0.087, 0.65, F + 0.22), mats.flat("SpeakerGrille", "#3a3742", rough=0.7),
                rot=(0, s * math.pi / 2, 0), segs=20, coll=C)
        geo.box(f"DoorCap{s}", (0.14, 4.4, 0.035), (x, 0.2, F + 0.69), chrome, bevel=0.012, coll=C)
        geo.box(f"Mirror{s}", (0.08, 0.16, 0.1), (x + s * 0.1, 0.95, F + 0.82), paint, bevel=0.03, coll=C)
        geo.box(f"MirrorGlass{s}", (0.06, 0.012, 0.08), (x + s * 0.1, 0.87, F + 0.82), chrome, coll=C)
        geo.cyl(f"MirrorStem{s}", 0.012, 0.12, (x + s * 0.05, 0.95, F + 0.7), chrome, segs=8, coll=C)
    # the hood (seen through the windshield), its centre crease, an ornament (a chrome wave, ours)
    geo.box("Hood", (1.82, 1.4, 0.12), (0, 2.0, F + 0.56), paint, bevel=0.05, rot=(-0.04, 0, 0), coll=C)
    geo.box("Fender", (1.88, 0.5, 0.5), (0, 2.6, F + 0.3), paint, bevel=0.1, coll=C)
    geo.box("HoodCrease", (0.04, 1.3, 0.02), (0, 2.0, F + 0.625), mats.flat("SeaPaintDk", "#6cc6b2", rough=0.35, coat=0.4), rot=(-0.04, 0, 0),
            coll=C)
    geo.tube("Ornament", [(0, 2.55, F + 0.6), (0, 2.65, F + 0.7), (0, 2.75, F + 0.66), (0, 2.85, F + 0.62)], 0.015, chrome, C)
    geo.cyl("BumperF", 0.07, 1.9, (-0.95, 2.86, F + 0.18), chrome, rot=(0, math.pi / 2, 0), segs=14, coll=C)
    # the rear: a deck with the folded soft top, the rear bench, a tail fin each side
    geo.box("RearDeck", (1.84, 0.9, 0.12), (0, -1.95, F + 0.62), paint, bevel=0.05, coll=C)
    top = mats.pbr("SoftTop", "rough_linen", tint="#efe6d2", tint_amt=0.8, scale=0.3)
    geo.box("FoldedTop", (1.6, 0.42, 0.2), (0, -1.65, F + 0.78), top, bevel=0.09, segs=3, coll=C)
    for s in (-1, 1):
        geo.box(f"Fin{s}", (0.08, 0.7, 0.16), (s * 0.86, -2.0, F + 0.78), paint, bevel=0.03, rot=(0.12, 0, 0), coll=C)
        geo.cyl(f"FinLamp{s}", 0.03, 0.08, (s * 0.86, -2.36, F + 0.8), mats.flat("TailLamp", "#c4202f", emission="#ff3040",
                                                                                   estr=0.3 + 2.0 * night), rot=(math.pi / 2, 0, 0),
                segs=12, coll=C, origin="center")
    _bench(C, "Rear", -1.15, leather, coral, wide=True)
    import props
    props.cc0("boombox", (-0.5, -0.7, F + 0.02), rot=(0, 0, math.pi - 0.3), coll=C, scale=0.9)
    bag = mats.pbr("BeachBag", "rough_linen", tint="#ffd05a", tint_amt=0.8, scale=0.3)
    geo.box("BeachBag", (0.4, 0.22, 0.3), (0.55, -0.72, F + 0.15), bag, bevel=0.05, rot=(0, 0, 0.2), coll=C)
    geo.tube("BagStrap", [(0.4, -0.7, F + 0.3), (0.55, -0.74, F + 0.45), (0.7, -0.76, F + 0.3)], 0.012, mats.flat("Strap", "#ff6f91"), C)
    kit.towel("BagTowel", (-0.1, -0.7, F + 0.02), color="#5ec8c0", stripe="#fff6ea", yaw=1.4, coll=C)
    geo.box("Sunnies", (0.14, 0.05, 0.02), (0.55, -1.0, S + 0.03), mats.flat("Shades", "#2a2238", rough=0.1, spec=0.8), rot=(0, 0, 0.4), coll=C)
    for s_, col in ((-1, "#ff6f91"), (1, "#ffd05a")):
        kit.flipflop(f"Flop{s_}", (0.15 + 0.12 * s_, -0.62, F + 0.03), 0.4 * s_, col, C)
    # the front buckets
    for s in (-1, 1):
        _bench(C, f"Front{s}", 0.0, leather, coral, x=s * 0.42)
    # the centre console: shifter, cupholders, cassettes, a car phone with a coiled cord
    geo.box("Console", (0.26, 1.2, 0.3), (0, 0.35, F + 0.15), carpet, bevel=0.03, coll=C)
    geo.box("ConsoleTop", (0.28, 1.2, 0.03), (0, 0.35, F + 0.31), mats.flat("ConsoleTop", "#c9b89c", rough=0.4), bevel=0.01, coll=C)
    geo.box("ShiftBoot", (0.12, 0.14, 0.04), (0, 0.65, F + 0.34), rubber, bevel=0.02, coll=C)
    geo.cyl("ShiftStick", 0.012, 0.22, (0, 0.65, F + 0.34), chrome, rot=(-0.2, 0, 0), segs=8, coll=C)
    geo.sphere("ShiftKnob", 0.035, loc=(0, 0.61, F + 0.56), mat=mats.flat("Knob8", "#fff6ea", rough=0.2), segs=14, rings=8, coll=C)
    geo.cyl("CupHolder", 0.045, 0.02, (0, 0.2, F + 0.32), dark, segs=16, coll=C)
    geo.cyl("SodaCup", 0.038, 0.16, (0, 0.2, F + 0.32), mats.flat("SodaCup", "#ff6f91", rough=0.5), r2=0.045, segs=16, coll=C)
    geo.cyl("SodaLid", 0.047, 0.012, (0, 0.2, F + 0.48), mats.flat("Lid", "#fff6ea"), segs=16, coll=C)
    geo.cyl("Straw", 0.006, 0.12, (0.01, 0.2, F + 0.48), mats.flat("Straw", "#5ec8c0"), rot=(0, 0.2, 0), segs=6, coll=C)
    for k, col in enumerate(("#ffd05a", "#5ec8c0", "#ff6f91")):
        geo.box(f"Tape{k}", (0.1, 0.065, 0.014), (0.02, -0.05 + 0.0 * k, F + 0.33 + k * 0.015), mats.flat(f"Tape_{col}", col, rough=0.4),
                rot=(0, 0, 0.3 * k - 0.3), coll=C)
    geo.box("CarPhone", (0.07, 0.2, 0.05), (0.0, 0.0, F + 0.34), mats.flat("PhoneBody", "#2a2730", rough=0.35), bevel=0.015, coll=C)
    geo.tube("PhoneCord", [(0.0, -0.08, F + 0.34)] + [(0.025 * math.cos(a * 2.4), -0.1 - 0.012 * a, F + 0.33 + 0.015 * math.sin(a * 2.4))
                                                       for a in range(1, 16)], 0.004, rubber, C)
    # the dashboard: padded top, chrome trim, gauges in a pod, centre clock + radio + vents, glovebox, a script badge
    dpad = mats.pbr("DashPad", "leather_white", tint=PAINT, tint_amt=0.7, scale=0.4)
    geo.box("Dash", (1.74, 0.42, 0.36), (0, 1.15, F + 0.57), dpad, bevel=0.05, coll=C)
    geo.box("DashLow", (1.7, 0.2, 0.25), (0, 1.0, F + 0.3), mats.flat("DashLow", "#ece2cf", rough=0.5), bevel=0.03, coll=C)
    geo.box("DashFace", (1.7, 0.02, 0.24), (0, 0.935, F + 0.6), mats.flat("DashFace", "#f6efe2", rough=0.4), coll=C)
    geo.box("DashTrim", (1.7, 0.025, 0.025), (0, 0.925, F + 0.73), chrome, coll=C)
    geo.box("GaugePod", (0.5, 0.14, 0.12), (-0.42, 0.88, F + 0.78), dpad, bevel=0.04, coll=C)           # the brow over the gauges
    gface = mats.flat(f"GaugeFace{time}", "#f6f1e4", rough=0.3, emission="#bff6ff", estr=0.05 + 1.2 * night)
    needle = mats.flat("Needle", "#e2424f", emission="#ff5f5f", estr=0.4 * night)
    for k, (gx, r) in enumerate(((-0.6, 0.055), (-0.42, 0.085), (-0.24, 0.055))):
        geo.cyl(f"GRim{k}", r + 0.012, 0.03, (gx, 0.93, F + 0.62), chrome, rot=(math.pi / 2, 0, 0), segs=24, coll=C, origin="center")
        geo.cyl(f"GFace{k}", r, 0.03, (gx, 0.922, F + 0.62), gface, rot=(math.pi / 2, 0, 0), segs=24, coll=C, origin="center")
        for t in range(7):
            a = math.radians(-120 + t * 40)
            geo.box(f"GTick{k}{t}", (0.004, 0.003, r * 0.22), (gx + r * 0.8 * math.sin(a), 0.905, F + 0.62 + r * 0.8 * math.cos(a)),
                    dark, rot=(0, a, 0), coll=C)
        geo.box(f"GNeedle{k}", (0.006, 0.004, r * 0.8), (gx + r * 0.3 * math.sin(0.6 - k * 0.5), 0.903, F + 0.62 + r * 0.3 * math.cos(0.6 - k * 0.5)),
                needle, rot=(0, 0.6 - k * 0.5, 0), coll=C)
    for k, gx in enumerate((-0.12, 0.12)):                       # centre stack: a clock and a fuel gauge
        geo.cyl(f"CRim{k}", 0.05, 0.03, (gx, 0.93, F + 0.66), chrome, rot=(math.pi / 2, 0, 0), segs=20, coll=C, origin="center")
        geo.cyl(f"CFace{k}", 0.04, 0.03, (gx, 0.922, F + 0.66), gface, rot=(math.pi / 2, 0, 0), segs=20, coll=C, origin="center")
    geo.box("Radio", (0.34, 0.03, 0.1), (0, 0.925, F + 0.5), mats.flat("RadioBody", "#2f2b36", rough=0.3), bevel=0.01, coll=C)
    geo.box("RadioScr", (0.14, 0.01, 0.035), (-0.05, 0.908, F + 0.51), mats.flat(f"RadioScr{time}", "#1a2a24", emission="#7ff0c8",
                                                                                     estr=0.6 + 1.5 * night), coll=C)
    geo.text("RadioTxt", "98.7", size=0.025, loc=(-0.05, 0.902, F + 0.51), mat=mats.flat("RadioInk", "#d8fff0", emission="#d8fff0",
                                                                                         estr=1.0 + night), font=kit.font("Bungee-Regular.ttf"), coll=C)
    for k in range(4):
        geo.cyl(f"RadioBtn{k}", 0.008, 0.02, (0.06 + k * 0.025, 0.91, F + 0.49), chrome, rot=(math.pi / 2, 0, 0), segs=8, coll=C,
                origin="center")
    geo.box("CassSlot", (0.11, 0.01, 0.012), (-0.05, 0.908, F + 0.477), dark, coll=C)
    for s in (-1, 1):
        for k in range(4):                                       # vents with slats
            geo.box(f"Vent{s}{k}", (0.16, 0.012, 0.012), (s * 0.75, 0.925, F + 0.58 + k * 0.025), dark, coll=C)
    geo.box("Glovebox", (0.46, 0.015, 0.16), (0.42, 0.93, F + 0.55), mats.flat("GloveBox", "#efe6d4", rough=0.4), bevel=0.01, coll=C)
    geo.box("GloveLatch", (0.06, 0.012, 0.02), (0.42, 0.92, F + 0.6), chrome, coll=C)
    geo.text("Badge", "Sundrift", size=0.06, loc=(0.42, 0.915, F + 0.68), mat=chrome, font=kit.font("Pacifico-Regular.ttf"), coll=C,
             extrude=0.003)
    # on the dash: sunglasses, a bobble flamingo, a parking ticket under the wiper (our own words)
    geo.box("Ticket", (0.1, 0.16, 0.003), (0.55, 1.5, F + 0.76), mats.flat("Ticket", "#fff6ea"), rot=(-0.55, 0, 0.2), coll=C)
    for s in (-1, 1):
        geo.cyl(f"Lens{s}", 0.025, 0.006, (0.28 + s * 0.035, 1.12, F + 0.76), mats.flat("Shades", "#2a2238", rough=0.1, spec=0.8),
                segs=14, coll=C)
    geo.cyl("BobBase", 0.03, 0.02, (0.05, 1.08, F + 0.75), dark, segs=12, coll=C)
    pinkm = mats.flat("BobPink", "#ff7fa6", rough=0.4)
    geo.sphere("BobBody", 0.04, loc=(0.05, 1.08, F + 0.81), mat=pinkm, scale=(1, 1.4, 0.9), segs=12, rings=8, coll=C)
    geo.tube("BobNeck", [(0.05, 1.05, F + 0.82), (0.05, 1.03, F + 0.88), (0.05, 1.05, F + 0.92)], 0.008, pinkm, C)
    geo.sphere("BobHead", 0.018, loc=(0.05, 1.04, F + 0.93), mat=pinkm, segs=10, rings=6, coll=C)
    geo.cyl("BobBeak", 0.006, 0.03, (0.05, 1.02, F + 0.925), mats.flat("BobBeak", "#2a2238"), rot=(math.pi / 2 + 0.6, 0, 0), segs=6, coll=C)
    # the steering wheel: a chrome-spoked rim on a column, tilted toward the driver, a horn button
    wx, wy, wz = -0.42, 0.62, F + 0.78
    tilt = math.radians(62)
    rim = geo.tube("WheelRim", [(0.19 * math.cos(a), 0.19 * math.sin(a), 0) for a in [i / 20 * 2 * math.pi for i in range(20)]], 0.018,
                   mats.flat("WheelRimM", "#f3ead8", rough=0.35), C, cyclic=True)
    rim.location = (wx, wy, wz)
    rim.rotation_euler = (tilt, 0, 0)
    for k in range(3):
        a = math.radians(-90 + k * 120 + 30)
        sp = geo.box(f"Spoke{k}", (0.17, 0.012, 0.025), (0.085 * math.cos(a), 0.085 * math.sin(a), 0), chrome, rot=(0, 0, a), coll=C)
        sp.parent = rim
    hub = geo.cyl("Horn", 0.045, 0.03, (0, 0, -0.005), mats.flat("HornBtn", CORAL, rough=0.3), segs=18, coll=C)
    hub.parent = rim
    geo.tube("Column", [(wx, 0.95, F + 0.58), (wx, 0.78, F + 0.69), (wx, wy + 0.02, wz - 0.02)], 0.028, dark, C)
    geo.box("Stalk", (0.12, 0.012, 0.012), (wx - 0.08, 0.72, F + 0.7), dark, rot=(0, 0, 0.2), coll=C)
    for k, px in enumerate((-0.55, -0.4, -0.27)):
        geo.box(f"Pedal{k}", (0.07 if k else 0.12, 0.02, 0.09), (px, 0.88, F + 0.14), chrome, rot=(-0.6, 0, 0), coll=C)
    # the windshield in a chrome frame, the rear-view mirror with fuzzy dice and a palm air freshener
    wtilt = -0.45
    geo.box("Windshield", (1.66, 0.012, 0.56), (0, 1.38, F + 1.0), glass, rot=(wtilt, 0, 0), coll=C).visible_shadow = False
    geo.box("WsTop", (1.72, 0.05, 0.04), (0, 1.5, F + 1.26), chrome, bevel=0.012, coll=C)
    geo.box("WsBottom", (1.72, 0.06, 0.035), (0, 1.27, F + 0.75), chrome, coll=C)
    for s in (-1, 1):
        geo.box(f"APillar{s}", (0.04, 0.05, 0.6), (s * 0.85, 1.38, F + 1.0), chrome, rot=(wtilt, 0, 0), bevel=0.012, coll=C)
    geo.cyl("MirrorStalk", 0.01, 0.1, (0, 1.47, F + 1.15), chrome, segs=8, coll=C)
    geo.box("RearMirror", (0.26, 0.03, 0.07), (0, 1.44, F + 1.13), chrome, bevel=0.015, coll=C)
    geo.box("RearMirrorGlass", (0.23, 0.005, 0.055), (0, 1.424, F + 1.13), mats.flat("MirrorGlassM", "#bcd6e6", rough=0.02, metal=1.0),
            coll=C)
    dice = mats.flat("Dice", "#fff6ea", rough=0.95)
    for k, dx in enumerate((-0.05, -0.08)):
        geo.cyl(f"DiceString{k}", 0.002, 0.11, (dx, 1.44, F + 0.99 - 0.02 * k), dark, segs=4, coll=C)
        geo.box(f"Die{k}", (0.045, 0.045, 0.045), (dx, 1.44, F + 0.97 - 0.02 * k), dice, bevel=0.012, rot=(0.3 * k, 0.2, 0.5 + k), coll=C)
        for d in range(3):
            geo.sphere(f"DieDot{k}{d}", 0.006, loc=(dx - 0.01 + 0.01 * d, 1.416, F + 0.97 - 0.02 * k + 0.01 - 0.01 * d), mat=dark,
                       segs=6, rings=4, coll=C)
    fresh = mats.flat("Freshener", "#5fd07a", rough=0.6)
    geo.cyl("FreshString", 0.002, 0.1, (0.06, 1.44, F + 1.0), dark, segs=4, coll=C)
    geo.cyl("FreshTrunk", 0.006, 0.05, (0.06, 1.44, F + 0.95), mats.flat("FreshTrunk", "#c49a63"), segs=6, coll=C)
    for k in range(4):
        geo.box(f"FreshLeaf{k}", (0.05, 0.004, 0.015), (0.06 + 0.02 * math.cos(k * 1.6), 1.44, F + 1.0), fresh,
                rot=(0, -0.4 + 0.25 * k, k * 1.6), coll=C)
    # sky bounce into the open cockpit (the doors shade the footwells), dash glow at night
    ld = bpy.data.lights.new("CockpitFill", "AREA")
    ld.energy = {"day": 25, "golden": 25, "night": 12}[time]
    ld.size, ld.size_y = 1.6, 2.6
    ld.color = (0.85, 0.92, 1.0) if time != "golden" else (1.0, 0.85, 0.7)
    ld.use_shadow = False
    ob = bpy.data.objects.new("CockpitFill", ld)
    ob.location = (0, -0.2, F + 1.6)
    C.objects.link(ob)
    if night > 0:
        setkit.point_light("DashGlow", (-0.3, 0.75, F + 0.7), energy=6 + 14 * night, color=(0.6, 0.95, 1.0), radius=0.1, coll=C)
    import ambient
    ambient.add(lambda f, r=rim: setattr(r, "rotation_euler", (tilt, 0.0, 0.03 * math.sin(f * 0.07))))


def _bench(C, name, y, leather, coral, x=0.0, wide=False):
    """A seat: cushion (top at S) with rolled coral pleats, a back that stops below the head (no headrest)."""
    w = 1.5 if wide else 0.56
    geo.box(f"{name}_base", (w, 0.5, S - F - 0.08), (x, y, F + (S - F - 0.08) / 2), mats.flat("SeatBase", "#d9cdb6", rough=0.6), coll=C)
    geo.box(f"{name}_cush", (w, 0.52, 0.1), (x, y, S - 0.05), leather, bevel=0.04, coll=C)
    geo.box(f"{name}_back", (w, 0.12, 0.52), (x, y - 0.34, S + 0.22), leather, bevel=0.05, rot=(-0.15, 0, 0), coll=C)
    n = 9 if wide else 4
    for k in range(n):
        px = x - w / 2 + (k + 0.5) * w / n
        geo.cyl(f"{name}_p{k}", 0.028, 0.44, (px, y - 0.24, S + 0.0), coral if k % 2 == 0 else leather, rot=(0.12, 0, 0), segs=10,
                coll=C)
        geo.cyl(f"{name}_bp{k}", 0.03, 0.4, (px, y - 0.29, S + 0.04), coral if k % 2 == 0 else leather, rot=(-0.15, 0, 0), segs=10,
                coll=C)
    chrome = mats.flat("SeaChrome", CHROME_C, rough=0.18, metal=1.0)
    # the back of the seat (what the back seat sees): a chrome frame, coral pleats, a map pocket
    bz, by = S + 0.22, y - 0.41
    for k in range(n):
        px = x - w / 2 + (k + 0.5) * w / n
        geo.cyl(f"{name}_rp{k}", 0.026, 0.38, (px, by - 0.005, bz - 0.2), coral if k % 2 == 0 else leather, rot=(-0.15, 0, 0), segs=10,
                coll=C)
    geo.tube(f"{name}_frame", [(x - w / 2 + 0.03, by + 0.03, S + 0.02), (x - w / 2 + 0.03, by - 0.04, S + 0.47),
                               (x + w / 2 - 0.03, by - 0.04, S + 0.47), (x + w / 2 - 0.03, by + 0.03, S + 0.02)], 0.014, chrome, C)
    if not wide:
        geo.box(f"{name}_pocket", (w * 0.7, 0.03, 0.16), (x, by - 0.03, S + 0.07), leather, bevel=0.01, rot=(-0.15, 0, 0), coll=C)
        geo.box(f"{name}_map", (0.18, 0.02, 0.12), (x + 0.05, by - 0.01, S + 0.16), mats.flat("RoadMap", "#f2e6c4", rough=0.8),
                rot=(-0.15, 0, 0.1), coll=C)


def _block(C, name, front, yaw, size, wall, acc, seed):
    """A kit deco block built at the origin (front -Y) and turned to face the street: yaw -pi/2 faces -X, +pi/2 faces +X.
    front = the world (x, y) of its local origin corner."""
    before = set(bpy.data.objects)
    kit.deco_building(name, (0.0, 0.0, 0.0), size, wall=wall, accent=acc, floors=3, coll=C, seed=seed, corner_round=False)
    root = geo.empty(f"{name}_root", (front[0], front[1], 0.0), C)
    for ob in set(bpy.data.objects) - before:
        if ob.parent is None and ob is not root:
            ob.parent = root
    root.rotation_euler = (0, 0, yaw)
    return root


# ------------------------------------------------------------------ the outside world (periodic, parented to the mover)
def _world(C, time, rnd):
    night = time == "night"
    asph = mats.pbr("CarRoadPBR", "road_damaged_clean", tint="#8c8a90", tint_amt=0.25, scale=5.0)
    Y0, Y1 = -80.0, 330.0
    geo.box("Road", (24.0, Y1 - Y0, 0.1), (-5.0, (Y0 + Y1) / 2, -0.05), asph, coll=C)
    white = mats.flat("LanePaint", "#f4eedb", rough=0.7)
    yel = mats.flat("LaneYellow", "#f2c230", rough=0.7)
    for k in range(int((Y1 - Y0) / 9)):                   # lane dashes every 9 m (3 m paint): the main speed cue
        y = Y0 + k * 9 + 1.5
        for x in (-1.75, -8.55):
            geo.box(f"Dash{x}_{k}", (0.13, 3.0, 0.012), (x, y, 0.006), white, coll=C)
    geo.box("EdgeR", (0.13, Y1 - Y0, 0.012), (1.65, (Y0 + Y1) / 2, 0.006), white, coll=C)
    for dx in (-0.09, 0.09):
        geo.box(f"Yel{dx}", (0.1, Y1 - Y0, 0.012), (-4.0 + dx, (Y0 + Y1) / 2, 0.006), yel, coll=C)
        geo.box(f"Yel2{dx}", (0.1, Y1 - Y0, 0.012), (-6.6 + dx, (Y0 + Y1) / 2, 0.006), yel, coll=C)
    # the planted median with palms (close on the driver's left: they whip past)
    geo.box("Median", (2.4, Y1 - Y0, 0.18), (-5.3, (Y0 + Y1) / 2, 0.09), mats.painted("MedianCurb", "#e8e2d6", var=0.05), coll=C)
    geo.box("MedianSoil", (2.1, Y1 - Y0, 0.02), (-5.3, (Y0 + Y1) / 2, 0.185), mats.painted("MedianGrass", "#6fae4a", var=0.25,
                                                                                            base2="#8cc65a", bump=0.4), coll=C)
    walk = mats.pbr("WalkPBR_#d9cbb8", "concrete_pavement", tint="#d9cbb8", tint_amt=0.45, scale=2.4)
    for nm, x0, x1 in (("WalkR", 1.8, 6.0), ("WalkL", -19.0, -14.8)):
        geo.box(nm, (x1 - x0, Y1 - Y0, 0.15), ((x0 + x1) / 2, (Y0 + Y1) / 2, 0.075), walk, coll=C)
    curb = mats.painted("CarCurb", "#ece6da", var=0.05)
    geo.box("CurbR", (0.18, Y1 - Y0, 0.17), (1.88, (Y0 + Y1) / 2, 0.085), curb, coll=C)
    geo.box("CurbL", (0.18, Y1 - Y0, 0.17), (-14.9, (Y0 + Y1) / 2, 0.085), curb, coll=C)
    joint = mats.flat("Joint", "#a59d90", rough=0.9)
    k = 0
    y = Y0
    while y < 200:
        geo.box(f"JointR{k}", (4.2, 0.025, 0.004), (3.9, y, 0.152), joint, coll=C)
        y += 2.0
        k += 1
    walls = [("#f7c6b4", "#5cc3b4"), ("#bfe2dc", "#ff8fa3"), ("#f6e2b8", "#3d6fa8"), ("#e9d4ec", "#ffb07a"), ("#fbefe0", "#5ec8c0"),
             ("#cfe0f2", "#ff6f91")]
    names = ["SUNNY", "TIDEWAY", "OASIS", "LIDO", "FLORA", "COCO"]
    ads = [("SHAVE ICE", "#ff6f91"), ("TAN & TONE", "#5ec8c0"), ("PALM PAWN", "#ffd05a")]
    for per in range(-2, 6):                                 # periods of 36 m
        b = per * P
        detail = per <= 3
        # right sidewalk: palms every 18 m, a lamp, a hydrant, a bus bench, a parked car, three deco blocks
        for j, dy in enumerate((4.0, 22.0)):
            kit.palm(f"PalmR{per}_{j}", (3.0, b + dy, 0.15), h=rnd.uniform(6.0, 7.5), lean=(0.4, -0.3), seed=per * 7 + j + 30, coll=C,
                     fronds=9)
        for j, dy in enumerate((0.0, 12.0, 24.0)):          # median palms every 12 m
            kit.palm(f"PalmM{per}_{j}", (-5.3, b + dy, 0.18), h=rnd.uniform(6.5, 8.0), lean=(0.3, 0.2), seed=per * 5 + j + 60, coll=C,
                     fronds=9)
        kit.lamp_post(f"LampR{per}", (2.3, b + 13.0, 0.15), h=5.2, coll=C, arm=1.1, yaw=math.pi)
        kit.lamp_post(f"LampM{per}", (-5.3, b + 30.0, 0.18), h=5.6, coll=C, arm=1.2, yaw=0.0)
        if night:
            setkit.point_light(f"LampRL{per}", (1.2, b + 13.0, 5.2), energy=380, color=(1.0, 0.82, 0.55), coll=C).data.use_shadow = False
            setkit.point_light(f"LampML{per}", (-4.1, b + 30.0, 5.6), energy=380, color=(1.0, 0.82, 0.55), coll=C).data.use_shadow = False
        if detail:
            kit.hydrant(f"Hyd{per}", (2.3, b + 9.0, 0.15), coll=C)
            kit.trash_can(f"Bin{per}", (2.4, b + 27.0, 0.15), coll=C, color="#5ec8c0")
        for j in range(3):
            wall, acc = walls[(per * 3 + j) % len(walls)]
            w = (11.5, 11.5, 11.0)[j]
            y0 = b + (0.0, 12.0, 24.0)[j]
            h = rnd.uniform(8.0, 14.0)
            hl = rnd.uniform(8.0, 15.0)
            if detail:                                     # deco blocks with stucco, windows, ledges, facing the street
                _block(C, f"BldR{per}_{j}", (6.2, y0 + w), -math.pi / 2, (w, 8.0, h), wall, acc, per * 10 + j)
                kit.sign_board(f"Awn{per}_{j}", (6.15, y0 + w / 2, 3.2), [f"{names[(per * 3 + j) % 6]}"], w=min(w * 0.5, 4.5), h=0.6,
                               bg=acc, fg="#fbf6ee", coll=C, posts=False, sizes=[0.32], yaw=-math.pi / 2)
                wl, al = walls[(per * 3 + j + 3) % len(walls)]
                _block(C, f"BldL{per}_{j}", (-19.5, y0), math.pi / 2, (w, 8.0, hl), wl, al, per * 10 + j + 50)
            else:
                geo.box(f"BldRS{per}_{j}", (8.0, w, h), (10.2, y0 + w / 2, h / 2), mats.facade(f"Far_{wall}", wall), coll=C)
                geo.box(f"BldL{per}_{j}", (8.0, w, hl), (-23.5, y0 + w / 2, hl / 2), mats.facade(f"Far_{wall}", wall), coll=C)
            if night:
                lit = mats.flat("NightWin", "#ffe2a8", emission="#ffcf80", estr=2.5)
                for q in range(4):
                    if rnd.random() < 0.6:
                        geo.box(f"WinLit{per}_{j}_{q}", (0.05, 1.0, 0.7), (6.12, y0 + 1.5 + q * 2.6, 4.2 + (q % 2) * 2.6), lit, coll=C)
                        geo.box(f"WinLitL{per}_{j}_{q}", (0.05, 1.0, 0.7), (-19.45, y0 + 1.5 + q * 2.6, 3.0 + (q % 2) * 3.0), lit, coll=C)
        if detail:
            kit.palm(f"PalmL{per}", (-16.5, b + 8.0, 0.15), h=rnd.uniform(6.5, 8.0), seed=per + 90, coll=C, fronds=9)
            ad, col = ads[per % 3]                          # a billboard on the left, our own words
            kit.sign_board(f"Bill{per}", (-13.5, b + 20.0, 0.15), [ad, "NEXT EXIT"], w=4.0, h=1.8, bg=col, fg="#fbf6ee", coll=C,
                           posts=True, sizes=[0.55, 0.3], post_h=3.4, yaw=-0.5)
    # parked cars along the right curb (one per period) + a bus-stop bench
    for per in range(-2, 4):
        b = per * P
        kit.car(f"Parked{per}", (2.85, b + 16.5, 0.15), math.pi / 2, ("#c8b6f0", "#ff9b6a", "#79d1c3", "#ffd05a")[per % 4],
                ("sedan", "wagon", "convertible", "sedan")[per % 4], C)
        kit.bench(f"Bench{per}", (4.8, b + 31.0, 0.15), yaw=math.pi / 2, coll=C)
