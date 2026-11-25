# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Mr Miro
"""Short 07 "The date" (v2): every shot as build(sc, cam) -> update(frame). Global frames at 30 fps (picture 0..875).
Timing anchors are word onsets from voice/vo/vo07_words.json (see shorts/07_the_date/PLAN.md).
v2 (critic round 1): acting layer on every figure, dissolves for place/time changes, beats settled on the key words,
feet on the car floor, clasped-hands insert, phone visible on "call", POV grip uncrossed, animated pedestrians and
traffic, the ending split into 3 framings, warmer golden payoff, whiter heads at night."""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "sets")]
import bmesh  # noqa: E402
import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

import anim  # noqa: E402
import char  # noqa: E402
import core  # noqa: E402
import geo  # noqa: E402
import kit  # noqa: E402
import mats  # noqa: E402
import props  # noqa: E402
from anim import CamKeys, Track, act, add3, gest  # noqa: E402

V = Vector
W = dict(robbing=40, date=84, partner=124, gym=136, bar=162, meditation=186, retreat=204, hit=242, corner=272,
         together=290, quality=340, time=352, hold=382, hands=388, text=420, call=431, apart=452, careful=484,
         goodnight=537, message=546, ignore=564, notices=598, treat=636, shapes=650, story=666, plays=676, out=684,
         see=706, police=794, leaving=822, read=846)
END = 876
# measured by check_shot (largest face, median): pull the keyed cameras in so the acting face is >= ~12% of the frame
TIGHT = {"04": 0.82, "06": 0.92, "07": 0.88, "09": 0.85, "10": 0.86, "12": 0.76, "13": 0.93}
anim.SHAKES[:] = [(40, 0.5), (474, 0.8), (564 + 5, 0.9), (650 - 3, 1.0), (684, 0.6), (710, 0.5), (844, 0.7)]
SHOTS = [  # id, start, end, transition in
    ("01", 0, 104, None), ("02", 104, 150, "dissolve"), ("03", 150, 182, "dissolve"), ("04", 182, 224, "dissolve"),
    ("05", 224, 311, "dissolve"), ("06", 311, 372, "dissolve"), ("07", 372, 407, "dissolve"), ("08a", 407, 429, "dissolve"),
    ("08b", 429, 473, "cut"), ("09", 473, 504, "dissolve"), ("10", 504, 584, "dissolve"), ("11", 584, 620, "dissolve"),
    ("12", 620, 699, "cut"), ("13", 699, 809, "dissolve"), ("14", 809, END, "cut")]
DISSOLVE = 8


def render_range(sid):
    i = [s[0] for s in SHOTS].index(sid)
    _, a, b, tin = SHOTS[i]
    if tin == "dissolve":
        a -= DISSOLVE // 2
    if i + 1 < len(SHOTS) and SHOTS[i + 1][3] == "dissolve":
        b += DISSOLVE // 2
    return a, b


# ------------------------------------------------------------------ light presets (light follows the story)
def day(sc, toward=(-0.6, -0.65, 0.55), light=0.45, haze=0.4, energy=3.7):
    t = V(toward)
    core.world_sky(sc, top="#5a95de", horizon="#d8f0f6", sun_dir=t, light_strength=light, haze=haze + 0.25, clouds=0.9, glow=0.985)   # softer than flat cobalt
    core.sun(sc, toward=t, energy=energy, color="#ffe2b8", angle_deg=1.0)
    import lightrig
    lightrig.build(sc, "day")


def golden(sc, toward=(-0.75, -0.5, 0.2)):
    t = V(toward)
    core.world_sky(sc, top="#8c7fc0", horizon="#ffb46a", sun_dir=t, sun_glow="#ffe2a0", light_strength=0.42, haze=0.4,
                   light_color="#ecb88a", glow=0.9988)
    core.sun(sc, toward=t, energy=4.0, color="#ffc890", angle_deg=1.2)
    sc.view_settings.exposure = -0.25
    import lightrig
    lightrig.build(sc, "golden")


def night(sc, exposure=0.4):
    core.world_sky(sc, top="#0c1444", horizon="#3c3a78", ground="#171a32", clouds=0.35, light_strength=0.3,
                   cloud_lo="#161a3c", cloud_hi="#6c74a8", stars=0.9,
                   light_color="#5d64a2", sun_dir=V((0.4, 0.8, 0.45)), sun_glow="#dfe6ff", haze=0.0, glow=0.995)
    core.sun(sc, toward=(0.4, 0.8, 0.45), energy=0.6, color="#b4c4ff", angle_deg=0.6, name="Moon")
    sc.view_settings.exposure = exposure
    import lightrig
    lightrig.build(sc, "night")


def dusk(sc):
    t = V((0.8, 0.5, 0.08))
    core.world_sky(sc, top="#2b3f8f", horizon="#ff9a7a", sun_dir=t, sun_glow="#ffb080", light_strength=0.35,
                   light_color="#8a80c8", clouds=0.4, haze=0.3)
    core.sun(sc, toward=t, energy=1.8, color="#ff9a6a", angle_deg=1.5)
    sc.view_settings.exposure = 0.1
    import lightrig
    lightrig.build(sc, "dusk")


# ------------------------------------------------------------------ helpers
FIGS = []


def fig(key, name=None):
    f = char.Figure(name or key, char.CAST[key])
    FIGS.append(f)
    return f


def face(g, f, eyes, brows, mouth, seed=0, extra=None, blink=True):
    e = anim.blink_eyes(int(f), eyes, seed) if blink else eyes
    g.set_face(eyes=e, brows=brows, mouth=mouth, extra=extra)


def laugh_mouth(f, rate=3):
    return "grin" if (int(f) // rate) % 2 == 0 else "talk_A"


def pose2(g, base, hands_fn=None, props_=None):
    """Pose twice: first for the matrices, then with hands computed from them."""
    g.pose(**base)
    hands = hands_fn(g) if hands_fn else base.get("hands")
    g.pose(**dict(base, hands=hands, hand_props=props_))


def hold_hands_point(a, b, drop=0.36, fwd=0.08):
    pa = a.M["body"] @ V((-a.bw * 0.43, 0, a.bh * 0.2))
    pb = b.M["body"] @ V((b.bw * 0.43, 0, b.bh * 0.2))
    pa2 = a.M["body"] @ V((a.bw * 0.43, 0, a.bh * 0.2))
    pb2 = b.M["body"] @ V((-b.bw * 0.43, 0, b.bh * 0.2))
    if (pa - pb).length < (pa2 - pb2).length:
        m, sa, sb = (pa + pb) / 2, "L", "R"
    else:
        m, sa, sb = (pa2 + pb2) / 2, "R", "L"
    fw = (a.M["root"].to_3x3() @ V((0, -1, 0)))
    return m - V((0, 0, drop)) + fw * fwd, sa, sb


def hide_head(figure, hide=True):
    for ob, M, to in figure.acc:
        if to != "body":
            ob.hide_render = hide
    figure.head.hide_render = hide


def legs_hide(figure, hide=True):
    """POV: the eye sits in the head, so legs and shoes would stray into frame as loose lines; arms and hands are
    thinned (seen from 30 cm they would read as fat tubes)."""
    figure.pov_scale = 0.45 if hide else 1.0
    figure.idle_amt = 0.25 if hide else 1.0
    for ob, _, _ in figure.wrist:
        ob.hide_render = False
    for k in ("armL", "armR"):
        figure.limbs[k].data.bevel_depth = char.LIMB_R * (0.4 if hide else 1.0)
    for k in ("legL", "legR"):
        if k in figure.limbs:
            figure.limbs[k].hide_render = hide
    for sh in list(figure.shoes.values()) + list(figure.soles.values()):
        sh.hide_render = hide


def phone_to_cam(ph, pos, cam_pos):
    d = (V(cam_pos) - V(pos)).normalized()
    q = (-d).to_track_quat("Y", "Z")
    ph.matrix_world = Matrix.Translation(pos) @ q.to_matrix().to_4x4()


def dress_shot(sc, cams, kinds, seed, exclude, n=30, clear=()):
    """Fill the bare lower part of each listed camera view (pos, tgt, lens) with context props; `clear` = points
    (camera path samples) that must stay free of props."""
    import dress
    bpy.context.view_layer.update()
    total = 0
    for k, (pos, tgt, lens) in enumerate(cams):
        total += dress.dress(sc, V(pos), V(tgt), lens, kinds, seed=seed * 10 + k, exclude=exclude, n=n, clear=clear)
    return total


def idle_extra(key, name, loc, yaw, lean=0.0, seed=40, hands=None, sit=None, legs=None, eyes="half"):
    """A background figure who just lives there (leans on a rail, sips, looks around): posed by the ambient pass."""
    import ambient
    g = fig(key, name)

    def fn(f):
        g.pose(loc=loc, yaw=yaw, lean=lean, sit=sit, legs=legs, head=act(f, seed, 0.7 if eyes != "closed" else 0.25),
               hands=hands or {"L": "hip", "R": "rest"})
        face(g, f, eyes, "neutral", "smirk" if eyes != "closed" else "smile", seed % 7, blink=eyes != "closed")
    ambient.add(fn)
    return g


def seat_in_car(*figs):
    """In a car the legs are under the dash: hide legs, shoes and soles (they clipped the door/dash from side angles)."""
    for g in figs:
        for k in ("legL", "legR"):
            g.limbs[k].hide_render = True
        for o in list(g.shoes.values()) + list(g.soles.values()):
            o.hide_render = True


def hide_near_lens(cam_k, prefixes=("Bulb",), r=2.2):
    """Small practicals (string-light bulbs) close to the lens blow out into big white discs: hide them."""
    pts = [k[1] for k in cam_k.keys]
    bpy.context.view_layer.update()
    for ob in bpy.data.objects:
        if ob.name.startswith(prefixes) and any((ob.matrix_world.translation - V(p)).length < r for p in pts):
            ob.hide_render = True


def keys_cams(cam_k, idx=(0, -1)):
    return [(cam_k.keys[i][1], cam_k.keys[i][2], cam_k.keys[i][3]) for i in idx]


def pov_hands(g, ph_pos, cam):
    """POV: hide the body, keep the line arms and dot hands gripping the phone's sides."""
    right = cam.matrix_world.to_3x3() @ V((1, 0, 0))
    up = cam.matrix_world.to_3x3() @ V((0, 1, 0))
    # a camera looking along the figure's forward axis has its right vector on the figure's local -X ("L") side
    return {"L": ph_pos + right * 0.058 - up * 0.03, "R": ph_pos - right * 0.058 - up * 0.02}   # gripping the lower edges


class Walker:
    """A background figure walking a polyline at constant speed (loops), with the acting layer on its head."""

    def __init__(self, key, name, path, speed=1.0, offset=0.0, seed=0, face_=("open", "neutral", "smile"), pingpong=True):
        self.g = fig(key, name)
        self.path, self.speed, self.offset, self.seed, self.face = path, speed, offset, seed, face_
        self.L = anim.path_length(path)
        self.pp = pingpong

    def update(self, f):
        d = self.offset + f / 30 * self.speed
        if self.pp:                       # walk back and forth inside the frame (never pops at an edge)
            m = d % (2 * self.L)
            s = m if m <= self.L else 2 * self.L - m
            p, yaw = anim.path_point(self.path, min(max(s, 0.001), self.L - 0.001))
            if m > self.L:
                yaw += math.pi
        else:
            s = d % self.L
            p, yaw = anim.path_point(self.path, s)
        self.g.pose(loc=p, yaw=yaw, walk=anim.walk_phase(s), hands={}, head=act(f, self.seed, 0.6))
        face(self.g, f, self.face[0], self.face[1], self.face[2], self.seed)


class Traffic:
    """Cars driving along X at constant speed, wrapping inside [x0, x1]."""

    def __init__(self, C, specs, z=0.0, x0=-80, x1=80):
        self.cars = [(kit.car(f"Tr{i}", (0, y, z), yaw, col, kind, C, plate=f"SUN {400 + 31 * i}"), x, y, v)
                     for i, (x, y, yaw, col, kind, v) in enumerate(specs)]
        self.x0, self.x1, self.z = x0, x1, z

    def update(self, f):
        span = self.x1 - self.x0
        for car, x, y, v in self.cars:
            xx = self.x0 + ((x + v * f / 30) - self.x0) % span
            car.location = (xx, y, self.z)


def setup(sc, samples, scale):
    core.setup_render(sc, samples=samples, scale=scale)
    sc.render.use_motion_blur = True
    sc.render.motion_blur_shutter = 0.22     # smoother motion (owner, prompt 12); 0.35+ smeared faces, 0.16 read choppy
    core.compositor(sc, bloom=0.18, bloom_threshold=1.6)
    return core.camera(sc, (0, -5, 1.5), (0, 0, 1), lens=28)


def _bag(C):
    kraft = mats.painted("Kraft", "#c49a63", var=0.1, detail_scale=80, bump=0.3)
    bag = geo.empty("Bag", (0, 0, 0), C)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= 0.2 * (1.0 if v.co.z > 0 else 0.92)
        v.co.y *= 0.14 * (1.0 if v.co.z > 0 else 0.92)
        v.co.z = v.co.z * 0.3 - 0.17
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.z > 0.9], context="FACES")    # open top
    body = geo.obj_from_bm("BagBody", bm, kraft, coll=C)
    sol = body.modifiers.new("Wall", "SOLIDIFY")
    sol.thickness = 0.004
    geo.add_outline(body, 0.004, mats.outline_mat())
    rim = geo.box("BagRim", (0.205, 0.145, 0.03), (0, 0, -0.035), mats.flat("KraftRim", "#b98c55", rough=0.8), coll=C)
    rim.parent = bag
    crease = geo.box("BagCrease", (0.004, 0.142, 0.26), (0.0, 0.0, -0.19), mats.flat("KraftCrease", "#a87d4a"), coll=C)
    crease.parent = bag
    for sx in (-1, 1):
        h = geo.tube(f"BagHandle{sx}", [(sx * 0.07, 0.0, -0.035), (sx * 0.035, 0.0, 0.0), (0.0, 0.0, 0.012)], 0.009,
                     mats.flat("Kraft2", "#8a5f32"), C)
        h.parent = bag
    body.parent = bag
    return bag


# ================================================================== 01 — the robbery date (interior)
def s01(sc, cam):
    import liquor_interior
    liquor_interior.build(sc)
    C = geo.collection("Cast")
    clerk, ray, nova = fig("clerk"), fig("ray"), fig("nova")
    bag = _bag(C)
    gun = props.toy_pistol("Toy", C)
    gun_parts = [gun] + list(gun.children_recursive)
    import fx
    for k, f0 in enumerate((58, 70)):              # the clerk sweats buckets in his medium: drops flick off his temples
        fx.water_burst(f"Sweat{k}", (lambda sx: (lambda f: clerk.head.matrix_world @ V((sx * char.R * 0.95, -char.R * 0.2, char.R * 0.25))))(1 if k % 2 == 0 else -1),
                       f0, n=4, speed=0.6, up=0.8, spread=1.0, size=0.014, life=16, seed=20 + k)
    fx.sweat(clerk, "ClerkSweat", 30, 104, n=4, seed=21, r=0.017, period=28)
    heart = anim.heart_mesh("Heart", 0.2, C)
    cash = props.cash_stack("Cash", C)
    import bottles
    import physics
    for nm in ("CounterTop", "Floor", "Counter"):
        if nm in bpy.data.objects:
            physics.passive(bpy.data.objects[nm])
    knock = bottles.place(3, (-3.52, 1.75, 0.765), rot_z=1.4, coll=C, name="KnockBottle")
    # (no knock-over: in the tighter wide its fall crossed the gun and read as a floating bottle — final critic)
    # beats (no cuts): ECU clerk → swing to the masked couple (front-left 2-shot) on "robbing" → push on the counter
    # (the clerk slides the cash over) on "liquor store" → swing in close on the couple + heart on "date"
    cam_k = CamKeys((0, (-4.55, 2.98, 1.4), (-2.7, 2.5, 1.08), 29), (29.5, (-4.0, 2.82, 1.33), (-2.7, 2.5, 1.12), 33),
                    (29.51, (-3.05, 0.6, 1.28), (-3.3, 2.75, 0.95), 23.5), (55.5, (-3.07, 0.72, 1.27), (-3.3, 2.75, 0.96), 25),   # tighter: less bare floor, a push
                    (55.51, (-3.85, 2.45, 1.3), (-4.95, 3.15, 0.9), 36), (81.5, (-3.9, 2.5, 1.29), (-4.95, 3.15, 0.9), 38),
                    (81.51, (-3.33, 0.5, 1.02), (-2.65, 2.5, 1.08), 36), (104, (-3.25, 0.65, 1.02), (-2.65, 2.5, 1.1), 38))   # longer lens: heads keep their shape

    def update(f):
        tr = (0.022 if 55.5 <= f < 74 else 0.014) * math.sin(f * (0.75 if 55.5 <= f < 74 else 0.6))   # trembles (1.6 rad/f smeared his face on alternate frames)
        slide = anim.io_cubic((f - 50) / 16)
        gulp = 0.09 * max(0.0, math.sin(math.pi * min(1.0, max(0.0, (f - 66) / 6))))
        base_c = dict(loc=(-4.95, 3.15, 0), yaw=1.0 + tr * 3, head=add3(act(f, 11, 0.6), (0.0, 0.08 + gulp, tr * 4)), body_roll=tr)
        clerk.pose(**base_c)
        cash_p = V((-3.85, 2.95, 0.77)).lerp(V((-3.4, 2.62, 0.77)), slide)
        hu = anim.out_back(min(1.0, max(0.0, (f - W["robbing"]) / 3)))
        up_r = clerk.resolve("rest", "R").lerp(clerk.resolve("up", "R"), hu)
        up_l = clerk.resolve("rest", "L").lerp(clerk.resolve("up", "L"), hu)
        if 55.5 <= f < 81.5:
            shk = 0.012 * math.sin(f * 1.2)            # (2.6 rad/frame flipped every frame: jitter)
            up_r = clerk.M["body"] @ V((0.27, -0.2, 0.36 + shk))       # palms up beside his face, shaking
            up_l = clerk.M["body"] @ V((-0.27, -0.2, 0.36 - shk))
        hands_c = {"R": up_r, "L": cash_p + V((0, 0, 0.05)) if 48 <= f < 55.5 else up_l}   # both hands up in his medium
        clerk.pose(**dict(base_c, hands=hands_c))
        if 55.5 <= f < 81.5:
            ce = "wide" if f < 62 else ("closed" if f < 66 else ("wide" if f < 74 else "open"))
            cm = "shock" if f < 66 else ("frown" if f < 72 else "shock")
            face(clerk, f, ce, "raised" if f < 66 else "sad", cm, 1, extra="sweat", blink=False)
        else:
            face(clerk, f, "open" if f < W["date"] else "sad", "raised" if f < W["date"] else "sad",
                 "shock" if f < W["date"] else "frown", 1, extra="sweat")
        aim = anim.out_back(min(1.0, (f + 4) / 5)) * (1 - anim.io_cubic(min(1.0, max(0.0, (f - W["date"]) / 6))))
        jab = max(0.0, math.sin((f - 30) * 2 * math.pi / 16)) ** 6 if 30 <= f < W["date"] else 0.0   # thrusts every 16 f
        turn_r = 0.0 if f < W["date"] else 0.6 * anim.out_back((f - W["date"]) / 5)
        look = 0.35 * math.tanh(3.5 * math.sin((f - 30) * 2 * math.pi / 38)) if 30 <= f < W["date"] else 0.0
        base_r = dict(loc=(-2.85, 2.7, 0), yaw=-0.95, lean=0.08 + 0.05 * aim + 0.08 * jab, weight=0.5,
                      head=add3(act(f, 2), (turn_r + look, -0.06 * jab, 0.0)))
        wig = gest(f, 41, 0.15, period=(10, 14), trans=4) + V((0.0, -0.12 * jab, 0.04 * jab))   # waggle + jabs
        reach = V((0.12, -0.42, 0.22))
        off = 55.5 <= f < 81.5            # the clerk's medium: the robbers' arms would only enter as stray lines
        for ob in (ray.limbs["armR"], ray.hands["R"], ray.limbs["armL"], ray.hands["L"], nova.limbs["armL"], nova.hands["L"],
                   nova.limbs["armR"], nova.hands["R"], *gun_parts):
            ob.hide_render = off
        pose2(ray, base_r, lambda g: {"R": g.resolve("rest", "R").lerp(g.M["body"] @ reach + wig, aim),
                                      "L": "hip"},
              {"R": (gun, Matrix.Identity(4))})
        face(ray, f, "half" if f < W["date"] else "happy", "cocky" if f < W["date"] else "raised",
             ("smirk", "grin", "smirk", "talk_E")[(int(f) // 17) % 4] if f < W["date"] else "grin", 2, extra="domino_mustache")
        turn_n = 0.0 if f < W["date"] else -0.32 * anim.out_back((f - W["date"] - 2) / 8)
        base_n = dict(loc=(-2.5, 2.3, 0), yaw=-0.75, weight=-0.6, head=add3(act(f, 3), (turn_n - look, 0.05, 0.0)))
        hold = anim.out_back((f - 8) / 6)
        shake = gest(f, 47, 0.12, period=(11, 15), trans=4)    # she shakes the open bag at him
        lift = anim.io_cubic(min(1.0, max(0.0, (f - W["date"] + 4) / 6))) * 0.16
        sweep = (max(0.0, math.sin(math.pi * ((f - 30) % 12) / 12)) ** 2) if 30 <= f < 54 else 0.0
        pose2(nova, base_n, lambda g: {"L": g.resolve("rest", "L").lerp(g.M["body"] @ V((-0.1, -0.36, 0.08 + lift)) + shake, hold),
                                       "R": (g.resolve("rest", "R").lerp(g.M["body"] @ V((0.12, -0.34, 0.1)) + shake, hold)).lerp(
                                           g.M["body"] @ V((0.38, -0.62, 0.12)), sweep)},   # she sweeps the counter into the bag
              {"L": (bag, Matrix.Identity(4))})
        face(nova, f, ("half", "half", "closed", "half")[(int(f) // 19) % 4] if f < W["date"] else "happy",
             "angry" if f < W["date"] else "raised", ("smirk", "grin")[(int(f) // 23) % 2] if f < W["date"] else "grin", 3,
             extra="domino_pink", blink=False)
        cash.matrix_world = Matrix.Translation(cash_p if f < 72 else V((-3.4, 2.62, 0.77 - 0.3 * anim.smooth((f - 72) / 4))))
        sc_ = anim.pop_scale(f, W["date"], 8)
        hp = V((-2.65, 2.5, 1.62 + 0.04 * math.sin(f * 0.3)))
        q = (V(cam.location) - hp).normalized()
        heart.matrix_world = Matrix.Translation(hp) @ (-q).to_track_quat("Y", "Z").to_matrix().to_4x4() @ Matrix.Scale(max(sc_, 1e-4), 4)
        anim.apply_cam(cam, cam_k, f, drift=0.002, orbit=0.0015)
    dress_shot(sc, keys_cams(cam_k, (0, 2, -1)), {"Counter": "counter", "Floor": "store", "Tile": "store"}, 1,
               [(-2.85, 2.7, 0.55), (-2.5, 2.3, 0.55), (-4.95, 3.15, 0.5)])
    return update


# ================================================================== 02 — the gym
def s02(sc, cam):
    import beach_gym
    beach_gym.build(sc)
    C = geo.collection("Cast")
    ray, nova = fig("ray"), fig("nova")
    db = kit.dumbbell("RayDB", C, "#e2424f", 1.15)
    kb = geo.empty("NovaKB", (0, 0, 0), C)
    kbm = mats.flat("KB_pink", "#ff6f91", rough=0.4)
    kbb = geo.sphere("NovaKBb", 0.12, loc=(0, 0, -0.16), mat=kbm, coll=C, scale=(1, 1, 0.9))
    geo.add_outline(kbb, 0.006, mats.outline_mat())
    kbh = geo.tube("NovaKBh", [(-0.07, 0, -0.08), (0, 0, 0.01), (0.07, 0, -0.08)], 0.016, kbm, C)
    for o in (kbb, kbh):
        o.parent = kb
    # flat things on the near floor, in the corners only (the lens path stays clear): a towel, a coiled jump rope, a bottle
    geo.box("GymNearTowel", (0.34, 0.24, 0.045), (0.72, -1.32, 0.065), mats.pbr("GymTowelSmall", "terry_cloth", tint="#5ec8c0", tint_amt=0.6, scale=0.3),
            bevel=0.015, rot=(0, 0, 0.5), coll=geo.collection("Set"))
    rope_m = mats.flat("JumpRope", "#ff6f91", rough=0.5)
    geo.tube("GymRope", [(-0.62 + 0.24 * math.cos(a_ + 0.4) + 0.03 * math.sin(3 * a_), -1.3 + 0.15 * math.sin(a_ + 0.4), 0.055)
                         for a_ in [i * 0.2 for i in range(29)]], 0.007, rope_m, geo.collection("Set"))
    for k, (hx, hy) in enumerate(((-0.4, -1.44), (-0.83, -1.17))):
        geo.cyl(f"GymRopeH{k}", 0.016, 0.12, (hx, hy, 0.06), mats.flat("RopeHandle", "#2a2a30", rough=0.4), rot=(math.pi / 2, 0, 0.8 * k),
                origin="center", segs=10, coll=geo.collection("Set"))
    geo.cyl("GymNearBottle", 0.035, 0.2, (-0.95, -1.45, 0.045), mats.flat("GymNearBottle", "#7fd3ff", rough=0.25), segs=14,
            coll=geo.collection("Set"))
    joggers = [Walker("extra1", "j1", [(-12, 12.5, 0.0), (9, 12.5, 0.0)], 1.6, 2.0, 51), Walker("extra3", "j2", [(8, 14.5, 0.0), (-11, 14.5, 0.0)], 1.2, 4.0, 52)]
    cam_k = CamKeys((100, (-0.2, -2.6, 1.5), (-0.05, -0.55, 0.95), 28), (W["partner"] - 6, (-0.25, -2.45, 1.48), (-0.05, -0.55, 0.95), 28),
                    (W["partner"] + 16, (0.6, -2.25, 1.4), (-0.1, -0.6, 0.98), 28), (159, (0.55, -2.1, 1.4), (-0.1, -0.6, 1.0), 29))

    def update(f):
        cheer = anim.out_back(min(1.0, max(0.0, (f - W["gym"]) / 5)))       # on "gym": she lifts the bell overhead, he flexes
        rep = (0.5 - 0.5 * math.cos(2 * math.pi * (f - 100) / 22)) * (1 - cheer) + 0.75 * cheer      # holds the flex below the chin
        hand = ("body", (-0.17 - 0.06 * cheer, -0.22 - 0.05 * rep, -0.12 + 0.36 * rep))
        ray.pose(loc=(-0.6, -0.9, 0.04), yaw=0.45, weight=0.7, hands={"L": hand, "R": "hip"},
                 head=add3(act(f, 4, 0.5), (-0.3, 0.06 - 0.05 * rep, 0.0)), hand_props={"L": (db, Matrix.Identity(4))},
                 squash=0.03 * rep)
        if cheer > 0.3:
            face(ray, f, "happy", "cocky", "grin", 2)
        else:
            face(ray, f, "squint", "angry", "grit" if rep > 0.35 else "smirk", 2)
        # Nova does kettlebell squats (two hands on the handle), then cheers on "gym"
        sq = (0.5 - 0.5 * math.cos(2 * math.pi * (f - 104) / 26)) * (1 - cheer)
        hop = 0.09 * max(0.0, math.sin(math.pi * min(1.0, max(0.0, (f - W["gym"]) / 7))))     # a proud little hop on "gym"
        base = dict(loc=(0.45, -0.45, 0.04 + hop), yaw=-0.55, crouch=0.14 * sq, lean=0.18 * sq,
                    head=add3(act(f, 5, 0.7), (0.3, -0.05, 0.05)))
        nova.pose(**base)
        grip = nova.M["body"] @ V((0.0, -0.25, -0.12 + 0.05 * sq))
        nova.pose(**dict(base, hands={"L": grip + V((-0.04, 0, 0)), "R": grip + V((0.04, 0, 0))},
                         hand_props={"L": (kb, Matrix.Identity(4))}))
        if cheer > 0.3:
            face(nova, f, "happy", "raised", "grin", 3)
        else:
            face(nova, f, "squint" if sq > 0.5 else "half", "raised", "grit" if sq > 0.6 else "smirk", 3)
        for j in joggers:
            j.update(f)
        anim.apply_cam(cam, cam_k, f)
    dress_shot(sc, keys_cams(cam_k), {"MatA": "beach", "Beach": "beach"}, 2, [(-0.6, -0.9, 0.7), (0.45, -0.45, 0.7)], n=16,
               clear=[k[1] for k in cam_k.keys] + [V((0.3, -1.9, 0)), V((0.9, -1.8, 0))])
    return update


# ================================================================== 03 — the bar
TENDER_GLANCE = 0.4


def s03(sc, cam):
    import beach_extra
    import beach_gym
    C0 = beach_gym.build(sc, with_extras=False)
    beach_extra.beach_bar(C0, 40.0)
    C = geo.collection("Cast")
    ray, nova = fig("ray"), fig("nova")
    ga, gb = props.cocktail("GlassR", "#ff8a3d", C), props.cocktail("GlassN", "#ff5c8a", C)
    import fx
    fx.water_burst("SplashR", (39.96, 0.12, 1.3), 164, n=10, speed=0.7, up=1.3, spread=1.0, size=0.012, tint="#ffd2a0", life=16,
                   seed=5, floor=1.08, transmission=0.95)        # juice: clear liquid drops that land on the bar top
    fx.water_burst("SplashN", (40.04, 0.12, 1.3), 164.5, n=10, speed=0.7, up=1.2, spread=1.0, size=0.012, tint="#ffc4d4", life=16,
                   seed=6, floor=1.08, transmission=0.95)
    tender = fig("extra3", "tender")
    rag = geo.box("Rag", (0.12, 0.1, 0.02), (0, 0, 0), mats.flat("Rag", "#fbf8f2"), coll=C)
    cam_k = CamKeys((150, (40.25, -2.75, 1.3), (40.0, 0.8, 1.12), 40), (184, (40.2, -2.45, 1.28), (40.0, 0.8, 1.14), 43))   # from outside the canopy: its edge, sky, bottles

    def update(f):
        t = anim.out_back((f - 158) / 6)
        clink = V((40.0, 0.12, 1.2))         # chest height: the toasting arms stay below the faces
        for g, x, yaw, hd, side, seed in ((ray, 39.45, math.pi / 2 - 0.55, 0.15, "R", 6), (nova, 40.55, -math.pi / 2 + 0.55, -0.15, "R", 7)):
            base = dict(loc=(x, 0.25, 0.0), yaw=yaw, sit=0.8, feet_z=0.32, head=add3(act(f, seed, 0.5), (hd, 0.05, 0.0)))
            g.pose(**base)
            start = g.resolve("hold", side)
            hit = max(0.0, 1.0 - abs(f - 165) / 3.0)
            tgt = start.lerp(clink + V(((x - 40) * (0.07 + 0.09 * hit), 0, 0.03 * hit)), t)
            sp = anim.out_back(min(1.0, max(0.0, (f - 171) / 5))) if g is ray else 0.0   # only he sips (her arm crossed her face)
            mouth = g.M["head"] @ V(((0.2 if side == "R" else -0.2) * char.R, -char.R * 1.05, -char.R * 0.45))
            tgt = tgt.lerp(mouth, sp)
            g.pose(**dict(base, hands={side: tgt, ("L" if side == "R" else "R"): "rest"},
                          hand_props={side: (ga if g is ray else gb, Matrix.Identity(4))}))
        face(ray, f, "happy", "raised", laugh_mouth(f) if f > 166 else "grin", 2)
        face(nova, f, "happy", "raised", "grin", 3)
        gl = anim.io_cubic(min(1.0, max(0.0, (f - 160) / 5))) * (1 - anim.io_cubic(min(1.0, max(0.0, (f - 176) / 6))))
        tender.pose(loc=(40.42, 1.25, 0.34), yaw=-0.15,   # on the raised duckboard behind the bar head=add3(act(f, 53, 0.6), (TENDER_GLANCE * gl, -0.05 * gl, 0.0)),
                    hands={"R": V((39.9 + 0.035 * math.cos(f * 0.55), 0.85 + 0.025 * math.sin(f * 0.55), 1.15)), "L": "hip"},
                    hand_props={"R": (rag, Matrix.Identity(4))})
        face(tender, f, "half", "neutral", "smile", 9)
        anim.apply_cam(cam, cam_k, f)
    return update


# ================================================================== 04 — the meditation retreat
def s04(sc, cam):
    import beach_extra
    import beach_gym
    C0 = beach_gym.build(sc, with_extras=False)
    beach_extra.retreat(C0, -40.0)
    ray, nova = fig("ray"), fig("nova")
    import fx
    geo.cyl("IncenseHolder", 0.06, 0.03, (-40.0, 1.0, 0.25), mats.flat("IncWood", "#7a5332", rough=0.6), segs=16)
    geo.cyl("IncenseStick", 0.004, 0.28, (-40.0, 1.0, 0.27), mats.flat("IncStick", "#6b3a2a"), rot=(0.25, 0, 0), segs=6)
    geo.sphere("IncenseTip", 0.006, loc=(-40.0, 0.93, 0.54), mat=mats.unlit("IncTip", "#ff7a3a", 4.0))
    fx.smoke("Incense", (-40.0, 0.93, 0.55), rate=2, life=80, rise=0.009, grow=0.0012, size=0.008, color="#f3eef8",
             alpha=0.08, wind=(0.003, 0.001, 0.0))
    walkers = [Walker("extra1", "b1", [(-45, 9.0, 0.0), (-35, 9.0, 0.0)], 1.0, 1.0, 61), Walker("extra2", "b2", [(-34, 11.0, 0.0), (-46, 11.0, 0.0)], 0.8, 3.0, 62)]
    cam_k = CamKeys((175, (-40.0, -1.55, 1.12), (-40.0, 1.6, 0.7), 28), (198, (-40.0, -1.35, 1.06), (-40.0, 1.6, 0.7), 29),
                    (214, (-40.0, -0.95, 0.98), (-40.0, 1.6, 0.7), 30), (228, (-40.0, -0.85, 0.96), (-40.0, 1.6, 0.71), 31))

    idle_extra("extra3", "medA", (-41.5, 3.7, 0.25), 0.0, seed=46, sit=0.1, legs="cross", eyes="closed",
               hands={"L": ("body", (-0.2, -0.12, -0.12)), "R": ("body", (0.2, -0.12, -0.12))})
    idle_extra("extra2", "medB", (-38.5, 3.8, 0.25), 0.0, seed=47, sit=0.1, legs="cross", eyes="closed",
               hands={"L": ("body", (-0.2, -0.12, -0.12)), "R": ("body", (0.2, -0.12, -0.12))})
    # the near deck (bare wood over the lower 40 %): a woven rug with a border, tea lights, a singing bowl
    # the near deck (bare wood over the lower 40 %): a striped kilim rug, tea lights, a singing bowl
    stripes = ("#c4583c", "#f3e2c4", "#2f7f7a", "#f3e2c4", "#e8a33a", "#f3e2c4", "#c4583c")
    for k, col in enumerate(stripes):
        w_ = 0.22 if k % 2 == 0 else 0.07
        y_ = 0.62 - 0.75 * 0.5 + sum((0.22 if q % 2 == 0 else 0.07) for q in range(k)) + w_ / 2
        geo.box(f"RugStripe{k}", (1.7, w_, 0.01), (-40.0, y_, 0.257), mats.pbr(f"RugS{col}", "rough_linen", tint=col, tint_amt=0.8, scale=0.2),
                coll=geo.collection("Set"))
    for sx in (-1, 1):
        for k in range(9):
            geo.box(f"RugFringe{sx}{k}", (0.07, 0.012, 0.004), (-40.0 + sx * 0.885, 0.3 + k * 0.08, 0.257),
                    mats.flat("RugFringe", "#f3e2c4"), coll=geo.collection("Set"))
    for k, (cx, cy) in enumerate(((-41.25, 0.7), (-41.08, 0.58), (-38.8, 0.72), (-38.64, 0.6), (-38.92, 0.5))):
        props.candle(f"NearCand{k}", (cx, cy, 0.25), coll=geo.collection("Set"))
    geo.cyl("SingingBowl", 0.08, 0.05, (-39.45, 0.95, 0.262), mats.flat("BowlBrass", "#d2a44a", rough=0.3, metal=1.0), r2=0.095, segs=24,
            coll=geo.collection("Set"))
    props.yoga_mat("MatA", (-41.5, 3.7, 0.25), "#c8f07a")
    props.yoga_mat("MatB", (-38.5, 3.8, 0.25), "#ffd05a")
    def update(f):
        br = 0.02 * math.sin(f * 0.22)
        peek = f >= W["retreat"] - 4
        for g, x, seed in ((ray, -40.8, 8), (nova, -39.2, 9)):
            hy = 0.0
            caught = anim.out_back(min(1.0, max(0.0, (f - W["retreat"] - 8) / 4)))
            snap = anim.out_back(min(1.0, max(0.0, (f - W["retreat"] - 13) / 3)))
            if g is ray and peek:
                hy = -0.45 * anim.out_back((f - W["retreat"] + 4) / 4) * (1 - snap)
            if g is nova:
                hy = 0.42 * caught
            om = 0.02 * math.sin(f * 0.18 + seed)
            g.pose(loc=(x, 1.6, 0.25), yaw=0.0, sit=0.16, legs="cross", squash=br,
                   hands={"L": ("local", (0.24, -0.12, 0.25 + om)), "R": ("local", (-0.24, -0.12, 0.25 - om))},
                   head=add3(act(f, seed, 0.45), (hy, 0.06, 0.0)))
        if f >= W["retreat"] + 13:
            face(ray, f, "closed", "sad", "grit", 2, blink=False)          # caught: eyes shut tight, guilty
        elif peek:
            face(ray, f, "half_R", "cocky", "smirk", 2, blink=False)
        else:
            face(ray, f, "closed", "neutral", "neutral" if (int(f) // 20) % 2 else "talk_O", 2, blink=False)
        if f >= W["retreat"] + 8:
            face(nova, f, "half_L", "angry", "frown", 3, blink=False)       # one eye open: she caught him
        else:
            face(nova, f, "closed", "neutral", "smile", 3, blink=False)
        for w in walkers:
            w.update(f)
        anim.apply_cam(cam, cam_k, f)
    dress_shot(sc, keys_cams(cam_k), {"Deck": "beach", "Beach": "beach"}, 4, [(-40.8, 1.6, 0.7), (-39.2, 1.6, 0.7)], n=14)
    return update


# ================================================================== 05 — walking to the corner store, together
def s05(sc, cam):
    import liquor_day
    liquor_day.build(sc, with_cast=False)
    ray, nova = fig("ray"), fig("nova")
    walkers = [Walker("extra1", "w1", [(-6.5, -0.7, 0.15), (-2.8, -0.7, 0.15)], 0.9, 1.0, 21),
               Walker("extra3", "w2", [(1.5, -0.8, 0.15), (4.6, -0.8, 0.15)], 0.8, 2.0, 22),
               Walker("extra1", "w4", [(2.6, -0.45, 0.15), (6.8, -0.45, 0.15)], 0.85, 3.0, 24),
               Walker("extra1", "skater", [(7.0, -1.0, 0.15), (-7.0, -1.0, 0.15)], 2.6, 0.0, 26)]
    traffic = Traffic(geo.collection("Set"), [(-30, -6.0, 0.0, "#f3dc7a", "wagon", 9.0), (20, -10.4, math.pi, "#c8b6f0", "sedan", -8.0),
                                              (-60, -6.0, 0.0, "#ff9b6a", "sedan", 9.0)], z=0.0, x0=-70, x1=70)
    path = [(-4.6, -2.3, 0.15), (-2.2, -2.2, 0.15), (0.4, -1.2, 0.15)]
    L = anim.path_length(path)
    stride = 0.38
    speed = stride * 2 / (16 / 30)          # one step every 8 frames (test), with a stride that reads from the side

    state5 = {}
    def update(f):
        s_ = min(L, max(0.0, (f - 222) / 30 * speed))
        p, yaw = anim.path_point(path, s_)
        pa_, _ = anim.path_point(path, max(0.0, s_ - 0.9))      # heading along a chord: the turn at the path's corner
        pb_, _ = anim.path_point(path, min(L, s_ + 0.9))        # eased (the camera jumped ~19 deg at f272)
        dch = (pb_ - pa_).normalized()
        yaw = math.atan2(dch.x, -dch.y)
        for k in range(2):
            for g, sg in ((ray, 1), (nova, -1)):
                side = V((math.cos(yaw), math.sin(yaw), 0)) * (0.47 * sg)
                hands = {sd[g]: m} if k == 1 else {}
                g.pose(loc=p + side, yaw=yaw, walk=anim.walk_phase(s_, stride) + (0.5 if g is nova else 0.0), stride=stride,
                       swagger=1.0, bob=0.08, lift=0.14, hands=hands,   # less sway: the joined arms stop stretching
                       head=add3(act(f, 12 if g is ray else 13, 0.5), (0.35 * sg * anim.smooth((f - 250) / 8), 0, 0)))
            if k == 0:
                m, sr, sn = hold_hands_point(ray, nova, 0.36)
                state5["m"] = m
                sd = {ray: sr, nova: sn}
        face(ray, f, "half", "cocky", "smirk", 2)
        face(nova, f, "open", "raised", "smile", 3)
        for w in walkers:
            w.update(f)
        traffic.update(f)
        # medium tracking shot ahead of them (subject size like the reference), then a short crane to the sign on "corner"
        fwd = V((math.sin(yaw), -math.cos(yaw), 0))
        right = V((math.cos(yaw), math.sin(yaw), 0))
        base_pos = p + fwd * 2.15 - right * 0.55 + V((0, 0, 0.92))   # near-frontal: both faces clear (at 3/4 her head hid his)
        base_tgt = p + V((0, 0, 0.82)) - right * 0.14 + fwd * 0.3
        lo = 0.0                     # (the low swing read as a whip: one tracking framing, then the crane to the sign)
        low_pos = p + fwd * 1.9 + right * 0.45 + V((0, 0, 0.32))
        low_tgt = p + V((0, 0, 0.8))
        base_pos = base_pos.lerp(low_pos, lo)
        base_tgt = base_tgt.lerp(low_tgt, lo)
        u = anim.io_cubic((f - (W["corner"] - 4)) / 24)
        pos = base_pos + V((0, 0, 0.3 * u)) - fwd * (0.5 * u)
        tgt = base_tgt + V((0.08 * u, 0.15 * u, 0.3 * u))
        if False:                               # (cut-in dropped after 3 tries: it read as a jump cut with frozen legs)
            hm_ = state5["m"]
            uu = (f - 258.5) / 12
            pos = hm_ + fwd * (1.3 - 0.12 * uu) - right * 0.1
            pos = V((pos.x, pos.y, 0.5))        # low and in front (their backs read as faces in sunglasses): a heroic stride
            tgt = hm_ + V((0, 0, 0.6))
            u = 0.0
            cam.location = pos
            core.look_at(cam, tgt, 0.0)
            cam.data.lens = 22
        else:
            cam.location = pos
            core.look_at(cam, tgt, 0.0)
            cam.data.lens = 30 - 4 * u
    campath = []
    for s_ in [L * i / 12 for i in range(13)]:
        p, yaw = anim.path_point(path, s_)
        fwd = V((math.sin(yaw), -math.cos(yaw), 0))
        right = V((math.cos(yaw), math.sin(yaw), 0))
        campath += [p + fwd * 1.7 - right * 2.0, p + fwd * 1.9 + right * 0.45, p + fwd * 0.9 - right * 1.0]
    dress_shot(sc, [((-2.0, -4.9, 1.0), (-3.6, -2.2, 0.95), 30), ((-0.3, -4.6, 1.0), (-1.2, -1.8, 1.0), 30)],
               {"Walk": "sidewalk", "Road": "road"}, 5, [(x, y, 0.7) for x, y in ((-4.6, -2.3), (-2.2, -2.2), (0.4, -1.2), (-3.4, -2.25), (-1.0, -1.7))],
               clear=campath)
    return update


# ================================================================== 06 — quality time (stuffing the bag)
def s06(sc, cam):
    import liquor_interior
    liquor_interior.build(sc)
    C = geo.collection("Cast")
    clerk, ray, nova = fig("clerk"), fig("ray"), fig("nova")
    import fx
    fx.sweat(clerk, "ClerkSweat6", 300, 380, n=2, seed=61, r=0.013)
    bag = _bag(C)
    bills = [props.bill(f"Bill{i}", C) for i in range(6)]
    import physics
    for nm in ("CounterTop", "Floor", "Counter"):
        if nm in bpy.data.objects:
            physics.passive(bpy.data.objects[nm])
    for i, (bx, by, bz, rel) in enumerate(((-3.85, 2.95, 1.15, 318), (-3.95, 3.15, 1.2, 324), (-3.8, 2.75, 1.12, 331),
                                           (-4.0, 3.3, 1.18, 337), (-3.75, 3.45, 1.1, 342))):
        fb = props.bill(f"FallBill{i}", C)
        fb.location = (bx, by, bz)
        fb.rotation_euler = (0.3 * i, 0.2, 0.7 * i)
        physics.dynamic(fb, release=rel, push=(0.01 * (i % 2), -0.01, 0.0), spin=(0.4, 0.2, 0.3), mass=0.01, shape="BOX",
                        bounce=0.05, damping=0.85, ang_damping=0.6, friction=0.8)
    hearts = [anim.heart_mesh(f"Heart{i}", 0.13, C) for i in range(3)]
    # a) insert: cash into the bag  b) security-camera POV from the corner behind the counter (high, wide lens)
    A = CamKeys((311, (-5.2, 0.6, 2.95), (-3.7, 2.95, 0.9), 26), (343.5, (-5.1, 0.7, 2.85), (-3.7, 2.95, 0.93), 28))
    B = CamKeys((343.51, (-5.1, 0.7, 2.85), (-3.7, 2.95, 0.93), 28), (356, (-4.2, 2.05, 1.4), (-2.85, 2.95, 1.0), 31, 0.0, "io"),
                (376, (-4.15, 2.1, 1.38), (-2.85, 2.95, 1.02), 33))

    def update(f):
        tr = 0.012 * math.sin(f * 1.1)
        clerk.pose(loc=(-4.95, 3.15, 0), yaw=1.0, hands={"L": "up", "R": "up"}, head=add3(act(f, 14, 0.6), (0, 0.05, tr * 4)),
                   body_roll=tr)
        face(clerk, f, "open", "sad", "frown", 1, extra="sweat")
        rb6 = dict(loc=(-2.85, 2.55, 0), yaw=-1.15, lean=0.12, weight=0.4, head=add3(act(f, 15), (0.3, 0.1, 0)))
        ray.pose(**rb6)
        bag_hand = ray.M["body"] @ V((-0.34, -0.16, 0.06 + 0.02 * math.sin(f * 0.4)))
        ray.pose(**dict(rb6, hands={"L": bag_hand, "R": "hip"}, hand_props={"L": (bag, Matrix.Identity(4))}))
        face(ray, f, "happy", "raised", laugh_mouth(f, 4), 2, extra="domino_mustache")
        ph = ((f - 311) % 14) / 14
        grab, drop = V((-3.62, 3.25, 0.8)), bag_hand + V((0.0, 0.0, 0.1))
        pp = grab.lerp(drop, anim.io_cubic(ph * 2)) if ph < 0.5 else drop.lerp(grab, anim.io_cubic((ph - 0.5) * 2))
        close = f >= 343.5                  # close-up: she fans a wad of bills at her chest (held, in front of her body)
        pose2(nova, dict(loc=(-2.85, 3.35, 0), yaw=-1.75, lean=0.12, weight=-0.5, head=add3(act(f, 16), (-0.2, 0.1, 0))),
              lambda g: {"L": "rest", "R": g.M["body"] @ V((0.06, -0.3, 0.1 + 0.03 * math.sin(f * 0.6))) if close else pp})
        if close:
            pp = nova.hand_world["R"]
        face(nova, f, "happy", "raised", laugh_mouth(f + 2, 4), 3, extra="domino_pink")
        for i, b in enumerate(bills):
            k = ((f - 311 + i * 2.3) % 14) / 14
            if f >= 343.5:                  # every bill in her hand, fanned
                b.matrix_world = Matrix.Translation(pp + V((0, 0, 0.03))) @ Matrix.Rotation(-0.5 + 0.2 * i, 4, "Y") @ Matrix.Rotation(1.57, 4, "X")
                continue
            q = grab.lerp(drop, anim.io_cubic(min(1, k * 2))) if i == 0 else V((-3.62 + 0.05 * i, 3.2 + 0.03 * i, 0.765 + 0.004 * i))
            b.matrix_world = Matrix.Translation(q) @ Matrix.Rotation(0.3 * i, 4, "Z")
        for i, h in enumerate(hearts):
            age = (f - (316 + i * 12)) % 36
            s_ = anim.pop_scale(age, 0, 6) * (1 - anim.smooth((age - 26) / 10))
            h.matrix_world = Matrix.Translation((-2.95 + 0.1 * i, 2.95 + 0.25 * i, 1.65 + age * 0.018)) @ Matrix.Scale(max(s_, 1e-4), 4)
        anim.apply_cam(cam, A if f < 343.5 else B, f, drift=0.002)
    dress_shot(sc, keys_cams(A, (0,)), {"Counter": "counter", "Floor": "store", "Tile": "store"}, 6,
               [(-2.85, 2.55, 0.5), (-2.85, 3.35, 0.5), (-4.95, 3.15, 0.5)], n=20)
    return update


# ================================================================== 07 — holding hands (running out; insert on the hands)
def s07(sc, cam):
    import liquor_day
    liquor_day.build(sc, with_cast=False)
    ray, nova = fig("ray"), fig("nova")
    walkers = [Walker("extra2", "w1", [(-12, -1.0, 0.15), (10, -1.0, 0.15)], 1.0, 7.0, 31)]
    path = [(0.4, -0.6, 0.15), (-0.6, -3.2, 0.15)]
    stride = 0.42
    state = {}

    def update(f):
        s_ = min(anim.path_length(path), max(0.0, (f - 372) / 30 * (stride * 2 / (12 / 30))))
        p, yaw = anim.path_point(path, s_)
        for k in range(2):
            for g, sg in ((ray, 1), (nova, -1)):
                side = V((math.cos(yaw), math.sin(yaw), 0)) * (0.38 * sg)
                hands = {state["sd"][g]: state["m"]} if k == 1 else {}
                glance = anim.out_back(min(1.0, max(0.0, (f - (W["hands"] - 2)) / 5))) * (1 - anim.io_cubic(min(1.0, max(0.0, (f - 398) / 6))))
                hop = 0.06 * max(0.0, math.sin(math.pi * min(1.0, max(0.0, (f - W["hands"]) / 8))))
                g.pose(loc=p + side + V((0, 0, hop)), yaw=yaw, walk=anim.walk_phase(s_, stride) + (0.5 if g is nova else 0), stride=stride,
                       lift=0.1, bob=0.06, swagger=0.8, hands=hands, lean=0.12,
                       head=add3(act(f, 17 if g is ray else 18, 0.5), (0.55 * glance * sg, 0.0, -0.12 * glance * sg)))
            if k == 0:
                m, sr, sn = hold_hands_point(ray, nova, 0.34, fwd=0.14)
                state["m"] = m + V((0, 0, 0.05 * math.sin(f * 0.5)))
                state["sd"] = {ray: sr, nova: sn}
        face(ray, f, "happy", "raised", laugh_mouth(f, 4), 2)
        face(nova, f, "happy", "raised", "grin", 3)
        for w in walkers:
            w.update(f)
        hm = state["m"]
        fwd = V((math.sin(yaw), -math.cos(yaw), 0))
        if False:                        # (insert removed: the 2-shot shows the joined hands)
            cam.location = hm + fwd * 0.55 + V((0.12, 0, 0.02))
            core.look_at(cam, hm, 0.0)
            cam.data.lens = 55
        else:                            # waist-high 2-shot in front of them, pushing in, both faces in frame
            u = anim.io_cubic((f - 372) / 35)
            cam.location = p + fwd * (2.6 - 0.9 * u) + V((0.0, 0.0, 0.85))
            core.look_at(cam, p + V((0, 0, 0.66)), 0.0)          # pair higher in frame: the joined hands clear the caption
            cam.data.lens = 26 + 4 * u
    dress_shot(sc, [((-1.3, -5.6, 0.85), (-0.2, -1.5, 0.92), 26)], {"Walk": "sidewalk", "Road": "road"}, 7,
               [(0.4, -0.6, 0.8), (-0.1, -1.9, 0.8), (-0.6, -3.2, 0.8)])
    return update


# ================================================================== 08a — texting (beach towel, POV)
def s08a(sc, cam):
    import beach_gym
    C0 = beach_gym.build(sc, with_extras=False)
    kit.towel("NovaTowel", (12.0, 8.0, 0.02), color="#ffd05a", stripe="#ff6f91", yaw=0.0, coll=C0)
    kit.umbrella("NovaUmb", (13.0, 9.0, 0.0), color="#ff7a8a", coll=C0)
    # what she sees around the phone: flip-flops, sunscreen, sunglasses, a magazine, shells, a cooler
    for i, (dx, dy, col) in enumerate(((-0.35, -0.45, "#ff6f91"), (-0.2, -0.5, "#ff6f91"))):
        geo.box(f"Flop{i}", (0.1, 0.25, 0.02), (12.0 + dx, 8.0 + dy, 0.04), mats.flat("FlopPink", col), rot=(0, 0, 0.3), coll=C0)
    geo.cyl("Sunscreen", 0.035, 0.18, (12.35, 7.75, 0.03), mats.flat("Sunscreen", "#ffd05a", rough=0.4), rot=(0, math.pi / 2, 0.4),
            segs=12, coll=C0, origin="center")
    geo.box("Magazine", (0.22, 0.3, 0.01), (11.7, 7.7, 0.035), mats.flat("Mag", "#7fd3ff", rough=0.7), rot=(0, 0, -0.3), coll=C0)
    geo.box("CoolerT", (0.45, 0.3, 0.3), (12.65, 8.2, 0.17), mats.flat("CoolerBlue", "#2f7fd0", rough=0.4), bevel=0.03, coll=C0)
    for i in range(5):
        geo.sphere(f"Shell{i}", 0.025, loc=(11.6 + 0.12 * i, 7.45 + 0.05 * (i % 2), 0.03), mat=mats.flat("Shell", "#fbe6d6"),
                   scale=(1, 0.7, 0.4), coll=C0)
    for i, (ux, uy, col) in enumerate(((9.6, 5.2, "#5ec8c0"), (14.2, 4.6, "#ffd05a"), (11.8, 3.4, "#ff6f91"))):
        kit.umbrella(f"BgUmb{i}", (ux, uy, 0.0), color=col, coll=C0)
        kit.towel(f"BgTowel{i}", (ux + 0.5, uy - 0.6, 0.02), color=("#7fd3ff", "#ff9b6a", "#c8f07a")[i], stripe="#fff6ea", yaw=0.4 * i, coll=C0)
    # in the POV's view past the phone (the earlier props sat under the phone): flip-flops, a cooler, a radio, a ball, a book
    kit.flipflop("PovFlop0", (11.25, 7.15, 0.02), 0.5, "#5ec8c0", C0)
    kit.flipflop("PovFlop1", (11.4, 7.05, 0.02), 0.8, "#5ec8c0", C0)
    geo.box("PovCooler", (0.42, 0.3, 0.3), (12.95, 7.0, 0.16), mats.flat("CoolerRed", "#e94f5c", rough=0.4), bevel=0.03, rot=(0, 0, 0.25), coll=C0)
    geo.box("PovCoolerLid", (0.44, 0.32, 0.05), (12.95, 7.0, 0.33), mats.flat("CoolerLid", "#fff6ea", rough=0.4), bevel=0.02, rot=(0, 0, 0.25), coll=C0)
    geo.box("PovRadio", (0.32, 0.12, 0.18), (11.05, 6.55, 0.1), mats.flat("RadioBody", "#2a2a30", rough=0.4), bevel=0.02, rot=(0, 0, -0.3), coll=C0)
    for k, sx in enumerate((-0.08, 0.08)):
        geo.cyl(f"PovSpk{k}", 0.05, 0.01, (11.05 + sx, 6.485, 0.1), mats.flat("Spk", "#c9ced6", metal=0.8), rot=(math.pi / 2, 0, -0.3),
                segs=16, origin="center", coll=C0)
    ball = geo.sphere("PovBall", 0.14, loc=(12.55, 6.2, 0.14), mat=mats.flat("BallW", "#fff6ea", rough=0.4), coll=C0)
    geo.add_outline(ball, 0.004, mats.outline_mat())
    for k, col in enumerate(("#ff6f91", "#5ec8c0", "#ffd05a")):
        geo.sphere(f"PovBallP{k}", 0.141, loc=(12.55, 6.2, 0.14), mat=mats.flat(f"BallP{k}", col, rough=0.4), coll=C0,
                   scale=(0.35, 1.0, 1.0)).rotation_euler = (0, 0, k * 1.05)
    geo.box("PovBook", (0.2, 0.28, 0.03), (11.7, 6.9, 0.03), mats.flat("BookC", "#ff9b6a", rough=0.7), rot=(0, 0, 0.4), coll=C0)
    geo.cyl("PovSunscreen", 0.03, 0.16, (12.45, 7.35, 0.03), mats.flat("Sunscreen", "#ffd05a", rough=0.4), rot=(0, math.pi / 2, -0.6),
            segs=12, coll=C0, origin="center")
    beach_walkers = [Walker("extra1", "bj1", [(9.4, 2.0, 0.0), (9.4, 6.0, 0.0)], 1.1, 1.0, 81),
                     Walker("extra2", "bj2", [(14.8, 6.0, 0.0), (14.8, 2.4, 0.0)], 0.9, 2.0, 82),
                     Walker("extra3", "bj3", [(8.6, 4.5, 0.0), (9.8, 4.5, 0.0)], 0.6, 0.5, 83)]
    C = geo.collection("Cast")
    nova = fig("nova")
    ph, scr = props.phone("NovaPhone", "phone_text", C, scale=1.7)
    hide_head(nova)
    nova.body.hide_render = True
    legs_hide(nova)

    def update(f):
        base = dict(loc=(12.0, 8.35, 0.02), yaw=0.15, sit=0.1, legs="cross", head=(0.0, 0.22, 0.0))
        nova.pose(**base)
        for w in beach_walkers:
            w.update(f)
        eye = nova.M["head"] @ V((0.0, -0.05, 0.05))
        hand = nova.M["body"] @ V((0.0, -0.26, 0.3))
        tap = 0.012 * max(0.0, math.sin(f * 1.9))
        cam.location = eye + V((0.0, 0.0, 0.03 * math.sin(f * 0.15)))
        core.look_at(cam, hand + V((0, 0, 0.04)), 0.0)
        cam.data.lens = 24
        bpy.context.view_layer.update()
        hp = pov_hands(nova, hand, cam)
        nova.pose(**dict(base, hands={"L": hp["L"], "R": hp["R"] + V((0, 0, tap))}))
        phone_to_cam(ph, hand, cam.location)
    return update


# ================================================================== 08b — calling (driving on the causeway)
def s08b(sc, cam):
    import causeway
    causeway.build(sc)
    C = geo.collection("Cast")
    D = causeway.DECK + 0.02
    traffic = Traffic(geo.collection("Set"), [(-20, 1.9, math.pi, "#c8b6f0", "sedan", -13.0), (30, 5.6, math.pi, "#ff9b6a", "sedan", -12.0),
                                              (-35, -5.6, 0.0, "#79d1c3", "wagon", 9.0), (60, 1.9, math.pi, "#f3dc7a", "sedan", -14.0)],
                      z=D, x0=-120, x1=160)
    mover = geo.empty("WorldMover", (0, 0, 0), C)
    setc = bpy.data.collections.get("Set")
    for ob in list(setc.all_objects if setc else []):
        if ob.parent is None and ob is not mover:
            ob.parent = mover
    # median lamp posts every 9 m close to the car: they whip past behind Ray so the car reads as driving
    before = set(bpy.data.objects)
    for k in range(16):
        kit.lamp_post(f"MedLamp{k}", (-30 + 9 * k, 0.15, D), coll=setc, yaw=-math.pi / 2, h=5.5, arm=1.0)
        geo.box(f"MedBarrier{k}", (9.0, 0.3, 0.45), (-30 + 9 * k + 4.5, 0.15, D + 0.22), mats.painted("MedConc", "#d9d2c6", var=0.06),
                coll=setc)
    for ob in set(bpy.data.objects) - before:
        if ob.parent is None:
            ob.parent = mover
    car = kit.car("OurCar", (0, -1.9, D), 0.0, "#f59ab4", "convertible", C, plate="KEY 210")
    ray = fig("ray")
    ph, scr = props.phone("RayPhone", "phone_videocall", C, scale=1.7)
    seat_in_car(ray)
    v = 13.0

    def update(f):
        mover.location = (-(f - 429) / 30 * v, 0.0, 0.0)
        x = 0.0
        # a slow road bob (the 1.7 / 2.9 rad-per-frame bounce read as frame-rate jitter) + one soft bump
        bz = 0.007 * math.sin(f * 0.45) + 0.004 * math.sin(f * 0.8 + 1.0) + 0.01 * max(0.0, math.sin((f - 440) * 0.21)) ** 12
        bzc = 0.007 * math.sin((f - 2) * 0.45) + 0.004 * math.sin((f - 2) * 0.8 + 1.0)
        car.location = (x, -1.9, D + bz)
        steer = 0.015 * math.sin(f * 0.12)
        nod = 0.1 * max(0.0, math.sin(f * 0.55)) ** 3
        lg = anim.out_back(min(1.0, max(0.0, (f - 443) / 4))) * (1 - anim.io_cubic(min(1.0, max(0.0, (f - 452) / 5))))
        road = anim.out_back(min(1.0, max(0.0, (f - 461) / 4))) * (1 - anim.io_cubic(min(1.0, max(0.0, (f - 468) / 4))))
        nod = nod * (1 - lg) - 0.22 * lg
        base = dict(loc=(x - 0.25, -1.9 + 0.42, D + bz), yaw=math.pi / 2, sit=1.1, feet_z=0.98 + bz, body_roll=0.03 * math.sin(f * 0.27),
                    head=add3(act(f, 19, 0.5), (-0.95 + 0.45 * road, nod, 0.1)))
        ray.pose(**base)
        hold = ray.M["body"] @ V((-0.12, -0.3, 0.16 + 0.015 * math.sin(f * 0.7)))   # on speaker, in front of him
        ear = hold + V((0, 0, 0.055))
        tapb = 0.025 * max(0.0, math.sin(f * 1.6)) ** 4          # fingers drum the wheel
        ray.pose(**dict(base, hands={"R": V((x - 0.01, -1.9 + 0.52 + steer, D + bz + 1.36 + tapb)), "L": hold}))
        phone_to_cam(ph, ear, ray.M["head"].translation.lerp(V((0.32, -2.55, D + 1.5)), 0.55))   # his face and the lens both see Nova
        if lg > 0.3:
            face(ray, f, "closed", "raised", laugh_mouth(f), 2, blink=False)
        else:
            face(ray, f, "half", "raised", ("talk_A", "smile", "talk_E", "smirk")[(int(f) // 4) % 4], 2)
        traffic.update(f)
        cam.location = V((x + 0.32, -2.55, D + 1.5 + 0.7 * bzc))   # from the passenger seat: Ray, wheel, phone (rides the bumps)
        core.look_at(cam, (x - 0.3, -1.5, D + 1.22), 0.02)
        cam.data.lens = 26
    return update


# ================================================================== 09 — but be careful (dusk, motel)
def s09(sc, cam):
    import motel_night
    motel_night.build(sc)
    C = geo.collection("Cast")
    ray = fig("ray")
    import fx
    fx.sweat(ray, "RaySweat9", W["careful"] - 2, 512, n=3, seed=91, r=0.012, period=26)
    drink = props.cocktail("RayDrink", "#ffd05a", C)
    cam_k = CamKeys((469, (1.6, -7.3, 1.45), (1.8, -3.7, 0.95), 26), (W["careful"] - 6, (1.65, -6.9, 1.38), (1.8, -3.7, 0.97), 26),
                    (W["careful"] + 8, (2.75, -5.0, 1.22), (1.8, -3.6, 1.1), 31), (508, (2.7, -4.88, 1.2), (1.8, -3.6, 1.11), 32))   # off the lounger's axis

    def update(f):
        scared = f >= W["careful"] - 1
        jolt = 0.03 * anim.out_back((f - W["careful"]) / 5) if scared else 0.0
        ray.pose(loc=(1.8, -3.35, 0.0), yaw=0.0, sit=0.42, legs="lounge", lean=-0.35 + jolt * 3,
                 hands={"L": ("body", (-0.24, -0.15, 0.05 + (0.08 if not scared else 0.0) * anim.smooth(((f - 470) % 30) / 8))),
                        "R": "rest" if not scared else ("body", (0.22, -0.12, 0.15))},
                 hand_props={"L": (drink, Matrix.Identity(4))}, head=add3(act(f, 20, 0.5), (0.0, -0.05 + jolt, 0.0)))
        if 474 <= f < W["careful"] - 1:
            face(ray, f, "wide", "raised", "shock", 2, extra="mustache_thin", blink=False)
        elif scared:
            face(ray, f, "open", "sad", "frown", 2, extra="sweat")
        else:
            face(ray, f, "half", "cocky", "smirk", 2, extra="mustache_thin")
        anim.apply_cam(cam, cam_k, f)
    return update


# ================================================================== 10 — goodnight message, ignored
def s10(sc, cam):
    import motel_night
    motel_night.build(sc)
    C = geo.collection("Cast")
    ray, nova = fig("ray"), fig("nova")
    phn, scrn = props.phone("NovaPhone", "phone_gn", C, scale=1.4)
    img_typing = bpy.data.images.load(os.path.join(char.TEX, "phone_gn_typing.png"), check_existing=True)
    img_sent = scrn.image
    # her balcony: a chair, slippers, a plant, a small table with a mug (seen around the phone in the POV)
    S_ = geo.collection("Set")
    geo.box("BalChair", (0.5, 0.5, 0.45), (1.3, 6.0, 3.52), mats.flat("BalChairM", "#5ec8c0", rough=0.5), bevel=0.04, coll=S_)
    geo.box("BalTable", (0.4, 0.4, 0.5), (2.6, 6.2, 3.55), mats.flat("BalTableM", "#f4f1ea", rough=0.4), bevel=0.03, coll=S_)
    geo.cyl("BalMug", 0.045, 0.1, (2.6, 6.2, 3.8), mats.flat("MugPink", "#ff8fa3", rough=0.4), segs=12, coll=S_)
    for i, dx in enumerate((-0.12, 0.12)):
        geo.box(f"Slipper{i}", (0.1, 0.24, 0.03), (1.75 + dx, 5.6, 3.32), mats.flat("SlipperW", "#fff6fa"), rot=(0, 0, 0.2), coll=S_)
    kit.flower_pot("BalPot", (1.0, 5.55, 3.3), coll=S_)
    phr, scrr = props.phone("RayPhone", "phone_lock", C, scale=1.4)
    drink = props.cocktail("RayDrink", "#ffd05a", C)
    flip = W["ignore"]
    wires = [o for o in bpy.data.objects if o.name.startswith("String")]
    cam_k = CamKeys((504, (2.6, 5.38, 4.5), (2.0, 6.15, 4.38), 24), (527.5, (2.55, 5.4, 4.48), (2.0, 6.15, 4.38), 25),
                    (555.51, (3.2, -5.05, 1.38), (2.45, -3.85, 0.8), 30), (584, (3.1, -4.9, 1.32), (2.45, -3.85, 0.8), 32))   # Ray + the phone, less bare deck

    hide_near_lens(cam_k)
    hide_near_lens(CamKeys((0, (2.0, 5.6, 4.45), (2.0, 5.0, 4.0), 30), (1, (2.0, 5.6, 4.45), (2.0, 5.0, 4.0), 30)), r=1.8)
    rail_near = [o for o in bpy.data.objects if o.name == "RailTop" or
                 (o.name.startswith("Baluster") and abs(o.location.x - 2.0) < 2.0)]

    idle_extra("extra2", "neighbour", (-5.4, 5.55, 3.3), 0.25, lean=0.15, seed=44)
    import lightrig
    pglow10 = lightrig.glow("PhoneGlow10", energy=1.6)
    def update(f):
        scrn.image = img_typing if f < W["goodnight"] + 1 else img_sent
        pov = 527.5 <= f < 555.5
        for o in rail_near:
            o.hide_render = pov
        hide_head(nova, pov)
        nova.body.hide_render = pov
        legs_hide(nova, pov)
        if f >= 555.5:                     # Ray at the pool: she is not in his world
            for o in nova.all_objects():
                o.hide_render = True
            for o in [phn] + list(phn.children_recursive):
                o.hide_render = True
        for o in wires:
            o.hide_render = f < 555.5                  # the string-light wire crossed her on the balcony
        # in her POV she has turned to her own door (the pool, where Ray is, stays out of her view: they are apart)
        base = dict(loc=(2.0, 6.15, 3.3), yaw=(math.pi - 0.2) if pov else 0.2, lean=0.08,
                    head=add3(act(f, 21, 0.4), (0.0, 0.1 if f < 527.5 else 0.25, 0.0)))
        nova.pose(**base)
        if pov:
            hand2 = nova.M["body"] @ V((0.0, -0.27, 0.28))
            cam.location = nova.M["head"] @ V((0.0, -0.05, 0.05))
            core.look_at(cam, nova.M["body"] @ V((0.0, -0.27, 0.32)), 0.0)
            bpy.context.view_layer.update()
            hp10 = pov_hands(nova, hand2, cam)
            typing = f < W["goodnight"] + 1
            ttap = 0.014 * max(0.0, math.sin(f * 2.4)) if typing else 0.0
            nova.pose(**dict(base, hands={"L": hp10["L"], "R": hp10["R"] + V((0, 0, ttap))}))
            phone_to_cam(phn, hand2, nova.M["head"] @ V((0, -0.05, 0.05)))
            scrn.image = img_typing if typing else img_sent
            pglow10.location = hand2 + (cam.location - hand2) * 0.25      # the screen lights her hands
        else:
            hand = nova.M["body"] @ V((0.0, -0.34, 0.06))
            pglow10.location = hand + V((0, -0.08, 0.15))
            nova.pose(**dict(base, hands={"L": hand + V((-0.03, 0, 0)), "R": hand + V((0.03, 0, 0.012 * math.sin(f * 2.3)))},
                             hand_props={"L": (phn, Matrix.Rotation(math.pi + 0.2, 4, "Z") @ Matrix.Rotation(-0.6, 4, "X"))}))
        face(nova, f, "half", "raised", "smile", 3)
        # Ray's phone lights up on the table (buzz shake), on "ignore" his right hand flips it face down
        t = anim.io_cubic((f - flip) / 6)
        buzz = 0.006 * math.sin(f * 9) if (flip - 22 <= f < flip) else 0.0
        tbl = V((2.45, -3.95, 0.545 + 0.004))
        phr.matrix_world = Matrix.Translation(tbl + V((buzz, 0, 0))) @ Matrix.Rotation(math.pi * t, 4, "Y") @ Matrix.Rotation(-math.pi / 2, 4, "X")
        reach = flip - 8 <= f < flip + 10
        ray.pose(loc=(1.8, -3.35, 0.0), yaw=0.0, sit=0.42, legs="lounge", lean=-0.35,
                 hands={"R": tbl + V((0, 0, 0.08)) if reach else "rest", "L": ("body", (-0.24, -0.15, 0.05))},
                 hand_props={"L": (drink, Matrix.Identity(4))}, head=add3(act(f, 22, 0.4), (0.4 if reach else 0.0, 0.0, 0.0)))
        face(ray, f, "half", "cocky", "smirk", 2)
        if pov:
            cam.location = nova.M["head"] @ V((0.0, -0.05, 0.05))
            core.look_at(cam, nova.M["body"] @ V((0.0, -0.27, 0.32)), 0.0)
            cam.data.lens = 24
        else:
            anim.apply_cam(cam, cam_k, f)
    return update


# ================================================================== 11 — the game notices (Nova reads "Read")
def s11(sc, cam):
    import motel_night
    motel_night.build(sc)
    C = geo.collection("Cast")
    nova = fig("nova")
    ph, scr = props.phone("NovaPhone", "phone_gn_read", C, scale=1.3)
    # 3/4 along the walkway: doors and wall behind her, not the pool where Ray is (they are apart)
    cam_k = CamKeys((584, (3.75, 5.95, 4.55), (1.9, 5.7, 4.22), 42), (620, (3.6, 5.93, 4.53), (1.9, 5.7, 4.23), 46))
    import lightrig
    pglow = lightrig.glow()

    hide_near_lens(cam_k)
    hide_near_lens(CamKeys((0, (2.0, 5.6, 4.45), (2.0, 5.0, 4.0), 30), (1, (2.0, 5.6, 4.45), (2.0, 5.0, 4.0), 30)), r=1.8)
    idle_extra("extra2", "neighbour", (-5.4, 5.55, 3.3), 0.25, lean=0.15, seed=44)
    def update(f):
        # typing (thumb taps) -> glances up on "notices" (head snap) -> phone drops, other hand slams onto the hip
        up = anim.out_back(min(1.0, max(0.0, (f - (W["notices"] - 6)) / 5)))
        mad = anim.out_back(min(1.0, max(0.0, (f - W["notices"] - 4) / 5)))      # the shock holds 5 f, then the anger
        drop = anim.io_cubic(min(1.0, max(0.0, (f - W["notices"] - 4) / 7)))   # the phone lowers over 7 f (it popped in 1)
        base = dict(loc=(2.0, 5.7, 3.3), yaw=math.pi - 0.75, weight=-0.6 * mad, lean=0.05 - 0.08 * mad,
                    head=add3(act(f, 23, 0.4), (0.12 * mad, 0.22 - 0.32 * up, 0.05 * anim.smooth((f - 600) / 8))),
                    body_roll=0.06 * mad)
        nova.pose(**base)
        hand = nova.M["body"] @ V((0.05, -0.32, 0.16 - 0.12 * drop))
        tap = 0.018 * max(0.0, math.sin(f * 2.2)) * (1 - up)
        r_type = hand + V((0.03, 0.02, 0.03 + tap))
        r_hip = nova.resolve("hip", "R")
        nova.pose(**dict(base, hands={"L": hand, "R": r_type.lerp(r_hip, mad)},
                         hand_props={"L": (ph, Matrix.Identity(4))}))
        pglow.location = hand.lerp(nova.M["head"].translation, 0.35)     # the screen lights her face from below
        if f < W["notices"]:
            face(nova, f, "open", "raised", "smile", 3)
        elif f < W["notices"] + 5:
            face(nova, f, "wide", "raised", "shock", 3, blink=False)
        else:
            face(nova, f, "squint", "angry", "frown", 3, blink=False)
        if nova.flush_node:
            nova.flush_node.outputs[0].default_value = 0.3 * anim.smooth((f - 604) / 12)
        anim.apply_cam(cam, cam_k, f)
    return update


# ================================================================== 12 — how you treat them shapes the story
def s12(sc, cam):
    import motel_night
    motel_night.build(sc)
    C = geo.collection("Cast")
    ray, nova = fig("ray"), fig("nova")
    guest = fig("extra1", "guest")                     # background life: a guest on the next lounger with a magazine
    mag = geo.box("GuestMag", (0.2, 0.012, 0.27), (0, 0, 0), mats.flat("GuestMagM", "#7fd3ff", rough=0.7), coll=C)
    geo.add_outline(mag, 0.004, mats.outline_mat())
    drink = props.cocktail("RayDrink", "#ffd05a", C)
    puffs = [props.steam_puff(f"Puff{i}", C) for i in range(4)]
    nph, _ = props.phone("NovaPhone12", "phone_gn_read", C, scale=1.3)   # continuity: still in her hand from shot 11
    cloud_m = char.toon_flat("StormCloud", "#4a5266", shade_mult=0.62, gloss=0.08)     # dark slate (it read as a lavender pillow)
    cloud = []
    for i, (x, z, r) in enumerate(((-0.35, 0.0, 0.32), (0.0, 0.12, 0.42), (0.38, 0.02, 0.3), (0.12, -0.1, 0.3))):
        c = geo.sphere(f"Cloud{i}", r, mat=cloud_m, coll=C, segs=20, rings=10)
        geo.add_outline(c, 0.018, mats.outline_mat())
        cloud.append((c, V((x, 0, z))))
    import fx
    rain_m = fx.water_mat("RainWater", "#f4fbff", rim=0.9)
    drops = [fx.teardrop(f"Drop{i}", 0.009, rain_m, C, tail=2.6, outline=0.0) for i in range(44)]   # light streaks (outlined they read as specks)     # real water streaks under the cloud
    for k, f0 in enumerate((672, 680, 688, 696)):   # drips off his cap brim
        fx.water_burst(f"CapDrip{k}", (1.8 + 0.12 * (k % 2 - 0.5), -3.55, 1.62), f0, n=3, speed=0.12, up=-0.2, spread=0.4,
                       size=0.011, life=14, seed=40 + k, floor=0.44)
    # a drawn lightning bolt (the "Z" glyph read as sleep): a zigzag prism with an ink outline
    bme = bpy.data.meshes.new("BoltMesh")
    pts2 = [(0.06, 0.3), (-0.12, 0.0), (0.0, 0.0), (-0.08, -0.3), (0.14, 0.06), (0.02, 0.06), (0.14, 0.3)]
    vs = [(x, -0.012, y) for x, y in pts2] + [(x, 0.012, y) for x, y in pts2]
    n2 = len(pts2)
    fs = [tuple(range(n2))[::-1], tuple(range(n2, 2 * n2))] + [(i, (i + 1) % n2, n2 + (i + 1) % n2, n2 + i) for i in range(n2)]
    bme.from_pydata(vs, [], fs)
    bme.update()
    bolt = bpy.data.objects.new("Bolt", bme)
    C.objects.link(bolt)
    bolt.data.materials.append(mats.unlit("BoltY", "#ffe45a", 4.0))
    geo.add_outline(bolt, 0.012, mats.outline_mat())
    wires12 = [o for o in bpy.data.objects if o.name.startswith("String")]
    cam_k = CamKeys((620, (2.42, 5.08, 4.55), (2.0, 6.15, 4.3), 30), (655.5, (2.38, 5.12, 4.53), (2.0, 6.15, 4.3), 31.5),
                    (655.51, (2.25, -6.1, 1.95), (1.85, -3.55, 1.22), 30), (703, (2.2, -5.8, 1.88), (1.85, -3.55, 1.22), 32))

    hide_near_lens(cam_k)
    hide_near_lens(CamKeys((0, (2.0, 5.6, 4.45), (2.0, 5.0, 4.0), 30), (1, (2.0, 5.6, 4.45), (2.0, 5.0, 4.0), 30)), r=1.8)
    idle_extra("extra2", "neighbour", (-5.4, 5.55, 3.3), 0.25, lean=0.15, seed=44)
    nova_objs12 = list(nova.all_objects()) + [nph] + list(nph.children_recursive)
    def update(f):
        for o in wires12:
            o.hide_render = f < 655.5
        for o in nova_objs12:              # on Ray at the pool she is nowhere near (she stood on the balcony behind him)
            o.hide_render = f >= 655.5
        base_n = dict(loc=(2.0, 6.15, 3.3), yaw=0.15, weight=0.8, head=add3(act(f, 24, 0.7), (0.0, -0.02, 0.0)))
        nova.pose(**base_n)
        held = nova.M["body"] @ V((-0.1, -0.28, 0.12))
        nova.pose(**dict(base_n, hands={"L": held, "R": "hip"}))   # hand on the hip: attitude (pointing put the arm over her curls or at the lens)
        phone_to_cam(nph, held + V((0, 0, 0.05)), nova.M["head"].translation)
        k = (int(f) // 15) % 3
        face(nova, f, ("squint", "open", "half")[k], ("angry", "angry", "flat")[k], ("frown", "shout", "grit")[k], 3, blink=False)
        if nova.flush_node:
            nova.flush_node.outputs[0].default_value = 0.3
        head = nova.M["head"].translation
        for i, p in enumerate(puffs):
            age = (f - 620 + i * 6) % 24
            s = anim.pop_scale(age, 0, 5) * (1 - anim.smooth((age - 16) / 8))
            side = -1 if i % 2 else 1
            p.matrix_world = Matrix.Scale(1e-4, 4)
        wet = f >= W["out"]
        # he sips (cup to the mouth, 5-frame moves with overshoot), the rain hits, he slumps and the cup sags
        sip = anim.out_back(min(1.0, max(0.0, (f - 668) / 5))) * (1 - anim.io_cubic(min(1.0, max(0.0, (f - 679) / 6))))
        slump = max(anim.out_back(min(1.0, max(0.0, (f - W["out"]) / 6))), 0.6 * anim.io_cubic(min(1.0, max(0.0, (f - W["story"]) / 8))))
        rb = dict(loc=(1.8, -3.35, 0.0), yaw=0.0, sit=0.42, legs="lounge", lean=-0.35 - 0.12 * slump, squash=0.06 * slump,
                  body_roll=0.08 * slump, head=add3(act(f, 25, 0.5), (-0.15 * sip, 0.25 * anim.smooth((f - 660) / 8) - 0.2 * sip + 0.2 * slump, 0.0)))
        ray.pose(**rb)
        cup_rest = ray.M["body"] @ V((-0.24, -0.15, 0.05 - 0.08 * slump))
        cup_mouth = ray.M["head"] @ V((char.R * 0.25, -char.R * 1.05, -char.R * 0.5))
        shrug = anim.out_back(min(1.0, max(0.0, (f - W["plays"]) / 5))) * (1 - anim.io_cubic(min(1.0, max(0.0, (f - W["plays"] - 16) / 6))))
        r_hand = ray.resolve("rest", "R") if f < W["story"] else ray.M["body"] @ V((0.25, -0.1, 0.32))
        r_hand = r_hand.lerp(ray.M["body"] @ V((0.36, -0.2, 0.22)), shrug)
        ray.pose(**dict(rb, hands={"L": cup_rest.lerp(cup_mouth, sip), "R": r_hand},
                        hand_props={"L": (drink, Matrix.Identity(4))}))
        face(ray, f, "sad" if wet else "half", "sad", "frown", 2, extra="sweat")
        cs = anim.out_back((f - W["shapes"]) / 10)
        top = ray.M["head"].translation + V((0, 0, 0.85))
        for c, off in cloud:
            c.matrix_world = Matrix.Translation(top + off * max(cs, 1e-4)) @ Matrix.Scale(max(cs, 1e-4), 4)
        for i, dsh in enumerate(drops):
            ph = ((f * 0.09 + i * 0.37) % 1.0)
            x = -0.55 + (i * 0.0613) % 1.1
            on = 1.0 if f >= W["story"] else 1e-4
            dsh.matrix_world = (Matrix.Translation(top + V((x, 0.05 * (i % 3) - 0.04, -0.2 - ph * 1.2))) @
                                Matrix.Rotation(math.pi, 4, "X") @ Matrix.Diagonal((on, on, on * 2.6, 1.0)))   # falling: round end down
        b = 1.0 if W["out"] <= f < W["out"] + 4 else 1e-4
        bolt.matrix_world = Matrix.Translation(top + V((0.1, -0.2, -0.45))) @ Matrix.Scale(b * 1.6, 4)
        gb = dict(loc=(0.6, 3.85, 0.0), yaw=0.1, sit=0.42, legs="lounge", lean=-0.3, head=add3(act(f, 33, 0.4), (0.0, 0.3, 0.0)))
        guest.pose(**gb)
        mp = guest.M["body"] @ V((0.0, -0.3, 0.12))
        guest.pose(**dict(gb, hands={"L": mp + V((-0.09, 0, 0)), "R": mp + V((0.09, 0, 0))}))
        mag.matrix_world = Matrix.Translation(mp) @ Matrix.Rotation(0.15, 4, "Z") @ Matrix.Rotation(-0.5, 4, "X")
        face(guest, f, "half", "flat", "neutral", 4)
        anim.apply_cam(cam, cam_k, f)
    return update


# ================================================================== 13 — the police isn't the danger (golden)
def _stop_scene(sc, C, D):
    kit.car("OurCar", (0, -3.0, D), 0.0, "#f59ab4", "convertible", C, plate="KEY 210", wheel_side=-1)
    props.police_car("Patrol", (-6.5, -3.2, D), 0.0, C)
    return Traffic(geo.collection("Set"), [(-20, 1.9, math.pi, "#c8b6f0", "sedan", -13.0), (40, 5.6, math.pi, "#ff9b6a", "sedan", -12.0),
                                          (-60, 1.9, math.pi, "#79d1c3", "wagon", -12.0), (80, 5.6, math.pi, "#f3dc7a", "sedan", -14.0)],
                   z=D, x0=-120, x1=160)


WHEEL = lambda D: V((0.02, -3.42, D + 1.3))


def s13(sc, cam):
    import causeway
    causeway.build(sc)
    C = geo.collection("Cast")
    D = causeway.DECK + 0.02
    traffic = _stop_scene(sc, C, D)
    ray, cop, nova = fig("ray"), fig("cop"), fig("nova")
    phn, scr = props.phone("NovaPhone", "phone_gn_read", C, scale=1.3)
    pad = geo.box("Notepad", (0.1, 0.015, 0.14), (0, 0, 0), mats.flat("Pad", "#fbf8ee"), coll=C)
    geo.add_outline(pad, 0.003, mats.outline_mat())
    cam_k = CamKeys((695, (3.3, -1.1, D + 1.6), (-0.15, -3.85, D + 1.12), 33), (737.5, (3.15, -1.25, D + 1.57), (-0.15, -3.85, D + 1.14), 35),
                    (737.51, (4.75, -3.75, D + 2.0), (0.1, -3.95, D + 1.38), 40), (748, (4.7, -3.75, D + 2.0), (0.1, -3.95, D + 1.38), 40), (764, (4.6, -3.8, D + 1.98), (0.1, -3.95, D + 1.39), 41),
                    (771.5, (4.58, -3.8, D + 1.98), (0.1, -3.95, D + 1.39), 41),
                    (771.51, (3.05, -4.95, D + 1.55), (0.35, -4.1, D + 1.08), 36),    # cut: the cop turns to us, the couple behind him
                    (W["police"] - 10, (2.9, -4.85, D + 1.53), (0.3, -4.05, D + 1.1), 38),
                    (W["police"] - 2, (4.55, -3.6, D + 1.98), (0.0, -3.8, D + 1.4), 42, 0.0, "io"),
                    (W["police"] + 6, (4.5, -3.55, D + 1.96), (-0.05, -3.7, D + 1.42), 43, 0.0, "io"), (813, (4.45, -3.55, D + 1.95), (-0.05, -3.7, D + 1.42), 43))

    seat_in_car(ray, nova)
    def update(f):
        shrug = anim.out_back((f - (W["police"] - 4)) / 6)
        base = dict(loc=(-0.25, -3.42, D), yaw=math.pi / 2 - 0.6, sit=1.1, feet_z=0.98,
                    head=add3(act(f, 26, 0.5), (0.3, 0.0, 0.0)))     # unbothered by the cop: 3/4 to us (we saw only his nape)
        ray.pose(**base)
        if f >= W["police"] - 4:
            hands = {"L": ray.M["body"] @ V((-0.3, -0.05, 0.2 + 0.12 * shrug)), "R": ray.M["body"] @ V((0.3, -0.05, 0.2 + 0.12 * shrug))}
        else:
            hands = {"L": WHEEL(D) + V((0.0, -0.1, 0.02)), "R": ray.M["body"] @ V((0.3, -0.08, 0.0)) + gest(f, 43, 0.05)}
        ray.pose(**dict(base, hands=hands))
        face(ray, f, "half", "cocky", "smirk" if f < W["police"] else "grin", 2)
        # Nova sits beside him the whole time, scrolling her phone, unbothered by the cop
        base_n = dict(loc=(-0.25, -2.58, D), yaw=math.pi / 2 - 0.25, sit=1.1, feet_z=0.98, head=add3(act(f, 31, 0.3), (0.0, 0.3, 0.0)))
        nova.pose(**base_n)
        hn = nova.M["body"] @ V((0.0, -0.3, 0.12))
        nova.pose(**dict(base_n, hands={"L": hn + V((-0.04, 0, 0)), "R": hn + V((0.04, 0, 0.01 * math.sin(f * 2.0)))},
                         hand_props={"L": (phn, Matrix.Rotation(math.pi, 4, "Z") @ Matrix.Rotation(-0.6, 4, "X"))}))
        face(nova, f, "half", "flat", "neutral", 3)
        write = 0.015 * math.sin(f * 1.4)
        base_c = dict(loc=(0.62, -4.6, D), yaw=-2.94, weight=0.6, head=add3(act(f, 27, 0.5), (0.1, 0.1, 0.0)))
        # he writes, then on "dangerous" snaps the pen hand into a point at Ray (5 f + overshoot), and tears the page on "police"
        pt = anim.out_back(min(1.0, max(0.0, (f - 758) / 5))) * (1 - anim.io_cubic(min(1.0, max(0.0, (f - 782) / 6))))
        tear = anim.out_back(min(1.0, max(0.0, (f - (W["police"] - 2)) / 5)))
        look_cam = anim.out_back(min(1.0, max(0.0, (f - 772) / 5))) * (1 - anim.io_cubic(min(1.0, max(0.0, (f - (W["police"] - 8)) / 6))))
        base_c = dict(base_c, lean=0.1 * pt, head=add3(base_c["head"], (-1.25 * look_cam, -0.12 * pt, 0.0)))   # he looks at us
        cop.pose(**base_c)
        l_write = cop.M["body"] @ V((0.08, -0.24, 0.05))
        l_point = cop.resolve("point", "L") + V((0, 0, 0.12))
        r_pad = cop.M["body"] @ V((-0.08 + write * (1 - pt), -0.27, -0.04 + 0.08 * tear))
        cop.pose(**dict(base_c, hands={"R": r_pad, "L": l_write.lerp(l_point, pt).lerp(r_pad + V((0.12, -0.05, 0.08)), tear)},
                        hand_props={"R": (pad, Matrix.Rotation(-0.3 + 0.5 * tear, 4, "X"))}))
        face(cop, f, "squint", "angry", "neutral" if (int(f) // 20) % 2 else "talk_A", 5)
        traffic.update(f)
        anim.apply_cam(cam, cam_k, f)
    return update


# ================================================================== 14 — leaving someone on read (3 framings)
def s14(sc, cam):
    import causeway
    causeway.build(sc)
    C = geo.collection("Cast")
    D = causeway.DECK + 0.02
    traffic = _stop_scene(sc, C, D)
    ray, nova, cop = fig("ray"), fig("nova"), fig("cop")
    import fx
    fx.sweat(ray, "RaySweat14", 800, 880, n=4, seed=141, r=0.013, period=26)
    fx.sweat(cop, "CopSweat14", 800, 830, n=2, seed=142, r=0.013)
    ph, scr = props.phone("NovaPhone", "phone_gn_read", C, scale=1.7)
    # beats (swings, no cuts): 2-shot from the front → swing down to the phone ECU on "read." (screen readable, faces out)
    # → swing up to Ray's terrified face for the last beat
    cam_k = CamKeys((805, (1.45, -3.05, D + 2.12), (-0.35, -3.0, D + 1.4), 31), (829.5, (1.35, -3.0, D + 2.08), (-0.35, -3.0, D + 1.42), 33))
    nova_head = [nova.head] + [ob for ob, M, to in nova.acc if to != "body"]

    seat_in_car(ray, nova)
    def update(f):
        jolt = 0.012 * math.sin(f * 0.9)            # (3.1 rad/frame flipped every frame: jitter)
        turn = anim.io_cubic(min(1.0, max(0.0, (f - 865) / 8)))        # the last frames: he slowly turns to her, dreading it
        base = dict(loc=(-0.25, -3.42, D), yaw=math.pi / 2, sit=1.1, feet_z=0.98, head=add3(act(f, 28, 0.4), (0.25 + 0.18 * turn, 0.05 - 0.05 * turn, jolt)),
                    body_roll=jolt)
        ray.pose(**base)
        grip = 0.015 * math.sin(f * 0.9)       # nervous grip on the wheel
        hr = {"L": WHEEL(D) + V((-0.03, -0.1, 0.06 + grip)), "R": WHEEL(D) + V((-0.03, 0.1, 0.06 - grip))}   # 10-and-2 on the rim
        ray.pose(**dict(base, hands=hr))
        if f < 851.5:
            face(ray, f, "wide" if f < W["read"] else "open", "sad", "shock" if (int(f) // 10) % 3 else "frown", 2, extra="sweat", blink=False)
        else:   # guilty: a gulp (wide → 4-frame blink → side-eye), sweat
            e = "closed" if 860 <= f < 864 else "wide"
            face(ray, f, e, "sad", "frown" if f < 866 else "grit", 2, extra="sweat", blink=False)
        lean = anim.out_back((f - 812) / 8)
        look_r = anim.io_cubic(min(1.0, max(0.0, (f - (W["leaving"] - 2)) / 10)))
        base_n = dict(loc=(-0.25, -2.58, D), yaw=math.pi / 2 - 0.15, sit=1.1, feet_z=0.98, lean=0.12 * lean,
                      head=add3(act(f, 29, 0.4), (-0.3 - 0.4 * look_r, 0.0, 0.08 * look_r)))
        nova.pose(**base_n)
        pov = 829.5 <= f < 851.5
        hand = nova.M["body"] @ (V((0.0, -0.26, 0.3)) if pov else V((0.12, -0.3, -0.05)))
        if pov:
            cam.location = nova.M["head"] @ V((0.0, -0.05, 0.05))
            core.look_at(cam, hand + V((0, 0, 0.02)), 0.0)
            bpy.context.view_layer.update()
            nova.pose(**dict(base_n, hands=pov_hands(nova, hand, cam)))
        else:
            nova.pose(**dict(base_n, hands={"L": hand + V((0, 0.05, -0.03)), "R": hand + V((0, -0.05, -0.03))}))
        face(nova, f, "squint", "angry", "frown", 3, blink=False)
        if nova.flush_node:
            nova.flush_node.outputs[0].default_value = 0.25
        back = anim.smooth((f - W["leaving"]) / 20)
        back = anim.smooth((f - 812) / 30)        # he walks back to his car in the background
        turn = anim.out_back(min(1.0, max(0.0, (f - 810) / 6)))
        cop.pose(loc=(-2.4 - 3.4 * back, -4.6 + 0.4 * back, D), yaw=math.pi / 2 - math.pi * turn,
                 walk=back * 3.2 / 0.6 if f > 812 else None, stride=0.3,
                 hands={"L": "hip", "R": "point"} if f < 810 else {}, head=act(f, 30, 0.6))
        face(cop, f, "wide", "raised", "shock", 5, extra="sweat", blink=False)
        for ob in cop.all_objects():
            ob.hide_render = True          # his beat is in 13; here he was only cut by the left edge as he walked off
        traffic.update(f)
        pov = 829.5 <= f < 851.5          # Nova's POV down at "Read" (22 f), then a hard cut to Ray's guilty face (24 f)
        for ob in nova_head:
            ob.hide_render = pov
        nova.body.hide_render = pov
        legs_hide(nova, pov)
        if pov:
            eye = nova.M["head"] @ V((0.0, -0.05, 0.05))
            cam.location = eye
            u = anim.io_cubic(min(1.0, (f - 829.5) / 40))
            cam.location = eye.lerp(hand, 0.16 * u) + anim.shake_offset(f) * 0.012   # slow push toward the screen (+ sting jolt)
            core.look_at(cam, hand + V((0, 0, 0.02)), 0.0)
            cam.data.lens = 26 + 6 * u
        elif f >= 851.5:
            u = anim.io_cubic((f - 851.5) / 24)
            hc = ray.M["head"].translation
            cam.location = hc + V((1.95 - 0.42 * u, -0.84 + 0.1 * u, 0.24 - 0.03 * u)) + anim.shake_offset(f) * 0.01
            core.look_at(cam, hc + V((0, 0.27, -0.18)), 0.0)     # Ray in front, Nova glaring behind; heads above the caption
            cam.data.lens = 45
        else:
            anim.apply_cam(cam, cam_k, f, drift=0.002)
        # in the reaction 2-shot she reads it (screen to her face, in her hand); before, it is shown to the lens
        phone_to_cam(ph, hand, nova.M["head"].translation if f >= 851.5 else cam.location)
    return update


BUILD = {"01": (s01, day, dict(toward=(-0.75, -0.55, 0.5))), "02": (s02, day, {}), "03": (s03, day, {}),
         "04": (s04, day, dict(toward=(-0.6, -0.7, 0.4), energy=3.4)), "05": (s05, day, {}), "06": (s06, day, dict(toward=(-0.75, -0.55, 0.5))),
         "07": (s07, day, {}), "08a": (s08a, day, {}), "08b": (s08b, day, dict(toward=(0.35, -0.75, 0.42))), "09": (s09, dusk, {}),
         "10": (s10, night, {}), "11": (s11, night, {}), "12": (s12, night, {}), "13": (s13, golden, {}), "14": (s14, golden, {})}
