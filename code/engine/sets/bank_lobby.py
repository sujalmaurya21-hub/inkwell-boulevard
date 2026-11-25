# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Mr Miro
"""The lobby of our own bank, ZOLDORO SAVINGS (a made-up name): pink-and-cream marble floor, a teller line across the room
(y 7.3 - 7.8, x -0.5 .. 6) with glass windows, brass numbers and pens on chains, a velvet-rope queue with brass stanchions
in front of it, a writing island with deposit slips, marble columns, potted palms, a wall clock and the big round vault
door on the back wall (y = 12) behind a brass gate. Tall arched windows on the left wall (x = -6) let the sun in.
Room x in [-6, 6], y in [0, 12], ceiling 4.2. Made-up words only."""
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
MAIN = "queue_head"
SPOTS = {
    "queue_head": dict(loc=(-0.35, 6.1, 0.0), yaw=0.25, kind="stand"),
    "queue_mid": dict(loc=(2.6, 4.95, 0.0), yaw=-1.3, kind="stand"),
    "teller_window": dict(loc=(1.75, 6.95, 0.0), yaw=math.pi, kind="stand"),
    "teller_behind": dict(loc=(3.25, 8.4, 0.0), yaw=0.0, kind="stand"),
    "writing_desk": dict(loc=(-1.75, 3.0, 0.0), yaw=0.0, kind="stand"),
    "vault_door": dict(loc=(-2.6, 10.6, 0.0), yaw=0.35, kind="stand"),
    "bench_sit": dict(loc=(-5.45, 5.0, 0.46), yaw=-math.pi / 2, kind="sit"),
    "walk_in": dict(loc=(0.6, 0.5, 0.0), yaw=math.pi, kind="walk_in", to=(0.6, 3.0, 0.0)),
    "walk_out": dict(loc=(-0.35, 6.1, 0.0), yaw=-0.17, kind="walk_out", to=(0.6, 0.5, 0.0)),
}
CAMS = {
    "wide": ((1.25, 0.35, 2.3), (-0.4, 9.0, -2.0), 22),
    "medium": ((-0.4, 3.95, 1.42), (-0.35, 6.1, 0.98), 35),
    "close": ((0.05, 4.68, 1.36), (-0.35, 6.1, 1.0), 50),
}

FONT = "Bungee-Regular.ttf"
NAME = "ZOLDORO"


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

    def text(self, body, size, loc, mat, rot=(math.pi / 2, 0, 0), font=FONT, **kw):
        return self._p(geo.text(f"{self.name}_{self.n}", body, size=size, loc=loc, rot=rot, mat=mat, font=kit.font(font),
                                coll=self.C, **kw))


def _brass():
    return mats.flat("Brass", "#d9b25a", rough=0.28, metal=1.0)


def _paper(col="#fbf8f0"):
    return mats.flat(f"Paper_{col}", col, rough=0.85)


def _stanchion(name, loc, C):
    g = _G(name, loc, 0.0, C)
    b = _brass()
    g.cyl(0.17, 0.04, (0, 0, 0), b, segs=24)
    g.cyl(0.13, 0.03, (0, 0, 0.04), b, r2=0.04, segs=24)
    g.cyl(0.025, 0.95, (0, 0, 0.05), b, segs=12)
    g.sphere(0.045, (0, 0, 1.02), b, segs=16, rings=8)
    return g


def _rope(name, a, b, C, sag=0.12):
    vel = mats.pbr("Velvet", "cotton_jersey", tint="#b8243a", tint_amt=0.85, scale=0.3)
    (ax, ay), (bx, by) = a, b
    pts = []
    for t in (0.0, 0.25, 0.5, 0.75, 1.0):
        pts.append((ax + (bx - ax) * t, ay + (by - ay) * t, 0.93 - sag * 4 * t * (1 - t)))
    geo.tube(name, pts, 0.028, vel, C)
    for k, (x, y) in enumerate((a, b)):
        geo.sphere(f"{name}_hook{k}", 0.03, loc=(x + (bx - ax) * (0.04 if k == 0 else -0.04), y + (by - ay) * (0.04 if k == 0 else -0.04), 0.93),
                   mat=_brass(), coll=C, segs=10, rings=6)


def _pen_on_chain(name, loc, yaw, C):
    g = _G(name, loc, yaw, C)
    g.cyl(0.03, 0.02, (0, 0, 0), _brass(), segs=14)
    g.tube([(0, 0, 0.02), (0.06, -0.08, 0.005), (0.14, -0.1, 0.01)], 0.003, mats.flat("Chain", "#c9ced6", rough=0.3, metal=1.0))
    g.cyl(0.007, 0.15, (0.14, -0.1, 0.012), mats.flat("PenBlack", "#24222a", rough=0.3), rot=(0, math.pi / 2, 0.4), segs=8)
    return g


def _banker_lamp(name, loc, yaw, C, time):
    g = _G(name, loc, yaw, C)
    b = _brass()
    g.cyl(0.07, 0.02, (0, 0, 0), b, segs=16)
    g.cyl(0.012, 0.26, (0, 0, 0.02), b, segs=8)
    on = {"day": 0.4, "golden": 1.5, "night": 6.0}[time]
    g.box((0.3, 0.12, 0.08), (0, -0.04, 0.3), mats.flat("LampGreenGlass", "#1f7a55", rough=0.15, spec=0.8), bevel=0.04, segs=3)
    g.box((0.26, 0.09, 0.02), (0, -0.04, 0.255), mats.flat(f"LampGlow{time}", "#fff1cc", emission="#ffd99a", estr=on))
    return g


def build(sc, time="day"):
    C = geo.collection("Set")
    rnd = random.Random(17)
    night, golden = time == "night", time == "golden"
    W0, W1, D, H = -6.0, 6.0, 12.0, 4.2
    # ---------------------------------------------------------------- shell: marble floor, walls, coffered ceiling
    m_cream = mats.painted("MarbleCream", "#f2ebdf", var=0.1, scale=1.6, detail_scale=18, bump=0.02, rough=0.14, base2="#e3d6c3", spec=0.6)
    m_rose = mats.painted("MarbleRose", "#e9b9b4", var=0.12, scale=1.4, detail_scale=16, bump=0.02, rough=0.14, base2="#f6d7cf", spec=0.6)
    m_green = mats.painted("MarbleGreen", "#4f8f84", var=0.15, scale=1.4, detail_scale=16, bump=0.02, rough=0.14, base2="#7fb8aa", spec=0.6)
    geo.box("Floor", (12.4, 12.4, 0.1), (0, 6, -0.05), m_cream, coll=C)
    for i in range(-6, 6):                                                    # diagonal-feel checker: rose tiles
        for j in range(0, 12):
            if (i + j) % 2 == 0:
                geo.box(f"FTile{i}_{j}", (0.98, 0.98, 0.004), (i + 0.5, j + 0.5, 0.002), m_rose, coll=C)
    for nm, (x0, x1, y0, y1) in (("BorderA", (-6, 6, 0.0, 0.25)), ("BorderB", (-6, 6, 11.75, 12.0)), ("BorderL", (-6, -5.75, 0, 12)),
                                 ("BorderR", (5.75, 6, 0, 12))):
        geo.box(nm, (x1 - x0, y1 - y0, 0.006), ((x0 + x1) / 2, (y0 + y1) / 2, 0.003), m_green, coll=C)
    # the entry runner with the bank's sun-coin logo
    geo.box("Runner", (1.6, 3.0, 0.012), (0.8, 1.55, 0.008), mats.pbr("RunnerT", "rough_linen", tint="#2f6f64", tint_amt=0.8, scale=0.4),
            coll=C)
    for sx in (-0.74, 0.74):
        geo.box(f"RunnerB{sx}", (0.06, 3.0, 0.014), (0.8 + sx, 1.55, 0.009), _brass(), coll=C)
    geo.cyl("RunnerLogo", 0.4, 0.016, (0.8, 2.2, 0.0), mats.flat("LogoGold", "#e8c060", rough=0.4), segs=32, coll=C)
    geo.text("RunnerLogoT", "Z", size=0.45, loc=(0.8, 2.2, 0.02), rot=(0, 0, 0), mat=mats.flat("RunnerInk", "#2f6f64"), font=kit.font(FONT),
             coll=C)
    wall = mats.pbr(f"BankWall_{time}", "plastered_wall_04", tint="#f6e4d0" if not night else "#c4aeb4", tint_amt=0.75, scale=2.5)
    wains = mats.pbr("BankWains", "wood_planks", tint="#7a4a35", tint_amt=0.55, scale=1.0)
    trim = mats.painted("BankTrim", "#fbf6ec", var=0.03)

    def wall_x(x, nm, wins):
        edges = [0.0] + [v for w in wins for v in w] + [D]
        for k in range(0, len(edges), 2):
            a, b = edges[k], edges[k + 1]
            geo.box(f"{nm}u{k}", (0.2, b - a, H - 1.0), (x, (a + b) / 2, 1.0 + (H - 1.0) / 2), wall, coll=C)
            geo.box(f"{nm}l{k}", (0.2, b - a, 1.0), (x, (a + b) / 2, 0.5), wains, coll=C)
        for k, (a, b) in enumerate(wins):
            geo.box(f"{nm}wl{k}", (0.2, b - a, 1.0), (x, (a + b) / 2, 0.5), wains, coll=C)
            geo.box(f"{nm}wt{k}", (0.2, b - a, H - 3.4), (x, (a + b) / 2, 3.4 + (H - 3.4) / 2), wall, coll=C)
    wins = ((1.6, 3.4), (4.6, 6.4), (7.6, 9.4))
    wall_x(W0 - 0.1, "WallL", wins)
    wall_x(W1 + 0.1, "WallR", ())
    geo.box("WallBack", (12.4, 0.2, H - 1.0), (0, D + 0.1, 1.0 + (H - 1.0) / 2), wall, coll=C)
    geo.box("WallBackL", (12.4, 0.2, 1.0), (0, D + 0.1, 0.5), wains, coll=C)
    geo.box("WallFront", (12.4, 0.2, H), (0, -0.1, H / 2), wall, coll=C)
    for nm, size, loc in (("L", (0.08, D, 0.08), (W0 + 0.04, D / 2, 1.0)), ("R", (0.08, D, 0.08), (W1 - 0.04, D / 2, 1.0)),
                          ("B", (12.0, 0.08, 0.08), (0, D - 0.04, 1.0))):
        geo.box(f"Rail{nm}", size, loc, trim, coll=C)
        geo.box(f"Crown{nm}", (max(size[0] * 2, 0.16), max(size[1] * 2, 0.16), 0.2), (loc[0], loc[1], H - 0.1), trim, coll=C)
    geo.box("Ceiling", (12.4, 12.4, 0.12), (0, 6, H + 0.06), mats.painted(f"BankCeil_{time}", "#f6efe2" if not night else "#8f8aa6", var=0.04), coll=C)
    beam = mats.painted(f"BankBeam_{time}", "#efe3cc" if not night else "#9a90a4", var=0.04)
    for k in range(7):                                                         # coffers
        geo.box(f"CofX{k}", (0.25, 12.0, 0.3), (-6 + k * 2, 6, H - 0.15), beam, coll=C)
        geo.box(f"CofY{k}", (12.0, 0.25, 0.3), (0, k * 2, H - 0.15), beam, coll=C)
        geo.box(f"CofXg{k}", (0.27, 12.0, 0.03), (-6 + k * 2, 6, H - 0.3), _brass(), coll=C)
    # pendant globes in the coffers (lit always: day soft, night the main light)
    glob_e = {"day": 0.9, "golden": 1.1, "night": 1.8}[time]
    for i, x in enumerate((-3.0, 1.0, 5.0)):
        for j, y in enumerate((3.0, 7.0, 11.0)):
            if x > 4.0 and y > 10:
                continue
            geo.cyl(f"PendRod{i}{j}", 0.01, 1.1, (x, y, H - 1.25), _brass(), segs=6, coll=C)
            geo.sphere(f"Pend{i}{j}", 0.22, loc=(x, y, H - 1.35), mat=mats.flat(f"Globe{time}", "#fff8ea", emission="#fff0d6", estr=glob_e),
                       coll=C, segs=24, rings=12)
            geo.cyl(f"PendCap{i}{j}", 0.08, 0.06, (x, y, H - 1.17), _brass(), segs=16, coll=C)
    # ---------------------------------------------------------------- tall windows on the left wall (+ the street outside)
    frame = mats.painted("BankWinFrame", "#fbf6ec", var=0.03)
    for k, (a, b) in enumerate(wins):
        y = (a + b) / 2
        for z in (1.0, 3.4):
            geo.box(f"WinFr{k}{z}", (0.26, b - a + 0.14, 0.08), (W0 - 0.1, y, z), frame, coll=C)
        for yy in (a, y, b):
            geo.box(f"WinMul{k}{yy}", (0.24, 0.07, 2.4), (W0 - 0.1, yy, 2.2), frame, coll=C)
        for z in (1.8, 2.6):
            geo.box(f"WinTr{k}{z}", (0.22, b - a, 0.04), (W0 - 0.1, y, z), frame, coll=C)
        geo.box(f"WinSill{k}", (0.34, b - a + 0.2, 0.06), (W0 + 0.08, y, 1.0), mats.painted("SillMarble", "#f2ebdf", var=0.08), coll=C)
        for sx in (-1, 1):                                                   # heavy drapes, tied back
            geo.box(f"Drape{k}{sx}", (0.12, 0.32, 3.0), (W0 + 0.12, y + sx * ((b - a) / 2 + 0.12), 2.1),
                    mats.pbr("Drape", "cotton_jersey", tint="#2f6f64", tint_amt=0.8, scale=0.4), coll=C)
            geo.cyl(f"DrapeTie{k}{sx}", 0.07, 0.06, (W0 + 0.12, y + sx * ((b - a) / 2 + 0.12), 1.2), _brass(), segs=12, coll=C)
        geo.cyl(f"DrapeRod{k}", 0.025, b - a + 1.0, (W0 + 0.15, a - 0.5, 3.6), _brass(), rot=(-math.pi / 2, 0, 0), segs=10, coll=C)
    geo.box("OutGround", (30, 40, 0.1), (-21, 6, -0.06), mats.pbr("OutWalk", "concrete_pavement", tint="#e3d0c0", tint_amt=0.45, scale=2.4),
            coll=C)
    for k, y in enumerate((0.5, 6.0, 11.5)):
        kit.palm(f"OutPalm{k}", (-9.0, y, 0.0), h=rnd.uniform(6.0, 7.5), lean=(-0.4, 0.2), seed=80 + k, coll=C)
    kit.hedge("OutHedge", (-6.9, 6.0, 0.0), (1.0, 12.0, 0.8), coll=C, seed=12)
    kit.car("OutCar", (-12.5, 9.0, 0.0), math.pi / 2, "#c8b6f0", "sedan", C)
    geo.box("OutBldg", (6, 9, 10), (-22, -9, 5), mats.facade("Far_#f7d9c4", "#f7d9c4"), coll=C)
    kit.lamp_post("OutLamp", (-7.6, 3.0, 0.0), h=4.6, coll=C, arm=0.8, yaw=0.0)
    # ---------------------------------------------------------------- marble columns
    for k, (x, y) in enumerate(((-4.0, 7.0), (-4.0, 4.0), (5.2, 2.4))):
        geo.box(f"ColBase{k}", (0.8, 0.8, 0.3), (x, y, 0.15), m_green, coll=C)
        geo.cyl(f"Col{k}", 0.3, H - 0.8, (x, y, 0.3), m_cream, segs=32, coll=C)
        for f in range(12):                                                  # flutes
            a = f * math.pi / 6
            geo.box(f"ColFl{k}_{f}", (0.03, 0.03, H - 1.0), (x + 0.3 * math.cos(a), y + 0.3 * math.sin(a), (H - 0.5) / 2 + 0.2),
                    mats.painted("ColFlute", "#e3d6c3", var=0.05), rot=(0, 0, a), coll=C)
        geo.box(f"ColCap{k}", (0.8, 0.8, 0.25), (x, y, H - 0.42), m_cream, bevel=0.03, coll=C)
        geo.box(f"ColCapB{k}", (0.84, 0.84, 0.05), (x, y, H - 0.56), _brass(), coll=C)
    # ---------------------------------------------------------------- the teller line (across the room)
    X0, X1, YT = -0.5, 6.0, 7.55
    wood = mats.pbr("TellerWood", "wood_planks", tint="#8a5238", tint_amt=0.5, scale=0.9)
    geo.box("TellerFront", (X1 - X0, 0.5, 1.1), ((X0 + X1) / 2, YT, 0.55), wood, coll=C)
    for k in range(int((X1 - X0) / 0.75)):                                   # raised panels
        geo.box(f"TPanel{k}", (0.6, 0.03, 0.7), (X0 + 0.4 + k * 0.75, YT - 0.26, 0.55), mats.pbr("TellerPanel", "wood_planks", tint="#a46a48",
                tint_amt=0.5, scale=0.9), bevel=0.02, coll=C)
    geo.box("TellerKick", (X1 - X0, 0.06, 0.12), ((X0 + X1) / 2, YT - 0.26, 0.06), m_green, coll=C)
    geo.box("TellerTop", (X1 - X0 + 0.1, 0.7, 0.06), ((X0 + X1) / 2, YT, 1.13), m_green, bevel=0.01, coll=C)
    geo.box("TellerEnd", (0.3, 0.5, 2.6), (X0 - 0.15, YT, 1.3), wood, coll=C)
    glass = mats.flat("TellerGlass", "#cfe8ec", rough=0.03, alpha=0.16, spec=0.9)
    centers = [X0 + 0.8 + k * 1.6 for k in range(4)]
    for k, cx in enumerate(centers):
        geo.box(f"TGlass{k}", (1.4, 0.02, 1.25), (cx, YT + 0.05, 1.8), glass, coll=C)
        geo.box(f"TSlot{k}", (0.5, 0.05, 0.1), (cx, YT + 0.05, 1.21), mats.flat("SlotDark", "#3a2f2a", rough=0.5), coll=C)
        geo.cyl(f"TVoice{k}", 0.08, 0.025, (cx, YT + 0.04, 1.65), _brass(), rot=(math.pi / 2, 0, 0), origin="center", segs=20, coll=C)
        for xx in (cx - 0.8, cx + 0.8):
            geo.box(f"TPost{k}{xx:.1f}", (0.08, 0.1, 1.4), (xx, YT + 0.05, 1.85), _brass(), coll=C)
        geo.box(f"TArch{k}", (1.6, 0.1, 0.1), (cx, YT + 0.05, 2.5), _brass(), coll=C)
        geo.box(f"TNumBox{k}", (0.36, 0.08, 0.3), (cx, YT + 0.02, 2.72), mats.flat("NumBox", "#2f6f64", rough=0.4), coll=C)
        geo.text(f"TNum{k}", str(k + 1), size=0.2, loc=(cx, YT - 0.03, 2.72), mat=mats.flat(f"NumGlow{time}", "#ffe7a8", emission="#ffd76a",
                 estr=0.6 if not night else 3.0), font=kit.font(FONT), coll=C)
        _pen_on_chain(f"Pen{k}", (cx - 0.45, YT - 0.2, 1.16), 0.3, C)
        geo.box(f"Slip{k}", (0.15, 0.22, 0.004), (cx + 0.4, YT - 0.18, 1.162), _paper(("#fbf8f0", "#d8f0e8", "#ffe9d6", "#fbf8f0")[k]),
                rot=(0, 0, 0.3 - 0.2 * k), coll=C)
        _banker_lamp(f"TLamp{k}", (cx + 0.5, YT + 0.35, 1.16), math.pi, C, time)
    for k in range(4):                                                        # NEXT TELLER plates on the counter
        if k in (1, 3):
            continue
        kit.sign_board(f"NextPlate{k}", (centers[k] - 0.15, YT - 0.25, 1.16), ["NEXT TELLER", "PLEASE"], w=0.5, h=0.18, bg="#2f6f64",
                       fg="#f6e2a8", coll=C, posts=False, sizes=[0.045, 0.04])
    geo.box("CloseSign", (0.42, 0.04, 0.16), (centers[3] - 0.1, YT - 0.25, 1.24), mats.flat("CloseSign", "#e2424f", rough=0.5), coll=C)
    geo.text("CloseSignT", "BACK IN 5", size=0.05, loc=(centers[3] - 0.1, YT - 0.275, 1.24), mat=mats.flat("Ink_#fbf6ee", "#fbf6ee"),
             font=kit.font(FONT), coll=C)
    # the fascia above the tellers with the bank's name in gold letters
    geo.box("Fascia", (X1 - X0 + 0.3, 0.3, 0.9), ((X0 + X1) / 2, YT + 0.05, 3.15), wood, coll=C)
    geo.box("FasciaTrim", (X1 - X0 + 0.34, 0.34, 0.06), ((X0 + X1) / 2, YT + 0.05, 3.62), _brass(), coll=C)
    geo.box("FasciaTrimB", (X1 - X0 + 0.34, 0.34, 0.06), ((X0 + X1) / 2, YT + 0.05, 2.7), _brass(), coll=C)
    geo.text("BankName", f"{NAME} SAVINGS", size=0.4, loc=((X0 + X1) / 2, YT - 0.12, 3.12), mat=mats.flat("GoldLetters", "#f0c868", rough=0.25,
             metal=1.0, emission="#ffcf6a", estr=0.0 if not night else 0.8), extrude=0.02, font=kit.font(FONT), coll=C)
    # behind the counter: tellers' desks, cash drawers, a counting machine, money sacks, a safe-deposit wall
    for k, cx in enumerate(centers):
        geo.box(f"TDesk{k}", (1.2, 0.6, 0.05), (cx, YT + 0.6, 0.85), wood, coll=C)
        geo.box(f"TDrawer{k}", (0.5, 0.45, 0.12), (cx - 0.2, YT + 0.6, 0.94), mats.flat("DrawerSteel", "#9aa6b0", rough=0.35, metal=0.6),
                coll=C)
        for b_ in range(4):
            geo.box(f"TBills{k}{b_}", (0.08, 0.15, 0.02), (cx - 0.35 + b_ * 0.1, YT + 0.55, 1.01), mats.flat("BillGreen", "#8fcf8a"),
                    coll=C)
        geo.box(f"TCounter{k}", (0.3, 0.3, 0.22), (cx + 0.35, YT + 0.65, 0.98), mats.flat("Counter", "#e9e2d0", rough=0.4), bevel=0.03,
                coll=C)
        geo.cyl(f"TStool{k}", 0.2, 0.08, (cx, YT + 1.3, 0.7), mats.pbr("StoolLeather", "leather_white", tint="#2f6f64", tint_amt=0.7,
                scale=0.4), segs=20, coll=C)
        geo.cyl(f"TStoolP{k}", 0.03, 0.7, (cx, YT + 1.3, 0.0), _brass(), segs=10, coll=C)
    sack = mats.pbr("Sack", "rough_linen", tint="#d8c49a", tint_amt=0.6, scale=0.4)
    for k, (x, y) in enumerate(((5.2, 9.1), (5.5, 9.4), (4.9, 9.5))):
        geo.sphere(f"Sack{k}", 0.25, loc=(x, y, 0.25), mat=sack, scale=(1, 1, 1.15), coll=C)
        geo.cyl(f"SackTie{k}", 0.06, 0.12, (x, y, 0.5), sack, segs=10, coll=C)
        geo.text(f"SackT{k}", "$", size=0.2, loc=(x, y - 0.25, 0.27), mat=mats.flat("SackInk", "#2f6f64"), font=kit.font(FONT), coll=C)
    sdb = mats.flat("SDBox", "#b9a37a", rough=0.3, metal=0.8)
    for i in range(12):                                                       # safe-deposit boxes on the back wall
        for j in range(7):
            x, z = 0.6 + i * 0.42, 0.5 + j * 0.34
            geo.box(f"SDB{i}_{j}", (0.38, 0.05, 0.3), (x, D - 0.03, z), sdb, bevel=0.008, coll=C)
            geo.box(f"SDBk{i}_{j}", (0.05, 0.02, 0.03), (x + 0.1, D - 0.065, z), mats.flat("SDKey", "#4a3a28"), coll=C)
    geo.box("SDBFrame", (5.2, 0.06, 2.6), (2.91, D - 0.01, 1.48), mats.flat("SDFrame", "#5a4a36", rough=0.4), coll=C)
    # ---------------------------------------------------------------- the vault (back wall, left) behind a brass gate
    VX, VZ = -3.0, 1.75
    vm = mats.flat("VaultSteel", "#b9c0c8", rough=0.25, metal=1.0)
    vd = mats.flat("VaultDark", "#6f7680", rough=0.35, metal=0.9)
    geo.box("VaultSurround", (3.8, 0.3, 3.6), (VX, D - 0.05, 1.8), mats.painted("VaultStone", "#d9cdb8", var=0.05), coll=C)
    geo.cyl("VaultRing", 1.55, 0.25, (VX, D - 0.2, VZ), vd, rot=(math.pi / 2, 0, 0), origin="center", segs=64, coll=C)
    geo.cyl("VaultDoor", 1.4, 0.35, (VX, D - 0.38, VZ), vm, rot=(math.pi / 2, 0, 0), origin="center", segs=64, coll=C)
    for r_ in (1.15, 0.85):
        geo.cyl(f"VaultGroove{r_}", r_, 0.36, (VX, D - 0.385, VZ), vd if r_ < 1 else vm, rot=(math.pi / 2, 0, 0), origin="center", segs=64,
                coll=C)
    geo.cyl("VaultFace", 0.8, 0.37, (VX, D - 0.39, VZ), vm, rot=(math.pi / 2, 0, 0), origin="center", segs=64, coll=C)
    for k in range(12):                                                       # locking bolts round the rim
        a = k * math.pi / 6
        geo.cyl(f"VaultBolt{k}", 0.07, 0.4, (VX + 1.28 * math.cos(a), D - 0.4, VZ + 1.28 * math.sin(a)), vd, rot=(math.pi / 2, 0, 0),
                origin="center", segs=16, coll=C)
    geo.cyl("VaultHub", 0.18, 0.2, (VX, D - 0.6, VZ), _brass(), rot=(math.pi / 2, 0, 0), origin="center", segs=24, coll=C)
    for k in range(3):                                                        # the big spoked wheel
        a = k * math.pi / 3 + 0.3
        geo.box(f"VaultSpoke{k}", (1.2, 0.05, 0.06), (VX, D - 0.66, VZ), _brass(), rot=(0, a, 0), coll=C)
        for s_ in (-1, 1):
            geo.sphere(f"VaultKnob{k}{s_}", 0.06, loc=(VX + s_ * 0.6 * math.cos(a), D - 0.66, VZ - s_ * 0.6 * math.sin(a)), mat=_brass(), coll=C)
    geo.cyl("VaultDial", 0.12, 0.05, (VX + 0.45, D - 0.6, VZ + 0.45), mats.flat("Dial", "#2a2a30", rough=0.3), rot=(math.pi / 2, 0, 0),
            origin="center", segs=24, coll=C)
    for s_ in (-1, 1):
        geo.box(f"VaultHinge{s_}", (0.35, 0.3, 0.4), (VX + 1.55, D - 0.35, VZ + s_ * 0.75), vd, bevel=0.04, coll=C)
    kit.sign_board("VaultSign", (VX, D - 0.25, 3.45), ["VAULT"], w=1.4, h=0.32, bg="#2f6f64", fg="#f0c868", coll=C, posts=False,
                   sizes=[0.2])
    # the brass gate between the lobby and the vault alcove + a guard's stool
    for k in range(int((X0 - W0) / 0.2)):
        x = W0 + 0.1 + k * 0.2
        if -2.6 < x < -1.4:
            continue
        geo.cyl(f"GateBar{k}", 0.015, 1.1, (x, YT, 0.0), _brass(), segs=8, coll=C)
        geo.sphere(f"GateFin{k}", 0.03, loc=(x, YT, 1.12), mat=_brass(), coll=C, segs=8, rings=6)
    for z in (0.12, 1.0):
        geo.box(f"GateRail{z}", (X0 - W0, 0.04, 0.04), ((X0 + W0) / 2, YT, z), _brass(), coll=C)
    _stanchion("GateStanA", (-2.6, YT - 0.2, 0.0), C)
    _stanchion("GateStanB", (-1.4, YT - 0.2, 0.0), C)
    _rope("GateRope", (-2.6, YT - 0.2), (-1.4, YT - 0.2), C)
    kit.sign_board("GateSign", (-2.0, YT - 0.25, 0.75), ["STAFF ONLY"], w=0.5, h=0.14, bg="#fbf6ee", fg="#b8243a", coll=C, posts=False,
                   sizes=[0.06])
    # the wall clock above the vault surround
    cg = _G("Clock", (VX + 2.5, D - 0.03, 3.45), 0.0, C)
    cg.cyl(0.34, 0.06, (0, 0, 0), _brass(), rot=(math.pi / 2, 0, 0), origin="center", segs=40)
    cg.cyl(0.3, 0.065, (0, 0, 0), mats.flat("ClockFace", "#fbf8f0", rough=0.4), rot=(math.pi / 2, 0, 0), origin="center", segs=40)
    for h in range(12):
        a = h * math.pi / 6
        cg.box((0.02, 0.01, 0.06), (0.25 * math.sin(a), -0.04, 0.25 * math.cos(a)), mats.flat("ClockTick", "#2a2530"), rot=(0, a, 0))
    cg.box((0.02, 0.01, 0.16), (0.04, -0.045, 0.06), mats.flat("ClockTick", "#2a2530"), rot=(0, 0.7, 0))
    cg.box((0.014, 0.01, 0.24), (-0.07, -0.05, -0.06), mats.flat("ClockTick", "#2a2530"), rot=(0, 2.3, 0))
    # ---------------------------------------------------------------- the velvet-rope queue (serpentine, 3 lanes)
    posts = {}
    for r, y in enumerate((3.4, 4.5, 5.6, 6.6)):
        for c, x in enumerate((0.3, 1.6, 2.9, 4.2)):
            if r == 3 and c == 0:
                continue
            posts[(r, c)] = (x, y)
            _stanchion(f"Stan{r}{c}", (x, y, 0.0), C)
    for r in range(4):
        for c in range(3):
            if (r, c) in posts and (r, c + 1) in posts:
                _rope(f"Rope{r}{c}", posts[(r, c)], posts[(r, c + 1)], C)
    _rope("RopeTurnA", posts[(1, 0)], posts[(2, 0)], C)          # the lanes zig-zag: open ends alternate
    _rope("RopeTurnB", posts[(0, 3)], posts[(1, 3)], C)
    _rope("RopeTurnC", posts[(2, 3)], posts[(3, 3)], C)
    # the PLEASE WAIT HERE board sits in a brass frame on top of the first stanchion (post 2,0), on a short stem
    qx, qy = posts[(2, 0)]
    geo.cyl("QueueSignStem", 0.02, 0.16, (qx, qy, 1.0), _brass(), segs=10, coll=C)
    geo.box("QueueSignFrame", (0.7, 0.05, 0.38), (qx, qy, 1.16 + 0.19), _brass(), coll=C)
    kit.sign_board("QueueSign", (qx, qy - 0.03, 1.19), ["PLEASE WAIT", "HERE"], w=0.62, h=0.3, bg="#2f6f64", fg="#f0c868", coll=C,
                   posts=False, sizes=[0.085, 0.085])
    # ---------------------------------------------------------------- writing island with deposit slips and pens on chains
    g = _G("Island", (-1.75, 3.6, 0.0), 0.0, C)
    g.box((1.6, 0.7, 0.95), (0, 0, 0.475), wood)
    g.box((1.7, 0.8, 0.06), (0, 0, 0.98), m_green, bevel=0.01)
    g.box((1.4, 0.03, 0.12), (0, 0.15, 1.07), _brass())
    for k in range(4):
        g.box((0.14, 0.2, 0.05), (-0.55 + k * 0.36, 0.25, 1.1), mats.flat(f"SlipBin{k}", ("#fbf8f0", "#d8f0e8", "#ffe9d6", "#e9d4ec")[k]))
    for k, x in enumerate((-0.5, 0.0, 0.5)):
        _pen_on_chain(f"IslandPen{k}", (x, -0.2, 1.01), -0.3 + 0.3 * k, C).root.parent = g.root
    for k in range(3):
        g.box((0.15, 0.22, 0.003), (-0.3 + 0.35 * k, -0.15, 1.013), _paper(("#fbf8f0", "#d8f0e8", "#ffe9d6")[k]), rot=(0, 0, 0.2 * k - 0.2))
    kit.sign_board("IslandSign", (-1.75, 3.15, 1.0), ["DEPOSIT SLIPS"], w=0.8, h=0.14, bg="#2f6f64", fg="#f0c868", coll=C, posts=False,
                   sizes=[0.065])
    gold = mats.flat("DecalGold", "#e8c060", rough=0.5)
    geo.text("NextDecal", "NEXT", size=0.42, loc=(-0.35, 5.25, 0.004), rot=(0, 0, 0), mat=gold, font=kit.font(FONT), coll=C)
    for sx in (-0.13, 0.13):                                                  # two footprint decals: a sole, a heel and five toes
        fx, fy = -0.35 + sx, 5.72
        sole = geo.cyl(f"FootSole{sx}", 0.06, 0.003, (fx, fy, 0.002), gold, segs=16, coll=C)
        sole.scale = (1.0, 1.7, 1.0)
        geo.cyl(f"FootHeel{sx}", 0.045, 0.003, (fx, fy - 0.14, 0.002), gold, segs=14, coll=C)
        for t in range(5):
            geo.cyl(f"FootToe{sx}{t}", 0.018 - 0.002 * t, 0.003, (fx + (t - 2) * 0.026 * (1 if sx > 0 else -1), fy + 0.12 - abs(t - 1) * 0.008, 0.002),
                    gold, segs=10, coll=C)
    # close-up dressing at teller window 1: a nameplate, a cash stack, a brochure stand by the vault gate
    kit.sign_board("NamePlate", (0.05, YT - 0.25, 1.16), ["TELLER: BEV"], w=0.42, h=0.11, bg="#2a2530", fg="#f0c868", coll=C, posts=False,
                   sizes=[0.05])
    cs = props.cash_stack("CashStack", coll=C, n=12)
    cs.location = (0.55, YT - 0.05, 1.165)
    cs.rotation_euler = (0, 0, 0.4)
    bs = _G("BrochStand", (-1.1, YT - 1.0, 0.0), 0.3, C)
    bs.cyl(0.02, 1.2, (0, 0.05, 0), _brass(), segs=8)
    bs.cyl(0.18, 0.02, (0, 0.05, 0), _brass(), segs=16)
    for k in range(3):
        col = ("#ff8fa3", "#7fd3ff", "#ffd05a")[k]
        bs.box((0.22, 0.03, 0.3), (-0.12 + 0.12 * k, 0.0, 0.9 + 0.06 * (k % 2)), mats.flat(f"Broch_{col}", col, rough=0.6), rot=(0.2, 0, 0))
    # ---------------------------------------------------------------- dressing: palms in urns, a bench, brochures, an ATM-like
    for k, (x, y, sc_) in enumerate(((-0.6, 7.0, 1.6), (-5.3, 0.9, 1.7), (5.4, 6.4, 1.6), (2.15, 2.6, 1.5))):
        geo.cyl(f"Plinth{k}", 0.34, 0.28, (x, y, 0.0), m_green, segs=24, coll=C)
        geo.cyl(f"PlinthRim{k}", 0.36, 0.03, (x, y, 0.28), _brass(), segs=24, coll=C)
        props.cc0(("potted_plant_02", "potted_plant_01", "potted_plant_02", "potted_plant_01")[k], (x, y, 0.31), scale=sc_, coll=C)
    g = _G("Bench", (-5.55, 5.0, 0.0), -math.pi / 2, C)
    g.box((1.8, 0.5, 0.08), (0, 0, 0.44), mats.pbr("BenchLeather", "leather_white", tint="#2f6f64", tint_amt=0.75, scale=0.4), bevel=0.03)
    g.box((1.8, 0.1, 0.5), (0, 0.25, 0.72), mats.pbr("BenchLeather", "leather_white", tint="#2f6f64", tint_amt=0.75, scale=0.4), bevel=0.03)
    for sx in (-0.85, 0.85):
        g.box((0.08, 0.5, 0.4), (sx, 0, 0.2), wood)
    rack = _G("Brochures", (-5.85, 8.6, 0.9), -math.pi / 2, C)                # a brochure rack (our own leaflets)
    rack.box((0.8, 0.1, 1.0), (0, 0, 0.5), wood)
    for k in range(6):
        col = ("#ff8fa3", "#7fd3ff", "#ffd05a", "#c8f07a", "#e9d4ec", "#ff9b6a")[k]
        rack.box((0.22, 0.03, 0.28), (-0.25 + (k % 3) * 0.25, -0.08, 0.25 + (k // 3) * 0.45), mats.flat(f"Broch_{col}", col, rough=0.6),
                 rot=(0.15, 0, 0))
    atm = _G("CashBox", (W1 - 0.35, 4.6, 0.0), math.pi / 2, C)               # a cash machine (generic, our word)
    atm.box((0.8, 0.6, 1.7), (0, 0, 0.85), mats.painted("ATMBody", "#2f6f64", var=0.04, rough=0.4))
    atm.box((0.5, 0.03, 0.35), (0, -0.31, 1.25), mats.flat(f"ATMScr{time}", "#1d2b2a", emission="#8ff0d0", estr=1.0 if not night else 3.0))
    atm.box((0.4, 0.15, 0.2), (0, -0.35, 0.95), mats.flat("ATMKeys", "#c9ced6", metal=0.6, rough=0.3), rot=(0.5, 0, 0))
    atm.box((0.3, 0.03, 0.04), (0, -0.32, 0.75), mats.flat("SlotDark", "#3a2f2a"))
    atm.text("CASH", 0.12, (0, -0.315, 1.55), mats.flat("GoldLetters2", "#f0c868"))
    geo.sphere("CamDome", 0.13, loc=(4.5, 1.0, H - 0.31), mat=mats.flat("DomeBlack", "#18181c", rough=0.1, spec=0.9), coll=C, scale=(1, 1, 0.6))
    geo.sphere("CamDome2", 0.13, loc=(-3.0, 9.0, H - 0.31), mat=mats.flat("DomeBlack", "#18181c", rough=0.1, spec=0.9), coll=C,
               scale=(1, 1, 0.6))
    # rates board + framed posters (our words)
    rb = _G("Rates", (W1 - 0.03, 9.6, 2.0), math.pi / 2, C)
    rb.box((1.6, 0.05, 1.0), (0, 0, 0), mats.flat("RatesBoard", "#24222a", rough=0.5))
    rb.box((1.7, 0.06, 1.1), (0, 0.01, 0), _brass())
    for k, line in enumerate(("TODAY", "SAVE  2.5", "LOAN  4.1", "CDS   3.3")):
        rb.text(line, 0.1, (0, -0.04, 0.33 - k * 0.2), mats.flat(f"RateTxt{k}", "#ffd76a" if k else "#fbf6ee", emission="#ffd76a" if k else None,
                estr=1.0 if k else 0.0))
    for k, (y, lines, bg, fg) in enumerate(((2.4, ["SAVE FOR", "A SUNNY", "DAY"], "#ffd05a", "#2f6f64"),
                                            (6.4, ["TINY LOANS", "BIG SMILES"], "#ff8fa3", "#fbf6ee"))):
        pg = _G(f"Poster{k}", (W1 - 0.03, y, 1.95), math.pi / 2, C)
        pg.box((0.9, 0.05, 1.2), (0, 0.01, 0), _brass())
        pg.box((0.8, 0.055, 1.1), (0, 0, 0), mats.flat(f"PostBg_{bg}", bg, rough=0.7))
        pg.sphere(0.18, (0.0, -0.03, 0.25), mats.flat("PostSun", "#fff6ea" if k == 0 else "#ffd05a"), scale=(1, 0.2, 1))
        for i, t in enumerate(lines):
            pg.text(t, 0.09, (0, -0.035, -0.08 - i * 0.13), mats.flat(f"PostInk_{fg}", fg))
    # a guard's podium near the entrance + a wet floor A-frame and a rope-line spare post
    pod = _G("Podium", (-0.35, 2.0, 0.0), 0.35, C)
    pod.box((0.6, 0.45, 1.05), (0, 0, 0.525), wood, bevel=0.02)
    pod.box((0.7, 0.5, 0.05), (0, 0.02, 1.07), m_green, rot=(-0.15, 0, 0))
    pod.box((0.25, 0.32, 0.01), (0.05, -0.02, 1.1), _paper(), rot=(-0.15, 0, 0))
    pod.text("WELCOME", 0.07, (0, -0.235, 0.8), mats.flat("GoldLetters3", "#f0c868"))
    pod.cyl(0.05, 0.11, (-0.2, 0.1, 1.09), mats.flat("Mug_#ff6f91", "#ff6f91", rough=0.35), segs=14)
    # ---------------------------------------------------------------- light
    fill = bpy.data.lights.new("BankFill", "AREA")
    fill.energy = {"day": 750, "golden": 160, "night": 30}[time]
    fill.size, fill.size_y = 10, 10
    fill.color = {"day": (1.0, 0.97, 0.92), "golden": (1.0, 0.82, 0.66), "night": (0.75, 0.8, 1.0)}[time]
    fill.use_shadow = False
    fo = bpy.data.objects.new("BankFill", fill)
    fo.location = (0, 6, H - 0.35)
    C.objects.link(fo)
    for i, x in enumerate((-3.0, 1.0, 5.0)):                                  # the pendants as real lights
        for j, y in enumerate((3.0, 7.0)):
            lt = setkit.point_light(f"PendL{i}{j}", (x, y, H - 1.6), energy={"day": 60, "golden": 70, "night": 35}[time],
                                    color=(1.0, 0.86, 0.66), radius=0.22, coll=C)
            lt.data.use_shadow = (i + j) % 2 == 0
    for k, cx in enumerate(centers):                                          # banker lamps pool light on the counter
        if time != "day":
            setkit.point_light(f"TLampL{k}", (cx + 0.5, YT + 0.25, 1.35), energy={"golden": 20, "night": 70}[time], color=(1.0, 0.78, 0.5),
                               radius=0.05, coll=C).data.use_shadow = False
    if golden:
        air = geo.box("BankAir", (11.8, 11.8, H - 0.4), (0, 6, H / 2), mats.air_volume("BankAirM", 0.006, color="#ffe2c0"), coll=C)
        air.hide_viewport = True
        bpy.context.scene.eevee.volumetric_end = 30.0
        for k, (a_, b_) in enumerate(wins):                     # the low sun through the tall windows, across the marble
            sp = bpy.data.lights.new(f"WinSun{k}", "SPOT")
            sp.energy, sp.color, sp.spot_size, sp.spot_blend, sp.shadow_soft_size = 9000, (1.0, 0.64, 0.36), 0.6, 0.12, 0.02
            sp.volume_factor = 3.0
            so = bpy.data.objects.new(f"WinSun{k}", sp)
            so.location = (W0 - 3.0, (a_ + b_) / 2 - 1.0, 2.9)
            C.objects.link(so)
            core.look_at(so, (2.4, (a_ + b_) / 2 + 1.0, 0.0))
    if night:
        setkit.point_light("VaultLight", (VX, D - 1.6, 3.6), energy=260, color=(0.8, 0.9, 1.0), radius=0.3, coll=C)
        setkit.point_light("SecRed", (4.5, 1.2, H - 0.5), energy=30, color=(1.0, 0.2, 0.2), radius=0.1, coll=C).data.use_shadow = False
        for k, (a, b) in enumerate(wins):
            setkit.point_light(f"WinBlue{k}", (W0 - 1.2, (a + b) / 2, 2.4), energy=220, color=(0.45, 0.55, 1.0), radius=0.8,
                               coll=C).data.use_shadow = False
        setkit.point_light("OutLampL", (-6.8, 3.0, 4.3), energy=500, color=(1.0, 0.72, 0.42), radius=0.2, coll=C)
    return {}
