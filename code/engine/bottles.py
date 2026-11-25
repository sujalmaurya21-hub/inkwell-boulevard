# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Mr Miro
"""Real-looking bottles: lathe-profiled glass (refracting, glossy), the liquid inside, a cap/foil and a printed
paper label with our own invented names (never a real brand). One mesh per variant (4 material slots), every shelf
bottle is a linked duplicate, so a wall of 200 bottles costs 10 meshes.

    lib = bottles.library()          # build the variants once per scene
    bottles.place(lib, k, loc, rot_z, coll)
"""
import math
import os
import random

import bmesh
import bpy
from mathutils import Vector

import geo
import mats

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
FONTS = os.path.join(ROOT, "assets", "fonts")
TEXOUT = os.path.join(ROOT, "assets", "tex", "labels")

# invented names only (checked against nothing real on purpose: doubled/odd syllables)
NAMES = [("PALMERITO", "GOLD RUM"), ("FLAMINGRO", "PINK GIN"), ("CORALUNA", "SILVER RUM"), ("SUNFIZZO", "SPARKLING"),
         ("MANGORRA", "LIQUEUR"), ("KEYLIMO", "AGAVE"), ("HERONIQ", "DRY GIN"), ("TIDEMORA", "RESERVE"),
         ("BAYWINDA", "VODKA"), ("MANATINA", "SPICED RUM"), ("PELIQUA", "CITRUS"), ("ZAPOTINO", "AÑEJO")]

# (profile, label band z0..z1 as fractions, cap kind) — profile is (radius, z) bottom to top, metres
SHAPES = {
    "rum":    ([(0.0, 0.0), (0.042, 0.0), (0.046, 0.006), (0.046, 0.17), (0.04, 0.2), (0.018, 0.235), (0.015, 0.29),
                (0.0165, 0.30)], (0.04, 0.15), "screw"),
    "square": ([(0.0, 0.0), (0.05, 0.0), (0.052, 0.008), (0.052, 0.16), (0.045, 0.18), (0.02, 0.2), (0.016, 0.25),
                (0.018, 0.26)], (0.035, 0.145), "cork"),
    "wine":   ([(0.0, 0.0), (0.036, 0.0), (0.038, 0.006), (0.038, 0.19), (0.03, 0.235), (0.014, 0.27), (0.013, 0.33),
                (0.015, 0.335)], (0.05, 0.16), "foil"),
    "flask":  ([(0.0, 0.0), (0.04, 0.0), (0.043, 0.01), (0.043, 0.13), (0.036, 0.15), (0.014, 0.17), (0.012, 0.21),
                (0.014, 0.215)], (0.03, 0.115), "screw"),
    "tall":   ([(0.0, 0.0), (0.033, 0.0), (0.035, 0.006), (0.035, 0.22), (0.025, 0.255), (0.012, 0.28), (0.011, 0.35),
                (0.013, 0.355)], (0.06, 0.19), "screw"),
}
GLASS = {"clear": "#eef6f4", "green": "#2f7a46", "amber": "#a8662a", "blue": "#3a6fb0", "smoke": "#5a5560"}
LIQUID = {"gold": "#d99a2a", "pink": "#ff7fa6", "clear": "#e9f3f2", "lime": "#b7e04a", "mango": "#ffb43a",
          "dark": "#5a2a18", "blue": "#57c3f0", "red": "#b8263a"}

VARIANTS = [  # shape, glass, liquid, fill, label index, label colours (bg, ink, accent)
    ("rum", "clear", "gold", 0.82, 0, ("#f6ecd2", "#3a1f14", "#d4a33a")),
    ("square", "clear", "pink", 0.78, 1, ("#ffd6e2", "#5a1834", "#ff5f8f")),
    ("tall", "clear", "clear", 0.86, 2, ("#e9f6ff", "#123a5a", "#3fb7a8")),
    ("wine", "green", "red", 0.8, 3, ("#fff4dc", "#2a1a10", "#e2b84a")),
    ("flask", "clear", "mango", 0.8, 4, ("#fff0c8", "#5a2a10", "#ff8a3a")),
    ("rum", "smoke", "lime", 0.75, 5, ("#effbd8", "#24401a", "#7bbf3e")),
    ("tall", "blue", "clear", 0.85, 6, ("#f2f0ff", "#232058", "#7a6ff0")),
    ("square", "amber", "dark", 0.8, 7, ("#1f1a24", "#f3e2b8", "#d4a33a")),
    ("wine", "clear", "blue", 0.82, 8, ("#e6f8ff", "#0f3550", "#57c3f0")),
    ("rum", "amber", "dark", 0.84, 9, ("#2a1410", "#ffd48a", "#e8603a")),
    ("flask", "green", "lime", 0.7, 10, ("#fff9e0", "#1f3a18", "#ffd05a")),
    ("square", "clear", "gold", 0.8, 11, ("#14302c", "#f6ecd2", "#e2b84a")),
]


def label_image(k):
    path = os.path.join(TEXOUT, f"label_{k % len(NAMES):02d}.png")
    if not os.path.exists(path):          # labels are drawn by engine/labelgen.py (PIL, run in the venv)
        raise FileNotFoundError(path + " (run: .venv/Scripts/python -I engine/labelgen.py)")
    return bpy.data.images.load(path, check_existing=True)


def _mat_glass(tint):
    key = ("glass2", tint)
    if key in mats._cache:
        return mats._cache[key]
    m = bpy.data.materials.new(f"BGlass_{tint}")
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = mats.srgb(tint)
    p.inputs["Roughness"].default_value = 0.04
    p.inputs["IOR"].default_value = 1.45
    p.inputs["Transmission Weight"].default_value = 1.0
    p.inputs["Coat Weight"].default_value = 0.6
    p.inputs["Coat Roughness"].default_value = 0.03
    for attr, val in (("use_raytrace_refraction", True), ("surface_render_method", "DITHERED"),
                      ("thickness_mode", "SLAB")):
        try:
            setattr(m, attr, val)
        except (AttributeError, TypeError):
            pass
    mats._cache[key] = m
    return m


def _mat_liquid(col):
    key = ("liquid", col)
    if key in mats._cache:
        return mats._cache[key]
    m = bpy.data.materials.new(f"BLiquid_{col}")
    m.use_nodes = True
    p = m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = mats.srgb(col)
    p.inputs["Roughness"].default_value = 0.12
    p.inputs["Emission Color"].default_value = mats.srgb(col)
    p.inputs["Emission Strength"].default_value = 0.18      # keeps the liquid colour saturated behind the glass
    mats._cache[key] = m
    return m


def _mat_label(k):
    key = ("label", k)
    if key in mats._cache:
        return mats._cache[key]
    m = bpy.data.materials.new(f"BLabel_{k:02d}")
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes.get("Principled BSDF")
    p.inputs["Roughness"].default_value = 0.55
    it = nt.nodes.new("ShaderNodeTexImage")
    it.image = label_image(k)
    uv = nt.nodes.new("ShaderNodeUVMap")
    nt.links.new(uv.outputs[0], it.inputs["Vector"])
    nt.links.new(it.outputs["Color"], p.inputs["Base Color"])
    mats._cache[key] = m
    return m


def _lathe(bm, prof, segs, uv_layer, mat_index, z_to_v=None, scale_r=1.0, z_max=None, cap_top=False):
    """Revolve (r, z) points round Z. Faces get material mat_index and u = angle/2pi, v = z_to_v(z)."""
    pts = [(r * scale_r, z) for r, z in prof]
    if z_max is not None:                                 # cut the profile at z_max (liquid level)
        cut = []
        for (r0, z0), (r1, z1) in zip(pts, pts[1:]):
            cut.append((r0, z0))
            if z0 < z_max < z1:
                t = (z_max - z0) / (z1 - z0)
                cut.append((r0 + (r1 - r0) * t, z_max))
                break
            if z1 >= z_max:
                cut.append((r1, z1))
                break
        pts = [p for p in cut if p[1] <= z_max + 1e-6]
        pts.append((0.0, pts[-1][1]))
    rings = []
    for r, z in pts:
        ring = [bm.verts.new((r * math.cos(2 * math.pi * i / segs), r * math.sin(2 * math.pi * i / segs), z))
                for i in range(segs)]
        rings.append(ring)
    for j in range(len(rings) - 1):
        for i in range(segs):
            i2 = (i + 1) % segs
            f = bm.faces.new((rings[j][i], rings[j][i2], rings[j + 1][i2], rings[j + 1][i]))
            f.material_index = mat_index
            f.smooth = True
            for lp, (ii, jj) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))):
                z = pts[jj][1]
                lp[uv_layer].uv = (ii / segs, z_to_v(z) if z_to_v else z)
    return rings


def _variant_mesh(idx):
    shape, glass, liquid, fill, lab, _ = VARIANTS[idx]
    prof, (lz0, lz1), cap = SHAPES[shape]
    H = prof[-1][1]
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    segs = 20
    _lathe(bm, prof, segs, uvl, 0)                                            # glass shell
    _lathe(bm, prof, segs, uvl, 1, scale_r=0.86, z_max=H * fill)             # liquid
    r_body = max(r for r, z in prof)
    band = [(r_body * 1.012, lz0 * H / 0.3 if False else lz0), (r_body * 1.012, lz1)]
    _lathe(bm, band, segs, uvl, 2, z_to_v=lambda z: (z - lz0) / (lz1 - lz0))  # label (u wraps twice: front + back)
    for f in bm.faces:
        if f.material_index == 2:
            for lp in f.loops:
                lp[uvl].uv.x *= 2.0
    rn, zt = prof[-1]
    if cap == "cork":
        capp = [(0.0, zt), (rn * 1.6, zt), (rn * 1.6, zt + 0.03), (0.0, zt + 0.03)]
    elif cap == "foil":
        capp = [(0.0, zt - 0.05), (rn * 1.08, zt - 0.05), (rn * 1.08, zt + 0.004), (0.0, zt + 0.004)]
    else:
        capp = [(0.0, zt - 0.006), (rn * 1.25, zt - 0.006), (rn * 1.25, zt + 0.022), (0.0, zt + 0.022)]
    _lathe(bm, capp, 14, uvl, 3)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    me = bpy.data.meshes.new(f"Bottle_v{idx}")
    bm.to_mesh(me)
    bm.free()
    for m in (_mat_glass(GLASS[glass]), _mat_liquid(LIQUID[liquid]), _mat_label(lab),
              mats.flat(f"BCap_{cap}", {"cork": "#b48a5a", "foil": "#c9a24a", "screw": "#d8d4cc"}[cap], rough=0.3, spec=0.8)):
        me.materials.append(m)
    return me


_LIB = {}


def library():
    """Build (once per scene) the variant meshes. Returns a list of mesh datablocks."""
    if _LIB.get("scene") is not bpy.context.scene or not _LIB.get("meshes"):
        _LIB["scene"] = bpy.context.scene
        _LIB["meshes"] = [_variant_mesh(i) for i in range(len(VARIANTS))]
    try:
        _LIB["meshes"][0].name
    except ReferenceError:
        _LIB["meshes"] = [_variant_mesh(i) for i in range(len(VARIANTS))]
    return _LIB["meshes"]


def place(k, loc, rot_z=0.0, coll=None, scale=1.0, name=None):
    """A bottle of variant k (any int) standing at loc. Label faces local -Y rotated by rot_z."""
    lib = library()
    me = lib[k % len(lib)]
    ob = bpy.data.objects.new(name or f"Bottle_{k}", me)
    ob.location = loc
    ob.rotation_euler = (0, 0, rot_z)
    ob.scale = (scale, scale, scale)
    (coll or bpy.context.scene.collection).objects.link(ob)
    return ob


def height(k):
    return SHAPES[VARIANTS[k % len(VARIANTS)][0]][0][-1][1]
