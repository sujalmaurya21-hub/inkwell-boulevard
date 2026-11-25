# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Mr Miro
"""Mesh helpers (bmesh based, no operators -> fast and deterministic)."""
import math

import bmesh
import bpy
from mathutils import Matrix, Vector

_coll = None


def collection(name="Set"):
    global _coll
    c = bpy.data.collections.get(name)
    if c is None:
        c = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(c)
    _coll = c
    return c


def _link(ob, coll=None):
    (coll or _coll or bpy.context.scene.collection).objects.link(ob)
    return ob


def obj_from_bm(name, bm, mat=None, smooth=False, coll=None):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    if smooth:
        me.shade_smooth()
    ob = bpy.data.objects.new(name, me)
    if mat is not None:
        mats = mat if isinstance(mat, (list, tuple)) else [mat]
        for m in mats:
            me.materials.append(m)
    return _link(ob, coll)


def box(name, size, loc=(0, 0, 0), mat=None, rot=(0, 0, 0), bevel=0.0, segs=2, origin="center", coll=None):
    """size (x,y,z). origin 'center' or 'bottom' (loc is the bottom centre)."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    if origin == "bottom":
        bmesh.ops.translate(bm, vec=Vector((0, 0, size[2] / 2)), verts=bm.verts)
    if bevel > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=segs, affect="EDGES", profile=0.5)
    ob = obj_from_bm(name, bm, mat, smooth=bevel > 0, coll=coll)
    ob.location = loc
    ob.rotation_euler = rot
    return ob


def cyl(name, r, h, loc=(0, 0, 0), mat=None, rot=(0, 0, 0), segs=24, r2=None, cap=True, origin="bottom", coll=None,
        smooth=True):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=cap, cap_tris=False, segments=segs, radius1=r, radius2=r if r2 is None else r2,
                          depth=h)
    if origin == "bottom":
        bmesh.ops.translate(bm, vec=Vector((0, 0, h / 2)), verts=bm.verts)
    ob = obj_from_bm(name, bm, mat, smooth=smooth, coll=coll)
    ob.location = loc
    ob.rotation_euler = rot
    return ob


def sphere(name, r, loc=(0, 0, 0), mat=None, scale=(1, 1, 1), segs=32, rings=16, coll=None):
    bm = bmesh.new()
    bm.loops.layers.uv.new("UVMap")
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=r, calc_uvs=True)
    ob = obj_from_bm(name, bm, mat, smooth=True, coll=coll)
    ob.location = loc
    ob.scale = scale
    return ob


def plane(name, sx, sy, loc=(0, 0, 0), mat=None, rot=(0, 0, 0), coll=None, subdiv=0):
    bm = bmesh.new()
    bm.loops.layers.uv.new("UVMap")
    bmesh.ops.create_grid(bm, x_segments=max(1, subdiv), y_segments=max(1, subdiv), size=0.5, calc_uvs=True)
    bmesh.ops.scale(bm, vec=Vector((sx, sy, 1)), verts=bm.verts)
    ob = obj_from_bm(name, bm, mat, coll=coll)
    ob.location = loc
    ob.rotation_euler = rot
    return ob


def tube(name, pts, r, mat=None, coll=None, res=6, bevel_res=4, taper=None, cyclic=False):
    """A curve with a round bevel through world points (used for limbs, rails, wires, trunks)."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.resolution_u = res
    cu.bevel_depth = r
    cu.bevel_resolution = bevel_res
    cu.use_fill_caps = True
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(len(pts) - 1)
    for bp, p in zip(sp.bezier_points, pts):
        bp.co = p
        bp.handle_left_type = bp.handle_right_type = "AUTO"
    sp.use_cyclic_u = cyclic
    if taper:
        for bp, rr in zip(sp.bezier_points, taper):
            bp.radius = rr
    ob = bpy.data.objects.new(name, cu)
    if mat is not None:
        cu.materials.append(mat)
    return _link(ob, coll)


def set_tube(ob, pts, radii=None):
    sp = ob.data.splines[0]
    for i, (bp, p) in enumerate(zip(sp.bezier_points, pts)):
        bp.co = p
        if radii:
            bp.radius = radii[i]


def text(name, body, size=0.3, loc=(0, 0, 0), rot=(math.pi / 2, 0, 0), mat=None, extrude=0.0, align="CENTER",
         font=None, coll=None, bevel=0.0):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = body
    cu.size = size
    cu.align_x = align
    cu.align_y = "CENTER"
    cu.extrude = extrude
    cu.bevel_depth = bevel
    if font:
        cu.font = font
    ob = bpy.data.objects.new(name, cu)
    ob.location = loc
    ob.rotation_euler = rot
    if mat is not None:
        cu.materials.append(mat)
    return _link(ob, coll)


def load_font(path):
    try:
        return bpy.data.fonts.load(path, check_existing=True)
    except Exception:
        return None


def add_outline(ob, thickness, mat):
    """Inverted hull: solidify outward with flipped normals, drawn with a back-face-culled ink material."""
    ob.data.materials.append(mat)
    mod = ob.modifiers.new("Outline", "SOLIDIFY")
    mod.thickness = -thickness
    mod.offset = -1.0
    mod.use_flip_normals = True
    mod.use_rim = False
    mod.material_offset = len(ob.data.materials) - 1
    mod.use_quality_normals = True
    return mod


def parent(child, par, keep=False):
    child.parent = par
    if not keep:
        child.matrix_parent_inverse = Matrix.Identity(4)


def empty(name, loc=(0, 0, 0), coll=None):
    ob = bpy.data.objects.new(name, None)
    ob.location = loc
    return _link(ob, coll)


def instance(src, name, loc, rot=(0, 0, 0), scale=(1, 1, 1), coll=None):
    """Linked duplicate (shares mesh data)."""
    ob = bpy.data.objects.new(name, src.data)
    ob.location = loc
    ob.rotation_euler = rot
    ob.scale = scale
    for m in src.modifiers:
        if m.type == "SOLIDIFY":
            mm = ob.modifiers.new(m.name, "SOLIDIFY")
            for a in ("thickness", "offset", "use_flip_normals", "use_rim", "material_offset", "use_quality_normals"):
                setattr(mm, a, getattr(m, a))
    return _link(ob, coll)
