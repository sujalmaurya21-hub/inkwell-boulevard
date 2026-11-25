# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Mr Miro
"""More signature props (held), same convention as libprops/props: the grip at the origin of a root empty, forward
is -Y, toon materials + the thin prop outline. Our own designs, made-up words only."""
import math

import geo
import kit
import mats
from libprops import _fin, _m


def _root(name, coll):
    return geo.empty(name, (0, 0, 0), coll)


def keys_ring(name, coll=None):
    r = _root(name, coll)
    ring = geo.tube(f"{name}_ring", [(0.05 * math.cos(a), 0, -0.05 + 0.05 * math.sin(a)) for a in [i / 16 * 2 * math.pi for i in range(16)]],
                    0.006, _m(f"{name}_rm", "#c9ccd3", gloss=0.9), coll, cyclic=True)
    ps = [geo.box(f"{name}_k{k}", (0.012, 0.004, 0.06), (0.03 * math.cos(k * 1.2), 0, -0.11 + 0.01 * k),
                  _m(f"{name}_km", ("#f0c14a", "#c9ccd3", "#e2424f")[k % 3], gloss=0.8), rot=(0, k * 0.4, 0), coll=coll) for k in range(5)]
    _fin(r, ps)
    ring.parent = r
    return r


def clipboard(name, coll=None):
    r = _root(name, coll)
    ps = [geo.box(f"{name}_b", (0.2, 0.012, 0.28), (0, -0.02, 0.06), _m(f"{name}_bm", "#b98a5a"), coll=coll),
          geo.box(f"{name}_p", (0.17, 0.006, 0.22), (0, -0.03, 0.04), _m(f"{name}_pm", "#fbf8f1"), coll=coll),
          geo.box(f"{name}_c", (0.08, 0.02, 0.03), (0, -0.03, 0.19), _m(f"{name}_cm", "#c9ccd3", gloss=0.9), coll=coll)]
    return _fin(r, ps)


def wrench(name, coll=None):
    """An open-end wrench: a red grip, a steel shank, a C-shaped jaw (a round head read as a spoon)."""
    r = _root(name, coll)
    st = _m(f"{name}_s", "#c9ccd3", gloss=0.9)
    ps = [geo.box(f"{name}_h", (0.035, 0.02, 0.3), (0, 0, 0.14), st, bevel=0.008, coll=coll),
          geo.box(f"{name}_g", (0.045, 0.03, 0.14), (0, 0, -0.03), _m(f"{name}_gm", "#e2424f"), bevel=0.01, coll=coll),
          geo.box(f"{name}_jaw", (0.1, 0.022, 0.04), (0, 0, 0.3), st, bevel=0.008, coll=coll)]
    for sx in (-1, 1):
        ps.append(geo.box(f"{name}_prong{sx}", (0.025, 0.022, 0.07), (sx * 0.037, 0, 0.35), st, bevel=0.006, rot=(0, sx * 0.25, 0),
                          coll=coll))
    return _fin(r, ps)

def helmet_held(name, coll=None, color="#fbf8f1"):
    """A racing helmet carried by the chin strap below the hand: white with an orange stripe and a wide dark visor."""
    r = _root(name, coll)
    ps = [geo.sphere(f"{name}_h", 0.15, (0.0, -0.06, -0.2), _m(f"{name}_hm", color, gloss=0.8), segs=24, rings=14, coll=coll),
          geo.box(f"{name}_v", (0.24, 0.02, 0.08), (0.0, -0.2, -0.19), _m(f"{name}_vm", "#2a3a4a", gloss=0.9), coll=coll),
          geo.box(f"{name}_s", (0.06, 0.32, 0.02), (0.0, -0.06, -0.035), _m(f"{name}_sm", "#ff7a3a"), coll=coll)]
    ps[0].scale = (1.0, 1.15, 0.92)
    strap = geo.tube(f"{name}_strap", [(0, -0.06, -0.33), (0, -0.04, -0.1), (0, -0.02, 0.0)], 0.006, _m(f"{name}_stm", "#2a2530"), coll)
    _fin(r, ps)
    strap.parent = r
    return r

def tattoo_machine(name, coll=None):
    """A coil tattoo machine: a red frame with two chrome coils on top, a grip tube and a needle (a plain tube read as a mic)."""
    r = _root(name, coll)
    dk = _m(f"{name}_d", "#2a2a30", gloss=0.6)
    ch = _m(f"{name}_c", "#c9ccd3", gloss=0.9)
    ps = [geo.cyl(f"{name}_g", 0.016, 0.1, (0, 0, -0.06), ch, segs=12, coll=coll),
          geo.box(f"{name}_f", (0.03, 0.09, 0.05), (0, -0.03, 0.06), _m(f"{name}_fm", "#e2424f", gloss=0.6), bevel=0.008, coll=coll),
          geo.cyl(f"{name}_n", 0.003, 0.05, (0, 0, -0.1), dk, segs=6, coll=coll)]
    for k, y in enumerate((-0.05, -0.0)):
        ps.append(geo.cyl(f"{name}_coil{k}", 0.014, 0.05, (0, y, 0.085), ch, segs=12, coll=coll))
    cord = geo.tube(f"{name}_cord", [(0, 0.02, 0.1), (0.05, 0.1, 0.05), (0.08, 0.15, -0.15)], 0.004, dk, coll)
    _fin(r, ps)
    cord.parent = r
    return r

def shoe_boxes(name, coll=None):
    r = _root(name, coll)
    cols = ("#ff7a3a", "#2a2a30", "#5ec8c0")
    ps = []
    for k in range(3):
        ps.append(geo.box(f"{name}_b{k}", (0.3, 0.2, 0.11), (0.02 * (k % 2), -0.1, 0.06 + 0.115 * k), _m(f"{name}_m{k}", cols[k]),
                          bevel=0.01, coll=coll))
        ps.append(geo.box(f"{name}_l{k}", (0.31, 0.205, 0.025), (0.02 * (k % 2), -0.1, 0.1 + 0.115 * k), _m(f"{name}_lm", "#fbf6ee"),
                          coll=coll))
    return _fin(r, ps)


def bmx(name, coll=None, color="#5ec8c0"):
    """A small bike held by the handlebar and walked beside the rider (the bike sits +X of the hand, wheels on the
    ground): two full wheels, a triangle frame, a seat, a bar."""
    r = _root(name, coll)
    fm = _m(f"{name}_f", color, gloss=0.6)
    dk = _m(f"{name}_t", "#2a2530")
    X, Z = 0.12, -0.33                      # beside the hand; wheel centres ~0.2 m above the ground
    parts = []
    for k, y in enumerate((-0.28, 0.42)):
        parts.append(geo.tube(f"{name}_w{k}", [(X, y + 0.2 * math.cos(a), Z + 0.2 * math.sin(a)) for a in
                                               [i / 24 * 2 * math.pi for i in range(24)]], 0.022, dk, coll, cyclic=True))
        parts.append(geo.cyl(f"{name}_hub{k}", 0.03, 0.04, (X, y, Z), fm, rot=(0, math.pi / 2, 0), segs=10, coll=coll, origin="center"))
    parts.append(geo.tube(f"{name}_fr", [(X, -0.28, Z), (X, 0.05, Z + 0.02), (X, 0.42, Z), (X, 0.12, Z + 0.28), (X, -0.2, Z + 0.3),
                                         (X, -0.28, Z)], 0.016, fm, coll))
    parts.append(geo.tube(f"{name}_stem", [(X, -0.22, Z + 0.3), (X, -0.2, 0.0)], 0.014, fm, coll))
    parts.append(geo.tube(f"{name}_bar", [(X - 0.14, -0.2, 0.0), (X + 0.14, -0.2, 0.0)], 0.014, fm, coll))
    parts.append(geo.box(f"{name}_seat", (0.06, 0.14, 0.035), (X, 0.12, Z + 0.32), dk, bevel=0.01, coll=coll))
    for p_ in parts:
        p_.parent = r
    return r

def rescue_float(name, coll=None):
    """A red rescue float held by its top end (the hand shows above it)."""
    r = _root(name, coll)
    ps = [geo.box(f"{name}_b", (0.12, 0.1, 0.6), (0, -0.06, -0.34), _m(f"{name}_m", "#e2424f", gloss=0.5), bevel=0.04, coll=coll),
          geo.box(f"{name}_t", (0.13, 0.11, 0.04), (0, -0.06, -0.12), _m(f"{name}_tm", "#fbf6ee", gloss=0.4), bevel=0.01, coll=coll)]
    return _fin(r, ps)

def shaker(name, coll=None, color="#5ec8c0", top="#ff6f91"):
    r = _root(name, coll)
    ps = [geo.cyl(f"{name}_b", 0.045, 0.17, (0, 0, -0.05), _m(f"{name}_bm", color, gloss=0.4), segs=18, coll=coll),
          geo.cyl(f"{name}_t", 0.047, 0.04, (0, 0, 0.12), _m(f"{name}_tm", top, gloss=0.4), r2=0.03, segs=18, coll=coll),
          geo.cyl(f"{name}_n", 0.012, 0.03, (0.0, 0, 0.16), _m(f"{name}_nm", top, gloss=0.4), segs=10, coll=coll)]
    return _fin(r, ps)


def yoga_mat_roll(name, coll=None, color="#3fb7a8", inner="#2a8a80"):
    """A rolled mat carried on a diagonal; the ends show the roll (rings), so it never reads as a plank."""
    r = _root(name, coll)
    rot = (0, 0.75, 0)
    ps = [geo.cyl(f"{name}_m", 0.065, 0.6, (0, 0.02, 0.02), _m(f"{name}_mm", color), rot=rot, segs=24, coll=coll, origin="center"),
          geo.cyl(f"{name}_r1", 0.045, 0.61, (0, 0.02, 0.02), _m(f"{name}_r1m", inner), rot=rot, segs=20, coll=coll, origin="center"),
          geo.cyl(f"{name}_r2", 0.022, 0.62, (0, 0.02, 0.02), _m(f"{name}_r2m", color), rot=rot, segs=16, coll=coll, origin="center"),
          geo.cyl(f"{name}_strap", 0.068, 0.03, (0, 0.02, 0.02), _m(f"{name}_sm", "#ff9b6a"), rot=rot, segs=24, coll=coll,
                  origin="center")]
    return _fin(r, ps)


def cooler_box(name, coll=None):
    r = _root(name, coll)
    ps = [geo.box(f"{name}_b", (0.35, 0.22, 0.24), (0, -0.05, -0.28), _m(f"{name}_bm", "#fbf6ee"), bevel=0.03, coll=coll),
          geo.box(f"{name}_l", (0.36, 0.23, 0.05), (0, -0.05, -0.14), _m(f"{name}_lm", "#ff6f91"), bevel=0.02, coll=coll)]
    strap = geo.tube(f"{name}_s", [(-0.17, -0.05, -0.2), (0, -0.05, 0.02), (0.17, -0.05, -0.2)], 0.008, _m(f"{name}_sm", "#2a2530"), coll)
    _fin(r, ps)
    strap.parent = r
    return r


def surfboard(name, coll=None, color="#ffd05a"):
    """A board longer than its owner, carried upright by the rail, turned ~60 deg so its deck reads from the front."""
    r = _root(name, coll)
    th = -1.0
    c = (0.21 * -math.sin(th), 0.21 * math.cos(th), 0.3)
    b = geo.sphere(f"{name}_b", 0.75, c, _m(f"{name}_bm", color, gloss=0.4), segs=32, rings=16, coll=coll)
    b.scale = (0.045, 0.28, 1.0)
    b.rotation_euler = (0, 0, th)
    s = geo.sphere(f"{name}_s", 0.75, c, _m(f"{name}_sm", "#ff6f91"), segs=32, rings=16, coll=coll)
    s.scale = (0.05, 0.06, 0.94)
    s.rotation_euler = (0, 0, th)
    return _fin(r, [b, s])


def camera_held(name, coll=None):
    r = _root(name, coll)
    ps = [geo.box(f"{name}_b", (0.1, 0.05, 0.07), (0, -0.04, 0.02), _m(f"{name}_bm", "#2a2a30", gloss=0.5), bevel=0.01, coll=coll),
          geo.cyl(f"{name}_l", 0.025, 0.05, (0, -0.09, 0.02), _m(f"{name}_lm", "#4a4a55", gloss=0.9), rot=(math.pi / 2, 0, 0),
                  segs=16, coll=coll, origin="center")]
    return _fin(r, ps)


def map_folded(name, coll=None):
    """An open tourist map held by one edge: printed sea, park, roads and a red route, with fold lines."""
    r = _root(name, coll)
    y = 0.03
    ps = [geo.box(f"{name}_m", (0.3, 0.008, 0.22), (0.13, y, 0.05), _m(f"{name}_mm", "#f6eed8"), coll=coll),
          geo.box(f"{name}_sea", (0.09, 0.009, 0.2), (0.235, y - 0.001, 0.05), _m(f"{name}_sea", "#8fd3e8"), coll=coll),
          geo.box(f"{name}_park", (0.07, 0.009, 0.06), (0.08, y - 0.001, 0.1), _m(f"{name}_park", "#9fd18a"), coll=coll),
          geo.box(f"{name}_rd1", (0.22, 0.0095, 0.012), (0.12, y - 0.002, 0.02), _m(f"{name}_rd", "#ffd05a"), coll=coll),
          geo.box(f"{name}_rd2", (0.012, 0.0095, 0.2), (0.15, y - 0.002, 0.05), _m(f"{name}_rd", "#ffd05a"), coll=coll),
          geo.box(f"{name}_rt", (0.1, 0.01, 0.01), (0.12, y - 0.003, 0.08), _m(f"{name}_rt", "#e2424f"), rot=(0, 0.5, 0), coll=coll)]
    for k, x in enumerate((0.055, 0.13, 0.205)):
        ps.append(geo.box(f"{name}_f{k}", (0.003, 0.0098, 0.22), (x, y - 0.0025, 0.05), _m(f"{name}_fm", "#d8cba8"), coll=coll))
    return _fin(r, ps, ink=0.003)


def tote(name, coll=None, color="#5ec8c0"):
    r = _root(name, coll)
    ps = [geo.box(f"{name}_b", (0.3, 0.1, 0.3), (0, -0.02, -0.3), _m(f"{name}_bm", color), bevel=0.02, coll=coll)]
    h = geo.tube(f"{name}_h", [(-0.1, -0.02, -0.15), (0, -0.02, 0.02), (0.1, -0.02, -0.15)], 0.008, _m(f"{name}_hm", "#2a2530"), coll)
    _fin(r, ps)
    h.parent = r
    return r


def squeegee(name, coll=None):
    """Held low, blade down at shin height with a dark rubber edge: never in front of the face."""
    r = _root(name, coll)
    ps = [geo.cyl(f"{name}_h", 0.012, 0.45, (0, 0, -0.38), _m(f"{name}_hm", "#5a5f68"), segs=8, coll=coll),
          geo.box(f"{name}_b", (0.26, 0.035, 0.05), (0, 0, -0.39), _m(f"{name}_bm", "#5ec8c0"), bevel=0.01, coll=coll),
          geo.box(f"{name}_rb", (0.26, 0.02, 0.018), (0, 0, -0.425), _m(f"{name}_rbm", "#3a3540"), coll=coll),
          geo.cyl(f"{name}_g", 0.018, 0.1, (0, 0, -0.02), _m(f"{name}_gm", "#ff8a3d"), segs=10, coll=coll)]
    return _fin(r, ps)


def order_pad(name, coll=None):
    r = _root(name, coll)
    ps = [geo.box(f"{name}_p", (0.08, 0.01, 0.11), (0, -0.03, 0.03), _m(f"{name}_pm", "#fbf8f1"), coll=coll),
          geo.box(f"{name}_t", (0.08, 0.012, 0.02), (0, -0.03, 0.09), _m(f"{name}_tm", "#e2424f"), coll=coll)]
    return _fin(r, ps)


def lunchbox(name, coll=None):
    r = _root(name, coll)
    ps = [geo.box(f"{name}_b", (0.26, 0.12, 0.17), (0, -0.04, -0.12), _m(f"{name}_bm", "#3d6fa8", gloss=0.6), bevel=0.03, coll=coll),
          geo.box(f"{name}_h", (0.12, 0.02, 0.04), (0, -0.04, 0.0), _m(f"{name}_hm", "#2a2530"), bevel=0.01, coll=coll)]
    return _fin(r, ps)


def icecream_cone(name, coll=None):
    """The hand round the cone's middle; the scoops sit on the cone's rim (no gap)."""
    r = _root(name, coll)
    ps = [geo.cyl(f"{name}_c", 0.05, 0.17, (0, 0, 0.08), _m(f"{name}_cm", "#e0a95a"), r2=0.006, rot=(math.pi, 0, 0), segs=16,
                  coll=coll),
          geo.sphere(f"{name}_s", 0.058, (0, 0, 0.12), _m(f"{name}_sm", "#ffb3cd", gloss=0.3), segs=18, rings=12, coll=coll),
          geo.sphere(f"{name}_s2", 0.05, (0, 0, 0.19), _m(f"{name}_s2m", "#fff1c4", gloss=0.3), segs=18, rings=12, coll=coll)]
    return _fin(r, ps)


def record(name, coll=None):
    r = _root(name, coll)
    ps = [geo.cyl(f"{name}_v", 0.15, 0.006, (0.12, -0.04, 0.0), _m(f"{name}_vm", "#1c1a22", gloss=0.9), rot=(math.pi / 2, 0, 0), segs=32,
                  coll=coll, origin="center"),
          geo.cyl(f"{name}_l", 0.05, 0.008, (0.12, -0.045, 0.0), _m(f"{name}_lm", "#ff6f91"), rot=(math.pi / 2, 0, 0), segs=20, coll=coll,
                  origin="center")]
    return _fin(r, ps)


def notepad(name, coll=None):
    """A spiral pad with a blue cover flipped back, ruled lines and a yellow pencil (not a blank card)."""
    r = _root(name, coll)
    ps = [geo.box(f"{name}_c", (0.13, 0.012, 0.17), (0, -0.02, 0.05), _m(f"{name}_cm", "#3d6fa8"), coll=coll),
          geo.box(f"{name}_p", (0.12, 0.014, 0.155), (0, -0.03, 0.045), _m(f"{name}_pm", "#fbf8f1"), coll=coll)]
    for k in range(5):
        ps.append(geo.box(f"{name}_l{k}", (0.09, 0.015, 0.004), (0, -0.031, 0.08 - 0.025 * k), _m(f"{name}_lm", "#8fb0d8"), coll=coll))
    for k in range(6):
        ps.append(geo.cyl(f"{name}_s{k}", 0.008, 0.02, (-0.05 + 0.02 * k, -0.03, 0.128), _m(f"{name}_sm", "#c9ccd3", gloss=0.4),
                          rot=(0, math.pi / 2, 0), segs=10, origin="center", coll=coll))
    ps.append(geo.cyl(f"{name}_pen", 0.007, 0.16, (0.08, -0.04, -0.02), _m(f"{name}_pen", "#ffd05a"), rot=(0, 0.35, 0), segs=8, coll=coll))
    return _fin(r, ps, ink=0.003)


def walkie(name, coll=None):
    r = _root(name, coll)
    ps = [geo.box(f"{name}_b", (0.05, 0.03, 0.12), (0, -0.02, 0.03), _m(f"{name}_bm", "#2a2a30", gloss=0.5), bevel=0.008, coll=coll),
          geo.cyl(f"{name}_a", 0.005, 0.08, (0.015, -0.02, 0.09), _m(f"{name}_am", "#2a2a30"), segs=6, coll=coll)]
    return _fin(r, ps)


def flashlight(name, coll=None):
    r = _root(name, coll)
    ps = [geo.cyl(f"{name}_b", 0.022, 0.26, (0, 0.05, 0), _m(f"{name}_bm", "#2a2a30", gloss=0.6), rot=(math.pi / 2, 0, 0), segs=14,
                  coll=coll, origin="center"),
          geo.cyl(f"{name}_h", 0.035, 0.06, (0, -0.1, 0), _m(f"{name}_hm", "#2a2a30", gloss=0.6), rot=(math.pi / 2, 0, 0), segs=14,
                  coll=coll, origin="center"),
          geo.cyl(f"{name}_l", 0.03, 0.01, (0, -0.135, 0), mats.flat(f"{name}_lm", "#fff6d8", emission="#fff6d8", estr=3.0),
                  rot=(math.pi / 2, 0, 0), segs=14, coll=coll, origin="center")]
    return _fin(r, ps)


def briefcase(name, coll=None):
    r = _root(name, coll)
    ps = [geo.box(f"{name}_b", (0.36, 0.1, 0.26), (0, -0.02, -0.2), _m(f"{name}_bm", "#5a3a28", gloss=0.5), bevel=0.02, coll=coll),
          geo.box(f"{name}_h", (0.1, 0.02, 0.04), (0, -0.02, -0.04), _m(f"{name}_hm", "#7a4a2a"), bevel=0.01, coll=coll),
          geo.box(f"{name}_l", (0.03, 0.105, 0.03), (0.1, -0.02, -0.12), _m(f"{name}_lm", "#f0c14a", gloss=0.5), coll=coll)]
    return _fin(r, ps)


def fishing_rod(name, coll=None):
    r = _root(name, coll)
    ps = [geo.cyl(f"{name}_r", 0.008, 1.6, (0, 0, -0.1), _m(f"{name}_rm", "#2a2530", gloss=0.6), rot=(0.45, 0, 0), segs=8, coll=coll),
          geo.cyl(f"{name}_reel", 0.03, 0.025, (0.03, 0, 0.05), _m(f"{name}_rl", "#c9ccd3", gloss=0.9), rot=(0, math.pi / 2, 0), segs=14,
                  coll=coll, origin="center")]
    line = geo.tube(f"{name}_ln", [(0, -0.69, 1.33), (0, -0.85, 0.6), (0, -0.9, -0.2)], 0.0015, _m(f"{name}_lnm", "#fbf8f1"), coll)
    _fin(r, ps)
    line.parent = r
    return r


def champagne(name, coll=None, flute=False):
    r = _root(name, coll)
    if flute:
        glass = mats.flat(f"{name}_g", "#eaf8ff", rough=0.03, spec=0.9, alpha=0.3)
        ps = [geo.cyl(f"{name}_bowl", 0.022, 0.12, (0, -0.02, 0.06), glass, r2=0.026, segs=16, coll=coll),
              geo.cyl(f"{name}_wine", 0.02, 0.09, (0, -0.02, 0.065), _m(f"{name}_w", "#f6d97a", gloss=0.6), r2=0.024, segs=16, coll=coll),
              geo.cyl(f"{name}_stem", 0.004, 0.07, (0, -0.02, -0.01), glass, segs=8, coll=coll)]
    else:
        ps = [geo.cyl(f"{name}_b", 0.04, 0.22, (0, -0.02, -0.12), _m(f"{name}_bm", "#1f4a34", gloss=0.9), segs=18, coll=coll),
              geo.cyl(f"{name}_n", 0.04, 0.12, (0, -0.02, 0.1), _m(f"{name}_nm", "#1f4a34", gloss=0.9), r2=0.015, segs=18, coll=coll),
              geo.cyl(f"{name}_f", 0.017, 0.05, (0, -0.02, 0.21), _m(f"{name}_fm", "#f0c14a", gloss=0.9), segs=12, coll=coll)]
    return _fin(r, ps)


def lantern(name, coll=None):
    r = _root(name, coll)
    on = mats.flat(f"{name}_glow", "#fff1c4", emission="#ffd59a", estr=3.0)
    ps = [geo.cyl(f"{name}_g", 0.05, 0.12, (0, -0.02, -0.24), on, segs=14, coll=coll),
          geo.cyl(f"{name}_t", 0.06, 0.03, (0, -0.02, -0.11), _m(f"{name}_tm", "#3a2a22"), segs=14, coll=coll),
          geo.cyl(f"{name}_bt", 0.06, 0.03, (0, -0.02, -0.27), _m(f"{name}_bm", "#3a2a22"), segs=14, coll=coll)]
    h = geo.tube(f"{name}_h", [(0, -0.02, -0.08), (0, -0.02, 0.0)], 0.005, _m(f"{name}_hm", "#3a2a22"), coll)
    _fin(r, ps)
    h.parent = r
    return r


def walking_stick(name, coll=None):
    r = _root(name, coll)
    ps = [geo.cyl(f"{name}_s", 0.018, 0.95, (0, -0.05, -0.85), _m(f"{name}_sm", "#6b4a32"), rot=(-0.06, 0, 0), segs=10, coll=coll),
          geo.sphere(f"{name}_k", 0.03, (0, -0.05, 0.08), _m(f"{name}_km", "#6b4a32"), segs=12, rings=8, coll=coll)]
    return _fin(r, ps)


def tackle_box(name, coll=None):
    """Carried by its arched handle (the hand inside the arch)."""
    r = _root(name, coll)
    ps = [geo.box(f"{name}_b", (0.3, 0.15, 0.15), (0, 0, -0.14), _m(f"{name}_bm", "#2f8a5a", gloss=0.2), bevel=0.02, coll=coll),
          geo.box(f"{name}_lid", (0.31, 0.155, 0.03), (0, 0, -0.07), _m(f"{name}_lm", "#3fa872", gloss=0.2), bevel=0.01, coll=coll),
          geo.box(f"{name}_c", (0.04, 0.16, 0.04), (0.09, 0, -0.1), _m(f"{name}_cm", "#c9ccd3", gloss=0.4), coll=coll)]
    h = geo.tube(f"{name}_h", [(-0.06, 0, -0.055), (-0.045, 0, 0.0), (0.045, 0, 0.0), (0.06, 0, -0.055)], 0.009,
                 _m(f"{name}_hm", "#2a2530"), coll)
    ps.append(h)
    return _fin(r, ps)


def golf_club(name, coll=None):
    """Grip in the hand, one straight shaft down to a dark club head just above the ground."""
    r = _root(name, coll)
    ps = [geo.cyl(f"{name}_g", 0.017, 0.15, (0, 0, -0.07), _m(f"{name}_gm", "#3a2a22"), segs=10, coll=coll),
          geo.cyl(f"{name}_s", 0.008, 0.36, (0, 0, -0.42), _m(f"{name}_sm", "#c9ccd3", gloss=0.5), segs=8, coll=coll),
          geo.box(f"{name}_h", (0.04, 0.11, 0.045), (0, -0.035, -0.44), _m(f"{name}_hm", "#5a5f68", gloss=0.4), bevel=0.012, coll=coll)]
    return _fin(r, ps)


def for_sale_sign(name, coll=None):
    r = _root(name, coll)
    ps = [geo.cyl(f"{name}_p", 0.012, 0.6, (0, -0.02, -0.2), _m(f"{name}_pm", "#fbf6ee"), segs=8, coll=coll)]
    _fin(r, ps)
    s = kit.sign_board(f"{name}_sign", (0, -0.03, 0.18), ["SOLD-ISH!"], w=0.45, h=0.3, bg="#e2424f", fg="#fbf6ee", coll=coll, posts=False,
                       sizes=[0.09])
    s.parent = r
    return r


def party_popper(name, coll=None):
    r = _root(name, coll)
    ps = [geo.cyl(f"{name}_c", 0.03, 0.14, (0, -0.02, -0.03), _m(f"{name}_cm", "#ff6f91", gloss=0.7), r2=0.012, segs=14, coll=coll)]
    for k, col in enumerate(("#ffd05a", "#5ec8c0", "#b9a5f0", "#ff9b6a")):
        ps.append(geo.box(f"{name}_s{k}", (0.006, 0.006, 0.12), (0.02 * math.cos(k * 1.6), -0.02, 0.17 + 0.02 * k),
                          _m(f"{name}_sm{k}", col), rot=(0.4 * math.sin(k), 0.5 * math.cos(k), 0), coll=coll))
    return _fin(r, ps)


def cup(name, coll=None, iced=True):
    r = _root(name, coll)
    if iced:
        ps = [geo.cyl(f"{name}_c", 0.035, 0.14, (0, -0.02, -0.06), mats.flat(f"{name}_cm", "#eaf8ff", rough=0.05, alpha=0.5), r2=0.042,
                      segs=16, coll=coll),
              geo.cyl(f"{name}_d", 0.033, 0.11, (0, -0.02, -0.06), _m(f"{name}_dm", "#b8834f"), r2=0.039, segs=16, coll=coll),
              geo.cyl(f"{name}_s", 0.004, 0.18, (0.01, -0.02, 0.0), _m(f"{name}_sm", "#5ec8c0"), rot=(0, 0.2, 0), segs=6, coll=coll)]
    else:
        ps = [geo.cyl(f"{name}_c", 0.035, 0.11, (0, -0.02, -0.05), _m(f"{name}_cm", "#fbf6ee"), r2=0.042, segs=16, coll=coll),
              geo.cyl(f"{name}_l", 0.043, 0.015, (0, -0.02, 0.06), _m(f"{name}_lm", "#2a2530"), segs=16, coll=coll),
              geo.cyl(f"{name}_b", 0.0425, 0.035, (0, -0.02, -0.01), _m(f"{name}_bm", "#c9a06a"), r2=0.042, segs=16, coll=coll)]
    return _fin(r, ps)


def newspaper(name, coll=None):
    r = _root(name, coll)
    ps = [geo.box(f"{name}_p", (0.26, 0.012, 0.34), (0.05, -0.04, 0.05), _m(f"{name}_pm", "#efeae0"), rot=(0.2, 0, 0.1), coll=coll)]
    for k in range(4):
        ps.append(geo.box(f"{name}_l{k}", (0.2, 0.014, 0.012), (0.05, -0.048, 0.15 - 0.06 * k), _m(f"{name}_lm", "#8a8580"),
                          rot=(0.2, 0, 0.1), coll=coll))
    return _fin(r, ps)


def shopping_bag(name, coll=None, color="#ff8fa3"):
    r = _root(name, coll)
    ps = [geo.box(f"{name}_b", (0.24, 0.12, 0.28), (0, -0.02, -0.26), _m(f"{name}_bm", color), coll=coll)]
    h = geo.tube(f"{name}_h", [(-0.07, -0.02, -0.12), (0, -0.02, 0.0), (0.07, -0.02, -0.12)], 0.006, _m(f"{name}_hm", "#2a2530"), coll)
    _fin(r, ps)
    h.parent = r
    return r


def cocktail_shaker(name, coll=None):
    """A steel shaker: a tapered body, a domed cap and a knob (not a carton)."""
    r = _root(name, coll)
    st = _m(f"{name}_st", "#c9ccd3", gloss=0.55)
    ps = [geo.cyl(f"{name}_b", 0.032, 0.17, (0, 0, -0.08), st, r2=0.042, segs=20, coll=coll),
          geo.cyl(f"{name}_c", 0.042, 0.06, (0, 0, 0.09), st, r2=0.025, segs=20, coll=coll),
          geo.sphere(f"{name}_k", 0.017, (0, 0, 0.155), st, segs=12, rings=8, coll=coll),
          geo.cyl(f"{name}_ring", 0.044, 0.012, (0, 0, 0.085), _m(f"{name}_rg", "#7a2f3a"), segs=20, coll=coll)]
    return _fin(r, ps)


def ear_defenders(name, coll=None):
    r = _root(name, coll)
    ps = [geo.cyl(f"{name}_c{s}", 0.05, 0.05, (s * 0.09, -0.02, 0.0), _m(f"{name}_cm", "#ff7a3a", gloss=0.4), rot=(0, math.pi / 2, 0),
                  segs=16, coll=coll, origin="center") for s in (-1, 1)]
    band = geo.tube(f"{name}_b", [(-0.09, -0.02, 0.03), (0, -0.02, 0.12), (0.09, -0.02, 0.03)], 0.01, _m(f"{name}_bm", "#2a2530"), coll)
    _fin(r, ps)
    band.parent = r
    return r


def big_cone(name, coll=None):
    return icecream_cone(name, coll)


def small_dog(name, coll=None):
    """The library's small dog (animals.py), carried: its belly at the grip, facing forward."""
    import animals
    from mathutils import Matrix
    r = _root(name, coll)
    a = animals.Animal.from_library("small_dog", coll)
    a.pose(loc=(0, 0.02, -0.075), yaw=0.0, t=0.0)
    for ob in a.all_objects():
        mw = ob.matrix_world.copy()
        ob.parent = r
        ob.matrix_parent_inverse = Matrix.Identity(4)
        ob.matrix_basis = mw
    r["animal"] = a.id
    return r


def food_bag(name, coll=None):
    """A kraft paper food bag with a rolled top, held by the roll."""
    r = _root(name, coll)
    ps = [geo.box(f"{name}_b", (0.2, 0.12, 0.24), (0, 0, -0.17), _m(f"{name}_bm", "#c49a6c"), coll=coll),
          geo.cyl(f"{name}_roll", 0.025, 0.2, (0, 0, -0.035), _m(f"{name}_rm", "#b5885a"), rot=(0, math.pi / 2, 0), segs=14,
                  coll=coll, origin="center"),
          geo.box(f"{name}_lab", (0.08, 0.124, 0.06), (0, 0, -0.16), _m(f"{name}_lab", "#fbf8f1"), coll=coll)]
    return _fin(r, ps)


def traffic_cone(name, coll=None):
    """An orange traffic cone carried by its tip."""
    r = _root(name, coll)
    ps = [geo.cyl(f"{name}_c", 0.11, 0.36, (0, 0, -0.4), _m(f"{name}_cm", "#ff8a3d"), r2=0.022, segs=24, coll=coll),
          geo.cyl(f"{name}_w", 0.075, 0.07, (0, 0, -0.24), _m(f"{name}_wm", "#fbf8f1"), r2=0.06, segs=24, coll=coll),
          geo.box(f"{name}_base", (0.26, 0.26, 0.03), (0, 0, -0.415), _m(f"{name}_bm", "#e0702a"), bevel=0.01, coll=coll)]
    return _fin(r, ps)


def bait_bucket(name, coll=None):
    """A bait bucket on a wire handle (the hand in the handle)."""
    r = _root(name, coll)
    ps = [geo.cyl(f"{name}_b", 0.09, 0.2, (0, 0, -0.3), _m(f"{name}_bm", "#ffd05a"), r2=0.11, segs=24, coll=coll),
          geo.cyl(f"{name}_lid", 0.115, 0.025, (0, 0, -0.105), _m(f"{name}_lm", "#3fb7a8"), segs=24, coll=coll),
          geo.box(f"{name}_lab", (0.09, 0.02, 0.06), (0, -0.1, -0.2), _m(f"{name}_lab", "#e2424f"), coll=coll)]
    h = geo.tube(f"{name}_h", [(-0.11, 0, -0.1), (-0.07, 0, -0.01), (0.07, 0, -0.01), (0.11, 0, -0.1)], 0.006,
                 _m(f"{name}_hm", "#5a5f68"), coll)
    ps.append(h)
    return _fin(r, ps)


def water_bottle(name, coll=None):
    """A squeeze bottle: a frosted blue body, a white cap with a pull spout."""
    r = _root(name, coll)
    ps = [geo.cyl(f"{name}_b", 0.036, 0.17, (0, 0, -0.07), _m(f"{name}_bm", "#8fd3e8", gloss=0.3), segs=18, coll=coll),
          geo.cyl(f"{name}_c", 0.037, 0.035, (0, 0, 0.1), _m(f"{name}_cm", "#fbf8f1"), r2=0.025, segs=18, coll=coll),
          geo.cyl(f"{name}_s", 0.01, 0.03, (0, 0, 0.135), _m(f"{name}_sm", "#fbf8f1"), segs=10, coll=coll)]
    return _fin(r, ps)


def balloon(name, coll=None, color="#8fd3c7"):
    """A party balloon on a string, floating well above the hand."""
    r = _root(name, coll)
    b = geo.sphere(f"{name}_b", 0.12, (0, 0, 0.92), _m(f"{name}_bm", color, gloss=0.5), segs=24, rings=14, coll=coll)
    b.scale = (0.9, 0.9, 1.1)
    k = geo.cyl(f"{name}_k", 0.015, 0.03, (0, 0, 0.77), _m(f"{name}_km", color), r2=0.0, rot=(math.pi, 0, 0), segs=10, coll=coll)
    s = geo.tube(f"{name}_s", [(0, 0, 0.0), (0.02, 0, 0.26), (-0.02, 0, 0.52), (0, 0, 0.77)], 0.004, _m(f"{name}_sm", "#5a5f68"), coll)
    _fin(r, [b, k])
    s.parent = r
    return r


def velvet_rope(name, coll=None):
    """A coil of red velvet rope with a brass hook (the doorman's)."""
    r = _root(name, coll)
    red = _m(f"{name}_rm", "#c23441")
    ps = []
    for k, (rr, z) in enumerate(((0.075, -0.1), (0.07, -0.13), (0.065, -0.16))):
        ps.append(geo.tube(f"{name}_c{k}", [(rr * math.cos(a), 0.0, z + rr * math.sin(a)) for a in [i / 20 * 2 * math.pi for i in range(20)]],
                           0.014, red, coll, cyclic=True))
    ps.append(geo.tube(f"{name}_tail", [(0.06, 0, -0.2), (0.09, 0, -0.3), (0.07, 0, -0.38)], 0.014, red, coll))
    ps.append(geo.cyl(f"{name}_hook", 0.018, 0.06, (0, 0, -0.04), _m(f"{name}_hk", "#f0c14a", gloss=0.5), segs=12, coll=coll))
    return _fin(r, ps)


KINDS = {"velvet_rope": velvet_rope, "water_bottle": water_bottle, "balloon": balloon, "food_bag": food_bag, "traffic_cone": traffic_cone, "bait_bucket": bait_bucket, "small_dog": small_dog, "keys_ring": keys_ring, "clipboard": clipboard, "wrench": wrench, "helmet_held": helmet_held, "tattoo_machine": tattoo_machine,
         "shoe_boxes": shoe_boxes, "bmx": bmx, "rescue_float": rescue_float, "protein_shaker": shaker, "yoga_mat": yoga_mat_roll,
         "cooler_box": cooler_box, "surfboard": surfboard, "camera": camera_held, "map": map_folded, "tote": tote, "squeegee": squeegee,
         "cocktail_shaker": cocktail_shaker, "order_pad": order_pad, "lunchbox": lunchbox, "icecream_cone": icecream_cone,
         "record": record, "notepad": notepad, "walkie": walkie, "flashlight": flashlight, "briefcase": briefcase,
         "fishing_rod": fishing_rod, "champagne_bottle": champagne, "champagne_flute": lambda n, c=None: champagne(n, c, flute=True),
         "lantern": lantern, "walking_stick": walking_stick, "tackle_box": tackle_box, "golf_club": golf_club,
         "for_sale_sign": for_sale_sign, "party_popper": party_popper, "iced_coffee": cup, "coffee_cup": lambda n, c=None: cup(n, c, False),
         "newspaper": newspaper, "shopping_bag": shopping_bag, "ear_defenders": ear_defenders, "big_cone": big_cone}
