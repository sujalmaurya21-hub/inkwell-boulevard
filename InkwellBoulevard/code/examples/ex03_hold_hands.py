# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Mr Miro
"""Example 3 — "Hold hands" (5 s, two shots cut on the words): the full pipeline on a sample voice-over.
Words (examples/ex03_hold_hands/sample.wav, Windows built-in speech, raw and unmastered): "You can hold hands. You can text and call each other when you're apart.
But be careful."  Gary and Linda Pruitt (tourist_dad, tourist_mom) on the beach boulevard at golden hour.

Plan on the words (examples/ex03_hold_hands/plan.json, frames at 30 fps):
  A  0-43    "You can hold hands."            two-shot, they hold hands and sway
  B  43-150  "You can text ... But be careful." Gary alone ("apart"), map in hand; on "careful" his face drops
"""
import anim
import libprops
import shortkit as K
from mathutils import Vector

FPS = 30
SHOTS = [("A", 0, 43, None), ("B", 43, 150, "cut")]
CAREFUL = 120                     # the frame of the word "careful" (from words.json; plan.json keeps it)


def build_A(sc, cam):
    info = K.load_set(sc, "beach_boulevard", "golden")
    gary, linda = K.cast("tourist_dad"), K.cast("tourist_mom")
    base = K.spot(info, "lineup_mid")
    g_at, l_at = (base[0] + 0.3, base[1], base[2]), (base[0] - 0.3, base[1], base[2])
    keys = anim.CamKeys((0, (0.12, -0.35, 1.22), (0.0, 1.4, 0.88), 30), (42, (0.1, -0.15, 1.2), (0.0, 1.4, 0.88), 31))

    def update(f):
        sway = 0.04 * anim.smooth((f % 40) / 40.0) - 0.02
        mid = Vector((base[0], base[1] - 0.12, base[2] + 0.5 + 0.02 * abs(sway) * 10))
        for fig, at, yaw, side, other in ((gary, g_at, -0.25, "L", "R"), (linda, l_at, 0.25, "R", "L")):
            fig.pose(loc=at, yaw=yaw + sway, weight=0.5 if side == "L" else -0.5, head=(-yaw * 1.6, 0.04, 0.0),
                     hands={side: mid, other: "rest"})
            fig.set_face(eyes=anim.blink_eyes(int(f), "happy", 2 if side == "L" else 5), brows="raised", mouth="grin")
        anim.apply_cam(cam, keys, f)
        K.update_rig(sc)
    return update


def build_B(sc, cam):
    info = K.load_set(sc, "beach_boulevard", "golden")
    gary = K.cast("tourist_dad")                # Linda is "apart": not in this shot
    at = K.spot(info, "lineup_mid")
    sig = gary.spec["lib"]["signature"]["prop"]
    mp, grip, rot = libprops.make(sig, "gary_map", None), *libprops.hold(sig)
    keys = anim.CamKeys((42, (0.3, -0.2, 1.36), (0.0, 1.4, 1.02), 44), (150, (0.26, 0.05, 1.33), (0.0, 1.4, 1.03), 48))

    def update(f):
        jolt = 0.05 * anim.out_back((f - CAREFUL) / 6) if f >= CAREFUL else 0.0
        kw = dict(loc=at, yaw=0.15, weight=0.4, lean=-jolt, head=(0.2 - 0.25 * (f >= CAREFUL), 0.06 + jolt, 0.0))
        gary.pose(**kw, hands={"R": "rest", "L": "rest"})
        gary.pose(**kw, hands={"R": gary.M["body"] @ grip, "L": "rest"}, hand_props={"R": (mp, rot)})
        if f < CAREFUL:
            gary.set_face(eyes=anim.blink_eyes(int(f), "half", 4), brows="sad", mouth="smile")
        else:
            gary.set_face(eyes="wide", brows="raised", mouth="shock")
        anim.apply_cam(cam, keys, f)
        K.update_rig(sc)
    return update


BUILD = {"A": build_A, "B": build_B}
