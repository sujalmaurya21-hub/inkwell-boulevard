# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Mr Miro
"""Inside Rocket Rosie's, a 50s-style diner (ours): a black-and-cream checkered floor, red vinyl booths under the
street windows on the left wall, a long counter with chrome stools, a pie case and a cake stand on the counter, a
milkshake machine, a coffee urn and soda taps on the back bar, a menu board with our own words and prices, our own
jukebox (Spinwave) with bubble tubes, neon trim, pendant lamps and fans. Room x in [-4.5, 4.5], y in [0, 8], ceiling 3.0;
the cameras look toward +Y. Made-up words only."""
import math
import random

import bpy

import core
import geo
import kit
import mats
import props
import setkit

W0, W1, D, H = -4.5, 4.5, 8.0, 3.0
CY = 5.7                                    # the counter centre line (customers at y < 5.35)
SUN = {"day": (-0.78, -0.42, 0.48), "golden": (-0.9, -0.3, 0.2)}
MAIN = "counter_front"
SPOTS = {
    "counter_front": dict(loc=(-0.5, 4.45, 0.0), yaw=0.25, kind="stand"),     # in front of the counter, turned to the camera
    "stool_sit": dict(loc=(0.95, 5.0, 0.8), yaw=0.2, kind="sit"),             # spun round on a stool, back to the counter
    "booth_sit": dict(loc=(-3.75, 4.07, 0.47), yaw=0.0, kind="sit"),          # the far bench of the middle booth, facing out
    "waitress": dict(loc=(-0.9, 6.55, 0.0), yaw=0.0, kind="stand"),           # behind the counter
    "jukebox": dict(loc=(-3.0, 6.65, 0.0), yaw=1.08, kind="stand"),           # leaning by the jukebox
    "booth_aisle": dict(loc=(-2.4, 2.2, 0.0), yaw=0.5, kind="stand"),         # at the booths' end, order pad in hand
    "walk_in": dict(loc=(5.6, 1.0, 0.0), yaw=-math.pi / 2, kind="walk_in", to=(-0.5, 4.45, 0.0)),
    "walk_out": dict(loc=(-0.5, 4.45, 0.0), yaw=math.pi / 2, kind="walk_out", to=(5.6, 1.0, 0.0)),
}
CAMS = {
    "wide": ((3.6, 3.0, 1.75), (-3.5, 6.2, -2.0), 28),
    "medium": ((0.3, 1.97, 1.32), (-0.5, 4.45, 0.92), 40),
    "close": ((-0.05, 2.98, 1.27), (-0.5, 4.45, 0.96), 50),
}
FONT = "Bungee-Regular.ttf"


# ------------------------------------------------------------------ small helpers (own module, no shared edits)
def _f(color, rough=0.6, metal=0.0, **kw):
    return mats.flat(f"DN_{color}_{rough}_{metal}", color, rough=rough, metal=metal, **kw)


def _p(color, var=0.06, **kw):
    return mats.painted(f"DNp_{color}_{var}", color, var=var, **kw)


def _glow(color, estr, tag=""):
    return mats.flat(f"DNE_{color}_{estr}{tag}", color, emission=color, estr=estr)


_ROT = {"-y": (math.pi / 2, 0, 0), "+y": (math.pi / 2, 0, math.pi), "+x": (math.pi / 2, 0, math.pi / 2),
        "-x": (math.pi / 2, 0, -math.pi / 2), "up": (0, 0, 0)}


def _txt(C, name, s, size, loc, face="-y", color="#24172a", font=FONT, mat=None, extrude=0.0, align="CENTER"):
    return geo.text(name, s, size=size, loc=loc, rot=_ROT[face], mat=mat or _f(color, 0.5), font=kit.font(font),
                    extrude=extrude, coll=C, align=align)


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


def stool(C, name, loc):
    x, y, z = loc
    chrome = _f("#dfe3e8", 0.15, 1.0)
    geo.cyl(f"{name}_foot", 0.2, 0.04, (x, y, z), chrome, segs=24, coll=C)
    geo.cyl(f"{name}_post", 0.04, 0.68, (x, y, z), chrome, segs=12, coll=C)
    geo.cyl(f"{name}_ring", 0.17, 0.02, (x, y, z + 0.3), chrome, segs=24, coll=C)
    geo.cyl(f"{name}_rim", 0.21, 0.05, (x, y, z + 0.68), chrome, segs=28, coll=C)
    geo.cyl(f"{name}_seat", 0.2, 0.09, (x, y, z + 0.7), _f("#d8323f", 0.35, coat=0.4), segs=28, coll=C)
    geo.cyl(f"{name}_pip", 0.2, 0.012, (x, y, z + 0.745), _f("#fbf3e6", 0.4), segs=28, coll=C)


def condiments(C, name, x, y, z, rnd):
    geo.cyl(f"{name}_ketchup", 0.03, 0.17, (x, y, z), _f("#d8323f", 0.3), r2=0.026, segs=12, coll=C)
    geo.cyl(f"{name}_ketcap", 0.012, 0.03, (x, y, z + 0.17), _f("#d8323f", 0.3), segs=8, coll=C)
    geo.cyl(f"{name}_mustard", 0.03, 0.17, (x + 0.08, y, z), _f("#f2c230", 0.3), r2=0.026, segs=12, coll=C)
    geo.cyl(f"{name}_mustcap", 0.012, 0.03, (x + 0.08, y, z + 0.17), _f("#f2c230", 0.3), segs=8, coll=C)
    glass = _f("#e9f6fb", 0.05, alpha=0.45)
    for k, col in enumerate(("#fbf6ea", "#2b2a30")):
        geo.cyl(f"{name}_shaker{k}", 0.02, 0.07, (x + 0.16 + 0.05 * k, y + 0.02, z), glass, segs=10, coll=C)
        geo.cyl(f"{name}_shkfill{k}", 0.017, 0.04, (x + 0.16 + 0.05 * k, y + 0.02, z), _f(col, 0.6), segs=10, coll=C)
        geo.cyl(f"{name}_shkcap{k}", 0.021, 0.02, (x + 0.16 + 0.05 * k, y + 0.02, z + 0.07), _f("#dfe3e8", 0.15, 1.0), segs=10, coll=C)
    geo.box(f"{name}_napkin", (0.1, 0.12, 0.13), (x - 0.1, y + 0.02, z + 0.065), _f("#dfe3e8", 0.15, 1.0), bevel=0.01, coll=C)
    geo.box(f"{name}_napkinW", (0.08, 0.125, 0.04), (x - 0.1, y + 0.02, z + 0.14), _f("#fbf6ea", 0.8), coll=C)


def plate(C, name, x, y, z, food="burger"):
    geo.cyl(f"{name}", 0.13, 0.015, (x, y, z), _f("#fbf6ea", 0.3), r2=0.15, segs=24, coll=C)
    if food == "burger":
        geo.cyl(f"{name}_bun", 0.07, 0.03, (x, y, z + 0.015), _f("#d99a4e", 0.6), segs=18, coll=C)
        geo.cyl(f"{name}_patty", 0.075, 0.02, (x, y, z + 0.045), _f("#5a3424", 0.7), segs=18, coll=C)
        geo.cyl(f"{name}_cheese", 0.078, 0.006, (x, y, z + 0.065), _f("#f2c230", 0.5), segs=4, coll=C)
        geo.sphere(f"{name}_top", 0.07, loc=(x, y, z + 0.07), mat=_f("#e0a456", 0.6), scale=(1, 1, 0.55), segs=18, rings=8, coll=C)
        for k in range(7):
            geo.box(f"{name}_fry{k}", (0.012, 0.09, 0.012), (x + 0.08, y - 0.04 + 0.013 * k, z + 0.025 + 0.004 * (k % 2)),
                    _f("#f2c230", 0.6), rot=(0, 0, 0.3 * (k % 3)), coll=C)
    elif food == "pie":
        geo.cyl(f"{name}_slice", 0.07, 0.045, (x, y, z + 0.015), _f("#e0a456", 0.6), segs=3, coll=C)
        geo.cyl(f"{name}_fill", 0.062, 0.006, (x, y, z + 0.06), _f("#b81e36", 0.4), segs=3, coll=C)


def shake(C, name, x, y, z, col="#ff8fa3"):
    glass = _f("#e9f6fb", 0.05, alpha=0.4)
    geo.cyl(f"{name}_foot", 0.035, 0.01, (x, y, z), glass, segs=14, coll=C)
    geo.cyl(f"{name}_glass", 0.02, 0.18, (x, y, z + 0.01), glass, r2=0.045, segs=16, coll=C)
    geo.cyl(f"{name}_shake", 0.018, 0.17, (x, y, z + 0.015), _f(col, 0.5), r2=0.042, segs=16, coll=C)
    geo.sphere(f"{name}_cream", 0.045, loc=(x, y, z + 0.2), mat=_f("#fbf6ea", 0.7), scale=(1, 1, 0.7), segs=14, rings=8, coll=C)
    geo.sphere(f"{name}_cherry", 0.014, loc=(x, y, z + 0.245), mat=_f("#b81e36", 0.2), segs=10, rings=6, coll=C)
    geo.cyl(f"{name}_straw", 0.005, 0.22, (x + 0.015, y, z + 0.1), _f("#e2424f", 0.4), rot=(0, 0.25, 0), segs=6, coll=C)


def booth(C, name, x0, x1, yc, vinyl, chrome, top):
    """A booth across the left wall: a table from the wall out to x1, benches on both sides (backs at yc +- 0.95)."""
    L = x1 - x0
    xc = (x0 + x1) / 2
    for s in (-1, 1):
        by = yc + s * 0.62
        geo.box(f"{name}_seat{s}", (L, 0.48, 0.14), (xc, by, 0.4), vinyl, bevel=0.04, coll=C)
        geo.box(f"{name}_base{s}", (L, 0.44, 0.34), (xc, by, 0.17), _p("#c9252f", 0.06), coll=C)
        geo.box(f"{name}_back{s}", (L, 0.16, 0.7), (xc, yc + s * 0.9, 0.82), vinyl, bevel=0.05, coll=C)
        geo.box(f"{name}_backT{s}", (L, 0.2, 0.04), (xc, yc + s * 0.9, 1.19), chrome, coll=C)
        for k in range(4):              # channel tufting on the backs
            geo.box(f"{name}_tuft{s}{k}", (0.02, 0.17, 0.55), (x0 + 0.2 + k * (L - 0.4) / 3, yc + s * 0.9 - s * 0.0, 0.82),
                    _p("#b81e2c", 0.05), coll=C)
        geo.box(f"{name}_trim{s}", (L, 0.46, 0.03), (xc, by, 0.32), chrome, coll=C)
    geo.box(f"{name}_table", (L - 0.05, 0.72, 0.04), (xc, yc, 0.76), top, coll=C)
    geo.box(f"{name}_edge", (L - 0.03, 0.74, 0.03), (xc, yc, 0.74), chrome, coll=C)
    geo.cyl(f"{name}_ped", 0.05, 0.72, (xc + 0.15, yc, 0.0), chrome, segs=12, coll=C)
    geo.cyl(f"{name}_pedfoot", 0.22, 0.03, (xc + 0.15, yc, 0.0), chrome, segs=20, coll=C)


def jukebox(C, name, loc, yaw, night):
    """Our own jukebox: a wooden body, a chrome grille, a selection window with records and an arch of bubble tubes."""
    root = geo.empty(name, loc, C)
    wood = mats.pbr("DN_JukeWood", "wood_planks", tint="#8a3a2a", tint_amt=0.6, scale=0.5)
    chrome = _f("#dfe3e8", 0.15, 1.0)
    es = 4.0 if night else 1.6
    ps = [geo.box(f"{name}_body", (0.95, 0.62, 1.0), (0, 0, 0.5), wood, bevel=0.04, coll=C),
          geo.cyl(f"{name}_arch", 0.475, 0.62, (0, 0.31, 1.0), wood, rot=(math.pi / 2, 0, 0), segs=32, coll=C),
          geo.cyl(f"{name}_archF", 0.4, 0.64, (0, 0.32, 1.0), _f("#fbf0dc", 0.3), rot=(math.pi / 2, 0, 0), segs=32, coll=C),
          geo.box(f"{name}_window", (0.62, 0.05, 0.34), (0, -0.32, 1.12), _f("#2b3a4a", 0.05, spec=0.9), coll=C),
          geo.box(f"{name}_grille", (0.66, 0.05, 0.4), (0, -0.32, 0.4), _f("#c9a24a", 0.3, 0.8), coll=C),
          geo.box(f"{name}_panel", (0.66, 0.05, 0.12), (0, -0.32, 0.78), _f("#fbf0dc", 0.4), coll=C),
          geo.box(f"{name}_plinth", (1.0, 0.66, 0.08), (0, 0, 0.04), chrome, coll=C)]
    for k in range(5):                      # grille bars
        ps.append(geo.box(f"{name}_gbar{k}", (0.02, 0.06, 0.4), (-0.24 + k * 0.12, -0.33, 0.4), chrome, coll=C))
    for k in range(3):
        ps.append(geo.box(f"{name}_ghbar{k}", (0.66, 0.06, 0.02), (0, -0.33, 0.26 + k * 0.14), chrome, coll=C))
    for k in range(5):                      # records stacked inside the window
        ps.append(geo.cyl(f"{name}_rec{k}", 0.11, 0.006, (-0.2 + k * 0.1, -0.3, 1.12), _f("#1d1418", 0.25),
                          rot=(math.pi / 2, 0, 0), origin="center", segs=20, coll=C))
        ps.append(geo.cyl(f"{name}_lab{k}", 0.035, 0.008, (-0.2 + k * 0.1, -0.3, 1.12), _f(("#e2424f", "#ffd05a", "#5ec8c0")[k % 3], 0.4),
                          rot=(math.pi / 2, 0, 0), origin="center", segs=12, coll=C))
    for k in range(10):                     # selection buttons
        ps.append(geo.box(f"{name}_btn{k}", (0.045, 0.03, 0.035), (-0.26 + k * 0.058, -0.345, 0.78), _f("#fbf6ea", 0.3), coll=C))
    for k, (r, col) in enumerate(((0.45, "#ff8a3d"), (0.42, "#ff6fa8"), (0.39, "#6ff3ff"))):
        pts = [(r * math.cos(a), -0.33 - 0.01 * k, 1.0 + r * math.sin(a)) for a in [math.pi * i / 12 for i in range(13)]]
        pts = [(pts[0][0], pts[0][1], 0.15)] + pts + [(pts[-1][0], pts[-1][1], 0.15)]
        ps.append(geo.tube(f"{name}_bub{k}", pts, 0.022, _glow(col, es, "bub"), C))
    ps.append(geo.text(f"{name}_t", "SPINWAVE", size=0.08, loc=(0, -0.35, 0.94), rot=(math.pi / 2, 0, 0),
                       mat=_f("#c9252f", 0.4), font=kit.font(FONT), coll=C))
    for p in ps:
        p.parent = root
    root.rotation_euler = (0, 0, yaw)
    return root


def build(sc, time="day"):
    C = geo.collection("Set")
    rnd = random.Random(31)
    night = time == "night"
    golden = time == "golden"
    chrome = _f("#dfe3e8", 0.15, 1.0)
    vinyl = mats.painted("DN_Vinyl", "#d8323f", var=0.08, rough=0.35, bump=0.05)
    formica = mats.painted("DN_Formica", "#bfe8de", var=0.05, rough=0.3, bump=0.02)
    # ---------------------------------------------------------------- the checkered floor
    geo.box("Floor", (W1 - W0 + 0.4, D + 0.4, 0.1), (0, D / 2, -0.05), _p("#c9c0b2" if night else "#f3ece0", 0.06, rough=0.35), coll=C)
    blk = mats.painted("DN_TileBlk", "#26232b", var=0.08, rough=0.3)
    T = 0.3
    for i in range(int((W1 - W0) / T)):
        for j in range(int(D / T) + 1):
            if (i + j) % 2 == 0:
                geo.box(f"Tile{i}_{j}", (T, T, 0.004), (W0 + (i + 0.5) * T, (j + 0.5) * T, 0.002), blk, coll=C)
    scuff = mats.flat("DN_Scuff", "#8a7f74", rough=0.95, alpha=0.18)
    for k in range(10):
        geo.box(f"Scuff{k}", (rnd.uniform(0.3, 0.8), rnd.uniform(0.1, 0.3), 0.002), (rnd.uniform(-3, 3), rnd.uniform(0.6, 5.0), 0.0045),
                scuff, rot=(0, 0, rnd.uniform(0, 3)), coll=C)
    # ---------------------------------------------------------------- walls: ribbed steel lower, red band, cream tile upper
    wall = mats.pbr("DN_Tile", "square_tiles_03", tint="#f6ead8", tint_amt=0.6, scale=0.6)
    steel = mats.patterned("DN_Steel", "#c9ced6", pattern="planks", scale=0.05, line="#8f949c", var=0.05, rough=0.35)
    WY0, WY1, WZ0, WZ1 = 0.8, 6.3, 1.2, 2.45      # the strip window over the booths (left wall)
    geo.box("WallBack", (W1 - W0 + 0.4, 0.2, H), (0, D + 0.1, H / 2), wall, coll=C)
    geo.box("WallF", (W1 - W0 + 0.4, 0.2, H), (0, -0.1, H / 2), wall, coll=C)
    for nm, (ya, yb), (za, zb) in (("WRa", (-0.2, 0.5), (0, H)), ("WRb", (1.5, D + 0.2), (0, H)), ("WRtop", (0.5, 1.5), (2.3, H))):
        geo.box(nm, (0.2, yb - ya, zb - za), (W1 + 0.1, (ya + yb) / 2, (za + zb) / 2), wall, coll=C)
    for nm, (ya, yb), (za, zb) in (("WLa", (-0.2, WY0), (0, H)), ("WLb", (WY1, D + 0.2), (0, H)), ("WLlow", (WY0, WY1), (0, WZ0)),
                                   ("WLtop", (WY0, WY1), (WZ1, H))):
        geo.box(nm, (0.2, yb - ya, zb - za), (W0 - 0.1, (ya + yb) / 2, (za + zb) / 2), wall, coll=C)
    for nm, sz, loc in (("SteelB", (W1 - W0, 0.03, 1.0), (0, D - 0.015, 0.5)), ("SteelR", (0.03, D - 1.5, 1.0), (W1 - 0.015, 4.75, 0.5)),
                        ("SteelL", (0.03, D, 1.15), (W0 + 0.015, D / 2, 0.575))):
        geo.box(nm, sz, loc, steel, coll=C)
    red = _p("#d8323f", 0.05)
    for nm, sz, loc in (("BandB", (W1 - W0, 0.05, 0.14), (0, D - 0.03, 1.07)), ("BandR", (0.05, D - 1.5, 0.14), (W1 - 0.03, 4.75, 1.07)),
                        ("BandL", (0.05, D, 0.1), (W0 + 0.03, D / 2, 1.18))):
        geo.box(nm, sz, loc, red, coll=C)
    neon_on = 3.5 if night else (1.5 if golden else 0.9)
    for nm, sz, loc, col in (("NeonB", (W1 - W0 - 0.2, 0.03, 0.03), (0, D - 0.06, H - 0.12), "#ff6fa8"),
                             ("NeonR", (0.03, D - 0.2, 0.03), (W1 - 0.06, D / 2, H - 0.12), "#6ff3ff"),
                             ("NeonL", (0.03, D - 0.2, 0.03), (W0 + 0.06, D / 2, H - 0.12), "#6ff3ff")):
        geo.box(nm, sz, loc, _glow(col, neon_on, "neon"), coll=C)
    # ---------------------------------------------------------------- ceiling: cream panels, chrome trim, pendants, fans
    geo.box("Ceiling", (W1 - W0 + 0.4, D + 0.4, 0.1), (0, D / 2, H + 0.05), _p("#fbf3e6", 0.03), coll=C)
    geo.box("CeilPanel", (W1 - W0 - 0.6, D - 0.6, 0.02), (0, D / 2, H - 0.01),
            mats.patterned("DN_CeilPat", "#cdeee4", pattern="tiles", scale=0.6, line="#9fd2c4", var=0.05, rough=0.7, mortar=0.03), coll=C)
    for k, x in enumerate((-2.1, 2.1)):          # pink stripes with chrome edges along the room
        geo.box(f"CeilStripe{k}", (0.4, D - 0.7, 0.02), (x, D / 2 - 0.3, H - 0.025), _p("#ff9fb0", 0.04), coll=C)
        for s_ in (-1, 1):
            geo.box(f"CeilStripeE{k}{s_}", (0.03, D - 0.7, 0.025), (x + s_ * 0.21, D / 2 - 0.3, H - 0.03), chrome, coll=C)
    geo.box("CeilSoffit", (W1 - W0, 0.6, 0.35), (0, D - 0.3, H - 0.17), red, coll=C)
    geo.box("CeilSoffitTrim", (W1 - W0, 0.62, 0.04), (0, D - 0.3, H - 0.36), chrome, coll=C)
    import ambient
    for k, (x, y) in enumerate(((-2.8, 2.4), (1.6, 2.2))):
        fan = props.cc0("ceiling_fan", (x, y, H - 0.02), coll=C)
        if fan is not None:
            ambient.spin(fan, "Z", speed=0.24 + 0.04 * k)
    pend_on = _glow("#fff0d6", 5.0 if night else 2.5, "pend")
    for k, x in enumerate((-2.6, -1.3, 0.0, 1.3)):
        geo.cyl(f"PendCord{k}", 0.006, 0.6, (x, CY, H - 0.6), _f("#1d1418", 0.5), segs=6, coll=C)
        geo.sphere(f"PendDome{k}", 0.2, loc=(x, CY, H - 0.82), mat=_f("#d8323f", 0.25, coat=0.5), scale=(1, 1, 0.6), segs=24, rings=12,
                   coll=C)
        geo.cyl(f"PendRim{k}", 0.2, 0.025, (x, CY, H - 0.84), chrome, segs=24, coll=C)
        geo.cyl(f"PendBulb{k}", 0.17, 0.01, (x, CY, H - 0.845), pend_on, segs=24, coll=C)
        if night:
            _spot(C, f"PendL{k}", (x, CY, H - 0.9), (x, CY, 0.0), 70, (1.0, 0.8, 0.55), size=1.2, blend=0.5, soft=0.08)
    for k, y in enumerate((1.5, 3.45, 5.4)):         # flush globes over the booths
        geo.sphere(f"Globe{k}", 0.17, loc=(-3.8, y + 0.45, H - 0.08), mat=_glow("#fff0d6", 3.0 if night else 1.2, "globe"),
                   scale=(1, 1, 0.5), segs=20, rings=10, coll=C)
        geo.cyl(f"GlobeRim{k}", 0.18, 0.03, (-3.8, y + 0.45, H - 0.04), chrome, segs=20, coll=C)
        if night:
            _pl(C, f"GlobeL{k}", (-3.8, y + 0.45, H - 0.35), energy=22, color=(1.0, 0.85, 0.65), radius=0.2)
    # ---------------------------------------------------------------- outside: the sunny street through the strip window
    geo.box("OutWalk", (4.0, 30, 0.1), (W0 - 2.2, 3.5, -0.05), mats.pbr("DN_Walk", "concrete_pavement", tint="#e9d6c4", tint_amt=0.4,
                                                                         scale=2.0), coll=C)
    geo.box("OutRoad", (9.0, 30, 0.1), (W0 - 8.7, 3.5, -0.08), mats.pbr("DN_Asph", "asphalt_02", tint="#7a7a80", tint_amt=0.3, scale=3),
            coll=C)
    for k in range(6):
        geo.box(f"OutLane{k}", (0.15, 1.6, 0.01), (W0 - 8.7, -6 + k * 3.5, -0.025), _f("#f3e3a0", 0.6), coll=C)
    AX = W0 - 13.5
    geo.box("Across", (1.0, 30, 9.0), (AX, 3.5, 4.5), mats.pbr("DN_Across", "white_stucco_02", tint="#f6e2b8", tint_amt=0.85, scale=3.0),
            coll=C)
    for r in range(3):
        for k in range(9):
            geo.box(f"AcrWin{r}_{k}", (0.1, 1.1, 1.2), (AX + 0.55, -6 + k * 2.6, 1.8 + r * 2.8),
                    _glow("#ffcf8a", 2.0, "acr") if night and (r * 2 + k) % 3 == 0 else _f("#2b4b66", 0.08, spec=0.8), coll=C)
    kit.sign_board("AcrSign", (AX + 0.6, 3.0, 3.6), ["LAUNDROMAT"], w=3.0, h=0.5, bg="#5ec8c0", fg="#fbf6ec", coll=C, posts=False,
                   sizes=[0.28], yaw=math.pi / 2)
    for k, y in enumerate((0.0, 6.5)):
        kit.palm(f"OutPalm{k}", (W0 - 3.3, y, 0.0), h=6.8 + k * 0.6, lean=(-0.3, 0.2), seed=41 + k, coll=C)
    kit.car("OutCar", (W0 - 6.4, 3.4, 0.0), math.pi / 2, "#7fd3c7", "convertible", C)
    kit.car("OutCar2", (W0 - 10.6, 8.0, 0.0), -math.pi / 2, "#ffd05a", "sedan", C)
    if not night:
        _area(C, "StreetBounce", (W0 - 5.0, 3.5, 3.5), (6.0, 12.0), 2500 if time == "day" else 1500,
              (1.0, 0.95, 0.85) if time == "day" else (1.0, 0.75, 0.55), rot=(0, math.pi / 2, 0))
    else:
        kit.lamp_post("OutLamp", (W0 - 3.6, 3.5, 0.0), h=4.6, coll=C, arm=0.8, yaw=0.0)
        _pl(C, "OutLampL", (W0 - 3.0, 3.5, 4.4), energy=400, color=(1.0, 0.75, 0.45), radius=0.3)
    glass = mats.flat("DN_WinGlass", "#d8eef2", rough=0.03, spec=0.8, alpha=0.15)
    g = geo.box("WinGlass", (0.02, WY1 - WY0, WZ1 - WZ0), (W0 - 0.1, (WY0 + WY1) / 2, (WZ0 + WZ1) / 2), glass, coll=C)
    g.visible_shadow = False
    for k, y in enumerate((WY0, 2.6, 4.45, WY1)):
        geo.box(f"WinMull{k}", (0.22, 0.08, WZ1 - WZ0), (W0 - 0.1, y, (WZ0 + WZ1) / 2), chrome, coll=C)
    for nm, z in (("WinSill", WZ0), ("WinHead", WZ1)):
        geo.box(nm, (0.24, WY1 - WY0, 0.06), (W0 - 0.08, (WY0 + WY1) / 2, z), chrome, coll=C)
    for k, (a, b) in enumerate(((WY0, 2.6), (2.6, 4.45), (4.45, WY1))):    # venetian blinds, part-lowered
        nb = (4, 7, 3)[k]
        for s in range(nb):
            geo.box(f"Blind{k}_{s}", (0.04, b - a - 0.1, 0.012), (W0 + 0.05, (a + b) / 2, WZ1 - 0.06 - s * 0.055), _f("#fbf3e6", 0.5),
                    rot=(0.6, 0, 0), coll=C)
    kit.sign_board("WinNeon", (W0 + 0.12, 3.52, 2.1), ["OPEN"], w=0.7, h=0.26, bg="#1d1418", fg="#ff6fa8", coll=C, posts=False,
                   sizes=[0.16], yaw=math.pi / 2)
    # the door on the right wall (front), glass with a chrome push bar
    gd = geo.box("DoorGlass", (0.03, 1.0, 2.25), (W1 + 0.1, 1.0, 1.13), glass, coll=C)
    gd.visible_shadow = False
    for nm, sz, loc in (("DoorFrA", (0.2, 0.06, 2.3), (W1 + 0.1, 0.5, 1.15)), ("DoorFrB", (0.2, 0.06, 2.3), (W1 + 0.1, 1.5, 1.15)),
                        ("DoorFrT", (0.2, 1.06, 0.06), (W1 + 0.1, 1.0, 2.28)), ("DoorBar", (0.05, 0.7, 0.05), (W1 - 0.02, 1.0, 1.05))):
        geo.box(nm, sz, loc, chrome, coll=C)
    # ---------------------------------------------------------------- the booths (left wall)
    for k, yc in enumerate((1.6, 3.45, 5.3)):
        booth(C, f"Booth{k}", W0 + 0.05, W0 + 1.3, yc, vinyl, chrome, formica)
        condiments(C, f"BCond{k}", W0 + 0.25, yc + 0.05, 0.78, rnd)
        if k != 1:
            plate(C, f"BPlate{k}a", W0 + 0.85, yc - 0.18, 0.78, "burger")
            shake(C, f"BShake{k}", W0 + 0.6, yc - 0.22, 0.78, ("#ff8fa3", "#fbf3e6", "#c98a5a")[k])
        plate(C, f"BPlate{k}b", W0 + 0.9, yc + 0.2, 0.78, "pie" if k == 1 else "burger")
        geo.box(f"BMenu{k}", (0.22, 0.32, 0.01), (W0 + 0.45, yc + 0.22, 0.785), _f("#d8323f", 0.5), rot=(0, 0, 0.2), coll=C)
        geo.cyl(f"BCup{k}", 0.04, 0.08, (W0 + 1.05, yc - 0.05, 0.78), _f("#fbf6ea", 0.3), segs=14, coll=C)
        geo.cyl(f"BCoffee{k}", 0.035, 0.002, (W0 + 1.05, yc - 0.05, 0.855), _f("#3a2418", 0.2), segs=14, coll=C)
    # ---------------------------------------------------------------- the counter with stools
    X0, X1 = -3.0, 2.2
    L = X1 - X0
    xc = (X0 + X1) / 2
    geo.box("CounterBody", (L, 0.55, 0.98), (xc, CY + 0.05, 0.49), _p("#fbf3e6", 0.04), coll=C)
    geo.box("CounterKick", (L + 0.02, 0.5, 0.12), (xc, CY + 0.08, 0.06), chrome, coll=C)
    for k in range(int(L / 0.12)):             # red vertical ribs on the front
        geo.box(f"CounterRib{k}", (0.05, 0.03, 0.7), (X0 + 0.06 + k * 0.12, CY - 0.24, 0.52), red, coll=C)
    for z in (0.15, 0.9):
        geo.box(f"CounterBand{z}", (L + 0.02, 0.04, 0.04), (xc, CY - 0.245, z), chrome, coll=C)
    geo.box("CounterTop", (L + 0.1, 0.78, 0.05), (xc, CY, 1.0), formica, coll=C)
    geo.box("CounterEdge", (L + 0.12, 0.8, 0.035), (xc, CY, 0.985), chrome, coll=C)
    for k in range(7):
        stool(C, f"Stool{k}", (X0 + 0.35 + k * 0.75, CY - 0.72, 0.0))
    top = 1.025
    # pie case (three tiers under a glass drum) and a cake stand with a dome
    PX = 0.8
    geo.cyl("PieBase", 0.24, 0.04, (PX, CY + 0.05, top), chrome, segs=28, coll=C)
    geo.cyl("PieGlass", 0.23, 0.62, (PX, CY + 0.05, top + 0.04), _f("#e9f6fb", 0.04, alpha=0.18), segs=28, coll=C)
    geo.cyl("PieTop", 0.24, 0.04, (PX, CY + 0.05, top + 0.66), chrome, segs=28, coll=C)
    geo.sphere("PieKnob", 0.03, loc=(PX, CY + 0.05, top + 0.72), mat=chrome, segs=12, rings=6, coll=C)
    geo.cyl("PiePost", 0.01, 0.62, (PX, CY + 0.05, top + 0.04), chrome, segs=8, coll=C)
    for t, (z, col) in enumerate(((0.06, "#b81e36"), (0.27, "#f2d04a"), (0.48, "#5a3424"))):
        geo.cyl(f"PieShelf{t}", 0.21, 0.01, (PX, CY + 0.05, top + z), _f("#e9f6fb", 0.05, alpha=0.4), segs=24, coll=C)
        geo.cyl(f"Pie{t}", 0.15, 0.05, (PX, CY + 0.05, top + z + 0.01), _f("#e0a456", 0.6), r2=0.16, segs=24, coll=C)
        geo.cyl(f"PieFill{t}", 0.14, 0.006, (PX, CY + 0.05, top + z + 0.06), _f(col, 0.4), segs=24, coll=C)
        for k in range(6):                     # lattice / cut lines
            a = k * math.pi / 3
            geo.box(f"PieCut{t}{k}", (0.14, 0.008, 0.008), (PX + 0.07 * math.cos(a), CY + 0.05 + 0.07 * math.sin(a), top + z + 0.065),
                    _f("#d99a4e", 0.6), rot=(0, 0, a), coll=C)
    kit.sign_board("PieSign", (PX, CY - 0.26, top), ["PIE 99c"], w=0.32, h=0.12, bg="#fbf6ea", fg="#d8323f", coll=C, posts=False,
                   sizes=[0.06])
    CKX = -1.85
    geo.cyl("CakeStandFoot", 0.08, 0.12, (CKX, CY + 0.1, top), _f("#e9f6fb", 0.05, alpha=0.5), segs=16, coll=C)
    geo.cyl("CakeStandTop", 0.19, 0.015, (CKX, CY + 0.1, top + 0.12), _f("#e9f6fb", 0.05, alpha=0.5), segs=24, coll=C)
    geo.cyl("Cake", 0.14, 0.12, (CKX, CY + 0.1, top + 0.135), _f("#ff9fb0", 0.6), segs=24, coll=C)
    geo.cyl("CakeTop", 0.145, 0.02, (CKX, CY + 0.1, top + 0.255), _f("#fbf6ea", 0.6), segs=24, coll=C)
    for k in range(6):
        a = k * math.pi / 3
        geo.sphere(f"CakeCherry{k}", 0.015, loc=(CKX + 0.1 * math.cos(a), CY + 0.1 + 0.1 * math.sin(a), top + 0.285),
                   mat=_f("#b81e36", 0.2), segs=8, rings=6, coll=C)
    geo.sphere("CakeDome", 0.2, loc=(CKX, CY + 0.1, top + 0.135), mat=_f("#e9f6fb", 0.03, alpha=0.18), scale=(1, 1, 1.15), segs=24,
               rings=12, coll=C)
    # counter clutter: condiments, napkins, a shake, a coffee, a plate, a sugar pourer, a register at the end
    for k, x in enumerate((-2.6, -0.3, 1.6)):
        condiments(C, f"CCond{k}", x, CY - 0.12, top, rnd)
    shake(C, "CShake", 0.15, CY - 0.2, top, "#ff8fa3")
    shake(C, "CShake2", -1.1, CY - 0.15, top, "#c98a5a")
    plate(C, "CPlate", -0.85, CY - 0.18, top, "pie")
    geo.cyl("CCup", 0.045, 0.08, (1.2, CY - 0.18, top), _f("#fbf6ea", 0.3), segs=14, coll=C)
    geo.cyl("CSaucer", 0.07, 0.01, (1.2, CY - 0.18, top), _f("#fbf6ea", 0.3), segs=18, coll=C)
    geo.box("Register", (0.4, 0.38, 0.24), (1.95, CY + 0.05, top + 0.12), _p("#5ec8c0", 0.04), bevel=0.03, coll=C)
    geo.box("RegKeys", (0.32, 0.16, 0.03), (1.95, CY - 0.07, top + 0.24), _f("#fbf6ea", 0.4), rot=(-0.4, 0, 0), coll=C)
    geo.box("RegTop", (0.24, 0.05, 0.12), (1.95, CY + 0.15, top + 0.3), _f("#fbf6ea", 0.4), coll=C)
    _txt(C, "RegSale", "$ 1.25", 0.04, (1.95, CY + 0.12, top + 0.3), color="#d8323f", font="Montserrat-Black.ttf")
    # ---------------------------------------------------------------- the back bar: milkshake machine, coffee urn, taps
    BYb = D - 0.35
    geo.box("BackBar", (6.0, 0.6, 0.95), (-0.1, BYb, 0.475), steel, coll=C)
    geo.box("BackBarTop", (6.1, 0.65, 0.04), (-0.1, BYb, 0.96), _f("#c9ced6", 0.25, 0.7), coll=C)
    btop = 0.98
    MX = -0.7                                   # the milkshake machine (behind the main spot)
    geo.box("ShakeMach", (0.55, 0.3, 0.5), (MX, BYb + 0.1, btop + 0.45), _p("#7fd3c7", 0.04), bevel=0.04, coll=C)
    geo.box("ShakeMachBase", (0.6, 0.35, 0.06), (MX, BYb - 0.02, btop + 0.03), chrome, coll=C)
    geo.cyl("ShakeMachPost", 0.04, 0.4, (MX, BYb + 0.15, btop), chrome, segs=12, coll=C)
    for k in range(3):
        sx = MX - 0.18 + k * 0.18
        geo.cyl(f"Spindle{k}", 0.008, 0.18, (sx, BYb - 0.05, btop + 0.24), chrome, segs=6, coll=C)
        geo.cyl(f"ShakeCup{k}", 0.05, 0.18, (sx, BYb - 0.05, btop + 0.06), chrome, r2=0.06, segs=16, coll=C)
    kit.sign_board("ShakeSign", (MX, BYb - 0.06, btop + 0.62), ["THICK SHAKES"], w=0.55, h=0.12, bg="#fbf6ea", fg="#d8323f", coll=C,
                   posts=False, sizes=[0.06])
    UX = -2.1                                   # the coffee urn
    geo.cyl("Urn", 0.18, 0.55, (UX, BYb, btop), chrome, segs=24, coll=C)
    geo.sphere("UrnTop", 0.18, loc=(UX, BYb, btop + 0.55), mat=chrome, scale=(1, 1, 0.5), segs=24, rings=10, coll=C)
    geo.cyl("UrnGauge", 0.012, 0.35, (UX + 0.13, BYb - 0.12, btop + 0.12), _f("#e9f6fb", 0.05, alpha=0.5), segs=8, coll=C)
    geo.cyl("UrnTap", 0.02, 0.08, (UX, BYb - 0.2, btop + 0.12), _f("#1d1418", 0.4), rot=(math.pi / 2, 0, 0), segs=8, coll=C)
    for k in range(2):
        geo.cyl(f"Pot{k}", 0.07, 0.16, (UX - 0.45 - 0.2 * k, BYb, btop), _f("#e9f6fb", 0.05, alpha=0.45), segs=16, coll=C)
        geo.cyl(f"PotCoffee{k}", 0.065, 0.09, (UX - 0.45 - 0.2 * k, BYb, btop), _f("#3a2418", 0.3), segs=16, coll=C)
        geo.cyl(f"PotLid{k}", 0.05, 0.03, (UX - 0.45 - 0.2 * k, BYb, btop + 0.16), _f(("#e2424f", "#f2a93b")[k], 0.4), segs=16, coll=C)
    TX = 0.6                                    # soda taps
    geo.box("TapTower", (0.6, 0.18, 0.4), (TX, BYb + 0.1, btop + 0.2), chrome, coll=C)
    for k in range(4):
        geo.cyl(f"Tap{k}", 0.015, 0.1, (TX - 0.22 + k * 0.15, BYb - 0.02, btop + 0.32), chrome, rot=(math.pi / 2, 0, 0), segs=8, coll=C)
        geo.box(f"TapHandle{k}", (0.05, 0.03, 0.14), (TX - 0.22 + k * 0.15, BYb - 0.05, btop + 0.45),
                _f(("#d8323f", "#ffd05a", "#5ec8c0", "#ff8fa3")[k], 0.4), coll=C)
    for k in range(8):                          # stacked cups and glasses
        geo.cyl(f"Glass{k}", 0.035, 0.12, (1.4 + (k % 4) * 0.09, BYb - 0.05 + (k // 4) * 0.12, btop), _f("#e9f6fb", 0.05, alpha=0.4),
                r2=0.04, segs=12, coll=C)
    for k in range(5):
        geo.cyl(f"CupStack{k}", 0.045, 0.06, (2.05, BYb, btop + k * 0.045), _f("#fbf6ea", 0.3), r2=0.05, segs=14, coll=C)
    props.cc0("plastic_bottle_gallon", (-2.95, BYb, btop), coll=C, scale=0.8)
    shelf = _f("#c9ced6", 0.25, 0.7)
    geo.box("GlassShelf", (2.6, 0.25, 0.03), (-0.8, D - 0.13, 1.55), shelf, coll=C)
    for k in range(14):
        geo.cyl(f"SGlass{k}", 0.035, 0.12 + 0.03 * (k % 2), (-2.0 + k * 0.18, D - 0.13, 1.565), _f("#e9f6fb", 0.05, alpha=0.4), r2=0.04,
                segs=12, coll=C)
    # ---------------------------------------------------------------- the menu board and our name
    MBX, MBZ, MBW, MBH = -0.8, 2.15, 3.6, 0.95
    geo.box("MenuBoard", (MBW, 0.06, MBH), (MBX, D - 0.05, MBZ), _f("#1d1418", 0.7), coll=C)
    geo.box("MenuFrame", (MBW + 0.08, 0.05, MBH + 0.08), (MBX, D - 0.03, MBZ), chrome, coll=C)
    items = (("BURGER", "1.95"), ("CHEESEBURGER", "2.25"), ("HOT DOG", "1.25"), ("FRIES", ".89"),
             ("THICK SHAKE", "1.25"), ("CHERRY PIE", ".99"), ("COFFEE", ".50"), ("ROOT FLOAT", ".95"))
    chalk = _f("#fbf3e6", 0.6)
    pink = _f("#ff8fa3", 0.6)
    for k, (item, price) in enumerate(items):
        col, row = k // 4, k % 4
        x0 = MBX - MBW / 2 + 0.15 + col * MBW / 2
        z = MBZ + MBH / 2 - 0.17 - row * 0.2
        _txt(C, f"Menu{k}", item, 0.1, (x0, D - 0.09, z), mat=chalk, align="LEFT", font="Montserrat-Black.ttf")
        _txt(C, f"MenuP{k}", price, 0.1, (x0 + MBW / 2 - 0.35, D - 0.09, z), mat=pink, align="RIGHT", font="Montserrat-Black.ttf")
    name_m = _glow("#ff6fa8", 2.2 if night else 1.4, "name")
    SF = D - 0.6                                # the soffit's front face (it hangs 2.65 .. 3.0 over the back bar)
    geo.box("NameBack", (3.3, 0.03, 0.29), (MBX, SF - 0.015, 2.825), _p("#1f5f58", 0.04), coll=C)
    geo.box("NameBackRim", (3.36, 0.02, 0.33), (MBX, SF - 0.005, 2.825), chrome, coll=C)
    _txt(C, "NameT", "Rocket Rosie's", 0.24, (MBX, SF - 0.04, 2.83), mat=name_m, font="Pacifico-Regular.ttf")
    kit.sign_board("NameDiner", (2.35, SF - 0.01, 2.685), ["DINER"], w=1.0, h=0.28, bg="#fbf3e6", fg="#d8323f", coll=C, posts=False,
                   sizes=[0.19])
    for k, sx in enumerate((-2.95, -2.7, 1.1, 1.35, 3.25, 3.5)):     # star lights along the soffit face
        geo.sphere(f"Star{k}", 0.035, loc=(sx, SF - 0.03, 2.8 + 0.06 * (k % 2)), mat=_glow("#ffe38a", 3.0, "star"), segs=8, rings=6,
                   coll=C)
    geo.cyl("Rocket", 0.07, 0.4, (3.55, D - 0.12, 2.2), _p("#fbf3e6", 0.03), rot=(0, 0.5, 0), segs=16, coll=C)
    geo.cyl("RocketNose", 0.07, 0.15, (3.55 + 0.4 * math.sin(0.5), D - 0.12, 2.2 + 0.4 * math.cos(0.5)), _f("#d8323f", 0.4), r2=0.0,
            rot=(0, 0.5, 0), segs=16, coll=C)
    # ---------------------------------------------------------------- right wall: the jukebox, posters, a gumball machine, clock
    jukebox(C, "Jukebox", (-3.85, 7.35, 0.0), 1.04, night)     # the back-left corner, turned to the room
    if night or golden:
        _pl(C, "JukeGlow", (-3.2, 6.9, 1.0), energy=40 if night else 12, color=(1.0, 0.6, 0.6), radius=0.3)
    for k, (y, words, bg, fg) in enumerate(((4.2, ["TRY OUR", "CHERRY PIE"], "#ffd05a", "#d8323f"),
                                            (2.9, ["COFFEE", "FREE REFILL"], "#5ec8c0", "#fbf6ea"),
                                            (5.4, ["THICK", "SHAKES"], "#ff8fa3", "#1d1418"))):
        kit.sign_board(f"Poster{k}", (W1 - 0.03, y, 1.75), words, w=0.8, h=0.8, bg=bg, fg=fg, coll=C, posts=False, sizes=[0.12, 0.1],
                       yaw=-math.pi / 2)
    geo.cyl("GumBase", 0.12, 0.6, (W1 - 0.4, 2.1, 0.0), _f("#d8323f", 0.4), r2=0.08, segs=16, coll=C)
    geo.sphere("GumGlobe", 0.17, loc=(W1 - 0.4, 2.1, 0.78), mat=_f("#e9f6fb", 0.03, alpha=0.25), segs=20, rings=12, coll=C)
    for k in range(14):
        a, b = rnd.uniform(0, 6.28), rnd.uniform(-0.9, 0.3)
        geo.sphere(f"Gum{k}", 0.03, loc=(W1 - 0.4 + 0.1 * math.cos(a) * math.cos(b), 2.1 + 0.1 * math.sin(a) * math.cos(b), 0.76 + 0.1 * math.sin(b)),
                   mat=_f(("#ff6f91", "#ffd05a", "#5ec8c0", "#fbf6ea")[k % 4], 0.3), segs=8, rings=6, coll=C)
    geo.cyl("GumCap", 0.06, 0.06, (W1 - 0.4, 2.1, 0.93), _f("#d8323f", 0.4), segs=12, coll=C)
    geo.cyl("ClockRim", 0.24, 0.05, (W1 - 0.03, 3.6, 2.55), chrome, rot=(0, math.pi / 2, 0), origin="center", segs=32, coll=C)
    geo.cyl("ClockFace", 0.2, 0.055, (W1 - 0.035, 3.6, 2.55), _glow("#ff6fa8", 0.8 if not night else 2.0, "clock"),
            rot=(0, math.pi / 2, 0), origin="center", segs=32, coll=C)
    geo.cyl("ClockIn", 0.17, 0.06, (W1 - 0.037, 3.6, 2.55), _f("#fbf6ea", 0.4), rot=(0, math.pi / 2, 0), origin="center", segs=32, coll=C)
    geo.box("ClockH", (0.01, 0.02, 0.1), (W1 - 0.075, 3.6, 2.6), _f("#1d1418", 0.4), rot=(0.6, 0, 0), coll=C)
    geo.box("ClockM", (0.01, 0.015, 0.15), (W1 - 0.075, 3.63, 2.5), _f("#1d1418", 0.4), rot=(-2.0, 0, 0), coll=C)
    # a coat stand by the door, a high chair, a "please wait to be seated" stand
    geo.cyl("CoatPole", 0.025, 1.7, (W1 - 0.35, 0.3, 0.0), chrome, segs=8, coll=C)
    geo.cyl("CoatFoot", 0.22, 0.03, (W1 - 0.35, 0.3, 0.0), chrome, segs=16, coll=C)
    geo.box("Coat", (0.35, 0.18, 0.8), (W1 - 0.35, 0.3, 1.15), _f("#3d6fa8", 0.8), bevel=0.06, coll=C)
    geo.cyl("WaitPost", 0.03, 0.95, (3.4, 0.9, 0.0), chrome, segs=8, coll=C)
    geo.cyl("WaitFoot", 0.2, 0.03, (3.4, 0.9, 0.0), chrome, segs=16, coll=C)
    kit.sign_board("WaitSign", (3.4, 0.88, 0.95), ["PLEASE WAIT", "TO BE SEATED"], w=0.5, h=0.32, bg="#fbf6ea", fg="#d8323f", coll=C,
                   posts=False, sizes=[0.055, 0.055])
    # two-top tables with chrome chairs in the aisle (the wide's foreground)
    for t, (tx, ty, food) in enumerate(((1.9, 2.8, "burger"), (-1.15, 1.45, "pie"))):
        geo.cyl(f"TTop{t}", 0.4, 0.04, (tx, ty, 0.74), formica, segs=32, coll=C)
        geo.cyl(f"TEdge{t}", 0.41, 0.03, (tx, ty, 0.72), chrome, segs=32, coll=C)
        geo.cyl(f"TPed{t}", 0.04, 0.72, (tx, ty, 0.0), chrome, segs=10, coll=C)
        geo.cyl(f"TFoot{t}", 0.25, 0.03, (tx, ty, 0.0), chrome, segs=20, coll=C)
        condiments(C, f"TCond{t}", tx - 0.05, ty + 0.18, 0.78, rnd)
        plate(C, f"TPlate{t}", tx + 0.05, ty - 0.12, 0.78, food)
        shake(C, f"TShake{t}", tx - 0.22, ty - 0.1, 0.78, ("#ff8fa3", "#c98a5a")[t])
        for s in (-1, 1):                     # chrome chairs with red vinyl
            cx, cy = tx + s * 0.62, ty
            geo.box(f"ChSeat{t}{s}", (0.42, 0.42, 0.08), (cx, cy, 0.47), vinyl, bevel=0.03, coll=C)
            geo.box(f"ChBack{t}{s}", (0.08, 0.42, 0.32), (cx + s * 0.22, cy, 0.78), vinyl, bevel=0.03, coll=C)
            for sy in (-1, 1):
                geo.tube(f"ChLeg{t}{s}{sy}", [(cx - s * 0.18, cy + sy * 0.18, 0.0), (cx - s * 0.18, cy + sy * 0.18, 0.43),
                                              (cx + s * 0.2, cy + sy * 0.2, 0.43), (cx + s * 0.2, cy + sy * 0.2, 0.95)], 0.012, chrome, C)
    # atomic starbursts hung from the ceiling
    for k, (sx, sy) in enumerate(((0.6, 1.6), (-1.6, 3.4), (-0.6, 2.4))):
        z = H - 0.55
        geo.cyl(f"AtomWire{k}", 0.004, 0.5, (sx, sy, z + 0.05), _f("#1d1418", 0.5), segs=6, coll=C)
        geo.sphere(f"AtomCore{k}", 0.06, loc=(sx, sy, z), mat=_f("#d9b24a", 0.25, 0.9), segs=14, rings=8, coll=C)
        for j in range(10):
            a, b = j * 2.399, math.asin(-1 + 2 * (j + 0.5) / 10)
            d = (math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b))
            geo.tube(f"AtomSpike{k}{j}", [(sx, sy, z), (sx + d[0] * 0.28, sy + d[1] * 0.28, z + d[2] * 0.28)], 0.006,
                     _f("#d9b24a", 0.25, 0.9), C)
            geo.sphere(f"AtomTip{k}{j}", 0.022, loc=(sx + d[0] * 0.3, sy + d[1] * 0.3, z + d[2] * 0.3),
                       mat=_f(("#ff6f91", "#5ec8c0", "#ffd05a")[j % 3], 0.3), segs=8, rings=6, coll=C)
    for k, (gx, gy) in enumerate(((0.6, 3.0), (1.4, 4.2), (-1.4, 2.2))):     # more flush globes over the aisle
        geo.sphere(f"AGlobe{k}", 0.15, loc=(gx, gy, H - 0.06), mat=_glow("#fff0d6", 3.0 if night else 1.2, "globe"),
                   scale=(1, 1, 0.45), segs=20, rings=10, coll=C)
        geo.cyl(f"AGlobeRim{k}", 0.16, 0.03, (gx, gy, H - 0.04), chrome, segs=20, coll=C)
    # a bus cart with dishes by the counter end (the wide's middle ground)
    BX, BY_ = 3.85, 5.6
    for sx in (-1, 1):
        for sy in (-1, 1):
            geo.cyl(f"BusPost{sx}{sy}", 0.015, 0.85, (BX + sx * 0.3, BY_ + sy * 0.2, 0.05), chrome, segs=8, coll=C)
            geo.cyl(f"BusWheel{sx}{sy}", 0.05, 0.03, (BX + sx * 0.3, BY_ + sy * 0.2, 0.05), _f("#1d1418", 0.6), rot=(math.pi / 2, 0, 0),
                    origin="center", segs=10, coll=C)
    for z in (0.25, 0.88):
        geo.box(f"BusShelf{z}", (0.66, 0.46, 0.02), (BX, BY_, z), chrome, coll=C)
    geo.box("BusTub", (0.5, 0.36, 0.14), (BX, BY_, 0.96), _f("#5a5f68", 0.5), coll=C)
    for k in range(4):
        geo.cyl(f"BusPlate{k}", 0.11, 0.012, (BX - 0.08 + 0.05 * k, BY_, 0.27 + 0.014 * k), _f("#fbf6ea", 0.3), segs=18, coll=C)
    for k in range(3):
        geo.cyl(f"BusCup{k}", 0.04, 0.08, (BX - 0.12 + 0.12 * k, BY_ + 0.05, 1.0), _f("#fbf6ea", 0.3), segs=12, coll=C)
    # ---------------------------------------------------------------- lights
    fill = {"day": (520, (1.0, 0.96, 0.9)), "golden": (300, (1.0, 0.84, 0.66)), "night": (8, (1.0, 0.8, 0.6))}[time]
    _area(C, "DinerFill", (0, D / 2, H - 0.12), (8.0, 7.0), fill[0], fill[1])
    _pl(C, "CounterFill", (-0.5, CY - 1.3, 2.2), energy=60 if not night else 8, color=(1.0, 0.92, 0.8), radius=0.6)
    _pl(C, "FrontFill", (0.8, 1.6, 2.4), energy=70 if time == "day" else (40 if golden else 0.0), color=(1.0, 0.93, 0.85), radius=0.6)
    if night:
        _pl(C, "NameGlow", (MBX, D - 1.0, 2.6), energy=30, color=(1.0, 0.45, 0.7), radius=0.4)
        _pl(C, "NeonWash", (0.0, D - 1.0, 2.8), energy=30, color=(0.5, 0.9, 1.0), radius=0.6)
    if golden:
        air = geo.box("DinerAir", (W1 - W0 - 0.2, D - 0.2, H - 0.1), (0, D / 2, H / 2), mats.air_volume("DN_Air", 0.01), coll=C)
        air.hide_viewport = True
        bpy.context.scene.eevee.volumetric_end = 25.0
        sp = _spot(C, "WinSunG", (W0 - 2.6, 2.0, 3.2), (W0 + 2.6, 4.2, 0.0), 30000, (1.0, 0.62, 0.34), size=0.75, blend=0.1, soft=0.02)
        sp.data.volume_factor = 2.5
    elif time == "day":
        _spot(C, "WinSunD", (W0 - 2.4, 2.4, 4.0), (W0 + 1.8, 3.8, 0.0), 14000, (1.0, 0.92, 0.78), size=0.75, blend=0.15, soft=0.03)
    return {}
