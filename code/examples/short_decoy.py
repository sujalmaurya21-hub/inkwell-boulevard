# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Mr Miro
"""Short Decoy — 60.8 s (1,824 frames at 30 fps), 37 shots cut on exact word onsets.

Based on /voice.wav and /voice.srt (examples/short_decoy/words.json & plan.json).
Bloodless Inkwell Boulevard toon treatment: 100% library cast, animals, props, and sets;
generic uniforms only, zero real-world insignia, flags, or logos on screen.

Single test-frame render example (Linux / Colab T4):
    __EGL_VENDOR_LIBRARY_FILENAMES=/usr/share/glvnd/egl_vendor.d/10_nvidia.json \\
    env -u DISPLAY tools/blender/blender -b --factory-startup --python-exit-code 1 \\
      -P code/engine/render_shot.py -- short_decoy S01 examples/short_decoy/test_frames/S01 50 12 32
"""
import math

from mathutils import Matrix, Vector

import anim
import animals
import libprops
import props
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
ACC_ISLAND = 179   # S04 "island" — Dana taps the map route
ACC_NAKLI = 457    # S10 "nakli"  — Dana raises a warning eyebrow and finger
ACC_BAAKI = 692    # S15 "baaki"  — Dana and Benji crack a cheeky grin
ACC_LAASH = 999    # S22 "laash"  — Fisherman freezes, eyes wide in shock
ACC_CODE = 1309    # S28 "code"   — Dana flips from fake panic to sly smirk
ACC_GALAT = 1606   # S33 "galat"  — Benji waves fake map and points the wrong way
ACC_NAHI = 1813    # S37 "nahi."  — Boone and Clay drop to deadpan frowns as pelican waddles past


# ---------------------------------------------------------------------------
# Shared staging, prop-grip, and acting helpers
# ---------------------------------------------------------------------------
def _prop(kind, name):
    """Build a verified library prop and return (obj, body_grip_vec, hand_rot_mat)."""
    return libprops.make(kind, name, None), *libprops.hold(kind)


def _bill(name):
    """Build a crisp printed bill / ticket stub with camera-readable tilt."""
    ob = props.bill(name, None)
    grip = Vector((0.18, -0.22, 0.02))
    rot = Matrix.Rotation(0.55, 4, "X") @ Matrix.Rotation(0.22, 4, "Z")
    return ob, grip, rot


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


def _clamp01(x):
    return 0.0 if x < 0.0 else (1.0 if x > 1.0 else x)


def _talk_mouth(f, seed=0, fallback="smile"):
    """Subtle cartoon talking cycle for active speakers."""
    k = (int(f) // 4 + seed) % 5
    return ("talk_A", "talk_E", "talk_O", "talk_A", fallback)[k]


def _decoy_limp(guard, loc, yaw=0.0, sit=None, lean=0.14, roll=0.12, head=(0.12, 0.24, 0.22),
                briefcase=None, r_off=(0.0, 0.0, -0.06)):
    """Bloodless Inkwell Boulevard decoy pose: eyes shut, flat brows, zero idle fidget."""
    guard.idle_amt = 0.0
    kw = dict(loc=loc, yaw=yaw, lean=lean, body_roll=roll, head=head)
    if sit is not None:
        kw["sit"] = sit
    _pose_props(guard, kw, r_prop=briefcase, r_off=r_off, r_hand="rest", l_hand="rest")
    guard.set_face(eyes="closed", brows="flat", mouth="neutral")


def _decoy_float(guard, x, y, f, yaw=0.25, briefcase=None, seed=0):
    """Buoyant half-submerged float at water surface z=0.0 (cap/face/shoulders & briefcase above water)."""
    guard.idle_amt = 0.0
    bob = 0.025 * math.sin(f * 0.11 + seed)
    sway = 0.04 * math.sin(f * 0.07 + seed * 1.7)
    kw = dict(
        loc=(x, y, -0.68 + bob),
        yaw=yaw + sway,
        lean=-0.22 + 0.03 * math.cos(f * 0.09 + seed),
        body_roll=0.18 + 0.04 * math.sin(f * 0.08 + seed),
        head=(0.08, -0.06, 0.16),
    )
    _pose_props(
        guard,
        kw,
        r_prop=briefcase,
        r_off=(0.05, -0.02, 0.10 + bob),
        r_hand="rest",
        l_hand="rest",
    )
    guard.set_face(eyes="closed", brows="flat", mouth="neutral")


def _finish(sc, cam, keys, f, drift=0.0012, sway=0.004, orbit=0.0015):
    anim.apply_cam(cam, keys, f, drift=drift, sway=sway, orbit=orbit)
    K.update_rig(sc)


# ---------------------------------------------------------------------------
# ACT I — HOOK (marina night) & PROBLEM SETUP (police_station, bank_lobby, beach)
# ---------------------------------------------------------------------------
def build_S01(sc, cam):
    """S01 (0-65): marina night, Medium — Dana & Benji straighten collar/cap on limp decoy."""
    info = K.load_set(sc, "marina", "night")
    dana, benji, guard = K.cast("cop_dana"), K.cast("rookie_cop"), K.cast("guard")
    d0 = K.spot(info, "dock_main")
    p_dana = (d0[0] - 0.54, d0[1], d0[2])
    p_guard = (d0[0] + 0.02, d0[1], d0[2])
    p_benji = (d0[0] + 0.58, d0[1], d0[2])
    keys = anim.CamKeys(
        (0, (1.25, -1.25, 1.54), (0.02, 1.25, 1.06), 34),
        (65, (0.98, -0.82, 1.52), (0.02, 1.25, 1.10), 38),
    )

    def update(f):
        t = anim.smooth((f - 6) / 48)
        fidget = 0.03 * math.sin(f * 0.22)
        _decoy_limp(guard, p_guard, yaw=0.08, lean=0.14, roll=0.08, head=(0.06, 0.26 - 0.10 * t, 0.16))
        # Dana adjusts guard's collar from the left (staying below chin)
        collar_pt = Vector((p_guard[0] - 0.14, p_guard[1] - 0.14, p_guard[2] + 0.90 + fidget))
        dana.pose(
            loc=p_dana, yaw=0.72, weight=0.45, lean=0.06,
            head=(-0.25, 0.02, 0.0),
            hands={"R": collar_pt, "L": "hip"},
        )
        dana.set_face(eyes=anim.blink_eyes(int(f), "half", 3), brows="neutral", mouth="smirk")
        # Benji straightens cap brim from the right
        cap_pt = Vector((p_guard[0] + 0.14, p_guard[1] - 0.12, p_guard[2] + 1.02 - fidget))
        benji.pose(
            loc=p_benji, yaw=-0.72, weight=-0.4, lean=0.05,
            head=(0.24, 0.03, 0.0),
            hands={"L": cap_pt, "R": "rest"},
        )
        benji.set_face(eyes=anim.blink_eyes(int(f), "open", 9), brows="raised", mouth="neutral")
        _finish(sc, cam, keys, f)

    return update


def build_S02(sc, cam):
    """S02 (65-101): marina night, Wide — decoy drifts into moonlit water past piling pelican."""
    K.load_set(sc, "marina", "night")
    dana, benji, guard = K.cast("cop_dana"), K.cast("rookie_cop"), K.cast("guard")
    peli = animals.Animal.from_library("pelican")
    keys = anim.CamKeys(
        (65, (-0.82, 4.75, 1.82), (-0.45, 9.65, 0.56), 24),
        (101, (-0.98, 4.15, 1.98), (-0.45, 9.95, 0.52), 23),
    )

    def update(f):
        t = anim.smooth((f - 65) / 36)
        dana.pose(
            loc=(-0.82, 7.85, 0.41), yaw=math.pi - 0.25, weight=0.4,
            head=(0.15, 0.08, 0.0), hands={"R": "hip", "L": "rest"},
        )
        dana.set_face(eyes=anim.blink_eyes(int(f), "half", 4), brows="flat", mouth="neutral")
        benji.pose(
            loc=(-0.22, 7.95, 0.41), yaw=math.pi + 0.2, weight=-0.35,
            head=(-0.12, 0.1, 0.0), hands={"R": "rest", "L": "hip"},
        )
        benji.set_face(eyes=anim.blink_eyes(int(f), "open", 11), brows="sad", mouth="neutral")
        _decoy_float(guard, -0.48 + 0.18 * t, 10.25 + 1.15 * t, f, yaw=0.35, seed=2)
        peli.pose(loc=(-1.25, 8.6, 1.62), yaw=-0.55, walk=None, t=float(f), head_turn=0.18 * math.sin(f * 0.08))
        _finish(sc, cam, keys, f)

    return update


def build_S03(sc, cam):
    """S03 (101-142): police_station day, Wide — Allied HQ establishing with map & notepad."""
    info = K.load_set(sc, "police_station", "day")
    dana, viv, benji = K.cast("cop_dana"), K.cast("lawyer"), K.cast("rookie_cop")
    mp = _prop("map", "S03_map")
    pad = _prop("notepad", "S03_pad")
    fd = K.spot(info, "front_desk")
    dk = K.spot(info, "desk_clerk")
    keys = anim.CamKeys(
        (101, (0.85, 0.95, 1.88), (0.05, 4.95, 0.92), 25),
        (142, (0.65, 1.35, 1.78), (0.08, 4.85, 0.95), 27),
    )

    def update(f):
        t = anim.smooth((f - 101) / 41)
        _pose_props(
            dana,
            dict(loc=(fd[0] - 0.35, fd[1], 0.0), yaw=-0.22, weight=0.45, lean=0.05, head=(-0.18 + 0.12 * t, 0.04, 0.0)),
            r_prop=mp, r_off=(-0.02, -0.04, 0.03), l_hand="hip",
        )
        dana.set_face(eyes=anim.blink_eyes(int(f), "open", 5), brows="raised", mouth=_talk_mouth(f, 1, "neutral"))
        viv.pose(
            loc=(fd[0] + 0.45, fd[1] + 0.15, 0.0), yaw=0.48, weight=-0.4, lean=0.06,
            head=(0.22, 0.05, 0.0), hands={"R": "cross", "L": "cross"},
        )
        viv.set_face(eyes=anim.blink_eyes(int(f), "half", 12), brows="neutral", mouth="neutral")
        _pose_props(
            benji,
            dict(loc=(dk[0] + 0.25, dk[1], 0.0), yaw=0.22, weight=0.3, head=(-0.15, 0.14, 0.0)),
            l_prop=pad, l_off=(0.04, -0.02, 0.06),
            r_hand=("local", (0.06, -0.26, 0.04 + 0.02 * math.sin(f * 0.45))),
        )
        benji.set_face(eyes=anim.blink_eyes(int(f), "open", 8), brows="neutral", mouth="neutral")
        _finish(sc, cam, keys, f)

    return update


def build_S04(sc, cam):
    """S04 (142-195): police_station day, Medium — Dana taps island route on map (ACC_ISLAND f179)."""
    info = K.load_set(sc, "police_station", "day")
    dana, viv, benji = K.cast("cop_dana"), K.cast("lawyer"), K.cast("rookie_cop")
    mp = _prop("map", "S04_map")
    pad = _prop("notepad", "S04_pad")
    fd = K.spot(info, "front_desk")
    dk = K.spot(info, "desk_clerk")
    keys = anim.CamKeys(
        (142, (-0.18, 2.25, 1.42), (0.45, 4.45, 0.98), 35),
        (195, (-0.02, 2.55, 1.40), (0.42, 4.45, 1.00), 38),
    )

    def update(f):
        tap = anim.out_back((f - ACC_ISLAND) / 7.0) if f >= ACC_ISLAND else 0.0
        nod = 0.09 * math.sin(min(1.0, max(0.0, (f - ACC_ISLAND) / 10.0)) * math.pi)
        _pose_props(
            dana,
            dict(loc=(fd[0] - 0.28, fd[1], 0.0), yaw=-0.18, weight=0.5, lean=0.04 + 0.05 * tap,
                 head=(-0.15, 0.04 + nod, 0.0)),
            l_prop=mp, l_off=(0.06, -0.04, 0.03),
            r_hand=("local", (0.06 - 0.10 * tap, -0.32 - 0.04 * tap, 0.06 - 0.05 * tap)),
        )
        dana.set_face(
            eyes=anim.blink_eyes(int(f), "open", 3),
            brows="angry" if f >= ACC_ISLAND else "raised",
            mouth="talk_O" if ACC_ISLAND <= f < ACC_ISLAND + 10 else "smirk",
        )
        viv.pose(
            loc=(fd[0] + 0.36, fd[1] + 0.08, 0.0), yaw=0.42, weight=-0.4,
            head=(0.26, 0.06 + 0.08 * tap, 0.0), hands={"R": "hip", "L": "rest"},
        )
        viv.set_face(eyes=anim.blink_eyes(int(f), "open", 9), brows="raised" if f >= ACC_ISLAND else "neutral", mouth="neutral")
        _pose_props(
            benji,
            dict(loc=(dk[0] + 0.55, dk[1], 0.0), yaw=0.1, head=(0.0, 0.12, 0.0)),
            r_prop=pad, r_off=(0.0, -0.02, 0.04), l_hand="rest",
        )
        benji.set_face(eyes=anim.blink_eyes(int(f), "open", 14), brows="neutral", mouth="neutral")
        _finish(sc, cam, keys, f)

    return update


def build_S05(sc, cam):
    """S05 (195-239): police_station day, Close — tight two-shot: Dana determined, Vivian grips clipboard."""
    info = K.load_set(sc, "police_station", "day")
    dana, viv = K.cast("cop_dana"), K.cast("lawyer")
    clip = _prop("clipboard", "S05_clip")
    fd = K.spot(info, "front_desk")
    keys = anim.CamKeys(
        (195, (0.14, 2.90, 1.36), (0.48, 4.45, 1.03), 47),
        (239, (0.20, 3.12, 1.35), (0.48, 4.45, 1.05), 51),
    )

    def update(f):
        t = anim.smooth((f - 195) / 44)
        dana.pose(
            loc=(fd[0] - 0.24, fd[1], 0.0), yaw=-0.12, weight=0.4, lean=0.07 * t,
            head=(-0.10, 0.02, -0.03),
            hands={"R": ("local", (0.14, -0.28, 0.03 - 0.03 * math.sin(f * 0.25))), "L": "hip"},
        )
        dana.set_face(eyes=anim.blink_eyes(int(f), "squint", 4), brows="angry", mouth="grit" if t > 0.5 else "neutral")
        _pose_props(
            viv,
            dict(loc=(fd[0] + 0.28, fd[1] + 0.05, 0.0), yaw=0.30, weight=-0.35, head=(0.18, 0.02, 0.0)),
            l_prop=clip, l_off=(0.05, -0.02, 0.04), r_hand="rest",
        )
        viv.set_face(eyes=anim.blink_eyes(int(f), "half", 11), brows="angry", mouth="neutral")
        _finish(sc, cam, keys, f)

    return update


def build_S06(sc, cam):
    """S06 (239-292): bank_lobby night, Medium — Rival HQ Boone & Clay lean suspiciously over plans."""
    info = K.load_set(sc, "bank_lobby", "night")
    boone, clay = K.cast("swamp_sheriff"), K.cast("trooper")
    mp = _prop("map", "S06_map")
    wd = K.spot(info, "writing_desk")
    keys = anim.CamKeys(
        (239, (-1.52, 0.88, 1.44), (-1.72, 3.0, 1.00), 36),
        (292, (-1.62, 1.18, 1.42), (-1.72, 3.0, 1.02), 39),
    )

    def update(f):
        t = anim.smooth((f - 239) / 53)
        _pose_props(
            boone,
            dict(loc=(wd[0] - 0.30, wd[1], 0.0), yaw=-0.25, weight=0.45, lean=0.08 * t,
                 head=(-0.18 + 0.14 * t, 0.05, 0.0)),
            r_prop=mp, r_off=(0.02, -0.04, 0.02), l_hand="hip",
        )
        boone.set_face(eyes=anim.blink_eyes(int(f), "squint", 6), brows="angry", mouth="frown")
        clay.pose(
            loc=(wd[0] + 0.34, wd[1] + 0.06, 0.0), yaw=0.32, weight=-0.4, lean=0.06,
            head=(0.20, 0.04, 0.0), hands={"R": "cross", "L": "cross"},
        )
        clay.set_face(eyes=anim.blink_eyes(int(f), "half", 13), brows="angry", mouth="neutral")
        _finish(sc, cam, keys, f)

    return update


def build_S07(sc, cam):
    """S07 (292-328): beach_boulevard day, Wide — Rival squad braced arms-crossed glaring out to sea."""
    info = K.load_set(sc, "beach_boulevard", "day")
    boone = K.cast("swamp_sheriff")
    clay = K.cast("trooper")
    teo = K.cast("bouncer")
    ex = K.cast("extra1")
    spots = [K.spot(info, s) for s in ("lineup_b", "lineup_c", "lineup_d", "lineup_e")]
    keys = anim.CamKeys(
        (292, (0.35, -3.15, 1.52), (0.0, 1.4, 0.92), 26),
        (328, (-0.15, -2.85, 1.48), (0.0, 1.4, 0.95), 28),
    )

    def update(f):
        for k, (fig, loc, yaw, seed) in enumerate((
            (teo, spots[0], -0.10, 2),
            (boone, spots[1], -0.04, 5),
            (clay, spots[2], 0.06, 9),
            (ex, spots[3], 0.12, 13),
        )):
            fig.pose(
                loc=loc, yaw=yaw, weight=0.35 if k % 2 == 0 else -0.35, lean=0.04,
                head=(0.06 * math.sin(f * 0.08 + k), 0.02, 0.0),
                hands={"R": "cross", "L": "cross"},
            )
            fig.set_face(eyes=anim.blink_eyes(int(f), "squint", seed), brows="angry", mouth="frown" if k < 2 else "neutral")
        _finish(sc, cam, keys, f)

    return update


# ---------------------------------------------------------------------------
# ACT II — BUILDING THE FAKE IDENTITY (pawn_shop day, S08-S15)
# ---------------------------------------------------------------------------
def build_S08(sc, cam):
    """S08 (328-369): pawn_shop day, Wide — Dana gestures to slumped guard on stool; Benji preps counter."""
    info = K.load_set(sc, "pawn_shop", "day")
    dana, benji, guard = K.cast("cop_dana"), K.cast("rookie_cop"), K.cast("guard")
    pad = _prop("notepad", "S08_pad")
    cf = K.spot(info, "case_front")
    bc = K.spot(info, "behind_counter")
    st = K.spot(info, "stool_sit")
    keys = anim.CamKeys(
        (328, (2.10, 0.42, 1.68), (0.20, 4.05, 0.72), 23),
        (369, (1.85, 0.68, 1.62), (0.22, 4.00, 0.76), 25),
    )

    def update(f):
        t = anim.smooth((f - 328) / 41)
        dana.pose(
            loc=(cf[0] - 0.15, cf[1], 0.0), yaw=0.38, weight=0.4,
            head=(-0.22, 0.03, 0.0),
            hands={"R": ("local", (0.28, -0.26, 0.08 + 0.04 * t)), "L": "hip"},
        )
        dana.set_face(eyes=anim.blink_eyes(int(f), "open", 4), brows="raised", mouth="smirk")
        _pose_props(
            benji,
            dict(loc=(bc[0] - 0.1, bc[1], 0.0), yaw=0.05, weight=-0.3, lean=0.08, head=(0.12, 0.12, 0.0)),
            r_prop=pad, r_off=(0.0, -0.04, 0.02), l_hand="rest",
        )
        benji.set_face(eyes=anim.blink_eyes(int(f), "open", 7), brows="neutral", mouth="smile")
        _decoy_limp(guard, (st[0], st[1], 0.0), yaw=0.18, sit=st[2], lean=0.18, roll=0.16, head=(0.14, 0.28, 0.24))
        _finish(sc, cam, keys, f)

    return update


def build_S09(sc, cam):
    """S09 (369-428): pawn_shop day, Medium — Benji holds up fresh ID notepad proudly; Dana inspects."""
    info = K.load_set(sc, "pawn_shop", "day")
    benji, dana = K.cast("rookie_cop"), K.cast("cop_dana")
    pad = _prop("notepad", "S09_pad")
    cf = K.spot(info, "case_front")
    keys = anim.CamKeys(
        (369, (0.58, 0.52, 1.32), (-0.25, 2.95, 0.94), 38),
        (428, (0.42, 0.82, 1.30), (-0.25, 2.95, 0.96), 41),
    )

    def update(f):
        lift = anim.smooth((f - 375) / 22)
        _pose_props(
            benji,
            dict(loc=(cf[0] - 0.26, cf[1], 0.0), yaw=0.25, weight=0.4, head=(-0.18, 0.02, 0.0)),
            r_prop=pad, r_off=(0.04, -0.06, 0.02 + 0.08 * lift), l_hand="hip",
        )
        benji.set_face(eyes=anim.blink_eyes(int(f), "happy" if lift > 0.6 else "open", 5), brows="raised", mouth="grin")
        dana.pose(
            loc=(cf[0] + 0.34, cf[1] + 0.05, 0.0), yaw=-0.38, weight=-0.45, lean=0.07 * lift,
            head=(0.24, 0.04, -0.05), hands={"R": "cross", "L": "cross"},
        )
        dana.set_face(eyes=anim.blink_eyes(int(f), "squint", 11), brows="cocky", mouth="neutral")
        _finish(sc, cam, keys, f)

    return update


def build_S10(sc, cam):
    """S10 (428-484): pawn_shop day, Close — Dana warns with raised eyebrow & wagging finger (ACC_NAKLI f457)."""
    info = K.load_set(sc, "pawn_shop", "day")
    dana = K.cast("cop_dana")
    cf = K.spot(info, "case_front")
    keys = anim.CamKeys(
        (428, (0.12, 1.42, 1.28), (-0.30, 2.95, 0.98), 48),
        (484, (0.04, 1.62, 1.28), (-0.30, 2.95, 1.00), 53),
    )

    def update(f):
        accent = anim.out_back((f - ACC_NAKLI) / 7.0) if f >= ACC_NAKLI else 0.0
        wag = 0.05 * math.sin((f - ACC_NAKLI) * 0.55) if f >= ACC_NAKLI else 0.0
        dana.pose(
            loc=cf, yaw=0.14, weight=0.35, lean=0.06 * accent,
            head=(-0.10 + 0.06 * accent, 0.02 - 0.04 * accent, 0.06 * accent),
            hands={
                "R": ("local", (0.20 + wag, -0.28, 0.02 + 0.08 * accent)),
                "L": "hip",
            },
        )
        dana.set_face(
            eyes=anim.blink_eyes(int(f), "open" if f >= ACC_NAKLI else "half", 3),
            brows="cocky" if f >= ACC_NAKLI else "angry",
            mouth="talk_E" if ACC_NAKLI <= f < ACC_NAKLI + 12 else "neutral",
        )
        _finish(sc, cam, keys, f)

    return update


def build_S11(sc, cam):
    """S11 (484-530): pawn_shop day, Medium — Benji gulps nervously clutching notepad; Vivian impatient."""
    info = K.load_set(sc, "pawn_shop", "day")
    benji, viv = K.cast("rookie_cop"), K.cast("lawyer")
    pad = _prop("notepad", "S11_pad")
    cf = K.spot(info, "case_front")
    keys = anim.CamKeys(
        (484, (0.48, 0.60, 1.32), (-0.24, 2.95, 0.94), 39),
        (530, (0.35, 0.85, 1.31), (-0.24, 2.95, 0.96), 42),
    )

    def update(f):
        gulp = math.sin(min(1.0, max(0.0, (f - 498) / 14.0)) * math.pi)
        _pose_props(
            benji,
            dict(loc=(cf[0] - 0.22, cf[1], 0.0), yaw=0.22, weight=-0.35, crouch=0.04 * gulp,
                 head=(-0.14, 0.08 + 0.05 * gulp, 0.05)),
            r_prop=pad, r_off=(-0.06, -0.02, 0.05), l_hand=("local", (-0.12, -0.22, 0.04)),
        )
        benji.set_face(eyes=anim.blink_eyes(int(f), "wide" if gulp > 0.3 else "half", 6), brows="sad", mouth="frown")
        viv.pose(
            loc=(cf[0] + 0.34, cf[1] + 0.05, 0.0), yaw=-0.32, weight=0.5,
            head=(0.24, 0.03, -0.05),
            hands={"R": "hip", "L": ("local", (-0.18, -0.26, 0.02 + 0.02 * math.sin(f * 0.45)))},
        )
        viv.set_face(eyes=anim.blink_eyes(int(f), "half", 12), brows="flat", mouth="frown")
        _finish(sc, cam, keys, f)

    return update


def build_S12(sc, cam):
    """S12 (530-579): pawn_shop day, Close — Pocket beat 1: Benji tucks love letter (order_pad) into guard's chest pocket."""
    info = K.load_set(sc, "pawn_shop", "day")
    benji, guard = K.cast("rookie_cop"), K.cast("guard")
    letter = _prop("order_pad", "S12_letter")
    cf = K.spot(info, "case_front")
    p_guard = (cf[0] - 0.24, cf[1], 0.0)
    p_benji = (cf[0] + 0.32, cf[1], 0.0)
    keys = anim.CamKeys(
        (530, (0.18, 1.25, 1.28), (cf[0] + 0.04, cf[1], 0.96), 46),
        (579, (0.12, 1.48, 1.27), (cf[0] + 0.04, cf[1], 0.98), 50),
    )

    def update(f):
        tuck = anim.smooth((f - 540) / 28)
        _decoy_limp(guard, p_guard, yaw=0.28, lean=0.10, roll=-0.06, head=(0.06, 0.22, -0.14))
        _pose_props(
            benji,
            dict(loc=p_benji, yaw=-0.52, weight=-0.35, lean=0.05 * tuck, head=(0.22, 0.08, 0.0)),
            l_prop=letter, l_off=(-0.08 * tuck, -0.06 - 0.06 * tuck, 0.04 - 0.04 * tuck),
            r_hand="hip",
        )
        benji.set_face(eyes=anim.blink_eyes(int(f), "happy" if tuck > 0.6 else "open", 4), brows="raised", mouth="smile")
        _finish(sc, cam, keys, f)

    return update


def build_S13(sc, cam):
    """S13 (579-612): pawn_shop day, Medium — Pocket beat 2: Vivian slips ticket stub (bill) into guard's pocket."""
    info = K.load_set(sc, "pawn_shop", "day")
    viv, guard = K.cast("lawyer"), K.cast("guard")
    ticket = _bill("S13_ticket")
    cf = K.spot(info, "case_front")
    p_guard = (cf[0] + 0.26, cf[1], 0.0)
    p_viv = (cf[0] - 0.32, cf[1], 0.0)
    keys = anim.CamKeys(
        (579, (0.52, 0.62, 1.32), (cf[0] - 0.02, cf[1], 0.94), 38),
        (612, (0.38, 0.88, 1.30), (cf[0] - 0.02, cf[1], 0.96), 41),
    )

    def update(f):
        slip = anim.smooth((f - 584) / 22)
        _decoy_limp(guard, p_guard, yaw=-0.22, lean=0.10, roll=0.07, head=(-0.08, 0.22, 0.15))
        _pose_props(
            viv,
            dict(loc=p_viv, yaw=0.55, weight=0.4, lean=0.05 * slip, head=(-0.22, 0.06, 0.0)),
            r_prop=ticket, r_off=(0.10 * slip, -0.08 - 0.05 * slip, 0.03 - 0.04 * slip),
            l_hand="hip",
        )
        viv.set_face(eyes=anim.blink_eyes(int(f), "half", 9), brows="cocky", mouth="smirk")
        _finish(sc, cam, keys, f)

    return update


def build_S14(sc, cam):
    """S14 (612-664): pawn_shop day, Close — Pocket beat 3: Dana holds up unpaid tailor's bill with dry smirk."""
    info = K.load_set(sc, "pawn_shop", "day")
    dana, guard = K.cast("cop_dana"), K.cast("guard")
    tailor_bill = _bill("S14_bill")
    cf = K.spot(info, "case_front")
    p_dana = (cf[0] - 0.22, cf[1], 0.0)
    p_guard = (cf[0] + 0.32, cf[1], 0.0)
    keys = anim.CamKeys(
        (612, (0.14, 1.28, 1.28), (cf[0] + 0.02, cf[1], 0.97), 47),
        (664, (0.06, 1.50, 1.27), (cf[0] + 0.02, cf[1], 0.99), 51),
    )

    def update(f):
        show = anim.smooth((f - 616) / 16)
        tuck = anim.smooth((f - 640) / 18)
        _decoy_limp(guard, p_guard, yaw=-0.26, lean=0.10, roll=0.08, head=(-0.06, 0.24, 0.16))
        _pose_props(
            dana,
            dict(loc=p_dana, yaw=0.32 + 0.20 * tuck, weight=0.35, head=(-0.14 - 0.12 * tuck, 0.03, 0.0)),
            r_prop=tailor_bill, r_off=(0.06 + 0.10 * tuck, -0.06 - 0.05 * tuck, 0.06 * show - 0.06 * tuck),
            l_hand="hip",
        )
        dana.set_face(eyes=anim.blink_eyes(int(f), "half", 2), brows="cocky", mouth="smirk")
        _finish(sc, cam, keys, f)

    return update


def build_S15(sc, cam):
    """S15 (664-708): pawn_shop day, Medium — Comedic pause: Dana & Benji crack cheeky grins (ACC_BAAKI f692)."""
    info = K.load_set(sc, "pawn_shop", "day")
    dana, benji = K.cast("cop_dana"), K.cast("rookie_cop")
    cf = K.spot(info, "case_front")
    keys = anim.CamKeys(
        (664, (0.50, 0.56, 1.32), (cf[0] + 0.02, cf[1], 0.95), 39),
        (708, (0.36, 0.84, 1.31), (cf[0] + 0.02, cf[1], 0.97), 43),
    )

    def update(f):
        grin = anim.out_back((f - ACC_BAAKI) / 6.0) if f >= ACC_BAAKI else 0.0
        dana.pose(
            loc=(cf[0] - 0.26, cf[1], 0.0), yaw=0.22 + 0.14 * grin, weight=0.45,
            head=(-0.18 - 0.10 * grin, 0.02, -0.05 * grin),
            hands={"R": "cross", "L": "cross"},
        )
        dana.set_face(
            eyes="happy" if f >= ACC_BAAKI else anim.blink_eyes(int(f), "half", 3),
            brows="cocky",
            mouth="grin" if f >= ACC_BAAKI else "smirk",
        )
        benji.pose(
            loc=(cf[0] + 0.30, cf[1], 0.0), yaw=-0.22 - 0.14 * grin, weight=-0.45,
            head=(0.18 + 0.10 * grin, 0.02, 0.05 * grin),
            hands={"R": "hip", "L": "hip"},
        )
        benji.set_face(
            eyes="happy" if f >= ACC_BAAKI else anim.blink_eyes(int(f), "open", 8),
            brows="raised",
            mouth="grin" if f >= ACC_BAAKI else "smile",
        )
        _finish(sc, cam, keys, f)

    return update


# ---------------------------------------------------------------------------
# ACT III — THE OCEAN DROP & COVER STORY (marina & airboat_dock night, S16-S21)
# ---------------------------------------------------------------------------
def build_S16(sc, cam):
    """S16 (708-759): marina night, Medium — Vivian slides invasion map into briefcase and snaps shut."""
    info = K.load_set(sc, "marina", "night")
    viv, dana, guard = K.cast("lawyer"), K.cast("cop_dana"), K.cast("guard")
    brief = _prop("briefcase", "S16_brief")
    mp = _prop("map", "S16_map")
    d0 = K.spot(info, "dock_main")
    keys = anim.CamKeys(
        (708, (1.35, -1.15, 1.52), (0.02, 1.25, 1.06), 36),
        (759, (1.08, -0.78, 1.50), (0.02, 1.25, 1.08), 40),
    )

    def update(f):
        pack = anim.smooth((f - 716) / 30)
        _pose_props(
            viv,
            dict(loc=(d0[0] - 0.25, d0[1], d0[2]), yaw=0.28, weight=0.35, head=(-0.08, 0.10, 0.0)),
            l_prop=brief, l_off=(0.06, -0.02, 0.04),
            r_prop=mp, r_off=(-0.18 * pack, -0.02, 0.08 - 0.08 * pack),
        )
        viv.set_face(eyes=anim.blink_eyes(int(f), "half", 5), brows="neutral", mouth="smirk")
        dana.pose(
            loc=(d0[0] + 0.40, d0[1] - 0.05, d0[2]), yaw=-0.42, weight=-0.4,
            head=(0.24, 0.04, 0.0), hands={"R": "hip", "L": "rest"},
        )
        dana.set_face(eyes=anim.blink_eyes(int(f), "open", 9), brows="flat", mouth="neutral")
        _decoy_limp(guard, (d0[0] - 0.90, d0[1] + 0.22, d0[2]), yaw=0.35, lean=0.14, roll=0.10)
        _finish(sc, cam, keys, f)

    return update


def build_S17(sc, cam):
    """S17 (759-794): marina night, Close — Dana fastens briefcase into guard's right hand & tests grip."""
    info = K.load_set(sc, "marina", "night")
    dana, guard = K.cast("cop_dana"), K.cast("guard")
    brief = _prop("briefcase", "S17_brief")
    d0 = K.spot(info, "dock_main")
    p_guard = (d0[0] - 0.18, d0[1], d0[2])
    p_dana = (d0[0] + 0.36, d0[1], d0[2])
    keys = anim.CamKeys(
        (759, (0.85, -0.25, 1.54), (0.06, 1.25, 1.18), 46),
        (794, (0.72, -0.02, 1.52), (0.06, 1.25, 1.20), 50),
    )

    def update(f):
        tug = 0.04 * math.sin(min(1.0, max(0.0, (f - 774) / 14.0)) * math.pi)
        _decoy_limp(guard, p_guard, yaw=0.25, lean=0.10, roll=-0.06, briefcase=brief, r_off=(0.04, -0.02, -0.04 - tug))
        grip_pt = Vector((p_guard[0] + 0.22, p_guard[1] - 0.22, p_guard[2] + 0.72 - tug))
        dana.pose(
            loc=p_dana, yaw=-0.62, weight=-0.4, lean=0.06,
            head=(0.24, 0.10, 0.0), hands={"L": grip_pt, "R": "hip"},
        )
        dana.set_face(eyes=anim.blink_eyes(int(f), "squint", 4), brows="angry", mouth="neutral")
        _finish(sc, cam, keys, f)

    return update


def build_S18(sc, cam):
    """S18 (794-836): marina night, Wide — Dana & Vivian watch guard & briefcase drift into night sea."""
    K.load_set(sc, "marina", "night")
    dana, viv, guard = K.cast("cop_dana"), K.cast("lawyer"), K.cast("guard")
    brief = _prop("briefcase", "S18_brief")
    keys = anim.CamKeys(
        (794, (-0.78, 4.65, 1.84), (-0.45, 9.65, 0.56), 24),
        (836, (-0.96, 4.05, 2.00), (-0.45, 9.95, 0.52), 23),
    )

    def update(f):
        t = anim.smooth((f - 794) / 42)
        dana.pose(
            loc=(-0.80, 7.75, 0.41), yaw=math.pi - 0.22, weight=0.4,
            head=(0.12, 0.06, 0.0), hands={"R": "cross", "L": "cross"},
        )
        dana.set_face(eyes=anim.blink_eyes(int(f), "half", 3), brows="flat", mouth="neutral")
        viv.pose(
            loc=(-0.22, 7.85, 0.41), yaw=math.pi + 0.18, weight=-0.35,
            head=(-0.10, 0.06, 0.0), hands={"R": "hip", "L": "rest"},
        )
        viv.set_face(eyes=anim.blink_eyes(int(f), "half", 11), brows="neutral", mouth="neutral")
        _decoy_float(guard, -0.50 + 0.22 * t, 10.05 + 1.35 * t, f, yaw=0.22, briefcase=brief, seed=5)
        _finish(sc, cam, keys, f)

    return update


def build_S19(sc, cam):
    """S19 (836-898): airboat_dock night, Medium — Moody horizontal drift past floating decoy & briefcase."""
    K.load_set(sc, "airboat_dock", "night")
    guard = K.cast("guard")
    brief = _prop("briefcase", "S19_brief")
    keys = anim.CamKeys(
        (836, (-0.15, 2.35, 1.18), (0.62, 5.10, 0.36), 36),
        (898, (-0.75, 2.55, 1.14), (0.58, 5.15, 0.38), 38),
    )

    def update(f):
        t = anim.smooth((f - 836) / 62)
        _decoy_float(guard, 0.55 + 0.25 * t, 5.05 + 0.18 * t, f, yaw=0.38, briefcase=brief, seed=9)
        _finish(sc, cam, keys, f)

    return update


def build_S20(sc, cam):
    """S20 (898-939): airboat_dock night, Close — Close-up on officer's calm eyes-closed face & cap."""
    K.load_set(sc, "airboat_dock", "night")
    guard = K.cast("guard")
    brief = _prop("briefcase", "S20_brief")
    keys = anim.CamKeys(
        (898, (0.35, 3.65, 0.96), (0.62, 5.05, 0.44), 48),
        (939, (0.42, 3.88, 0.92), (0.62, 5.05, 0.46), 52),
    )

    def update(f):
        _decoy_float(guard, 0.62, 5.05, f, yaw=0.22, briefcase=brief, seed=12)
        _finish(sc, cam, keys, f)

    return update


def build_S21(sc, cam):
    """S21 (939-977): marina night, Wide — Quiet wide night horizon across the bay with silhouette drifting."""
    K.load_set(sc, "marina", "night")
    guard = K.cast("guard")
    brief = _prop("briefcase", "S21_brief")
    peli = animals.Animal.from_library("pelican")
    keys = anim.CamKeys(
        (939, (-0.52, 8.55, 1.50), (-0.15, 13.4, 0.38), 24),
        (977, (-0.42, 8.85, 1.46), (0.10, 13.6, 0.40), 25),
    )

    def update(f):
        t = anim.smooth((f - 939) / 38)
        _decoy_float(guard, -0.45 + 0.85 * t, 12.1 + 0.65 * t, f, yaw=-0.35, briefcase=brief, seed=15)
        peli.pose(loc=(-1.25, 8.6, 1.62), yaw=-0.75, walk=None, t=float(f), head_turn=0.14 * math.sin(f * 0.09))
        _finish(sc, cam, keys, f)

    return update


# ---------------------------------------------------------------------------
# ACT IV — GOLDEN DAWN DISCOVERY & RIVAL INTERCEPT (S22-S24)
# ---------------------------------------------------------------------------
def build_S22(sc, cam):
    """S22 (977-1017): marina golden, Wide — Hank walks Pier1, spots decoy, freezes on ACC_LAASH (f999)."""
    K.load_set(sc, "marina", "golden")
    hank, guard = K.cast("fisherman"), K.cast("guard")
    rod = _prop("fishing_rod", "S22_rod")
    brief = _prop("briefcase", "S22_brief")
    gull = animals.Animal.from_library("gull")
    start = (-0.48, 5.45, 0.41)
    stop = (-0.48, 7.65, 0.41)
    keys = anim.CamKeys(
        (977, (-1.02, 3.65, 1.78), (-0.42, 8.25, 0.72), 25),
        (1017, (-0.90, 4.45, 1.68), (-0.42, 8.45, 0.74), 27),
    )

    def update(f):
        _decoy_float(guard, -0.35, 9.75, f, yaw=0.45, briefcase=brief, seed=3)
        gull.pose(loc=(-1.25, 8.6, 1.62), yaw=-0.6, walk=None, t=float(f), head_turn=0.25 * math.sin(f * 0.14))
        if f < ACC_LAASH:
            pos, yaw = K.walk(hank, start, stop, f, 977, ACC_LAASH, hands={"L": "rest"})
            dist = (Vector(pos) - Vector(start)).length
            ph = anim.walk_phase(dist, hank.spec["lib"]["walk"].get("stride", 0.36))
            kw = dict(loc=tuple(pos), yaw=yaw, walk=ph, head=(0.0, 0.06, 0.0))
            _pose_props(hank, kw, r_prop=rod, l_hand="rest")
            hank.set_face(eyes=anim.blink_eyes(int(f), "open", 4), brows="neutral", mouth="smile")
        else:
            jolt = anim.out_back((f - ACC_LAASH) / 6.0)
            kw = dict(
                loc=stop, yaw=math.pi - 0.15, weight=-0.5, lean=-0.14 * jolt,
                head=(0.08, 0.12 - 0.06 * jolt, 0.0),
            )
            _pose_props(hank, kw, r_prop=rod, r_off=(0.04, 0.0, 0.08 * jolt), l_hand=("local", (-0.28, -0.22, 0.12 * jolt)))
            hank.set_face(eyes="wide", brows="raised", mouth="shock")
        _finish(sc, cam, keys, f)

    return update


def build_S23(sc, cam):
    """S23 (1017-1081): marina golden, Close — Hank at crate_sit opens briefcase & pulls out map wide-eyed."""
    info = K.load_set(sc, "marina", "golden")
    hank = K.cast("fisherman")
    brief = _prop("briefcase", "S23_brief")
    mp = _prop("map", "S23_map")
    cs = K.spot(info, "crate_sit")
    keys = anim.CamKeys(
        (1017, (-2.34, 0.18, 1.28), (cs[0], cs[1], 1.14), 45),
        (1081, (-2.44, 0.56, 1.26), (cs[0], cs[1], 1.18), 50),
    )

    def update(f):
        pull = anim.smooth((f - 1025) / 28)
        kw = dict(
            loc=(cs[0], cs[1], 0.41), yaw=0.18, sit=cs[2] - 0.41, lean=0.06 - 0.08 * pull,
            head=(-0.06, 0.10 - 0.08 * pull, 0.0),
        )
        _pose_props(
            hank, kw,
            l_prop=brief, l_off=(0.04, -0.02, -0.02),
            r_prop=mp, r_off=(-0.02, -0.04, -0.02 + 0.10 * pull),
        )
        hank.set_face(
            eyes="wide" if pull > 0.35 else anim.blink_eyes(int(f), "open", 6),
            brows="raised",
            mouth="shock" if pull > 0.45 else "talk_O",
        )
        _finish(sc, cam, keys, f)

    return update


def build_S24(sc, cam):
    """S24 (1081-1130): bank_lobby night, Wide — Courier Glen rushes copied papers to Clay & Boone."""
    info = K.load_set(sc, "bank_lobby", "night")
    glen, clay, boone = K.cast("crowd_office"), K.cast("trooper"), K.cast("swamp_sheriff")
    papers = _prop("newspaper", "S24_papers")
    qh = K.spot(info, "queue_head")
    start = (qh[0] + 1.45, qh[1] - 1.35, 0.0)
    stop = (qh[0] + 0.42, qh[1] - 0.15, 0.0)
    keys = anim.CamKeys(
        (1081, (0.35, 2.75, 1.62), (qh[0] + 0.10, qh[1] + 0.25, 0.96), 27),
        (1130, (0.10, 3.25, 1.56), (qh[0], qh[1] + 0.20, 0.98), 30),
    )

    def update(f):
        pos, yaw = K.walk(glen, start, stop, f, 1081, 1110, stride=0.42, hands={"L": "rest"})
        arr = anim.smooth((f - 1106) / 10)
        gyaw = yaw + (0.65 - yaw) * arr
        dist = (Vector(pos) - Vector(start)).length
        ph = anim.walk_phase(dist, 0.42) if f < 1110 else None
        _pose_props(
            glen,
            dict(loc=tuple(pos), yaw=gyaw, walk=ph, lean=0.08 * arr, head=(-0.15 * arr, 0.04, 0.0)),
            r_prop=papers, r_off=(0.04, -0.06 * arr, 0.06 * arr), l_hand="rest",
        )
        glen.set_face(eyes=anim.blink_eyes(int(f), "wide", 2), brows="raised", mouth="talk_A")
        clay.pose(
            loc=(qh[0] - 0.15, qh[1] + 0.25, 0.0), yaw=-0.38, weight=0.4,
            head=(0.24, 0.03, 0.0), hands={"R": ("local", (0.20, -0.28, 0.06 * arr)), "L": "hip"},
        )
        clay.set_face(eyes=anim.blink_eyes(int(f), "open", 7), brows="raised" if arr > 0.4 else "neutral", mouth="smile" if arr > 0.5 else "neutral")
        boone.pose(
            loc=(qh[0] - 0.80, qh[1] + 0.45, 0.0), yaw=-0.52, weight=-0.4,
            head=(0.30, 0.02, 0.0), hands={"R": "hip", "L": "hip"},
        )
        boone.set_face(eyes=anim.blink_eyes(int(f), "squint", 11), brows="cocky", mouth="smirk")
        _finish(sc, cam, keys, f)

    return update


# ---------------------------------------------------------------------------
# ACT V — THE DOUBLE BLUFF (police_station golden vs bank_lobby night, S25-S31)
# ---------------------------------------------------------------------------
def build_S25(sc, cam):
    """S25 (1130-1170): police_station golden, Wide — Allied HQ theatrical 'emergency' scramble."""
    info = K.load_set(sc, "police_station", "golden")
    dana, benji, viv = K.cast("cop_dana"), K.cast("rookie_cop"), K.cast("lawyer")
    walkie = _prop("walkie", "S25_walkie")
    pad = _prop("notepad", "S25_pad")
    fd = K.spot(info, "front_desk")
    dk = K.spot(info, "desk_clerk")
    keys = anim.CamKeys(
        (1130, (0.82, 1.05, 1.85), (0.05, 4.95, 0.94), 25),
        (1170, (0.55, 1.55, 1.74), (0.10, 4.80, 0.98), 28),
    )

    def update(f):
        wave = 0.08 * math.sin(f * 0.45)
        _pose_props(
            dana,
            dict(loc=(fd[0] - 0.18, fd[1], 0.0), yaw=-0.22, weight=0.45, lean=0.08, head=(-0.10, 0.02, 0.0)),
            r_prop=walkie, r_off=(-0.04, -0.02, 0.07), l_hand=("local", (-0.26, -0.22, 0.12 + wave)),
        )
        dana.set_face(eyes=anim.blink_eyes(int(f), "wide", 3), brows="angry", mouth=_talk_mouth(f, 0, "shout"))
        _pose_props(
            benji,
            dict(loc=(dk[0] + 0.35, dk[1], 0.0), yaw=0.18, lean=0.10, head=(0.0, 0.12, 0.0)),
            l_prop=pad, l_off=(0.04, -0.02, 0.05), r_hand=("local", (0.10, -0.26, 0.05 + 0.04 * math.sin(f * 0.65))),
        )
        benji.set_face(eyes=anim.blink_eyes(int(f), "wide", 7), brows="sad", mouth="talk_O")
        viv.pose(
            loc=(fd[0] + 0.55, fd[1] + 0.12, 0.0), yaw=0.45, weight=-0.4,
            head=(0.24, 0.0, 0.0),
            hands={"R": ("local", (0.24, -0.20, 0.14 - wave)), "L": ("local", (-0.24, -0.20, 0.14 + wave))},
        )
        viv.set_face(eyes=anim.blink_eyes(int(f), "wide", 12), brows="raised", mouth="shock")
        _finish(sc, cam, keys, f)

    return update


def build_S26(sc, cam):
    """S26 (1170-1223): police_station golden, Close — Dana barks urgently into walkie in mock distress."""
    info = K.load_set(sc, "police_station", "golden")
    dana = K.cast("cop_dana")
    walkie = _prop("walkie", "S26_walkie")
    fd = K.spot(info, "front_desk")
    keys = anim.CamKeys(
        (1170, (0.14, 2.98, 1.37), (fd[0], fd[1], 1.02), 47),
        (1223, (0.20, 3.22, 1.36), (fd[0], fd[1], 1.04), 52),
    )

    def update(f):
        bob = 0.03 * math.sin(f * 0.42)
        _pose_props(
            dana,
            dict(loc=fd, yaw=-0.16, weight=0.4, lean=0.08 + 0.02 * math.sin(f * 0.35),
                 head=(-0.08, 0.02 + bob, 0.03 * math.sin(f * 0.3))),
            r_prop=walkie, r_off=(-0.06, -0.02, 0.07 + bob * 0.5),
            l_hand=("local", (-0.24, -0.24, 0.08 - bob)),
        )
        dana.set_face(eyes=anim.blink_eyes(int(f), "wide", 5), brows="angry", mouth=_talk_mouth(f, 2, "shout"))
        _finish(sc, cam, keys, f)

    return update


def build_S27(sc, cam):
    """S27 (1223-1268): police_station golden, Medium — Benji furiously jots dispatches; Vivian waves in mock panic."""
    info = K.load_set(sc, "police_station", "golden")
    benji, viv = K.cast("rookie_cop"), K.cast("lawyer")
    pad = _prop("notepad", "S27_pad")
    fd = K.spot(info, "front_desk")
    keys = anim.CamKeys(
        (1223, (-0.18, 2.30, 1.42), (fd[0], fd[1], 0.98), 36),
        (1268, (-0.06, 2.58, 1.40), (fd[0], fd[1], 1.00), 39),
    )

    def update(f):
        scrib = 0.04 * math.sin(f * 0.85)
        wave = 0.07 * math.sin(f * 0.48)
        _pose_props(
            benji,
            dict(loc=(fd[0] - 0.28, fd[1], 0.0), yaw=-0.12, weight=0.35, lean=0.09, head=(-0.08, 0.14, 0.0)),
            l_prop=pad, l_off=(0.06, -0.04, 0.05),
            r_hand=("local", (0.04 + scrib, -0.28, 0.05 + 0.02 * math.cos(f * 0.85))),
        )
        benji.set_face(eyes=anim.blink_eyes(int(f), "wide", 4), brows="sad", mouth="grit")
        viv.pose(
            loc=(fd[0] + 0.34, fd[1] + 0.06, 0.0), yaw=0.38, weight=-0.4,
            head=(0.24, 0.02, 0.04 * math.sin(f * 0.4)),
            hands={"R": ("local", (0.24, -0.22, 0.12 + wave)), "L": ("local", (-0.22, -0.22, 0.12 - wave))},
        )
        viv.set_face(eyes=anim.blink_eyes(int(f), "wide", 10), brows="raised", mouth=_talk_mouth(f, 1, "shock"))
        _finish(sc, cam, keys, f)

    return update


def build_S28(sc, cam):
    """S28 (1268-1333): police_station golden, Close — On ACC_CODE (f1309), Dana drops fake panic into sly smirk."""
    info = K.load_set(sc, "police_station", "golden")
    dana = K.cast("cop_dana")
    walkie = _prop("walkie", "S28_walkie")
    fd = K.spot(info, "front_desk")
    keys = anim.CamKeys(
        (1268, (0.12, 2.98, 1.37), (fd[0], fd[1], 1.02), 48),
        (1333, (0.16, 3.24, 1.36), (fd[0], fd[1], 1.05), 54),
    )

    def update(f):
        flip = anim.smooth((f - ACC_CODE) / 10.0) if f >= ACC_CODE else 0.0
        _pose_props(
            dana,
            dict(
                loc=fd, yaw=-0.16 + 0.18 * flip, weight=0.4 - 0.7 * flip, lean=0.07 * (1.0 - flip),
                head=(-0.05 + 0.10 * flip, 0.02 - 0.04 * flip, -0.06 * flip),
            ),
            r_prop=walkie, r_off=(-0.05 + 0.10 * flip, -0.02, 0.07 - 0.18 * flip),
            l_hand="hip",
        )
        if f < ACC_CODE:
            dana.set_face(eyes=anim.blink_eyes(int(f), "wide", 2), brows="angry", mouth=_talk_mouth(f, 0, "talk_O"))
        else:
            dana.set_face(eyes=anim.blink_eyes(int(f), "half", 2), brows="cocky", mouth="smirk")
        _finish(sc, cam, keys, f)

    return update


def build_S29(sc, cam):
    """S29 (1333-1395): bank_lobby night, Medium — Glen intercepts walkie code, scribbles, grins to Clay."""
    info = K.load_set(sc, "bank_lobby", "night")
    glen, clay = K.cast("crowd_office"), K.cast("trooper")
    walkie = _prop("walkie", "S29_walkie")
    pad = _prop("notepad", "S29_pad")
    wd = K.spot(info, "writing_desk")
    keys = anim.CamKeys(
        (1333, (-1.50, 0.90, 1.44), (-1.72, 3.0, 1.00), 36),
        (1395, (-1.60, 1.22, 1.42), (-1.72, 3.0, 1.02), 40),
    )

    def update(f):
        aha = anim.smooth((f - 1362) / 14.0)
        _pose_props(
            glen,
            dict(loc=(wd[0] - 0.28, wd[1], 0.0), yaw=-0.18 - 0.28 * aha, weight=0.35,
                 head=(-0.10 - 0.22 * aha, 0.06 - 0.05 * aha, 0.0)),
            r_prop=walkie, r_off=(-0.05, -0.02, 0.07 - 0.06 * aha),
            l_prop=pad, l_off=(0.04, -0.02, 0.04),
        )
        glen.set_face(
            eyes=anim.blink_eyes(int(f), "happy" if aha > 0.6 else "squint", 4),
            brows="raised" if aha > 0.4 else "neutral",
            mouth="grin" if aha > 0.5 else "neutral",
        )
        clay.pose(
            loc=(wd[0] + 0.34, wd[1] + 0.06, 0.0), yaw=0.35, weight=-0.4, lean=0.06 * aha,
            head=(0.24, 0.02, 0.0), hands={"R": "hip", "L": "rest"},
        )
        clay.set_face(
            eyes=anim.blink_eyes(int(f), "open", 9),
            brows="cocky" if aha > 0.4 else "neutral",
            mouth="grin" if aha > 0.6 else "smirk",
        )
        _finish(sc, cam, keys, f)

    return update


def build_S30(sc, cam):
    """S30 (1395-1452): bank_lobby night, Close — Clay & Boone lean together grinning smugly, hooked on bait."""
    info = K.load_set(sc, "bank_lobby", "night")
    clay, boone = K.cast("trooper"), K.cast("swamp_sheriff")
    qh = K.spot(info, "queue_head")
    keys = anim.CamKeys(
        (1395, (0.04, 4.50, 1.38), (qh[0], qh[1], 1.04), 46),
        (1452, (0.00, 4.74, 1.38), (qh[0], qh[1], 1.06), 51),
    )

    def update(f):
        smug = anim.smooth((f - 1405) / 24.0)
        clay.pose(
            loc=(qh[0] - 0.28, qh[1], 0.0), yaw=-0.16, weight=0.45, lean=0.04 * smug,
            head=(-0.18, 0.0, -0.05 * smug), hands={"R": "cross", "L": "cross"},
        )
        clay.set_face(eyes=anim.blink_eyes(int(f), "half", 3), brows="cocky", mouth="grin")
        boone.pose(
            loc=(qh[0] + 0.28, qh[1] + 0.04, 0.0), yaw=0.22, weight=-0.45, lean=0.05 * smug,
            head=(0.18, -0.02, 0.05 * smug), hands={"R": "hip", "L": "hip"},
        )
        boone.set_face(eyes=anim.blink_eyes(int(f), "happy" if smug > 0.6 else "half", 8), brows="cocky", mouth="grin")
        _finish(sc, cam, keys, f)

    return update


def build_S31(sc, cam):
    """S31 (1452-1514): bank_lobby night, Wide — Vault triumph: Boone holds stolen map high; Clay pumps fist."""
    info = K.load_set(sc, "bank_lobby", "night")
    boone, clay, glen = K.cast("swamp_sheriff"), K.cast("trooper"), K.cast("crowd_office")
    mp = _prop("map", "S31_map")
    vd = K.spot(info, "vault_door")
    keys = anim.CamKeys(
        (1452, (-2.25, 6.75, 1.56), (vd[0], vd[1], 1.06), 27),
        (1514, (-2.42, 7.25, 1.52), (vd[0], vd[1], 1.10), 30),
    )

    def update(f):
        cheer = anim.out_back((f - 1462) / 14.0) if f >= 1462 else 0.0
        pump = 0.08 * math.sin(f * 0.35)
        _pose_props(
            boone,
            dict(loc=(vd[0], vd[1], 0.0), yaw=0.08, weight=0.35, head=(0.0, -0.05 * cheer, 0.0)),
            r_prop=mp, r_off=(0.10, -0.04, 0.14 + 0.12 * cheer), l_hand="hip",
        )
        boone.set_face(eyes="happy" if cheer > 0.5 else anim.blink_eyes(int(f), "open", 4), brows="cocky", mouth="grin")
        clay.pose(
            loc=(vd[0] + 0.68, vd[1] - 0.15, 0.0), yaw=0.25, weight=-0.4,
            head=(0.16, -0.02, 0.0),
            hands={"R": ("local", (0.26, -0.22, 0.18 + pump)), "L": "hip"},
        )
        clay.set_face(eyes="happy", brows="raised", mouth="grin")
        glen.pose(
            loc=(vd[0] - 0.68, vd[1] - 0.20, 0.0), yaw=-0.28, weight=0.35,
            head=(-0.18, 0.0, 0.0), hands={"R": "wave", "L": "rest"},
        )
        glen.set_face(eyes=anim.blink_eyes(int(f), "happy", 10), brows="raised", mouth="grin")
        _finish(sc, cam, keys, f)

    return update


# ---------------------------------------------------------------------------
# ACT VI — THE REVEAL & EMPTY-BEACH PUNCHLINE (S32-S37)
# ---------------------------------------------------------------------------
def build_S32(sc, cam):
    """S32 (1514-1571): police_station day, Close — Dana & Vivian clink coffee cups calmly with effortless smirks."""
    info = K.load_set(sc, "police_station", "day")
    dana, viv = K.cast("cop_dana"), K.cast("lawyer")
    cup_d = _prop("coffee_cup", "S32_cupD")
    cup_v = _prop("coffee_cup", "S32_cupV")
    fd = K.spot(info, "front_desk")
    keys = anim.CamKeys(
        (1514, (0.14, 2.92, 1.37), (fd[0], fd[1], 1.03), 47),
        (1571, (0.20, 3.16, 1.36), (fd[0], fd[1], 1.05), 51),
    )

    def update(f):
        clink = math.sin(min(1.0, max(0.0, (f - 1528) / 22.0)) * math.pi)
        _pose_props(
            dana,
            dict(loc=(fd[0] - 0.26, fd[1], 0.0), yaw=-0.18, weight=0.4, head=(-0.16, 0.02, 0.0)),
            r_prop=cup_d, r_off=(0.08 * clink, -0.04, 0.05 + 0.04 * clink), l_hand="hip",
        )
        dana.set_face(eyes=anim.blink_eyes(int(f), "half", 3), brows="cocky", mouth="smirk")
        _pose_props(
            viv,
            dict(loc=(fd[0] + 0.28, fd[1] + 0.04, 0.0), yaw=0.28, weight=-0.4, head=(0.18, 0.02, 0.0)),
            l_prop=cup_v, l_off=(-0.08 * clink, -0.04, 0.05 + 0.04 * clink), r_hand="hip",
        )
        viv.set_face(eyes=anim.blink_eyes(int(f), "happy" if clink > 0.5 else "half", 9), brows="raised", mouth="smirk")
        _finish(sc, cam, keys, f)

    return update


def build_S33(sc, cam):
    """S33 (1571-1635): police_station day, Medium — Benji waves fake map & points wrong way (ACC_GALAT f1606)."""
    info = K.load_set(sc, "police_station", "day")
    benji, dana = K.cast("rookie_cop"), K.cast("cop_dana")
    mp = _prop("map", "S33_map")
    fd = K.spot(info, "front_desk")
    keys = anim.CamKeys(
        (1571, (-0.18, 2.30, 1.42), (fd[0], fd[1], 0.98), 35),
        (1635, (-0.04, 2.60, 1.40), (fd[0], fd[1], 1.00), 39),
    )

    def update(f):
        pt = anim.out_back((f - ACC_GALAT) / 7.0) if f >= ACC_GALAT else 0.0
        wave = 0.04 * math.sin(f * 0.35)
        _pose_props(
            benji,
            dict(loc=(fd[0] - 0.26, fd[1], 0.0), yaw=-0.10, weight=0.4, head=(-0.10 + 0.26 * pt, 0.02, -0.05 * pt)),
            r_prop=mp, r_off=(0.04 + wave, -0.04, 0.06),
            l_hand=("local", (-0.36 * pt - 0.14, -0.20, 0.08 * pt)),
        )
        benji.set_face(
            eyes="happy" if f >= ACC_GALAT else anim.blink_eyes(int(f), "open", 5),
            brows="cocky" if f >= ACC_GALAT else "raised",
            mouth="grin",
        )
        dana.pose(
            loc=(fd[0] + 0.34, fd[1] + 0.06, 0.0), yaw=0.34, weight=-0.45,
            head=(0.24, -0.02 + 0.04 * math.sin(f * 0.45) * pt, 0.0),
            hands={"R": "hip", "L": "hip"},
        )
        dana.set_face(
            eyes="happy" if f >= ACC_GALAT else anim.blink_eyes(int(f), "half", 11),
            brows="raised",
            mouth="grin" if f >= ACC_GALAT else "smile",
        )
        _finish(sc, cam, keys, f)

    return update


def build_S34(sc, cam):
    """S34 (1635-1689): bank_lobby night, Close — Boone nods solemnly & points march order; Clay takes notes."""
    info = K.load_set(sc, "bank_lobby", "night")
    boone, clay = K.cast("swamp_sheriff"), K.cast("trooper")
    clip = _prop("clipboard", "S34_clip")
    qh = K.spot(info, "queue_head")
    keys = anim.CamKeys(
        (1635, (0.04, 4.48, 1.38), (qh[0], qh[1], 1.04), 46),
        (1689, (0.00, 4.74, 1.37), (qh[0], qh[1], 1.06), 51),
    )

    def update(f):
        order = anim.smooth((f - 1650) / 14.0)
        nod = 0.08 * math.sin(min(1.0, max(0.0, (f - 1644) / 14.0)) * math.pi)
        boone.pose(
            loc=(qh[0] - 0.26, qh[1], 0.0), yaw=-0.12, weight=0.45, lean=0.06 * order,
            head=(-0.08, 0.04 + nod, 0.0),
            hands={"R": ("local", (0.18, -0.36 * order - 0.16, 0.08 * order)), "L": "hip"},
        )
        boone.set_face(eyes=anim.blink_eyes(int(f), "squint", 4), brows="angry", mouth="grit")
        _pose_props(
            clay,
            dict(loc=(qh[0] + 0.30, qh[1] + 0.06, 0.0), yaw=0.28, weight=-0.35, head=(0.20, 0.08, 0.0)),
            l_prop=clip, l_off=(0.06, -0.02, 0.05),
            r_hand=("local", (0.06, -0.26, 0.04 + 0.03 * math.sin(f * 0.6))),
        )
        clay.set_face(eyes=anim.blink_eyes(int(f), "open", 9), brows="flat", mouth="neutral")
        _finish(sc, cam, keys, f)

    return update


def build_S35(sc, cam):
    """S35 (1689-1736): beach_boulevard golden, Medium — Rival squad marches briskly into position."""
    info = K.load_set(sc, "beach_boulevard", "golden")
    boone = K.cast("swamp_sheriff")
    clay = K.cast("trooper")
    teo = K.cast("bouncer")
    ex = K.cast("extra1")
    targets = [K.spot(info, s) for s in ("lineup_b", "lineup_c", "lineup_d", "lineup_e")]
    keys = anim.CamKeys(
        (1689, (0.35, -1.65, 1.48), (-0.10, 1.4, 0.98), 34),
        (1736, (0.10, -1.45, 1.46), (0.05, 1.4, 1.00), 37),
    )

    def update(f):
        for k, (fig, dst, seed) in enumerate((
            (teo, targets[0], 2),
            (boone, targets[1], 5),
            (clay, targets[2], 8),
            (ex, targets[3], 12),
        )):
            src = (dst[0] - 1.9, dst[1], dst[2])
            pos, yaw = K.walk(fig, src, dst, f, 1689, 1728, stride=0.40, swagger=1.1)
            turn = anim.smooth((f - 1724) / 10.0)
            fyaw = yaw + (0.0 - yaw) * turn
            if f >= 1728:
                fig.pose(loc=dst, yaw=fyaw, weight=0.35 if k % 2 == 0 else -0.35, hands={"R": "hip", "L": "rest"})
            fig.set_face(eyes=anim.blink_eyes(int(f), "squint", seed), brows="angry", mouth="neutral")
        _finish(sc, cam, keys, f)

    return update


def build_S36(sc, cam):
    """S36 (1736-1777): beach_boulevard golden, Wide — Wide pull-back across sunny empty beach & perched gull."""
    info = K.load_set(sc, "beach_boulevard", "golden")
    boone = K.cast("swamp_sheriff")
    clay = K.cast("trooper")
    teo = K.cast("bouncer")
    ex = K.cast("extra1")
    gull = animals.Animal.from_library("gull")
    spots = [K.spot(info, s) for s in ("lineup_b", "lineup_c", "lineup_d", "lineup_e")]
    keys = anim.CamKeys(
        (1736, (1.85, -5.2, 1.75), (0.0, 1.4, 0.85), 25),
        (1777, (2.45, -6.8, 1.95), (0.0, 1.4, 0.82), 23),
    )

    def update(f):
        for k, (fig, loc, seed) in enumerate((
            (teo, spots[0], 3),
            (boone, spots[1], 6),
            (clay, spots[2], 9),
            (ex, spots[3], 13),
        )):
            fig.pose(
                loc=loc, yaw=0.0, weight=0.35 if k % 2 == 0 else -0.35,
                head=(0.12 * math.sin(f * 0.09 + k), 0.0, 0.0),
                hands={"R": "cross", "L": "cross"} if k in (0, 3) else {"R": "hip", "L": "hip"},
            )
            fig.set_face(eyes=anim.blink_eyes(int(f), "squint", seed), brows="flat", mouth="neutral")
        gull.pose(loc=(1.15, -2.35, 0.16), yaw=-0.45, walk=None, t=float(f), head_turn=0.32 * math.sin(f * 0.14))
        _finish(sc, cam, keys, f)

    return update


def build_S37(sc, cam):
    """S37 (1777-1824): beach_boulevard golden, Close — Punchline: Boone & Clay drop to deadpan frowns (ACC_NAHI f1813) as pelican waddles past."""
    info = K.load_set(sc, "beach_boulevard", "golden")
    boone, clay = K.cast("swamp_sheriff"), K.cast("trooper")
    peli = animals.Animal.from_library("pelican")
    mid = K.spot(info, "lineup_mid")
    keys = anim.CamKeys(
        (1777, (0.18, -0.35, 1.42), (0.0, 1.4, 1.06), 44),
        (1824, (0.12, -0.08, 1.40), (0.0, 1.4, 1.08), 50),
    )

    def update(f):
        t = anim.smooth((f - 1777) / 47.0)
        drop = anim.out_back((f - ACC_NAHI) / 6.0) if f >= ACC_NAHI else 0.0
        scan = 0.28 * math.sin((f - 1777) * 0.18) * (1.0 - drop)
        for fig, dx, yaw, seed in ((boone, -0.28, -0.06, 4), (clay, 0.28, 0.06, 9)):
            fig.pose(
                loc=(mid[0] + dx, mid[1], mid[2]),
                yaw=yaw,
                weight=0.3 if dx < 0 else -0.3,
                crouch=0.04 * drop,
                lean=0.04 * drop,
                head=(scan, 0.06 * drop, 0.0),
                hands={"R": "rest" if drop > 0.3 else "hip", "L": "rest"},
            )
            if f < ACC_NAHI:
                fig.set_face(eyes=anim.blink_eyes(int(f), "squint", seed), brows="raised", mouth="neutral")
            else:
                fig.set_face(eyes="half", brows="flat", mouth="frown")
        # Pelican waddles calmly right across the sunny foreground promenade
        px = -1.45 + 2.90 * t
        peli.pose(loc=(px, 0.42, 0.15), yaw=-math.pi / 2, walk=t * 4.2, t=float(f), head_turn=-0.18)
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
