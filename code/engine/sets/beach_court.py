# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Mr Miro
"""The beach court (ours): a fenced half-court on the sand (slab x -7.5 .. 7.5, y 0 .. 15, top z 0.12) with a hoop at
the far baseline facing the camera, painted lines and a coral key, benches along the sidelines, a water fountain,
our own "SHORELINE HOOPS" scoreboard, palms outside the fence, the beach and the sea beyond (y > 30). Made-up words
only."""
import math
import random

import bpy

import geo
import kit
import mats
import props
import setkit

SUN = {"day": (-0.55, -0.72, 0.5), "golden": (-0.45, -0.85, 0.25)}
MAIN = "key_top"
CZ = 0.12                                       # court surface
SPOTS = {
    "key_top": dict(loc=(0.0, 8.2, CZ), yaw=0.0, kind="stand"),
    "wing_left": dict(loc=(-3.6, 9.4, CZ), yaw=0.35, kind="stand"),
    "under_hoop": dict(loc=(1.1, 12.6, CZ), yaw=-0.2, kind="stand"),
    "sideline": dict(loc=(5.2, 5.2, CZ), yaw=-0.4, kind="stand"),
    "bench_sit": dict(loc=(-7.0, 5.0, CZ + 0.45), yaw=-math.pi / 2 + 0.3, kind="sit"),
    "fountain": dict(loc=(7.0, 2.4, CZ), yaw=-0.6, kind="stand"),
    "walk_in": dict(loc=(-11.0, -2.5, 0.05), yaw=-math.pi / 2, kind="walk_in", to=(0.0, 8.2, CZ)),
    "walk_out": dict(loc=(0.0, 8.2, CZ), yaw=math.pi, kind="walk_out", to=(0.0, -4.0, CZ)),
}
CAMS = {
    "wide": ((1.5, 3.4, 1.25), (-0.45, 14.0, -1.0), 28),
    "medium": ((0.35, 5.8, CZ + 1.09), (0.0, 8.2, CZ + 0.64), 40),
    "close": ((0.25, 6.8, CZ + 1.21), (0.0, 8.2, CZ + 0.91), 50),
}
HOOP_Y = 13.4                                   # rim centre


def _chainlink(name="ChainLink"):
    """Chain-link mesh: two diagonal wire sets as an alpha mask on galvanised steel (object coords, ~6 cm diamonds)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N, L = nt.nodes.new, nt.links.new
    tc = N("ShaderNodeTexCoord")
    lines = []
    for ang in (0.785, -0.785):
        mp = N("ShaderNodeMapping")
        mp.inputs["Rotation"].default_value = (0, 0, ang)
        L(tc.outputs["Object"], mp.inputs["Vector"])
        w = N("ShaderNodeTexWave")
        w.wave_type = "BANDS"
        w.bands_direction = "X"
        w.inputs["Scale"].default_value = 5.0
        w.inputs["Distortion"].default_value = 0.0
        L(mp.outputs[0], w.inputs["Vector"])
        r = N("ShaderNodeValToRGB")
        r.color_ramp.elements[0].position = 0.82
        r.color_ramp.elements[0].color = (0, 0, 0, 1)
        r.color_ramp.elements[1].position = 0.95
        r.color_ramp.elements[1].color = (1, 1, 1, 1)
        L(w.outputs["Fac"], r.inputs["Fac"])
        lines.append(r)
    mx = N("ShaderNodeMath")
    mx.operation = "MAXIMUM"
    L(lines[0].outputs["Color"], mx.inputs[0])
    L(lines[1].outputs["Color"], mx.inputs[1])
    mul = N("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = 0.85
    L(mx.outputs[0], mul.inputs[0])
    p = N("ShaderNodeBsdfPrincipled")
    p.inputs["Base Color"].default_value = mats.srgb("#c3c8cc")
    p.inputs["Metallic"].default_value = 0.7
    p.inputs["Roughness"].default_value = 0.4
    L(mul.outputs[0], p.inputs["Alpha"])
    o = N("ShaderNodeOutputMaterial")
    L(p.outputs[0], o.inputs["Surface"])
    try:
        m.surface_render_method = "DITHERED"
    except Exception:
        pass
    return m


def fence_run(prefix, a, b, h, C, mesh, gap=None):
    """Posts every ~3 m, a top rail, chain-link panels between (a gap (t0, t1) in 0..1 along the run is left open)."""
    steel = mats.flat("FenceSteel", "#aeb4ba", rough=0.35, metal=0.9)
    ax, ay = a
    bx, by = b
    L = math.hypot(bx - ax, by - ay)
    n = max(1, round(L / 3.0))
    yaw = math.atan2(by - ay, bx - ax)
    for i in range(n + 1):
        t = i / n
        geo.cyl(f"{prefix}_post{i}", 0.04, h + 0.1, (ax + (bx - ax) * t, ay + (by - ay) * t, 0.0), steel, segs=10, coll=C)
    geo.tube(f"{prefix}_rail", [(ax, ay, h), (bx, by, h)], 0.025, steel, C)
    geo.tube(f"{prefix}_railb", [(ax, ay, 0.15), (bx, by, 0.15)], 0.018, steel, C)
    segs = [(0.0, 1.0)] if gap is None else [(0.0, gap[0]), (gap[1], 1.0)]
    for k, (t0, t1) in enumerate(segs):
        if t1 - t0 < 1e-3:
            continue
        cx, cy = ax + (bx - ax) * (t0 + t1) / 2, ay + (by - ay) * (t0 + t1) / 2
        pl = geo.plane(f"{prefix}_mesh{k}", L * (t1 - t0), h - 0.1, loc=(cx, cy, 0.05 + (h - 0.1) / 2), mat=mesh,
                       rot=(math.pi / 2, 0, yaw), coll=C)
        pl.visible_shadow = True


def basketball(name, loc, C, r=0.12):
    x, y, z = loc
    geo.sphere(name, r, loc=(x, y, z + r), mat=mats.painted("BBallSkin", "#e8742f", var=0.08, scale=30, detail_scale=120, bump=0.3,
                                                         rough=0.6), segs=24, rings=14, coll=C)
    seam = mats.flat("BBallSeam", "#2a1c18", rough=0.7)
    ring = [(math.cos(a), math.sin(a)) for a in [i / 20 * 2 * math.pi for i in range(20)]]
    geo.tube(f"{name}_s0", [(x + r * 1.01 * c, y + r * 1.01 * s, z + r) for c, s in ring], 0.004, seam, C, cyclic=True)
    geo.tube(f"{name}_s1", [(x + r * 1.01 * c, y, z + r + r * 1.01 * s) for c, s in ring], 0.004, seam, C, cyclic=True)
    geo.tube(f"{name}_s2", [(x, y + r * 1.01 * c, z + r + r * 1.01 * s) for c, s in ring], 0.004, seam, C, cyclic=True)


def hoop(name, y_rim, C, time):
    """Pole behind the baseline, an arm, a glassy backboard with a painted square, an orange rim and a white net."""
    steel = mats.flat("HoopSteel", "#3d6fa8", rough=0.4, metal=0.5)
    pad = mats.painted("HoopPad", "#ff6f91", var=0.05)
    py = y_rim + 1.6
    geo.box(f"{name}_pole", (0.18, 0.18, 3.6), (0, py, 1.8), steel, bevel=0.02, coll=C)
    geo.box(f"{name}_pad", (0.32, 0.32, 1.6), (0, py, 0.92), pad, bevel=0.04, coll=C)
    geo.box(f"{name}_arm", (0.12, 1.25, 0.12), (0, py - 0.6, 3.45), steel, coll=C)
    geo.box(f"{name}_brace", (0.08, 1.25, 0.08), (0, py - 0.6, 3.05), steel, rot=(0.45, 0, 0), coll=C)
    by = y_rim + 0.38
    geo.box(f"{name}_board", (1.8, 0.04, 1.05), (0, by, 3.35), mats.flat("Backboard", "#eef6f8", rough=0.1, spec=0.7, alpha=0.75), coll=C)
    frame = mats.flat("BoardFrame", "#fbf6ee", rough=0.5)
    for nm, sz, loc in (("t", (1.84, 0.05, 0.05), (0, by - 0.01, 3.875)), ("b", (1.84, 0.05, 0.05), (0, by - 0.01, 2.825)),
                        ("l", (0.05, 0.05, 1.06), (-0.92, by - 0.01, 3.35)), ("r", (0.05, 0.05, 1.06), (0.92, by - 0.01, 3.35))):
        geo.box(f"{name}_fr{nm}", sz, loc, frame, coll=C)
    red = mats.flat("BoardSquare", "#e2424f", rough=0.5)
    for nm, sz, loc in (("t", (0.6, 0.02, 0.04), (0, by - 0.03, 3.48)), ("b", (0.6, 0.02, 0.04), (0, by - 0.03, 3.05)),
                        ("l", (0.04, 0.02, 0.45), (-0.3, by - 0.03, 3.265)), ("r", (0.04, 0.02, 0.45), (0.3, by - 0.03, 3.265))):
        geo.box(f"{name}_sq{nm}", sz, loc, red, coll=C)
    rim_m = mats.flat("Rim", "#ff7a2a", rough=0.35, metal=0.4)
    R = 0.23
    rz = 3.05
    geo.tube(f"{name}_rim", [(R * math.cos(a), y_rim + R * math.sin(a), rz) for a in [i / 24 * 2 * math.pi for i in range(24)]],
             0.012, rim_m, C, cyclic=True)
    geo.box(f"{name}_rimplate", (0.2, 0.18, 0.04), (0, by - 0.1, rz - 0.02), rim_m, coll=C)
    net = mats.flat("Net", "#fbfbf6", rough=0.8)
    for k in range(12):
        a = k / 12 * 2 * math.pi
        a2 = a + 0.4
        geo.tube(f"{name}_net{k}", [(R * math.cos(a), y_rim + R * math.sin(a), rz), (0.17 * math.cos(a2), y_rim + 0.17 * math.sin(a2), rz - 0.22),
                                    (0.13 * math.cos(a), y_rim + 0.13 * math.sin(a), rz - 0.42)], 0.005, net, C)
    for k, (rr, dz) in enumerate(((0.18, -0.2), (0.14, -0.4))):
        geo.tube(f"{name}_netr{k}", [(rr * math.cos(a), y_rim + rr * math.sin(a), rz + dz) for a in [i / 16 * 2 * math.pi for i in range(16)]],
                 0.004, net, C, cyclic=True)


def flood_pole(name, loc, aim, time, C):
    x, y, z = loc
    pole = mats.flat("FloodPole", "#d9dde0", rough=0.4, metal=0.6)
    geo.cyl(f"{name}_pole", 0.1, 7.5, (x, y, z), pole, segs=12, coll=C, r2=0.07)
    geo.box(f"{name}_bar", (1.4, 0.12, 0.12), (x, y, z + 7.4), pole, rot=(0, 0, math.atan2(aim[1] - y, aim[0] - x) + math.pi / 2), coll=C)
    on = time in ("night", "golden")
    head = mats.flat(f"FloodHead{on}", "#fbfaf2", emission="#fff3d8" if on else None, estr=(12.0 if time == "night" else 2.0) if on else 0)
    for s in (-0.45, 0.45):
        dx = math.cos(math.atan2(aim[1] - y, aim[0] - x) + math.pi / 2) * s
        dy = math.sin(math.atan2(aim[1] - y, aim[0] - x) + math.pi / 2) * s
        hb = geo.box(f"{name}_head{s}", (0.36, 0.36, 0.18), (x + dx, y + dy, z + 7.55), mats.flat("FloodBox", "#4a4f56", metal=0.5), coll=C)
        geo.box(f"{name}_lens{s}", (0.3, 0.3, 0.02), (x + dx, y + dy, z + 7.45), head, coll=C)
    if time == "night":
        import core
        ld = bpy.data.lights.new(f"{name}_spot", "SPOT")
        ld.energy = 1700
        ld.color = (1.0, 0.95, 0.85)
        ld.spot_size = 0.85
        ld.spot_blend = 0.35
        ld.shadow_soft_size = 0.3
        ob = bpy.data.objects.new(f"{name}_spot", ld)
        ob.location = (x, y, z + 7.3)
        C.objects.link(ob)
        core.look_at(ob, aim)


def scoreboard(name, loc, C, time):
    x, y, z = loc
    root_h = 2.2
    post = mats.flat("SBPost", "#3d6fa8", rough=0.4, metal=0.5)
    for s in (-1, 1):
        geo.box(f"{name}_post{s}", (0.14, 0.14, root_h + 1.6), (x + s * 1.3, y + 0.1, z + (root_h + 1.6) / 2), post, coll=C)
    geo.box(f"{name}_board", (3.0, 0.16, 1.7), (x, y, z + root_h + 0.85), mats.painted("SBBoard", "#203a5a", var=0.05), bevel=0.03, coll=C)
    geo.box(f"{name}_top", (3.1, 0.2, 0.42), (x, y, z + root_h + 1.92), mats.painted("SBTop", "#ffd05a", var=0.04), bevel=0.03, coll=C)
    ink = mats.flat("SBInk", "#e2424f")
    f = kit.font("Bungee-Regular.ttf")
    geo.text(f"{name}_title", "SHORELINE HOOPS", size=0.26, loc=(x, y - 0.12, z + root_h + 1.92), mat=ink, font=f, extrude=0.01, coll=C)
    on = time == "night"
    dig = mats.flat(f"SBDigit{on}", "#ffb347", emission="#ffb347", estr=5.0 if on else 1.4)
    wht = mats.flat("SBWhite", "#fbf6ee")
    for k, (lab, score, dx) in enumerate((("SAND FLEAS", "21", -0.75), ("SUN CRABS", "19", 0.75))):
        geo.text(f"{name}_lab{k}", lab, size=0.16, loc=(x + dx, y - 0.09, z + root_h + 1.45), mat=wht, font=f, coll=C)
        geo.box(f"{name}_dbg{k}", (0.9, 0.04, 0.62), (x + dx, y - 0.08, z + root_h + 0.85), mats.flat("SBDigBg", "#121a26"), coll=C)
        geo.text(f"{name}_dig{k}", score, size=0.5, loc=(x + dx, y - 0.11, z + root_h + 0.85), mat=dig, font=f, coll=C)
    geo.text(f"{name}_per", "GAME TO 21", size=0.11, loc=(x, y - 0.09, z + root_h + 0.2), mat=wht, font=f, coll=C)


def water_fountain(name, loc, C):
    x, y, z = loc
    body = mats.painted("FountainBody", "#5ec8c0", var=0.05)
    steel = mats.flat("FountSteel", "#d3d8dd", rough=0.25, metal=1.0)
    geo.cyl(f"{name}_ped", 0.16, 0.85, (x, y, z), body, segs=16, coll=C, r2=0.13)
    geo.cyl(f"{name}_bowl", 0.26, 0.1, (x, y, z + 0.85), steel, r2=0.3, segs=20, coll=C)
    geo.cyl(f"{name}_basin", 0.24, 0.02, (x, y, z + 0.93), mats.flat("FountBasin", "#8fa4ad", rough=0.2, metal=0.8), segs=20, coll=C)
    geo.cyl(f"{name}_spout", 0.02, 0.1, (x + 0.08, y, z + 0.93), steel, segs=8, coll=C)
    geo.box(f"{name}_btn", (0.06, 0.04, 0.06), (x, y - 0.3, z + 0.9), steel, coll=C)
    geo.cyl(f"{name}_dish", 0.2, 0.05, (x + 0.35, y, z), mats.flat("DogBowl", "#ff8fa3"), segs=16, coll=C)


def build(sc, time="day"):
    C = geo.collection("Set")
    rnd = random.Random(29)
    night = time == "night"
    # sea, foam, sand
    kit.sea("BCSea", -150, 150, 30, 260, coll=C, shallow="#47dcd2", deep="#1b8fc0")
    kit.foam_line("BCFoam", -80, 80, 30.2, coll=C)
    kit.sand("BCSand", -60, 60, -25, 31, coll=C, res=80, amp=0.05)
    # the court slab: pale border, blue court, coral key
    border = mats.pbr("CourtBorder", "concrete_floor_01", tint="#e9dfcf", tint_amt=0.6, scale=3.0)
    geo.box("CourtSlab", (17.4, 18.4, 0.2), (0, 7.2, CZ - 0.1), border, coll=C)
    court = mats.painted("CourtBlue", "#5fb3c8", var=0.07, scale=0.6, detail_scale=60, bump=0.08, rough=0.7)
    geo.box("Court", (14.0, 14.6, 0.01), (0, 7.3, CZ + 0.002), court, coll=C)
    key_m = mats.painted("CourtKey", "#ff8f7a", var=0.07, scale=0.6, detail_scale=60, bump=0.08, rough=0.7)
    geo.box("Key", (4.9, 5.8, 0.01), (0, 11.7, CZ + 0.004), key_m, coll=C)
    line = mats.flat("CourtLine", "#fbf8f0", rough=0.6)
    LZ = CZ + 0.008
    for nm, sz, loc in (("Base", (14.0, 0.06, 0.004), (0, 14.6, LZ)), ("Half", (14.0, 0.06, 0.004), (0, 0.0, LZ)),
                        ("SideL", (0.06, 14.6, 0.004), (-7.0, 7.3, LZ)), ("SideR", (0.06, 14.6, 0.004), (7.0, 7.3, LZ)),
                        ("KeyL", (0.06, 5.8, 0.004), (-2.45, 11.7, LZ)), ("KeyR", (0.06, 5.8, 0.004), (2.45, 11.7, LZ)),
                        ("FT", (4.9, 0.06, 0.004), (0, 8.8, LZ))):
        geo.box(f"Line{nm}", sz, loc, line, coll=C)
    for k in range(4):                                       # lane hash marks
        for s in (-1, 1):
            geo.box(f"Hash{k}{s}", (0.2, 0.06, 0.004), (s * 2.55, 13.0 - k * 0.95, LZ), line, coll=C)

    def arc(nm, cx, cy, r, a0, a1, n=40):
        pts = [(cx + r * math.cos(a0 + (a1 - a0) * i / n), cy + r * math.sin(a0 + (a1 - a0) * i / n), LZ) for i in range(n + 1)]
        for i in range(n):
            (x0, y0, _), (x1, y1, _) = pts[i], pts[i + 1]
            geo.box(f"{nm}{i}", (math.hypot(x1 - x0, y1 - y0) + 0.01, 0.06, 0.004), ((x0 + x1) / 2, (y0 + y1) / 2, LZ), line,
                    rot=(0, 0, math.atan2(y1 - y0, x1 - x0)), coll=C)
    arc("FTArc", 0, 8.8, 1.8, math.pi, 2 * math.pi, 24)
    arc("Three", 0, HOOP_Y, 6.6, math.pi + 0.18, 2 * math.pi - 0.18, 56)
    for s in (-1, 1):
        geo.box(f"ThreeSide{s}", (0.06, 1.3, 0.004), (s * 6.49, 13.95, LZ), line, coll=C)
    arc("CenterArc", 0, 0.0, 1.8, 0.0, math.pi, 24)
    # wear on the court: scuffs and sand drifts
    for k in range(10):
        geo.box(f"Scuff{k}", (rnd.uniform(0.3, 0.9), rnd.uniform(0.2, 0.6), 0.003), (rnd.uniform(-6, 6), rnd.uniform(0.5, 14), CZ + 0.011),
                mats.flat("Scuff", "#4c8fa0", rough=0.9, alpha=0.4), rot=(0, 0, rnd.uniform(0, 3)), coll=C)
    for k, (x, y) in enumerate(((-7.6, 2.0), (7.5, 12.0), (-3.0, -0.6), (6.8, -0.5))):
        geo.sphere(f"SandDrift{k}", 0.9, loc=(x, y, CZ - 0.05), mat=mats.pbr("SandPBR_drift", "coast_sand_04", tint="#f1e4c6",
                                                                           tint_amt=0.88, scale=3.5), scale=(1.6, 0.8, 0.08), coll=C)
    # the hoop
    hoop("Hoop", HOOP_Y, C, time)
    # the fence: back + sides, the near side open for the gate
    mesh = _chainlink()
    FX, FY0, FY1 = 8.4, -1.6, 16.2
    fence_run("FenceBack", (-FX, FY1), (FX, FY1), 3.6, C, mesh)
    fence_run("FenceL", (-FX, FY0), (-FX, FY1), 3.6, C, mesh, gap=(0.08, 0.2))
    fence_run("FenceR", (FX, FY0), (FX, FY1), 3.6, C, mesh)
    # benches along the sidelines, gear on them
    for k, (x, y, yaw) in enumerate(((-7.7, 5.0, -math.pi / 2), (-7.7, 7.4, -math.pi / 2), (7.7, 9.0, math.pi / 2))):
        kit.bench(f"Bench{k}", (x, y, CZ), yaw=yaw, coll=C, color=("#ffd05a", "#ff8fa3", "#7fd3c7")[k])
    geo.box("TowelOnBench", (0.42, 0.7, 0.03), (-7.7, 7.7, CZ + 0.49), mats.pbr("TowelT_#7fd3ff", "terry_cloth", tint="#7fd3ff",
                                                                                 tint_amt=0.75, scale=0.5), coll=C)
    geo.box("GymBag", (0.36, 0.7, 0.3), (-7.65, 4.6, CZ + 0.62), mats.flat("GymBag", "#3d6fa8", rough=0.6), bevel=0.08, coll=C)
    geo.box("GymBagStrap", (0.04, 0.72, 0.04), (-7.65, 4.6, CZ + 0.8), mats.flat("BagStrap", "#1f1d22"), coll=C)
    for k in range(3):
        geo.cyl(f"Bottle{k}", 0.035, 0.24, (7.6, 8.6 + 0.12 * k, CZ + 0.47), mats.flat(f"Bottle{k}", ("#7fd3ff", "#ff6f91", "#c8f07a")[k],
                                                                                       rough=0.2), segs=12, coll=C)
    props.cc0("boombox", (7.55, 9.5, CZ + 0.47), rot=(0, 0, math.pi / 2), coll=C)
    water_fountain("Fountain", (7.7, 2.4, CZ), C)
    # balls: a ball cart near the camera, loose balls on the court
    cart = mats.flat("BallCart", "#c9ccd3", rough=0.3, metal=0.9)
    CXX, CYY = 2.0, 5.7
    for sx in (-1, 1):
        for sy in (-1, 1):
            geo.cyl(f"CartLeg{sx}{sy}", 0.015, 0.9, (CXX + sx * 0.4, CYY + sy * 0.25, CZ + 0.05), cart, segs=6, coll=C)
            geo.sphere(f"CartWheel{sx}{sy}", 0.05, loc=(CXX + sx * 0.4, CYY + sy * 0.25, CZ + 0.05), mat=mats.flat("Tyre", "#2a2530"), coll=C)
    geo.box("CartBase", (0.84, 0.54, 0.02), (CXX, CYY, CZ + 0.4), cart, coll=C)
    for nm, sz, loc in (("f", (0.84, 0.02, 0.5), (CXX, CYY - 0.26, CZ + 0.66)), ("b", (0.84, 0.02, 0.5), (CXX, CYY + 0.26, CZ + 0.66)),
                        ("l", (0.02, 0.54, 0.5), (CXX - 0.41, CYY, CZ + 0.66)), ("r", (0.02, 0.54, 0.5), (CXX + 0.41, CYY, CZ + 0.66))):
        geo.box(f"CartSide{nm}", sz, loc, mats.flat("CartMesh", "#c9ccd3", rough=0.3, metal=0.9, alpha=0.35), coll=C)
    for k in range(6):
        basketball(f"CartBall{k}", (CXX - 0.27 + (k % 3) * 0.27, CYY - 0.12 + (k // 3) * 0.25, CZ + 0.42), C)
    for k, (x, y) in enumerate(((1.4, 3.2), (-2.6, 6.0), (4.8, 11.4), (-6.2, 1.2))):
        basketball(f"Ball{k}", (x, y, CZ), C)
    kit.flipflop("Flop0", (0.3, 5.0, CZ + 0.01), 0.4, "#ff6f91", C)
    kit.flipflop("Flop1", (0.5, 4.95, CZ + 0.01), 0.7, "#ff6f91", C)
    for k, (x, y) in enumerate(((3.3, 4.2), (3.6, 4.05))):
        geo.box(f"Sneaker{k}", (0.12, 0.3, 0.1), (x, y, CZ + 0.05), mats.flat("Sneaker", "#fbf6ee", rough=0.5), bevel=0.04,
                rot=(0, 0, 0.3 * k), coll=C)
        geo.box(f"SneakerSole{k}", (0.13, 0.31, 0.03), (x, y, CZ + 0.015), mats.flat("SneakSole", "#ff6f91"), rot=(0, 0, 0.3 * k), coll=C)
    geo.box("Cooler", (0.7, 0.45, 0.42), (0.45, 5.0, CZ + 0.21), mats.flat("BCCooler", "#ff9b6a", rough=0.4), bevel=0.04, coll=C)
    geo.box("CoolerLid", (0.72, 0.47, 0.06), (0.45, 5.0, CZ + 0.44), mats.flat("BCCoolerLid", "#fbf6ee", rough=0.4), bevel=0.02, coll=C)
    kit.trash_can("BCBin", (6.9, -1.0, CZ), coll=C, color="#5ec8c0")
    kit.towel("CourtTowel", (-1.6, 6.2, CZ + 0.005), color="#ffd05a", stripe="#ff6f91", yaw=1.2, coll=C)
    geo.box("Speaker", (0.3, 0.14, 0.18), (0.45, 5.0, CZ + 0.56), mats.flat("SpeakerM", "#2a2a30", rough=0.4), bevel=0.03, coll=C)
    geo.cyl("SpeakerCone", 0.06, 0.02, (0.45, 4.92, CZ + 0.56), mats.flat("SpeakerCone", "#7fd3ff"), rot=(math.pi / 2, 0, 0),
            origin="center", segs=16, coll=C)
    for k in range(2):
        geo.cyl(f"CanC{k}", 0.033, 0.12, (0.95 + 0.12 * k, 4.9, CZ), mats.flat(f"CanC{k}", ("#e94f5c", "#7ad07a")[k], rough=0.3, metal=0.4),
                segs=12, coll=C)
    basketball("NearBall", (2.9, 1.9, CZ), C)
    geo.box("NearBag", (0.6, 0.32, 0.3), (4.2, 3.4, CZ + 0.15), mats.flat("NearBag", "#ff6f91", rough=0.6), bevel=0.08,
            rot=(0, 0, 0.4), coll=C)
    # training discs, a folding table with a water jug and cups at the right sideline, a chair, a second ball rack
    for k, (x, y) in enumerate(((-2.4, 8.8), (2.4, 8.8), (-4.6, 11.0), (4.6, 11.0), (-1.2, 5.6), (1.4, 6.6), (0.0, 4.4))):
        geo.cyl(f"Disc{k}", 0.12, 0.06, (x, y, CZ), mats.flat(f"Disc{k % 3}", ("#ffd05a", "#ff6f91", "#7fd3ff")[k % 3], rough=0.5),
                r2=0.05, segs=16, coll=C)
    tbl = mats.flat("FoldTable", "#f4f1ea", rough=0.5)
    geo.box("FoldTop", (0.8, 1.6, 0.05), (6.4, 6.4, CZ + 0.74), tbl, coll=C)
    for sy in (-1, 1):
        geo.box(f"FoldLeg{sy}", (0.7, 0.04, 0.72), (6.4, 6.4 + sy * 0.7, CZ + 0.37), mats.flat("FoldLeg", "#6b7078", metal=0.6), coll=C)
    geo.cyl("WaterJug", 0.16, 0.42, (6.4, 6.0, CZ + 0.77), mats.flat("WaterJug", "#ff6f3a", rough=0.4), segs=18, coll=C)
    geo.cyl("WaterJugLid", 0.165, 0.06, (6.4, 6.0, CZ + 1.19), mats.flat("WaterJugLid", "#fbf6ee"), segs=18, coll=C)
    for k in range(5):
        geo.cyl(f"Cup{k}", 0.035, 0.1, (6.3 + 0.08 * (k % 2), 6.6 + 0.1 * k, CZ + 0.77), mats.flat("Cup", "#fbf6ee"), r2=0.045,
                segs=10, coll=C)
    geo.box("Clipboard", (0.25, 0.34, 0.02), (6.45, 7.0, CZ + 0.775), mats.flat("Clip", "#c49a63"), rot=(0, 0, 0.2), coll=C)
    props.cc0("plastic_monobloc_chair_01", (6.0, 4.6, CZ), rot=(0, 0, 1.9), coll=C)
    props.cc0("plastic_monobloc_chair_01", (-5.4, 14.0, CZ), rot=(0, 0, -1.3), coll=C)
    # a skateboard leaning on the fence, a bike outside
    geo.box("Skate", (0.22, 0.04, 0.8), (8.25, 4.0, CZ + 0.42), mats.flat("SkateDeck", "#ffd05a"), rot=(0.15, 0, 0), coll=C)
    # the scoreboard behind the right corner, palms, beach life beyond, gulls
    scoreboard("Score", (4.6, 17.2, 0.0), C, time)
    for k, (x, y, h) in enumerate(((-10.5, 4.0, 7.5), (-11.5, 13.0, 8.5), (10.8, 2.0, 7.0), (11.5, 14.0, 8.0), (-4.5, 19.5, 7.8),
                                   (8.0, 21.0, 9.0), (-14.0, -4.0, 7.0), (-2.2, 18.2, 8.6), (2.6, 19.4, 7.4))):
        kit.palm(f"BCPalm{k}", (x, y, 0.0), h=h, seed=k + 31, coll=C)
    kit.lifeguard_tower("BCTower", (-9.0, 25.0, 0.0), coll=C)
    for k, (x, y, col) in enumerate(((-2.0, 24.0, "#ff7a8a"), (3.5, 26.0, "#5ec8c0"), (12.0, 24.5, "#ffd05a"))):
        kit.umbrella(f"BCUmb{k}", (x, y, 0.0), color=col, coll=C)
        kit.towel(f"BCTowel{k}", (x + 0.7, y - 0.5, 0.02), color=("#7fd3ff", "#ffd05a", "#ff6f91")[k], stripe="#fff6ea", yaw=0.3 * k, coll=C)
    for k, (x, y, z) in enumerate(((-3.0, 22.0, 7.0), (5.0, 26.0, 8.5), (12.0, 20.0, 6.5))):
        if time != "night":
            kit.gull(f"BCGull{k}", (x, y, z), span=0.8, flap=0.25 + 0.1 * k, yaw=0.6 * k, coll=C)
    kit.sign_board("CourtRules", (-6.0, 16.12, 1.2), ["COURT RULES", "WINNERS STAY", "NO DUNKING ON GULLS"], w=2.2, h=0.9,
                   bg="#fbf6ec", fg="#2f5d55", coll=C, posts=False, sizes=[0.18, 0.12, 0.1])
    kit.sign_board("CourtName", (-3.4, 16.12, 2.35), ["SHORELINE COURT"], w=3.6, h=0.5, bg="#ff6f91", fg="#fbf6ee", coll=C,
                   posts=False, sizes=[0.28])
    # the strip behind the baseline (behind key_top in the medium/close): a bench with gym bags and bottles, a ball rack,
    # a beach umbrella with a towel, a league banner on the fence, sneakers; plus a few things on the court near the hero
    kit.bench("BackBench", (-2.6, 15.5, CZ), yaw=0.0, coll=C, color="#7fd3ff")
    for k, (x, col) in enumerate(((-3.1, "#e2424f"), (-2.25, "#2f5d55"))):
        geo.box(f"BackBag{k}", (0.6, 0.32, 0.3), (x, 15.45, CZ + 0.62), mats.flat(f"BackBag{k}", col, rough=0.6), bevel=0.08,
                rot=(0, 0, 0.15 * k), coll=C)
        geo.box(f"BackBagStrap{k}", (0.62, 0.04, 0.04), (x, 15.45, CZ + 0.8), mats.flat("BagStrap", "#1f1d22"), coll=C)
    for k in range(3):
        geo.cyl(f"BackBottle{k}", 0.035, 0.24, (-1.9 + 0.1 * k, 15.4, CZ + 0.47), mats.flat(f"Bottle{k}", ("#7fd3ff", "#ff6f91", "#c8f07a")[k],
                                                                                          rough=0.2), segs=12, coll=C)
    geo.box("BackTowel", (0.5, 0.05, 0.6), (-1.55, 15.75, CZ + 0.62), mats.pbr("TowelT_#ffd05a", "terry_cloth", tint="#ffd05a", tint_amt=0.75,
                                                                           scale=0.5), coll=C)
    rack = mats.flat("BallRack", "#3d6fa8", rough=0.4, metal=0.5)
    for sx in (-1, 1):
        geo.box(f"RackSide{sx}", (0.05, 0.5, 1.1), (2.9 + sx * 0.75, 15.3, CZ + 0.55), rack, coll=C)
    for t in range(2):
        geo.box(f"RackRail{t}", (1.5, 0.05, 0.04), (2.9, 15.12 + 0.36 * t, CZ + 0.42 + 0.45 * t), rack, coll=C)
        for k in range(5):
            basketball(f"RackBall{t}{k}", (2.36 + k * 0.27, 15.3 + 0.1 * t, CZ + 0.4 + 0.45 * t), C)
    kit.umbrella("FenceUmb", (-5.4, 15.4, CZ), color="#ff9b6a", color2="#fff3e4", coll=C, tilt=-0.12)
    kit.towel("FenceTowel", (-5.0, 14.9, CZ + 0.005), color="#7fd3ff", stripe="#fff6ea", yaw=1.3, coll=C)
    props.cc0("plastic_monobloc_chair_01", (-4.2, 15.2, CZ), rot=(0, 0, 0.3), coll=C)
    kit.sign_board("LeagueBanner", (2.9, 16.1, 1.75), ["SUNSET LEAGUE", "FRIDAYS 6PM"], w=2.6, h=0.75, bg="#5ec8c0", fg="#fbf6ee", coll=C,
                   posts=False, sizes=[0.24, 0.16])
    for k, (x, y) in enumerate(((1.6, 15.0), (1.8, 14.95))):
        geo.box(f"BackSneaker{k}", (0.12, 0.3, 0.1), (x, y, CZ + 0.05), mats.flat("Sneaker", "#fbf6ee", rough=0.5), bevel=0.04,
                rot=(0, 0, 1.3 + 0.2 * k), coll=C)
    basketball("HeroBall", (0.6, 7.4, CZ), C)
    geo.cyl("HeroBottle", 0.035, 0.24, (-0.5, 7.0, CZ), mats.flat("Bottle1", "#ff6f91", rough=0.2), segs=12, coll=C)
    geo.box("HeroTowel", (0.5, 0.7, 0.02), (-0.75, 7.8, CZ + 0.01), mats.pbr("TowelT_#ff6f91", "terry_cloth", tint="#ff6f91", tint_amt=0.75,
                                                                       scale=0.5), rot=(0, 0, 0.5), coll=C)
    # flood lights at the four corners (night practicals)
    for k, (x, y) in enumerate(((-9.2, -1.0), (9.2, -1.0), (-9.2, 15.6), (9.2, 15.6))):
        flood_pole(f"Flood{k}", (x, y, 0.0), (x * 0.3, 7.5 + (y - 7.5) * 0.2, 0.0), time, C)
    if time == "golden":
        setkit.point_light("CourtGoldenFill", (0, 7.0, 6.0), energy=120, color=(1.0, 0.9, 0.75), coll=C)
    if night:
        setkit.point_light("MainFill", (0.5, 6.4, 2.6), energy=35, color=(1.0, 0.93, 0.85), coll=C)
        setkit.point_light("ScoreGlow", (4.6, 16.6, 3.0), energy=60, color=(1.0, 0.7, 0.35), coll=C)
        setkit.point_light("FountainGlow", (7.2, 2.4, 1.6), energy=25, color=(0.8, 1.0, 0.95), coll=C)
    setkit.string_lights("BCLights", (-8.4, 16.2, 3.6), (8.4, 16.2, 3.6), n=22, sag=0.5, time=time, coll=C)
    setkit.string_lights("BCLightsX1", (-8.4, 3.0, 3.6), (8.4, 6.0, 3.6), n=24, sag=0.6, time=time, coll=C)
    setkit.string_lights("BCLightsX2", (-8.4, 10.5, 3.6), (8.4, 9.0, 3.6), n=24, sag=0.6, time=time, coll=C)
    # pennant bunting strung over the court from the fence tops (fills the sky of the wide with colour)
    import bmesh as _bm
    cols = ("#ff6f91", "#ffd05a", "#5ec8c0", "#fbf6ee", "#ff9b6a", "#7fd3ff")
    for li, (a_, b_) in enumerate((((-8.4, 1.5, 4.4), (8.4, 3.5, 4.4)), ((-8.4, 6.5, 4.6), (8.4, 7.0, 4.6)))):
        kit.wire(f"Bunting{li}", a_, b_, sag=0.7, coll=C)
        n = 26
        for i in range(1, n):
            t = i / n
            x = a_[0] + (b_[0] - a_[0]) * t
            y = a_[1] + (b_[1] - a_[1]) * t
            z = a_[2] - 0.7 * 4 * t * (1 - t)
            bm = _bm.new()
            v = [bm.verts.new((x - 0.16, y, z)), bm.verts.new((x + 0.16, y, z)), bm.verts.new((x, y, z - 0.38))]
            bm.faces.new(v)
            pen = geo.obj_from_bm(f"Pennant{li}_{i}", bm, mats.flat(f"Pennant{cols[i % 6]}", cols[i % 6], rough=0.7), coll=C)
            pen.data.materials[0].use_backface_culling = False
    for k, (x, y, z) in enumerate(((-1.0, 10.0, 9.0), (3.0, 14.0, 10.5))):
        if time != "night":
            kit.gull(f"BCGullN{k}", (x, y, z), span=0.8, flap=0.3, yaw=1.0 + k, coll=C)
    # shade sails over the near sideline and the bleachers (pastel fabric triangles on leaning posts)
    import bmesh
    post_m = mats.flat("SailPost", "#e9e2d2", rough=0.4, metal=0.4)
    for k, (tri, col) in enumerate(((((-8.3, 8.6, 3.5), (-8.3, 14.6, 4.2), (-4.8, 11.6, 3.2)), "#5ec8c0"),)):
        bm = bmesh.new()
        v = [bm.verts.new(p_) for p_ in tri]
        bm.faces.new(v)
        sail = geo.obj_from_bm(f"Sail{k}", bm, mats.painted(f"Sail_{col}", col, var=0.05, bump=0.05, rough=0.8, emission=col,
                                                             emission_strength=0.45), coll=C)
        sail.data.materials[0].use_backface_culling = False
        for j, p_ in enumerate(tri):
            if abs(p_[0]) > 7.5 or p_[1] < -1.5:
                geo.cyl(f"SailPost{k}{j}", 0.07, p_[2] + 0.2, (p_[0], p_[1], 0.0), post_m, segs=10, coll=C)
            geo.tube(f"SailEdge{k}{j}", [p_, tri[(j + 1) % 3]], 0.012, post_m, C)
    # aluminium bleachers on the left sideline (three tiers, a back rail)
    alu = mats.flat("Bleacher", "#cfd4da", rough=0.3, metal=0.9)
    for t in range(3):
        geo.box(f"BleachSeat{t}", (0.36, 4.6, 0.06), (-7.0 - 0.45 * t, 11.6, CZ + 0.42 + 0.4 * t), alu, coll=C)
        geo.box(f"BleachFoot{t}", (0.3, 4.6, 0.04), (-6.75 - 0.45 * t, 11.6, CZ + 0.12 + 0.4 * t), alu, coll=C)
        for y in (9.5, 11.6, 13.7):
            geo.box(f"BleachLeg{t}{y}", (0.05, 0.05, 0.42 + 0.4 * t), (-7.0 - 0.45 * t, y, CZ + (0.42 + 0.4 * t) / 2), alu, coll=C)
    geo.tube("BleachRail", [(-8.15, 9.3, CZ + 1.9), (-8.15, 13.9, CZ + 1.9)], 0.025, alu, C)
    geo.box("BleachTowel", (0.34, 0.6, 0.02), (-7.45, 10.6, CZ + 0.86), mats.pbr("TowelT_#ffd05a", "terry_cloth", tint="#ffd05a",
                                                                                 tint_amt=0.75, scale=0.5), coll=C)
    basketball("BleachBall", (-7.9, 12.4, CZ + 1.25), C)
    for ob in C.objects:
        if ob.type == "LIGHT" and not ob.name.endswith("_spot"):
            ob.data.use_shadow = False
    return {}
