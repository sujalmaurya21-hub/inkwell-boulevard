# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Mr Miro
"""Library sets, all loaded the same way:

    import sets
    info = sets.load("marina", time="golden")        # builds into the current scene + sky/sun/light rig
    info["spots"]["dock_end"]  -> dict(loc=(x, y, z), yaw=..., kind="stand" | "sit" | "walk_in" | "walk_out")
    sets.camera(sc, info, "wide")                     # one of the 3 tested cameras: wide / medium / close

Each set module (engine/sets/<id>.py) defines build(sc, time), SPOTS, CAMS and SUN (direction toward the sun for
day / golden, chosen so the main camera sees its spots lit from the front-left). Signs use our own made-up words.
The film's own set modules (liquor_day, beach_gym, ...) are still imported directly by shots07, unchanged.
"""
import importlib

MODULES = {k: k for k in (
    # library sets (each engine/sets/<id>.py)
    "marina", "gas_station", "beach_boulevard", "airboat_dock", "pawn_shop", "motel_pool_day", "hotel_lobby", "diner",
    "nightclub", "car_interior", "apartment", "rooftop_party", "police_station", "bank_lobby", "mansion_pool",
    "stripmall_lot", "beach_court", "icecream_street", "trailer_park", "garage",
)}
# the film's own sets, wrapped for sets.load (engine/sets/film_sets.py) -- their modules stay untouched
MODULES.update({k: "film_sets" for k in ("liquor_day", "liquor_interior", "beach_gym", "beach_extra", "causeway", "motel_night")})


def available():
    return sorted(MODULES)


def load(set_id, time="day", sc=None):
    import bpy
    import tod
    sc = sc or bpy.context.scene
    mod = importlib.import_module(MODULES[set_id])
    if MODULES[set_id] == "film_sets":
        return mod.load(set_id, time, sc)
    extra = mod.build(sc, time) or {}
    tod.apply(sc, time, sun=getattr(mod, "SUN", None))
    info = dict(id=set_id, time=time, spots=mod.SPOTS, cams=mod.CAMS, main=getattr(mod, "MAIN", None))
    info.update(extra)
    return info


def camera(sc, info, which="wide"):
    import core
    import lightrig
    pos, tgt, lens = info["cams"][which]
    cam = core.camera(sc, pos, tgt, lens=lens)
    lightrig.update(sc)
    return cam
