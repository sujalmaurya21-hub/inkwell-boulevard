# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Mr Miro
"""Drawn figures in a 3D world: white sphere head with projected face layers, cel-shaded bean body, line limbs with
dot hands, shoes, hair/caps/accessories, inverted-hull ink. Every part's matrix_world is set from pose() each frame
(pure function of the pose state -> deterministic).

Proportions (test, S08 f1484): head d ≈0.34-0.37 of height; body ≈0.8 head d tall, ≈0.5 wide; legs ≈1.0 head d;
limbs ≈0.05 head d wide; dot hands ≈0.1 head d; head outline ≈0.03 head d. Units: metres, head d = 0.5.
"""
import math
import os

import bmesh
import bpy
from mathutils import Euler, Matrix, Quaternion, Vector

import geo
import mats
from core import srgb

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
FACES = os.path.join(ROOT, "assets", "faces")
TEX = os.path.join(ROOT, "assets", "tex")

D = 0.5
R = D / 2
LIMB_R = 0.0155
HAND_R = 0.033
HEAD_INK = 0.021
# reference heads are wide ovals (visible white ≈ 1.33 : 1, measured over 2,000 heads), not circles: one non-uniform
# scale on the head and everything attached to it (hair, caps, curls, glasses), so hats keep fitting
HEAD_S = Matrix.Diagonal((1.12, 1.04, 0.97, 1.0))   # was 1.16 x 1.05 x 0.9: the owner found the heads too flattened
BODY_INK = 0.016
PROP_INK = 0.008
HEAD_TINT = 0.1     # how much the heads take the scene light's hue (set per time of day by lightrig.build)
TIME = 0.0          # set by anim.install every (sub)frame: drives secondary motion (curls)


def img(path):
    return bpy.data.images.load(path, check_existing=True)


_SHARED = {}


def face_file(face_dir, name):
    """A face layer PNG: <face_dir>/<name>, or the shared copy listed in <face_dir>/shared.json (the kit keeps one copy
    of layers that are byte-identical across characters, e.g. a blank extra_none.png). None when neither exists."""
    p = os.path.join(face_dir, name)
    if os.path.exists(p):
        return p
    m = os.path.join(face_dir, "shared.json")
    if os.path.exists(m):
        if m not in _SHARED:
            import json
            with open(m, encoding="utf-8") as fh:
                _SHARED[m] = json.load(fh)
        rel = _SHARED[m].get(name)
        if rel:
            return os.path.normpath(os.path.join(face_dir, rel))
    return None


# ---------------------------------------------------------------------------------------------------- materials
def _toon_tail(N, L, base_sock, shade_mult=0.74, threshold=0.33, soft=0.07, tint=0.3, gloss=0.5, hi=True):
    dif = N("ShaderNodeBsdfDiffuse")
    s2r = N("ShaderNodeShaderToRGB")
    L(dif.outputs[0], s2r.inputs[0])
    bw = N("ShaderNodeRGBToBW")
    L(s2r.outputs["Color"], bw.inputs[0])
    lum = N("ShaderNodeMath")
    lum.operation = "MAXIMUM"
    lum.inputs[1].default_value = 0.02
    L(bw.outputs[0], lum.inputs[0])
    hue = N("ShaderNodeVectorMath")
    hue.operation = "DIVIDE"
    L(s2r.outputs["Color"], hue.inputs[0])
    L(lum.outputs[0], hue.inputs[1])
    huec = N("ShaderNodeMix")
    huec.data_type = "RGBA"
    huec.inputs["Factor"].default_value = tint
    huec.inputs["A"].default_value = (1, 1, 1, 1)
    L(hue.outputs[0], huec.inputs["B"])
    band = N("ShaderNodeMapRange")
    band.interpolation_type = "SMOOTHSTEP"
    band.inputs["From Min"].default_value = threshold - soft
    band.inputs["From Max"].default_value = threshold + soft
    L(bw.outputs[0], band.inputs["Value"])
    shm = N("ShaderNodeMix")
    shm.data_type = "RGBA"
    shm.blend_type = "MULTIPLY"
    shm.inputs["Factor"].default_value = 1.0
    L(base_sock, shm.inputs["A"])
    shm.inputs["B"].default_value = (shade_mult * 0.93, shade_mult * 0.88, shade_mult * 1.06, 1)
    mx = N("ShaderNodeMix")
    mx.data_type = "RGBA"
    L(band.outputs[0], mx.inputs["Factor"])
    L(shm.outputs["Result"], mx.inputs["A"])
    L(base_sock, mx.inputs["B"])
    t = N("ShaderNodeMix")
    t.data_type = "RGBA"
    t.blend_type = "MULTIPLY"
    t.inputs["Factor"].default_value = 1.0
    L(mx.outputs["Result"], t.inputs["A"])
    L(huec.outputs["Result"], t.inputs["B"])
    col = t.outputs["Result"]
    if hi:
        lw = N("ShaderNodeLayerWeight")
        lw.inputs["Blend"].default_value = 0.5
        g = N("ShaderNodeMapRange")
        g.interpolation_type = "SMOOTHSTEP"
        g.inputs["From Min"].default_value = 0.63
        g.inputs["From Max"].default_value = 0.70
        L(lw.outputs["Facing"], g.inputs["Value"])
        g2 = N("ShaderNodeMapRange")
        g2.interpolation_type = "SMOOTHSTEP"
        g2.inputs["From Min"].default_value = 0.84
        g2.inputs["From Max"].default_value = 0.77
        L(lw.outputs["Facing"], g2.inputs["Value"])
        lit = N("ShaderNodeMapRange")
        lit.inputs["From Min"].default_value = 0.5
        lit.inputs["From Max"].default_value = 0.8
        L(bw.outputs[0], lit.inputs["Value"])
        a = N("ShaderNodeMath")
        a.operation = "MULTIPLY"
        L(g.outputs[0], a.inputs[0])
        L(g2.outputs[0], a.inputs[1])
        b = N("ShaderNodeMath")
        b.operation = "MULTIPLY"
        L(a.outputs[0], b.inputs[0])
        L(lit.outputs[0], b.inputs[1])
        c = N("ShaderNodeMath")
        c.operation = "MULTIPLY"
        c.inputs[1].default_value = gloss
        L(b.outputs[0], c.inputs[0])
        hm = N("ShaderNodeMix")
        hm.data_type = "RGBA"
        L(c.outputs[0], hm.inputs["Factor"])
        L(col, hm.inputs["A"])
        hm.inputs["B"].default_value = (1, 1, 1, 1)
        col = hm.outputs["Result"]
    return col


def _new_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    return m, nt.nodes.new, nt.links.new


def head_material(name, base="#fbf8f1", layers=("eyes", "brows", "mouth", "extra"), hair_img=None, gloss=0.75, guard=True):
    """White head + face layers projected from the front (object space) onto the front hemisphere."""
    m, N, L = _new_mat(name)
    tc = N("ShaderNodeTexCoord")
    sep = N("ShaderNodeSeparateXYZ")
    L(tc.outputs["Object"], sep.inputs[0])
    # uv = 0.5 + (x, z) / 2R
    ux = N("ShaderNodeMath")
    ux.operation = "MULTIPLY_ADD"
    ux.inputs[1].default_value = 1 / (2 * R)
    ux.inputs[2].default_value = 0.5
    L(sep.outputs["X"], ux.inputs[0])
    uz = N("ShaderNodeMath")
    uz.operation = "MULTIPLY_ADD"
    uz.inputs[1].default_value = 1 / (2 * R)
    uz.inputs[2].default_value = 0.5
    L(sep.outputs["Z"], uz.inputs[0])
    uv = N("ShaderNodeCombineXYZ")
    L(ux.outputs[0], uv.inputs["X"])
    L(uz.outputs[0], uv.inputs["Y"])
    front = N("ShaderNodeMapRange")
    front.interpolation_type = "SMOOTHSTEP"
    front.inputs["From Min"].default_value = -0.02
    front.inputs["From Max"].default_value = -0.10
    L(sep.outputs["Y"], front.inputs["Value"])
    base_rgb = N("ShaderNodeRGB")
    base_rgb.outputs[0].default_value = srgb(base)
    base_sock = base_rgb.outputs[0]
    if hair_img is not None:
        # spherical lon/lat: u = atan2(y, x)/2pi + 0.5, v = asin(z/|p|)/pi + 0.5
        ln = N("ShaderNodeVectorMath")
        ln.operation = "LENGTH"
        L(tc.outputs["Object"], ln.inputs[0])
        zn = N("ShaderNodeMath")
        zn.operation = "DIVIDE"
        L(sep.outputs["Z"], zn.inputs[0])
        L(ln.outputs["Value"], zn.inputs[1])
        asn = N("ShaderNodeMath")
        asn.operation = "ARCSINE"
        L(zn.outputs[0], asn.inputs[0])
        vv = N("ShaderNodeMath")
        vv.operation = "MULTIPLY_ADD"
        vv.inputs[1].default_value = 1 / math.pi
        vv.inputs[2].default_value = 0.5
        L(asn.outputs[0], vv.inputs[0])
        at = N("ShaderNodeMath")
        at.operation = "ARCTAN2"
        L(sep.outputs["Y"], at.inputs[0])
        L(sep.outputs["X"], at.inputs[1])
        uu = N("ShaderNodeMath")
        uu.operation = "MULTIPLY_ADD"
        uu.inputs[1].default_value = 1 / (2 * math.pi)
        uu.inputs[2].default_value = 0.5
        L(at.outputs[0], uu.inputs[0])
        huv = N("ShaderNodeCombineXYZ")
        L(uu.outputs[0], huv.inputs["X"])
        L(vv.outputs[0], huv.inputs["Y"])
        hit = N("ShaderNodeTexImage")
        hit.image = hair_img
        hit.interpolation = "Cubic"
        hit.extension = "EXTEND"
        L(huv.outputs[0], hit.inputs["Vector"])
        # face guard: front hemisphere, |x| < 0.55 R, z < 0.24 R -> no hair there
        ax = N("ShaderNodeMath")
        ax.operation = "ABSOLUTE"
        L(sep.outputs["X"], ax.inputs[0])
        gx = N("ShaderNodeMapRange")
        gx.inputs["From Min"].default_value = 0.62 * R
        gx.inputs["From Max"].default_value = 0.74 * R
        gx.inputs["To Min"].default_value = 1.0
        gx.inputs["To Max"].default_value = 0.0
        L(ax.outputs[0], gx.inputs["Value"])
        gz = N("ShaderNodeMapRange")
        gz.inputs["From Min"].default_value = 0.44 * R
        gz.inputs["From Max"].default_value = 0.52 * R
        gz.inputs["To Min"].default_value = 1.0
        gz.inputs["To Max"].default_value = 0.0
        L(sep.outputs["Z"], gz.inputs["Value"])
        gy = N("ShaderNodeMapRange")
        gy.inputs["From Min"].default_value = -0.1 * R
        gy.inputs["From Max"].default_value = -0.35 * R
        L(sep.outputs["Y"], gy.inputs["Value"])
        g1 = N("ShaderNodeMath")
        g1.operation = "MULTIPLY"
        L(gx.outputs[0], g1.inputs[0])
        L(gz.outputs[0], g1.inputs[1])
        g2 = N("ShaderNodeMath")
        g2.operation = "MULTIPLY"
        L(g1.outputs[0], g2.inputs[0])
        L(gy.outputs[0], g2.inputs[1])
        keep = N("ShaderNodeMath")
        keep.operation = "SUBTRACT"
        keep.inputs[0].default_value = 1.0
        keep.inputs[1].default_value = 0.0
        if guard:                              # library hair maps are drawn face-free: no boxy guard cut in turned views
            L(g2.outputs[0], keep.inputs[1])
        ha = N("ShaderNodeMath")
        ha.operation = "MULTIPLY"
        L(hit.outputs["Alpha"], ha.inputs[0])
        L(keep.outputs[0], ha.inputs[1])
        hm = N("ShaderNodeMix")
        hm.data_type = "RGBA"
        L(ha.outputs[0], hm.inputs["Factor"])
        L(base_sock, hm.inputs["A"])
        L(hit.outputs["Color"], hm.inputs["B"])
        base_sock = hm.outputs["Result"]
    # anger flush: a red rising from the chin (Value node "Flush", 0..1)
    fl = N("ShaderNodeValue")
    fl.name = "Flush"
    fl.outputs[0].default_value = 0.0
    fz = N("ShaderNodeMapRange")
    fz.interpolation_type = "SMOOTHSTEP"
    fz.inputs["From Min"].default_value = R * 1.2
    fz.inputs["From Max"].default_value = -R * 1.1
    L(sep.outputs["Z"], fz.inputs["Value"])
    fm = N("ShaderNodeMath")
    fm.operation = "MULTIPLY"
    L(fz.outputs[0], fm.inputs[0])
    L(fl.outputs[0], fm.inputs[1])
    fmix = N("ShaderNodeMix")
    fmix.data_type = "RGBA"
    L(fm.outputs[0], fmix.inputs["Factor"])
    L(base_sock, fmix.inputs["A"])
    fmix.inputs["B"].default_value = srgb("#ff8a8a")
    base_sock = fmix.outputs["Result"]
    shaded = _toon_tail(N, L, base_sock, shade_mult=0.86, threshold=0.3, soft=0.24, tint=HEAD_TINT, gloss=gloss)   # soft 3D ramp
    col = shaded
    nodes = {}
    for lay in layers:
        it = N("ShaderNodeTexImage")
        it.extension = "CLIP"
        it.interpolation = "Cubic"
        L(uv.outputs[0], it.inputs["Vector"])
        a = N("ShaderNodeMath")
        a.operation = "MULTIPLY"
        L(it.outputs["Alpha"], a.inputs[0])
        L(front.outputs[0], a.inputs[1])
        mx = N("ShaderNodeMix")
        mx.data_type = "RGBA"
        L(a.outputs[0], mx.inputs["Factor"])
        L(col, mx.inputs["A"])
        L(it.outputs["Color"], mx.inputs["B"])
        col = mx.outputs["Result"]
        nodes[lay] = it
    em = N("ShaderNodeEmission")
    L(col, em.inputs["Color"])
    o = N("ShaderNodeOutputMaterial")
    L(em.outputs[0], o.inputs["Surface"])
    return m, nodes


def body_material(name, base, front_img=None, print_img=None, print_scale=2.0, size=(1, 1, 1), shade_mult=0.74,
                  fabric=None, fabric_scale=0.14, fabric_amt=0.3):
    """Cel-shaded clothing: an all-over print (box projected) + a front detail layer (projected from the front)."""
    m, N, L = _new_mat(name)
    tc = N("ShaderNodeTexCoord")
    if print_img is not None:
        mp = N("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (print_scale, print_scale, print_scale)
        L(tc.outputs["Object"], mp.inputs["Vector"])
        it = N("ShaderNodeTexImage")
        it.image = print_img
        it.projection = "BOX"
        it.projection_blend = 0.3
        L(mp.outputs[0], it.inputs["Vector"])
        col = it.outputs["Color"]
    else:
        rgb = N("ShaderNodeRGB")
        rgb.outputs[0].default_value = srgb(base)
        col = rgb.outputs[0]
    if front_img is not None:
        sep = N("ShaderNodeSeparateXYZ")
        L(tc.outputs["Object"], sep.inputs[0])
        ux = N("ShaderNodeMath")
        ux.operation = "MULTIPLY_ADD"
        ux.inputs[1].default_value = 1 / (2 * size[0])
        ux.inputs[2].default_value = 0.5
        L(sep.outputs["X"], ux.inputs[0])
        uz = N("ShaderNodeMath")
        uz.operation = "MULTIPLY_ADD"
        uz.inputs[1].default_value = 1 / (2 * size[2])
        uz.inputs[2].default_value = 0.5
        L(sep.outputs["Z"], uz.inputs[0])
        uv = N("ShaderNodeCombineXYZ")
        L(ux.outputs[0], uv.inputs["X"])
        L(uz.outputs[0], uv.inputs["Y"])
        fi = N("ShaderNodeTexImage")
        fi.image = front_img
        fi.extension = "CLIP"
        L(uv.outputs[0], fi.inputs["Vector"])
        front = N("ShaderNodeMapRange")
        front.interpolation_type = "SMOOTHSTEP"
        front.inputs["From Min"].default_value = 0.0
        front.inputs["From Max"].default_value = -0.35 * size[1]
        L(sep.outputs["Y"], front.inputs["Value"])
        a = N("ShaderNodeMath")
        a.operation = "MULTIPLY"
        L(fi.outputs["Alpha"], a.inputs[0])
        L(front.outputs[0], a.inputs[1])
        mx = N("ShaderNodeMix")
        mx.data_type = "RGBA"
        L(a.outputs[0], mx.inputs["Factor"])
        L(col, mx.inputs["A"])
        L(fi.outputs["Color"], mx.inputs["B"])
        col = mx.outputs["Result"]
        # back/sides: shorts band continues all round (bottom 15% of the bean)
    fp = os.path.join(ROOT, "assets", "cc0", "textures", fabric or "-", "diff.jpg")
    if fabric and os.path.exists(fp):
        # real woven fabric (CC0 photo texture) as a luminance detail over the drawn clothing: weave, slub, seams
        mp2 = N("ShaderNodeMapping")
        mp2.inputs["Scale"].default_value = (1 / fabric_scale,) * 3
        L(tc.outputs["Object"], mp2.inputs["Vector"])
        ft = N("ShaderNodeTexImage")
        ft.image = bpy.data.images.load(fp, check_existing=True)
        ft.projection = "BOX"
        ft.projection_blend = 0.3
        L(mp2.outputs[0], ft.inputs["Vector"])
        fb = N("ShaderNodeRGBToBW")
        L(ft.outputs["Color"], fb.inputs[0])
        fr = N("ShaderNodeMapRange")
        fr.inputs["From Min"].default_value = 0.1
        fr.inputs["From Max"].default_value = 0.8
        fr.inputs["To Min"].default_value = 1.0 - fabric_amt
        fr.inputs["To Max"].default_value = 1.0 + fabric_amt * 0.5
        L(fb.outputs[0], fr.inputs["Value"])
        fm = N("ShaderNodeMix")
        fm.data_type = "RGBA"
        fm.blend_type = "MULTIPLY"
        fm.inputs["Factor"].default_value = 1.0
        L(col, fm.inputs["A"])
        L(fr.outputs[0], fm.inputs["B"])
        col = fm.outputs["Result"]
    out = _toon_tail(N, L, col, shade_mult=shade_mult, soft=0.18)
    em = N("ShaderNodeEmission")
    L(out, em.inputs["Color"])
    o = N("ShaderNodeOutputMaterial")
    L(em.outputs[0], o.inputs["Surface"])
    return m


def cap_material(name, color, fabric="cotton_jersey", panels=6, shade_mult=0.76):
    """A sewn cap like the reference's: real fabric weave (CC0 photo, luminance only), dark panel seams running to the
    button and a dashed stitch line either side of every seam. Object space of a shell centred on the head."""
    m, N, L = _new_mat(name)
    tc = N("ShaderNodeTexCoord")
    sep = N("ShaderNodeSeparateXYZ")
    L(tc.outputs["Object"], sep.inputs[0])
    rgb = N("ShaderNodeRGB")
    rgb.outputs[0].default_value = srgb(color)
    col = rgb.outputs[0]
    fp = os.path.join(ROOT, "assets", "cc0", "textures", fabric, "diff.jpg")
    if os.path.exists(fp):
        mp = N("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (9.0, 9.0, 9.0)
        L(tc.outputs["Object"], mp.inputs["Vector"])
        ft = N("ShaderNodeTexImage")
        ft.image = bpy.data.images.load(fp, check_existing=True)
        ft.projection = "BOX"
        ft.projection_blend = 0.3
        L(mp.outputs[0], ft.inputs["Vector"])
        fb = N("ShaderNodeRGBToBW")
        L(ft.outputs["Color"], fb.inputs[0])
        fr = N("ShaderNodeMapRange")
        fr.inputs["From Min"].default_value = 0.1
        fr.inputs["From Max"].default_value = 0.8
        fr.inputs["To Min"].default_value = 0.8
        fr.inputs["To Max"].default_value = 1.1
        L(fb.outputs[0], fr.inputs["Value"])
        fm = N("ShaderNodeMix")
        fm.data_type = "RGBA"
        fm.blend_type = "MULTIPLY"
        fm.inputs["Factor"].default_value = 1.0
        L(col, fm.inputs["A"])
        L(fr.outputs[0], fm.inputs["B"])
        col = fm.outputs["Result"]
    # panel coordinate: k = frac(atan2(y, x) * panels / 2pi)
    at = N("ShaderNodeMath")
    at.operation = "ARCTAN2"
    L(sep.outputs["Y"], at.inputs[0])
    L(sep.outputs["X"], at.inputs[1])
    pk = N("ShaderNodeMath")
    pk.operation = "MULTIPLY"
    pk.inputs[1].default_value = panels / (2 * math.pi)
    L(at.outputs[0], pk.inputs[0])
    fr_ = N("ShaderNodeMath")
    fr_.operation = "FRACT"
    L(pk.outputs[0], fr_.inputs[0])
    # distance to the nearest seam (0 at a seam, 0.5 mid-panel)
    d1 = N("ShaderNodeMath")
    d1.operation = "SUBTRACT"
    d1.inputs[1].default_value = 0.5
    L(fr_.outputs[0], d1.inputs[0])
    d2 = N("ShaderNodeMath")
    d2.operation = "ABSOLUTE"
    L(d1.outputs[0], d2.inputs[0])
    dist = N("ShaderNodeMath")
    dist.operation = "SUBTRACT"
    dist.inputs[0].default_value = 0.5
    L(d2.outputs[0], dist.inputs[1])
    seam = N("ShaderNodeMapRange")
    seam.inputs["From Min"].default_value = 0.012
    seam.inputs["From Max"].default_value = 0.03
    seam.inputs["To Min"].default_value = 1.0
    seam.inputs["To Max"].default_value = 0.0
    L(dist.outputs[0], seam.inputs["Value"])
    # stitches: a thin band at dist ~ 0.07, dashed along the height
    sb = N("ShaderNodeMath")
    sb.operation = "SUBTRACT"
    sb.inputs[1].default_value = 0.075
    L(dist.outputs[0], sb.inputs[0])
    sb2 = N("ShaderNodeMath")
    sb2.operation = "ABSOLUTE"
    L(sb.outputs[0], sb2.inputs[0])
    band = N("ShaderNodeMapRange")
    band.inputs["From Min"].default_value = 0.006
    band.inputs["From Max"].default_value = 0.014
    band.inputs["To Min"].default_value = 1.0
    band.inputs["To Max"].default_value = 0.0
    L(sb2.outputs[0], band.inputs["Value"])
    dz = N("ShaderNodeMath")
    dz.operation = "MULTIPLY"
    dz.inputs[1].default_value = 220.0
    L(sep.outputs["Z"], dz.inputs[0])
    ds = N("ShaderNodeMath")
    ds.operation = "SINE"
    L(dz.outputs[0], ds.inputs[0])
    dash = N("ShaderNodeMath")
    dash.operation = "GREATER_THAN"
    dash.inputs[1].default_value = 0.0
    L(ds.outputs[0], dash.inputs[0])
    st = N("ShaderNodeMath")
    st.operation = "MULTIPLY"
    L(band.outputs[0], st.inputs[0])
    L(dash.outputs[0], st.inputs[1])
    dark = N("ShaderNodeMix")
    dark.data_type = "RGBA"
    L(seam.outputs[0], dark.inputs["Factor"])
    L(col, dark.inputs["A"])
    mul = N("ShaderNodeMix")
    mul.data_type = "RGBA"
    mul.blend_type = "MULTIPLY"
    mul.inputs["Factor"].default_value = 1.0
    L(col, mul.inputs["A"])
    mul.inputs["B"].default_value = (0.45, 0.42, 0.45, 1.0)
    L(mul.outputs["Result"], dark.inputs["B"])
    col = dark.outputs["Result"]
    lite = N("ShaderNodeMix")
    lite.data_type = "RGBA"
    L(st.outputs[0], lite.inputs["Factor"])
    L(col, lite.inputs["A"])
    lite.inputs["B"].default_value = (0.95, 0.93, 0.88, 1.0)
    col = lite.outputs["Result"]
    out = _toon_tail(N, L, col, shade_mult=shade_mult, soft=0.18, gloss=0.35)
    em = N("ShaderNodeEmission")
    L(out, em.inputs["Color"])
    o = N("ShaderNodeOutputMaterial")
    L(em.outputs[0], o.inputs["Surface"])
    return m


def toon_flat(name, color, shade_mult=0.72, gloss=0.5, image=None, img_scale=1.0):
    m, N, L = _new_mat(name)
    if image is not None:
        tc = N("ShaderNodeTexCoord")
        mp = N("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (img_scale,) * 3
        L(tc.outputs["Object"], mp.inputs["Vector"])
        it = N("ShaderNodeTexImage")
        it.image = image
        it.projection = "BOX"
        it.projection_blend = 0.4
        L(mp.outputs[0], it.inputs["Vector"])
        base = it.outputs["Color"]
    else:
        rgb = N("ShaderNodeRGB")
        rgb.outputs[0].default_value = srgb(color)
        base = rgb.outputs[0]
    col = _toon_tail(N, L, base, shade_mult=shade_mult, gloss=gloss)
    em = N("ShaderNodeEmission")
    L(col, em.inputs["Color"])
    o = N("ShaderNodeOutputMaterial")
    L(em.outputs[0], o.inputs["Surface"])
    return m


# ---------------------------------------------------------------------------------------------------- meshes
def bean_mesh(name, w, h, d, top=0.85, bottom=1.0, flat_bottom=0.3, segs=32, rings=20):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=1.0)
    for v in bm.verts:
        z = v.co.z
        k = top + (bottom - top) * (1 - (z + 1) / 2) ** 1.2 if z > -0.2 else bottom
        if z < -0.55:
            z = -0.55 + (z + 0.55) * (1 - flat_bottom)
        v.co = Vector((v.co.x * w / 2 * k, v.co.y * d / 2 * k, z * h / 2))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.shade_smooth()
    return me


def half_disc_mesh(name, r, depth, cut=0.0, segs=40):
    """A solid half-disc (cap brim): a closed cylinder bisected at y = cut, the cut filled (y < cut is kept)."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r, radius2=r, depth=depth)
    geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
    res = bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, cut, 0), plane_no=(0, 1, 0), clear_outer=True)
    edges = [e for e in res["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
    bmesh.ops.holes_fill(bm, edges=bm.edges, sides=0)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


def shell_mesh(name, r, keep):
    """Sphere shell keeping vertices where keep(co_unit) is True (for hair caps)."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=24, radius=r)
    kill = [v for v in bm.verts if not keep(v.co / r)]
    bmesh.ops.delete(bm, geom=kill, context="VERTS")
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.shade_smooth()
    return me


def mk(name, me, mat, ink=None, coll=None):
    ob = bpy.data.objects.new(name, me)
    if mat is not None:
        me.materials.append(mat)
    (coll or bpy.context.scene.collection).objects.link(ob)
    if ink:
        geo.add_outline(ob, ink, mats.outline_mat())
    return ob


# ---------------------------------------------------------------------------------------------------- the figure
def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


class Figure:
    """One character. Build once, then call pose(**state) every frame."""

    def __init__(self, name, spec, coll=None):
        self.name = name
        self.spec = spec
        self.coll = coll or geo.collection("Cast")
        s = spec
        self.leg = s.get("leg", 0.46)
        self.bw, self.bh, self.bd = s.get("body", (0.27, 0.40, 0.22))
        self.parts = {}
        self.props = {}
        C = self.coll
        # head
        hpath = os.path.join(FACES, s.get("face", "extra"), "hair.png")
        himg = img(hpath) if s.get("hair") == "map" and os.path.exists(hpath) else None
        hm, self.face_nodes = head_material(f"{name}_head", s.get("skin", "#fbf8f1"), hair_img=himg, gloss=s.get("head_gloss", 0.75),
                                                    guard=s.get("hair_guard", True))
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=28, radius=R)
        me = bpy.data.meshes.new(f"{name}_head")
        bm.to_mesh(me)
        bm.free()
        me.shade_smooth()
        self.head = mk(f"{name}_head", me, hm, HEAD_INK, C)
        self.face_dir = os.path.join(FACES, s.get("face", "extra"))
        # body
        fimg = img(os.path.join(TEX, s["front"])) if s.get("front") else None
        pimg = img(os.path.join(TEX, s["print"])) if s.get("print") else None
        bmat = body_material(f"{name}_body", s.get("color", "#cccccc"), fimg, pimg, s.get("print_scale", 2.0),
                             (self.bw / 2, self.bd / 2, self.bh / 2), s.get("shade_mult", 0.74),
                             fabric=s.get("fabric"), fabric_scale=s.get("fabric_scale", 0.14))
        self.body = mk(f"{name}_body", bean_mesh(f"{name}_body", self.bw, self.bh, self.bd, s.get("top", 0.86),
                                                 s.get("bottom", 1.0)), bmat, BODY_INK, C)
        ink = mats.ink("LimbInk")
        self.limbs = {}
        for k in ("armL", "armR", "legL", "legR"):
            self.limbs[k] = geo.tube(f"{name}_{k}", [(0, 0, 0), (0, 0, 0.1), (0, 0, 0.2)], LIMB_R, ink, C, res=8)
        self.hands = {k: geo.sphere(f"{name}_hand{k}", HAND_R, mat=ink, coll=C, segs=16, rings=8) for k in "LR"}
        shoe_mat = toon_flat(f"{name}_shoe", s.get("shoes", "#f4f2ee"), shade_mult=0.78)
        self.shoes = {}
        for k in "LR":
            sm = bean_mesh(f"{name}_shoe{k}", 0.075, 0.05, 0.13, top=0.9, bottom=1.0, flat_bottom=0.6, segs=20, rings=12)
            # bean is built on (x=w, y=d, z=h): long axis must be y (forward) -> d=0.13
            self.shoes[k] = mk(f"{name}_shoe{k}", sm, shoe_mat, PROP_INK, C)
        # two-tone soles: a flatter, slightly wider copy under each shoe
        dark = sum(srgb(s.get("shoes", "#f4f2ee"))[:3]) < 0.6
        sole_mat = toon_flat(f"{name}_sole", s.get("sole", "#f3efe6" if dark else "#c9b9a2"), shade_mult=0.8)
        self.soles = {}
        self._shoe_hb = -min(v.co.z for v in self.shoes["L"].data.vertices)
        for k in "LR":
            sm = bean_mesh(f"{name}_sole{k}", 0.075, 0.05, 0.13, top=1.0, bottom=1.0, flat_bottom=0.8, segs=20, rings=10)
            self.soles[k] = mk(f"{name}_sole{k}", sm, sole_mat, PROP_INK * 0.7, C)
        # wrist accessories (watches, bangles) follow the forearm
        self.wrist = []
        for side, items in (s.get("wrist") or {}).items():
            for i, kind in enumerate(items):
                col = {"watch": "#e2b84a", "watch_black": "#2a2530", "bangle_gold": "#f0c14a", "bangle_pink": "#ff5f8f",
                       "band": "#3fb7a8"}.get(kind, "#e2b84a")
                ring = geo.tube(f"{name}_wr{side}{i}", [(0.024 * math.cos(a), 0.024 * math.sin(a), 0)
                                                        for a in [j / 14 * 2 * math.pi for j in range(14)]],
                                0.0075 if kind.startswith("bangle") else 0.0095,
                                toon_flat(f"{name}_wrm{kind}", col, shade_mult=0.75, gloss=0.9), C, cyclic=True)
                self.wrist.append((ring, side, 0.045 + 0.02 * i))
                if kind.startswith("watch"):
                    face = geo.cyl(f"{name}_wf{side}{i}", 0.017, 0.008, mat=toon_flat(f"{name}_wfm", "#f6f3ec", shade_mult=0.8),
                                   coll=C, origin="center", segs=16)
                    geo.add_outline(face, PROP_INK * 0.6, mats.outline_mat())
                    self.wrist.append((face, side, -(0.045 + 0.02 * i)))     # negative = the dial on the ring
        self.acc = []          # (object, local matrix relative to head or body, attach)
        self.pov_scale = 1.0   # < 1 in POV shots: thinner limbs and hands near the lens
        self.idle_amt = 1.0    # automatic acting layer strength (0 = off)
        self._seed = sum(map(ord, name)) % 97
        self.arm_pts = {}
        self._build_hair_and_hats()
        if s.get("parts"):                 # library characters only (engine/libparts.py); the core cast has no parts
            import libparts
            libparts.build(self)
        self.flush_node = self.head.data.materials[0].node_tree.nodes.get("Flush")
        self.expr = dict(eyes="open", brows="neutral", mouth="smirk", extra=s.get("extra", "none"))
        self.set_face(**self.expr)

    @classmethod
    def from_library(cls, lib_id, name=None, coll=None):
        """A library character (library/cast/<id>.json), built with the same family as the core cast."""
        import library
        meta = None if os.path.exists(os.path.join(library.CAST_DIR, lib_id + ".json")) else library.core_meta(lib_id)
        if meta is not None and lib_id in CAST:          # the core cast (Ray, Nova, the Clerk, the Cop, extra1-3)
            fig = cls(name or lib_id, dict(CAST[lib_id], lib=meta), coll)
        else:
            fig = cls(name or lib_id, library.spec(lib_id), coll)
        ex = fig.spec.get("lib", {}).get("expression")
        if ex:
            fig.set_face(**ex)
        return fig

    # ------------------------------------------------------------------ accessories
    def _attach(self, ob, M, to="head"):
        self.acc.append((ob, M, to))

    def _build_hair_and_hats(self):
        s, C, n = self.spec, self.coll, self.name
        hair = s.get("hair")
        hcol = s.get("hair_color", "#3a2418")
        if hair:
            hmat = toon_flat(f"{n}_hair", hcol, shade_mult=0.82, gloss=0.12,
                             image=img(os.path.join(TEX, s["hair_tex"])) if s.get("hair_tex") else None,
                             img_scale=s.get("hair_tex_scale", 3.0))
        if hair == "short":
            # short hair visible below a cap: sides + back + nape + sideburn line; forehead free
            def keep(c):
                # a short crop: a band under the cap line all round, down to the nape at the back; ears/face free
                if c.y < -0.2:
                    return 0.2 < c.z and abs(c.x) > 0.75          # temples just under the cap at the front corners
                if c.y < 0.35:
                    return c.z > 0.05                              # sides: above the ear only
                return c.z > -0.42                                 # back: down to the nape
            ob = mk(f"{n}_hair", shell_mesh(f"{n}_hair", R * 1.035, keep), hmat, HEAD_INK * 0.8, C)
            self._attach(ob, Matrix.Identity(4))
        elif hair == "curls":
            # big curls worn down: a back mass + clumps of curls around the sides/back, hanging to the shoulders
            def keep(c):
                if c.z < -0.55:
                    return False
                return not (c.y < -0.25 and c.z < 0.58)
            shell = mk(f"{n}_hairshell", shell_mesh(f"{n}_hairshell", R * 1.04, keep), hmat, HEAD_INK * 0.8, C)
            self._attach(shell, Matrix.Identity(4))
            import random
            rnd = random.Random(11)
            k = 0

            def curl(x, y, z, rr, dangle=None, ph=0.0):
                nonlocal k
                c = geo.sphere(f"{n}_curl{k}", rr, mat=hmat, coll=C, segs=16, rings=10)
                geo.add_outline(c, HEAD_INK * 0.7, mats.outline_mat())
                self._attach(c, Matrix.Translation((x, y, z)), to="head" if dangle is None else ("dangle", dangle, ph))
                k += 1
            # curls sitting on the head (top, sides, back) - the face stays free
            for lat in (22, 2, -18):
                cnt = {22: 10, 2: 11, -18: 10}[lat]
                for i in range(cnt):
                    lon = math.radians(-135 + 270 * (i + 0.5) / cnt) + rnd.uniform(-0.06, 0.06)  # 0 = back
                    la = math.radians(lat + rnd.uniform(-4, 4))
                    x = math.sin(lon) * math.cos(la) * R * 1.04
                    y = math.cos(lon) * math.cos(la) * R * 1.04
                    z = math.sin(la) * R * 1.04
                    if y < -0.3 * R and z < 0.55 * R:
                        continue
                    curl(x, y, z, R * rnd.uniform(0.2, 0.26))
            # ringlets falling to the shoulders on both sides and the back
            for lon_deg in (-74, -50, -25, 0, 25, 50, 74):
                lon = math.radians(lon_deg)
                for j in range(4):
                    rad = R * (1.14 + 0.05 * j)
                    z = -R * (0.25 + 0.33 * j)
                    x = math.sin(lon) * rad + rnd.uniform(-0.02, 0.02) * R
                    y = math.cos(lon) * rad * 0.85 + R * 0.17
                    curl(x, y, z, R * (0.25 - 0.015 * j) * rnd.uniform(0.9, 1.1), dangle=j, ph=lon * 2.3 + j * 0.4)
            # fringe curls under the cap brim
            for i, x in enumerate(()):           # (bang curls removed: under the brim they read as a second pair of eyes)
                c = geo.sphere(f"{n}_fringe{i}", R * 0.16, mat=hmat, coll=C, segs=16, rings=10)
                geo.add_outline(c, HEAD_INK * 0.7, mats.outline_mat())
                self._attach(c, Matrix.Translation((x * R, -0.74 * R, 0.62 * R)))
        cap = s.get("cap")
        if cap:
            cm = cap_material(f"{n}_cap", s.get("cap_color", "#f2f2f2"), fabric=s.get("cap_fabric", "cotton_jersey"))
            bmat = toon_flat(f"{n}_brim", s.get("brim_color", s.get("cap_color", "#f2f2f2")), shade_mult=0.7)
            crown = mk(f"{n}_crown", shell_mesh(f"{n}_crown", R * 1.07, lambda c: c.z > 0.42), cm, HEAD_INK, C)
            # brim: a flattened half-disc
            me = half_disc_mesh(f"{n}_brim", R * 0.72, R * 0.09, cut=R * 0.05)
            brim = mk(f"{n}_brim", me, bmat, HEAD_INK * 0.8, C)
            back = cap == "backwards"
            ang = math.pi if back else 0.0
            tilt = -0.24 if not back else 0.12          # forward brims dip a little so their top shows from the front
            self._attach(crown, Matrix.Rotation(ang, 4, "Z") @ Matrix.Rotation(tilt * 0.4, 4, "X"))
            Mb = (Matrix.Rotation(ang, 4, "Z") @ Matrix.Translation((0, -R * 0.55, R * 0.46)) @
                  Matrix.Rotation(tilt, 4, "X") @ Matrix.Diagonal((1.0, 1.15 if back else 1.05, 1.0, 1.0)))
            self._attach(brim, Mb)
            if back:
                # the snapback strap gap over the forehead (seen from the front)
                strap = geo.box(f"{n}_strap", (R * 0.42, R * 0.05, R * 0.07), mat=mats.ink("LimbInk"), coll=C)
                self._attach(strap, Matrix.Translation((0, -R * 0.88, R * 0.52)) @ Matrix.Rotation(-0.45, 4, "X"))
            button = geo.sphere(f"{n}_capbtn", R * 0.07, mat=cm, coll=C, segs=12, rings=6)
            geo.add_outline(button, PROP_INK * 0.7, mats.outline_mat())
            self._attach(button, Matrix.Translation((0, 0, R * 1.07)))
        if s.get("bald"):
            pass
        if s.get("round_glasses"):
            fm = mats.ink("LimbInk")
            for sx in (-1, 1):
                ring = geo.tube(f"{n}_glass{sx}", [(math.cos(a) * R * 0.17, 0, math.sin(a) * R * 0.17)
                                                   for a in [i / 12 * 2 * math.pi for i in range(12)]], 0.005, fm, C,
                                cyclic=True)
                self._attach(ring, Matrix.Translation((sx * R * 0.27, -R * 0.985, R * 0.03)))
                lens = geo.cyl(f"{n}_lens{sx}", R * 0.16, 0.003, mat=mats.flat("GlassLens", "#dff2ff", rough=0.05,
                                                                                    alpha=0.35), coll=C,
                               rot=(math.pi / 2, 0, 0), origin="center")
                self._attach(lens, Matrix.Translation((sx * R * 0.27, -R * 0.99, R * 0.03)) @
                             Matrix.Rotation(math.pi / 2, 4, "X"))
            br = geo.tube(f"{n}_bridge", [(-R * 0.1, 0, 0), (0, -0.01, R * 0.03), (R * 0.1, 0, 0)], 0.005, fm, C)
            self._attach(br, Matrix.Translation((0, -R * 0.99, R * 0.03)))
        if s.get("mustache_big"):
            mm = toon_flat(f"{n}_stache", s.get("hair_color", "#3a2418"), shade_mult=0.7)
            for sx in (-1, 1):
                st = geo.sphere(f"{n}_stache{sx}", R * 0.2, mat=mm, coll=C, scale=(1.25, 0.45, 0.6))
                geo.add_outline(st, PROP_INK, mats.outline_mat())
                self._attach(st, Matrix.Translation((sx * R * 0.17, -R * 0.93, -R * 0.24)) @
                             Matrix.Rotation(sx * 0.25, 4, "Y"))
        if s.get("patrol_cap"):
            pm = toon_flat(f"{n}_pcap", "#2c3a66", shade_mult=0.72, gloss=0.4)
            crown = mk(f"{n}_pcrown", shell_mesh(f"{n}_pcrown", R * 1.08, lambda c: c.z > 0.44), pm, HEAD_INK, C)
            self._attach(crown, Matrix.Identity(4))
            band = geo.cyl(f"{n}_pband", R * 0.97, R * 0.16, mat=pm, coll=C, segs=40)
            geo.add_outline(band, HEAD_INK * 0.8, mats.outline_mat())
            self._attach(band, Matrix.Translation((0, 0, R * 0.45)))
            me = half_disc_mesh(f"{n}_pbrim", R * 0.55, R * 0.05, cut=0.0)
            brim = mk(f"{n}_pbrim", me, toon_flat(f"{n}_pbrimm", "#1d2442", shade_mult=0.7), HEAD_INK * 0.8, C)
            self._attach(brim, Matrix.Translation((0, -R * 0.62, R * 0.5)) @ Matrix.Rotation(-0.18, 4, "X"))   # eyes stay visible
        bw, bh, bd = self.bw, self.bh, self.bd
        if s.get("chain"):
            gold = toon_flat(f"{n}_chain", "#f0c14a", shade_mult=0.72, gloss=0.95)
            pts = [(-0.075, -bd * 0.36, bh * 0.4), (-0.05, -bd * 0.47, bh * 0.3), (0.0, -bd * 0.51, bh * 0.25),
                   (0.05, -bd * 0.47, bh * 0.3), (0.075, -bd * 0.36, bh * 0.4)]
            ch = geo.tube(f"{n}_chainc", pts, 0.0042, gold, C)
            self._attach(ch, Matrix.Identity(4), to="body")
        if s.get("name_tag"):
            tag = geo.box(f"{n}_tag", (0.075, 0.006, 0.038), mat=toon_flat(f"{n}_tagm", "#fbfaf6", shade_mult=0.85), coll=C)
            geo.add_outline(tag, PROP_INK * 0.6, mats.outline_mat())
            strip = geo.box(f"{n}_tags", (0.075, 0.007, 0.011), mat=toon_flat(f"{n}_tagr", "#e8603a", shade_mult=0.8), coll=C)
            self._attach(tag, Matrix.Translation((bw * 0.2, -bd * 0.5, bh * 0.14)) @ Matrix.Rotation(0.12, 4, "X"), to="body")
            self._attach(strip, Matrix.Translation((bw * 0.2, -bd * 0.505, bh * 0.155)) @ Matrix.Rotation(0.12, 4, "X"),
                         to="body")
        if s.get("radio"):
            dk = toon_flat(f"{n}_radio", "#1e1f26", shade_mult=0.8, gloss=0.4)
            rb = geo.box(f"{n}_radiob", (0.04, 0.026, 0.065), mat=dk, coll=C, bevel=0.006)
            geo.add_outline(rb, PROP_INK * 0.6, mats.outline_mat())
            self._attach(rb, Matrix.Translation((-bw * 0.3, -bd * 0.42, bh * 0.3)) @ Matrix.Rotation(0.25, 4, "X"), to="body")
            ant = geo.cyl(f"{n}_radioa", 0.005, 0.05, mat=dk, coll=C, segs=8)
            self._attach(ant, Matrix.Translation((-bw * 0.3 - 0.012, -bd * 0.44, bh * 0.36)), to="body")
            cord = geo.tube(f"{n}_cord", [(-bw * 0.3, -bd * 0.4, bh * 0.27), (-bw * 0.36, -bd * 0.3, bh * 0.1),
                                          (-bw * 0.42, -bd * 0.1, -bh * 0.05)], 0.003, dk, C)
            self._attach(cord, Matrix.Identity(4), to="body")
        if s.get("belt"):
            bl = toon_flat(f"{n}_belt", "#17171d", shade_mult=0.8, gloss=0.6)
            zb = -bh * 0.3
            ring = [((bw * 0.5 * 0.99) * math.cos(a), (bd * 0.5 * 0.99) * math.sin(a), zb)
                    for a in [i / 24 * 2 * math.pi for i in range(24)]]
            belt = geo.tube(f"{n}_beltr", ring, 0.012, bl, C, cyclic=True)
            self._attach(belt, Matrix.Identity(4), to="body")
            buckle = geo.box(f"{n}_buckle", (0.035, 0.008, 0.026), mat=toon_flat(f"{n}_bk", "#c9ccd3", shade_mult=0.75, gloss=0.9),
                             coll=C)
            self._attach(buckle, Matrix.Translation((0, -bd * 0.5, zb)), to="body")
            for i, a in enumerate((-2.2, -0.95, 0.95)):
                pch = geo.box(f"{n}_pouch{i}", (0.04, 0.03, 0.045), mat=bl, coll=C, bevel=0.005)
                geo.add_outline(pch, PROP_INK * 0.5, mats.outline_mat())
                x, y = bw * 0.5 * math.sin(a), -bd * 0.5 * math.cos(a)
                self._attach(pch, Matrix.Translation((x * 1.02, y * 1.02, zb - 0.01)) @ Matrix.Rotation(-a, 4, "Z"), to="body")
        if s.get("sunglasses_on_collar"):
            gm = toon_flat(f"{n}_shades", "#ff8fa3", shade_mult=0.8, gloss=0.9)
            for sx in (-1, 1):
                lens = geo.sphere(f"{n}_shade{sx}", 0.022, mat=gm, coll=C, scale=(1.3, 0.35, 0.8))
                geo.add_outline(lens, PROP_INK * 0.6, mats.outline_mat())
                self._attach(lens, Matrix.Translation((sx * 0.026 + 0.075, -self.bd * 0.47, self.bh * 0.12)) @
                             Matrix.Rotation(0.2, 4, "Z"), to="body")

    # ------------------------------------------------------------------ face
    def set_face(self, eyes=None, brows=None, mouth=None, extra=None, look=None):
        e = self.expr
        if eyes:
            e["eyes"] = eyes
        if brows:
            e["brows"] = brows
        if mouth:
            e["mouth"] = mouth
        if extra:
            e["extra"] = extra
        for lay in ("eyes", "brows", "mouth", "extra"):
            nm = e[lay]
            if getattr(self, "_shown", {}).get(lay) == nm:
                continue
            self._shown = getattr(self, "_shown", {})
            self._shown[lay] = nm
            p = face_file(self.face_dir, f"{lay}_{nm}.png") or                 face_file(self.face_dir, f"{lay}_{'none' if lay == 'extra' else 'open'}.png")
            self.face_nodes[lay].image = img(p)

    # ------------------------------------------------------------------ pose
    def pose(self, loc=(0, 0, 0), yaw=0.0, walk=None, stride=0.30, lift=0.07, bob=0.04, swagger=1.0,
             lean=0.0, weight=0.0, head=(0.0, 0.0, 0.0), hands=None, body_roll=0.0, crouch=0.0, sit=None,
             hand_props=None, squash=0.0, legs=None, feet_z=0.06):
        """Automatic acting layer first (breathing, weight shift, accent beats), then the pose itself.
        loc: ground point under the figure; yaw: radians, 0 faces -Y (toward a camera at -Y).
        walk: phase in cycles (one cycle = two steps) or None. weight: -1..1 shifts weight onto the left/right leg.
        head: (yaw, pitch, roll) offsets. hands: {'L': spec, 'R': spec} with spec a world Vector, 'rest', 'hip',
        'up', 'wave', 'wave2', 'point', 'cross', 'phone', or ('local', (x,y,z)) in the figure's frame."""
        if self.idle_amt > 0:
            acc, hacc = self._acting(TIME)
            k = self.idle_amt
            hy, hp, hr = head
            head = (hy + k * 0.09 * acc.x, hp + k * 0.07 * acc.y, hr + k * 0.06 * acc.z)
            breath = 0.5 + 0.5 * math.sin(TIME * 0.21 + self._seed)
            squash = squash + k * 0.014 * (breath - 0.5)
            body_roll = body_roll + k * 0.035 * acc.z
            lean = lean + k * 0.035 * acc.y
            if walk is None and sit is None:
                weight = max(-1.0, min(1.0, weight + k * 0.35 * acc.x))
            self._hand_beat = (hacc * (0.045 * k)) if walk is None else None
        else:
            self._hand_beat = None
        loc = Vector(loc)
        Mroot = Matrix.Translation(loc) @ Matrix.Rotation(yaw, 4, "Z")
        hw = self.bw * 0.22          # hip half-width (leg spacing)
        legL, legR = [], []
        bounce = 0.0
        sway = 0.0
        roll = body_roll
        twist = 0.0
        armswing = 0.0
        hipz = self.leg - crouch
        feet = {}
        if walk is not None:
            ph = walk % 1.0
            for k, off in (("L", 0.0), ("R", 0.5)):
                p = (ph + off) % 1.0
                # stance 0..0.5 (foot moves back), swing 0.5..1 (foot lifts, moves forward)
                if p < 0.5:
                    t = p / 0.5
                    y = stride / 2 - stride * t          # +y is forward in figure space (we face -Y => forward=-Y)
                    z = 0.0
                else:
                    t = (p - 0.5) / 0.5
                    y = -stride / 2 + stride * ease(t)
                    z = lift * math.sin(math.pi * t)
                feet[k] = (y, z)
            bounce = -bob * 0.5 * math.cos(4 * math.pi * ph) - bob * 0.5     # lowest at contact
            sway = swagger * 0.045 * math.sin(2 * math.pi * ph)
            roll += swagger * 0.06 * math.sin(2 * math.pi * ph)
            twist = 0.12 * math.sin(2 * math.pi * ph)
            armswing = math.sin(2 * math.pi * ph)
        else:
            feet = {"L": (0.0, 0.0), "R": (0.0, 0.0)}
        # weight shift: hips move over the standing leg, the other knee bends, the body counter-tilts
        hip_shift = weight * 0.035
        roll += -weight * 0.07
        # sitting: hips drop to seat height, legs bend forward
        if sit is not None:
            hipz = sit
        Mh = Mroot @ Matrix.Translation((hip_shift + sway, 0, hipz + bounce)) @ Matrix.Rotation(twist, 4, "Z")
        Mbody = (Mh @ Matrix.Rotation(lean, 4, "X") @ Matrix.Rotation(roll, 4, "Y") @
                 Matrix.Translation((0, 0, self.bh / 2 - 0.03)) @
                 Matrix.Diagonal((1 + squash * 0.5, 1 + squash * 0.5, 1 - squash, 1)))
        self.body.matrix_world = Mbody
        neck = Mbody @ Matrix.Translation((0, 0, self.bh / 2 + R * 0.72))    # head sits into the body (no neck gap)
        hy, hp, hr = head
        Mhead = (neck @ Matrix.Rotation(-roll * 0.5, 4, "Y") @ Matrix.Rotation(hy, 4, "Z") @
                 Matrix.Rotation(hp, 4, "X") @ Matrix.Rotation(hr, 4, "Y"))
        MheadS = Mhead @ HEAD_S
        self.head.matrix_world = MheadS
        moving = 1.0 if walk is not None else 0.0
        for ob, M, to in self.acc:
            if isinstance(to, tuple):         # ("dangle", depth, phase): ringlets swing, more while walking
                _, j, ph = to
                a = 0.012 * (j + 1) * (1.0 + 1.6 * moving)
                off = Vector((a * math.sin(TIME * 0.31 + ph) + 0.6 * a * math.sin(TIME * 0.83 + ph * 2.1),
                              0.5 * a * math.sin(TIME * 0.27 + ph + 1.0), 0.004 * (j + 1) * moving * math.sin(TIME * 0.62)))
                ob.matrix_world = MheadS @ Matrix.Translation(off) @ M
            elif to in ("head", "body"):
                ob.matrix_world = (MheadS if to == "head" else Mbody) @ M
        # legs
        fwd = -1.0            # figure faces -Y
        for k, sx in (("L", -1), ("R", 1)):
            hip = Mbody @ Vector((sx * hw, 0, -self.bh / 2 + 0.05))
            fy, fz = feet[k]
            if sit is not None and legs == "cross":
                knee = Mroot @ Vector((sx * 0.26, fwd * 0.08, sit - 0.04))
                ankle = Mroot @ Vector((-sx * 0.06, fwd * 0.2, sit - 0.06))
                pts = [hip, knee, ankle]
            elif sit is not None and legs == "lounge":
                knee = Mroot @ Vector((sx * hw * 1.4, fwd * 0.24, sit + 0.22))
                ankle = Mroot @ Vector((sx * hw * 1.5, fwd * 0.5, sit + 0.02))
                pts = [hip, knee, ankle]
            elif sit is not None:
                knee = Mroot @ Vector((sx * hw * 1.2, fwd * 0.28, sit + 0.02))
                ankle = Mroot @ Vector((sx * hw * 1.2, fwd * 0.32, feet_z))
                pts = [hip, knee, ankle]
            else:
                ankle_local = Vector((sx * hw + (hip_shift + sway) * 0.3, fwd * fy, 0.055 + fz))
                if weight * sx < 0:            # this is the relaxed leg: bend at the knee, foot a bit out
                    ankle_local += Vector((sx * 0.03 * abs(weight), fwd * 0.04 * abs(weight), 0.0))
                ankle = Mroot @ ankle_local
                mid = (hip + ankle) / 2
                bend = 0.04 * (1 if fz > 0.005 else 0) + 0.03 * abs(weight) * (1 if weight * sx < 0 else 0) + crouch * 0.6
                knee = mid + (Mroot.to_3x3() @ Vector((sx * 0.004, fwd * bend, 0)))
                pts = [hip, knee, ankle]
            geo.set_tube(self.limbs["leg" + k], pts)
            # shoe: flat on the ground, toe forward (rotate slightly with the swing)
            pitch = 0.0
            if walk is not None and fz > 0.003:
                pitch = -0.35 * math.sin(math.pi * min(1, fz / lift))
            if sit is not None and legs == "lounge":
                pitch = -1.2
            if sit is not None and legs == "cross":
                pitch = 0.0
            shoe_c = ankle + Mroot.to_3x3() @ Vector((0, fwd * 0.03, -0.03))
            self.shoes[k].matrix_world = (Matrix.Translation(shoe_c) @ Matrix.Rotation(yaw, 4, "Z") @
                                          Matrix.Rotation(pitch, 4, "X"))
            hb = self._shoe_hb
            self.soles[k].matrix_world = (self.shoes[k].matrix_world @ Matrix.Translation((0, 0, -hb * 0.68)) @
                                          Matrix.Diagonal((1.07, 1.05, 0.34, 1.0)))
        # arms
        hands = hands or {}
        self.hand_world = {}
        for k, sx in (("L", -1), ("R", 1)):
            sh = Mbody @ Vector((sx * self.bw * 0.43, 0, self.bh * 0.2))
            spec = hands.get(k, "rest")
            tgt = self._hand_target(spec, sx, Mbody, Mroot, armswing * (-sx), walk is not None, Mhead)
            if isinstance(spec, str) and self._hand_beat is not None and k not in (hand_props or {}):
                hb = self._hand_beat
                tgt = tgt + Mbody.to_3x3() @ Vector((hb.x * sx, hb.y, hb.z * (1.4 if spec == "rest" else 1.0)))
            self.hand_world[k] = tgt
            pts = self._arm(sh, tgt, sx, Mbody)
            self.arm_pts[k] = pts
            geo.set_tube(self.limbs["arm" + k], pts)
            self.hands[k].matrix_world = Matrix.Translation(tgt) @ Matrix.Scale(self.pov_scale, 4)
            fore = (pts[1] - pts[2])
            fore = fore.normalized() if fore.length > 1e-5 else Vector((0, 0, 1))
            q = fore.to_track_quat("Z", "Y").to_matrix().to_4x4()
            for ob, side, d in self.wrist:
                if side != k:
                    continue
                if d >= 0:
                    ob.matrix_world = Matrix.Translation(tgt + fore * d * self.pov_scale) @ q @ Matrix.Scale(self.pov_scale, 4)
                else:        # watch dial on the outside of the wrist
                    out = (Mbody.to_3x3() @ Vector((sx, 0.0, 0.6))).normalized()
                    out = (out - fore * out.dot(fore)).normalized()
                    qd = out.to_track_quat("Z", "Y").to_matrix().to_4x4()
                    ob.matrix_world = Matrix.Translation(tgt + fore * (-d) + out * 0.024) @ qd
        # props held in hands
        for k, (ob, Mlocal) in (hand_props or {}).items():
            ob.matrix_world = Matrix.Translation(self.hand_world[k]) @ Matrix.Rotation(yaw, 4, "Z") @ Mlocal
        self.M = dict(root=Mroot, body=Mbody, head=Mhead)
        return self

    def _acting(self, t):
        """A new attitude every 12-18 frames: 5-frame out-back snap with overshoot, then a slow settle (never frozen)."""
        P = 12.0 + (self._seed % 7)
        x = t + self._seed * 3.1
        kb = math.floor(x / P)
        u = x - kb * P

        def rnd3(n, salt):
            def r(m):
                v = math.sin(n * 12.9898 + m * 78.233 + self._seed * 1.7 + salt) * 43758.5453
                return (v - math.floor(v)) * 2 - 1
            return Vector((r(1), r(2), r(3)))

        def ob(v):
            v = max(0.0, min(1.0, v))
            c1, c3 = 1.70158, 2.70158
            return 1 + c3 * (v - 1) ** 3 + c1 * (v - 1) ** 2
        e = ob(u / 5.0)
        drift = 0.12 * math.sin(u / P * math.pi)            # keeps drifting inside the hold
        a0, a1 = rnd3(kb - 1, 0.0), rnd3(kb, 0.0)
        h0, h1 = rnd3(kb - 1, 5.0), rnd3(kb, 5.0)
        acc = a0.lerp(a1, e) * (1 + drift)
        hacc = h0.lerp(h1, e)
        return acc, hacc

    def _hand_target(self, spec, sx, Mbody, Mroot, swing, walking, Mhead):
        fwd = -1.0
        if isinstance(spec, Vector):
            return spec
        if isinstance(spec, tuple) and spec and spec[0] == "local":
            return Mroot @ Vector(spec[1])
        if isinstance(spec, tuple) and spec and spec[0] == "body":
            return Mbody @ Vector(spec[1])
        if spec == "rest":
            sw = 0.11 * swing if walking else 0.0
            return Mbody @ Vector((sx * (self.bw * 0.62), fwd * sw, -self.bh * 0.45 + abs(sw) * 0.25))
        if spec == "hip":
            return Mbody @ Vector((sx * (self.bw * 0.56), fwd * 0.02, -self.bh * 0.18))
        if spec == "up":
            return Mbody @ Vector((sx * (self.bw * 0.95), fwd * 0.02, self.bh * 0.95))
        if spec == "wave":
            return Mbody @ Vector((sx * (self.bw * 0.95), fwd * 0.08, self.bh * 0.75))
        if spec == "point":
            return Mbody @ Vector((sx * (self.bw * 0.6), fwd * 0.34, self.bh * 0.3))
        if spec == "cross":
            return Mbody @ Vector((-sx * self.bw * 0.15, fwd * self.bd * 0.62, -self.bh * 0.02))
        if spec == "phone":
            return Mhead @ Vector((sx * R * 1.22, fwd * R * 0.15, -R * 0.15))
        if spec == "hold":
            return Mbody @ Vector((sx * (self.bw * 0.35), fwd * 0.22, -self.bh * 0.05))
        if spec == "chest":
            return Mbody @ Vector((sx * (self.bw * 0.15), fwd * 0.2, self.bh * 0.12))
        return Mbody @ Vector((sx * self.bw * 0.62, 0, -self.bh * 0.45))

    def resolve(self, spec, side):
        sx = -1 if side == "L" else 1
        return self._hand_target(spec, sx, self.M["body"], self.M["root"], 0.0, False, self.M["head"])

    def _arm(self, sh, hand, sx, Mbody, L1=0.2, L2=0.2):
        """Noodle arm: a 2-bone solve gives the elbow; the curve through shoulder-elbow-hand stays smooth."""
        d = hand - sh
        dist = d.length
        reach = L1 + L2
        if dist > reach * 0.999:
            # straight-ish: stretch slightly (rubber-hose), elbow at the middle
            elbow = sh + d * 0.5
        else:
            a = (L1 * L1 - L2 * L2 + dist * dist) / (2 * dist)
            h = math.sqrt(max(L1 * L1 - a * a, 0.0))
            base = sh + d.normalized() * a
            # bend outward/down from the body
            out = Mbody.to_3x3() @ Vector((sx * 0.9, 0.04, -0.5))     # elbows out to the side (not behind the body)
            out = out - d.normalized() * out.dot(d.normalized())
            if out.length < 1e-4:
                out = Vector((sx, 0, 0))
            elbow = base + out.normalized() * h * 0.8
        return [sh, elbow, hand]

    def all_objects(self):
        obs = [self.head, self.body] + list(self.limbs.values()) + list(self.hands.values()) + list(self.shoes.values())
        obs += [o for o, _, _ in self.acc]
        obs += list(self.soles.values()) + [o for o, _, _ in self.wrist]
        return obs


# ---------------------------------------------------------------------------------------------------- cast specs
CAST = {
    "ray": dict(face="ray", body=(0.29, 0.45, 0.23), top=0.84, bottom=1.0, front="ray_front.png", print="ray_print.png",
                print_scale=2.2, color="#9ce2cc", hair="map", hair_color="#2b1a12", cap="backwards",
                cap_color="#3fb7a8", brim_color="#f3efe2", shoes="#f6f3ec", extra="mustache_thin",
                fabric="rough_linen", fabric_scale=0.16, wrist={"L": ["watch"]}, chain=True),
    "nova": dict(face="nova", body=(0.30, 0.44, 0.24), top=1.04, bottom=0.92, front="nova_front.png",
                 print="nova_print.png", print_scale=3.0, color="#ee8cb6", hair="curls", hair_color="#3b2117",
                 hair_tex="nova_curls.png", hair_tex_scale=5.0, cap="forward", cap_color="#ffb3cd",
                 brim_color="#e4588f", shoes="#fff6fa", extra="blush", leg=0.45,
                 fabric="denim_fabric", fabric_scale=0.11, wrist={"R": ["bangle_gold", "bangle_pink"]}),
    "clerk": dict(face="clerk", body=(0.33, 0.42, 0.26), top=0.82, bottom=1.04, front="clerk_front.png",
                  color="#7fb7d9", hair="map", round_glasses=True, shoes="#4a3a30", extra="sweat", leg=0.43,
                  fabric="waffle_pique_cotton", fabric_scale=0.12, name_tag=True, wrist={"L": ["watch_black"]}),
    "cop": dict(face="cop", body=(0.32, 0.43, 0.25), top=0.9, bottom=1.0, front="cop_front.png", print="cop_print.png",
                print_scale=3.0, color="#344372", hair="map", mustache_big=True, hair_color="#2a1a14", patrol_cap=True,
                shoes="#16141c", extra="none", leg=0.45,
                fabric="cotton_jersey", fabric_scale=0.12, radio=True, belt=True, wrist={"L": ["watch_black"]}),
    "extra1": dict(face="extra", body=(0.26, 0.39, 0.21), front="extra1_front.png", color="#ff86a8", hair="map",
                   hair_color="#d9a441", shoes="#ffffff", fabric="cotton_jersey", wrist={"R": ["band"]}),
    "extra2": dict(face="extra", body=(0.28, 0.40, 0.22), front="extra2_front.png", color="#f6d25e", hair="map",
                   hair_color="#5a3a22", cap="forward", cap_color="#ff7d5c", shoes="#2e2a40", fabric="waffle_pique_cotton",
                   wrist={"L": ["watch"]}),
    "extra3": dict(face="extra", body=(0.27, 0.40, 0.22), front="extra3_front.png", color="#7cc8e6", hair="map",
                   hair_color="#c9c4bd", shoes="#e9e4da", top=0.8, bottom=1.06, fabric="rough_linen"),
}
