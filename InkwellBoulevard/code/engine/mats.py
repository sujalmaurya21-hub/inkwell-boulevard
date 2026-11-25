# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Mr Miro
"""Materials: drawn-figure toon (characters), ink (lines/outlines), painted-real set materials."""
import bpy

from core import srgb

INK = "#2a0c22"          # deep plum ink (measured on our tests frames: never neutral black)
_cache = {}


def _new(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.node_tree.nodes.clear()
    return m, m.node_tree.nodes.new, m.node_tree.links.new


def _out(nt_new):
    return nt_new("ShaderNodeOutputMaterial")


def ink(name="Ink", color=INK, cull=False):
    key = (name, color, cull)
    if key in _cache:
        return _cache[key]
    m, N, L = _new(name)
    e = N("ShaderNodeEmission")
    e.inputs["Color"].default_value = srgb(color)
    e.inputs["Strength"].default_value = 1.0
    o = _out(N)
    L(e.outputs[0], o.inputs["Surface"])
    m.use_backface_culling = cull
    try:
        m.use_backface_culling_shadow = True
    except Exception:
        pass
    _cache[key] = m
    return m


def outline_mat():
    """Material for inverted-hull outlines: front faces culled so only the shell's back side shows; casts no shadow."""
    m = ink("InkHull", INK, cull=True)
    return m


def toon(name, base, shade=None, shade_mult=0.72, hi=True, tint=0.55, soft=0.06, threshold=0.33, image=None,
         uv_scale=(1, 1), gloss=0.55):
    """Drawn-figure shading: base colour + one shade band from the real light, a gloss streak on the lit rim, and the
    hue of the light mixed in (so heads turn blue at night and warm by a lamp) without real 3D modelling of the form."""
    key = ("toon", name)
    if key in _cache:
        return _cache[key]
    m, N, L = _new(name)
    dif = N("ShaderNodeBsdfDiffuse")
    dif.inputs["Color"].default_value = (1, 1, 1, 1)
    s2r = N("ShaderNodeShaderToRGB")
    L(dif.outputs[0], s2r.inputs[0])
    bw = N("ShaderNodeRGBToBW")
    L(s2r.outputs["Color"], bw.inputs[0])
    # light hue (normalised colour of the incoming light), partially mixed toward white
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
    # shade band
    band = N("ShaderNodeMapRange")
    band.interpolation_type = "SMOOTHSTEP"
    band.inputs["From Min"].default_value = threshold - soft
    band.inputs["From Max"].default_value = threshold + soft
    L(bw.outputs[0], band.inputs["Value"])
    # base colour (flat or image)
    if image is not None:
        tc = N("ShaderNodeTexCoord")
        mp = N("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (uv_scale[0], uv_scale[1], 1)
        it = N("ShaderNodeTexImage")
        it.image = image
        it.interpolation = "Cubic"
        L(tc.outputs["UV"], mp.inputs["Vector"])
        L(mp.outputs[0], it.inputs["Vector"])
        base_sock = it.outputs["Color"]
    else:
        rgb = N("ShaderNodeRGB")
        rgb.outputs[0].default_value = srgb(base)
        base_sock = rgb.outputs[0]
    if shade is not None and image is None:
        sh = N("ShaderNodeRGB")
        sh.outputs[0].default_value = srgb(shade)
        shade_sock = sh.outputs[0]
    else:
        shm = N("ShaderNodeMix")
        shm.data_type = "RGBA"
        shm.blend_type = "MULTIPLY"
        shm.inputs["Factor"].default_value = 1.0
        L(base_sock, shm.inputs["A"])
        shm.inputs["B"].default_value = (shade_mult * 0.92, shade_mult * 0.88, shade_mult * 1.05, 1)
        shade_sock = shm.outputs["Result"]
    mx = N("ShaderNodeMix")
    mx.data_type = "RGBA"
    L(band.outputs[0], mx.inputs["Factor"])
    L(shade_sock, mx.inputs["A"])
    L(base_sock, mx.inputs["B"])
    col = mx.outputs["Result"]
    tinted = N("ShaderNodeMix")
    tinted.data_type = "RGBA"
    tinted.blend_type = "MULTIPLY"
    tinted.inputs["Factor"].default_value = 1.0
    L(col, tinted.inputs["A"])
    L(huec.outputs["Result"], tinted.inputs["B"])
    col = tinted.outputs["Result"]
    if hi:
        # gloss streak: a thin band near the silhouette, only on the lit side
        lw = N("ShaderNodeLayerWeight")
        lw.inputs["Blend"].default_value = 0.5
        g = N("ShaderNodeMapRange")
        g.interpolation_type = "SMOOTHSTEP"
        g.inputs["From Min"].default_value = 0.62
        g.inputs["From Max"].default_value = 0.70
        L(lw.outputs["Facing"], g.inputs["Value"])
        g2 = N("ShaderNodeMapRange")
        g2.interpolation_type = "SMOOTHSTEP"
        g2.inputs["From Min"].default_value = 0.86
        g2.inputs["From Max"].default_value = 0.78
        L(lw.outputs["Facing"], g2.inputs["Value"])
        lit = N("ShaderNodeMapRange")
        lit.inputs["From Min"].default_value = 0.55
        lit.inputs["From Max"].default_value = 0.85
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
    em = N("ShaderNodeEmission")
    L(col, em.inputs["Color"])
    o = _out(N)
    L(em.outputs[0], o.inputs["Surface"])
    _cache[key] = m
    return m


def painted(name, base, var=0.12, scale=3.0, rough=0.75, bump=0.15, metal=0.0, base2=None, detail_scale=40.0,
            spec=0.3, image=None, uv_scale=(1, 1), emission=None, emission_strength=0.0, coat=0.0):
    """Painted-real set material: colour variation in two scales (patches + grain), soft bump, optional image."""
    key = ("painted", name)
    if key in _cache:
        return _cache[key]
    m, N, L = _new(name)
    p = N("ShaderNodeBsdfPrincipled")
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    try:
        p.inputs["Specular IOR Level"].default_value = spec
        p.inputs["Coat Weight"].default_value = coat
    except Exception:
        pass
    tc = N("ShaderNodeTexCoord")
    if image is not None:
        mp = N("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (uv_scale[0], uv_scale[1], 1)
        it = N("ShaderNodeTexImage")
        it.image = image
        L(tc.outputs["UV"], mp.inputs["Vector"])
        L(mp.outputs[0], it.inputs["Vector"])
        col = it.outputs["Color"]
    else:
        n1 = N("ShaderNodeTexNoise")
        n1.inputs["Scale"].default_value = scale
        n1.inputs["Detail"].default_value = 4
        L(tc.outputs["Object"], n1.inputs["Vector"])
        n2 = N("ShaderNodeTexNoise")
        n2.inputs["Scale"].default_value = detail_scale
        n2.inputs["Detail"].default_value = 2
        L(tc.outputs["Object"], n2.inputs["Vector"])
        mixn = N("ShaderNodeMix")
        mixn.inputs["Factor"].default_value = 0.35
        L(n1.outputs["Fac"], mixn.inputs["A"])
        L(n2.outputs["Fac"], mixn.inputs["B"])
        r = N("ShaderNodeValToRGB")
        c0 = srgb(base)
        c1 = srgb(base2) if base2 else tuple(min(1.0, x * (1 + var * 2.2)) for x in c0[:3]) + (1,)
        c0d = tuple(x * (1 - var * 1.6) for x in c0[:3]) + (1,)
        r.color_ramp.elements[0].position = 0.3
        r.color_ramp.elements[0].color = c0d
        r.color_ramp.elements[1].position = 0.7
        r.color_ramp.elements[1].color = c1
        mid = r.color_ramp.elements.new(0.5)
        mid.color = c0
        L(mixn.outputs["Result"], r.inputs["Fac"])
        col = r.outputs["Color"]
        if bump > 0:
            bp = N("ShaderNodeBump")
            bp.inputs["Strength"].default_value = bump
            bp.inputs["Distance"].default_value = 0.02
            L(n2.outputs["Fac"], bp.inputs["Height"])
            L(bp.outputs["Normal"], p.inputs["Normal"])
    L(col, p.inputs["Base Color"])
    if emission:
        p.inputs["Emission Color"].default_value = srgb(emission)
        p.inputs["Emission Strength"].default_value = emission_strength
    o = _out(N)
    L(p.outputs[0], o.inputs["Surface"])
    _cache[key] = m
    return m


def flat(name, color, rough=0.6, metal=0.0, spec=0.4, emission=None, estr=0.0, alpha=1.0, transmission=0.0, coat=0.0,
         ior=1.45):
    key = ("flat", name)
    if key in _cache:
        return _cache[key]
    m, N, L = _new(name)
    p = N("ShaderNodeBsdfPrincipled")
    p.inputs["Base Color"].default_value = srgb(color)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    p.inputs["IOR"].default_value = ior
    for k, v in (("Specular IOR Level", spec), ("Transmission Weight", transmission), ("Coat Weight", coat), ("Alpha", alpha)):
        try:
            p.inputs[k].default_value = v
        except Exception:
            pass
    if emission:
        p.inputs["Emission Color"].default_value = srgb(emission)
        p.inputs["Emission Strength"].default_value = estr
    if alpha < 1.0:
        try:
            m.surface_render_method = "BLENDED"
        except Exception:
            pass
    o = _out(N)
    L(p.outputs[0], o.inputs["Surface"])
    _cache[key] = m
    return m


def unlit(name, color, strength=1.0):
    key = ("unlit", name)
    if key in _cache:
        return _cache[key]
    m, N, L = _new(name)
    e = N("ShaderNodeEmission")
    e.inputs["Color"].default_value = srgb(color)
    e.inputs["Strength"].default_value = strength
    o = _out(N)
    L(e.outputs[0], o.inputs["Surface"])
    _cache[key] = m
    return m


def image_mat(name, image, rough=0.6, emission=0.0, alpha=True, unlit_img=False):
    """Material showing an image (signs, posters, labels). Alpha-clipped when the image has transparency."""
    key = ("img", name)
    if key in _cache:
        return _cache[key]
    m, N, L = _new(name)
    tc = N("ShaderNodeTexCoord")
    it = N("ShaderNodeTexImage")
    it.image = image
    L(tc.outputs["UV"], it.inputs["Vector"])
    o = _out(N)
    if unlit_img:
        e = N("ShaderNodeEmission")
        L(it.outputs["Color"], e.inputs["Color"])
        tr = N("ShaderNodeBsdfTransparent")
        mx = N("ShaderNodeMixShader")
        L(it.outputs["Alpha"], mx.inputs["Fac"])
        L(tr.outputs[0], mx.inputs[1])
        L(e.outputs[0], mx.inputs[2])
        L(mx.outputs[0], o.inputs["Surface"])
    else:
        p = N("ShaderNodeBsdfPrincipled")
        p.inputs["Roughness"].default_value = rough
        L(it.outputs["Color"], p.inputs["Base Color"])
        if alpha:
            L(it.outputs["Alpha"], p.inputs["Alpha"])
        if emission:
            L(it.outputs["Color"], p.inputs["Emission Color"])
            p.inputs["Emission Strength"].default_value = emission
        L(p.outputs[0], o.inputs["Surface"])
    try:
        m.surface_render_method = "DITHERED"
    except Exception:
        pass
    _cache[key] = m
    return m


def water(name="Sea", shallow="#3fd6cf", deep="#1690b8", foam=0.0, wave_scale=6.0):
    key = ("water", name)
    if key in _cache:
        return _cache[key]
    m, N, L = _new(name)
    p = N("ShaderNodeBsdfPrincipled")
    p.inputs["Roughness"].default_value = 0.08
    try:
        p.inputs["Specular IOR Level"].default_value = 0.6
        p.inputs["Coat Weight"].default_value = 0.0
    except Exception:
        pass
    tc = N("ShaderNodeTexCoord")
    n = N("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 0.08
    n.inputs["Detail"].default_value = 3
    L(tc.outputs["Object"], n.inputs["Vector"])
    r = N("ShaderNodeValToRGB")
    r.color_ramp.elements[0].color = srgb(deep)
    r.color_ramp.elements[1].color = srgb(shallow)
    r.color_ramp.elements[0].position = 0.35
    r.color_ramp.elements[1].position = 0.65
    L(n.outputs["Fac"], r.inputs["Fac"])
    L(r.outputs["Color"], p.inputs["Base Color"])
    w = N("ShaderNodeTexWave")
    w.wave_type = "BANDS"
    w.inputs["Scale"].default_value = wave_scale
    w.inputs["Distortion"].default_value = 6.0
    w.inputs["Detail"].default_value = 3
    L(tc.outputs["Object"], w.inputs["Vector"])
    n2 = N("ShaderNodeTexNoise")
    n2.inputs["Scale"].default_value = wave_scale * 2.5
    L(tc.outputs["Object"], n2.inputs["Vector"])
    mx = N("ShaderNodeMath")
    mx.operation = "ADD"
    L(w.outputs["Fac"], mx.inputs[0])
    L(n2.outputs["Fac"], mx.inputs[1])
    bp = N("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.25
    bp.inputs["Distance"].default_value = 0.05
    L(mx.outputs[0], bp.inputs["Height"])
    L(bp.outputs["Normal"], p.inputs["Normal"])
    o = _out(N)
    L(p.outputs[0], o.inputs["Surface"])
    _cache[key] = m
    return m


def facade(name, wall, tile=3.2):
    """Wall colour with a box-projected window-grid image on top (object coords, one tile per floor-bay)."""
    import os
    key = ("facade", name)
    if key in _cache:
        return _cache[key]
    m, N, L = _new(name)
    p = N("ShaderNodeBsdfPrincipled")
    p.inputs["Roughness"].default_value = 0.85
    tc = N("ShaderNodeTexCoord")
    mp = N("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1 / tile, 1 / tile, 1 / tile)
    L(tc.outputs["Object"], mp.inputs["Vector"])
    it = N("ShaderNodeTexImage")
    it.image = bpy.data.images.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "tex", "facade.png"),
                                    check_existing=True)
    it.projection = "BOX"
    it.projection_blend = 0.0
    L(mp.outputs[0], it.inputs["Vector"])
    mx = N("ShaderNodeMix")
    mx.data_type = "RGBA"
    L(it.outputs["Alpha"], mx.inputs["Factor"])
    mx.inputs["A"].default_value = srgb(wall)
    L(it.outputs["Color"], mx.inputs["B"])
    L(mx.outputs["Result"], p.inputs["Base Color"])
    o = _out(N)
    L(p.outputs[0], o.inputs["Surface"])
    _cache[key] = m
    return m


def patterned(name, base, pattern="tiles", scale=1.6, line="#8f8678", var=0.1, rough=0.85, mortar=0.02, base2=None):
    """Painted ground with real structure: 'tiles' (sidewalk slabs + joints), 'planks' (boards with grain),
    'cracks' (asphalt with crack lines). Object coordinates, so any box size tiles at real scale."""
    key = ("pat", name)
    if key in _cache:
        return _cache[key]
    m, N, L = _new(name)
    p = N("ShaderNodeBsdfPrincipled")
    p.inputs["Roughness"].default_value = rough
    tc = N("ShaderNodeTexCoord")
    n1 = N("ShaderNodeTexNoise")
    n1.inputs["Scale"].default_value = 2.5
    n1.inputs["Detail"].default_value = 5
    L(tc.outputs["Object"], n1.inputs["Vector"])
    r = N("ShaderNodeValToRGB")
    c0 = srgb(base)
    c1 = srgb(base2) if base2 else tuple(min(1.0, x * (1 + var * 2.2)) for x in c0[:3]) + (1,)
    r.color_ramp.elements[0].color = tuple(x * (1 - var * 1.6) for x in c0[:3]) + (1,)
    r.color_ramp.elements[1].color = c1
    L(n1.outputs["Fac"], r.inputs["Fac"])
    col = r.outputs["Color"]
    if pattern in ("tiles", "planks"):
        b = N("ShaderNodeTexBrick")
        b.inputs["Scale"].default_value = 1.0 / scale
        b.inputs["Mortar Size"].default_value = mortar
        b.inputs["Brick Width"].default_value = 1.0 if pattern == "tiles" else 3.0
        b.inputs["Row Height"].default_value = 1.0 if pattern == "tiles" else 0.5
        b.offset = 0.0 if pattern == "tiles" else 0.5
        L(tc.outputs["Object"], b.inputs["Vector"])
        L(col, b.inputs["Color1"])
        mx = N("ShaderNodeMix")
        mx.data_type = "RGBA"
        mx.inputs["Factor"].default_value = 0.12
        L(col, mx.inputs["A"])
        mx.inputs["B"].default_value = (0.0, 0.0, 0.0, 1.0)
        L(mx.outputs["Result"], b.inputs["Color2"])
        b.inputs["Mortar"].default_value = srgb(line)
        col = b.outputs["Color"]
        bp = N("ShaderNodeBump")
        bp.inputs["Strength"].default_value = 0.35
        bp.inputs["Distance"].default_value = 0.01
        L(b.outputs["Fac"], bp.inputs["Height"])
        L(bp.outputs["Normal"], p.inputs["Normal"])
        if pattern == "planks":
            w = N("ShaderNodeTexWave")
            w.inputs["Scale"].default_value = 6.0
            w.inputs["Distortion"].default_value = 3.0
            L(tc.outputs["Object"], w.inputs["Vector"])
            g = N("ShaderNodeMix")
            g.data_type = "RGBA"
            g.blend_type = "MULTIPLY"
            g.inputs["Factor"].default_value = 0.18
            L(col, g.inputs["A"])
            L(w.outputs["Color"], g.inputs["B"])
            col = g.outputs["Result"]
    elif pattern == "cracks":
        v = N("ShaderNodeTexVoronoi")
        v.feature = "DISTANCE_TO_EDGE"
        v.inputs["Scale"].default_value = 0.6
        L(tc.outputs["Object"], v.inputs["Vector"])
        cr = N("ShaderNodeMapRange")
        cr.inputs["From Min"].default_value = 0.0
        cr.inputs["From Max"].default_value = 0.012
        L(v.outputs["Distance"], cr.inputs["Value"])
        mx = N("ShaderNodeMix")
        mx.data_type = "RGBA"
        L(cr.outputs["Result"], mx.inputs["Factor"])
        mx.inputs["A"].default_value = srgb(line)
        L(col, mx.inputs["B"])
        col = mx.outputs["Result"]
        n2 = N("ShaderNodeTexNoise")
        n2.inputs["Scale"].default_value = 300
        L(tc.outputs["Object"], n2.inputs["Vector"])
        bp = N("ShaderNodeBump")
        bp.inputs["Strength"].default_value = 0.4
        L(n2.outputs["Fac"], bp.inputs["Height"])
        L(bp.outputs["Normal"], p.inputs["Normal"])
    L(col, p.inputs["Base Color"])
    o = _out(N)
    L(p.outputs[0], o.inputs["Surface"])
    _cache[key] = m
    return m


CC0 = __import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "..", "..", "assets", "cc0", "textures")


_MEAN = {}


def _mean_lum(image):
    """Mean linear luminance of an image (sampled), cached; used to normalise photo textures toward their tint."""
    if image.name in _MEAN:
        return _MEAN[image.name]
    import numpy as np
    w, h = image.size
    px = np.empty(w * h * 4, dtype=np.float32)
    image.pixels.foreach_get(px)
    px = px.reshape(-1, 4)[::7, :3]
    lin = np.where(px <= 0.04045, px / 12.92, ((px + 0.055) / 1.055) ** 2.4) if image.colorspace_settings.name == "sRGB" else px
    m = float((lin @ np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)).mean())
    m = min(max(m, 0.08), 0.7)
    _MEAN[image.name] = m
    return m


def pbr(name, tex, tint=None, tint_amt=0.55, scale=2.0, rough_mul=1.0, bump=1.0, fallback="#cccccc"):
    """CC0 PBR texture (diffuse + normal + roughness), box-projected in object space at `scale` metres per tile,
    tinted toward our palette (tint_amt 0 = raw photo colours, 1 = fully the tint colour with the texture's detail)."""
    import os
    key = ("pbr", name)
    if key in _cache:
        return _cache[key]
    d = os.path.join(CC0, tex)
    if not os.path.exists(os.path.join(d, "diff.jpg")):
        return painted(name, tint or fallback)
    m, N, L = _new(name)
    p = N("ShaderNodeBsdfPrincipled")
    tc = N("ShaderNodeTexCoord")
    mp = N("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1 / scale, 1 / scale, 1 / scale)
    L(tc.outputs["Object"], mp.inputs["Vector"])

    def img(fn, color=True):
        it = N("ShaderNodeTexImage")
        it.image = bpy.data.images.load(os.path.join(d, fn), check_existing=True)
        if not color:
            it.image.colorspace_settings.name = "Non-Color"
        it.projection = "BOX"
        it.projection_blend = 0.2
        L(mp.outputs[0], it.inputs["Vector"])
        return it
    dif = img("diff.jpg")
    col = dif.outputs["Color"]
    if tint:
        bw = N("ShaderNodeRGBToBW")
        L(col, bw.inputs[0])
        lum = N("ShaderNodeMath")
        lum.operation = "MULTIPLY"
        lum.inputs[1].default_value = 1.0 / _mean_lum(dif.image)
        L(bw.outputs[0], lum.inputs[0])
        tcol = N("ShaderNodeMix")
        tcol.data_type = "RGBA"
        tcol.blend_type = "MULTIPLY"
        tcol.inputs["Factor"].default_value = 1.0
        tcol.inputs["A"].default_value = srgb(tint)
        L(lum.outputs[0], tcol.inputs["B"])
        mx = N("ShaderNodeMix")
        mx.data_type = "RGBA"
        mx.inputs["Factor"].default_value = tint_amt
        L(col, mx.inputs["A"])
        L(tcol.outputs["Result"], mx.inputs["B"])
        col = mx.outputs["Result"]
    L(col, p.inputs["Base Color"])
    if os.path.exists(os.path.join(d, "rough.jpg")):
        r = img("rough.jpg", False)
        rm = N("ShaderNodeMath")
        rm.operation = "MULTIPLY"
        rm.inputs[1].default_value = rough_mul
        L(r.outputs["Color"], rm.inputs[0])
        L(rm.outputs[0], p.inputs["Roughness"])
    if os.path.exists(os.path.join(d, "nor.jpg")):
        n = img("nor.jpg", False)
        nm = N("ShaderNodeNormalMap")
        nm.inputs["Strength"].default_value = bump
        L(n.outputs["Color"], nm.inputs["Color"])
        L(nm.outputs["Normal"], p.inputs["Normal"])
    o = _out(N)
    L(p.outputs[0], o.inputs["Surface"])
    _cache[key] = m
    return m


def air_volume(name, density=0.012, color="#fff4e6", anisotropy=0.45):
    """Dusty air for light shafts (Eevee volumetrics): no surface, only a thin scattering volume."""
    key = ("air", name)
    if key in _cache:
        return _cache[key]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    v = nt.nodes.new("ShaderNodeVolumePrincipled")
    v.inputs["Density"].default_value = density
    v.inputs["Color"].default_value = srgb(color)
    v.inputs["Anisotropy"].default_value = anisotropy
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(v.outputs[0], o.inputs["Volume"])
    _cache[key] = m
    return m
