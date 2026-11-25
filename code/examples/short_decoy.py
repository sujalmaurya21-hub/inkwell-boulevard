# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Mr Miro
"""Short Decoy — 60.8 s (1,824 frames at 30 fps), 37 shots cut on exact word onsets.

Director Polish Pass (Round 1 visual audit applied across all 37 shots):
- Minimum 0.78-0.88 m head/hat clearance on every two-shot (zero disc-head or hat-brim overlap).
- Zero furniture clipping (bank_lobby writing island, marina crates, pawn_shop display case).
- Hero custom Inkwell-outlined story props (tactical island map, laminated ID card, pink heart love
  letter, gold/red theatre ticket, long unpaid tailor's bill, silver wrist-chain on briefcase,
  moonlit water ripples & plane-crash debris slats).
- 3D fx.sweat beads & coffee steam (fx.smoke), varied camera coverage across pawn_shop &
  police_station, background HQ life, unobstructed diagonal marina water sightlines, airboat_dock
  angled into dark cypress water (zero pink airboat benches), and S37 pelican waddling visibly
  right across the beach_boulevard seawall cap in front of Boone & Clay.

Headless Linux / Google Colab Tesla T4 single-test-frame command:
    __EGL_VENDOR_LIBRARY_FILENAMES=/usr/share/glvnd/egl_vendor.d/10_nvidia.json \\
    env -u DISPLAY .venv/bin/python -I code/tools/test_frames.py examples/short_decoy --scale 50 --samples 12 --quiet
"""
import math

from mathutils import Matrix, Vector

import anim
import animals
import char
import fx
import geo
import libprops
import mats
import shortkit as K

FPS = 30

# Exact match to examples/short_decoy/plan.json (global frames, end exclusive)
SHOTS = [
    ("S01", 0, 65, None),
    ("S02", 65, 101, "cut"),
    ("S03", 101, 142, "dissolve"),
    ("S04", 142, 195, "cut"),
    ("S05", 195, 239, "cut"),
    ("S06", 239, 292, "dissolve"),
    ("S07", 292, 328, "cut"),
    ("S08", 328, 369, "dissolve"),
    ("S09", 369, 428, "cut"),
    ("S10", 428, 484, "cut"),
    ("S11", 484, 530, "cut"),
    ("S12", 530, 579, "cut"),
    ("S13", 579, 612, "cut"),
    ("S14", 612, 664, "cut"),
    ("S15", 664, 708, "cut"),
    ("S16", 708, 759, "dissolve"),
    ("S17", 759, 794, "cut"),
    ("S18", 794, 836, "cut"),
    ("S19", 836, 898, "dissolve"),
    ("S20", 898, 939, "cut"),
    ("S21", 939, 977, "cut"),
    ("S22", 977, 1017, "dissolve"),
    ("S23", 1017, 1081, "cut"),
    ("S24", 1081, 1130, "dissolve"),
    ("S25", 1130, 1170, "dissolve"),
    ("S26", 1170, 1223, "cut"),
    ("S27", 1223, 1268, "cut"),
    ("S28", 1268, 1333, "cut"),
    ("S29", 1333, 1395, "dissolve"),
    ("S30", 1395, 1452, "cut"),
    ("S31", 1452, 1514, "cut"),
    ("S32", 1514, 1571, "dissolve"),
    ("S33", 1571, 1635, "cut"),
    ("S34", 1635, 1689, "dissolve"),
    ("S35", 1689, 1736, "dissolve"),
    ("S36", 1736, 1777, "cut"),
    ("S37", 1777, 1824, "cut"),
]

# Word-locked story accent frames (from examples/short_decoy/plan.json)
ACC_ISLAND = 179   # S04 "island" — Dana taps the island route on the map
ACC_NAKLI = 457    # S10 "nakli"  — Dana raises warning finger & fake ID
ACC_BAAKI = 692    # S15 "baaki"  — Dana & Benji crack giant matching grins
ACC_LAASH = 999    # S22 "laash"  — Fisherman freezes wide-eyed with 3D sweat
ACC_CODE = 1309    # S28 "code"   — Dana drops fake panic into 4th-wall smirk
ACC_GALAT = 1606   # S33 "galat"  — Benji holds wrong-way map & points opposite
ACC_NAHI = 1813    # S37 "nahi."  — Boone & Clay drop to deadpan frowns as pelican passes


# ---------------------------------------------------------------------------
# Custom Inkwell-style story props (zero real words, insignia, or brands)
# ---------------------------------------------------------------------------
def _tm(name, color, shade=0.76, gloss=0.35):
    return char.toon_flat(name, color, shade_mult=shade, gloss=gloss)


def _fin_prop(root, parts, ink=0.004):
    for p_ in parts:
        geo.add_outline(p_, ink, mats.outline_mat())
        p_.parent = root
    return root


def _make_tactical_map(name, scale=1.0, wrong_way=False, flat=False):
    """Bold toon tactical island map (abstract made-up island + red X / dashed route; zero real text)."""
    root = geo.empty(name, (0, 0, 0), None)
    s = scale
    paper = _tm(f"{name}_pap", "#f8f0dc", gloss=0.2)
    sea = _tm(f"{name}_sea", "#7cd4dc", gloss=0.25)
    land = _tm(f"{name}_lnd", "#e8c47a", gloss=0.25)
    red = _tm(f"{name}_red", "#e23a46", gloss=0.4)
    navy = _tm(f"{name}_nvy", "#2a3c58", gloss=0.3)
    # Build upright facing -Y (for hand-held), or rotate flat onto a table
    ps = [
        geo.box(f"{name}_sheet", (0.34 * s, 0.008 * s, 0.25 * s), (0, 0, 0.10 * s), paper, bevel=0.004 * s),
        geo.box(f"{name}_water", (0.30 * s, 0.010 * s, 0.21 * s), (0, -0.002 * s, 0.10 * s), sea),
        # Abstract made-up island blob (two overlapping bevelled shapes)
        geo.cyl(f"{name}_isl1", 0.065 * s, 0.012 * s, (0.04 * s, -0.004 * s, 0.11 * s), land,
                rot=(math.pi / 2, 0, 0), origin="center", segs=16),
        geo.cyl(f"{name}_isl2", 0.042 * s, 0.012 * s, (-0.01 * s, -0.004 * s, 0.08 * s), land,
                rot=(math.pi / 2, 0, 0), origin="center", segs=14),
        # Dotted naval route line
        geo.box(f"{name}_d1", (0.03 * s, 0.014 * s, 0.010 * s), (-0.09 * s, -0.005 * s, 0.05 * s), navy, rot=(0, 0.3, 0)),
        geo.box(f"{name}_d2", (0.03 * s, 0.014 * s, 0.010 * s), (-0.04 * s, -0.005 * s, 0.07 * s), navy, rot=(0, 0.25, 0)),
    ]
    # Bold red X target mark on the island (or silly wrong-way arrow on S33)
    if not wrong_way:
        ps.append(geo.box(f"{name}_x1", (0.075 * s, 0.016 * s, 0.016 * s), (0.045 * s, -0.006 * s, 0.12 * s), red, rot=(0, 0.78, 0)))
        ps.append(geo.box(f"{name}_x2", (0.075 * s, 0.016 * s, 0.016 * s), (0.045 * s, -0.006 * s, 0.12 * s), red, rot=(0, -0.78, 0)))
    else:
        # Huge cheeky red arrow pointing straight left (wrong way!)
        ps.append(geo.box(f"{name}_as", (0.14 * s, 0.016 * s, 0.024 * s), (0.01 * s, -0.006 * s, 0.11 * s), red))
        ps.append(geo.box(f"{name}_ah1", (0.065 * s, 0.016 * s, 0.022 * s), (-0.065 * s, -0.006 * s, 0.132 * s), red, rot=(0, -0.65, 0)))
        ps.append(geo.box(f"{name}_ah2", (0.065 * s, 0.016 * s, 0.022 * s), (-0.065 * s, -0.006 * s, 0.088 * s), red, rot=(0, 0.65, 0)))
    _fin_prop(root, ps, ink=0.003 * s)
    if flat:
        root.rotation_euler = (-math.pi / 2, 0, 0)
    return root


def _held_map(name, scale=1.0, wrong_way=False):
    ob = _make_tactical_map(name, scale=scale, wrong_way=wrong_way, flat=False)
    return ob, Vector((0.22, -0.24, 0.04)), Matrix.Rotation(0.18, 4, "Z")


def _place_table_map(name, loc, yaw=0.0, scale=1.8):
    ob = _make_tactical_map(name, scale=scale, wrong_way=False, flat=True)
    ob.location = Vector(loc)
    ob.rotation_euler = (-math.pi / 2, 0, yaw)
    return ob


def _held_fake_id(name):
    """Crisp laminated fake officer ID card (portrait box + colored header bar + ink lines)."""
    root = geo.empty(name, (0, 0, 0), None)
    card = _tm(f"{name}_c", "#fbf7ea", gloss=0.5)
    bar = _tm(f"{name}_b", "#2f6b8a", gloss=0.4)
    pic = _tm(f"{name}_p", "#4a5368", gloss=0.3)
    dot = _tm(f"{name}_d", "#f0d4be", gloss=0.2)
    ink = _tm(f"{name}_i", "#33303a", gloss=0.2)
    ps = [
        geo.box(f"{name}_base", (0.20, 0.008, 0.13), (0, 0, 0.06), card, bevel=0.006),
        geo.box(f"{name}_hdr", (0.19, 0.010, 0.026), (0, -0.002, 0.106), bar),
        geo.box(f"{name}_pbg", (0.056, 0.010, 0.064), (-0.052, -0.002, 0.050), pic),
        geo.cyl(f"{name}_phd", 0.016, 0.012, (-0.052, -0.004, 0.060), dot, rot=(math.pi / 2, 0, 0), origin="center", segs=12),
        geo.box(f"{name}_l1", (0.085, 0.010, 0.010), (0.032, -0.002, 0.072), ink),
        geo.box(f"{name}_l2", (0.070, 0.010, 0.008), (0.024, -0.002, 0.052), ink),
        geo.box(f"{name}_l3", (0.080, 0.010, 0.008), (0.029, -0.002, 0.034), ink),
    ]
    _fin_prop(root, ps, ink=0.003)
    return root, Vector((0.20, -0.24, 0.05)), Matrix.Rotation(0.15, 4, "Z")


def _held_love_letter(name):
    """Bright pink envelope with bold crimson heart seal ('love letters')."""
    root = geo.empty(name, (0, 0, 0), None)
    pink = _tm(f"{name}_pk", "#ffb4c8", gloss=0.3)
    flap = _tm(f"{name}_fl", "#ff96b4", gloss=0.3)
    red = _tm(f"{name}_hr", "#e42848", gloss=0.5)
    ps = [
        geo.box(f"{name}_env", (0.22, 0.012, 0.14), (0, 0, 0.06), pink, bevel=0.005),
        geo.box(f"{name}_f1", (0.13, 0.014, 0.010), (-0.048, -0.003, 0.092), flap, rot=(0, -0.45, 0)),
        geo.box(f"{name}_f2", (0.13, 0.014, 0.010), (0.048, -0.003, 0.092), flap, rot=(0, 0.45, 0)),
        # Bold crimson toon heart seal
        geo.cyl(f"{name}_h1", 0.020, 0.016, (-0.013, -0.005, 0.066), red, rot=(math.pi / 2, 0, 0), origin="center", segs=12),
        geo.cyl(f"{name}_h2", 0.020, 0.016, (0.013, -0.005, 0.066), red, rot=(math.pi / 2, 0, 0), origin="center", segs=12),
        geo.box(f"{name}_h3", (0.032, 0.016, 0.032), (0, -0.005, 0.052), red, rot=(0, math.pi / 4, 0)),
    ]
    _fin_prop(root, ps, ink=0.003)
    return root, Vector((0.20, -0.24, 0.05)), Matrix.Rotation(-0.12, 4, "Z")


def _held_theatre_ticket(name):
    """Bright gold-and-crimson stubbed theatre ticket ('theatre ke tickets')."""
    root = geo.empty(name, (0, 0, 0), None)
    gold = _tm(f"{name}_g", "#ffd24a", gloss=0.5)
    crim = _tm(f"{name}_r", "#d63042", gloss=0.4)
    cream = _tm(f"{name}_w", "#fff7e2", gloss=0.2)
    ps = [
        geo.box(f"{name}_tk", (0.23, 0.010, 0.115), (0, 0, 0.05), gold, bevel=0.005),
        geo.box(f"{name}_in", (0.19, 0.012, 0.080), (0, -0.002, 0.05), crim),
        geo.box(f"{name}_stub", (0.010, 0.014, 0.095), (0.055, -0.003, 0.05), cream),
        geo.box(f"{name}_st1", (0.028, 0.015, 0.028), (-0.045, -0.004, 0.05), gold, rot=(0, math.pi / 4, 0)),
        geo.box(f"{name}_st2", (0.028, 0.015, 0.028), (0.008, -0.004, 0.05), gold, rot=(0, math.pi / 4, 0)),
    ]
    _fin_prop(root, ps, ink=0.003)
    return root, Vector((0.20, -0.24, 0.05)), Matrix.Rotation(0.14, 4, "Z")


def _held_tailor_bill(name):
    """Absurdly long dangling unpaid tailor's bill with scribble lines & bold red UNPAID stamp circle."""
    root = geo.empty(name, (0, 0, 0), None)
    pap = _tm(f"{name}_p", "#fcf8ee", gloss=0.2)
    ink = _tm(f"{name}_i", "#44404c", gloss=0.2)
    red = _tm(f"{name}_r", "#e42838", gloss=0.5)
    ps = [
        # Long 3-segment gently curved receipt dangling down from grip
        geo.box(f"{name}_s1", (0.13, 0.008, 0.15), (0, 0, -0.05), pap, rot=(0.06, 0, 0)),
        geo.box(f"{name}_s2", (0.13, 0.008, 0.15), (0, -0.012, -0.19), pap, rot=(-0.10, 0, 0)),
        geo.box(f"{name}_s3", (0.13, 0.008, 0.13), (0, -0.006, -0.32), pap, rot=(0.14, 0, 0)),
    ]
    for k, z in enumerate((-0.01, -0.05, -0.09, -0.15, -0.19, -0.23)):
        w = 0.085 if k % 2 == 0 else 0.065
        ps.append(geo.box(f"{name}_ln{k}", (w, 0.012, 0.009), (-0.008, -0.010, z), ink))
    # Big bold red unpaid stamp circle near bottom
    ps.append(geo.cyl(f"{name}_stmp", 0.036, 0.014, (0.005, -0.012, -0.31), red,
                      rot=(math.pi / 2, 0, 0), origin="center", segs=16))
    ps.append(geo.box(f"{name}_bar", (0.054, 0.016, 0.012), (0.005, -0.014, -0.31), pap, rot=(0, 0.35, 0)))
    _fin_prop(root, ps, ink=0.003)
    return root, Vector((0.20, -0.24, 0.08)), Matrix.Rotation(0.08, 4, "Z")


def _make_stool(name, loc, h=0.56):
    """Simple Inkwell wooden stool for seating the decoy cleanly in front of the pawn_shop counter."""
    root = geo.empty(name, loc, None)
    wood = _tm(f"{name}_w", "#9e6b44", gloss=0.35)
    dark = _tm(f"{name}_d", "#5a3a24", gloss=0.3)
    ps = [geo.cyl(f"{name}_top", 0.21, 0.055, (0, 0, h - 0.055), wood, segs=20)]
    for k in range(4):
        a = k * math.pi / 2 + 0.4
        ps.append(geo.cyl(f"{name}_leg{k}", 0.022, h - 0.04, (0.13 * math.cos(a), 0.13 * math.sin(a), 0.0), dark, segs=8))
    _fin_prop(root, ps, ink=0.004)
    return root


def _make_wrist_chain(name):
    """Gleaming silver cuff + 4 chain links connecting guard's wrist to the briefcase handle."""
    root = geo.empty(name, (0, 0, 0), None)
    sil = _tm(f"{name}_s", "#d8e0e8", shade=0.72, gloss=0.95)
    ps = [geo.cyl(f"{name}_cuff", 0.042, 0.026, (0, 0, 0.02), sil, segs=14)]
    for k in range(4):
        ps.append(geo.box(f"{name}_lk{k}", (0.018, 0.036, 0.026), (0.0, -0.01, -0.015 - 0.028 * k), sil,
                          rot=(0, 0, (math.pi / 2) * (k % 2)), bevel=0.006))
    _fin_prop(root, ps, ink=0.003)
    return root


def _make_water_ripples(name, loc, r0=0.45, r1=0.75):
    """Two soft translucent cyan-white surface ripple rings around a floating object."""
    mat = mats.flat(f"Rip_{name}", "#d8f6ff", emission="#bfeaff", estr=0.65, alpha=0.55)
    rings = []
    for k, r in enumerate((r0, r1)):
        pts = [(r * math.cos(a), r * math.sin(a), 0.0) for a in [i / 28 * 2 * math.pi for i in range(28)]]
        ob = geo.tube(f"{name}_r{k}", pts, 0.014 - 0.004 * k, mat, None, cyclic=True)
        ob.location = Vector((loc[0], loc[1], 0.018))
        rings.append(ob)
    return rings


def _update_ripples(rings, x, y, f, seed=0):
    for k, ob in enumerate(rings):
        pulse = 1.0 + 0.09 * math.sin(f * 0.14 + k * 2.1 + seed)
        ob.location = Vector((x, y, 0.018))
        ob.scale = (pulse, pulse, 1.0)


def _make_crash_debris(name):
    """Two painted toon wing-panel / wooden crate debris slats for S19-S20 ('plane crash')."""
    d1 = geo.empty(f"{name}_a", (0, 0, 0), None)
    olive = _tm(f"{name}_ol", "#6d7d64", gloss=0.35)
    cream = _tm(f"{name}_cr", "#ede4cf", gloss=0.3)
    steel = _tm(f"{name}_st", "#aeb6c0", gloss=0.8)
    _fin_prop(d1, [
        geo.box(f"{name}_p1", (0.62, 0.28, 0.045), (0, 0, 0.01), olive, bevel=0.01),
        geo.box(f"{name}_st1", (0.12, 0.29, 0.048), (0.14, 0, 0.012), cream),
        geo.cyl(f"{name}_rib", 0.018, 0.56, (-0.06, 0.12, 0.03), steel, rot=(0, math.pi / 2, 0.15), origin="center", segs=10),
    ], ink=0.004)
    d2 = geo.empty(f"{name}_b", (0, 0, 0), None)
    _fin_prop(d2, [
        geo.box(f"{name}_p2", (0.42, 0.18, 0.04), (0, 0, 0.01), cream, bevel=0.008),
        geo.box(f"{name}_p2s", (0.14, 0.19, 0.044), (-0.05, 0, 0.012), olive),
    ], ink=0.004)
    return d1, d2


def _make_open_briefcase_on_crate(name, loc):
    """Single wooden dock crate topped with a visibly POPPED-OPEN leather briefcase & white papers (S23)."""
    root = geo.empty(name, loc, None)
    wood = _tm(f"{name}_wd", "#a67548", gloss=0.25)
    trim = _tm(f"{name}_tr", "#7c502e", gloss=0.25)
    leath = _tm(f"{name}_lt", "#6e3f24", gloss=0.45)
    brass = _tm(f"{name}_br", "#e4be58", gloss=0.9)
    pap = _tm(f"{name}_pp", "#fbf7ec", gloss=0.2)
    ps = [
        geo.box(f"{name}_cr", (0.58, 0.46, 0.56), (0, 0, 0.28), wood, bevel=0.02),
        geo.box(f"{name}_crb", (0.60, 0.48, 0.06), (0, 0, 0.53), trim),
        # Open briefcase base sitting cleanly on top of crate (z = 0.56)
        geo.box(f"{name}_bb", (0.44, 0.30, 0.08), (0, 0, 0.60), leath, bevel=0.015),
        # Popped-open briefcase lid tilted back toward Hank (+Y)
        geo.box(f"{name}_bl", (0.44, 0.05, 0.28), (0, 0.14, 0.75), leath, rot=(-0.22, 0, 0), bevel=0.015),
        # Brass latches + crisp white papers spilling out
        geo.box(f"{name}_lt1", (0.045, 0.02, 0.03), (-0.12, -0.155, 0.61), brass),
        geo.box(f"{name}_lt2", (0.045, 0.02, 0.03), (0.12, -0.155, 0.61), brass),
        geo.box(f"{name}_p1", (0.28, 0.20, 0.025), (-0.03, -0.01, 0.65), pap, rot=(0, 0, 0.12)),
        geo.box(f"{name}_p2", (0.24, 0.18, 0.015), (0.06, -0.04, 0.665), pap, rot=(0.08, 0, -0.22)),
    ]
    _fin_prop(root, ps, ink=0.004)
    return root


# ---------------------------------------------------------------------------
# Shared staging, prop-grip, and acting helpers
# ---------------------------------------------------------------------------
def _prop(kind, name):
    """Build a verified library prop and return (obj, body_grip_vec, hand_rot_mat)."""
    return libprops.make(kind, name, None), *libprops.hold(kind)


def _pose_props(fig, kw, r_prop=None, l_prop=None, r_off=(0, 0, 0), l_off=(0, 0, 0),
                r_hand="rest", l_hand="rest", r_rot_extra=None, l_rot_extra=None):
    """Two-pass pose so fig.M['body'] is current before attaching hand_props."""
    base_hands = {"R": r_hand, "L": l_hand}
    fig.pose(**kw, hands=base_hands)
    if r_prop is None and l_prop is None:
        return
    hands = dict(base_hands)
    hp = {}
    if r_prop is not None:
        ob, grip, rot = r_prop
        g = Vector((grip.x + r_off[0], grip.y + r_off[1], grip.z + r_off[2]))
        hands["R"] = fig.M["body"] @ g
        hp["R"] = (ob, rot @ r_rot_extra if r_rot_extra is not None else rot)
    if l_prop is not None:
        ob, grip, rot = l_prop
        g = Vector((-grip.x + l_off[0], grip.y + l_off[1], grip.z + l_off[2]))
        hands["L"] = fig.M["body"] @ g
        hp["L"] = (ob, rot @ l_rot_extra if l_rot_extra is not None else rot)
    fig.pose(**kw, hands=hands, hand_props=hp)


def _talk_mouth(f, seed=0, fallback="smile"):
    k = (int(f) // 4 + seed) % 5
    return ("talk_A", "talk_E", "talk_O", "talk_A", fallback)[k]


def _decoy_limp(guard, loc, yaw=0.0, sit=None, lean=0.12, roll=0.10, head=(0.10, 0.24, 0.20),
                briefcase=None, r_off=(0.0, 0.0, -0.02), chain=None):
    """Bloodless Inkwell Boulevard decoy pose: eyes shut, flat brows, zero idle fidget."""
    guard.idle_amt = 0.0
    kw = dict(loc=loc, yaw=yaw, lean=lean, body_roll=roll, head=head)
    if sit is not None:
        kw["sit"] = sit
    _pose_props(guard, kw, r_prop=briefcase, r_off=r_off, r_hand="rest", l_hand="rest")
    guard.set_face(eyes="closed", brows="flat", mouth="neutral")
    if chain is not None and briefcase is not None:
        _, grip, _ = briefcase
        g = Vector((grip.x + r_off[0], grip.y + r_off[1], grip.z + r_off[2]))
        chain.location = guard.M["body"] @ g + Vector((0, 0, 0.04))
        chain.rotation_euler = (0.0, 0.0, yaw)


def _decoy_float(guard, x, y, f, yaw=0.25, briefcase=None, chain=None, seed=0):
    """Buoyant half-submerged float at water surface z=0.0 with briefcase visibly bobbing ABOVE water."""
    guard.idle_amt = 0.0
    bob = 0.024 * math.sin(f * 0.11 + seed)
    sway = 0.04 * math.sin(f * 0.07 + seed * 1.7)
    kw = dict(
        loc=(x, y, -0.64 + bob),
        yaw=yaw + sway,
        lean=-0.20 + 0.03 * math.cos(f * 0.09 + seed),
        body_roll=0.16 + 0.04 * math.sin(f * 0.08 + seed),
        head=(0.06, -0.04, 0.14),
    )
    # Keep briefcase lifted cleanly above the z=0.0 waterline so it visibly floats beside his shoulder!
    r_off = (0.14, -0.06, 0.18 + bob)
    _pose_props(guard, kw, r_prop=briefcase, r_off=r_off, r_hand="rest", l_hand="rest")
    guard.set_face(eyes="closed", brows="flat", mouth="neutral")
    if chain is not None and briefcase is not None:
        _, grip, _ = briefcase
        g = Vector((grip.x + r_off[0], grip.y + r_off[1], grip.z + r_off[2]))
        chain.location = guard.M["body"] @ g + Vector((0, 0, 0.03))
        chain.rotation_euler = (0.0, 0.0, yaw + sway)


def _finish(sc, cam, keys, f, drift=0.0012, sway=0.004, orbit=0.0015):
    anim.apply_cam(cam, keys, f, drift=drift, sway=sway, orbit=orbit)
    K.update_rig(sc)


# ---------------------------------------------------------------------------
# ACT I — HOOK (marina night) & PROBLEM SETUP (police_station, bank_lobby, beach)
# ---------------------------------------------------------------------------
def build_S01(sc, cam):
    """S01 (0-65): marina night, Medium — Scroll-stopping hook: Dana & Benji dress up slumped decoy with briefcase waiting."""
    info = K.load_set(sc, "marina", "night")
    dana, benji, guard = K.cast("cop_dana"), K.cast("rookie_cop"), K.cast("guard")
    # Briefcase resting visibly on the dock right beside guard's feet (foreshadowing!)
    brief_wait = libprops.make("briefcase", "S01_brief_wait", None)
    d0 = K.spot(info, "dock_main")
    brief_wait.location = Vector((d0[0] + 0.28, d0[1] - 0.36, d0[2] + 0.18))
    brief_wait.rotation_euler = (0.0, 0.0, 0.35)
    # Crisp 0.68 m separation so all 3 silhouettes & faces read cleanly
    p_dana = (d0[0] - 0.68, d0[1] + 0.05, d0[2])
    p_guard = (d0[0], d0[1], d0[2])
    p_benji = (d0[0] + 0.68, d0[1] + 0.05, d0[2])
    keys = anim.CamKeys(
        (0, (0.62, -1.05, 1.48), (0.0, 1.25, 1.12), 36),
        (65, (0.48, -0.78, 1.46), (0.0, 1.25, 1.14), 40),
    )

    def update(f):
        t = anim.smooth((f - 6) / 48)
        fidget = 0.025 * math.sin(f * 0.24)
        _decoy_limp(guard, p_guard, yaw=0.06, lean=0.14, roll=0.10, head=(0.06, 0.24 - 0.10 * t, 0.18 - 0.08 * t))
        collar_pt = Vector((p_guard[0] - 0.18, p_guard[1] - 0.14, p_guard[2] + 0.88 + fidget))
        dana.pose(
            loc=p_dana, yaw=0.58, weight=0.45, lean=0.06,
            head=(-0.22, 0.02, 0.0), hands={"R": collar_pt, "L": "hip"},
        )
        dana.set_face(eyes=anim.blink_eyes(int(f), "half", 3), brows="cocky", mouth="grin")
        cap_pt = Vector((p_guard[0] + 0.18, p_guard[1] - 0.12, p_guard[2] + 0.98 - fidget))
        benji.pose(
            loc=p_benji, yaw=-0.58, weight=-0.4, lean=0.05,
            head=(0.22, 0.02, 0.0), hands={"L": cap_pt, "R": "hip"},
        )
        benji.set_face(eyes=anim.blink_eyes(int(f), "open", 9), brows="raised", mouth="smile")
        _finish(sc, cam, keys, f)

    return update


def build_S02(sc, cam):
    """S02 (65-101): marina night, Wide — Unobstructed 3/4 diagonal: Dana & Benji left, floating decoy + ripples right!"""
    K.load_set(sc, "marina", "night")
    dana, benji, guard = K.cast("cop_dana"), K.cast("rookie_cop"), K.cast("guard")
    brief = _prop("briefcase", "S02_brief")
    chain = _make_wrist_chain("S02_chain")
    rip = _make_water_ripples("S02", (-0.15, 10.0), r0=0.42, r1=0.72)
    peli = animals.Animal.from_library("pelican")
    # Camera placed cleanly on Pier1 looking slightly diagonal so Dana/Benji (left) NEVER hide guard in water (right-center)!
    keys = anim.CamKeys(
        (65, (0.02, 4.45, 1.58), (-0.42, 9.20, 0.62), 30),
        (101, (0.08, 4.05, 1.66), (-0.36, 9.55, 0.58), 28),
    )

    def update(f):
        t = anim.smooth((f - 65) / 36)
        gx, gy = -0.10 + 0.25 * t, 9.85 + 1.05 * t
        dana.pose(
            loc=(-0.92, 6.85, 0.41), yaw=-2.25, weight=0.4,
            head=(-0.22, 0.06, 0.0), hands={"R": "hip", "L": "rest"},
        )
        dana.set_face(eyes=anim.blink_eyes(int(f), "half", 4), brows="cocky", mouth="smirk")
        benji.pose(
            loc=(-0.82, 7.60, 0.41), yaw=-2.45, weight=-0.35,
            head=(-0.18, 0.08, 0.0), hands={"R": "rest", "L": "hip"},
        )
        benji.set_face(eyes=anim.blink_eyes(int(f), "open", 11), brows="raised", mouth="talk_O")
        _decoy_float(guard, gx, gy, f, yaw=0.42, briefcase=brief, chain=chain, seed=2)
        _update_ripples(rip, gx, gy, f, seed=2)
        peli.pose(loc=(-1.25, 8.6, 1.62), yaw=-0.55, walk=None, t=float(f), head_turn=0.18 * math.sin(f * 0.08))
        _finish(sc, cam, keys, f)

    return update


def build_S03(sc, cam):
    """S03 (101-142): police_station day, Wide — Bustling Allied HQ closer establishing with big island map on FrontDesk."""
    info = K.load_set(sc, "police_station", "day")
    dana, viv, benji = K.cast("cop_dana"), K.cast("lawyer"), K.cast("rookie_cop")
    # Background officer for HQ life!
    bg_cop = K.cast("cop")
    _place_table_map("S03_deskmap", (-0.15, 5.10, 1.076), yaw=0.08, scale=1.75)
    pad = _prop("notepad", "S03_pad")
    fd = K.spot(info, "front_desk")
    dk = K.spot(info, "desk_clerk")
    nb = K.spot(info, "notice_board")
    # Much tighter wide cutting dead ceiling/floor so characters + island map fill frame!
    keys = anim.CamKeys(
        (101, (0.55, 2.05, 1.62), (-0.08, 5.15, 1.00), 27),
        (142, (0.42, 2.38, 1.56), (-0.06, 5.15, 1.02), 29),
    )

    def update(f):
        t = anim.smooth((f - 101) / 41)
        dana.pose(
            loc=(-0.62, fd[1] + 0.10, 0.0), yaw=-0.55, weight=0.45, lean=0.06,
            head=(-0.18 + 0.10 * t, 0.08, 0.0),
            hands={"R": Vector((-0.20, 5.02, 1.12)), "L": "hip"},
        )
        dana.set_face(eyes=anim.blink_eyes(int(f), "open", 5), brows="raised", mouth=_talk_mouth(f, 1, "grin"))
        viv.pose(
            loc=(0.42, fd[1] + 0.12, 0.0), yaw=0.58, weight=-0.4, lean=0.06,
            head=(0.20, 0.08, 0.0), hands={"R": "cross", "L": "cross"},
        )
        viv.set_face(eyes=anim.blink_eyes(int(f), "half", 12), brows="neutral", mouth="smile")
        _pose_props(
            benji,
            dict(loc=(dk[0] + 0.45, dk[1] - 0.25, 0.0), yaw=0.12, weight=0.3, head=(-0.06, 0.12, 0.0)),
            l_prop=pad, l_off=(0.04, -0.02, 0.06),
            r_hand=("local", (0.06, -0.26, 0.05 + 0.02 * math.sin(f * 0.45))),
        )
        benji.set_face(eyes=anim.blink_eyes(int(f), "open", 8), brows="raised", mouth="neutral")
        # Background officer inspecting notice board
        bg_cop.pose(loc=(nb[0] + 0.5, nb[1] - 0.5, 0.0), yaw=math.pi - 0.3, weight=0.35,
                    head=(0.2 * math.sin(f * 0.08), -0.04, 0.0), hands={"R": "hip", "L": "rest"})
        bg_cop.set_face(eyes="open", brows="neutral", mouth="neutral")
        _finish(sc, cam, keys, f)

    return update


def build_S04(sc, cam):
    """S04 (142-195): police_station day, Medium — Dana holds big island map & slams target on ACC_ISLAND (f179)."""
    info = K.load_set(sc, "police_station", "day")
    dana, viv, benji = K.cast("cop_dana"), K.cast("lawyer"), K.cast("rookie_cop")
    mp = _held_map("S04_map", scale=1.18)
    pad = _prop("notepad", "S04_pad")
    fd = K.spot(info, "front_desk")
    dk = K.spot(info, "desk_clerk")
    # Distinct angled 3/4 view (not identical to S27/S33!) with 0.82 m spacing
    keys = anim.CamKeys(
        (142, (-0.75, 2.35, 1.44), (0.18, 4.45, 1.04), 34),
        (195, (-0.52, 2.65, 1.42), (0.15, 4.45, 1.06), 38),
    )

    def update(f):
        tap = anim.out_back((f - ACC_ISLAND) / 7.0) if f >= ACC_ISLAND else 0.0
        nod = 0.08 * math.sin(min(1.0, max(0.0, (f - ACC_ISLAND) / 10.0)) * math.pi)
        _pose_props(
            dana,
            dict(loc=(-0.22, fd[1], 0.0), yaw=-0.26, weight=0.45, lean=0.05 + 0.05 * tap,
                 head=(-0.10, 0.03 + nod, 0.0)),
            l_prop=mp, l_off=(0.10, -0.06, 0.06),
            r_hand=("local", (0.04 - 0.14 * tap, -0.34 - 0.04 * tap, 0.08 - 0.03 * tap)),
        )
        dana.set_face(
            eyes=anim.blink_eyes(int(f), "open", 3),
            brows="angry" if f >= ACC_ISLAND else "raised",
            mouth="shout" if ACC_ISLAND <= f < ACC_ISLAND + 12 else "talk_O",
        )
        viv.pose(
            loc=(0.62, fd[1] + 0.10, 0.0), yaw=0.48, weight=-0.4,
            head=(0.24, 0.04 + 0.06 * tap, 0.0), hands={"R": "hip", "L": "rest"},
        )
        viv.set_face(eyes=anim.blink_eyes(int(f), "open", 9), brows="raised" if f >= ACC_ISLAND else "neutral", mouth="smile")
        _pose_props(
            benji,
            dict(loc=(dk[0] + 0.75, dk[1], 0.0), yaw=0.05, head=(0.0, 0.10, 0.0)),
            r_prop=pad, r_off=(0.0, -0.02, 0.05), l_hand="rest",
        )
        benji.set_face(eyes=anim.blink_eyes(int(f), "open", 14), brows="raised", mouth="neutral")
        _finish(sc, cam, keys, f)

    return update


def build_S05(sc, cam):
    """S05 (195-239): police_station day, Close — Crisp 0.80 m spaced two-shot: Dana determined, Vivian grips clipboard."""
    info = K.load_set(sc, "police_station", "day")
    dana, viv = K.cast("cop_dana"), K.cast("lawyer")
    clip = _prop("clipboard", "S05_clip")
    fd = K.spot(info, "front_desk")
    # 0.82 m spacing + 39-42mm lens -> ZERO head overlap, generous left/right margin
    keys = anim.CamKeys(
        (195, (0.92, 2.35, 1.38), (0.35, 4.45, 1.05), 39),
        (239, (0.82, 2.60, 1.37), (0.35, 4.45, 1.07), 42),
    )

    def update(f):
        t = anim.smooth((f - 195) / 44)
        dana.pose(
            loc=(-0.06, fd[1], 0.0), yaw=-0.22, weight=0.4, lean=0.07 * t,
            head=(-0.10, 0.02, -0.04),
            hands={"R": ("local", (0.24, -0.28, 0.08 - 0.03 * math.sin(f * 0.25))), "L": "hip"},
        )
        dana.set_face(eyes=anim.blink_eyes(int(f), "squint", 4), brows="angry", mouth="grit")
        _pose_props(
            viv,
            dict(loc=(0.76, fd[1] + 0.08, 0.0), yaw=0.28, weight=-0.35, head=(0.18, 0.02, 0.0)),
            l_prop=clip, l_off=(0.06, -0.04, 0.08), r_hand="hip",
        )
        viv.set_face(eyes=anim.blink_eyes(int(f), "half", 11), brows="angry", mouth="grit" if t > 0.5 else "frown")
        _finish(sc, cam, keys, f)

    return update


def build_S06(sc, cam):
    """S06 (239-292): bank_lobby night, Medium — Rival HQ Boone & Clay cleanly BEHIND writing island over tactical map."""
    K.load_set(sc, "bank_lobby", "night")
    boone, clay = K.cast("swamp_sheriff"), K.cast("trooper")
    # Lay tactical map right on top of the green marble writing island (center -1.75, 3.6, top z=1.01)!
    _place_table_map("S06_map", (-1.75, 3.55, 1.018), yaw=0.05, scale=1.65)
    # Stand cleanly BEHIND the island (y = 4.38 > 4.00) with 0.88 m spacing -> ZERO clipping, ZERO hat overlap!
    keys = anim.CamKeys(
        (239, (-1.65, 1.65, 1.54), (-1.75, 4.10, 1.10), 34),
        (292, (-1.72, 1.98, 1.52), (-1.75, 4.10, 1.12), 38),
    )

    def update(f):
        t = anim.smooth((f - 239) / 53)
        boone.pose(
            loc=(-2.18, 4.38, 0.0), yaw=-0.18, weight=0.45, lean=0.10 * t,
            head=(-0.16 + 0.12 * t, 0.08, 0.0),
            hands={"R": Vector((-1.92, 3.72, 1.05)), "L": "hip"},
        )
        boone.set_face(eyes=anim.blink_eyes(int(f), "squint", 6), brows="angry", mouth="frown")
        clay.pose(
            loc=(-1.30, 4.38, 0.0), yaw=0.26, weight=-0.4, lean=0.08,
            head=(0.20, 0.08, 0.0), hands={"R": "cross", "L": "cross"},
        )
        clay.set_face(eyes=anim.blink_eyes(int(f), "half", 13), brows="angry", mouth="grit")
        _finish(sc, cam, keys, f)

    return update


def build_S07(sc, cam):
    """S07 (292-328): beach_boulevard day, Wide — Tighter heroic-villain Rival squad braced on sunny promenade."""
    info = K.load_set(sc, "beach_boulevard", "day")
    boone = K.cast("swamp_sheriff")
    clay = K.cast("trooper")
    teo = K.cast("bouncer")
    ex = K.cast("extra1")
    gull = animals.Animal.from_library("gull")
    mp = _held_map("S07_map", scale=1.0)
    walkie = _prop("walkie", "S07_walkie")
    mid = K.spot(info, "lineup_mid")
    # Much closer wide (y = -1.65 instead of -3.15) with dynamic staggered V-formation!
    keys = anim.CamKeys(
        (292, (0.28, -1.70, 1.44), (0.0, 1.4, 0.98), 27),
        (328, (-0.10, -1.42, 1.42), (0.0, 1.4, 1.00), 29),
    )

    def update(f):
        _pose_props(
            boone,
            dict(loc=(-0.44, mid[1] - 0.25, mid[2]), yaw=-0.06, weight=0.4, lean=0.05, head=(0.04, 0.0, 0.0)),
            r_prop=mp, r_off=(0.02, -0.02, 0.02), l_hand="hip",
        )
        boone.set_face(eyes=anim.blink_eyes(int(f), "squint", 5), brows="angry", mouth="frown")
        clay.pose(
            loc=(0.44, mid[1] - 0.15, mid[2]), yaw=0.08, weight=-0.4, lean=0.04,
            head=(-0.05, 0.0, 0.0), hands={"R": "cross", "L": "cross"},
        )
        clay.set_face(eyes=anim.blink_eyes(int(f), "squint", 9), brows="angry", mouth="grit")
        teo.pose(
            loc=(-1.22, mid[1] + 0.35, mid[2]), yaw=-0.12, weight=0.35,
            head=(0.06, 0.0, 0.0), hands={"R": "cross", "L": "cross"},
        )
        teo.set_face(eyes=anim.blink_eyes(int(f), "squint", 2), brows="angry", mouth="frown")
        _pose_props(
            ex,
            dict(loc=(1.18, mid[1] + 0.40, mid[2]), yaw=0.14, weight=-0.3, head=(-0.08, 0.02, 0.0)),
            r_prop=walkie, r_off=(-0.02, -0.02, 0.06), l_hand="hip",
        )
        ex.set_face(eyes=anim.blink_eyes(int(f), "open", 13), brows="angry", mouth="neutral")
        gull.pose(loc=(0.65, -0.20, 0.15), yaw=-0.7, walk=None, t=float(f), head_turn=0.25 * math.sin(f * 0.12))
        _finish(sc, cam, keys, f)

    return update


# ---------------------------------------------------------------------------
# ACT II — BUILDING THE FAKE IDENTITY (pawn_shop day, S08-S15 — 4 camera angles!)
# ---------------------------------------------------------------------------
def build_S08(sc, cam):
    """S08 (328-369): pawn_shop day, Wide — Closer establishing: guard sits front-center on wooden stool, Dana gestures, Benji preps."""
    info = K.load_set(sc, "pawn_shop", "day")
    dana, benji, guard = K.cast("cop_dana"), K.cast("rookie_cop"), K.cast("guard")
    _make_stool("S08_stool", (0.62, 2.75, 0.0), h=0.56)
    pad = _prop("notepad", "S08_pad")
    cf = K.spot(info, "case_front")
    bc = K.spot(info, "behind_counter")
    # Closer wide so all 3 characters are big, readable, and funny!
    keys = anim.CamKeys(
        (328, (0.95, 0.55, 1.48), (0.05, 3.10, 0.94), 27),
        (369, (0.78, 0.82, 1.44), (0.05, 3.10, 0.96), 29),
    )

    def update(f):
        t = anim.smooth((f - 328) / 41)
        dana.pose(
            loc=(cf[0] - 0.38, cf[1] - 0.10, 0.0), yaw=-0.45, weight=0.45,
            head=(-0.22, 0.02, 0.0),
            hands={"R": ("local", (0.34, -0.24, 0.10 + 0.04 * t)), "L": "hip"},
        )
        dana.set_face(eyes=anim.blink_eyes(int(f), "open", 4), brows="raised", mouth="grin")
        _pose_props(
            benji,
            dict(loc=(bc[0] - 0.30, bc[1] - 0.15, 0.0), yaw=0.05, weight=-0.3, lean=0.08, head=(0.08, 0.10, 0.0)),
            r_prop=pad, r_off=(0.0, -0.04, 0.05), l_hand="rest",
        )
        benji.set_face(eyes=anim.blink_eyes(int(f), "open", 7), brows="raised", mouth="smile")
        _decoy_limp(guard, (0.62, 2.75, 0.0), yaw=0.22, sit=0.56, lean=0.16, roll=0.18, head=(0.12, 0.26, 0.24))
        _finish(sc, cam, keys, f)

    return update


def build_S09(sc, cam):
    """S09 (369-428): pawn_shop day, Medium (Angle B: toward barred window/left) — Benji holds big laminated ID card proudly."""
    info = K.load_set(sc, "pawn_shop", "day")
    benji, dana = K.cast("rookie_cop"), K.cast("cop_dana")
    id_card = _held_fake_id("S09_id")
    cf = K.spot(info, "case_front")
    # Distinct angle looking left-diagonal toward sunny barred window & guitars; 0.80 m spacing
    keys = anim.CamKeys(
        (369, (1.15, 1.05, 1.36), (-0.45, 2.95, 1.00), 35),
        (428, (0.95, 1.32, 1.35), (-0.45, 2.95, 1.02), 39),
    )

    def update(f):
        lift = anim.smooth((f - 375) / 22)
        _pose_props(
            benji,
            dict(loc=(cf[0] - 0.45, cf[1], 0.0), yaw=-0.28, weight=0.4, head=(-0.15, 0.02, 0.0)),
            r_prop=id_card, r_off=(0.06, -0.06, 0.04 + 0.08 * lift), l_hand="hip",
        )
        benji.set_face(eyes=anim.blink_eyes(int(f), "happy" if lift > 0.6 else "open", 5), brows="raised", mouth="grin")
        dana.pose(
            loc=(cf[0] + 0.36, cf[1] + 0.08, 0.0), yaw=0.45, weight=-0.45, lean=0.07 * lift,
            head=(0.24, 0.04, -0.05), hands={"R": "cross", "L": "cross"},
        )
        dana.set_face(eyes=anim.blink_eyes(int(f), "squint", 11), brows="cocky", mouth="smirk")
        _finish(sc, cam, keys, f)

    return update


def build_S10(sc, cam):
    """S10 (428-484): pawn_shop day, Close (Angle C: toward TV wall!) — Dana warns with raised hand & ID on ACC_NAKLI (f457)."""
    info = K.load_set(sc, "pawn_shop", "day")
    dana, benji = K.cast("cop_dana"), K.cast("rookie_cop")
    id_card = _held_fake_id("S10_id")
    fx.sweat(benji, "S10_sweatB", 448, 488, n=3, r=0.014, period=24)
    cf = K.spot(info, "case_front")
    # Distinct right-angled close-up showing glowing retro TV wall behind instead of guitars!
    keys = anim.CamKeys(
        (428, (-1.10, 1.65, 1.32), (0.05, 3.05, 1.04), 44),
        (484, (-0.96, 1.88, 1.32), (0.05, 3.05, 1.06), 49),
    )

    def update(f):
        accent = anim.out_back((f - ACC_NAKLI) / 7.0) if f >= ACC_NAKLI else 0.0
        wag = 0.05 * math.sin((f - ACC_NAKLI) * 0.55) if f >= ACC_NAKLI else 0.0
        _pose_props(
            dana,
            dict(loc=(-0.10, cf[1], 0.0), yaw=0.42, weight=0.35, lean=0.06 * accent,
                 head=(-0.10 + 0.06 * accent, 0.02 - 0.04 * accent, 0.06 * accent)),
            l_prop=id_card, l_off=(-0.02, -0.04, 0.06),
            # High, unmistakable shoulder-side warning finger clearly silhouetted against the background!
            r_hand=("local", (0.30 + wag, -0.22, 0.14 + 0.08 * accent)),
        )
        dana.set_face(
            eyes=anim.blink_eyes(int(f), "open", 3),
            brows="cocky" if f >= ACC_NAKLI else "angry",
            mouth="shout" if f >= ACC_NAKLI else "grit",
        )
        # Nervous Benji visible in background right for depth & comedy
        benji.pose(loc=(0.95, 4.45, 0.0), yaw=0.35, crouch=0.04, head=(0.15, 0.08, 0.0), hands={"R": "cross", "L": "cross"})
        benji.set_face(eyes="wide", brows="sad", mouth="frown")
        _finish(sc, cam, keys, f)

    return update


def build_S11(sc, cam):
    """S11 (484-530): pawn_shop day, Medium — Benji sweats (3D fx.sweat) gulping while Vivian checks watch impatiently."""
    info = K.load_set(sc, "pawn_shop", "day")
    benji, viv = K.cast("rookie_cop"), K.cast("lawyer")
    pad = _prop("notepad", "S11_pad")
    fx.sweat(benji, "S11_sweat", 480, 536, n=4, r=0.015, period=24)
    cf = K.spot(info, "case_front")
    # Slightly higher comedic angle + 0.82 m spacing
    keys = anim.CamKeys(
        (484, (0.32, 0.78, 1.48), (-0.18, 2.95, 0.98), 36),
        (530, (0.22, 1.05, 1.44), (-0.18, 2.95, 1.00), 40),
    )

    def update(f):
        gulp = math.sin(min(1.0, max(0.0, (f - 498) / 14.0)) * math.pi)
        _pose_props(
            benji,
            dict(loc=(cf[0] - 0.34, cf[1], 0.0), yaw=0.14, weight=-0.35, crouch=0.05 * gulp,
                 head=(-0.10, 0.06 + 0.05 * gulp, 0.06)),
            r_prop=pad, r_off=(-0.02, -0.04, 0.06), l_hand=("local", (-0.16, -0.22, 0.06)),
        )
        benji.set_face(eyes="wide", brows="sad", mouth="shock" if gulp > 0.35 else "frown")
        viv.pose(
            loc=(cf[0] + 0.48, cf[1] + 0.08, 0.0), yaw=0.38, weight=0.5,
            head=(0.24, 0.05, -0.05),
            hands={"R": "hip", "L": ("local", (-0.18, -0.28, 0.08 + 0.02 * math.sin(f * 0.55)))},
        )
        viv.set_face(eyes=anim.blink_eyes(int(f), "half", 12), brows="angry", mouth="frown")
        _finish(sc, cam, keys, f)

    return update


def build_S12(sc, cam):
    """S12 (530-579): pawn_shop day, Close — Pocket beat 1: Benji holds BIG pink heart love letter toward slumped guard (0.82 m apart!)."""
    info = K.load_set(sc, "pawn_shop", "day")
    benji, guard = K.cast("rookie_cop"), K.cast("guard")
    letter = _held_love_letter("S12_letter")
    _make_stool("S12_stool", (0.35, 2.85, 0.0), h=0.56)
    p_benji = (-0.48, 2.85, 0.0)
    p_guard = (0.35, 2.85, 0.0)
    # 0.83 m spacing, 38-41mm lens -> ZERO head collision, pink heart letter dead-center in clear silhouette!
    keys = anim.CamKeys(
        (530, (-0.36, 0.86, 1.32), (-0.06, 2.85, 0.99), 38),
        (579, (-0.26, 1.08, 1.30), (-0.06, 2.85, 1.01), 41),
    )

    def update(f):
        tuck = anim.smooth((f - 540) / 28)
        _decoy_limp(guard, p_guard, yaw=0.22, sit=0.56, lean=0.12, roll=0.14, head=(0.06, 0.24, 0.18))
        _pose_props(
            benji,
            dict(loc=p_benji, yaw=-0.38, weight=0.4, lean=0.06 * tuck, head=(-0.18, 0.04, 0.0)),
            r_prop=letter, r_off=(0.12 + 0.08 * tuck, -0.06, 0.08 - 0.02 * tuck),
            l_hand="hip",
        )
        benji.set_face(eyes=anim.blink_eyes(int(f), "happy" if tuck > 0.5 else "open", 4), brows="raised", mouth="grin")
        _finish(sc, cam, keys, f)

    return update


def build_S13(sc, cam):
    """S13 (579-612): pawn_shop day, Medium — Pocket beat 2 (Angle D: reverse 3/4!): Vivian holds gold-red theatre ticket."""
    info = K.load_set(sc, "pawn_shop", "day")
    viv, guard = K.cast("lawyer"), K.cast("guard")
    ticket = _held_theatre_ticket("S13_ticket")
    _make_stool("S13_stool", (-0.42, 2.85, 0.0), h=0.56)
    p_guard = (-0.42, 2.85, 0.0)
    p_viv = (0.42, 2.85, 0.0)
    # Reverse 3/4 right angle looking toward sunny left wall; 0.84 m spacing!
    keys = anim.CamKeys(
        (579, (0.82, 0.88, 1.34), (0.0, 2.85, 0.98), 36),
        (612, (0.68, 1.15, 1.32), (0.0, 2.85, 1.00), 40),
    )

    def update(f):
        slip = anim.smooth((f - 584) / 22)
        _decoy_limp(guard, p_guard, yaw=-0.20, sit=0.56, lean=0.12, roll=-0.14, head=(-0.06, 0.24, -0.18))
        _pose_props(
            viv,
            dict(loc=p_viv, yaw=0.38, weight=-0.4, lean=0.05 * slip, head=(0.20, 0.04, 0.0)),
            l_prop=ticket, l_off=(-0.12 - 0.08 * slip, -0.06, 0.08),
            r_hand="hip",
        )
        viv.set_face(eyes=anim.blink_eyes(int(f), "half", 9), brows="cocky", mouth="grin")
        _finish(sc, cam, keys, f)

    return update


def build_S14(sc, cam):
    """S14 (612-664): pawn_shop day, Close — Pocket beat 3: Dana dangles absurdly long unpaid tailor's bill (0.82 m apart!)."""
    info = K.load_set(sc, "pawn_shop", "day")
    dana, guard = K.cast("cop_dana"), K.cast("guard")
    tailor_bill = _held_tailor_bill("S14_bill")
    _make_stool("S14_stool", (0.40, 2.85, 0.0), h=0.56)
    p_dana = (-0.44, 2.85, 0.0)
    p_guard = (0.40, 2.85, 0.0)
    # 0.84 m spacing, 38-41mm lens -> long dangling red-stamped bill reads loud & clear with full head margins!
    keys = anim.CamKeys(
        (612, (-0.12, 0.80, 1.34), (-0.02, 2.85, 0.97), 38),
        (664, (-0.06, 1.02, 1.32), (-0.02, 2.85, 0.99), 41),
    )

    def update(f):
        sway = 0.05 * math.sin(f * 0.24)
        _decoy_limp(guard, p_guard, yaw=0.22, sit=0.56, lean=0.12, roll=0.15, head=(0.06, 0.24, 0.18))
        _pose_props(
            dana,
            dict(loc=p_dana, yaw=-0.26, weight=0.35, head=(-0.10, 0.02, -0.04)),
            r_prop=tailor_bill, r_off=(0.14 + sway, -0.06, 0.14),
            l_hand="hip",
        )
        dana.set_face(eyes=anim.blink_eyes(int(f), "half", 2), brows="cocky", mouth="grin")
        _finish(sc, cam, keys, f)

    return update


def build_S15(sc, cam):
    """S15 (664-708): pawn_shop day, Medium — Comedic payoff: Dana & Benji crack matching grins (ACC_BAAKI f692), guard behind!"""
    info = K.load_set(sc, "pawn_shop", "day")
    dana, benji, guard = K.cast("cop_dana"), K.cast("rookie_cop"), K.cast("guard")
    _make_stool("S15_stool", (0.0, 3.30, 0.0), h=0.56)
    cf = K.spot(info, "case_front")
    # Low comedic two-shot angle, 0.82 m spacing, slumped guard peeking hilariously between them!
    keys = anim.CamKeys(
        (664, (0.05, 0.65, 1.18), (0.0, 2.85, 1.00), 36),
        (708, (0.02, 0.92, 1.20), (0.0, 2.85, 1.02), 40),
    )

    def update(f):
        grin = anim.out_back((f - ACC_BAAKI) / 6.0) if f >= ACC_BAAKI else 0.0
        dana.pose(
            loc=(-0.44, cf[1] - 0.15, 0.0), yaw=-0.16 - 0.12 * grin, weight=0.45,
            head=(-0.10 - 0.12 * grin, -0.02, -0.06 * grin),
            hands={"R": "cross", "L": "cross"},
        )
        dana.set_face(
            eyes="happy" if f >= ACC_BAAKI else anim.blink_eyes(int(f), "half", 3),
            brows="cocky",
            mouth="grin",
        )
        benji.pose(
            loc=(0.44, cf[1] - 0.15, 0.0), yaw=0.16 + 0.12 * grin, weight=-0.45,
            head=(0.10 + 0.12 * grin, -0.02, 0.06 * grin),
            hands={"R": "hip", "L": "hip"},
        )
        benji.set_face(
            eyes="happy" if f >= ACC_BAAKI else anim.blink_eyes(int(f), "open", 8),
            brows="raised",
            mouth="grin",
        )
        _decoy_limp(guard, (0.0, 3.30, 0.0), yaw=0.05, sit=0.56, lean=0.15, roll=0.22, head=(0.10, 0.25, 0.26))
        _finish(sc, cam, keys, f)

    return update


# ---------------------------------------------------------------------------
# ACT III — THE OCEAN DROP & COVER STORY (marina & airboat_dock night, S16-S21)
# ---------------------------------------------------------------------------
def build_S16(sc, cam):
    """S16 (708-759): marina night, Medium — Vivian slides big tactical map into leather briefcase cleanly above caption band."""
    info = K.load_set(sc, "marina", "night")
    viv, dana, guard = K.cast("lawyer"), K.cast("cop_dana"), K.cast("guard")
    brief = _prop("briefcase", "S16_brief")
    mp = _held_map("S16_map", scale=1.08)
    d0 = K.spot(info, "dock_main")
    # Closer framing with 0.78 m separation so briefcase & tactical map shine in warm dock light!
    keys = anim.CamKeys(
        (708, (0.72, -1.05, 1.48), (0.02, 1.25, 1.12), 36),
        (759, (0.56, -0.78, 1.46), (0.02, 1.25, 1.14), 40),
    )

    def update(f):
        pack = anim.smooth((f - 716) / 30)
        _pose_props(
            viv,
            dict(loc=(d0[0] - 0.16, d0[1], d0[2]), yaw=0.18, weight=0.35, head=(-0.06, 0.08, 0.0)),
            l_prop=brief, l_off=(0.08, -0.06, 0.10),
            r_prop=mp, r_off=(-0.14 * pack, -0.06, 0.14 - 0.08 * pack),
        )
        viv.set_face(eyes=anim.blink_eyes(int(f), "half", 5), brows="cocky", mouth="smirk")
        dana.pose(
            loc=(d0[0] + 0.62, d0[1] + 0.04, d0[2]), yaw=0.45, weight=-0.4,
            head=(0.24, 0.04, 0.0), hands={"R": "hip", "L": "rest"},
        )
        dana.set_face(eyes=anim.blink_eyes(int(f), "open", 9), brows="raised", mouth="grin")
        _decoy_limp(guard, (d0[0] - 0.92, d0[1] + 0.25, d0[2]), yaw=0.25, lean=0.14, roll=0.12)
        _finish(sc, cam, keys, f)

    return update


def build_S17(sc, cam):
    """S17 (759-794): marina night, Close — Dana chains leather briefcase HIGH to guard's wrist (zero head overlap, briefcase hero!)."""
    info = K.load_set(sc, "marina", "night")
    dana, guard = K.cast("cop_dana"), K.cast("guard")
    brief = _prop("briefcase", "S17_brief")
    chain = _make_wrist_chain("S17_chain")
    d0 = K.spot(info, "dock_main")
    p_guard = (d0[0] - 0.42, d0[1], d0[2])
    p_dana = (d0[0] + 0.42, d0[1], d0[2])
    # 0.84 m spacing + lifted briefcase & silver chain ABOVE the 70% caption band, full margins!
    keys = anim.CamKeys(
        (759, (0.44, -0.82, 1.48), (0.0, 1.25, 1.17), 38),
        (794, (0.34, -0.58, 1.46), (0.0, 1.25, 1.19), 41),
    )

    def update(f):
        tug = 0.04 * math.sin(min(1.0, max(0.0, (f - 774) / 14.0)) * math.pi)
        # Hold briefcase UP at chest height so viewer sees BOTH briefcase AND silver wrist-chain clearly!
        _decoy_limp(guard, p_guard, yaw=-0.22, lean=0.08, roll=-0.06,
                    briefcase=brief, r_off=(0.12, -0.08, 0.14 - tug), chain=chain)
        grip_pt = Vector((p_guard[0] + 0.36, p_guard[1] - 0.22, p_guard[2] + 0.96 - tug))
        dana.pose(
            loc=p_dana, yaw=0.52, weight=-0.4, lean=0.06,
            head=(0.24, 0.06, 0.0), hands={"L": grip_pt, "R": "hip"},
        )
        dana.set_face(eyes=anim.blink_eyes(int(f), "squint", 4), brows="cocky", mouth="grin")
        _finish(sc, cam, keys, f)

    return update


def build_S18(sc, cam):
    """S18 (794-836): marina night, Wide — Diagonal Pier1 watch: Dana & Vivian left, guard + briefcase + ripples drifting out right!"""
    K.load_set(sc, "marina", "night")
    dana, viv, guard = K.cast("cop_dana"), K.cast("lawyer"), K.cast("guard")
    brief = _prop("briefcase", "S18_brief")
    chain = _make_wrist_chain("S18_chain")
    rip = _make_water_ripples("S18", (-0.10, 10.0), r0=0.45, r1=0.78)
    keys = anim.CamKeys(
        (794, (0.04, 4.40, 1.58), (-0.42, 9.25, 0.62), 30),
        (836, (0.10, 3.95, 1.68), (-0.34, 9.65, 0.56), 28),
    )

    def update(f):
        t = anim.smooth((f - 794) / 42)
        gx, gy = -0.12 + 0.32 * t, 9.85 + 1.25 * t
        dana.pose(
            loc=(-0.92, 6.80, 0.41), yaw=-2.25, weight=0.4,
            head=(-0.22, 0.06, 0.0), hands={"R": "cross", "L": "cross"},
        )
        dana.set_face(eyes=anim.blink_eyes(int(f), "half", 3), brows="flat", mouth="smirk")
        viv.pose(
            loc=(-0.82, 7.60, 0.41), yaw=-2.45, weight=-0.35,
            head=(-0.18, 0.06, 0.0), hands={"R": "hip", "L": "rest"},
        )
        viv.set_face(eyes=anim.blink_eyes(int(f), "half", 11), brows="neutral", mouth="smirk")
        _decoy_float(guard, gx, gy, f, yaw=0.28, briefcase=brief, chain=chain, seed=5)
        _update_ripples(rip, gx, gy, f, seed=5)
        _finish(sc, cam, keys, f)

    return update


def build_S19(sc, cam):
    """S19 (836-898): airboat_dock night, Medium — Dark moonlit cypress water (ZERO pink airboats!), floating decoy + briefcase + crash debris!"""
    K.load_set(sc, "airboat_dock", "night")
    guard = K.cast("guard")
    brief = _prop("briefcase", "S19_brief")
    chain = _make_wrist_chain("S19_chain")
    rip = _make_water_ripples("S19", (5.8, 5.4), r0=0.42, r1=0.72)
    deb1, deb2 = _make_crash_debris("S19_deb")
    # Open east moonlit water (x=5.8, y=5.4) looking northeast toward dark cypress silhouettes — ZERO pink airboats in frame!
    keys = anim.CamKeys(
        (836, (4.35, 2.75, 1.15), (5.85, 5.45, 0.32), 36),
        (898, (3.85, 3.05, 1.12), (5.95, 5.55, 0.34), 40),
    )

    def update(f):
        t = anim.smooth((f - 836) / 62)
        gx, gy = 5.80 + 0.22 * t, 5.40 + 0.16 * t
        _decoy_float(guard, gx, gy, f, yaw=-0.45, briefcase=brief, chain=chain, seed=9)
        _update_ripples(rip, gx, gy, f, seed=9)
        bob1 = 0.018 * math.sin(f * 0.13 + 1.1)
        bob2 = 0.016 * math.cos(f * 0.11 + 2.4)
        deb1.location = Vector((gx - 0.72, gy + 0.45, 0.015 + bob1))
        deb1.rotation_euler = (0.04 * math.sin(f * 0.1), 0.05 * math.cos(f * 0.08), 0.45)
        deb2.location = Vector((gx + 0.65, gy - 0.38, 0.015 + bob2))
        deb2.rotation_euler = (-0.04 * math.cos(f * 0.09), 0.04 * math.sin(f * 0.11), -0.62)
        _finish(sc, cam, keys, f)

    return update


def build_S20(sc, cam):
    """S20 (898-939): airboat_dock night, Close — Tight moonlit close-up on calm eyes-shut officer, bobbing briefcase & wing debris (zero pink boat!)."""
    K.load_set(sc, "airboat_dock", "night")
    guard = K.cast("guard")
    brief = _prop("briefcase", "S20_brief")
    chain = _make_wrist_chain("S20_chain")
    rip = _make_water_ripples("S20", (5.85, 5.45), r0=0.40, r1=0.68)
    deb1, deb2 = _make_crash_debris("S20_deb")
    keys = anim.CamKeys(
        (898, (4.85, 4.10, 0.92), (5.85, 5.45, 0.40), 46),
        (939, (4.95, 4.30, 0.90), (5.85, 5.45, 0.42), 51),
    )

    def update(f):
        gx, gy = 5.85, 5.45
        _decoy_float(guard, gx, gy, f, yaw=-0.52, briefcase=brief, chain=chain, seed=12)
        _update_ripples(rip, gx, gy, f, seed=12)
        deb1.location = Vector((gx - 0.52, gy + 0.55, 0.015 + 0.015 * math.sin(f * 0.12)))
        deb1.rotation_euler = (0.03, 0.04, 0.55)
        deb2.location = Vector((gx + 0.55, gy + 0.25, 0.015 + 0.015 * math.cos(f * 0.10)))
        deb2.rotation_euler = (-0.03, 0.03, -0.45)
        _finish(sc, cam, keys, f)

    return update


def build_S21(sc, cam):
    """S21 (939-977): marina night, Wide — Moonlit harbor horizon with closer drifting decoy, floating briefcase & wake ripples."""
    K.load_set(sc, "marina", "night")
    guard = K.cast("guard")
    brief = _prop("briefcase", "S21_brief")
    chain = _make_wrist_chain("S21_chain")
    rip = _make_water_ripples("S21", (-0.30, 11.4), r0=0.46, r1=0.82)
    peli = animals.Animal.from_library("pelican")
    # Closer to decoy (y=11.4 instead of 12.6) so silhouette + briefcase + ripples read clearly under the moon!
    keys = anim.CamKeys(
        (939, (-0.52, 8.65, 1.44), (-0.15, 11.8, 0.44), 27),
        (977, (-0.42, 8.95, 1.40), (0.08, 12.0, 0.46), 29),
    )

    def update(f):
        t = anim.smooth((f - 939) / 38)
        gx, gy = -0.38 + 0.65 * t, 11.2 + 0.55 * t
        _decoy_float(guard, gx, gy, f, yaw=-0.28, briefcase=brief, chain=chain, seed=15)
        _update_ripples(rip, gx, gy, f, seed=15)
        peli.pose(loc=(-1.25, 8.6, 1.62), yaw=-0.75, walk=None, t=float(f), head_turn=0.14 * math.sin(f * 0.09))
        _finish(sc, cam, keys, f)

    return update


# ---------------------------------------------------------------------------
# ACT IV — GOLDEN DAWN DISCOVERY & RIVAL INTERCEPT (S22-S24)
# ---------------------------------------------------------------------------
def build_S22(sc, cam):
    """S22 (977-1017): marina golden, Wide — 3/4 diagonal sunrise! Hank freezes facing camera-right with 3D sweat; guard + briefcase visible in water!"""
    K.load_set(sc, "marina", "golden")
    hank, guard = K.cast("fisherman"), K.cast("guard")
    rod = _prop("fishing_rod", "S22_rod")
    brief = _prop("briefcase", "S22_brief")
    chain = _make_wrist_chain("S22_chain")
    rip = _make_water_ripples("S22", (0.10, 9.70), r0=0.44, r1=0.76)
    gull = animals.Animal.from_library("gull")
    fx.sweat(hank, "S22_sweat", ACC_LAASH - 2, 1022, n=4, r=0.016, period=22)
    start = (-0.85, 5.75, 0.41)
    stop = (-0.85, 7.15, 0.41)
    # 3/4 angle so we SEE Hank's shocked wide-eyed face (left) AND floating guard+briefcase (right) simultaneously!
    keys = anim.CamKeys(
        (977, (0.04, 4.35, 1.56), (-0.42, 8.20, 0.80), 30),
        (1017, (0.02, 4.75, 1.52), (-0.36, 8.40, 0.82), 32),
    )

    def update(f):
        _decoy_float(guard, 0.08, 9.65, f, yaw=0.45, briefcase=brief, chain=chain, seed=3)
        _update_ripples(rip, 0.08, 9.65, f, seed=3)
        gull.pose(loc=(-1.25, 8.6, 1.62), yaw=-0.6, walk=None, t=float(f), head_turn=0.25 * math.sin(f * 0.14))
        if f < ACC_LAASH:
            pos, yaw = K.walk(hank, start, stop, f, 977, ACC_LAASH, hands={"L": "rest"})
            dist = (Vector(pos) - Vector(start)).length
            ph = anim.walk_phase(dist, hank.spec["lib"]["walk"].get("stride", 0.36))
            kw = dict(loc=tuple(pos), yaw=-1.35, walk=ph, head=(0.25, 0.04, 0.0))
            _pose_props(hank, kw, r_prop=rod, l_hand="rest")
            hank.set_face(eyes=anim.blink_eyes(int(f), "open", 4), brows="neutral", mouth="smile")
        else:
            jolt = anim.out_back((f - ACC_LAASH) / 6.0)
            # Hank whips around 3/4 toward camera/water so his huge shock reaction reads clearly!
            kw = dict(
                loc=stop, yaw=-0.68, weight=-0.5, lean=-0.16 * jolt,
                head=(-0.22, 0.06 - 0.06 * jolt, 0.0),
            )
            _pose_props(hank, kw, r_prop=rod, r_off=(0.08, 0.0, 0.14 * jolt),
                        l_hand=("local", (-0.30, -0.22, 0.16 * jolt)))
            hank.set_face(eyes="wide", brows="raised", mouth="shock")
        _finish(sc, cam, keys, f)

    return update


def build_S23(sc, cam):
    """S23 (1017-1081): marina golden, Close — Hank stands cleanly behind popped-open briefcase on crate pulling out BIG tactical map!"""
    info = K.load_set(sc, "marina", "golden")
    hank = K.cast("fisherman")
    mp = _held_map("S23_map", scale=1.18)
    d0 = K.spot(info, "dock_left")
    # Open briefcase on clean wooden crate right in front of Hank — ZERO crate burial/clipping!
    _make_open_briefcase_on_crate("S23_openbrief", (d0[0], d0[1] - 0.56, d0[2]))
    keys = anim.CamKeys(
        (1017, (d0[0] + 0.18, d0[1] - 1.95, 1.48), (d0[0], d0[1] - 0.15, 1.15), 40),
        (1081, (d0[0] + 0.10, d0[1] - 1.68, 1.46), (d0[0], d0[1] - 0.15, 1.18), 44),
    )

    def update(f):
        pull = anim.smooth((f - 1024) / 26)
        kw = dict(
            loc=(d0[0], d0[1], d0[2]), yaw=0.08, weight=0.3, lean=0.06 - 0.08 * pull,
            head=(-0.05, 0.08 - 0.08 * pull, 0.0),
        )
        _pose_props(
            hank, kw,
            r_prop=mp, r_off=(0.06, -0.06, 0.04 + 0.10 * pull),
            l_hand=("local", (-0.24, -0.24, 0.08 * pull)),
        )
        hank.set_face(
            eyes="wide",
            brows="raised",
            mouth="shock" if pull > 0.35 else "talk_O",
        )
        _finish(sc, cam, keys, f)

    return update


def build_S24(sc, cam):
    """S24 (1081-1130): bank_lobby night, Wide — Closer Rival HQ: Glen rushes papers to Clay & Boone with vault guard behind."""
    info = K.load_set(sc, "bank_lobby", "night")
    glen, clay, boone = K.cast("crowd_office"), K.cast("trooper"), K.cast("swamp_sheriff")
    guard_bg = K.cast("bouncer")
    papers = _prop("newspaper", "S24_papers")
    qh = K.spot(info, "queue_head")
    vd = K.spot(info, "vault_door")
    start = (qh[0] + 1.35, qh[1] - 1.15, 0.0)
    stop = (qh[0] + 0.48, qh[1] - 0.10, 0.0)
    # 1.2 m closer wide so all 3 characters + papers read big and energetic!
    keys = anim.CamKeys(
        (1081, (0.28, 3.55, 1.50), (qh[0] - 0.08, qh[1] + 0.15, 1.00), 29),
        (1130, (0.10, 3.92, 1.48), (qh[0] - 0.10, qh[1] + 0.15, 1.02), 32),
    )

    def update(f):
        pos, yaw = K.walk(glen, start, stop, f, 1081, 1110, stride=0.42, hands={"L": "rest"})
        arr = anim.smooth((f - 1106) / 10)
        gyaw = yaw + (0.68 - yaw) * arr
        dist = (Vector(pos) - Vector(start)).length
        ph = anim.walk_phase(dist, 0.42) if f < 1110 else None
        _pose_props(
            glen,
            dict(loc=tuple(pos), yaw=gyaw, walk=ph, lean=0.08 * arr, head=(-0.15 * arr, 0.04, 0.0)),
            r_prop=papers, r_off=(0.06, -0.06 * arr, 0.10 * arr), l_hand="rest",
        )
        glen.set_face(eyes="wide", brows="raised", mouth="shout")
        clay.pose(
            loc=(qh[0] - 0.25, qh[1] + 0.18, 0.0), yaw=-0.42, weight=0.4,
            head=(0.22, 0.03, 0.0), hands={"R": ("local", (0.24, -0.28, 0.08 + 0.04 * arr)), "L": "hip"},
        )
        clay.set_face(eyes=anim.blink_eyes(int(f), "open", 7), brows="raised" if arr > 0.4 else "neutral", mouth="grin")
        boone.pose(
            loc=(qh[0] - 1.05, qh[1] + 0.32, 0.0), yaw=-0.52, weight=-0.4,
            head=(0.28, 0.02, 0.0), hands={"R": "hip", "L": "hip"},
        )
        boone.set_face(eyes=anim.blink_eyes(int(f), "squint", 11), brows="cocky", mouth="grin")
        guard_bg.pose(loc=(vd[0] + 0.4, vd[1] - 0.5, 0.0), yaw=0.15, hands={"R": "cross", "L": "cross"})
        guard_bg.set_face(eyes="squint", brows="flat", mouth="neutral")
        _finish(sc, cam, keys, f)

    return update


# ---------------------------------------------------------------------------
# ACT V — THE DOUBLE BLUFF (police_station golden vs bank_lobby night, S25-S31)
# ---------------------------------------------------------------------------
def build_S25(sc, cam):
    """S25 (1130-1170): police_station golden, Wide — Tighter low-angle Allied HQ 'emergency' scramble with flying papers!"""
    info = K.load_set(sc, "police_station", "golden")
    dana, benji, viv = K.cast("cop_dana"), K.cast("rookie_cop"), K.cast("lawyer")
    bg_cop = K.cast("cop")
    walkie = _prop("walkie", "S25_walkie")
    pad = _prop("notepad", "S25_pad")
    fx.sweat(viv, "S25_sweatV", 1126, 1174, n=3, r=0.014, period=24)
    fx.burst("S25_papers", (-0.6, 5.8, 1.35), f0=1136, n=12, speed=1.3, up=1.1, spread=0.9,
             size=0.055, color="#fbf6ea", life=32, kind="bill", seed=7)
    fd = K.spot(info, "front_desk")
    dk = K.spot(info, "desk_clerk")
    nb = K.spot(info, "notice_board")
    # Closer golden low-angle wide filling frame with comic panic!
    keys = anim.CamKeys(
        (1130, (0.58, 2.00, 1.56), (0.05, 4.90, 1.00), 27),
        (1170, (0.38, 2.38, 1.50), (0.08, 4.85, 1.04), 30),
    )

    def update(f):
        wave = 0.08 * math.sin(f * 0.45)
        _pose_props(
            dana,
            dict(loc=(-0.38, fd[1], 0.0), yaw=-0.22, weight=0.45, lean=0.08, head=(-0.08, 0.02, 0.0)),
            r_prop=walkie, r_off=(0.02, -0.06, 0.14), l_hand=("local", (-0.28, -0.22, 0.14 + wave)),
        )
        dana.set_face(eyes="wide", brows="angry", mouth="shout")
        _pose_props(
            benji,
            dict(loc=(dk[0] + 0.55, dk[1] - 0.30, 0.0), yaw=0.14, lean=0.10, head=(0.0, 0.10, 0.0)),
            l_prop=pad, l_off=(0.04, -0.02, 0.06), r_hand=("local", (0.12, -0.26, 0.08 + 0.04 * math.sin(f * 0.65))),
        )
        benji.set_face(eyes="wide", brows="sad", mouth="shock")
        viv.pose(
            loc=(0.56, fd[1] + 0.10, 0.0), yaw=0.38, weight=-0.4,
            head=(0.20, 0.0, 0.0),
            hands={"R": ("local", (0.28, -0.20, 0.16 - wave)), "L": ("local", (-0.28, -0.20, 0.16 + wave))},
        )
        viv.set_face(eyes="wide", brows="raised", mouth="shock")
        bg_cop.pose(loc=(nb[0] + 0.4, nb[1] - 0.8, 0.0), yaw=0.4, head=(-0.2, 0.0, 0.0), hands={"R": "wave", "L": "hip"})
        bg_cop.set_face(eyes="wide", brows="raised", mouth="talk_O")
        _finish(sc, cam, keys, f)

    return update


def build_S26(sc, cam):
    """S26 (1170-1223): police_station golden, Close — Dana barks into walkie HELD UP BY CHEEK with 3D sweat & panic background!"""
    info = K.load_set(sc, "police_station", "golden")
    dana, benji = K.cast("cop_dana"), K.cast("rookie_cop")
    walkie = _prop("walkie", "S26_walkie")
    fx.sweat(dana, "S26_sweat", 1166, 1228, n=4, r=0.015, period=22)
    fd = K.spot(info, "front_desk")
    dk = K.spot(info, "desk_clerk")
    # Angled slightly left-to-right so walkie & antenna stand cleanly silhouetted beside Dana's cheek!
    keys = anim.CamKeys(
        (1170, (-0.22, 2.95, 1.38), (fd[0] - 0.05, fd[1], 1.06), 44),
        (1223, (-0.12, 3.18, 1.37), (fd[0] - 0.05, fd[1], 1.08), 49),
    )

    def update(f):
        bob = 0.03 * math.sin(f * 0.42)
        _pose_props(
            dana,
            dict(loc=fd, yaw=0.14, weight=0.4, lean=0.08 + 0.02 * math.sin(f * 0.35),
                 head=(-0.06, 0.02 + bob, 0.04 * math.sin(f * 0.3))),
            # Walkie lifted UP to side of jaw so viewer sees radio + antenna cleanly!
            r_prop=walkie, r_off=(0.04, -0.06, 0.16 + bob * 0.5),
            l_hand=("local", (-0.28, -0.22, 0.14 - bob)),
        )
        dana.set_face(eyes="wide", brows="angry", mouth="shout")
        benji.pose(loc=(dk[0] + 1.15, dk[1], 0.0), yaw=0.10, hands={"R": "wave", "L": "wave"})
        benji.set_face(eyes="wide", brows="sad", mouth="shock")
        _finish(sc, cam, keys, f)

    return update


def build_S27(sc, cam):
    """S27 (1223-1268): police_station golden, Medium — Sweating Benji scribbles furiously; Vivian clutches cheeks in mock horror (0.82 m apart)."""
    info = K.load_set(sc, "police_station", "golden")
    benji, viv = K.cast("rookie_cop"), K.cast("lawyer")
    pad = _prop("notepad", "S27_pad")
    fx.sweat(benji, "S27_sweatB", 1218, 1272, n=4, r=0.015, period=22)
    fx.sweat(viv, "S27_sweatV", 1218, 1272, n=3, r=0.014, period=24)
    fd = K.spot(info, "front_desk")
    # Distinct right-side angle + 0.82 m spacing!
    keys = anim.CamKeys(
        (1223, (0.98, 2.38, 1.44), (0.30, fd[1], 1.02), 36),
        (1268, (0.86, 2.66, 1.42), (0.30, fd[1], 1.04), 40),
    )

    def update(f):
        scrib = 0.05 * math.sin(f * 0.85)
        wave = 0.07 * math.sin(f * 0.48)
        _pose_props(
            benji,
            dict(loc=(-0.12, fd[1], 0.0), yaw=-0.16, weight=0.35, lean=0.09, head=(-0.06, 0.10, 0.0)),
            l_prop=pad, l_off=(0.06, -0.06, 0.08),
            r_hand=("local", (0.04 + scrib, -0.28, 0.08 + 0.02 * math.cos(f * 0.85))),
        )
        benji.set_face(eyes="wide", brows="sad", mouth="grit")
        viv.pose(
            loc=(0.72, fd[1] + 0.06, 0.0), yaw=0.32, weight=-0.4,
            head=(0.18, 0.0, 0.05 * math.sin(f * 0.4)),
            hands={"R": ("local", (0.28, -0.22, 0.15 + wave)), "L": ("local", (-0.28, -0.22, 0.15 - wave))},
        )
        viv.set_face(eyes="wide", brows="raised", mouth="shock")
        _finish(sc, cam, keys, f)

    return update


def build_S28(sc, cam):
    """S28 (1268-1333): police_station golden, Close — HUGE comedic flip on ACC_CODE (f1309): sweat stops, Dana turns 4th-wall with giant white-tooth grin!"""
    info = K.load_set(sc, "police_station", "golden")
    dana, benji = K.cast("cop_dana"), K.cast("rookie_cop")
    walkie = _prop("walkie", "S28_walkie")
    # Sweat vanishes right on ACC_CODE!
    fx.sweat(dana, "S28_sweat", 1264, ACC_CODE - 1, n=3, r=0.015, period=22)
    fd = K.spot(info, "front_desk")
    dk = K.spot(info, "desk_clerk")
    keys = anim.CamKeys(
        (1268, (0.22, 2.95, 1.38), (fd[0], fd[1], 1.06), 44),
        (1333, (0.26, 3.22, 1.37), (fd[0], fd[1], 1.08), 50),
    )

    def update(f):
        flip = anim.out_back((f - ACC_CODE) / 8.0) if f >= ACC_CODE else 0.0
        _pose_props(
            dana,
            dict(
                loc=fd, yaw=-0.22 + 0.28 * flip, weight=0.45 - 0.85 * flip, lean=0.08 * (1.0 - flip) - 0.04 * flip,
                head=(-0.12 + 0.18 * flip, 0.03 - 0.06 * flip, -0.08 * flip),
            ),
            # Walkie drops from cheek (fake panic) to cool chest-side tilt on "code"!
            r_prop=walkie, r_off=(0.04 + 0.08 * flip, -0.06, 0.16 - 0.12 * flip),
            l_hand=("local", (-0.26, -0.24, 0.12)) if f >= ACC_CODE else "hip",
        )
        if f < ACC_CODE:
            dana.set_face(eyes="wide", brows="angry", mouth="shout")
        else:
            # High-contrast white-tooth grin breaks the 4th wall cleanly through her glasses!
            dana.set_face(eyes="happy", brows="cocky", mouth="grin")
        # Benji peeks over in background grinning once the code drops!
        benji.pose(loc=(dk[0] + 1.05, dk[1], 0.0), yaw=0.05, head=(0.0, 0.0, 0.0), hands={"R": "hip", "L": "hip"})
        benji.set_face(eyes="happy" if f >= ACC_CODE else "wide", brows="raised", mouth="grin" if f >= ACC_CODE else "shock")
        _finish(sc, cam, keys, f)

    return update


def build_S29(sc, cam):
    """S29 (1333-1395): bank_lobby night, Medium — Glen & Clay cleanly BEHIND green marble writing island intercepting code!"""
    K.load_set(sc, "bank_lobby", "night")
    glen, clay = K.cast("crowd_office"), K.cast("trooper")
    walkie = _prop("walkie", "S29_walkie")
    pad = _prop("notepad", "S29_pad")
    _place_table_map("S29_map", (-1.75, 3.55, 1.018), yaw=-0.06, scale=1.55)
    # Cleanly behind Island (y = 4.38 > 4.00) with 0.84 m spacing -> ZERO desk clipping!
    keys = anim.CamKeys(
        (1333, (-1.62, 1.65, 1.54), (-1.75, 4.10, 1.10), 34),
        (1395, (-1.70, 1.98, 1.52), (-1.75, 4.10, 1.12), 38),
    )

    def update(f):
        aha = anim.smooth((f - 1360) / 14.0)
        _pose_props(
            glen,
            dict(loc=(-2.16, 4.38, 0.0), yaw=-0.16 - 0.24 * aha, weight=0.35,
                 head=(-0.10 - 0.20 * aha, 0.04 - 0.04 * aha, 0.0)),
            r_prop=walkie, r_off=(0.02, -0.06, 0.15 - 0.04 * aha),
            l_prop=pad, l_off=(0.06, -0.06, 0.08),
        )
        glen.set_face(
            eyes="happy" if aha > 0.5 else "squint",
            brows="raised" if aha > 0.35 else "neutral",
            mouth="grin" if aha > 0.4 else "talk_O",
        )
        clay.pose(
            loc=(-1.32, 4.38, 0.0), yaw=0.32, weight=-0.4, lean=0.06 * aha,
            head=(0.22, 0.02, 0.0), hands={"R": ("local", (0.24, -0.24, 0.10 * aha)), "L": "hip"},
        )
        clay.set_face(
            eyes=anim.blink_eyes(int(f), "open", 9),
            brows="cocky" if aha > 0.35 else "neutral",
            mouth="grin",
        )
        _finish(sc, cam, keys, f)

    return update


def build_S30(sc, cam):
    """S30 (1395-1452): bank_lobby night, Close — Clay & Boone cleanly spaced (0.88 m!), grinning smugly over stolen map."""
    info = K.load_set(sc, "bank_lobby", "night")
    clay, boone = K.cast("trooper"), K.cast("swamp_sheriff")
    mp = _held_map("S30_map", scale=1.05)
    qh = K.spot(info, "queue_head")
    # 0.88 m spacing + 39mm lens -> ZERO campaign-hat collision with Clay!
    keys = anim.CamKeys(
        (1395, (-0.12, 3.85, 1.40), (qh[0], qh[1], 1.06), 38),
        (1452, (-0.18, 4.12, 1.38), (qh[0], qh[1], 1.08), 42),
    )

    def update(f):
        smug = anim.smooth((f - 1405) / 24.0)
        clay.pose(
            loc=(qh[0] - 0.44, qh[1], 0.0), yaw=-0.16, weight=0.45, lean=0.04 * smug,
            head=(-0.16, 0.0, -0.05 * smug), hands={"R": "cross", "L": "cross"},
        )
        clay.set_face(eyes=anim.blink_eyes(int(f), "half", 3), brows="cocky", mouth="grin")
        _pose_props(
            boone,
            dict(loc=(qh[0] + 0.44, qh[1] + 0.06, 0.0), yaw=0.22, weight=-0.45, lean=0.05 * smug,
                 head=(0.18, -0.02, 0.05 * smug)),
            l_prop=mp, l_off=(-0.02, -0.06, 0.08), r_hand="hip",
        )
        boone.set_face(eyes="happy" if smug > 0.55 else anim.blink_eyes(int(f), "half", 8), brows="cocky", mouth="grin")
        _finish(sc, cam, keys, f)

    return update


def build_S31(sc, cam):
    """S31 (1452-1514): bank_lobby night, Wide — Heroic low-angle vault triumph: Boone thrusts BIG map high, Clay pumps fists!"""
    info = K.load_set(sc, "bank_lobby", "night")
    boone, clay, glen = K.cast("swamp_sheriff"), K.cast("trooper"), K.cast("crowd_office")
    mp = _held_map("S31_map", scale=1.22)
    vd = K.spot(info, "vault_door")
    # 1.6 m closer & low heroic angle so Boone/Clay/Glen & giant brass vault fill 9:16 powerfully!
    keys = anim.CamKeys(
        (1452, (-2.42, 7.95, 1.32), (vd[0], vd[1], 1.12), 27),
        (1514, (-2.50, 8.28, 1.30), (vd[0], vd[1], 1.16), 30),
    )

    def update(f):
        cheer = anim.out_back((f - 1462) / 14.0) if f >= 1462 else 0.0
        pump = 0.08 * math.sin(f * 0.35)
        _pose_props(
            boone,
            dict(loc=(vd[0], vd[1], 0.0), yaw=0.06, weight=0.35, head=(0.0, -0.06 * cheer, 0.0)),
            r_prop=mp, r_off=(0.12, -0.06, 0.14 + 0.10 * cheer), l_hand="hip",
        )
        boone.set_face(eyes="happy", brows="cocky", mouth="grin")
        clay.pose(
            loc=(vd[0] + 0.78, vd[1] - 0.12, 0.0), yaw=0.22, weight=-0.4,
            head=(0.14, -0.02, 0.0),
            hands={"R": ("local", (0.28, -0.20, 0.18 + pump)), "L": ("local", (-0.28, -0.20, 0.18 - pump))},
        )
        clay.set_face(eyes="happy", brows="raised", mouth="grin")
        glen.pose(
            loc=(vd[0] - 0.78, vd[1] - 0.15, 0.0), yaw=-0.24, weight=0.35,
            head=(-0.16, 0.0, 0.0), hands={"R": "wave", "L": "wave"},
        )
        glen.set_face(eyes="happy", brows="raised", mouth="grin")
        _finish(sc, cam, keys, f)

    return update


# ---------------------------------------------------------------------------
# ACT VI — THE REVEAL & EMPTY-BEACH PUNCHLINE (S32-S37)
# ---------------------------------------------------------------------------
def build_S32(sc, cam):
    """S32 (1514-1571): police_station day, Close — Cleanly spaced (0.82 m!) Dana & Vivian clink STEAMING coffee cups high above captions!"""
    info = K.load_set(sc, "police_station", "day")
    dana, viv = K.cast("cop_dana"), K.cast("lawyer")
    cup_d = _prop("coffee_cup", "S32_cupD")
    cup_v = _prop("coffee_cup", "S32_cupV")
    fd = K.spot(info, "front_desk")
    # Cozy steam rising off both coffee cups!
    fx.smoke("S32_steam", (fd[0] + 0.02, fd[1] - 0.26, 1.06), rate=5, life=36, rise=0.010, grow=0.003,
             size=0.024, color="#fffaf2", alpha=0.42, f_range=(1510, 1576), seed=4)
    # 0.82 m spacing + 38-41mm lens -> ZERO overlapping heads, high steaming clinking coffee cups!
    keys = anim.CamKeys(
        (1514, (0.04, 2.35, 1.38), (fd[0] + 0.02, fd[1], 1.05), 38),
        (1571, (0.08, 2.62, 1.37), (fd[0] + 0.02, fd[1], 1.07), 41),
    )

    def update(f):
        clink = math.sin(min(1.0, max(0.0, (f - 1528) / 22.0)) * math.pi)
        _pose_props(
            dana,
            dict(loc=(fd[0] - 0.40, fd[1], 0.0), yaw=-0.18, weight=0.4, head=(-0.14, 0.0, 0.0)),
            r_prop=cup_d, r_off=(0.12 + 0.08 * clink, -0.06, 0.12 + 0.04 * clink), l_hand="hip",
        )
        dana.set_face(eyes="happy", brows="cocky", mouth="grin")
        _pose_props(
            viv,
            dict(loc=(fd[0] + 0.42, fd[1] + 0.04, 0.0), yaw=0.22, weight=-0.4, head=(0.16, 0.0, 0.0)),
            l_prop=cup_v, l_off=(-0.12 - 0.08 * clink, -0.06, 0.12 + 0.04 * clink), r_hand="hip",
        )
        viv.set_face(eyes="happy", brows="raised", mouth="grin")
        _finish(sc, cam, keys, f)

    return update


def build_S33(sc, cam):
    """S33 (1571-1635): police_station day, Medium — Benji waves big WRONG-WAY arrow map & points opposite (ACC_GALAT f1606); Dana laughs!"""
    info = K.load_set(sc, "police_station", "day")
    benji, dana = K.cast("rookie_cop"), K.cast("cop_dana")
    bg_cop = K.cast("cop")
    mp = _held_map("S33_wrongmap", scale=1.20, wrong_way=True)
    fd = K.spot(info, "front_desk")
    nb = K.spot(info, "notice_board")
    # Fresh low-3/4 angle + 0.84 m spacing
    keys = anim.CamKeys(
        (1571, (-0.52, 2.30, 1.38), (0.35, fd[1], 1.02), 34),
        (1635, (-0.36, 2.60, 1.36), (0.35, fd[1], 1.04), 38),
    )

    def update(f):
        pt = anim.out_back((f - ACC_GALAT) / 7.0) if f >= ACC_GALAT else 0.0
        wave = 0.04 * math.sin(f * 0.35)
        _pose_props(
            benji,
            dict(loc=(-0.05, fd[1], 0.0), yaw=-0.08, weight=0.4, head=(-0.08 + 0.24 * pt, 0.0, -0.05 * pt)),
            r_prop=mp, r_off=(0.06 + wave, -0.06, 0.08),
            l_hand=("local", (-0.38 * pt - 0.16, -0.20, 0.12 * pt)),
        )
        benji.set_face(
            eyes="happy" if f >= ACC_GALAT else anim.blink_eyes(int(f), "open", 5),
            brows="cocky" if f >= ACC_GALAT else "raised",
            mouth="grin",
        )
        dana.pose(
            loc=(0.78, fd[1] + 0.08, 0.0), yaw=0.34, weight=-0.45,
            head=(0.24, -0.04 + 0.04 * math.sin(f * 0.45) * pt, 0.0),
            hands={"R": "hip", "L": "hip"},
        )
        dana.set_face(eyes="happy", brows="raised", mouth="grin")
        bg_cop.pose(loc=(nb[0] + 0.8, nb[1] - 0.6, 0.0), yaw=math.pi - 0.2, hands={"R": "rest", "L": "hip"})
        bg_cop.set_face(eyes="open", brows="neutral", mouth="smile")
        _finish(sc, cam, keys, f)

    return update


def build_S34(sc, cam):
    """S34 (1635-1689): bank_lobby night, Close — Cleanly spaced (0.88 m!) Boone points march order; Clay takes crisp clipboard notes."""
    info = K.load_set(sc, "bank_lobby", "night")
    boone, clay = K.cast("swamp_sheriff"), K.cast("trooper")
    clip = _prop("clipboard", "S34_clip")
    qh = K.spot(info, "queue_head")
    # 0.88 m spacing + 38mm lens -> ZERO campaign-hat collision into Clay's eye!
    keys = anim.CamKeys(
        (1635, (-0.12, 3.85, 1.40), (qh[0], qh[1], 1.06), 38),
        (1689, (-0.18, 4.14, 1.38), (qh[0], qh[1], 1.08), 42),
    )

    def update(f):
        order = anim.smooth((f - 1650) / 14.0)
        nod = 0.08 * math.sin(min(1.0, max(0.0, (f - 1644) / 14.0)) * math.pi)
        boone.pose(
            loc=(qh[0] - 0.44, qh[1], 0.0), yaw=-0.10, weight=0.45, lean=0.06 * order,
            head=(-0.06, 0.04 + nod, 0.0),
            hands={"R": ("local", (0.20, -0.36 * order - 0.18, 0.10 * order)), "L": "hip"},
        )
        boone.set_face(eyes=anim.blink_eyes(int(f), "squint", 4), brows="angry", mouth="shout" if order > 0.4 else "grit")
        _pose_props(
            clay,
            dict(loc=(qh[0] + 0.44, qh[1] + 0.06, 0.0), yaw=0.26, weight=-0.35, head=(0.20, 0.06, 0.0)),
            l_prop=clip, l_off=(0.06, -0.06, 0.08),
            r_hand=("local", (0.04, -0.28, 0.08 + 0.03 * math.sin(f * 0.6))),
        )
        clay.set_face(eyes=anim.blink_eyes(int(f), "open", 9), brows="flat", mouth="neutral")
        _finish(sc, cam, keys, f)

    return update


def build_S35(sc, cam):
    """S35 (1689-1736): beach_boulevard golden, Medium — Front-3/4 marching column coming TOWARD camera so ALL 4 rivals stay big & centered!"""
    info = K.load_set(sc, "beach_boulevard", "golden")
    boone = K.cast("swamp_sheriff")
    clay = K.cast("trooper")
    teo = K.cast("bouncer")
    ex = K.cast("extra1")
    clip = _prop("clipboard", "S35_clip")
    walkie = _prop("walkie", "S35_walkie")
    mid = K.spot(info, "lineup_mid")
    # Dynamic front-3/4 tracking column marching cleanly ahead of BBBenchBack (y<2.5) toward camera!
    keys = anim.CamKeys(
        (1689, (0.95, -2.10, 1.44), (-0.05, 0.95, 0.98), 30),
        (1736, (0.72, -2.40, 1.42), (0.05, 0.55, 1.00), 32),
    )

    def update(f):
        # 4-man diagonal echelon marching smoothly toward camera (clear of BBBenchBack at y=3.0!)
        specs = [
            (boone, (-0.52, 1.65, mid[2]), (-0.18, 0.25, mid[2]), 5, None),
            (clay, (0.38, 2.05, mid[2]), (0.56, 0.65, mid[2]), 8, clip),
            (teo, (-1.15, 2.25, mid[2]), (-0.88, 0.85, mid[2]), 2, None),
            (ex, (0.98, 2.45, mid[2]), (1.16, 1.05, mid[2]), 12, walkie),
        ]
        for fig, src, dst, seed, pr in specs:
            pos, yaw = K.walk(fig, src, dst, f, 1689, 1738, stride=0.40, swagger=1.05)
            dist = (Vector(pos) - Vector(src)).length
            ph = anim.walk_phase(dist, 0.40)
            kw = dict(loc=tuple(pos), yaw=yaw, walk=ph, head=(-0.06, 0.0, 0.0))
            if pr is not None:
                _pose_props(fig, kw, r_prop=pr, r_off=(0.02, -0.04, 0.04), l_hand="rest")
            elif fig is boone:
                fig.pose(**kw, hands={"R": ("local", (0.20, -0.34, 0.10)), "L": "rest"})
            fig.set_face(eyes=anim.blink_eyes(int(f), "squint", seed), brows="angry", mouth="grit" if fig is boone else "neutral")
        _finish(sc, cam, keys, f)

    return update


def build_S36(sc, cam):
    """S36 (1736-1777): beach_boulevard golden, Wide — 2x closer wide across empty golden beach, perched gull on seawall, squad guarding nothing!"""
    info = K.load_set(sc, "beach_boulevard", "golden")
    boone = K.cast("swamp_sheriff")
    clay = K.cast("trooper")
    teo = K.cast("bouncer")
    ex = K.cast("extra1")
    gull = animals.Animal.from_library("gull")
    mid = K.spot(info, "lineup_mid")
    # Bring camera 2x closer so rival squad is big & unmistakable while empty sand + perched gull on seawall sell the gag!
    keys = anim.CamKeys(
        (1736, (1.45, -3.75, 1.56), (0.0, 0.70, 0.90), 25),
        (1777, (1.95, -4.65, 1.70), (0.0, 0.55, 0.86), 23),
    )

    def update(f):
        squad = [
            (teo, (-1.28, mid[1] - 0.1, mid[2]), 3),
            (boone, (-0.42, mid[1] - 0.3, mid[2]), 6),
            (clay, (0.42, mid[1] - 0.3, mid[2]), 9),
            (ex, (1.28, mid[1] - 0.1, mid[2]), 13),
        ]
        for k, (fig, loc, seed) in enumerate(squad):
            fig.pose(
                loc=loc, yaw=0.0, weight=0.35 if k % 2 == 0 else -0.35,
                head=(0.14 * math.sin(f * 0.09 + k), 0.0, 0.0),
                hands={"R": "cross", "L": "cross"} if k in (0, 3) else {"R": "hip", "L": "hip"},
            )
            fig.set_face(eyes=anim.blink_eyes(int(f), "squint", seed), brows="flat", mouth="frown" if k in (1, 2) else "neutral")
        # Perched gull sitting right on top of the seawall cap (y=-2.75, z=0.68) in golden foreground!
        gull.pose(loc=(0.68, -2.75, 0.68), yaw=-0.55, walk=None, t=float(f), head_turn=0.32 * math.sin(f * 0.14))
        _finish(sc, cam, keys, f)

    return update


def build_S37(sc, cam):
    """S37 (1777-1824): beach_boulevard golden, Close — 10/10 Punchline: 0.88 m spaced Boone & Clay drop to deadpan frowns (ACC_NAHI f1813) as Gulpy the pelican waddles right across the seawall cap in front of them!"""
    K.load_set(sc, "beach_boulevard", "golden")
    boone, clay = K.cast("swamp_sheriff"), K.cast("trooper")
    peli = animals.Animal.from_library("pelican")
    # Boone & Clay stand cleanly behind the seawall (y = -1.75) with 0.88 m spacing -> ZERO hat overlap!
    # Gulpy the pelican waddles right along the top of BBWallCap (y = -2.75, z = 0.68) squarely across center-foreground!
    keys = anim.CamKeys(
        (1777, (0.04, -4.28, 1.38), (0.0, -1.75, 1.04), 44),
        (1824, (0.02, -4.02, 1.36), (0.0, -1.75, 1.06), 48),
    )

    def update(f):
        t = anim.smooth((f - 1777) / 47.0)
        drop = anim.out_back((f - ACC_NAHI) / 6.0) if f >= ACC_NAHI else 0.0
        scan = 0.28 * math.sin((f - 1777) * 0.18) * (1.0 - drop)
        for fig, dx, yaw, seed in ((boone, -0.44, -0.05, 4), (clay, 0.44, 0.05, 9)):
            fig.pose(
                loc=(dx, -1.75, 0.15),
                yaw=yaw,
                weight=0.3 if dx < 0 else -0.3,
                crouch=0.05 * drop,
                lean=0.05 * drop,
                head=(scan, 0.08 * drop, 0.0),
                hands={"R": "rest" if drop > 0.3 else "hip", "L": "rest"},
            )
            if f < ACC_NAHI:
                fig.set_face(eyes=anim.blink_eyes(int(f), "squint", seed), brows="raised", mouth="neutral")
            else:
                fig.set_face(eyes="half", brows="flat", mouth="frown")
        # Pelican waddles right across the seawall cap (z=0.68), hitting dead-center-right (x≈+0.12) on f1817!
        px = -0.52 + 0.72 * t
        peli.pose(loc=(px, -2.75, 0.68), yaw=-math.pi / 2, walk=t * 4.5, t=float(f), head_turn=-0.18)
        _finish(sc, cam, keys, f)

    return update


BUILD = {
    "S01": build_S01, "S02": build_S02, "S03": build_S03, "S04": build_S04,
    "S05": build_S05, "S06": build_S06, "S07": build_S07, "S08": build_S08,
    "S09": build_S09, "S10": build_S10, "S11": build_S11, "S12": build_S12,
    "S13": build_S13, "S14": build_S14, "S15": build_S15, "S16": build_S16,
    "S17": build_S17, "S18": build_S18, "S19": build_S19, "S20": build_S20,
    "S21": build_S21, "S22": build_S22, "S23": build_S23, "S24": build_S24,
    "S25": build_S25, "S26": build_S26, "S27": build_S27, "S28": build_S28,
    "S29": build_S29, "S30": build_S30, "S31": build_S31, "S32": build_S32,
    "S33": build_S33, "S34": build_S34, "S35": build_S35, "S36": build_S36,
    "S37": build_S37,
}
