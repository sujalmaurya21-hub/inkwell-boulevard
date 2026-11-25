# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Mr Miro
"""The swamp airboat dock (ours): a weathered wooden dock along a muddy bank (land y < 0, dock y 0 .. 3.4), our
"GATOR GLIDE" rental shack on the dock's east end, two airboats with big caged fans moored behind it (y 4.5 .. 7),
dark green water with lily pads, bald cypress trees with hanging moss, and a toon alligator (eyes + snout above the
water) lurking behind the main spot. Made-up words only."""
import math
import random

import bpy

import geo
import kit
import mats
import props
import setkit

SUN = {"day": (-0.55, -0.7, 0.5), "golden": (-0.92, -0.12, 0.13)}
MAIN = "dock_main"
DZ = 0.35                                   # dock deck top
SPOTS = {
    "dock_main": dict(loc=(0.0, 1.4, DZ), yaw=0.0, kind="stand"),
    "dock_left": dict(loc=(-1.6, 1.2, DZ), yaw=0.3, kind="stand"),
    "pier_shack": dict(loc=(-2.4, 7.6, DZ), yaw=0.0, kind="stand"),
    "boat_seat": dict(loc=(1.3, 8.15, 0.69), yaw=0.95, kind="sit"),
    "cooler_sit": dict(loc=(-3.4, 0.9, 0.83), yaw=0.3, kind="sit"),
    "bank_edge": dict(loc=(-0.6, -1.4, 0.25), yaw=0.2, kind="stand"),
    "walk_in": dict(loc=(-8.0, 1.4, DZ), yaw=-math.pi / 2, kind="walk_in", to=(0.0, 1.4, DZ)),
    "walk_out": dict(loc=(0.0, 1.4, DZ), yaw=math.pi, kind="walk_out", to=(0.0, -6.0, 0.25)),
}
CAMS = {
    "wide": ((1.5, -0.9, 1.2), (-1.1, 8.0, 3.0), 18),
    "medium": ((0.35, -1.0, 1.44), (0.0, 1.4, 0.99), 40),
    "close": ((0.25, 0.0, 1.56), (0.0, 1.4, 1.26), 50),
}


# ------------------------------------------------------------------ pieces (all ours)
def _toon(name, color, shade=0.72, gloss=0.35):
    import char
    return char.toon_flat(name, color, shade_mult=shade, gloss=gloss)


def airboat(name, loc, yaw, hull, accent, word, C, seat="#ff8fa3"):
    """A flat-bottom airboat: shallow hull with a raked bow, passenger benches, a raised driver's seat, an engine and
    a big round fan cage at the stern with rudders behind. loc = hull centre at the waterline; bow along +X."""
    root = geo.empty(name, loc, C)
    hm = mats.painted(f"ABHull_{hull}", hull, var=0.06, bump=0.05, rough=0.5)
    am = mats.painted(f"ABAcc_{accent}", accent, var=0.05, rough=0.5)
    steel = mats.flat("ABSteel", "#c9ced6", rough=0.3, metal=1.0)
    cage = mats.flat("ABCage", "#4a5260", rough=0.35, metal=0.6)
    dark = mats.flat("ABDark", "#2a2a30", rough=0.5, metal=0.3)
    sm = mats.painted(f"ABSeat_{seat}", seat, var=0.04, rough=0.55)
    ps = []
    ps.append(geo.box(f"{name}_hull", (3.6, 2.0, 0.42), (-0.2, 0, 0.12), hm, bevel=0.06, coll=C))
    ps.append(geo.box(f"{name}_bow", (1.0, 2.0, 0.3), (1.9, 0, 0.3), hm, rot=(0, -0.38, 0), bevel=0.05, coll=C))
    for s in (-1, 1):
        ps.append(geo.box(f"{name}_strip{s}", (3.7, 0.04, 0.1), (-0.15, s * 1.01, 0.22), am, coll=C))
        t = geo.text(f"{name}_name{s}", word, size=0.17, loc=(-0.4, s * 1.03, 0.07),
                     rot=(math.pi / 2, 0, 0 if s < 0 else math.pi), mat=mats.flat("ABInk", "#fbf6ee"),
                     font=kit.font("Bungee-Regular.ttf"), coll=C)
        ps.append(t)
    ps.append(geo.box(f"{name}_deck", (3.4, 1.84, 0.04), (-0.2, 0, 0.34),
                      mats.pbr("ABDeck", "rubber_tiles", tint="#3a3d45", tint_amt=0.6, scale=0.8), coll=C))
    for k, x in enumerate((0.9, 0.15)):                         # two passenger benches
        ps.append(geo.box(f"{name}_bench{k}", (0.5, 1.6, 0.14), (x, 0, 0.62), sm, bevel=0.04, coll=C))
        ps.append(geo.box(f"{name}_bback{k}", (0.1, 1.6, 0.42), (x - 0.27, 0, 0.84), sm, bevel=0.03, rot=(0, 0.15, 0), coll=C))
        for s in (-1, 1):
            ps.append(geo.box(f"{name}_bleg{k}{s}", (0.06, 0.06, 0.26), (x, s * 0.7, 0.44), steel, coll=C))
    for sx in (-1, 1):                                          # the raised driver's seat on a frame
        for sy in (-1, 1):
            ps.append(geo.cyl(f"{name}_tower{sx}{sy}", 0.03, 1.0, (-0.75 + sx * 0.22, sy * 0.25, 0.36), steel, segs=8, coll=C))
    ps.append(geo.box(f"{name}_dseat", (0.55, 0.6, 0.12), (-0.75, 0, 1.4), sm, bevel=0.04, coll=C))
    ps.append(geo.box(f"{name}_dback", (0.1, 0.6, 0.5), (-1.02, 0, 1.66), sm, bevel=0.03, rot=(0, 0.2, 0), coll=C))
    ps.append(geo.box(f"{name}_foot", (0.4, 0.6, 0.04), (-0.35, 0, 0.95), steel, coll=C))
    ps.append(geo.cyl(f"{name}_stick", 0.02, 0.55, (-0.45, 0.3, 1.0), dark, rot=(0, 0.3, 0), segs=8, coll=C))
    # engine + exhaust
    ps.append(geo.box(f"{name}_eng", (0.6, 0.62, 0.5), (-1.45, 0, 0.75), mats.flat("ABEngine", "#3b3f48", rough=0.4, metal=0.5),
                      bevel=0.05, coll=C))
    ps.append(geo.box(f"{name}_engc", (0.5, 0.5, 0.12), (-1.45, 0, 1.06), am, bevel=0.03, coll=C))
    for s in (-1, 1):
        ps.append(geo.tube(f"{name}_exh{s}", [(-1.3, s * 0.32, 0.9), (-1.2, s * 0.45, 1.1), (-1.25, s * 0.45, 1.5)], 0.035,
                           steel, C))
    # the fan cage: two big rings joined by bars, a spoked back grille, a two-blade prop on a hub
    cx, cz, R = -2.05, 1.38, 0.95
    ring = [(0.0, R * math.cos(a), R * math.sin(a)) for a in [i / 24 * 2 * math.pi for i in range(24)]]
    for k, dx in enumerate((0.16, -0.22)):
        ps.append(geo.tube(f"{name}_ring{k}", [(cx + dx, y, cz + z) for _, y, z in ring], 0.045, cage, C, cyclic=True))
    for rr in (0.62, 0.32):
        ps.append(geo.tube(f"{name}_ringi{rr}", [(cx - 0.22, y * rr / R, cz + z * rr / R) for _, y, z in ring], 0.02, cage, C,
                           cyclic=True))
    for k in range(12):
        a = k / 12 * 2 * math.pi
        y, z = math.cos(a), math.sin(a)
        ps.append(geo.tube(f"{name}_spoke{k}", [(cx - 0.22, 0.08 * y, cz + 0.08 * z), (cx - 0.22, R * y, cz + R * z)], 0.014,
                           cage, C))
        if k % 2 == 0:
            ps.append(geo.tube(f"{name}_bar{k}", [(cx + 0.16, R * y, cz + R * z), (cx - 0.22, R * y, cz + R * z)], 0.025, cage, C))
    ps.append(geo.cyl(f"{name}_hub", 0.1, 0.3, (cx + 0.05, 0, cz), dark, rot=(0, math.pi / 2, 0), origin="center", segs=16,
                      coll=C))
    prop_m = mats.flat("ABProp", "#8a5a3c", rough=0.45)
    for k, a in enumerate((0.35, 0.35 + math.pi)):
        ps.append(geo.box(f"{name}_blade{k}", (0.06, 0.26, 0.86), (cx, 0.45 * math.sin(a), cz + 0.45 * math.cos(a)), prop_m,
                          rot=(-a, 0.25, 0), bevel=0.02, coll=C))
    for s in (-1, 1):                                            # struts from the deck to the cage
        ps.append(geo.tube(f"{name}_strut{s}", [(-1.2, s * 0.6, 0.36), (cx + 0.1, s * 0.75, cz - 0.4)], 0.03, steel, C))
        ps.append(geo.tube(f"{name}_strutb{s}", [(-2.3, s * 0.5, 0.36), (cx - 0.2, s * 0.7, cz - 0.6)], 0.03, steel, C))
    for k in range(3):                                           # rudders behind the cage
        ps.append(geo.box(f"{name}_rud{k}", (0.42, 0.03, 1.0), (cx - 0.55, -0.45 + k * 0.45, cz), am, bevel=0.01, coll=C))
    ps.append(geo.cyl(f"{name}_flagp", 0.012, 1.4, (cx - 0.3, 0.0, cz + R), steel, segs=6, coll=C))
    ps.append(geo.box(f"{name}_flag", (0.4, 0.015, 0.24), (cx - 0.5, 0.0, cz + R + 1.25), am, coll=C))
    for p_ in ps:
        p_.parent = root
    root.rotation_euler = (0, 0, yaw)
    return root


def cypress(name, loc, h, C, seed=1, moss=10):
    """A bald cypress in the water: a flared buttress base, a tall straight trunk, flat olive canopy pads, grey-green
    Spanish moss hanging from the branches, a few knees around the base."""
    rnd = random.Random(seed)
    x, y, z = loc
    bark = mats.painted("CypBark", "#7a5f4a", var=0.2, scale=2, detail_scale=55, bump=0.5, rough=0.9, base2="#a08670")
    leaf = mats.painted("CypLeaf", "#4f6e34", var=0.22, scale=1.5, detail_scale=12, bump=0.25, rough=0.8, base2="#7f9a46")
    moss_m = mats.painted("CypMoss", "#7d8c64", var=0.18, scale=3, detail_scale=30, bump=0.2, rough=0.95, base2="#a2ad86")
    geo.cyl(f"{name}_base", 0.75, 1.5, (x, y, z - 0.3), bark, r2=0.24, segs=10, coll=C)
    geo.cyl(f"{name}_trunk", 0.24, h - 1.0, (x, y, z + 1.0), bark, r2=0.09, segs=10, coll=C)
    for k in range(rnd.randint(3, 5)):                       # knees
        a = rnd.uniform(0, 2 * math.pi)
        d = rnd.uniform(1.0, 2.0)
        geo.cyl(f"{name}_knee{k}", 0.12, rnd.uniform(0.3, 0.6), (x + d * math.cos(a), y + d * math.sin(a), z - 0.1), bark, r2=0.03,
                segs=8, coll=C)
    pads = []
    for k in range(5):
        zz = z + h * (0.45 + 0.12 * k) + rnd.uniform(-0.3, 0.3)
        a = rnd.uniform(0, 2 * math.pi) if k else 0.3
        d = rnd.uniform(0.9, 1.8) * (1.0 - 0.14 * k)
        px, py = x + d * math.cos(a), y + d * math.sin(a)
        rr = rnd.uniform(1.1, 1.6) * (1.0 - 0.1 * k)
        geo.tube(f"{name}_br{k}", [(x, y, zz - 0.8), (x + 0.5 * (px - x), y + 0.5 * (py - y), zz - 0.1), (px, py, zz)], 0.06, bark, C)
        for j in range(4):                                       # an irregular clump, not a plate
            b = rnd.uniform(0, 2 * math.pi)
            e = rr * rnd.uniform(0.2, 0.7)
            geo.sphere(f"{name}_pad{k}_{j}", rr * rnd.uniform(0.55, 0.8), loc=(px + e * math.cos(b), py + e * math.sin(b),
                                                                             zz + rnd.uniform(-0.05, 0.3)),
                       mat=leaf, scale=(1.15, 1.0, 0.55), segs=12, rings=7, coll=C)
        pads.append((px, py, zz, rr))
    geo.sphere(f"{name}_top", 0.9, loc=(x, y, z + h + 0.2), mat=leaf, scale=(1.0, 1.0, 0.7), segs=12, rings=7, coll=C)
    for k in range(moss):
        px, py, zz, rr = pads[k % len(pads)]
        a = rnd.uniform(0, 2 * math.pi)
        d = rr * rnd.uniform(0.3, 0.95)
        L = rnd.uniform(1.0, 2.4)
        mx, my = px + d * math.cos(a), py + d * math.sin(a)
        ph, amp = rnd.uniform(0, 6.28), rnd.uniform(0.06, 0.12)
        pts = [(mx + amp * math.sin(ph + 2.4 * t), my + amp * math.cos(ph + 1.7 * t), zz + 0.05 - L * t / 5) for t in range(6)]
        geo.tube(f"{name}_moss{k}", pts, rnd.uniform(0.045, 0.07), moss_m, C, res=4, bevel_res=2,
                 taper=[1.0, 1.1, 0.9, 0.7, 0.45, 0.15])
        geo.tube(f"{name}_mossb{k}", [(x_ + 0.06, y_ + 0.04, z_ - 0.1) for x_, y_, z_ in pts[:5]], 0.025, moss_m, C, res=4, bevel_res=2,
                 taper=[1.0, 0.9, 0.7, 0.4, 0.1])


def lily_pads(prefix, cx, cy, n, spread, C, seed=3):
    rnd = random.Random(seed)
    import bmesh
    pad_m = mats.painted("LilyPad", "#4f8a3a", var=0.15, scale=6, detail_scale=30, bump=0.1, rough=0.6, base2="#78b04a")
    fl = mats.flat("LilyFlower", "#ffb3cf", rough=0.5)
    fy = mats.flat("LilyHeart", "#ffd05a", rough=0.5)
    for k in range(n):
        r = rnd.uniform(0.18, 0.38)
        x, y = cx + rnd.gauss(0, spread), cy + rnd.gauss(0, spread * 0.6)
        bm = bmesh.new()
        c = bm.verts.new((0, 0, 0))
        a0 = rnd.uniform(0, 2 * math.pi)
        ring = [bm.verts.new((r * math.cos(a0 + 0.35 + t / 14 * (2 * math.pi - 0.7)),
                              r * math.sin(a0 + 0.35 + t / 14 * (2 * math.pi - 0.7)), 0)) for t in range(15)]
        for i in range(14):
            bm.faces.new((c, ring[i], ring[i + 1]))
        ob = geo.obj_from_bm(f"{prefix}{k}", bm, pad_m, coll=C)
        ob.location = (x, y, 0.012)
        if rnd.random() < 0.25:
            for j in range(5):
                a = j / 5 * 2 * math.pi
                geo.sphere(f"{prefix}f{k}{j}", 0.05, loc=(x + 0.04 * math.cos(a), y + 0.04 * math.sin(a), 0.06), mat=fl,
                           scale=(1.6, 0.7, 0.6), segs=8, rings=6, coll=C).rotation_euler = (0, 0.5, a)
            geo.sphere(f"{prefix}fh{k}", 0.03, loc=(x, y, 0.08), mat=fy, segs=8, rings=6, coll=C)


def alligator(name, loc, yaw, C):
    """Just the eyes, brow ridges and the long snout above the water, cel-shaded with the show's plum outline, plus
    soft ripple rings. loc = water level under the snout middle; the snout points +X before yaw."""
    root = geo.empty(name, loc, C)
    skin = _toon("GatorSkin", "#5f8f4a", shade=0.68, gloss=0.3)
    belly = _toon("GatorLight", "#a9c46a", shade=0.75, gloss=0.3)
    eye = _toon("GatorEye", "#f2d33a", shade=0.8, gloss=0.8)
    pupil = _toon("GatorPupil", "#2a0c22", shade=0.9, gloss=0.6)
    ink = mats.outline_mat()
    ps = []
    sn = geo.sphere(f"{name}_snout", 0.3, loc=(0.25, 0, -0.04), mat=skin, scale=(2.3, 0.72, 0.32), segs=24, rings=12, coll=C)
    ps.append(sn)
    head = geo.sphere(f"{name}_head", 0.36, loc=(-0.45, 0, -0.06), mat=skin, scale=(1.2, 1.0, 0.36), segs=24, rings=12, coll=C)
    ps.append(head)
    ps.append(geo.sphere(f"{name}_lip", 0.3, loc=(0.25, 0, -0.07), mat=belly, scale=(2.25, 0.76, 0.2), segs=20, rings=10, coll=C))
    for s in (-1, 1):
        ps.append(geo.sphere(f"{name}_nos{s}", 0.055, loc=(0.86, s * 0.07, 0.045), mat=skin, segs=12, rings=8, coll=C))
        ps.append(geo.sphere(f"{name}_brow{s}", 0.11, loc=(-0.5, s * 0.17, 0.08), mat=skin, scale=(1.3, 1.0, 0.95), segs=16,
                             rings=10, coll=C))
        ps.append(geo.sphere(f"{name}_eye{s}", 0.075, loc=(-0.46, s * 0.19, 0.13), mat=eye, segs=16, rings=10, coll=C))
        pu = geo.box(f"{name}_pup{s}", (0.03, 0.02, 0.1), (-0.395, s * 0.2, 0.14), pupil, coll=C)
        ps.append(pu)
        for k in range(4):                                       # teeth peeking out along the jaw line
            ps.append(geo.cyl(f"{name}_tooth{s}{k}", 0.018, 0.05, (0.05 + 0.18 * k, s * 0.205, -0.06), _toon("GatorTooth", "#fbf6ea"),
                              r2=0.0, rot=(math.pi, 0, 0), segs=6, coll=C))
    for k in range(4):                                           # scutes trailing back
        ps.append(geo.sphere(f"{name}_scute{k}", 0.07, loc=(-1.0 - 0.32 * k, 0, -0.02), mat=skin, scale=(1.4, 1.0, 0.7), segs=12,
                             rings=8, coll=C))
    for p_ in ps:
        if p_.name.startswith(f"{name}_pup") or "tooth" in p_.name:
            continue
        geo.add_outline(p_, 0.012, ink)
    rip = mats.flat("Ripple", "#c9dcc0", rough=0.4, alpha=0.55)
    for k, rr in enumerate((0.55, 0.85, 1.2)):
        t = geo.tube(f"{name}_rip{k}", [(rr * 1.6 * math.cos(a) - 0.2, rr * math.sin(a), 0.0)
                                        for a in [i / 24 * 2 * math.pi for i in range(24)]], 0.012, rip, C, cyclic=True)
        ps.append(t)
    for p_ in ps:
        p_.parent = root
    root.rotation_euler = (0, 0, yaw)
    return root


def life_vest(name, loc, yaw, C, color="#ff7a2a", flat=False):
    """An orange life vest: two foam front panels, a collar, black straps with buckles, a reflective patch."""
    root = geo.empty(name, loc, C)
    fm = mats.painted(f"Vest_{color}", color, var=0.06, rough=0.6)
    blk = mats.flat("VestStrap", "#1f1d22", rough=0.7)
    ps = []
    for s in (-1, 1):
        ps.append(geo.box(f"{name}_p{s}", (0.2, 0.1, 0.48), (s * 0.11, 0, 0), fm, bevel=0.04, coll=C))
    ps.append(geo.box(f"{name}_col", (0.36, 0.11, 0.1), (0, 0.01, 0.27), fm, bevel=0.035, coll=C))
    for k, zz in enumerate((-0.1, 0.08)):
        ps.append(geo.box(f"{name}_st{k}", (0.44, 0.115, 0.035), (0, 0, zz), blk, coll=C))
        ps.append(geo.box(f"{name}_bk{k}", (0.06, 0.12, 0.05), (0, -0.002, zz), mats.flat("VestBuckle", "#c9ccd3", metal=0.6), coll=C))
    ps.append(geo.box(f"{name}_refl", (0.08, 0.104, 0.05), (0.12, -0.001, 0.17), mats.flat("VestRefl", "#e9eef2", rough=0.3), coll=C))
    for p_ in ps:
        p_.parent = root
    root.rotation_euler = (math.pi / 2 if flat else 0, 0, yaw)
    return root


def cattails(prefix, x0, x1, y, C, seed=5, n=26, z=0.0):
    rnd = random.Random(seed)
    stem = mats.flat("CattailStem", "#6f8f3e", rough=0.7)
    head = mats.painted("CattailHead", "#6b4a2f", var=0.1, rough=0.9)
    blade = mats.flat("ReedBlade", "#87a64a", rough=0.7)
    for k in range(n):
        x = rnd.uniform(x0, x1)
        yy = y + rnd.uniform(-0.4, 0.4)
        h = rnd.uniform(0.8, 1.5)
        tilt = (rnd.uniform(-0.12, 0.12), rnd.uniform(-0.12, 0.12), 0)
        geo.cyl(f"{prefix}s{k}", 0.012, h, (x, yy, z), stem, rot=tilt, segs=5, coll=C)
        if k % 2 == 0:
            geo.cyl(f"{prefix}h{k}", 0.035, 0.2, (x + tilt[1] * h, yy - tilt[0] * h, z + h - 0.25), head, segs=8, coll=C)
        geo.cyl(f"{prefix}b{k}", 0.02, h * 0.8, (x + 0.05, yy, z), blade, r2=0.002, rot=(rnd.uniform(-0.3, 0.3), rnd.uniform(-0.3, 0.3), 0),
                segs=4, coll=C)


def lantern_post(name, loc, time, C, h=1.6):
    x, y, z = loc
    wood = mats.pbr("DockEdge", "wood_planks", tint="#7a5e48", tint_amt=0.5, scale=0.8)
    geo.box(f"{name}_post", (0.12, 0.12, h), (x, y, z + h / 2), wood, coll=C)
    geo.box(f"{name}_arm", (0.4, 0.06, 0.06), (x + 0.15, y, z + h - 0.05), wood, coll=C)
    on = time in ("night", "golden")
    geo.cyl(f"{name}_lamp", 0.07, 0.2, (x + 0.3, y, z + h - 0.35), mats.flat(f"Lantern{on}", "#fff1d0",
                                                                         emission="#ffc777" if on else None, estr=6.0 if on else 0),
            segs=12, coll=C)
    geo.cyl(f"{name}_cap", 0.1, 0.05, (x + 0.3, y, z + h - 0.15), mats.flat("LanternCap", "#2a2a30", metal=0.5), r2=0.03, segs=12,
            coll=C)


# ------------------------------------------------------------------ the set
def build(sc, time="day"):
    C = geo.collection("Set")
    rnd = random.Random(17)
    night = time == "night"
    on = time in ("night", "golden")
    BZ = 0.25                                                    # bank top
    # water + bank
    geo.plane("SwampWater", 160, 140, loc=(0, 60, 0.0), mat=mats.water("SwampWater", shallow="#5e7a3c", deep="#22341f",
                                                                        wave_scale=3.0), coll=C)
    mud = mats.painted("BankMud", "#6e5b42", var=0.2, scale=1.2, detail_scale=25, bump=0.5, rough=0.95, base2="#8a7656")
    geo.box("Bank", (60, 14, 0.4), (0, -7.0, BZ - 0.2), mud, coll=C)
    geo.box("BankSlope", (60, 1.2, 0.3), (0, -0.2, 0.02), mud, rot=(0.25, 0, 0), coll=C)
    kit.grass_patch("BankGrassL", -14, -1.6, -6.0, -0.5, z=BZ, n=2200, h=0.24, seed=4, coll=C, root="#3d5a26", tip="#a0b85a")
    kit.grass_patch("BankGrassR", 1.2, 12, -6.0, -0.5, z=BZ, n=1800, h=0.24, seed=5, coll=C, root="#3d5a26", tip="#a0b85a")
    cattails("CatL", -9.0, -2.0, -0.3, C, seed=2, n=34, z=0.0)
    cattails("CatR", 3.0, 12.0, -0.2, C, seed=3, n=30, z=0.0)
    cattails("CatFar", 4.5, 12.0, 10.0, C, seed=6, n=26, z=-0.1)
    cattails("CatFarL", -12.0, -5.0, 12.0, C, seed=7, n=22, z=-0.1)
    geo.box("DirtPath", (2.0, 6.0, 0.02), (0.2, -3.2, BZ + 0.01), mats.painted("DirtPath", "#9a8466", var=0.18, bump=0.4, rough=0.95),
            coll=C)
    # the main dock along the bank, a finger pier out to the shack platform
    deck = mats.pbr("SwampDeck", "wood_floor_deck", tint="#a08a72", tint_amt=0.45, scale=1.3)
    edge = mats.pbr("DockEdge", "wood_planks", tint="#7a5e48", tint_amt=0.5, scale=0.8)
    plank_gap = mats.flat("PlankGap", "#3a2c22", rough=0.9)
    geo.box("Dock", (14.0, 3.4, 0.12), (0.0, 1.7, DZ - 0.06), deck, coll=C)
    for yy in (0.0, 3.4):
        geo.box(f"DockEdge{yy}", (14.0, 0.12, 0.24), (0.0, yy, DZ - 0.12), edge, coll=C)
    for k in range(-23, 24):
        geo.box(f"Seam{k}", (0.012, 3.38, 0.004), (k * 0.3, 1.7, DZ + 0.002), plank_gap, coll=C)
    for k, x in enumerate(range(-7, 8, 2)):
        if abs(x) > 2:
            setkit.piling(f"DPilF{k}", (x, 0.05, DZ - 0.05), h=1.35, coll=C, seed=k)
        if abs(x + 2.4) > 1.0 and x not in (1, 3):
            setkit.piling(f"DPilB{k}", (x, 3.35, DZ - 0.05), h=1.7, coll=C, seed=k)
    geo.box("Finger", (1.3, 4.9, 0.12), (-2.4, 5.85, DZ - 0.06), deck, coll=C)
    for k in range(17):
        geo.box(f"FSeam{k}", (1.28, 0.012, 0.004), (-2.4, 3.5 + k * 0.29, DZ + 0.002), plank_gap, coll=C)
    for yy in (4.6, 6.4, 8.0):
        for sx in (-1, 1):
            setkit.piling(f"FPil{yy}{sx}", (-2.4 + sx * 0.7, yy, DZ - 0.05), h=1.7, coll=C)
    stain = mats.flat("DeckStain", "#5f4c3c", rough=0.95, alpha=0.45)
    for k in range(7):
        geo.box(f"DeckStain{k}", (rnd.uniform(0.3, 0.9), rnd.uniform(0.2, 0.5), 0.004), (rnd.uniform(-6, 6), rnd.uniform(0.3, 3.0),
                                                                                       DZ + 0.004), stain, coll=C)
    setkit.cleat("FCleat0", (-1.85, 5.0, DZ + 0.03), coll=C)
    setkit.cleat("FCleat1", (-2.95, 6.2, DZ + 0.03), coll=C)
    # the airboats, sterns (fan cages) toward the dock
    airboat("AirboatA", (-5.3, 5.9, 0.0), math.pi / 2 + 0.3, "#bfe8de", "#ff6f91", "GATOR GLIDE 1", C, seat="#fbf6ee")
    airboat("AirboatB", (1.05, 7.8, 0.0), math.pi + 0.95, "#ffd05a", "#3d6fa8", "GATOR GLIDE 2", C, seat="#ff8fa3")
    rope = mats.flat("Rope", "#d8c49a", rough=0.9)
    geo.tube("MoorA", [(-3.0, 4.6, DZ + 0.3), (-3.6, 4.8, 0.2), (-4.3, 4.9, 0.35)], 0.018, rope, C)
    geo.tube("MoorB", [(0.2, 3.4, DZ + 0.05), (0.2, 4.6, 0.2), (0.3, 5.8, 0.35)], 0.018, rope, C)
    # the rental shack on its platform at the end of the finger pier: plank walls, tin roof, service window, our signs
    SX, SY = -2.4, 10.0
    geo.box("ShackDeck", (5.2, 4.0, 0.12), (SX, SY - 0.2, DZ - 0.06), deck, coll=C)
    for sx in (-2.4, 2.4):
        for yy in (8.3, 11.6):
            setkit.piling(f"SPil{sx}{yy}", (SX + sx, yy, DZ - 0.05), h=1.5, coll=C)
    shack = mats.pbr("SwampShackPBR", "wood_planks", tint="#7fbfb0", tint_amt=0.65, scale=1.1)
    trim = mats.painted("ShackTrim", "#f3ead8", var=0.05)
    fy = SY - 1.2                                                # the front wall
    geo.box("ShackBack", (3.8, 0.15, 2.8), (SX, SY + 1.3, DZ + 1.4), shack, coll=C)
    for sx in (-1, 1):
        geo.box(f"ShackSide{sx}", (0.15, 2.6, 2.8), (SX + sx * 1.85, SY + 0.05, DZ + 1.4), shack, coll=C)
    geo.box("ShackFrontL", (1.0, 0.15, 2.8), (SX - 1.4, fy, DZ + 1.4), shack, coll=C)
    geo.box("ShackFrontR", (0.9, 0.15, 2.8), (SX + 1.45, fy, DZ + 1.4), shack, coll=C)
    geo.box("ShackFrontLow", (1.9, 0.15, 1.0), (SX + 0.05, fy, DZ + 0.5), shack, coll=C)
    geo.box("ShackFrontTop", (1.9, 0.15, 0.6), (SX + 0.05, fy, DZ + 2.5), shack, coll=C)
    geo.box("ShackCounter", (2.0, 0.5, 0.08), (SX + 0.05, fy - 0.15, DZ + 1.02), trim, coll=C)
    geo.box("ShackInside", (3.5, 0.05, 2.6), (SX, SY + 1.2, DZ + 1.3), mats.painted("ShackIn", "#6a8f88", var=0.08), coll=C)
    geo.box("ShackFloorIn", (3.6, 2.4, 0.03), (SX, SY, DZ + 0.02), mats.painted("ShackFl", "#8a7058", var=0.1), coll=C)
    for k, (x0, z0) in enumerate(((-1.85, 0.6), (1.85, 0.6))):
        geo.box(f"ShackCorner{k}", (0.16, 0.16, 2.85), (SX + x0, fy, DZ + 1.42), trim, coll=C)
    tin = mats.flat("TinRoof", "#b9bec4", rough=0.35, metal=0.8)
    tin2 = mats.flat("TinRoofB", "#a3a9b0", rough=0.4, metal=0.8)
    for k in range(15):
        geo.box(f"Tin{k}", (0.3, 3.4, 0.04), (SX - 2.1 + k * 0.3, SY + 0.05, DZ + 3.0), tin if k % 2 else tin2, rot=(-0.16, 0, 0),
                coll=C)
    rust = mats.flat("TinRust", "#a4663a", rough=0.9, alpha=0.6)
    for k in range(4):
        geo.box(f"TinRust{k}", (0.25, rnd.uniform(0.4, 1.0), 0.01), (SX - 1.5 + k * 0.9, SY - 0.8, DZ + 3.1), rust, rot=(-0.16, 0, 0),
                coll=C)
    for sx in (-1, 1):
        geo.box(f"ShackPorchPost{sx}", (0.12, 0.12, 2.6), (SX + sx * 1.95, fy - 0.9, DZ + 1.3), trim, coll=C)
    geo.box("ShackPorchRoof", (4.2, 1.0, 0.06), (SX, fy - 0.55, DZ + 2.65), mats.painted("PorchRoof", "#ff8fa3", var=0.05),
            rot=(-0.12, 0, 0), coll=C)
    kit.sign_board("ShackSign", (SX, fy - 0.15, DZ + 3.05), ["GATOR GLIDE", "AIRBOAT TOURS"], w=3.7, h=1.1, bg="#ffd05a",
                   fg="#1f4a44", coll=C, posts=False, sizes=[0.5, 0.26])
    kit.sign_board("ShackPrice", (SX - 1.4, fy - 0.1, DZ + 1.75), ["RIDES $25", "KIDS $10", "VESTS ON!"], w=0.95, h=0.85,
                   bg="#fbf6ec", fg="#e2424f", coll=C, posts=False, sizes=[0.13, 0.11, 0.11])
    kit.sign_board("ShackOpen", (SX + 1.45, fy - 0.1, DZ + 1.95), ["OPEN"], w=0.8, h=0.32, bg="#ff3f7a" if night else "#ff6f91",
                   fg="#fff6ea", coll=C, posts=False, sizes=[0.2])
    for k in range(2):                                           # life vests on pegs at the shack front
        life_vest(f"VestW{k}", (SX + 1.2 + k * 0.48, fy - 0.12, DZ + 0.75), 0.0, C, color=("#ff7a2a", "#ffd05a")[k])
    for k in range(3):
        life_vest(f"VestP{k}", (SX - 0.6 + 0.6 * k, fy - 0.12, DZ + 2.0), 0.0, C, color=("#ff7a2a", "#ff9b3a", "#ff6f91")[k])
    geo.box("ShRegister", (0.4, 0.35, 0.25), (SX - 0.4, fy + 0.15, DZ + 1.18), mats.flat("RegisterM", "#3a3946", rough=0.4), coll=C)
    geo.box("ShShelf", (2.4, 0.3, 0.04), (SX, SY + 1.0, DZ + 1.58), trim, coll=C)
    for k in range(7):
        col = ("#ff6f91", "#7fd3ff", "#ffd05a", "#c8f07a", "#ff9b6a", "#b9a5f0", "#fbf6ee")[k]
        geo.cyl(f"BaitJar{k}", 0.07, 0.18, (SX - 1.0 + k * 0.32, SY + 1.0, DZ + 1.6), mats.flat(f"Jar_{col}", col, rough=0.3), segs=12,
                coll=C)
    props.cc0("boombox", (SX + 0.5, fy - 0.2, DZ + 1.06), rot=(0, 0, 0.2), coll=C)
    props.cc0("plastic_monobloc_chair_01", (SX - 2.1, fy - 1.0, DZ), rot=(0, 0, 0.5), coll=C)
    props.cc0("wooden_crate_01", (SX + 2.1, fy - 0.8, DZ), rot=(0, 0, 0.3), coll=C)
    # dock gear around the main spot and in the wide's foreground
    geo.box("Cooler", (0.7, 0.45, 0.42), (-3.4, 0.9, DZ + 0.21), mats.flat("SwCooler", "#e2424f", rough=0.4), bevel=0.04, coll=C)
    geo.box("CoolerLid", (0.72, 0.47, 0.06), (-3.4, 0.9, DZ + 0.44), mats.flat("SwCoolerLid", "#fbf6ee", rough=0.4), bevel=0.02,
            coll=C)
    geo.tube("RopeCoil", [(-2.2 + 0.24 * math.cos(a) * (1 - a / 40), 2.5 + 0.24 * math.sin(a) * (1 - a / 40), DZ + 0.03 + 0.004 * a)
                          for a in [i * 0.45 for i in range(40)]], 0.025, rope, C)
    for k, (x, y) in enumerate(((-4.4, 2.6), (-4.9, 2.3))):
        geo.box(f"GasCan{k}", (0.32, 0.2, 0.38), (x, y, DZ + 0.19), mats.flat("GasCan", "#e2424f", rough=0.4), bevel=0.03, coll=C)
        geo.cyl(f"GasSpout{k}", 0.02, 0.15, (x + 0.1, y, DZ + 0.38), mats.flat("GasCanCap", "#ffd05a"), rot=(0, 0.6, 0), segs=8, coll=C)
    props.cc0("wooden_crate_01", (-5.6, 1.4, DZ), rot=(0, 0, 0.2), coll=C)
    props.cc0("wooden_crate_01", (-5.5, 1.4, DZ + 0.5), rot=(0, 0, -0.1), coll=C)
    props.cc0("wooden_bucket_01", (1.4, 2.9, DZ), coll=C)
    props.cc0("barrel_03", (-6.3, 2.6, DZ), coll=C)
    props.cc0("plastic_crate_02", (2.3, 0.7, DZ), rot=(0, 0, 0.4), coll=C)
    for k in range(3):
        life_vest(f"VestPile{k}", (1.75 + 0.12 * k, 0.75 + 0.05 * k, DZ + 0.06 + 0.11 * k), 0.4 * k, C, flat=True,
                  color=("#ff7a2a", "#ffd05a", "#ff7a2a")[k])
    geo.box("TackleBox", (0.45, 0.25, 0.22), (-1.4, 2.9, DZ + 0.11), mats.flat("Tackle", "#2fa89a", rough=0.4), bevel=0.03, coll=C)
    geo.box("TackleHandle", (0.25, 0.03, 0.06), (-1.4, 2.9, DZ + 0.25), mats.flat("TackleH", "#1f1d22"), coll=C)
    rod = mats.flat("Rod", "#2a2530", rough=0.3)
    for k in range(3):
        geo.cyl(f"Rod{k}", 0.008, 2.6, (-6.6 + k * 0.1, 3.0, DZ), rod, rot=(0.25, -0.15 + 0.1 * k, 0), segs=6, coll=C)
    for k in range(2):
        geo.box(f"Oar{k}", (0.06, 2.0, 0.03), (4.0 + 0.15 * k, 2.4, DZ + 0.04 + 0.03 * k), mats.painted("Oar", "#c9a27a", var=0.1),
                rot=(0, 0, 0.12 + 0.1 * k), coll=C)
        geo.box(f"OarBlade{k}", (0.2, 0.5, 0.02), (4.05 + 0.15 * k, 3.35, DZ + 0.04 + 0.03 * k), mats.painted("OarB", "#ff8fa3", var=0.05),
                rot=(0, 0, 0.12 + 0.1 * k), coll=C)
    # fish-cleaning table + gear in the wide's foreground (right of the main spot)
    tbl = mats.pbr("CleanTbl", "wood_planks", tint="#b59a7a", tint_amt=0.4, scale=0.7)
    geo.box("FishTable", (0.7, 1.4, 0.06), (2.75, 1.5, DZ + 0.9), tbl, coll=C)
    for sx in (-1, 1):
        for sy in (-1, 1):
            geo.box(f"FishTblLeg{sx}{sy}", (0.06, 0.06, 0.9), (2.75 + sx * 0.3, 1.5 + sy * 0.62, DZ + 0.45), tbl, coll=C)
    geo.box("FishTblShelf", (0.62, 1.3, 0.04), (2.75, 1.5, DZ + 0.3), tbl, coll=C)
    fish = mats.flat("FishBody", "#9fb3b8", rough=0.35, metal=0.3)
    for k in range(3):
        f = geo.sphere(f"Fish{k}", 0.1, loc=(2.7 + 0.05 * k, 1.1 + 0.3 * k, DZ + 0.97), mat=fish, scale=(1.0, 2.6, 0.5), segs=14,
                       rings=8, coll=C)
        f.rotation_euler = (0, 0, 0.3 * k - 0.2)
        geo.cyl(f"FishTail{k}", 0.07, 0.03, (2.7 + 0.05 * k, 1.1 + 0.3 * k - 0.3, DZ + 0.97), fish, rot=(0, math.pi / 2, 0),
                origin="center", segs=3, coll=C)
    geo.cyl("FishBucket", 0.17, 0.32, (2.4, 0.5, DZ), mats.flat("FishBucketM", "#ffffff", rough=0.4), r2=0.2, segs=16, coll=C)
    geo.cyl("FishBucketW", 0.17, 0.02, (2.4, 0.5, DZ + 0.28), mats.flat("FishBucketWater", "#6f8a5a", rough=0.1), segs=16, coll=C)
    geo.tube("RopeCoilB", [(1.0 + 0.22 * math.cos(a) * (1 - a / 40), 0.45 + 0.22 * math.sin(a) * (1 - a / 40), DZ + 0.03 + 0.004 * a)
                           for a in [i * 0.45 for i in range(40)]], 0.025, rope, C)
    geo.box("GasCanF", (0.32, 0.2, 0.38), (3.2, 0.5, DZ + 0.19), mats.flat("GasCan", "#e2424f", rough=0.4), bevel=0.03, coll=C)
    props.cc0("plastic_bottle_gallon", (2.05, 0.3, DZ), coll=C)
    setkit.life_ring("DockRing", (2.0, 3.45, DZ + 0.75), coll=C)
    kit.sign_board("GatorWarn", (-3.4, -0.15, DZ + 0.0), ["NO SWIMMING", "GATORS DON'T", "SHARE"], w=1.4, h=0.8, bg="#fbf6ec",
                   fg="#2a2530", coll=C, posts=True, sizes=[0.14, 0.11, 0.11], post_h=0.9, yaw=0.25)
    lantern_post("Lantern", (-1.15, 0.2, DZ), time, C)
    lantern_post("LanternB", (1.6, 3.25, DZ), time, C)
    # the bank: a pickup, a bench, a bin, bait buckets, an upturned canoe, a canoe rack, a tip box
    kit.car("BankTruck", (-8.5, -4.5, BZ), 0.35, "#c8b6f0", "wagon", C, plate="BAY 316")
    kit.bench("BankBench", (3.6, -1.4, BZ), yaw=0.15, coll=C, color="#7fd3c7")
    props.cc0("metal_trash_can", (5.0, -1.6, BZ), coll=C)
    props.cc0("plastic_crate_01", (-2.6, -1.9, BZ), rot=(0, 0, 0.5), coll=C)
    geo.box("BaitBucket", (0.3, 0.3, 0.35), (-1.9, -1.3, BZ + 0.18), mats.flat("BaitBkt", "#ffd05a", rough=0.5), bevel=0.05, coll=C)
    geo.box("BaitBucket2", (0.3, 0.3, 0.35), (-1.2, -1.0, BZ + 0.18), mats.flat("BaitBkt2", "#7fd3ff", rough=0.5), bevel=0.05, coll=C)
    canoe = geo.sphere("Canoe", 0.5, loc=(5.2, -2.2, BZ + 0.05), mat=mats.painted("Canoe", "#ff9b6a", var=0.05, rough=0.45),
                       scale=(4.0, 0.9, 0.45), segs=24, rings=12, coll=C)
    canoe.rotation_euler = (0, 0, 0.3)
    geo.box("CanoeStripe", (3.6, 0.92, 0.06), (5.2, -2.2, BZ + 0.18), mats.flat("CanoeStr", "#fbf6ee"), rot=(0, 0, 0.3), coll=C)
    # cypress trees around the shack, lily pads, the alligator, egrets over the water
    for k, (x, y, h) in enumerate(((-6.5, 9.0, 9.0), (5.8, 11.5, 10.0), (1.8, 15.5, 11.5), (9.5, 7.0, 8.0), (-10.5, 6.0, 8.5),
                                   (-4.8, 16.5, 12.0), (-12.0, 15.0, 10.5), (12.0, 17.0, 11.0), (-1.0, 22.0, 12.5))):
        cypress(f"Cyp{k}", (x, y, 0.0), h, C, seed=k + 3, moss=22 if y < 16 else 10)
    for k in range(16):                                          # far tree line, low and hazy
        x = -48 + k * 6.4 + rnd.uniform(-1.5, 1.5)
        geo.sphere(f"FarTree{k}", rnd.uniform(4.5, 6.5), loc=(x, rnd.uniform(52, 60), rnd.uniform(-1.5, 0.5)),
                   mat=mats.painted("FarTrees", "#3c5432", var=0.15, scale=0.3, bump=0.2), scale=(1.3, 0.8, 1.0), segs=14, rings=8,
                   coll=C)
    lily_pads("LilyA", 4.6, 10.6, 18, 1.6, C, seed=3)
    lily_pads("LilyB", -4.5, 9.0, 14, 1.4, C, seed=4)
    lily_pads("LilyC", 3.2, 5.4, 6, 0.5, C, seed=5)
    lily_pads("LilyD", -6.5, 4.0, 8, 0.8, C, seed=6)
    lily_pads("LilyE", 6.0, 4.6, 8, 0.8, C, seed=7)
    alligator("Gator", (-1.05, 6.5, 0.0), -math.pi / 2 - 0.25, C)
    for k, (x, y, z) in enumerate(((-4.0, 12.0, 6.5), (4.5, 16.0, 8.0))):
        if time != "night":
            kit.gull(f"Egret{k}", (x, y, z), span=1.0, flap=0.25, yaw=0.7 * k + 0.3, coll=C)
    # string lights from the dock to the shack porch; practicals for golden / night
    pole_m = mats.flat("LightPoleW", "#e9e2d2")
    for nm, (x, y) in (("LightPoleA", (-3.15, 3.3)), ("LightPoleB", (-6.0, 0.1)), ("LightPoleC", (5.5, 0.1))):
        geo.cyl(nm, 0.05, 2.9, (x, y, DZ), pole_m, segs=10, coll=C)
    setkit.string_lights("DockLightsA", (-3.15, 3.3, DZ + 2.9), (SX + 1.95, fy - 0.9, DZ + 2.6), n=14, sag=0.35, time=time, coll=C)
    setkit.string_lights("DockLightsB", (-6.0, 0.1, DZ + 2.9), (5.5, 0.1, DZ + 2.9), n=26, sag=0.45, time=time, coll=C)
    setkit.lamp_glow((-0.85, 0.2, DZ + 1.3), time, "LanternGlow", energy=45, coll=C)
    setkit.lamp_glow((1.9, 3.25, DZ + 1.3), time, "LanternGlowB", energy=60, coll=C)
    bulb = mats.flat(f"PorchBulb{on}", "#fff1d0", emission="#ffd59a" if on else None, estr=6.0 if on else 0.0)
    geo.sphere("PorchBulb", 0.07, loc=(SX, fy - 0.5, DZ + 2.5), mat=bulb, segs=12, rings=8, coll=C)
    setkit.lamp_glow((SX, fy - 0.7, DZ + 2.3), time, "PorchGlow", energy=180, coll=C)
    if night:
        setkit.point_light("ShackInGlow", (SX, SY, DZ + 2.2), energy=220, color=(1.0, 0.82, 0.55), coll=C)
        setkit.point_light("MainFill", (0.6, -0.6, 2.4), energy=25, color=(1.0, 0.85, 0.65), coll=C)
        geo.box("ShackSignTube", (3.5, 0.05, 0.05), (SX, fy - 0.3, DZ + 3.64), mats.flat("SignTube", "#ffffff", emission="#ffe6a0",
                                                                                         estr=3.0), coll=C)
        setkit.point_light("SignGlow", (SX, fy - 0.8, DZ + 3.9), energy=20, color=(1.0, 0.9, 0.6), coll=C)
        setkit.point_light("GatorMoon", (1.5, 6.0, 1.2), energy=25, color=(0.7, 0.85, 1.0), coll=C)
    if night:                                    # practicals stay below daylight: warm pools, no clipped highlights
        for nm, e in (("DockLightsA_glow", 35), ("DockLightsB_glow", 35), ("PorchGlow", 35), ("ShackInGlow", 45),
                      ("LanternGlow", 15), ("LanternGlowB", 18), ("SignGlow", 12), ("MainFill", 15)):
            ob = C.objects.get(nm)
            if ob is not None:
                ob.data.energy = e
        for mn, e in (("Bulb_True", 2.2), ("SignTube", 1.6), ("PorchBulbTrue", 3.0), ("LanternTrue", 3.0)):
            m_ = bpy.data.materials.get(mn)
            if m_ is not None and m_.node_tree:
                for nd in m_.node_tree.nodes:
                    if nd.type == "BSDF_PRINCIPLED":
                        nd.inputs["Emission Strength"].default_value = e
    for ob in C.objects:                         # fills cast no shadows (keeps Eevee's shadow pool in budget at night)
        if ob.type == "LIGHT" and ob.name not in ("LanternGlow", "PorchGlow"):
            ob.data.use_shadow = False
    return {}
