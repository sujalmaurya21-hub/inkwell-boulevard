# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Mr Miro
"""Camera-relative cinematic light rig for the cast (owner's choice, prompt 6: "Eevee + auto light rig").

Three sun lamps light-linked to the Cast collection only (the set keeps its own sun, sky and practicals):
  key  - from camera-left, above and in front of the cast (the classic 3/4 key): readable cel shading on every face
  fill - weak, from camera-right, cooler by day
  rim  - from behind the cast, above: a bright edge that separates the figures from busy sets
Rebuilt every (sub)frame from the active camera, so every framing gets the same portrait light.

    lightrig.build(sc, "day" | "golden" | "night" | "dusk")
"""
import bpy
from mathutils import Vector

PRESETS = {   # (colour, energy) for key, fill, rim
    "day":    (((1.0, 0.95, 0.88), 1.1), ((0.78, 0.86, 1.0), 0.35), ((1.0, 0.96, 0.88), 1.6)),
    "golden": (((1.0, 0.82, 0.62), 1.2), ((0.75, 0.8, 1.0), 0.3), ((1.0, 0.78, 0.5), 2.2)),
    "night":  (((0.95, 0.96, 1.0), 1.25), ((0.7, 0.75, 1.0), 0.2), ((0.7, 0.82, 1.0), 2.4)),
    "dusk":   (((1.0, 0.82, 0.74), 1.0), ((0.75, 0.75, 1.0), 0.3), ((1.0, 0.7, 0.8), 1.8)),
}
# light source directions in camera space: (right, up, toward-camera)
DIRS = {"key": (-0.75, 0.75, 0.65), "fill": (0.85, 0.15, 0.55), "rim": (0.35, 0.7, -1.0)}
_RIG = {}


def build(sc, preset="day"):
    import ambient
    import char
    import geo
    char.HEAD_TINT = {"day": 0.1, "golden": 0.32, "night": 0.3, "dusk": 0.26}[preset]
    cast = geo.collection("Cast")
    geo.collection("Set")              # keep "Set" the default collection for set builders
    _RIG.clear()
    for (role, (col, energy)) in zip(("key", "fill", "rim"), PRESETS[preset]):
        ld = bpy.data.lights.new(f"Rig_{role}", "SUN")
        ld.color = col
        ld.energy = energy
        ld.angle = 0.2 if role != "rim" else 0.05
        ld.use_shadow = role == "key"          # fill/rim without shadows (Eevee shadow pool is limited)
        ob = bpy.data.objects.new(f"Rig_{role}", ld)
        sc.collection.objects.link(ob)
        ob.light_linking.receiver_collection = cast
        _RIG[role] = ob
    ambient.add(lambda f: update(sc))
    return _RIG


def update(sc):
    cam = sc.camera
    if cam is None or not _RIG:
        return
    m = cam.matrix_world.to_3x3()
    right, up, back = m @ Vector((1, 0, 0)), m @ Vector((0, 1, 0)), m @ Vector((0, 0, 1))
    for role, ob in _RIG.items():
        r, u, b = DIRS[role]
        src = (right * r + up * u + back * b).normalized()        # direction from the cast toward the lamp
        ob.rotation_mode = "QUATERNION"
        ob.rotation_quaternion = src.to_track_quat("Z", "Y")     # a sun shines along its local -Z


def glow(name="PhoneGlow", color=(0.8, 0.9, 1.0), energy=2.5, radius=0.05):
    """A small cool point light (a phone screen) that lights only the cast: place it every frame."""
    import geo
    ld = bpy.data.lights.new(name, "POINT")
    ld.color = color
    ld.energy = energy
    ld.shadow_soft_size = radius
    ob = bpy.data.objects.new(name, ld)
    bpy.context.scene.collection.objects.link(ob)
    ob.light_linking.receiver_collection = geo.collection("Cast")
    return ob
