# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Mr Miro
"""Hand props and set pieces for Short 07. Hand props have their GRIP POINT at the origin so they sit in the dot hand."""
import math
import os

import bmesh
import bpy
from mathutils import Matrix, Vector

import char
import geo
import kit
import mats

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
TEX = os.path.join(ROOT, "assets", "tex")


def phone(name, screen="phone_off", coll=None, scale=1.0):
    """Phone held in the hand; screen faces local -Y. Returns (root, screen image node)."""
    root = geo.empty(name, (0, 0, 0), coll)
    s = scale
    body = geo.box(f"{name}_body", (0.075 * s, 0.012 * s, 0.155 * s), (0, 0, 0.05 * s),
                   mats.flat("PhoneBody", "#1c1a22", rough=0.3), bevel=0.008 * s, coll=coll)
    geo.add_outline(body, 0.004 * s, mats.outline_mat())
    img = bpy.data.images.load(os.path.join(TEX, screen + ".png"), check_existing=True)
    m = bpy.data.materials.new(f"{name}_screen")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    tc = nt.nodes.new("ShaderNodeTexCoord")
    it = nt.nodes.new("ShaderNodeTexImage")
    it.image = img
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = 0.82
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(tc.outputs["UV"], it.inputs["Vector"])
    nt.links.new(it.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs[0], o.inputs["Surface"])
    scr = geo.plane(f"{name}_scr", 0.066 * s, 0.143 * s, loc=(0, -0.0085 * s, 0.05 * s), mat=m, rot=(math.pi / 2, 0, 0),
                    coll=coll)
    for p in (body, scr):
        p.parent = root
    return root, it


def set_screen(node, screen):
    node.image = bpy.data.images.load(os.path.join(TEX, screen + ".png"), check_existing=True)


def _bill_mat():
    path = os.path.join(TEX, "bill.png")
    if os.path.exists(path):
        return mats.image_mat("BillPrint", bpy.data.images.load(path, check_existing=True), rough=0.75, alpha=False)
    return mats.flat("Cash", "#7cc47a", rough=0.7)


def cash_stack(name, coll=None, n=10):
    """A bundle of our invented notes: printed top, slightly fanned edges, a paper band."""
    root = geo.empty(name, (0, 0, 0), coll)
    edge = mats.flat("CashEdge", "#cfe3c2", rough=0.8)
    band = mats.flat("CashBand", "#f2e6c4", rough=0.6)
    ps = []
    for i in range(n):
        ps.append(geo.box(f"{name}_e{i}", (0.16, 0.07, 0.0045), (0.002 * math.sin(i * 1.7), 0.0015 * math.cos(i * 2.3), 0.0025 + 0.005 * i),
                          edge if i < n - 1 else _bill_mat(), rot=(0, 0, 0.015 * math.sin(i * 3.1)), coll=coll))
    ps.append(geo.box(f"{name}_band", (0.03, 0.074, 0.005 * n + 0.003), (0, 0, 0.0025 * n), band, coll=coll))
    geo.add_outline(ps[-2], 0.002, mats.outline_mat())
    for p in ps:
        p.parent = root
    return root


def bill(name, coll=None):
    b = geo.box(name, (0.16, 0.07, 0.003), (0, 0, 0), _bill_mat(), coll=coll)
    geo.add_outline(b, 0.0025, mats.outline_mat())
    return b


def cocktail(name, color="#ff8a3d", coll=None):
    """Glass with a drink and a paper umbrella; grip at the stem."""
    root = geo.empty(name, (0, 0, 0), coll)
    glass = mats.flat("Glass", "#e9f6fb", rough=0.05, alpha=0.45)
    drink = mats.flat(f"Drink_{color}", color, rough=0.2)
    ps = [geo.cyl(f"{name}_stem", 0.008, 0.08, (0, 0, -0.04), glass, segs=8, coll=coll),
          geo.cyl(f"{name}_foot", 0.035, 0.006, (0, 0, -0.045), glass, segs=16, coll=coll),
          geo.cyl(f"{name}_bowl", 0.012, 0.09, (0, 0, 0.04), glass, r2=0.06, segs=20, coll=coll),
          geo.cyl(f"{name}_liq", 0.012, 0.07, (0, 0, 0.042), drink, r2=0.052, segs=20, coll=coll)]
    um = geo.cyl(f"{name}_umb", 0.045, 0.02, (0.03, 0, 0.15), mats.flat("UmbPaper", "#ff5c8a", rough=0.7), r2=0.002,
                 segs=12, coll=coll)
    stick = geo.cyl(f"{name}_stick", 0.003, 0.09, (0.02, 0, 0.07), mats.flat("Stick", "#e9d6a8"), segs=6, coll=coll,
                    rot=(0, 0.25, 0))
    for p in ps + [um, stick]:
        p.parent = root
    return root


def stool(name, loc, coll=None, h=0.72):
    x, y, z = loc
    m = mats.flat("StoolSteel", "#c9ccd3", rough=0.3, metal=0.9)
    geo.cyl(f"{name}_post", 0.03, h, (x, y, z), m, segs=10, coll=coll)
    geo.cyl(f"{name}_base", 0.18, 0.03, (x, y, z), m, segs=20, coll=coll)
    geo.cyl(f"{name}_ring", 0.16, 0.02, (x, y, z + 0.3), m, segs=20, coll=coll)
    geo.cyl(f"{name}_seat", 0.2, 0.08, (x, y, z + h), mats.painted("StoolSeat", "#ff6f91", var=0.05), segs=24, coll=coll)


def lounger(name, loc, yaw=0.0, coll=None, color="#5ec8c0"):
    root = geo.empty(name, loc, coll)
    frame = mats.flat("LoungerFrame", "#f4f1ea", rough=0.4)
    pad = mats.painted(f"Lounge_{color}", color, var=0.05)
    ps = [geo.box(f"{name}_seat", (0.7, 1.2, 0.08), (0, -0.15, 0.36), pad, bevel=0.03, coll=coll),
          geo.box(f"{name}_back", (0.7, 0.7, 0.08), (0, 0.65, 0.62), pad, bevel=0.03, rot=(-0.85, 0, 0), coll=coll)]
    for sx in (-1, 1):
        for sy in (-0.7, 0.6):
            ps.append(geo.box(f"{name}_leg{sx}{sy}", (0.05, 0.05, 0.32), (sx * 0.3, sy, 0.16), frame, coll=coll))
    for p in ps:
        p.parent = root
    root.rotation_euler = (0, 0, yaw)
    return root


def side_table(name, loc, coll=None):
    x, y, z = loc
    m = mats.painted("TableEnamel", "#cfd8d6", var=0.06, rough=0.55)      # (white #f4f1ea blew out under the pool light)
    geo.cyl(f"{name}_top", 0.28, 0.04, (x, y, z + 0.5), m, segs=24, coll=coll)
    geo.cyl(f"{name}_leg", 0.03, 0.5, (x, y, z), m, segs=8, coll=coll)
    geo.cyl(f"{name}_foot", 0.2, 0.02, (x, y, z), m, segs=16, coll=coll)


def steam_puff(name, coll=None):
    m = char.toon_flat("Steam", "#ffffff", shade_mult=0.85, gloss=0.2)
    p = geo.sphere(name, 0.08, mat=m, coll=coll, segs=16, rings=8)
    geo.add_outline(p, 0.006, mats.outline_mat())
    return p


def police_car(name, loc, yaw=0.0, coll=None):
    """Generic patrol car: white with a navy door band and a light bar. No lettering, badge, crest or number."""
    root = kit.car(name, loc, yaw, "#f6f6f2", "sedan", coll, plate="CRZ 001")
    band = mats.flat("PoliceBand", "#1f2b55", rough=0.35, coat=0.5)
    for sy in (-1, 1):
        b = geo.box(f"{name}_band{sy}", (2.6, 0.02, 0.2), (0.1, sy * 0.905, 0.72), band, coll=coll)
        b.parent = root
    bar = geo.box(f"{name}_lb", (0.3, 1.3, 0.1), (-0.25, 0, 1.53), mats.flat("LBBase", "#222228"), coll=coll)
    red = geo.box(f"{name}_lbr", (0.26, 0.55, 0.09), (-0.25, 0.33, 1.6), mats.flat("LBRed", "#ff2a3a", emission="#ff2a3a",
                                                                                     estr=4.0), coll=coll)
    blue = geo.box(f"{name}_lbb", (0.26, 0.55, 0.09), (-0.25, -0.33, 1.6),
                   mats.flat("LBBlue", "#2a6bff", emission="#2a6bff", estr=4.0), coll=coll)
    for p in (bar, red, blue):
        p.parent = root
    pb = mats.flat("PushBar", "#2a2a30", rough=0.5, metal=0.5)
    for sy in (-1, 1):
        p = geo.box(f"{name}_pb{sy}", (0.06, 0.06, 0.42), (2.42, sy * 0.35, 0.6), pb, coll=coll)
        p.parent = root
    p = geo.box(f"{name}_pbx", (0.06, 0.82, 0.06), (2.42, 0, 0.78), pb, coll=coll)
    p.parent = root
    import ambient
    for nm, col, y, ph in (("R", (1.0, 0.15, 0.2), 0.33, 0.0), ("B", (0.2, 0.4, 1.0), -0.33, 3.14)):
        ld = bpy.data.lights.new(f"{name}_glow{nm}", "POINT")
        ld.color = col
        ld.energy = 60
        ld.shadow_soft_size = 0.2
        lo = bpy.data.objects.new(f"{name}_glow{nm}", ld)
        lo.location = (-0.25, y, 1.75)
        lo.parent = root
        (coll or bpy.context.scene.collection).objects.link(lo)

        def fn(f, ld=ld, ph=ph):
            ld.energy = 60 * max(0.0, math.sin(f * 0.9 + ph)) ** 2
        ambient.add(fn)
    return root


def yoga_mat(name, loc, color="#b9a5f0", yaw=0.0, coll=None):
    geo.box(name, (0.75, 1.8, 0.02), (loc[0], loc[1], loc[2] + 0.01),
            mats.pbr(f"YogaT_{color}", "rubber_tiles", tint=color, tint_amt=0.97, scale=0.4),
            rot=(0, 0, yaw), coll=coll)


def candle(name, loc, coll=None):
    x, y, z = loc
    geo.cyl(f"{name}", 0.04, 0.14, loc, mats.flat("Wax", "#fff4e0", rough=0.5), segs=12, coll=coll)
    fl = geo.sphere(f"{name}_flame", 0.018, loc=(x, y, z + 0.17), mat=mats.unlit("Flame", "#ffcf6a", 3.0), coll=coll,
                    scale=(1, 1, 1.8))
    import ambient
    ld = bpy.data.lights.new(f"{name}_light", "POINT")
    ld.energy = 2.5
    ld.color = (1.0, 0.72, 0.4)
    ld.shadow_soft_size = 0.02
    lo = bpy.data.objects.new(f"{name}_light", ld)
    lo.location = (x, y, z + 0.2)
    (coll or bpy.context.scene.collection).objects.link(lo)
    ambient.flicker(ld, base=2.5, depth=0.5, seed=x * 3.1 + y, rate=1.3)
    base = fl.matrix_basis.copy()
    sd = x * 1.7 + y

    def _flame(f, base=base, fl=fl, sd=sd):
        k = 1.0 + 0.12 * math.sin(f * 1.9 + sd) * math.sin(f * 0.7 + sd * 2)
        lean = 0.12 * math.sin(f * 0.45 + sd)
        fl.matrix_basis = base @ Matrix.Rotation(lean, 4, "Y") @ Matrix.Diagonal((1.0 / k, 1.0 / k, k, 1.0))
    ambient.add(_flame)


def toy_pistol(name, coll=None):
    """A pastel toy water pistol (obviously a toy: orange + teal, big tank). Grip at the origin, barrel along -Y."""
    root = geo.empty(name, (0, 0, 0), coll)
    o = char.toon_flat("ToyOrange", "#ff9b3d", shade_mult=0.75, gloss=0.6)
    t = char.toon_flat("ToyTeal", "#3fc8c0", shade_mult=0.75, gloss=0.6)
    ps = [geo.box(f"{name}_grip", (0.04, 0.05, 0.1), (0, 0.0, -0.02), o, bevel=0.012, coll=coll),
          geo.box(f"{name}_body", (0.05, 0.2, 0.06), (0, -0.07, 0.05), o, bevel=0.015, coll=coll),
          geo.cyl(f"{name}_tank", 0.035, 0.07, (0, -0.02, 0.08), t, segs=14, coll=coll),
          geo.cyl(f"{name}_nozzle", 0.012, 0.05, (0, -0.18, 0.05), t, rot=(math.pi / 2, 0, 0), segs=10, coll=coll, origin="center")]
    for p_ in ps:
        geo.add_outline(p_, 0.004, mats.outline_mat())
        p_.parent = root
    return root


def bandana_mask(figure, color="#ff6f91", coll=None):
    """A bandana tied over the lower face (cowboy-robber style), attached to the head; toggle with .hide_render."""
    import bmesh
    from mathutils import Matrix
    R = char.R
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=24, radius=R * 1.035)
    kill = [v for v in bm.verts if not (v.co.y < -0.15 * R and -0.6 * R < v.co.z < -0.14 * R)]
    bmesh.ops.delete(bm, geom=kill, context="VERTS")
    me = bpy.data.meshes.new(f"{figure.name}_bandana")
    bm.to_mesh(me)
    bm.free()
    me.shade_smooth()
    ob = char.mk(f"{figure.name}_bandana", me, char.toon_flat(f"Bandana_{color}", color, shade_mult=0.72, gloss=0.3,
                                                                image=None), char.HEAD_INK * 0.8, coll)
    tip = geo.box(f"{figure.name}_bandtip", (R * 0.35, R * 0.04, R * 0.35), (0, 0, 0), ob.data.materials[0], coll=coll)
    geo.add_outline(tip, char.PROP_INK, mats.outline_mat())
    figure._attach(ob, Matrix.Identity(4))
    figure._attach(tip, Matrix.Translation((0, -R * 0.95, -R * 0.62)) @ Matrix.Rotation(math.radians(45), 4, "Y"))
    return [ob, tip]


_CC0_LIB = {}


def cc0(asset, loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0, coll=None, name=None):
    """Place a CC0 model (Poly Haven glTF, imported once as a collection) as a lightweight collection instance."""
    import os
    root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "cc0", "models", asset, f"{asset}.gltf")
    if not os.path.exists(root):
        return None
    lib = _CC0_LIB.get(asset)
    try:
        stale = lib is None or lib.name not in bpy.data.collections
    except ReferenceError:
        stale = True
    if stale:
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=root)
        new = [o for o in bpy.data.objects if o not in before]
        lib = bpy.data.collections.new(f"CC0_{asset}")
        for o in new:
            for c in list(o.users_collection):
                c.objects.unlink(o)
            lib.objects.link(o)
        _CC0_LIB[asset] = lib
    e = bpy.data.objects.new(name or f"{asset}_inst", None)
    e.instance_type = "COLLECTION"
    e.instance_collection = lib
    e.location = loc
    e.rotation_euler = rot
    e.scale = (scale, scale, scale)
    (coll or bpy.context.scene.collection).objects.link(e)
    return e
