# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Mr Miro
"""Time of day for library sets: the same sky / sun / light-rig presets the film uses (copied from shots07 so the
approved film code stays untouched). apply(sc, "day" | "golden" | "night" | "dusk", sun=(x, y, z) toward the sun)."""
from mathutils import Vector as V

import core
import lightrig

TIMES = ("day", "golden", "night")


def day(sc, toward=(-0.6, -0.65, 0.55), light=0.45, haze=0.4, energy=3.7):
    t = V(toward)
    core.world_sky(sc, top="#5a95de", horizon="#d8f0f6", sun_dir=t, light_strength=light, haze=haze + 0.25, clouds=0.9, glow=0.985)
    core.sun(sc, toward=t, energy=energy, color="#ffe2b8", angle_deg=1.0)
    lightrig.build(sc, "day")


def golden(sc, toward=(-0.75, -0.5, 0.2)):
    """(Library tuning of the film golden: a lighter gradient with warm clouds and less overall orange, so the
    pastels survive; the film keeps its own preset in shots07.)"""
    t = V(toward)
    core.world_sky(sc, top="#7f90d8", horizon="#ffc58a", sun_dir=t, sun_glow="#ffe8b0", light_strength=0.36, haze=0.3,
                   light_color="#f2c6a0", glow=0.9988, clouds=0.75, cloud_lo="#d9a3b8", cloud_hi="#fff0dc")
    core.sun(sc, toward=t, energy=4.1, color="#ffc088", angle_deg=1.2)      # (critic: golden read as a tint only)
    sc.view_settings.exposure = -0.15
    lightrig.build(sc, "golden")


def night(sc, exposure=0.4, toward=(0.4, 0.8, 0.45)):
    core.world_sky(sc, top="#0c1444", horizon="#3c3a78", ground="#171a32", clouds=0.35, light_strength=0.3,
                   cloud_lo="#161a3c", cloud_hi="#6c74a8", stars=0.9,
                   light_color="#5d64a2", sun_dir=V(toward), sun_glow="#f2f5ff", haze=0.0, glow=0.9992)   # a small moon, not a smudge
    core.sun(sc, toward=toward, energy=0.6, color="#b4c4ff", angle_deg=0.6, name="Moon")
    sc.view_settings.exposure = exposure
    lightrig.build(sc, "night")


def dusk(sc, toward=(0.8, 0.5, 0.08)):
    t = V(toward)
    core.world_sky(sc, top="#2b3f8f", horizon="#ff9a7a", sun_dir=t, sun_glow="#ffb080", light_strength=0.35,
                   light_color="#8a80c8", clouds=0.4, haze=0.3)
    core.sun(sc, toward=t, energy=1.8, color="#ff9a6a", angle_deg=1.5)
    sc.view_settings.exposure = 0.1
    lightrig.build(sc, "dusk")


def apply(sc, time="day", sun=None):
    """sun: per-set direction toward the sun for day/golden (each set picks one that lights its spots from the
    front-left of the main camera, as tested)."""
    if time == "day":
        day(sc, **({"toward": sun["day"]} if sun and "day" in sun else {}))
    elif time == "golden":
        golden(sc, **({"toward": sun["golden"]} if sun and "golden" in sun else {}))
    elif time == "night":
        night(sc)
    elif time == "dusk":
        dusk(sc)
    else:
        raise ValueError(time)
