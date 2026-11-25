# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Mr Miro
"""Example 2 — "Ice-cream break" (3 s, one shot, no voice): two library characters in a library set.
Becca Tote (crowd_parent) waits at the ice-cream truck with her balloon; Priya Notes (crowd_student) walks up behind her
with an iced coffee, and Becca turns to look. Set: icecream_street, day.

    blender -b --factory-startup --python-exit-code 1 -P code/engine/render_shot.py -- ex02_icecream A renders/ex02/A 50 16
"""
import anim
import libprops
import shortkit as K
from mathutils import Vector

FPS = 30
SHOTS = [("A", 0, 90, None)]


def build_A(sc, cam):
    info = K.load_set(sc, "icecream_street", "day")
    becca, priya = K.cast("crowd_parent"), K.cast("crowd_student")
    props = {}
    for f, who in ((becca, "crowd_parent"), (priya, "crowd_student")):
        sig = f.spec["lib"]["signature"]["prop"]
        props[who] = (libprops.make(sig, f"{who}_sig", None), *libprops.hold(sig))
    at_truck = K.spot(info, "truck_window")
    start, stop = K.spot(info, "queue_back", 2.0, 1.0), K.spot(info, "queue_back", 1.15, 0.85)
    keys = anim.CamKeys((0, (7.05, 2.35, 1.22), (5.15, 5.0, 0.86), 30), (90, (6.85, 2.6, 1.2), (5.15, 5.0, 0.86), 31))

    def priya_phase(pos):
        return anim.walk_phase((Vector(pos) - Vector(start)).length, priya.spec["lib"]["walk"].get("stride", 0.4))

    def update(f):
        # Becca at the window: weight on one leg, turns her head toward Priya once she arrives
        look = anim.smooth((f - 48) / 14)
        p, grip, rot = props["crowd_parent"]
        kw = dict(loc=at_truck, yaw=0.5, weight=0.6, head=(-0.9 * look, 0.03, 0.0))
        becca.pose(**kw, hands={"R": "rest", "L": "hip"})
        becca.pose(**kw, hands={"R": becca.M["body"] @ grip, "L": "hip"}, hand_props={"R": (p, rot)})
        becca.set_face(eyes=anim.blink_eyes(int(f), "half", 3), brows="sad" if look < 0.5 else "raised", mouth="smile")
        # Priya walks in, stops behind her
        q, grip2, rot2 = props["crowd_student"]
        pos, yaw = K.walk(priya, start, stop, f, 0, 52, hands={"L": "rest"})
        turn = anim.smooth((f - 50) / 12)                  # on arrival she turns toward the camera
        yaw = yaw + (0.3 - yaw) * turn
        priya.pose(loc=tuple(pos), yaw=yaw, walk=None if f >= 52 else priya_phase(pos), weight=0.4 * turn, hands={"L": "rest"})
        priya.pose(loc=tuple(pos), yaw=yaw, walk=None if f >= 52 else priya_phase(pos), weight=0.4 * turn,
                   hands={"R": priya.M["body"] @ grip2, "L": "hip" if turn > 0.5 else "rest"}, hand_props={"R": (q, rot2)})
        priya.set_face(eyes=anim.blink_eyes(int(f), "open", 7), brows="raised", mouth="talk_O" if 56 < f < 70 else "smile")
        anim.apply_cam(cam, keys, f)
        K.update_rig(sc)
    return update


BUILD = {"A": build_A}
