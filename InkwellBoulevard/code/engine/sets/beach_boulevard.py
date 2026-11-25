# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Mr Miro
"""The beach boulevard (ours): the sand and the sea (y < -3), a low seawall with benches, the palm promenade
(y -2.5 .. 4), the boulevard road (y 4 .. 11), a row of pastel deco hotels with made-up names (y 13+) with cafe
storefronts on their ground floors. The wide stands back on the sand (towels, umbrellas, a sandcastle in front) and looks
across the promenade at the hotels; the medium and close look past the main spot at the promenade dressing (a shave-ice
cart, a planter, a surf sign, a bench) and the cafes across the road. Seven line-up spots on the promenade; the line-up
camera (lib_lineup.py: (0, -2.35, 1.15) -> (0, 1.4, 0.92)) sees nothing between itself and the spots."""
import math
import random

import bmesh

import geo
import kit
import mats
import props
import setkit

SUN = {"day": (-0.55, -0.75, 0.55), "golden": (-0.8, -0.5, 0.2)}
_X = [-2.55, -1.7, -0.85, 0.0, 0.85, 1.7, 2.55]
SPOTS = {f"lineup_{k}": dict(loc=(x, 1.4, 0.15), yaw=0.0, kind="stand") for k, x in zip("abcdefg", _X)}
SPOTS["lineup_mid"] = SPOTS["lineup_d"]          # (alias of the centre spot; lineup_a..g stay distinct)
SPOTS.update({
    "bench_sit": dict(loc=(4.6, -1.9, 0.62), yaw=0.0, kind="sit"),
    "seawall_lean": dict(loc=(-4.4, -2.0, 0.15), yaw=0.0, kind="stand"),
    "hotel_door": dict(loc=(0.6, 12.4, 0.15), yaw=0.0, kind="stand"),
    "walk_in": dict(loc=(-14.0, 1.2, 0.15), yaw=-math.pi / 2, kind="walk_in", to=(0.0, 1.2, 0.15)),
    "walk_out": dict(loc=(0.0, 1.2, 0.15), yaw=-math.pi / 2, kind="walk_out", to=(14.0, 1.2, 0.15)),
})
CAMS = {
    "wide": ((1.0, -10.0, 1.9), (0.0, 4.0, 0.9), 24),         # from the sand: beach things in front, hotels behind
    "medium": ((0.3, -1.25, 1.5), (0.0, 1.4, 1.0), 36),       # on the promenade: knees up
    "close": ((0.4, -0.05, 1.42), (0.0, 1.4, 1.1), 50),      # chest-up, face above the caption band
}


def _glow(name, col, estr):
    return mats.flat(f"{name}_{col}_{estr}", col, rough=0.4, emission=col, estr=estr)


def _rot(cx, cy, yaw, lx, ly):
    c, s = math.cos(yaw), math.sin(yaw)
    return cx + lx * c - ly * s, cy + lx * s + ly * c


def _sand(name, x0, x1, y0, y1, C, seed=2, amp=0.04, res=80, color="#f1e4c6"):
    """Like kit.sand, with a finer grain (the near sand in the wide showed fist-sized pebbles); returns height(x, y)."""
    m = mats.pbr(f"SandFine_{color}", "coast_sand_04", tint=color, tint_amt=0.88, scale=1.3)
    rnd = random.Random(seed)
    ph = [rnd.uniform(0, 6.28) for _ in range(6)]

    def height(x, y):
        return amp * (math.sin(x * 0.7 + ph[0]) * math.cos(y * 0.5 + ph[1]) + 0.5 * math.sin(x * 1.9 + y * 1.3 + ph[2]))
    bm = bmesh.new()
    ny = max(2, int(res * (y1 - y0) / (x1 - x0)))
    verts = [[bm.verts.new((x0 + (x1 - x0) * i / res, y0 + (y1 - y0) * j / ny, 0.0)) for i in range(res + 1)] for j in range(ny + 1)]
    for row in verts:
        for v in row:
            v.co.z = height(v.co.x, v.co.y)
    for j in range(ny):
        for i in range(res):
            bm.faces.new((verts[j][i], verts[j][i + 1], verts[j + 1][i + 1], verts[j + 1][i]))
    geo.obj_from_bm(name, bm, m, smooth=True, coll=C)
    return height


def _kite_bm():
    bm = bmesh.new()
    t, l, b, r, c = [bm.verts.new(p) for p in ((0, 0.0, 0.75), (-0.5, 0.0, 0.0), (0, 0.0, -0.9), (0.5, 0.0, 0.0), (0, -0.05, 0.0))]
    for k, f in enumerate(((t, l, c), (t, c, r), (l, b, c), (c, b, r))):
        bm.faces.new(f).material_index = (0, 1, 1, 0)[k]
    return bm


# ------------------------------------------------------------------ beach things (ours)
def _beach_chair(name, loc, yaw, col, C):
    x, y, z = loc
    frame = mats.flat("ChairAlu", "#d6dbe0", rough=0.3, metal=0.9)
    cloth = mats.flat(f"ChairCloth_{col}", col, rough=0.7)
    root = geo.empty(name, loc, C)
    ps = [geo.box(f"{name}_seat", (0.55, 0.5, 0.03), (0, 0, 0.22), cloth, rot=(0.12, 0, 0), coll=C),
          geo.box(f"{name}_back", (0.55, 0.03, 0.62), (0, 0.32, 0.5), cloth, rot=(-0.45, 0, 0), coll=C)]
    for s in (-1, 1):
        ps.append(geo.tube(f"{name}_f{s}", [(s * 0.29, -0.3, 0.0), (s * 0.29, -0.25, 0.25), (s * 0.29, 0.2, 0.2),
                                            (s * 0.29, 0.47, 0.8)], 0.015, frame, C))
        ps.append(geo.tube(f"{name}_l{s}", [(s * 0.29, 0.3, 0.0), (s * 0.29, 0.05, 0.22)], 0.015, frame, C))
    for p in ps:
        p.parent = root
    root.rotation_euler = (0, 0, yaw)


def _cooler(name, loc, col, C, yaw=0.0):
    x, y, z = loc
    geo.box(name, (0.62, 0.4, 0.4), (x, y, z + 0.2), mats.flat(f"Cooler_{col}", col, rough=0.4), bevel=0.04, rot=(0, 0, yaw),
            coll=C)
    geo.box(f"{name}_lid", (0.64, 0.42, 0.07), (x, y, z + 0.43), mats.flat("CoolerLid", "#fbf6ee", rough=0.4), bevel=0.02,
            rot=(0, 0, yaw), coll=C)
    hx, hy = _rot(x, y, yaw, 0.0, 0.0)
    geo.tube(f"{name}_h", [_rot(x, y, yaw, -0.22, 0.0) + (z + 0.47,), (hx, hy, z + 0.56), _rot(x, y, yaw, 0.22, 0.0) + (z + 0.47,)],
             0.015, mats.flat("CoolerHandle", "#2a2530"), C)


def _sandcastle(name, loc, C):
    x, y, z = loc
    sand = mats.pbr("CastleSand", "coast_sand_04", tint="#e9d3a6", tint_amt=0.85, scale=6.0)
    geo.cyl(f"{name}_base", 0.42, 0.18, (x, y, z), sand, r2=0.38, segs=24, coll=C)
    for k, (dx, dy, r, h) in enumerate(((0, 0, 0.2, 0.42), (0.27, -0.12, 0.11, 0.3), (-0.25, -0.1, 0.11, 0.28),
                                        (0.05, 0.27, 0.1, 0.26))):
        geo.cyl(f"{name}_t{k}", r, h, (x + dx, y + dy, z + 0.15), sand, r2=r * 0.85, segs=16, coll=C)
        for j in range(4):
            a = j * math.pi / 2 + 0.4
            geo.box(f"{name}_c{k}{j}", (r * 0.45, r * 0.45, 0.06), (x + dx + r * 0.7 * math.cos(a), y + dy + r * 0.7 * math.sin(a),
                                                                   z + 0.15 + h + 0.03), sand, coll=C)
    geo.cyl(f"{name}_pole", 0.006, 0.3, (x, y, z + 0.57), mats.flat("FlagPole", "#f6f1e6"), segs=6, coll=C)
    geo.box(f"{name}_flag", (0.12, 0.005, 0.08), (x + 0.06, y, z + 0.82), mats.flat("CastleFlag", "#ff6f91"), coll=C)
    for j in range(5):                                   # shells round the moat
        a = j * 1.3
        geo.sphere(f"{name}_sh{j}", 0.035, loc=(x + 0.5 * math.cos(a), y + 0.5 * math.sin(a), z + 0.02),
                   mat=mats.flat("Shell", "#fbe6dc", rough=0.5), scale=(1.2, 1.0, 0.45), segs=10, rings=6, coll=C)


def _bucket(name, loc, col, C, tip=False):
    x, y, z = loc
    m = mats.flat(f"Pail_{col}", col, rough=0.45)
    if tip:
        geo.cyl(name, 0.12, 0.22, (x, y, z + 0.12), m, r2=0.15, rot=(math.pi / 2, 0, 0.6), origin="center", cap=True, segs=18, coll=C)
    else:
        geo.cyl(name, 0.12, 0.22, (x, y, z), m, r2=0.15, segs=18, coll=C)
        geo.tube(f"{name}_h", [(x - 0.15, y, z + 0.22), (x, y, z + 0.36), (x + 0.15, y, z + 0.22)], 0.008,
                 mats.flat("PailHandle", "#fbf6ee"), C)


def _spade(name, loc, yaw, col, C):
    x, y, z = loc
    geo.box(f"{name}_b", (0.14, 0.18, 0.015), (x, y, z + 0.02), mats.flat(f"Pail_{col}", col, rough=0.45), rot=(0, 0, yaw), coll=C)
    hx, hy = _rot(x, y, yaw, 0.0, 0.28)
    geo.tube(f"{name}_h", [(x, y, z + 0.02), (hx, hy, z + 0.05)], 0.014, mats.flat(f"Pail_{col}", col, rough=0.45), C)


def _surfboard(name, loc, col, stripe, C, rot=(0.0, 0.0, 0.0), L=2.0):
    m = mats.flat(f"Board_{col}", col, rough=0.3, coat=0.4)
    b = geo.sphere(name, 1.0, loc=loc, mat=m, scale=(0.26, L / 2, 0.035), segs=32, rings=12, coll=C)
    b.rotation_euler = rot
    s = geo.sphere(f"{name}_s", 1.0, loc=loc, mat=mats.flat(f"Board_{stripe}", stripe, rough=0.3, coat=0.4),
                   scale=(0.05, L / 2 * 0.96, 0.037), segs=16, rings=10, coll=C)
    s.rotation_euler = rot


# ------------------------------------------------------------------ hotel ground floors (ours)
def _storefront(k, x, w, acc, nm, time, C, rnd):
    """Door, shop windows, a striped awning, sconces, pots and cafe tables on the hotel's ground floor (front y 13)."""
    Y = 13.0
    night = time == "night"
    xc = x + w * 0.45
    trim = mats.painted("SFTrim", "#fbf6ee", var=0.03, bump=0.02)
    dark = mats.flat("SFGlass", "#24465c", rough=0.06, spec=0.8)
    lit = _glow("SFLit", "#ffb868", 0.55)
    # the door: a frame, two glass leaves, brass pulls
    geo.box(f"SF{k}_dframe", (2.0, 0.14, 2.7), (xc, Y - 0.05, 1.5), trim, coll=C)
    for s in (-1, 1):
        geo.box(f"SF{k}_leaf{s}", (0.8, 0.06, 2.35), (xc + s * 0.42, Y - 0.12, 1.36), lit if night else dark, coll=C)
        geo.cyl(f"SF{k}_pull{s}", 0.02, 0.5, (xc + s * 0.1, Y - 0.17, 1.1), mats.flat("Brass", "#d9a441", metal=0.8, rough=0.3),
                segs=8, coll=C)
    geo.box(f"SF{k}_step", (2.4, 0.5, 0.06), (xc, Y - 0.25, 0.18), trim, coll=C)
    # shop windows either side, lit at night
    for s in (-1, 1):
        wx = xc + s * 2.55
        geo.box(f"SF{k}_wf{s}", (2.1, 0.12, 1.9), (wx, Y - 0.05, 1.75), trim, coll=C)
        geo.box(f"SF{k}_wg{s}", (1.9, 0.06, 1.7), (wx, Y - 0.12, 1.75), lit if night else dark, coll=C)
        geo.box(f"SF{k}_wm{s}", (0.05, 0.08, 1.7), (wx, Y - 0.16, 1.75), trim, coll=C)
        geo.box(f"SF{k}_sill{s}", (2.2, 0.2, 0.06), (wx, Y - 0.15, 0.8), trim, coll=C)
        # sconces by the door
        geo.box(f"SF{k}_sc{s}", (0.14, 0.1, 0.24), (xc + s * 1.2, Y - 0.1, 2.35), _glow("Sconce", "#ffe2a8", 2.0 if night else 0.3),
                bevel=0.02, coll=C)
        kit.flower_pot(f"SF{k}_pot{s}", (xc + s * 1.25, Y - 0.45, 0.15), coll=C)
    # a striped awning over the door
    stripes = 6
    for j in range(stripes):
        geo.box(f"SF{k}_awn{j}", (2.6 / stripes, 1.1, 0.04), (xc - 1.3 + (j + 0.5) * 2.6 / stripes, Y - 0.55, 3.0),
                mats.flat(f"Awn_{acc}" if j % 2 else "AwnCream", acc if j % 2 else "#fbf6ec", rough=0.7), rot=(-0.35, 0, 0), coll=C)
    geo.box(f"SF{k}_val", (2.6, 0.03, 0.22), (xc, Y - 1.08, 2.72), mats.flat(f"Awn_{acc}", acc, rough=0.7), coll=C)
    # cafe tables on the far sidewalk (in front of the windows)
    for s in (-1, 1):
        tx = xc + s * 2.6
        props.cc0("outdoor_table_chair_set_01", (tx, 11.95, 0.15), rot=(0, 0, rnd.uniform(-0.4, 0.4)), coll=C)
    if night:
        setkit.point_light(f"SFGlow{k}", (xc, Y - 1.4, 2.4), energy=45, color=(1.0, 0.8, 0.55), coll=C)


def _neon_fin(k, x, y, z, w, h, nm, col, time, C):
    """Neon letters + edge tubes over the fin text that kit.deco_building puts on the fin (lit at golden and night)."""
    estr = {"night": 3.2, "golden": 1.2}.get(time)
    if estr is None:
        return
    m = mats.unlit(f"Neon_{col}_{estr}", col, estr)
    fx = x + w - 0.2
    for i, ch in enumerate(nm):
        geo.text(f"Hotel{k}_neon{i}", ch, size=0.62, loc=(fx, y - 1.065, z + h + 0.4 - i * 0.62), rot=(math.pi / 2, 0, 0), mat=m,
                 extrude=0.004, font=kit.font("Bungee-Regular.ttf"), coll=C)
    for s in (-1, 1):
        geo.tube(f"Hotel{k}_neonE{s}", [(fx + s * 0.17, y - 1.02, z + h - 4.08), (fx + s * 0.17, y - 1.02, z + h + 0.88)], 0.025, m, C)


def _lit_windows(k, x, y, z, w, h, floors, time, C, rnd):
    """About a third of the hotel's windows lit at night (same grid as kit.window_row on kit.deco_building)."""
    if time != "night":
        return
    fh = h / (floors + 0.4)
    gf = fh * 1.3
    x0, x1, ww, gap = x + 0.6, x + w - 1.6, 1.1, 0.7
    n = max(1, int((x1 - x0 + gap) / (ww + gap)))
    start = (x0 + x1) / 2 - (n * ww + (n - 1) * gap) / 2 + ww / 2
    bm = bmesh.new()
    for r in range(floors - 1):
        zz = z + gf + fh * (r + 0.5)
        hh = fh * 0.46
        for i in range(n):
            if rnd.random() > 0.36:
                continue
            cx = start + i * (ww + gap)
            mi = rnd.randint(0, 1)
            vs = [bm.verts.new((cx + dx, y - 0.1, zz + dz)) for dx, dz in ((-0.52, -hh / 2), (0.52, -hh / 2), (0.52, hh / 2),
                                                                           (-0.52, hh / 2))]
            f = bm.faces.new(vs)
            f.material_index = mi
    if bm.faces:
        geo.obj_from_bm(f"Hotel{k}_lit", bm, [_glow("WinWarm", "#ffb45e", 0.75), _glow("WinCool", "#9fd4ff", 0.6)], coll=C)
    else:
        bm.free()


def _skyline(prefix, x0, x1, y, C, seed, hmin, hmax, time):
    """kit.skyline plus (at night) a third of the far windows lit, as one mesh."""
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
                if lr.random() > 0.33:
                    continue
                cx = x + 0.9 + (c + 0.5) * (w - 1.8) / cols
                vs = [bm.verts.new((cx + dx, y - 3.05, zz + dz)) for dx, dz in ((-0.45, -0.55), (0.45, -0.55), (0.45, 0.55),
                                                                               (-0.45, 0.55))]
                bm.faces.new(vs).material_index = lr.randint(0, 1)
        x += w + rnd.uniform(0.5, 4)
    geo.obj_from_bm(f"{prefix}_lit", bm, [_glow("FarWarm", "#ffc070", 1.1), _glow("FarCool", "#bfe0ff", 0.9)], coll=C)


def _string_lights(name, a, b, n, time, C, sag=0.35):
    """setkit.string_lights with a softer night glow (its 120 W lamp blew the cart umbrella out in the medium)."""
    kit.wire(f"{name}_w", a, b, sag=sag, coll=C)
    on = time in ("night", "golden")
    bulb = mats.flat(f"Bulb_{on}", "#fff1d0", emission="#ffd59a" if on else None, estr=4.0 if on else 0.0)
    for i in range(1, n):
        t = i / n
        p = [a[j] + (b[j] - a[j]) * t for j in range(3)]
        geo.sphere(f"Bulb{name}{i}", 0.045, loc=(p[0], p[1], p[2] - sag * 4 * t * (1 - t) - 0.06), mat=bulb, coll=C, segs=12, rings=8)
    if time == "night":
        setkit.point_light(f"{name}_glow", ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + 0.3, (a[2] + b[2]) / 2 - sag), energy=35, coll=C)


def _night_car(name, loc, yaw, C):
    """Headlamps and tail lamps switched on (a car driving on the boulevard at night)."""
    x, y, z = loc
    head = _glow("HeadOn", "#fff4d8", 6.0)
    tail = _glow("TailOn", "#ff3040", 3.0)
    for sy in (-1, 1):
        for yy in (0.5, 0.71):
            hx, hy = _rot(x, y, yaw, 2.29, sy * yy)
            geo.cyl(f"{name}_hon{sy}{yy}", 0.06, 0.01, (hx, hy, z + 0.62), head, rot=(0, math.pi / 2, yaw), origin="center", segs=16,
                    coll=C)
        tx, ty = _rot(x, y, yaw, -2.29, sy * 0.6)
        geo.box(f"{name}_ton{sy}", (0.02, 0.38, 0.12), (tx, ty, z + 0.72), tail, rot=(0, 0, yaw), coll=C)
    px, py = _rot(x, y, yaw, 3.6, 0.0)
    setkit.point_light(f"{name}_beam", (px, py, z + 0.7), energy=90, color=(1.0, 0.93, 0.8), coll=C)


def build(sc, time="day"):
    C = geo.collection("Set")
    rnd = random.Random(41)
    night = time == "night"
    kit.sea("BBSea", -120, 120, -160, -26, coll=C)
    kit.foam_line("BBFoam", -120, 120, -26, coll=C)
    hs = _sand("BBSand", -60, 60, -26.5, -2.8, C)

    def on(x, y, r=0.9):                                   # the sand height under a flat thing of radius r
        return max(hs(x + dx * r, y + dy * r) for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)))
    # the sand in front of the wide (y -3.5 .. -8.5): umbrellas, towels, a ball, a sandcastle, chairs, coolers, boards, a kite
    for k, (x, y, col, tilt) in enumerate(((-2.5, -4.6, "#ff7a8a", 0.12), (3.9, -4.1, "#5ec8c0", 0.18),
                                           (-8.5, -9.0, "#ffd05a", 0.15), (9.0, -8.5, "#ff9b6a", 0.15))):
        kit.umbrella(f"BBUmb{k}", (x, y, hs(x, y) - 0.05), color=col, coll=C, tilt=tilt)
    for k, (x, y, col, st, yaw) in enumerate(((-1.5, -5.4, "#7fd3ff", "#fff6ea", 0.25), (2.3, -5.2, "#ffd05a", "#ff6f91", -0.35),
                                              (-0.9, -7.6, "#ff6f91", "#fff6ea", 1.25), (3.4, -7.4, "#c8f07a", "#5ec8c0", -0.1))):
        kit.towel(f"BBTowel{k}", (x, y, on(x, y) + 0.005), color=col, stripe=st, yaw=yaw, coll=C)
    BX, BY = 1.3, -6.6
    geo.sphere("BBBall", 0.18, loc=(BX, BY, hs(BX, BY) + 0.17), mat=mats.flat("BBBall", "#fff6ea", rough=0.4), coll=C)
    for k, col in enumerate(("#ff6f91", "#5ec8c0", "#ffd05a")):        # ball panels
        geo.sphere(f"BBBallP{k}", 0.182, loc=(BX, BY, hs(BX, BY) + 0.17), mat=mats.flat(f"BallP_{col}", col, rough=0.4),
                   scale=(1.0, 0.35, 1.0), coll=C).rotation_euler = (0, 0, k * math.pi / 3)
    for k, (x, y, yaw, col) in enumerate(((0.5, -8.0, 0.4, "#ff6f91"), (0.72, -8.1, 0.9, "#ff6f91"), (-2.2, -4.9, -0.3, "#5ec8c0"),
                                          (-2.0, -5.05, 0.2, "#5ec8c0"))):
        kit.flipflop(f"BBFlop{k}", (x, y, on(x, y, 0.2) + 0.01), yaw, col, C)
    _sandcastle("BBCastle", (0.4, -4.3, hs(0.4, -4.3) - 0.03), C)
    _bucket("BBPail", (1.05, -4.55, hs(1.05, -4.55) - 0.02), "#ffd05a", C)
    _bucket("BBPail2", (1.9, -7.9, hs(1.9, -7.9) - 0.02), "#5ec8c0", C)
    _spade("BBSpade", (-0.1, -4.2, hs(-0.1, -4.2)), 0.8, "#ff6f91", C)
    _spade("BBSpade2", (1.6, -8.2, hs(1.6, -8.2)), -0.6, "#ffd05a", C)
    _beach_chair("BBChair0", (3.3, -5.9, hs(3.3, -5.9)), 0.35, "#ff8fa3", C)
    _beach_chair("BBChair1", (-2.9, -3.9, hs(-2.9, -3.9)), -0.2, "#5ec8c0", C)
    _cooler("BBCooler", (-0.9, -4.0, hs(-0.9, -4.0)), "#3d6fa8", C, yaw=0.3)
    _cooler("BBCooler2", (-0.2, -7.0, hs(-0.2, -7.0)), "#ff8fa3", C, yaw=-0.5)
    _surfboard("BBBoard", (-3.6, -3.4, 1.0), "#ffd05a", "#ff6f91", C, rot=(math.pi / 2 - 0.12, 0.08, 0.2))
    _surfboard("BBBoogie", (2.6, -6.6, hs(2.6, -6.6) + 0.04), "#5ec8c0", "#fbf6ee", C, rot=(0, 0, -0.5), L=1.1)
    geo.box("BBBag", (0.45, 0.2, 0.35), (2.7, -4.6, hs(2.7, -4.6) + 0.16),
            mats.pbr("BagWeave", "rough_linen", tint="#e9c98e", tint_amt=0.7, scale=1.0), bevel=0.04, rot=(0, 0, 0.4), coll=C)
    geo.cyl("BBLotion", 0.035, 0.16, (-1.2, -5.0, hs(-1.2, -5.0)), mats.flat("Lotion", "#ff9b6a", rough=0.3), segs=12, coll=C)
    geo.box("BBMag", (0.24, 0.32, 0.01), (2.2, -5.4, on(2.3, -5.2) + 0.03), mats.flat("Mag", "#7fd3ff", rough=0.6), rot=(0, 0, 0.3),
            coll=C)
    hz = on(-0.9, -7.6) + 0.01                             # a straw hat on the pink towel
    geo.cyl("BBHatTop", 0.12, 0.09, (-0.7, -7.4, hz), mats.flat("Straw", "#e9cf8e", rough=0.8), r2=0.1, segs=18, coll=C)
    geo.cyl("BBHatBrim", 0.26, 0.015, (-0.7, -7.4, hz), mats.flat("Straw", "#e9cf8e", rough=0.8), segs=24, coll=C)
    geo.cyl("BBHatBand", 0.121, 0.025, (-0.7, -7.4, hz + 0.02), mats.flat("HatBand", "#ff6f91"), segs=18, coll=C)
    for j in range(14):                                    # shells on the sand
        a = rnd.uniform(-3.0, 4.5)
        b = rnd.uniform(-8.6, -3.4)
        geo.sphere(f"BBShell{j}", 0.04, loc=(a, b, hs(a, b) + 0.005), mat=mats.flat("Shell", "#fbe6dc", rough=0.5),
                   scale=(1.3, 1.0, 0.4), segs=10, rings=6, coll=C)
    # a kite over the beach (day and golden), its line tied to the pink chair
    KX, KY, KZ = 3.6, 3.0, 13.0
    if not night:
        kite = geo.obj_from_bm("BBKite", _kite_bm(), [mats.flat("Kite_a", "#ff6f91", rough=0.6),
                                                      mats.flat("Kite_b", "#ffd05a", rough=0.6)], coll=C)
        kite.location = (KX, KY, KZ)
        kite.rotation_euler = (0.35, 0.25, 0.0)
        geo.tube("BBKiteTail", [(KX, KY + 0.3, KZ - 0.85), (KX + 0.35, KY + 0.45, KZ - 1.8), (KX - 0.1, KY + 0.55, KZ - 2.7),
                                (KX + 0.25, KY + 0.6, KZ - 3.5)], 0.025, mats.flat("KiteTail", "#5ec8c0"), C)
        geo.tube("BBKiteLine", [(KX, KY, KZ - 0.3), (3.55, -2.0, 6.0), (3.45, -5.85, hs(3.3, -5.9) + 0.75)], 0.006,
                 mats.flat("KiteLine", "#f6f1e6"), C)
    kit.lifeguard_tower("BBTower", (-12.0, -15.0, 0.0), coll=C)
    # the low seawall with benches set into it
    geo.box("BBWall", (80, 0.5, 0.6), (0, -2.75, 0.3), mats.painted("BBWall", "#f3e3cf", var=0.05), coll=C)
    geo.box("BBWallCap", (80, 0.62, 0.08), (0, -2.75, 0.64), mats.painted("BBWallCap", "#fbf6ee", var=0.03), coll=C)
    for k, x in enumerate(range(-20, 21, 4)):              # pastel tiles on the wall face (the wide sees it)
        geo.box(f"BBWallTile{k}", (1.2, 0.02, 0.2), (x + 0.5, -3.01, 0.36), mats.flat(f"WallTile{k % 3}", ("#5ec8c0", "#ff8fa3",
                                                                                                         "#ffd05a")[k % 3]), coll=C)
    for k, x in enumerate((-9.0, 4.6, 16.0)):
        kit.bench(f"BBBench{k}", (x, -2.0, 0.15), yaw=0.0, coll=C)
    # the promenade: pink pavers, palms, lamps, bins, a bike rack, a newsbox
    kit.sidewalk("BBProm", -60, 60, -2.5, 4.0, coll=C, color="#e9c9bd")
    palms = {}
    for k, x in enumerate(range(-30, 31, 7)):
        h = rnd.uniform(6.5, 8.5)
        kit.palm(f"BBPalm{k}", (x + 3.5, 3.3, 0.15), h=h, seed=k + 21, coll=C)
        kit.grass_patch(f"BBPalmBed{k}", x + 2.9, x + 4.1, 2.8, 3.8, z=0.15, n=160, coll=C)
        palms[x + 3.5] = h
    for k, x in enumerate((-17.0, -6.0, 7.5, 18.0)):
        kit.lamp_post(f"BBLamp{k}", (x, -2.2, 0.15), h=4.8, coll=C, arm=0.8, yaw=math.pi / 2)
        setkit.lamp_glow((x, -1.4, 4.8), time, f"BBLampL{k}", coll=C)
    kit.trash_can("BBBin", (6.4, -1.9, 0.15), coll=C, color="#5ec8c0")
    kit.newsbox("BBNews", (-6.8, -1.9, 0.15), coll=C, color="#ff8fa3", word="DAILY TIDE")
    for k in range(5):
        geo.tube(f"BikeRack{k}", [(-12.0 + k * 0.5, -1.8, 0.15), (-12.0 + k * 0.5, -1.8, 0.95), (-11.6 + k * 0.5, -1.8, 0.95),
                                  (-11.6 + k * 0.5, -1.8, 0.15)], 0.025, mats.flat("Rack", "#c9ccd3", metal=0.9), C)
    # the boulevard: road, parked cars, a car driving by, the far sidewalk
    kit.road("BBRoad", -60, 60, 4.0, 11.0, coll=C)
    for k, (x, y, yaw, col, kind) in enumerate(((-11.0, 5.1, 0.0, "#ff9b6a", "convertible"), (6.0, 5.1, math.pi, "#c8b6f0", "sedan"),
                                                (14.0, 9.8, math.pi, "#7fd3c7", "wagon"), (-5.2, 8.9, math.pi, "#ffd05a", "sedan"))):
        kit.car(f"BBCar{k}", (x, y, 0.0), yaw, col, kind, C)
    if night:
        _night_car("BBCar3", (-5.2, 8.9, 0.0), math.pi, C)
    kit.sidewalk("BBFar", -60, 60, 11.0, 13.0, coll=C, color="#e3d6c4")
    # deco hotels with our own names, cafe storefronts on the ground floors, lit windows and neon fins at night
    names = [("CORAL", "#f7c6b4", "#5cc3b4", "#6ff3e0"), ("BREEZE", "#bfe2dc", "#ff8fa3", "#ff6fa8"),
             ("LUNA", "#f6e2b8", "#3d6fa8", "#7fb8ff"), ("PALMERA", "#e9d4ec", "#ffb07a", "#ffb05a"),
             ("SEASHELL", "#fbefe0", "#5ec8c0", "#ff6fa8")]
    x = -26.0
    lr = random.Random(77)
    for k, (nm, wall, acc, neon) in enumerate(names):
        w = rnd.uniform(9.0, 12.0)
        h = rnd.uniform(11.0, 16.0)
        kit.deco_building(f"Hotel{k}", (x, 13.0, 0.0), (w, 10.0, h), wall=wall, accent=acc, floors=4,
                          coll=C, seed=40 + k, fin_text=nm)
        kit.sign_board(f"HotelAwn{k}", (x + w / 2, 12.95, 3.4), [f"HOTEL {nm}"], w=min(w * 0.6, 6.0), h=0.6, bg=acc, fg="#fbf6ee",
                       coll=C, posts=False, sizes=[0.32])
        if time in ("night", "golden"):
            m = mats.unlit(f"Neon_{neon}_{time}", neon, 2.6 if night else 1.0)
            geo.text(f"HotelAwnNeon{k}", f"HOTEL {nm}", size=0.32, loc=(x + w / 2, 12.875, 3.7), mat=m, extrude=0.003,
                     font=kit.font("Bungee-Regular.ttf"), coll=C)
            bw = min(w * 0.6, 6.0)
            pts = [(x + w / 2 - bw / 2 - 0.05, 12.87, 3.36), (x + w / 2 + bw / 2 + 0.05, 12.87, 3.36),
                   (x + w / 2 + bw / 2 + 0.05, 12.87, 4.04), (x + w / 2 - bw / 2 - 0.05, 12.87, 4.04)]
            for j in range(4):                       # four straight tubes round the sign (a cyclic curve rounded it)
                geo.tube(f"HotelAwnTube{k}_{j}", [pts[j], pts[(j + 1) % 4]], 0.02, m, C)
        _neon_fin(k, x, 13.0, 0.0, w, h, nm, neon, time, C)
        _lit_windows(k, x, 13.0, 0.0, w, h, 4, time, C, lr)
        _storefront(k, x, w, acc, nm, time, C, rnd)
        x += w + 0.6
    _skyline("BBFar", -90, 90, 60, C, 44, 12, 34, time)
    for k, (x0, y0, z0) in enumerate(((-3.5, 0.5, 8.5), (3.0, -1.0, 10.0), (6.5, 4.0, 9.0))):     # gulls high over the wide
        if night:
            break
        kit.gull(f"BBGull{k}", (x0, y0, z0), span=0.8, flap=0.25 + 0.1 * k, yaw=0.6 * k + 2.0, coll=C)
    # promenade life behind the line-up (what the medium and close look at; nothing between the line-up camera and spots)
    for k, x in enumerate((-8.0, -3.6, 1.05, 3.6, 8.0)):
        y = 2.25 if k == 2 else -0.9
        geo.box(f"Planter{k}", (1.0, 1.0, 0.6), (x, y, 0.45), mats.painted("Planter", "#f3e3cf", var=0.05), bevel=0.05, coll=C)
        geo.box(f"PlanterTrim{k}", (1.06, 1.06, 0.06), (x, y, 0.76), mats.flat("PlanterTrim", "#5ec8c0"), bevel=0.02, coll=C)
        kit.hedge(f"PlanterH{k}", (x, y, 0.75), (0.9, 0.9, 0.45), coll=C, seed=k)
        for j in range(4):
            a = j * 1.6 + k
            geo.sphere(f"PlanterFl{k}{j}", 0.07, loc=(x + 0.3 * math.cos(a), y + 0.3 * math.sin(a), 1.12),
                       mat=mats.flat("PlanterBloom", "#ff5f8f", rough=0.5), segs=10, rings=6, coll=C)
    # flat things in the paving in front of the line (the medium's foreground; nothing stands up between camera and spots):
    # a small pastel tile inlay band, a chalk hopscotch, a chalk sun, a fallen frond
    inlay = [mats.painted(f"Inlay_{c}", c, var=0.06, bump=0.05) for c in ("#5ec8c0", "#ff8fa3", "#ffd05a", "#fbf6ee")]
    for i in range(-24, 25):
        geo.box(f"Inlay{i}", (0.17, 0.17, 0.006), (i * 0.3, 0.62, 0.151), inlay[i % 4], rot=(0, 0, math.pi / 4), coll=C)
    for side in (0.46, 0.78):
        geo.box(f"InlayLine{side}", (14.6, 0.035, 0.006), (0, side, 0.151), mats.painted("InlayLine", "#3d6fa8", var=0.05), coll=C)
    chalk = mats.flat("Chalk", "#f4efe6", rough=0.95)
    chalk2 = mats.flat("ChalkPink", "#ff9bb8", rough=0.95)
    for j, (cx, cy) in enumerate(((1.05, -0.25), (1.05, 0.11), (0.87, 0.47), (1.23, 0.47), (1.05, 0.83))):
        for a, b, sx, sy in ((cx, cy - 0.17, 0.36, 0.022), (cx, cy + 0.17, 0.36, 0.022), (cx - 0.17, cy, 0.022, 0.36),
                             (cx + 0.17, cy, 0.022, 0.36)):
            geo.box(f"Hop{j}_{a:.2f}{b:.2f}", (sx, sy, 0.004), (a, b, 0.153), chalk, coll=C)
        geo.text(f"HopN{j}", str(j + 1), size=0.14, loc=(cx, cy, 0.154), rot=(0, 0, 0), mat=chalk2, font=kit.font("Bungee-Regular.ttf"),
                 coll=C)
    sun = mats.flat("ChalkYel", "#ffe27a", rough=0.95)
    geo.cyl("ChalkSun", 0.12, 0.004, (-0.75, 0.95, 0.152), sun, segs=24, coll=C)
    for j in range(10):
        a = j * math.pi / 5
        geo.box(f"ChalkRay{j}", (0.09, 0.018, 0.004), (-0.75 + 0.18 * math.cos(a), 0.95 + 0.18 * math.sin(a), 0.152), sun,
                rot=(0, 0, a), coll=C)
    geo.tube("FallenFrond", [(1.9, 0.1, 0.17), (2.4, 0.4, 0.17), (2.9, 0.5, 0.17)], 0.03, mats.flat("Frond", "#6f8f3a", rough=0.8), C)
    for j in range(9):
        t = 0.1 + j * 0.1
        bx, by = 1.9 + t * 1.0, 0.1 + t * 0.42
        for s in (-1, 1):
            geo.box(f"FrondLf{j}{s}", (0.04, 0.32, 0.01), (bx + s * 0.06, by + s * 0.14, 0.165), mats.flat("Frond", "#6f8f3a", rough=0.8),
                    rot=(0, 0, 0.4 + s * 0.6), coll=C)
    # the shave-ice cart behind the line (left of the centre spot in the medium and close)
    CX, CY = -1.35, 2.55
    cart = mats.painted("Cart", "#ff8fa3", var=0.05)
    geo.box("VendorCart", (1.6, 0.9, 0.9), (CX, CY, 0.75), cart, bevel=0.05, coll=C)
    geo.box("VendorCartTop", (1.7, 1.0, 0.06), (CX, CY, 1.23), mats.flat("CartTop", "#fbf6ee", rough=0.4), bevel=0.02, coll=C)
    for s in (-1, 1):                                    # two big wheels on the ends of the cart (edge-on to the camera)
        geo.cyl(f"CartWheel{s}", 0.36, 0.07, (CX + s * 0.86, CY, 0.51), mats.flat("Tyre", "#2a2530"), rot=(0, math.pi / 2, 0),
                origin="center", segs=24, coll=C)
        geo.cyl(f"CartHub{s}", 0.2, 0.08, (CX + s * 0.86, CY, 0.51), mats.flat("CartHub", "#fbf6ee", rough=0.4), rot=(0, math.pi / 2, 0),
                origin="center", segs=20, coll=C)
    geo.tube("CartHandle", [(CX - 0.45, CY + 0.42, 1.0), (CX - 0.45, CY + 0.75, 1.05), (CX + 0.45, CY + 0.75, 1.05),
                            (CX + 0.45, CY + 0.42, 1.0)], 0.02, mats.flat("Chrome2", "#c9ced6", metal=1.0, rough=0.3), C)
    kit.umbrella("CartUmb", (CX, CY + 0.1, 1.2), color="#5ec8c0", coll=C, tilt=0.05)
    kit.sign_board("CartSign", (CX, CY - 0.47, 0.75), ["SHAVE ICE"], w=1.3, h=0.36, bg="#fbf6ec", fg="#e2424f", coll=C, posts=False,
                   sizes=[0.2])
    for j, col in enumerate(("#ff6f91", "#7fd3ff", "#ffd05a", "#c8f07a")):     # syrup bottles and cups on the cart
        geo.cyl(f"Syrup{j}", 0.045, 0.24, (CX - 0.5 + j * 0.14, CY + 0.25, 1.26), mats.flat(f"Syrup_{col}", col, rough=0.2,
                                                                                         transmission=0.3), segs=10, coll=C)
        geo.cyl(f"Cup{j}", 0.05, 0.1, (CX + 0.25 + j * 0.13, CY - 0.2, 1.26), mats.flat("CupWhite", "#fbf6ee"), r2=0.065, segs=10,
                coll=C)
        geo.sphere(f"CupIce{j}", 0.06, loc=(CX + 0.25 + j * 0.13, CY - 0.2, 1.38), mat=mats.flat(f"Ice_{col}", col, rough=0.5),
                   segs=10, rings=6, coll=C)
    if time in ("night", "golden"):
        geo.box("CartBulb", (0.08, 0.08, 0.1), (CX, CY + 0.1, 2.9), _glow("CartBulb", "#ffe2a8", 1.5), coll=C)
        setkit.point_light("CartGlow", (CX + 0.5, CY - 0.9, 2.3), energy=35 if night else 10, color=(1.0, 0.8, 0.55), coll=C)
    # the surf-rental sandwich board, a bench and a bin behind the line (right of the centre spot)
    for s in (-1, 1):
        geo.box(f"SBoard{s}", (0.6, 0.03, 0.9), (0.45, 2.05 + s * 0.15, 0.6), mats.painted("SBoardTeal", "#2f8a8f", var=0.03),
                rot=(s * 0.17, 0, 0), coll=C)
    kit.sign_board("SBoardT", (0.45, 1.88, 0.4), ["SURF", "RENTALS"], w=0.5, h=0.5, bg="#2f8a8f", fg="#fbf6ee", coll=C, posts=False,
                   sizes=[0.12, 0.09])
    _surfboard("RentBoard0", (2.2, 2.75, 1.05), "#ff8fa3", "#fbf6ee", C, rot=(math.pi / 2 - 0.15, 0, 0.1))
    _surfboard("RentBoard1", (2.55, 2.8, 1.05), "#7fd3ff", "#ffd05a", C, rot=(math.pi / 2 - 0.18, 0, -0.05))
    kit.bench("BBBenchBack", (-0.35, 3.0, 0.15), yaw=math.pi, coll=C)
    kit.trash_can("BBBin2", (-3.7, 2.5, 0.15), coll=C, color="#ffd05a")
    kit.newsbox("BBNews2", (-4.4, 2.6, 0.15), coll=C, color="#5ec8c0", word="DAILY TIDE")
    for k, (x, col) in enumerate(((-11.0, "#5ec8c0"), (-10.4, "#ffd05a"))):
        geo.tube(f"Bike{k}", [(x, -1.6, 0.5), (x, -1.0, 0.5), (x, -1.3, 0.9), (x, -1.6, 0.5)], 0.025, mats.flat(f"Bike{col}", col), C)
        for yy in (-1.75, -0.85):
            geo.tube(f"BikeW{k}{yy}", [(x, yy + 0.3 * math.cos(a), 0.45 + 0.3 * math.sin(a)) for a in [i / 16 * 2 * math.pi for i in range(16)]],
                     0.018, mats.flat("BikeTyre", "#2a2530"), C, cyclic=True)
    geo.box("Scooter", (0.25, 1.1, 0.12), (-6.0, 0.8, 0.3), mats.flat("Scooter", "#7fd3ff", rough=0.4), bevel=0.04, coll=C)
    geo.cyl("ScooterPole", 0.02, 0.9, (-6.0, 1.3, 0.3), mats.flat("ScooterPole", "#c9ccd3", metal=0.9), segs=8, coll=C)
    # string lights hung between two palm trunks (the wire ends in the trunks, not in mid-air)
    for k, (xa, xb) in enumerate(((-5.5, 1.5), (1.5, 8.5))):
        ends = []
        for xp in (xa, xb):
            t = (3.45 / palms[xp]) ** 2 * 1.4
            ends.append((xp + 0.6 * t, 3.3 + 0.2 * t, 3.6))
        _string_lights(f"BBLights{k}", ends[0], ends[1], 14, time, C)
    return {}
