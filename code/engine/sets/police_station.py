# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Mr Miro
"""Inside a generic station front room (ours, no insignia, badges, seals or agency words): the raised front desk with a
counter and a bell across the middle (y 5.0 - 5.9), waiting chairs and a water cooler in front of it, four work desks
with old beige computers and paper behind it, a holding cell with a bench and a height chart behind bars on the right, filing cabinets and a notice
board with our own posters on the back wall (y = 12), slatted windows on the left wall (x = -6) with the street
outside. Room x in [-6, 6], y in [0, 12], ceiling 3.3. Made-up words only."""
import math
import random

import bpy

import core
import geo
import kit
import mats
import props
import setkit

SUN = {"day": (-0.75, -0.4, 0.55), "golden": (-0.95, -0.22, 0.2)}
MAIN = "front_desk"
SPOTS = {
    "front_desk": dict(loc=(0.5, 4.45, 0.0), yaw=-0.3, kind="stand"),
    "desk_clerk": dict(loc=(-1.2, 6.45, 0.0), yaw=0.2, kind="stand"),
    "waiting_chair": dict(loc=(-0.98, 1.88, 0.47), yaw=math.pi / 2, kind="sit"),
    "holding_bench": dict(loc=(5.4, 9.6, 0.46), yaw=-math.pi / 2, kind="sit"),
    "work_desk": dict(loc=(1.9, 8.6, 0.5), yaw=0.0, kind="sit"),
    "water_cooler": dict(loc=(3.05, 3.95, 0.0), yaw=2.75, kind="stand"),
    "notice_board": dict(loc=(-0.8, 10.9, 0.0), yaw=math.pi, kind="stand"),
    "walk_in": dict(loc=(3.0, 0.4, 0.0), yaw=-0.6, kind="walk_in", to=(0.5, 4.45, 0.0)),
    "walk_out": dict(loc=(0.5, 4.45, 0.0), yaw=2.55, kind="walk_out", to=(3.0, 0.4, 0.0)),
}
CAMS = {
    "wide": ((0.9, 0.35, 2.3), (1.6, 8.0, -2.3), 22),
    "medium": ((-0.25, 2.35, 1.42), (0.5, 4.45, 0.98), 35),
    "close": ((0.1, 3.05, 1.36), (0.5, 4.45, 1.0), 50),
}

FONT = "Bungee-Regular.ttf"


class _G:
    """Parts parented to one rotated root (local -Y is the prop's front)."""

    def __init__(self, name, loc, yaw, C):
        self.root = geo.empty(name, loc, C)
        self.root.rotation_euler = (0, 0, yaw)
        self.name, self.C, self.n = name, C, 0

    def _p(self, ob):
        ob.parent = self.root
        self.n += 1
        return ob

    def box(self, size, loc, mat, **kw):
        return self._p(geo.box(f"{self.name}_{self.n}", size, loc, mat, coll=self.C, **kw))

    def cyl(self, r, h, loc, mat, **kw):
        return self._p(geo.cyl(f"{self.name}_{self.n}", r, h, loc, mat, coll=self.C, **kw))

    def sphere(self, r, loc, mat, **kw):
        return self._p(geo.sphere(f"{self.name}_{self.n}", r, loc=loc, mat=mat, coll=self.C, **kw))

    def tube(self, pts, r, mat, **kw):
        return self._p(geo.tube(f"{self.name}_{self.n}", pts, r, mat, self.C, **kw))

    def text(self, body, size, loc, mat, rot=(math.pi / 2, 0, 0), **kw):
        return self._p(geo.text(f"{self.name}_{self.n}", body, size=size, loc=loc, rot=rot, mat=mat, font=kit.font(FONT),
                                coll=self.C, **kw))


def _paper(col="#fbf8f0"):
    return mats.flat(f"Paper_{col}", col, rough=0.85)


def _crt(name, loc, yaw, C, time, rnd):
    """An old beige computer: a deep CRT monitor on a flat desktop case, a keyboard and a mouse."""
    g = _G(name, loc, yaw, C)
    beige = mats.painted("CRTBeige", "#e4dcc4", var=0.06, rough=0.55, bump=0.03)
    dark = mats.flat("CRTDark", "#3b3a40", rough=0.5)
    on = {"day": 0.9, "golden": 1.1, "night": 2.2}[time]
    scr = rnd.choice(("#7ff0c0", "#8fd8ff", "#c8f0ff"))
    g.box((0.46, 0.4, 0.12), (0, 0.05, 0.06), beige, bevel=0.01)                 # desktop case
    g.box((0.12, 0.01, 0.02), (0.1, -0.15, 0.07), dark)                           # floppy slot
    g.box((0.4, 0.36, 0.34), (0, 0.1, 0.3), beige, bevel=0.03)                     # monitor shell
    g.box((0.28, 0.2, 0.26), (0, 0.32, 0.28), beige, bevel=0.03)                   # tube back
    g.box((0.31, 0.01, 0.24), (0, -0.085, 0.31), mats.flat(f"CRTScr_{scr}", "#1d2b2a", rough=0.15, emission=scr, estr=on))
    for k in range(3):                                                             # lines of text on the screen
        g.box((0.2 - 0.05 * k, 0.005, 0.012), (-0.03, -0.092, 0.37 - k * 0.04), mats.flat("CRTText", "#e9fff4",
                                                                                     emission="#e9fff4", estr=on * 1.5))
    g.box((0.44, 0.16, 0.03), (0, -0.28, 0.015), beige, bevel=0.008, rot=(0.06, 0, 0))       # keyboard
    for r in range(3):
        g.box((0.4, 0.12 / 3 - 0.01, 0.008), (0, -0.32 + r * 0.04, 0.035), mats.flat("Keys", "#cfc6ae", rough=0.6))
    g.box((0.06, 0.1, 0.025), (0.32, -0.27, 0.012), beige, bevel=0.01)             # mouse
    return g


def _desk(name, loc, yaw, C, time, rnd, chair=True, lamp=True):
    """A steel-and-wood work desk with an old computer, paper stacks, trays, a mug, a phone and a rolling chair."""
    g = _G(name, loc, yaw, C)
    top = mats.pbr("DeskWood", "wood_planks", tint="#b88a62", tint_amt=0.45, scale=0.9)
    steel = mats.painted("DeskSteel", "#9db3ad", var=0.06, rough=0.5, bump=0.03)
    handle = mats.flat("Handle", "#d6dbe0", rough=0.25, metal=1.0)
    g.box((1.5, 0.78, 0.05), (0, 0, 0.73), top, bevel=0.01)
    g.box((0.46, 0.72, 0.7), (0.5, 0, 0.35), steel)                                # drawer pedestal
    for k in range(3):
        g.box((0.42, 0.02, 0.2), (0.5, -0.37, 0.12 + k * 0.22), steel, bevel=0.005)
        g.box((0.14, 0.02, 0.02), (0.5, -0.39, 0.17 + k * 0.22), handle)
    g.box((0.04, 0.72, 0.7), (-0.72, 0, 0.35), steel)
    g.box((1.4, 0.03, 0.45), (0, 0.36, 0.45), steel)                               # modesty panel
    _crt(f"{name}_pc", (-0.15, 0.12, 0.755), 0, C, time, rnd).root.parent = g.root
    # paper stacks, a file tray, a mug, a phone, a pencil cup
    for k in range(rnd.randint(2, 4)):
        h = rnd.uniform(0.03, 0.12)
        g.box((0.22, 0.3, h), (0.48 + rnd.uniform(-0.05, 0.05), -0.05 + k * 0.06, 0.755 + h / 2), _paper(("#fbf8f0", "#f6efd9", "#fff2c8")[k % 3]),
              rot=(0, 0, rnd.uniform(-0.25, 0.25)))
    tray = mats.flat("Tray", "#3a3946", rough=0.5)
    for k in range(2):
        g.box((0.26, 0.34, 0.06), (0.5, 0.2, 0.79 + k * 0.08), tray)
        g.box((0.22, 0.3, 0.02), (0.5, 0.2, 0.82 + k * 0.08), _paper())
    mug = rnd.choice(("#ff6f91", "#5ec8c0", "#ffd05a", "#f6f1e6"))
    g.cyl(0.045, 0.1, (0.25, -0.25, 0.755), mats.flat(f"Mug_{mug}", mug, rough=0.35), segs=14)
    g.cyl(0.04, 0.012, (0.25, -0.25, 0.84), mats.flat("Coffee", "#4a2a1a", rough=0.2), segs=14)
    g.box((0.2, 0.18, 0.07), (-0.6, -0.15, 0.79), mats.flat("PhoneBeige", "#d9cfb4", rough=0.45), bevel=0.02)
    g.box((0.2, 0.06, 0.05), (-0.6, -0.15, 0.85), mats.flat("PhoneBeige", "#d9cfb4", rough=0.45), bevel=0.02)
    g.cyl(0.04, 0.1, (-0.62, 0.15, 0.755), mats.flat("PenCup", "#2f5d55", rough=0.5), segs=12)
    for k in range(3):
        g.cyl(0.006, 0.16, (-0.62 + 0.015 * (k - 1), 0.15, 0.78), mats.flat(("PenR", "PenB", "PenY")[k], ("#e2424f", "#3d6fa8", "#ffd05a")[k]),
              rot=(0.15 * (k - 1), 0.1, 0), segs=6)
    for k in range(2):                                                               # loose sheets
        g.box((0.21, 0.29, 0.002), (-0.35 + k * 0.16, -0.22, 0.757 + k * 0.002), _paper(), rot=(0, 0, rnd.uniform(-0.5, 0.5)))
    if lamp:                                                                         # a bendy desk lamp
        lm = mats.flat("LampGreen", "#2f8f7a", rough=0.35, metal=0.3)
        g.cyl(0.08, 0.02, (-0.55, 0.25, 0.755), lm, segs=16)
        g.tube([(-0.55, 0.25, 0.77), (-0.55, 0.2, 1.05), (-0.45, 0.05, 1.12)], 0.012, lm)
        g.cyl(0.09, 0.12, (-0.43, 0.02, 1.02), lm, r2=0.04, segs=16)
        g.sphere(0.035, (-0.43, 0.02, 1.03), mats.flat(f"DeskBulb{time}", "#fff3d6", emission="#ffd99a",
                                                       estr={"day": 0.5, "golden": 2.0, "night": 8.0}[time]))
    if chair:
        _chair(f"{name}_chair", (0.0, -0.75, 0.0), rnd.uniform(-0.4, 0.4) + math.pi, C).root.parent = g.root
    return g


def _chair(name, loc, yaw, C, color="#3d6f8f"):
    """A rolling office chair: five-star base, gas post, seat and back (front = local -Y)."""
    g = _G(name, loc, yaw, C)
    black = mats.flat("ChairBlack", "#2a2a30", rough=0.5)
    pad = mats.pbr(f"ChairPad_{color}", "rough_linen", tint=color, tint_amt=0.8, scale=0.4)
    for k in range(5):
        a = k * 2 * math.pi / 5
        g.box((0.3, 0.04, 0.03), (0.15 * math.cos(a), 0.15 * math.sin(a), 0.06), black, rot=(0, 0, a))
        g.sphere(0.03, (0.29 * math.cos(a), 0.29 * math.sin(a), 0.03), black)
    g.cyl(0.025, 0.36, (0, 0, 0.07), mats.flat("Chrome", "#c9ced6", rough=0.32, metal=1.0), segs=10)
    g.box((0.48, 0.46, 0.08), (0, 0, 0.47), pad, bevel=0.03)
    g.box((0.44, 0.07, 0.42), (0, 0.24, 0.78), pad, bevel=0.03, rot=(-0.12, 0, 0))
    g.box((0.05, 0.05, 0.3), (0, 0.25, 0.55), black)
    return g


def _filing(name, loc, yaw, C, color="#c9c3a8", open_k=None):
    g = _G(name, loc, yaw, C)
    m = mats.painted(f"FileCab_{color}", color, var=0.05, rough=0.45, bump=0.03)
    h = mats.flat("Handle", "#d6dbe0", rough=0.25, metal=1.0)
    g.box((0.47, 0.62, 1.34), (0, 0, 0.67), m, bevel=0.01)
    for k in range(4):
        z = 0.2 + k * 0.32
        dy = -0.3 if k == open_k else 0.0
        g.box((0.43, 0.03, 0.29), (0, -0.315 + dy, z), m, bevel=0.006)
        g.box((0.16, 0.03, 0.025), (0, -0.335 + dy, z + 0.02), h)
        g.box((0.09, 0.01, 0.05), (0, -0.333 + dy, z + 0.09), _paper())
        if k == open_k:
            g.box((0.43, 0.3, 0.25), (0, -0.16, z + 0.01), m)
            for f in range(7):
                col = ("#f2d48a", "#f6e2b0", "#ff9b6a", "#7fd3ff")[f % 4]
                g.box((0.4, 0.012, 0.26 + 0.02 * (f % 2)), (0, -0.28 + f * 0.035, z + 0.06), mats.flat(f"Folder_{col}", col, rough=0.8))
    return g


def _poster(name, loc, yaw, C, lines, bg, fg="#2a2530", w=0.5, h=0.65, sizes=None, pin="#e2424f", photo=False):
    """A paper poster pinned flat on a wall (front = local -Y)."""
    g = _G(name, loc, yaw, C)
    g.box((w, 0.006, h), (0, 0, 0), _paper(bg))
    ink = mats.flat(f"Ink_{fg}", fg, rough=0.7)
    sizes = sizes or [0.07] * len(lines)
    z = h / 2 - 0.08
    if photo:                                                             # a drawn "suspect" (a goose) in a box
        g.box((w * 0.62, 0.004, h * 0.36), (0, -0.005, h * 0.08), _paper("#e8e2d2"))
        g.sphere(0.06, (0.0, -0.01, h * 0.08 - 0.02), mats.flat("GooseW", "#fbfbf8"), scale=(1.3, 0.3, 0.9))
        g.sphere(0.03, (0.07, -0.012, h * 0.08 + 0.05), mats.flat("GooseW", "#fbfbf8"), scale=(1, 0.3, 1))
        g.box((0.04, 0.004, 0.015), (0.11, -0.014, h * 0.08 + 0.05), mats.flat("GooseBill", "#f2a93b"))
        z = h / 2 - 0.06
    for i, (t, s) in enumerate(zip(lines, sizes)):
        if photo and i == 1:
            z = -h * 0.16
        g.text(t, s, (0, -0.006, z), ink)
        z -= s * 1.35
    for sx in (-1, 1):
        g.sphere(0.012, (sx * (w / 2 - 0.04), -0.008, h / 2 - 0.04), mats.flat(f"Pin_{pin}", pin, rough=0.3))
    return g


def build(sc, time="day"):
    C = geo.collection("Set")
    rnd = random.Random(7)
    night, golden = time == "night", time == "golden"
    W0, W1, D, H = -6.0, 6.0, 12.0, 3.3
    # ---------------------------------------------------------------- shell: floor, walls, ceiling
    floor = mats.pbr("PSFloor", "terrazzo_tiles", tint="#e7dccb", tint_amt=0.55, scale=1.6)
    geo.box("Floor", (12.4, 12.4, 0.1), (0, 6, -0.05), floor, coll=C)
    lino = mats.flat("PSFloorBand", "#7fc9b8", rough=0.55)
    chk = mats.pbr("PSFloorChk", "terrazzo_tiles", tint="#a9dccf", tint_amt=0.6, scale=1.6)
    for i in range(-10, 10):                                              # two-tone checker tiles (0.6 m)
        for j in range(0, 20):
            if (i + j) % 2 == 0:
                geo.box(f"FTile{i}_{j}", (0.59, 0.59, 0.004), (i * 0.6 + 0.3, j * 0.6 + 0.3, 0.002), chk, coll=C)
    for k, (x, y, r) in enumerate(((0.2, 1.6, 0.3), (0.9, 2.5, -0.5), (0.4, 3.0, 1.2))):     # dropped flyers in the aisle
        geo.box(f"Flyer{k}", (0.21, 0.29, 0.003), (x, y, 0.006), mats.flat(("Paper_#fff6ea", "Paper_#ffd05a", "Paper_#7fd3ff")[k],
                ("#fff6ea", "#ffd05a", "#7fd3ff")[k], rough=0.85), rot=(0, 0, r), coll=C)
    for k, y in enumerate((3.4, 3.62)):                                     # a mint band in front of the desk
        geo.box(f"FloorBand{k}", (12.0, 0.12, 0.004), (0, y, 0.002), lino, coll=C)
    scuff = mats.flat("Scuff", "#8f877c", rough=0.95, alpha=0.35)
    for k in range(10):
        geo.box(f"Scuff{k}", (rnd.uniform(0.2, 0.6), rnd.uniform(0.05, 0.2), 0.003), (rnd.uniform(-4, 4), rnd.uniform(1, 9), 0.003),
                scuff, rot=(0, 0, rnd.uniform(0, 3)), coll=C)
    geo.box("DoorMat", (1.6, 1.0, 0.015), (3.0, 0.7, 0.008), mats.pbr("DoorMatC", "rubber_tiles", tint="#c8683f", tint_amt=0.6,
                                                                       scale=0.5), coll=C)
    upper = mats.pbr("PSWallPBR", "plastered_wall_04", tint="#f4e8d2", tint_amt=0.75, scale=2.5)
    lower = mats.painted("PSWainscot", "#8fd0c0", var=0.06, rough=0.55, bump=0.05)
    trim = mats.painted("PSTrim", "#fbf6ec", var=0.03)
    base = mats.flat("PSBase", "#4f6f6a", rough=0.6)

    def wall_x(x, y0, y1, nm, wins=()):
        """A side wall at x with window openings (y0, y1) between z 0.95 and 2.45."""
        edges = [y0] + [v for w in wins for v in w] + [y1]
        for k in range(0, len(edges), 2):
            a, b = edges[k], edges[k + 1]
            geo.box(f"{nm}u{k}", (0.2, b - a, H - 1.1), (x, (a + b) / 2, 1.1 + (H - 1.1) / 2), upper, coll=C)
            geo.box(f"{nm}l{k}", (0.2, b - a, 1.1), (x, (a + b) / 2, 0.55), lower, coll=C)
        for k, (a, b) in enumerate(wins):
            geo.box(f"{nm}wl{k}", (0.2, b - a, 0.95), (x, (a + b) / 2, 0.475), lower, coll=C)
            geo.box(f"{nm}wt{k}", (0.2, b - a, H - 2.45), (x, (a + b) / 2, 2.45 + (H - 2.45) / 2), upper, coll=C)
    wins = ((1.2, 3.2), (4.2, 6.2), (7.2, 9.0))
    wall_x(W0 - 0.1, 0, D, "WallL", wins)
    wall_x(W1 + 0.1, 0, D, "WallR", ((7.4, 9.4),))
    geo.box("WallBackU", (12.4, 0.2, H - 1.1), (0, D + 0.1, 1.1 + (H - 1.1) / 2), upper, coll=C)
    geo.box("WallBackL", (12.4, 0.2, 1.1), (0, D + 0.1, 0.55), lower, coll=C)
    geo.box("WallFrontU", (12.4, 0.2, H - 2.4), (0, -0.1, 2.4 + (H - 2.4) / 2), upper, coll=C)
    for nm, (a, b) in (("WallFrontA", (-6.2, -5.6)), ("WallFrontP", (-2.2, -1.8)), ("WallFrontQ", (1.6, 2.0)),
                       ("WallFrontB", (4.0, 6.2))):
        geo.box(nm, (b - a, 0.2, 2.4), ((a + b) / 2, -0.1, 1.2), lower, coll=C)
    fwin = ((-5.6, -2.2), (-1.8, 1.6))                                     # front windows behind the camera: the sun comes in
    for k, (a, b) in enumerate(fwin):
        geo.box(f"WallFrontLow{k}", (b - a, 0.2, 0.9), ((a + b) / 2, -0.1, 0.45), lower, coll=C)
        for j in range(5):
            geo.box(f"FSlat{k}_{j}", (b - a - 0.06, 0.05, 0.012), ((a + b) / 2, 0.02, 2.35 - j * 0.1),
                    mats.flat("Blind", "#efe6d0", rough=0.6), rot=(0.55, 0, 0), coll=C)
        for xx in (a, (a + b) / 2, b):
            geo.box(f"FWinMul{k}{xx}", (0.06, 0.24, 1.5), (xx, -0.1, 1.65), mats.painted("WinFrame", "#fbf6ec", var=0.03), coll=C)
    for k, (a, b) in enumerate(((2.0, 3.0), (3.0, 4.0))):                    # the glass entry doors behind the camera
        geo.box(f"EntryDoor{k}", (0.96, 0.05, 2.3), ((a + b) / 2, -0.05, 1.15), mats.flat("EntryGlass", "#9fc6d0", rough=0.05,
                                                                                         alpha=0.3), coll=C)
    # chair rail + baseboards on every wall
    for nm, size, loc in (("L", (0.06, D, 0.06), (W0 + 0.03, D / 2, 1.1)), ("R", (0.06, D, 0.06), (W1 - 0.03, D / 2, 1.1)),
                          ("B", (12.0, 0.06, 0.06), (0, D - 0.03, 1.1))):
        geo.box(f"Rail{nm}", size, loc, trim, coll=C)
        geo.box(f"Base{nm}", (max(size[0], 0.04), max(size[1], 0.04), 0.14), (loc[0], loc[1], 0.07), base, coll=C)
    geo.box("Ceiling", (12.4, 12.4, 0.12), (0, 6, H + 0.06), mats.painted(f"PSCeil_{time}", "#f1ede2" if not night else "#9c9aae", var=0.05), coll=C)
    tbar = mats.flat("CeilTBar", "#d9d4ca", rough=0.5, metal=0.2)
    for k in range(21):
        geo.box(f"TBarX{k}", (0.025, 12.0, 0.02), (-6.0 + k * 0.6, 6.0, H - 0.01), tbar, coll=C)
    for k in range(21):
        geo.box(f"TBarY{k}", (12.0, 0.025, 0.02), (0.0, k * 0.6, H - 0.01), tbar, coll=C)
    stain = mats.flat("CeilStain", "#ded2b8", rough=0.9)
    for k, (tx, ty) in enumerate(((-3.3, 2.7), (1.5, 6.3), (4.2, 9.3), (-0.9, 10.5), (2.7, 3.9))):
        geo.box(f"CeilStain{k}", (0.56, 0.56, 0.005), (tx, ty, H - 0.012), stain, coll=C)
    vent = mats.flat("CeilVent", "#c8ccd0", rough=0.45, metal=0.5)
    for k, (tx, ty) in enumerate(((-2.1, 3.9), (2.7, 7.5), (-3.9, 9.9))):
        geo.box(f"CeilVent{k}", (0.56, 0.56, 0.02), (tx, ty, H - 0.015), vent, coll=C)
        for j in range(5):
            geo.box(f"CeilVentSlat{k}_{j}", (0.5, 0.02, 0.012), (tx, ty - 0.2 + j * 0.1, H - 0.03), tbar, coll=C)
    # ceiling tubes: day all on; night every other one off (a dimmer, moodier room)
    tube_on = mats.flat(f"PSTubeOn_{time}", "#ffffff", emission="#f4fbff" if not golden else "#ffe9cc",
                        estr={"day": 7.0, "golden": 2.2, "night": 4.0}[time])
    tube_off = mats.flat("PSTubeOff", "#5a5e6c", rough=0.3, spec=0.6)
    k = 0
    for x in (-3.6, 0.0, 3.6):
        for y in (2.1, 5.7, 9.3):
            off = night and y != 5.7
            geo.box(f"Tube{k}", (1.2, 0.6, 0.04), (x, y, H - 0.03), tube_off if off else tube_on, coll=C)
            geo.box(f"TubeRim{k}", (1.24, 0.64, 0.02), (x, y, H - 0.012), tbar, coll=C)
            k += 1
    fan = props.cc0("ceiling_fan", (1.2, 3.6, H - 0.04), coll=C)
    if fan is not None:
        import ambient
        ambient.spin(fan, "Z", speed=0.18)
    geo.cyl("SmokeDet", 0.07, 0.03, (-1.8, 7.2, H - 0.04), mats.flat("SmokeDet", "#f6f3ec"), segs=16, coll=C)
    # ---------------------------------------------------------------- windows on the left wall: frames, glass, blinds
    frame = mats.painted("WinFrame", "#fbf6ec", var=0.03)
    glass = mats.flat("PSGlass", "#a9cfd8", rough=0.04, alpha=0.18)
    slat = mats.flat("Blind", "#efe6d0", rough=0.6)
    for k, (a, b) in enumerate(wins):
        y = (a + b) / 2
        for z in (0.95, 2.45):
            geo.box(f"WinFr{k}{z}", (0.26, b - a + 0.12, 0.07), (W0 - 0.1, y, z), frame, coll=C)
        for yy in (a, y, b):
            geo.box(f"WinMul{k}{yy}", (0.24, 0.06, 1.5), (W0 - 0.1, yy, 1.7), frame, coll=C)
        geo.box(f"WinSill{k}", (0.3, b - a + 0.2, 0.05), (W0 + 0.08, y, 0.95), frame, coll=C)
        nsl = 3 + 2 * k                                                    # blinds half / mostly down: slatted sun
        for j in range(nsl):
            geo.box(f"Slat{k}_{j}", (0.05, b - a - 0.06, 0.012), (W0 + 0.02, y, 2.4 - j * 0.1), slat, rot=(0.0, 0.55, 0), coll=C)
        geo.box(f"BlindRail{k}", (0.06, b - a - 0.02, 0.05), (W0 + 0.02, y, 2.42), frame, coll=C)
        geo.cyl(f"BlindCord{k}", 0.004, 0.9, (W0 + 0.04, b - 0.1, 1.5), mats.flat("Cord", "#e9e2d0"), segs=6, coll=C)
    # ---------------------------------------------------------------- outside (through the windows): the sunny street
    geo.box("OutGround", (30, 40, 0.1), (-21, 6, -0.06), mats.pbr("OutWalk", "concrete_pavement", tint="#d8cbb3", tint_amt=0.45,
                                                                  scale=2.4), coll=C)
    geo.box("OutRoad", (8, 60, 0.1), (-14, 6, -0.04), mats.pbr("RoadPBR", "road_damaged_clean", tint="#8c8a90", tint_amt=0.25,
                                                                scale=5.0), coll=C)
    for k, y in enumerate((-1.0, 5.5, 12.5)):
        kit.palm(f"OutPalm{k}", (-8.2, y, 0.0), h=rnd.uniform(6.0, 7.5), lean=(-0.4, 0.2), seed=60 + k, coll=C)
    kit.hedge("OutHedge", (-6.8, 6.0, 0.0), (1.0, 12.0, 0.7), coll=C, seed=6)
    props.police_car("OutPatrol", (-11.5, 4.6, 0.0), math.pi / 2, coll=C)
    kit.car("OutCar2", (-15.8, 10.5, 0.0), -math.pi / 2, "#bfe8de", "wagon", C)
    for k, (y, col) in enumerate(((-9, "#f7d9c4"), (16, "#f3e6b8"))):
        geo.box(f"OutBldg{k}", (6, 9, 10), (-22, y, 5), mats.facade(f"Far_{col}", col), coll=C)
    kit.lamp_post("OutLamp", (-7.4, 3.0, 0.0), h=4.6, coll=C, arm=0.8, yaw=0.0)
    if night:
        setkit.point_light("OutLampL", (-6.8, 3.0, 4.3), energy=500, color=(1.0, 0.72, 0.42), radius=0.2, coll=C)
        setkit.point_light("OutMoonFill", (-8.0, 7.0, 2.0), energy=300, color=(0.45, 0.55, 1.0), radius=1.0, coll=C)
    # ---------------------------------------------------------------- the front desk (raised counter + bell)
    wood = mats.pbr("PSDeskWood", "wood_planks", tint="#a77a55", tint_amt=0.45, scale=0.9)
    face = mats.painted("PSDeskFace", "#5cb8a8", var=0.05, rough=0.55, bump=0.04)
    top = mats.flat("PSDeskTop", "#efe7d8", rough=0.35)
    X0, X1, YD = -3.6, 2.2, 5.15
    geo.box("FrontDesk", (X1 - X0, 0.5, 1.02), ((X0 + X1) / 2, YD, 0.51), face, coll=C)
    for k in range(int((X1 - X0) / 0.3)):                                    # vertical slats on the front
        geo.box(f"DeskSlat{k}", (0.05, 0.03, 0.86), (X0 + 0.15 + k * 0.3, YD - 0.26, 0.5), trim, coll=C)
    geo.box("DeskKick", (X1 - X0, 0.06, 0.1), ((X0 + X1) / 2, YD - 0.24, 0.05), base, coll=C)
    geo.box("DeskTop", (X1 - X0 + 0.1, 0.6, 0.05), ((X0 + X1) / 2, YD - 0.04, 1.045), top, bevel=0.01, coll=C)
    geo.box("DeskWork", (X1 - X0, 0.7, 0.05), ((X0 + X1) / 2, YD + 0.6, 0.74), wood, coll=C)
    geo.box("DeskSide", (0.5, 1.2, 1.02), (X0 - 0.25, YD + 0.35, 0.51), face, coll=C)
    geo.box("DeskSideTop", (0.6, 1.3, 0.05), (X0 - 0.25, YD + 0.35, 1.045), top, coll=C)
    # the swing gate at the right end + a short rail to the wall
    geo.box("Gate", (0.9, 0.06, 0.85), (X1 + 0.5, YD, 0.5), wood, coll=C)
    geo.box("GatePost", (0.12, 0.12, 1.0), (X1 + 1.0, YD, 0.5), face, coll=C)
    geo.box("Rail2", (3.0, 0.08, 0.95), (X1 + 2.5, YD, 0.475), face, coll=C)
    geo.box("Rail2Top", (3.0, 0.14, 0.04), (X1 + 2.5, YD, 0.97), top, coll=C)
    # the bell, a sign-in clipboard on a chain, a pen cup, a counter sign, a plexi shield, a number display
    steel = mats.flat("BellSteel", "#dfe3e8", rough=0.15, metal=1.0)
    geo.cyl("BellBase", 0.1, 0.025, (1.05, YD - 0.12, 1.07), mats.flat("BellBase", "#2a2a30", rough=0.4), segs=20, coll=C)
    geo.sphere("Bell", 0.09, loc=(1.05, YD - 0.12, 1.1), mat=steel, scale=(1, 1, 0.75), segs=24, rings=12, coll=C)
    geo.cyl("BellKnob", 0.01, 0.05, (1.05, YD - 0.12, 1.15), steel, segs=8, coll=C)
    geo.sphere("BellKnobT", 0.018, loc=(1.05, YD - 0.12, 1.205), mat=steel, coll=C)
    geo.box("Clipboard", (0.24, 0.32, 0.012), (-0.95, YD - 0.12, 1.075), mats.flat("ClipBrown", "#a07a50", rough=0.6),
            rot=(0, 0, 0.2), coll=C)
    geo.box("ClipSheet", (0.21, 0.26, 0.004), (-0.95, YD - 0.13, 1.083), _paper(), rot=(0, 0, 0.2), coll=C)
    geo.box("ClipClamp", (0.1, 0.03, 0.02), (-0.92, YD + 0.02, 1.09), mats.flat("Chrome", "#c9ced6", rough=0.32, metal=1.0),
            rot=(0, 0, 0.2), coll=C)
    geo.tube("PenChain", [(-1.2, YD - 0.2, 1.075), (-1.25, YD - 0.35, 1.0), (-1.17, YD - 0.29, 1.08)], 0.003,
             mats.flat("Chrome", "#c9ced6", rough=0.32, metal=1.0), C)
    geo.cyl("PenCupFD", 0.045, 0.11, (-1.3, YD - 0.1, 1.07), mats.flat("PenCup", "#2f5d55", rough=0.5), segs=12, coll=C)
    for j in range(4):
        geo.cyl(f"PenFD{j}", 0.006, 0.16, (-1.3 + 0.015 * (j - 1.5), YD - 0.1, 1.1), mats.flat(("PenR", "PenB", "PenY", "PenR")[j],
                ("#e2424f", "#3d6fa8", "#ffd05a", "#e2424f")[j]), rot=(0.15 * (j - 1.5), 0.12, 0), segs=6, coll=C)
    kit.sign_board("RingSign", (1.95, YD - 0.2, 1.07), ["PLEASE", "RING"], w=0.32, h=0.2, bg="#fff6ea", fg="#e2424f", coll=C,
                   posts=False, sizes=[0.055, 0.06])
    geo.box("Shield", (2.2, 0.02, 0.62), (-1.8, YD + 0.05, 1.38), mats.flat("Plexi", "#d9eef2", rough=0.03, alpha=0.18), coll=C)
    geo.box("ShieldSlot", (0.4, 0.025, 0.08), (-1.8, YD + 0.05, 1.11), mats.flat("PlexiEdge", "#bcd6dc", rough=0.1), coll=C)
    for sx in (-2.9, -0.7):
        geo.box(f"ShieldPost{sx}", (0.03, 0.03, 0.64), (sx, YD + 0.05, 1.38), mats.flat("Chrome", "#c9ced6", rough=0.32, metal=1.0),
                coll=C)
    # behind the counter: a computer, a desk lamp, trays, a radio, a swivel chair, a stack of forms
    _crt("FDPC", (-2.2, YD + 0.62, 0.765), math.pi, C, time, rnd)
    _crt("FDPC2", (0.9, YD + 0.62, 0.765), math.pi + 0.2, C, time, rnd)
    _chair("FDChair", (-1.0, YD + 1.4, 0.0), 0.3, C)
    _chair("FDChair2", (1.4, YD + 1.5, 0.0), -0.4, C, color="#8a5a7a")
    for k in range(3):
        geo.box(f"Forms{k}", (0.22, 0.3, 0.05 + 0.03 * k), (-3.1 + k * 0.26, YD + 0.5, 0.79 + 0.015 * k), _paper(("#fbf8f0", "#ffe9a8", "#d8f0ff")[k]),
                rot=(0, 0, 0.1 * k), coll=C)
    geo.box("Radio", (0.3, 0.14, 0.18), (-0.3, YD + 0.5, 0.855), mats.flat("RadioBlk", "#2a2a30", rough=0.4), bevel=0.02, coll=C)
    geo.cyl("RadioAnt", 0.005, 0.3, (-0.2, YD + 0.5, 0.94), mats.flat("Chrome", "#c9ced6", rough=0.32, metal=1.0), segs=6, coll=C)
    geo.box("DonutBox", (0.36, 0.36, 0.07), (0.4, YD + 0.62, 0.8), mats.flat("DonutBox", "#ff8fa3", rough=0.6), coll=C)
    geo.box("DonutLid", (0.36, 0.02, 0.36), (0.4, YD + 0.8, 0.98), mats.flat("DonutBox", "#ff8fa3", rough=0.6), rot=(-0.3, 0, 0), coll=C)
    for j in range(3):
        geo.cyl(f"Donut{j}", 0.06, 0.035, (0.3 + j * 0.1, YD + 0.58, 0.84), mats.flat("Donut", "#d9a066", rough=0.6), segs=14, coll=C)
        geo.cyl(f"DonutI{j}", 0.055, 0.008, (0.3 + j * 0.1, YD + 0.58, 0.875), mats.flat(("Icing0", "Icing1", "Icing2")[j],
                ("#ff6f91", "#fff6ea", "#7fd3ff")[j], rough=0.4), segs=14, coll=C)
    # hanging FRONT DESK sign + a NOW SERVING display + a take-a-number post
    kit.sign_board("FDSign", (0.3, YD + 0.2, 2.3), ["FRONT DESK"], w=3.4, h=0.56, bg="#ff8fa3", fg="#fbf6ee", coll=C, posts=False,
                   sizes=[0.32])
    for sx in (-1.1, 1.7):
        geo.cyl(f"FDSignW{sx}", 0.005, 0.46, (sx, YD + 0.2, 2.84), mats.flat("Wire", "#1f1d22"), segs=6, coll=C)
    geo.box("NowServing", (1.0, 0.1, 0.36), (-2.4, D - 0.06, 2.6), mats.flat("NSBox", "#24222a", rough=0.4), coll=C)
    geo.text("NowServingL", "NOW SERVING", size=0.07, loc=(-2.4, D - 0.12, 2.71), mat=mats.flat("NSLabel", "#fbf6ee"),
             font=kit.font(FONT), coll=C)
    geo.text("NowServingN", "07", size=0.17, loc=(-2.4, D - 0.12, 2.54), mat=mats.flat("NSDigits", "#ff4a4a", emission="#ff4a4a",
                                                                                     estr=3.0), font=kit.font(FONT), coll=C)
    tk = mats.flat("TicketRed", "#e2424f", rough=0.4)
    geo.cyl("TicketPost", 0.03, 1.0, (1.75, 3.75, 0.0), mats.flat("Chrome", "#c9ced6", rough=0.32, metal=1.0), segs=10, coll=C)
    geo.cyl("TicketBase", 0.18, 0.03, (1.75, 3.75, 0.0), mats.flat("ChairBlack", "#2a2a30", rough=0.5), segs=20, coll=C)
    geo.box("TicketHead", (0.18, 0.14, 0.2), (1.75, 3.75, 1.08), tk, bevel=0.03, coll=C)
    geo.box("TicketTab", (0.06, 0.003, 0.05), (1.75, 3.67, 1.03), _paper(), coll=C)
    kit.sign_board("TicketSign", (1.75, 3.67, 1.2), ["TAKE A", "NUMBER"], w=0.36, h=0.22, bg="#fff6ea", fg="#2a2530", coll=C, posts=False,
                   sizes=[0.05, 0.055])
    # ---------------------------------------------------------------- waiting area (front right): linked chairs, table, cooler
    seat_m = mats.flat("WaitSeat", "#ff9b6a", rough=0.45, coat=0.2)
    seat_m2 = mats.flat("WaitSeat2", "#5ec8c0", rough=0.45, coat=0.2)
    leg = mats.flat("Chrome", "#c9ced6", rough=0.32, metal=1.0)
    for r, (x0, yw) in enumerate(((-1.0, math.pi / 2), (2.1, -math.pi / 2), (-2.4, math.pi / 2))):
        g = _G(f"WaitRow{r}", (x0, 2.2, 0.0), yw, C)
        g.box((2.6, 0.08, 0.05), (0, 0, 0.33), leg)
        for s in range(4):
            x = -0.96 + s * 0.64
            g.box((0.5, 0.46, 0.05), (x, -0.02, 0.44), seat_m if (s + r) % 2 == 0 else seat_m2, bevel=0.02)
            g.box((0.5, 0.05, 0.42), (x, 0.24, 0.7), seat_m if (s + r) % 2 == 0 else seat_m2, bevel=0.02, rot=(-0.15, 0, 0))
        for x in (-1.15, 1.15):
            g.box((0.05, 0.4, 0.05), (x, 0, 0.02), leg)
            g.box((0.04, 0.04, 0.34), (x, 0, 0.17), leg)
            g.box((0.05, 0.4, 0.04), (x, 0, 0.6), leg)
    geo.box("MagTable", (0.5, 0.9, 0.04), (-1.0, 3.75, 0.42), wood, coll=C)
    for sx in (-1, 1):
        for sy in (-1, 1):
            geo.box(f"MagLeg{sx}{sy}", (0.04, 0.04, 0.4), (-1.0 + sx * 0.2, 3.75 + sy * 0.4, 0.2), leg, coll=C)
    for k in range(4):
        col = ("#ffd05a", "#7fd3ff", "#ff6f91", "#c8f07a")[k]
        geo.box(f"Mag{k}", (0.22, 0.3, 0.008), (-1.0 + 0.03 * (k % 2), 3.5 + k * 0.17, 0.445 + 0.008 * k),
                mats.flat(f"Mag_{col}", col, rough=0.5), rot=(0, 0, 0.3 * k - 0.4), coll=C)
    props.cc0("potted_plant_02", (-3.9, 3.6, 0.0), coll=C)
    props.cc0("potted_plant_01", (2.15, 3.75, 0.0), coll=C)
    props.cc0("potted_plant_01", (-5.4, 0.6, 0.0), coll=C)
    kit.trash_can("WaitBin", (-1.75, 0.6, 0.0), coll=C, color="#5ec8c0")
    # the water cooler (ours): white cabinet, blue bottle, taps, a cup tube
    g = _G("Cooler", (3.3, 4.5, 0.0), -0.4, C)
    white = mats.painted("CoolerWhite", "#f4f1ea", var=0.03, rough=0.4)
    g.box((0.34, 0.34, 0.95), (0, 0, 0.475), white, bevel=0.02)
    g.box((0.3, 0.02, 0.2), (0, -0.175, 0.62), mats.flat("CoolerRecess", "#d9d6cf"))
    for sx, col in ((-0.06, "#3d7fe0"), (0.06, "#e2424f")):
        g.box((0.04, 0.05, 0.05), (sx, -0.2, 0.68), mats.flat(f"Tap_{col}", col, rough=0.4))
    g.box((0.2, 0.08, 0.02), (0, -0.2, 0.53), mats.flat("Drip", "#9aa0a8", metal=0.6, rough=0.3))
    g.cyl(0.15, 0.36, (0, 0, 0.96), mats.flat("Bottle", "#7fc4f0", rough=0.05, alpha=0.55, spec=0.8), segs=24)
    g.cyl(0.15, 0.1, (0, 0, 1.32), mats.flat("Bottle", "#7fc4f0", rough=0.05, alpha=0.55, spec=0.8), r2=0.05, segs=24)
    g.cyl(0.145, 0.3, (0, 0, 0.97), mats.flat("Water", "#3fa9e8", rough=0.05, alpha=0.6), segs=24)
    g.cyl(0.04, 0.35, (0.2, 0.0, 0.5), mats.flat("CupTube", "#e9f6fb", rough=0.1, alpha=0.6), segs=12)
    kit.trash_can("CoolerBin", (3.85, 4.7, 0.0), coll=C, color="#ff8fa3")
    # ---------------------------------------------------------------- work desks behind the counter
    for k, (x, y, yaw) in enumerate(((-2.8, 8.2, 0.0), (1.9, 8.0, 0.0), (-2.6, 10.4, 0.05), (2.1, 10.3, -0.05))):
        _desk(f"Desk{k}", (x, y, 0.0), yaw, C, time, rnd, lamp=k != 1)
        if night and k != 1:
            sp = bpy.data.lights.new(f"DeskLampL{k}", "SPOT")            # a warm pool on the desk
            sp.energy, sp.color, sp.spot_size, sp.spot_blend, sp.shadow_soft_size = 160, (1.0, 0.74, 0.45), 1.6, 0.6, 0.05
            so = bpy.data.objects.new(f"DeskLampL{k}", sp)
            so.location = (x - 0.43, y - 0.02, 1.0)
            C.objects.link(so)
    geo.box("Divider", (0.06, 3.6, 1.3), (-0.1, 9.3, 0.65), mats.pbr("Divider", "rough_linen", tint="#8fb8c8", tint_amt=0.8, scale=0.5),
            coll=C)
    geo.box("DividerTop", (0.08, 3.62, 0.04), (-0.1, 9.3, 1.32), trim, coll=C)
    for k, (y, col) in enumerate(((8.2, "#ffd05a"), (9.0, "#fff6ea"), (10.2, "#ff9b6a"))):       # memos pinned to the divider
        geo.box(f"Memo{k}", (0.01, 0.2, 0.26), (-0.14, y, 1.0), _paper(col), rot=(0.08 * k, 0, 0), coll=C)
    # ---------------------------------------------------------------- back wall: filing cabinets, the notice board, a door
    for k in range(4):
        _filing(f"File{k}", (-5.55 + k * 0.5, D - 0.34, 0.0), 0.0, C, color=("#c9c3a8", "#b9c8c2")[k % 2], open_k=2 if k == 1 else None)
    for k in range(3):
        if props.cc0("cardboard_box_01", (-5.3 + 0.1 * k, D - 1.3 - 0.2 * k, 0.0 + (0.42 if k == 2 else 0.0)), rot=(0, 0, 0.3 * k),
                     coll=C) is None:
            geo.box(f"Box{k}", (0.5, 0.4, 0.4), (-5.3, D - 1.3, 0.2 + 0.4 * k), mats.painted("Cardboard", "#c49a63", var=0.08), coll=C)
    nb = _G("Notice", (-0.9, D - 0.02, 1.55), 0.0, C)
    nb.box((2.6, 0.04, 1.3), (0, 0, 0), mats.painted("Cork", "#c49a63", var=0.2, scale=12, detail_scale=120, bump=0.3, rough=0.9))
    nb.box((2.7, 0.05, 0.06), (0, -0.01, 0.68), wood)
    nb.box((2.7, 0.05, 0.06), (0, -0.01, -0.68), wood)
    nb.box((0.06, 0.05, 1.42), (-1.35, -0.01, 0), wood)
    nb.box((0.06, 0.05, 1.42), (1.35, -0.01, 0), wood)
    for i, (x, z, lines, bg, fg, w, h, sz, photo) in enumerate((
            (-0.95, 0.18, ["HAVE YOU", "SEEN THIS", "GOOSE?"], "#fff6ea", "#e2424f", 0.55, 0.78, [0.07, 0.06, 0.07], True),
            (-0.28, 0.32, ["BAKE", "SALE", "FRI 3PM"], "#ffd05a", "#2a2530", 0.42, 0.5, [0.08, 0.08, 0.05], False),
            (-0.28, -0.32, ["LOST:", "ONE FLIP", "FLOP"], "#c8f07a", "#2a2530", 0.42, 0.44, [0.06, 0.05, 0.05], False),
            (0.32, 0.2, ["NO NAPS", "ON THE", "BENCH"], "#7fd3ff", "#203a5a", 0.46, 0.5, [0.06, 0.06, 0.06], False),
            (0.88, 0.22, ["DONUT", "FUND", "$4.50"], "#ff8fa3", "#fbf6ee", 0.44, 0.52, [0.08, 0.08, 0.06], False),
            (0.6, -0.36, ["YOGA", "TUES"], "#e9d4ec", "#5b2a4a", 0.4, 0.36, [0.07, 0.06], False),
            (1.06, -0.36, ["KEYS?", "ASK BEV"], "#fff6ea", "#3d6fa8", 0.36, 0.34, [0.06, 0.05], False))):
        p = _poster(f"Post{i}", (0, 0, 0), 0.0, C, lines, bg, fg=fg, w=w, h=h, sizes=sz, photo=photo,
                    pin=("#e2424f", "#3d6fa8", "#ffd05a")[i % 3])
        p.root.parent = nb.root
        p.root.location = (x, -0.03, z)
        p.root.rotation_euler = (0, 0.04 * ((i % 3) - 1), 0)
    # a door to the back + a STAFF ONLY plate, a wall clock, an extinguisher, a framed palm print, a city map (no names)
    dm = mats.painted("BackDoor", "#5ec8c0", var=0.05, rough=0.5)
    geo.box("BackDoor", (1.0, 0.06, 2.15), (1.0, D - 0.02, 1.075), dm, coll=C)
    geo.box("BackDoorFr", (1.14, 0.04, 2.24), (1.0, D, 1.12), trim, coll=C)
    geo.box("BackDoorWin", (0.5, 0.07, 0.5), (1.0, D - 0.02, 1.6), mats.flat("DoorWin", "#2b4b66", rough=0.1, spec=0.7), coll=C)
    geo.sphere("BackDoorKnob", 0.035, loc=(1.4, D - 0.07, 1.0), mat=mats.flat("Chrome", "#c9ced6", rough=0.32, metal=1.0), coll=C)
    kit.sign_board("StaffOnly", (1.0, D - 0.06, 2.3), ["STAFF ONLY"], w=0.8, h=0.18, bg="#fbf6ee", fg="#e2424f", coll=C,
                   posts=False, sizes=[0.08])
    cg = _G("Clock", (2.0, D - 0.03, 2.5), 0.0, C)
    cg.cyl(0.22, 0.05, (0, 0, 0), mats.flat("ClockRim", "#2a2a30", rough=0.4), rot=(math.pi / 2, 0, 0), origin="center", segs=32)
    cg.cyl(0.19, 0.055, (0, 0, 0), mats.flat("ClockFace", "#fbf8f0", rough=0.5), rot=(math.pi / 2, 0, 0), origin="center", segs=32)
    for h in range(12):
        a = h * math.pi / 6
        cg.box((0.012, 0.01, 0.035), (0.16 * math.sin(a), -0.03, 0.16 * math.cos(a)), mats.flat("ClockTick", "#2a2530"), rot=(0, a, 0))
    cg.box((0.012, 0.01, 0.1), (0.02, -0.035, 0.04), mats.flat("ClockTick", "#2a2530"), rot=(0, 0.6, 0))
    cg.box((0.008, 0.01, 0.15), (-0.05, -0.04, -0.04), mats.flat("ClockTick", "#2a2530"), rot=(0, 2.2, 0))
    geo.cyl("Extinguisher", 0.08, 0.5, (5.75, 6.1, 0.6), mats.flat("ExtRed", "#d8303c", rough=0.35, coat=0.3), segs=16, coll=C)
    geo.box("ExtBracket", (0.05, 0.2, 0.1), (5.95, 6.1, 0.85), leg, coll=C)
    geo.tube("ExtHose", [(5.75, 6.02, 1.12), (5.68, 5.96, 0.95), (5.7, 5.98, 0.75)], 0.012, mats.flat("Hose", "#1b1a1e"), C)
    pp = _G("PalmPrint", (W1 - 0.03, 5.3, 1.85), math.pi / 2, C)
    pp.box((0.9, 0.04, 0.7), (0, 0, 0), mats.flat("FrameBlk", "#2a2a30"))
    pp.box((0.8, 0.045, 0.6), (0, 0, 0), mats.flat("PrintSky", "#ffc4a8"))
    pp.sphere(0.12, (0.18, -0.03, 0.08), mats.flat("PrintSun", "#ffd05a"), scale=(1, 0.2, 1))
    pp.box((0.8, 0.05, 0.16), (0, 0, -0.22), mats.flat("PrintSea", "#5ec8c0"))
    pp.box((0.03, 0.05, 0.4), (-0.18, -0.005, -0.05), mats.flat("PrintTrunk", "#6b4a2a"), rot=(0, 0.15, 0))
    pp.sphere(0.1, (-0.15, -0.03, 0.16), mats.flat("PrintLeaf", "#2f8f5a"), scale=(1.6, 0.2, 0.5))
    mp = _G("CityMap", (W0 + 0.03, 10.6, 1.75), -math.pi / 2, C)             # a map of our own streets (no names)
    mp.box((1.4, 0.03, 1.0), (0, 0, 0), _paper("#f3ecd6"))
    mp.box((1.4, 0.035, 0.3), (0, 0, -0.35), mats.flat("MapSea", "#8fd8e8"))
    for k in range(6):
        mp.box((1.3, 0.04, 0.02), (0, 0, -0.15 + k * 0.1), mats.flat("MapRoad", "#ffb07a"))
        mp.box((0.02, 0.04, 0.7), (-0.6 + k * 0.24, 0, 0.12), mats.flat("MapRoad", "#ffb07a"))
    for k, (x, z, col) in enumerate(((-0.3, 0.2, "#e2424f"), (0.25, 0.0, "#3d6fa8"), (0.45, 0.32, "#e2424f"))):
        mp.sphere(0.025, (x, -0.03, z), mats.flat(f"Pin_{col}", col, rough=0.3))
    # ---------------------------------------------------------------- the holding cell (right back): bars, bench, cuff rail
    bar = mats.flat("CellBar", "#6f7a86", rough=0.35, metal=0.8)
    YH0, YH1, XH = 7.0, 11.9, 3.4
    for k in range(int((W1 - XH) / 0.16)):                                    # the front bars, facing the room
        geo.cyl(f"BarF{k}", 0.022, H - 0.05, (XH + 0.08 + k * 0.16, YH0, 0.0), bar, segs=8, coll=C)
    for k in range(int((YH1 - YH0) / 0.16) + 1):                              # the side bars with the gate opening
        y = YH0 + k * 0.16
        if 9.0 < y < 9.9:
            continue
        geo.cyl(f"Bar{k}", 0.022, H - 0.05, (XH, y, 0.0), bar, segs=8, coll=C)
    for z in (0.1, 1.1, 2.3, H - 0.08):
        geo.box(f"BarRailF{z}", (W1 - XH, 0.07, 0.07), ((XH + W1) / 2, YH0, z), bar, coll=C)
        geo.box(f"BarRail{z}", (0.07, YH1 - YH0, 0.07), (XH, (YH0 + YH1) / 2, z), bar, coll=C)
    for k in range(5):                                                         # the gate, swung open into the aisle
        geo.cyl(f"GateBar{k}", 0.022, 2.2, (XH - 0.15 - k * 0.17, 8.95 - k * 0.04, 0.02), bar, segs=8, coll=C)
    geo.box("GateTop", (0.8, 0.06, 0.06), (XH - 0.5, 8.87, 2.2), bar, rot=(0, 0, 0.23), coll=C)
    geo.box("GateLock", (0.12, 0.1, 0.2), (XH - 0.82, 8.78, 1.1), mats.flat("LockBlack", "#2a2a30", rough=0.4), coll=C)
    bench_m = mats.flat("HoldBench", "#9aa6b0", rough=0.35, metal=0.6)
    geo.box("HoldBench", (0.5, 4.4, 0.06), (W1 - 0.3, 9.5, 0.44), bench_m, coll=C)
    for y in (7.5, 9.5, 11.5):
        geo.box(f"HoldLeg{y}", (0.4, 0.06, 0.42), (W1 - 0.3, y, 0.21), bench_m, coll=C)
    geo.cyl("CuffRail", 0.025, 4.2, (W1 - 0.06, 7.3, 0.75), bar, rot=(-math.pi / 2, 0, 0), segs=10, coll=C)
    for k, y in enumerate((8.2, 10.4)):
        geo.tube(f"RailCuff{k}", [(W1 - 0.12 + 0.07 * math.sin(a), y, 0.68 + 0.07 * math.cos(a)) for a in [i / 12 * 2 * math.pi for i in range(12)]],
                 0.01, mats.flat("CuffSteel", "#c9ced6", rough=0.25, metal=1.0), C, cyclic=True)
    kit.sign_board("HoldSign", (4.55, YH0 - 0.06, 1.55), ["HOLDING"], w=2.3, h=0.6, bg="#ffd05a", fg="#2a2530",
                   coll=C, posts=False, sizes=[0.42])
    geo.box("CellPail", (0.3, 0.3, 0.3), (W1 - 0.6, 11.4, 0.15), mats.flat("Pail", "#c9ced6", metal=0.7, rough=0.4), coll=C)
    geo.box("CellBlanket", (0.45, 0.6, 0.06), (W1 - 0.3, 10.6, 0.5), mats.pbr("Blanket", "rough_linen", tint="#8a8fb0", tint_amt=0.8,
                                                                               scale=0.4), coll=C)
    # the patrol car parked outside the cell window: its light bar flashes red and blue through the glass at every time of day
    props.police_car("WinPatrol", (8.3, 8.4, 0.0), math.pi / 2, coll=C)
    import ambient
    for k, (col, y, ph) in enumerate((((1.0, 0.12, 0.18), 8.0, 0.0), ((0.2, 0.4, 1.0), 8.8, 3.14))):
        lt = setkit.point_light(f"CellPatrol{k}", (W1 - 0.4, y, 2.0), energy=100, color=col, radius=0.3, coll=C)
        lt.data.use_shadow = False
        peak = {"day": 160, "golden": 200, "night": 260}[time]

        def fnc(f, ld=lt.data, ph=ph, peak=peak):
            ld.energy = 20 + peak * max(0.0, math.sin(f * 0.5 + ph)) ** 2
        ambient.add(fnc)
        fnc(1)
    # ---------------------------------------------------------------- foreground dressing near the entry (the wide)
    for s in (-1, 1):                                                         # a wet-floor A-frame (our own word)
        geo.box(f"WetSign{s}", (0.3, 0.03, 0.5), (1.15, 2.5 + s * 0.08, 0.25), mats.flat("WetYel", "#ffd05a", rough=0.45),
                rot=(s * 0.17, 0, 0), coll=C)
    geo.text("WetSignT", "SLIPPY!", size=0.06, loc=(1.15, 2.4, 0.33), rot=(math.pi / 2 - 0.17, 0, 0), mat=mats.flat("Ink_#2a2530", "#2a2530"),
             font=kit.font(FONT), coll=C)
    geo.cyl("MopBucket", 0.2, 0.34, (-0.45, 2.1, 0.0), mats.flat("MopBucket", "#ffd05a", rough=0.45), segs=18, coll=C)
    coat = _G("CoatRack", (-1.0, 0.45, 0.0), 0.0, C)
    cm = mats.flat("CoatRackM", "#6b4a32", rough=0.5)
    coat.cyl(0.03, 1.8, (0, 0, 0), cm, segs=10)
    coat.cyl(0.22, 0.03, (0, 0, 0), cm, segs=16)
    for k in range(4):
        a = k * math.pi / 2
        coat.tube([(0, 0, 1.65), (0.15 * math.cos(a), 0.15 * math.sin(a), 1.75)], 0.012, cm)
    coat.box((0.35, 0.08, 0.6), (0.12, 0.0, 1.35), mats.pbr("Jacket", "denim_fabric", tint="#3d6fa8", tint_amt=0.4, scale=0.4),
             rot=(0, 0.12, 0), bevel=0.03)
    coat.sphere(0.13, (-0.08, 0.05, 1.8), mats.flat("Hat", "#e9d6a8", rough=0.8), scale=(1, 1, 0.5))
    props.cc0("plastic_crate_01", (-2.2, 0.5, 0.0), rot=(0, 0, 0.2), coll=C)
    geo.box("LostFound", (0.42, 0.3, 0.02), (-2.2, 0.5, 0.33), mats.flat("Paper_#fff6ea", "#fff6ea"), coll=C)
    kit.sign_board("LostSign", (-2.2, 0.33, 0.37), ["LOST + FOUND"], w=0.44, h=0.12, bg="#fff6ea", fg="#3d6fa8", coll=C,
                   posts=False, sizes=[0.045])
    for k in range(3):
        col = ("#ff6f91", "#ffd05a", "#7fd3ff")[k]
        geo.sphere(f"LostItem{k}", 0.07, loc=(-2.3 + k * 0.1, 0.5, 0.4), mat=mats.flat(f"LostI_{col}", col, rough=0.5),
                   scale=(1.2, 0.8, 0.6), coll=C)
    # floor decals + a duffel in front of the desk, a hanging WAITING sign above the chairs
    ink = mats.flat("FloorDecal", "#ffd05a", rough=0.6)
    geo.box("WaitLine", (2.4, 0.08, 0.004), (0.4, 3.85, 0.003), ink, coll=C)
    geo.text("WaitHere", "PLEASE WAIT HERE", size=0.13, loc=(0.4, 3.6, 0.004), rot=(0, 0, 0), mat=ink, font=kit.font(FONT), coll=C)
    for k, x in enumerate((-0.55, -0.2)):
        geo.box(f"FootDecal{k}", (0.12, 0.26, 0.004), (x + 0.5, 3.3, 0.004), mats.flat("FootDecal", "#ff8fa3", rough=0.6), coll=C)
    geo.box("Duffel", (0.55, 0.28, 0.26), (-0.35, 4.3, 0.13), mats.pbr("DuffelT", "denim_fabric", tint="#5b4a8f", tint_amt=0.5, scale=0.4),
            bevel=0.1, segs=3, rot=(0, 0, 0.3), coll=C)
    geo.tube("DuffelStrap", [(-0.55, 4.2, 0.26), (-0.35, 4.3, 0.42), (-0.15, 4.4, 0.26)], 0.015, mats.flat("Strap", "#2a2a30"), C)
    geo.cyl("CupFloor", 0.04, 0.11, (1.4, 3.9, 0.0), mats.flat("PaperCup", "#fbf6ee", rough=0.6), r2=0.03, segs=12, coll=C)
    kit.sign_board("WaitHang", (-1.6, 2.4, 2.6), ["WAITING"], w=1.5, h=0.34, bg="#5ec8c0", fg="#fbf6ee", coll=C, posts=False,
                   sizes=[0.18], yaw=-0.6)
    for sx in (-0.55, 0.55):
        geo.cyl(f"WaitHangW{sx}", 0.005, 0.4, (-1.6 + sx * 0.82, 2.4 + sx * 0.56, 2.94), mats.flat("Wire", "#1f1d22"), segs=6, coll=C)
    kit.sign_board("RecHang", (-4.6, 10.4, 2.6), ["RECORDS"], w=1.4, h=0.32, bg="#ffd05a", fg="#2a2530", coll=C, posts=False,
                   sizes=[0.16], yaw=-0.6)
    # a height chart on the back wall (a line-up wall, no words), confiscated stuff on a shelf, a second fan
    hc = _G("HeightChart", (4.7, D - 0.02, 0.0), 0.0, C)
    hc.box((1.3, 0.02, 2.3), (0, 0, 1.15), _paper("#f6f3ec"))
    for k in range(10):
        z = 0.5 + k * 0.18
        hc.box((1.2 if k % 2 == 0 else 0.6, 0.025, 0.012), (0 if k % 2 == 0 else -0.3, -0.005, z), mats.flat("ChartInk", "#2a2530"))
        if k % 2 == 0:
            hc.text(str(3 + k // 2), 0.08, (0.52, -0.015, z + 0.06), mats.flat("ChartInk", "#2a2530"))
    sh = _G("ConfShelf", (2.75, D - 0.25, 0.0), 0.0, C)
    sm_ = mats.flat("ShelfSteel", "#9aa6b0", rough=0.4, metal=0.6)
    for z in (0.3, 0.95, 1.6):
        sh.box((1.4, 0.4, 0.03), (0, 0, z), sm_)
    for sx in (-0.68, 0.68):
        sh.box((0.04, 0.4, 1.7), (sx, 0, 0.85), sm_)
    kit.sign_board("ConfSign", (2.75, D - 0.46, 1.72), ["FOUND ITEMS"], w=0.9, h=0.18, bg="#fff6ea", fg="#2a2530", coll=C,
                   posts=False, sizes=[0.07])
    props.cc0("boombox", (2.4, D - 0.25, 0.97), coll=C)
    props.cc0("portable_cassette_player", (3.0, D - 0.25, 0.97), coll=C)
    props.cc0("plastic_crate_02", (2.75, D - 0.25, 0.32), coll=C)
    fl = _G("Flamingo", (3.1, D - 0.25, 1.62), -0.4, C)                        # a confiscated lawn flamingo
    pk = mats.flat("FlamPink", "#ff6f91", rough=0.45)
    fl.sphere(0.09, (0, 0, 0.32), pk, scale=(1.5, 0.8, 0.8))
    fl.tube([(0.1, 0, 0.35), (0.16, 0, 0.5), (0.1, 0, 0.6)], 0.018, pk)
    fl.sphere(0.035, (0.12, 0, 0.62), pk)
    fl.box((0.05, 0.015, 0.015), (0.17, 0, 0.61), mats.flat("FlamBill", "#2a2530"))
    for sx in (-0.02, 0.02):
        fl.cyl(0.005, 0.28, (sx, 0, 0.0), mats.flat("FlamLeg", "#2a2530"), segs=6)
    fan2 = props.cc0("ceiling_fan", (-2.4, 8.4, H - 0.04), coll=C)
    if fan2 is not None:
        import ambient
        ambient.spin(fan2, "Z", speed=0.15, phase=0.7)
    _poster("Wanted", (W1 - 0.02, 4.4, 1.75), math.pi / 2, C, ["WANTED", "FOR JAYWALKING", "(TWICE)"], "#fff6ea", fg="#2a2530",
            w=0.55, h=0.72, sizes=[0.1, 0.045, 0.045], photo=True)
    kit.sign_board("ExitSign", (1.0, D - 0.06, 2.62), ["EXIT"], w=0.5, h=0.2, bg="#2fa86a", fg="#f4fff6", coll=C, posts=False,
                   sizes=[0.12])
    # the right-wall window (back corner) + what is outside it
    gl = geo.box("WinR", (0.03, 2.0, 1.5), (W1 + 0.1, 8.4, 1.7), glass, coll=C)
    gl.visible_shadow = False
    for z in (0.95, 2.45):
        geo.box(f"WinRFr{z}", (0.26, 2.12, 0.07), (W1 + 0.1, 8.4, z), frame, coll=C)
    for yy in (7.4, 8.4, 9.4):
        geo.box(f"WinRMul{yy}", (0.24, 0.06, 1.5), (W1 + 0.1, yy, 1.7), frame, coll=C)
    for j in range(6):
        geo.box(f"SlatR{j}", (0.05, 1.94, 0.012), (W1 - 0.02, 8.4, 2.4 - j * 0.1), slat, rot=(0.0, -0.55, 0), coll=C)
    geo.box("OutGroundR", (20, 30, 0.1), (17, 6, -0.06), mats.pbr("OutWalk", "concrete_pavement", tint="#d8cbb3", tint_amt=0.45,
                                                                  scale=2.4), coll=C)
    kit.palm("OutPalmR", (9.5, 11.8, 0.0), h=6.5, lean=(0.4, 0.1), seed=71, coll=C)
    kit.hedge("OutHedgeR", (6.8, 4.0, 0.0), (1.0, 4.0, 0.9), coll=C, seed=9)
    geo.box("OutBldgR", (8, 9, 12), (16, 9, 6), mats.facade("Far_#f3c7c1", "#f3c7c1"), coll=C)
    # waiting-room life: a newspaper and a cup on the seats, a backpack, a snoozing pelican (ours) on the end chair, plants
    geo.box("Newspaper", (0.3, 0.4, 0.02), (-0.95, 2.52, 0.48), _paper("#efe9da"), rot=(0, 0, 0.3), coll=C)
    geo.text("NewspaperT", "DAILY TIDE", size=0.04, loc=(-0.95, 2.52, 0.492), rot=(0, 0, 0.3 + math.pi / 2), mat=mats.flat("NewsInk", "#1d1b22"),
             font=kit.font(FONT), coll=C)
    geo.cyl("SeatCup", 0.04, 0.11, (2.1, 1.6, 0.465), mats.flat("PaperCup", "#fbf6ee", rough=0.6), r2=0.03, segs=12, coll=C)
    geo.box("Backpack", (0.32, 0.22, 0.42), (2.55, 2.9, 0.21), mats.pbr("Backpack", "denim_fabric", tint="#ff9b6a", tint_amt=0.6,
                                                                       scale=0.4), bevel=0.06, segs=3, rot=(0, 0, 0.4), coll=C)
    setkit.pelican("WaitPelican", (2.1, 3.16, 0.47), yaw=-1.3, coll=C)
    props.cc0("potted_plant_02", (-1.0, 0.75, 0.0), coll=C)
    props.cc0("potted_plant_04", (2.2, 0.55, 0.0), scale=1.6, coll=C)
    # counter props that say "station" without any insignia: handcuffs, a plain peaked cap, a radio charger, a hanging number sign
    cuff = mats.flat("CuffSteel", "#c9ced6", rough=0.25, metal=1.0)
    for k, x in enumerate((1.36, 1.58)):                                      # handcuffs, big enough to read
        geo.tube(f"Cuff{k}", [(x + 0.075 * math.cos(a), YD - 0.12 + 0.075 * math.sin(a), 1.085) for a in [i / 14 * 2 * math.pi for i in range(14)]],
                 0.013, cuff, C, cyclic=True)
        geo.box(f"CuffLock{k}", (0.05, 0.035, 0.03), (x + (0.07 if k == 0 else -0.07), YD - 0.12, 1.085), cuff, coll=C)
    geo.tube("CuffChain", [(1.435, YD - 0.12, 1.09), (1.47, YD - 0.15, 1.09), (1.505, YD - 0.12, 1.09)], 0.008, cuff, C)
    # a plain peaked cap (no badge, no band text): navy crown wider than the band, black band, glossy visor toward the room
    cap = mats.pbr("CapNavy", "cotton_jersey", tint="#26305a", tint_amt=0.85, scale=0.3)
    cg_ = _G("PeakCap", (-0.05, YD - 0.1, 1.07), -0.35, C)
    cg_.cyl(0.13, 0.07, (0, 0, 0), mats.flat("CapBand", "#1b1a1e", rough=0.3), segs=28)
    cg_.cyl(0.13, 0.08, (0, 0.02, 0.07), cap, r2=0.19, segs=28)
    top = cg_.cyl(0.19, 0.03, (0, 0.03, 0.15), cap, segs=28)
    top.rotation_euler = (-0.12, 0, 0)
    visor = cg_.cyl(0.13, 0.014, (0, -0.12, 0.02), mats.flat("CapVisor", "#141318", rough=0.12, spec=0.9), segs=24)
    visor.scale = (1.0, 0.62, 1.0)
    visor.rotation_euler = (0.35, 0, 0)
    cg_.tube([(-0.12, -0.08, 0.06), (0, -0.14, 0.07), (0.12, -0.08, 0.06)], 0.006, mats.flat("CapCord", "#1b1a1e", rough=0.4))
    _poster("WantedDesk", (-0.45, YD - 0.29, 0.6), 0.0, C, ["WANTED", "FOR HONKING", "(A LOT)"], "#fff6ea", fg="#2a2530", w=0.5, h=0.66,
            sizes=[0.09, 0.045, 0.045], photo=True)
    _poster("MissingDesk", (1.55, YD - 0.29, 0.62), 0.0, C, ["MISSING", "ONE PARROT", "ANSWERS TO", "KEVIN"], "#ffd05a", fg="#2a2530", w=0.46,
            h=0.6, sizes=[0.08, 0.045, 0.04, 0.06])
    kit.sign_board("NumHang", (1.75, 3.75, 2.55), ["TAKE A NUMBER"], w=1.5, h=0.3, bg="#ffd05a", fg="#2a2530", coll=C, posts=False,
                   sizes=[0.13])
    for sx in (-0.6, 0.6):
        geo.cyl(f"NumHangW{sx}", 0.005, 0.46, (1.75 + sx, 3.75, 2.85), mats.flat("Wire", "#1f1d22"), segs=6, coll=C)
    # ---------------------------------------------------------------- light
    # day: every tube on, a bright even room. golden: tubes low and warm, the low sun pours through the front blinds in
    # long stripes across the floor (dusty air). night: only the desk row of tubes, desk lamps, glowing screens, the lit
    # FRONT DESK box, cool window spill and the patrol lights outside.
    fill = bpy.data.lights.new("PSFill", "AREA")
    fill.energy = {"day": 420, "golden": 140, "night": 55}[time]
    fill.size, fill.size_y = 10, 10
    fill.color = {"day": (1.0, 0.97, 0.92), "golden": (1.0, 0.82, 0.66), "night": (0.75, 0.82, 1.0)}[time]
    fill.use_shadow = False
    fo = bpy.data.objects.new("PSFill", fill)
    fo.location = (0, 6, H - 0.15)
    C.objects.link(fo)
    for k, (x, y) in enumerate(((-0.5, 3.2), (3.5, 3.0))):
        setkit.point_light(f"PSFront{k}", (x, y, 2.6), energy={"day": 120, "golden": 60, "night": 0.01}[time],
                           color=(1.0, 0.93, 0.85), radius=0.5, coll=C)
    if golden:
        air = geo.box("PSAir", (11.8, 11.8, H - 0.1), (0, 6, H / 2), mats.air_volume("PSAirM", 0.006, color="#ffe2c0"), coll=C)
        air.hide_viewport = True
        bpy.context.scene.eevee.volumetric_end = 30.0
        setkit.point_light("PSWarmBounce", (0.4, 3.0, 0.6), energy=120, color=(1.0, 0.7, 0.45), radius=1.5, coll=C).data.use_shadow = False
        for k, (src, dst) in enumerate((((0.0, -3.0, 2.7), (0.7, 4.3, 0.0)), ((-3.6, -3.0, 2.7), (-2.0, 4.0, 0.0)))):
            sp = bpy.data.lights.new(f"WinSun{k}", "SPOT")             # the low sun through the front blinds, down the aisle
            sp.energy, sp.color, sp.spot_size, sp.spot_blend, sp.shadow_soft_size = 7000, (1.0, 0.64, 0.36), 0.55, 0.1, 0.02
            sp.volume_factor = 2.0
            so = bpy.data.objects.new(f"WinSun{k}", sp)
            so.location = src
            C.objects.link(so)
            core.look_at(so, dst)
    if night:
        for k, (x, y) in enumerate(((-2.4, 11.7), (0.3, 5.6), (0.3, 4.0))):     # the number display, desk + counter glow
            setkit.point_light(f"PSNight{k}", (x, y, 2.3 if k == 0 else 1.6), energy=(40, 90, 60)[k],
                               color=(1.0, 0.5, 0.45) if k == 0 else (1.0, 0.82, 0.6), radius=0.3, coll=C)
        sb = bpy.data.objects.get("FDSign_b")
        if sb is not None:                                                  # the FRONT DESK box is lit from inside
            sb.data.materials[0] = mats.flat("FDSignLit", "#ff7f96", emission="#ff7f96", estr=0.35)
        for k, (a, b) in enumerate(wins):                                   # cool street spill through the left windows
            setkit.point_light(f"PSWinBlue{k}", (W0 - 1.2, (a + b) / 2, 2.0), energy=160, color=(0.45, 0.55, 1.0), radius=0.8,
                               coll=C).data.use_shadow = False
        import ambient
        for k, (col, x, ph) in enumerate((((1.0, 0.15, 0.2), -4.0, 0.0), ((0.2, 0.4, 1.0), -0.5, 3.14))):
            lt = setkit.point_light(f"PSPatrol{k}", (x, -2.5, 1.5), energy=300, color=col, radius=0.3, coll=C)

            def fn(f, ld=lt.data, ph=ph):
                ld.energy = 60 + 400 * max(0.0, math.sin(f * 0.5 + ph)) ** 2
            ambient.add(fn)
            fn(1)
    return {}
