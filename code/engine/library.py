# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Mr Miro
"""The character library: one JSON file per character (library/cast/<id>.json) -> a char.Figure spec.

Characters are data. Their face layers, hair map and clothing front/print are generated from the JSON by
tools/libgen.py (run with the venv) into library/_gen/<id>/; 3D hair, hats, glasses and other parts are built by
engine/libparts.py; signature props by engine/libprops.py. The core cast (ray, nova, clerk, cop, extra1-3) stays in
char.CAST and is not touched by any of this.

    fig = char.Figure.from_library("small_boss")
"""
import json
import os

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
LIB = os.path.join(ROOT, "library")
CAST_DIR = os.path.join(LIB, "cast")
GEN = os.path.join(LIB, "_gen")

# hats that are the engine's existing sewn cap (forward / backwards); every other hat is a libparts part
CAP_STYLES = {"cap": "forward", "cap_back": "backwards", "trucker": "forward"}


def ids():
    return sorted(f[:-5] for f in os.listdir(CAST_DIR) if f.endswith(".json"))


CORE_DIR = os.path.join(LIB, "core")


def core_meta(lib_id):
    """Catalogue data of a core-cast character (library/core/<id>.json); its look is char.CAST[<id>]."""
    p = os.path.join(CORE_DIR, lib_id + ".json")
    if not os.path.exists(p):
        return None
    with open(p, encoding="utf-8") as fh:
        return json.load(fh)


def load_json(lib_id):
    with open(os.path.join(CAST_DIR, lib_id + ".json"), encoding="utf-8") as fh:
        return json.load(fh)


def gen_dir(lib_id):
    return os.path.join(GEN, lib_id)


def to_spec(j):
    """JSON -> the dict char.Figure takes (same keys as char.CAST, plus 'parts' for libparts and 'lib' for metadata)."""
    g = gen_dir(j["id"])
    b = j.get("body", {})
    o = j.get("outfit", {})
    h = j.get("hair", {})
    hat = j.get("hat") or {}
    spec = dict(
        face=os.path.join(g, "face"),
        body=(b.get("w", 0.28), b.get("h", 0.42), b.get("d", 0.23)),
        top=b.get("top", 0.86), bottom=b.get("bottom", 1.0), leg=b.get("leg", 0.45),
        skin=j.get("skin", "#fbf8f1"),
        color=o.get("color", "#cccccc"),
        front=os.path.join(g, "front.png"),
        shoes=j.get("shoes", "#f4f2ee"),
        fabric=o.get("fabric", "cotton_jersey"), fabric_scale=o.get("fabric_scale", 0.13),
        extra="lib" if j.get("face", {}).get("decals") else "none",     # decals are composited into extra_lib.png
        shade_mult=o.get("shade_mult", 0.74),
        hair_guard=False,
        head_gloss=j.get("head_gloss", 0.1 if j.get("skin", "#fbf8f1").lower() not in ("#fbf8f1", "#ffffff") else 0.75),
    )
    if o.get("print"):
        spec["print"] = os.path.join(g, "print.png")
        spec["print_scale"] = o.get("print_scale", 2.6)
    if j.get("sole"):
        spec["sole"] = j["sole"]
    if h.get("map"):
        spec["hair"] = "map"
        spec["hair_color"] = h.get("color", "#3a2418")
    if hat.get("style") in CAP_STYLES:
        spec["cap"] = CAP_STYLES[hat["style"]]
        spec["cap_color"] = hat.get("color", "#f2f2f2")
        spec["brim_color"] = hat.get("brim", hat.get("color", "#f2f2f2"))
    for flag in ("chain", "name_tag", "radio", "belt", "round_glasses", "mustache_big"):
        if flag in j.get("flags", []):
            spec[flag] = True
    if j.get("wrist"):
        spec["wrist"] = j["wrist"]
    parts = dict(j.get("parts", {}))
    if hat.get("style") and hat["style"] not in CAP_STYLES:
        parts["hat"] = hat
    if h.get("shape"):
        parts["hair"] = h
    if parts:
        spec["parts"] = parts
    spec["lib"] = dict(id=j["id"], name=j.get("name", j["id"]), walk=j.get("walk", {}),
                       expression=j.get("expression", {}), signature=j.get("signature", {}))
    return spec


def spec(lib_id):
    return to_spec(load_json(lib_id))
