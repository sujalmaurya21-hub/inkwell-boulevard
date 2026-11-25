# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Mr Miro
"""Scene, render, light and grade setup for the ink-figures-in-a-3D-world look (Blender 5.2, Eevee).

Every frame is a pure function of the frame number: no randomness without a fixed seed, no time-of-day state.
"""
import math

import bpy
from mathutils import Vector


def srgb(h):
    """'#rrggbb' or (r,g,b) 0-255 -> linear RGBA tuple."""
    if isinstance(h, str):
        h = h.lstrip("#")
        c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    else:
        c = [v / 255 for v in h]
    lin = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return (lin[0], lin[1], lin[2], 1.0)


def reset():
    import sys as _sys
    if "mats" in _sys.modules:
        _sys.modules["mats"]._cache.clear()
    if "ambient" in _sys.modules:
        _sys.modules["ambient"].clear()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.unit_settings.system = "METRIC"
    return sc


def setup_render(sc, w=1080, h=1920, samples=48, fps=30, scale=100):
    r = sc.render
    r.engine = "BLENDER_EEVEE"
    r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, scale
    r.fps = fps
    r.film_transparent = False
    r.image_settings.file_format = "PNG"
    r.image_settings.color_mode = "RGB"
    e = sc.eevee
    e.taa_render_samples = samples
    e.use_raytracing = True
    e.ray_tracing_method = "SCREEN"
    e.use_fast_gi = True
    e.fast_gi_method = "GLOBAL_ILLUMINATION"
    e.fast_gi_distance = 6.0
    e.use_shadows = True
    e.shadow_ray_count = 2
    e.shadow_step_count = 8
    e.shadow_resolution_scale = 1.0
    e.gi_diffuse_bounces = 2
    e.use_volumetric_shadows = True
    e.volumetric_tile_size = "4"
    e.volumetric_samples = 64
    e.volumetric_end = 400
    try:
        e.use_overscan = True
        e.overscan_size = 3.0
    except Exception:
        pass
    vs = sc.view_settings
    try:
        vs.view_transform = "Standard"
        vs.look = "None"
    except Exception:
        try:
            vs.view_transform = "Standard"
        except Exception:
            pass
    vs.exposure = -0.15
    vs.gamma = 1.0
    return sc


def look_at(obj, target, roll=0.0):
    d = Vector(target) - obj.location
    q = d.to_track_quat("-Z", "Y")
    obj.rotation_mode = "QUATERNION"
    if roll:
        from mathutils import Quaternion
        q = q @ Quaternion((0, 0, 1), roll)
    obj.rotation_quaternion = q


def camera(sc, loc, target, lens=24.0, roll=0.0, name="Cam", dof=None):
    cd = bpy.data.cameras.get(name) or bpy.data.cameras.new(name)
    cam = bpy.data.objects.get(name) or bpy.data.objects.new(name, cd)
    if cam.name not in sc.collection.objects:
        sc.collection.objects.link(cam)
    cd.lens = lens
    cd.sensor_fit = "HORIZONTAL"
    cd.sensor_width = 36
    cd.clip_start = 0.03
    cd.clip_end = 2000
    cam.location = loc
    look_at(cam, target, roll)
    if dof:
        cd.dof.use_dof = True
        cd.dof.focus_distance = dof[0]
        cd.dof.aperture_fstop = dof[1]
    sc.camera = cam
    return cam


def sun(sc, toward=(-0.55, -0.75, 0.62), energy=3.4, color="#ffe6c4", angle_deg=1.2, name="Sun"):
    """toward: vector from the scene TO the sun (x right, -y toward a camera looking +y, z up)."""
    ld = bpy.data.lights.new(name, "SUN")
    ld.energy = energy
    ld.color = srgb(color)[:3]
    ld.angle = math.radians(angle_deg)
    ld.use_shadow = True
    ob = bpy.data.objects.new(name, ld)
    sc.collection.objects.link(ob)
    d = -Vector(toward).normalized()
    ob.rotation_mode = "QUATERNION"
    ob.rotation_quaternion = d.to_track_quat("-Z", "Y")
    return ob


def point(sc, loc, energy=200, color="#ffd29a", radius=0.1, name="Lamp", shadow=True):
    ld = bpy.data.lights.new(name, "POINT")
    ld.energy = energy
    ld.color = srgb(color)[:3]
    ld.shadow_soft_size = radius
    ld.use_shadow = shadow
    ob = bpy.data.objects.new(name, ld)
    ob.location = loc
    sc.collection.objects.link(ob)
    return ob


def area(sc, loc, target, size=(2, 2), energy=300, color="#ffffff", name="Area", shadow=True):
    ld = bpy.data.lights.new(name, "AREA")
    ld.shape = "RECTANGLE"
    ld.size, ld.size_y = size
    ld.energy = energy
    ld.color = srgb(color)[:3]
    ld.use_shadow = shadow
    ob = bpy.data.objects.new(name, ld)
    ob.location = loc
    sc.collection.objects.link(ob)
    look_at(ob, target)
    return ob


def world_sky(sc, top="#1f5fd8", horizon="#9fd4f2", ground="#c9b79a", sun_dir=None, sun_glow="#fff4d6",
              clouds=0.55, light_color="#9cc4f0", light_strength=0.9, haze=0.0, seed=3.0, glow=0.93,
              cloud_lo="#c9cfe6", cloud_hi="#ffffff", stars=0.0):
    """Painted sky for the camera (gradient + puffy clouds + sun glow); a separate flat sky colour lights the scene."""
    w = bpy.data.worlds.new("Sky")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    N = nt.nodes.new
    L = nt.links.new
    out = N("ShaderNodeOutputWorld")
    tc = N("ShaderNodeTexCoord")
    sep = N("ShaderNodeSeparateXYZ")
    L(tc.outputs["Generated"], sep.inputs[0])
    # elevation 0..1 (z of view direction)
    ramp = N("ShaderNodeValToRGB")
    cr = ramp.color_ramp
    cr.interpolation = "EASE"
    cr.elements[0].position = 0.0
    cr.elements[0].color = srgb(horizon)
    cr.elements[1].position = 0.55
    cr.elements[1].color = srgb(top)
    e = cr.elements.new(0.12)
    e.color = [a * 0.5 + b * 0.5 for a, b in zip(srgb(horizon), srgb(top))]
    mapz = N("ShaderNodeMapRange")
    mapz.inputs["From Min"].default_value = 0.0
    mapz.inputs["From Max"].default_value = 1.0
    L(sep.outputs["Z"], mapz.inputs["Value"])
    L(mapz.outputs["Result"], ramp.inputs["Fac"])
    sky_col = ramp.outputs["Color"]
    # below horizon -> ground colour
    below = N("ShaderNodeMath")
    below.operation = "LESS_THAN"
    below.inputs[1].default_value = -0.01
    L(sep.outputs["Z"], below.inputs[0])
    mixg = N("ShaderNodeMix")
    mixg.data_type = "RGBA"
    L(below.outputs[0], mixg.inputs["Factor"])
    L(sky_col, mixg.inputs["A"])
    mixg.inputs["B"].default_value = srgb(ground)
    col = mixg.outputs["Result"]
    if clouds > 0:
        # puffy clouds: noise on the view direction projected onto a dome, strongest 3-35 deg above the horizon
        dome = N("ShaderNodeVectorMath")
        dome.operation = "DIVIDE"
        L(tc.outputs["Generated"], dome.inputs[0])
        zz = N("ShaderNodeCombineXYZ")
        addz = N("ShaderNodeMath")
        addz.operation = "ADD"
        addz.inputs[1].default_value = 0.12
        L(sep.outputs["Z"], addz.inputs[0])
        L(addz.outputs[0], zz.inputs["X"])
        L(addz.outputs[0], zz.inputs["Y"])
        L(addz.outputs[0], zz.inputs["Z"])
        L(zz.outputs[0], dome.inputs[1])
        n1 = N("ShaderNodeTexNoise")
        n1.inputs["Scale"].default_value = 1.15
        n1.inputs["Detail"].default_value = 6.0
        n1.inputs["Roughness"].default_value = 0.55
        n1.noise_dimensions = "4D"
        n1.inputs["W"].default_value = seed
        L(dome.outputs[0], n1.inputs["Vector"])
        cramp = N("ShaderNodeValToRGB")
        cramp.color_ramp.interpolation = "EASE"
        cramp.color_ramp.elements[0].position = 0.575
        cramp.color_ramp.elements[0].color = (0, 0, 0, 1)
        cramp.color_ramp.elements[1].position = 0.615
        cramp.color_ramp.elements[1].color = (1, 1, 1, 1)
        L(n1.outputs["Fac"], cramp.inputs["Fac"])
        band = N("ShaderNodeMapRange")
        band.interpolation_type = "SMOOTHSTEP"
        band.inputs["From Min"].default_value = 0.0
        band.inputs["From Max"].default_value = 0.08
        L(sep.outputs["Z"], band.inputs["Value"])
        band2 = N("ShaderNodeMapRange")
        band2.interpolation_type = "SMOOTHSTEP"
        band2.inputs["From Min"].default_value = 0.55
        band2.inputs["From Max"].default_value = 0.2
        L(sep.outputs["Z"], band2.inputs["Value"])
        m1 = N("ShaderNodeMath")
        m1.operation = "MULTIPLY"
        L(band.outputs[0], m1.inputs[0])
        L(band2.outputs[0], m1.inputs[1])
        m2 = N("ShaderNodeMath")
        m2.operation = "MULTIPLY"
        L(m1.outputs[0], m2.inputs[0])
        L(cramp.outputs["Color"], m2.inputs[1])
        m3 = N("ShaderNodeMath")
        m3.operation = "MULTIPLY"
        m3.inputs[1].default_value = clouds
        L(m2.outputs[0], m3.inputs[0])
        # cloud shading: lit top, soft lavender-grey belly (from a second noise offset)
        shade = N("ShaderNodeValToRGB")
        shade.color_ramp.elements[0].position = 0.4
        shade.color_ramp.elements[0].color = srgb(cloud_lo)
        shade.color_ramp.elements[1].position = 0.75
        shade.color_ramp.elements[1].color = srgb(cloud_hi)
        L(n1.outputs["Fac"], shade.inputs["Fac"])
        mixc = N("ShaderNodeMix")
        mixc.data_type = "RGBA"
        L(m3.outputs[0], mixc.inputs["Factor"])
        L(col, mixc.inputs["A"])
        L(shade.outputs["Color"], mixc.inputs["B"])
        col = mixc.outputs["Result"]
    if stars > 0:
        # small stars above ~8 degrees (Voronoi cell centres on the view direction)
        vor = N("ShaderNodeTexVoronoi")
        vor.inputs["Scale"].default_value = 260.0
        L(tc.outputs["Generated"], vor.inputs["Vector"])
        st = N("ShaderNodeMapRange")
        st.inputs["From Min"].default_value = 0.06
        st.inputs["From Max"].default_value = 0.0
        L(vor.outputs["Distance"], st.inputs["Value"])
        hz = N("ShaderNodeMapRange")
        hz.inputs["From Min"].default_value = 0.12
        hz.inputs["From Max"].default_value = 0.3
        L(sep.outputs["Z"], hz.inputs["Value"])
        sm = N("ShaderNodeMath")
        sm.operation = "MULTIPLY"
        L(st.outputs[0], sm.inputs[0])
        L(hz.outputs[0], sm.inputs[1])
        sm2 = N("ShaderNodeMath")
        sm2.operation = "MULTIPLY"
        sm2.inputs[1].default_value = stars
        L(sm.outputs[0], sm2.inputs[0])
        smx = N("ShaderNodeMix")
        smx.data_type = "RGBA"
        L(sm2.outputs[0], smx.inputs["Factor"])
        L(col, smx.inputs["A"])
        smx.inputs["B"].default_value = (1.0, 0.98, 0.92, 1.0)
        col = smx.outputs["Result"]
    if sun_dir is not None:
        # glow around the sun direction
        dot = N("ShaderNodeVectorMath")
        dot.operation = "DOT_PRODUCT"
        L(tc.outputs["Generated"], dot.inputs[0])
        dot.inputs[1].default_value = Vector(sun_dir).normalized()
        g = N("ShaderNodeMapRange")
        g.interpolation_type = "SMOOTHSTEP"
        g.inputs["From Min"].default_value = glow
        g.inputs["From Max"].default_value = 1.0
        L(dot.outputs["Value"], g.inputs["Value"])
        pw = N("ShaderNodeMath")
        pw.operation = "POWER"
        pw.inputs[1].default_value = 2.0
        L(g.outputs[0], pw.inputs[0])
        mixs = N("ShaderNodeMix")
        mixs.data_type = "RGBA"
        L(pw.outputs[0], mixs.inputs["Factor"])
        L(col, mixs.inputs["A"])
        mixs.inputs["B"].default_value = srgb(sun_glow)
        col = mixs.outputs["Result"]
    if haze > 0:
        hz = N("ShaderNodeMapRange")
        hz.interpolation_type = "SMOOTHSTEP"
        hz.inputs["From Min"].default_value = 0.12
        hz.inputs["From Max"].default_value = 0.0
        L(sep.outputs["Z"], hz.inputs["Value"])
        hm = N("ShaderNodeMath")
        hm.operation = "MULTIPLY"
        hm.inputs[1].default_value = haze
        L(hz.outputs[0], hm.inputs[0])
        mixh = N("ShaderNodeMix")
        mixh.data_type = "RGBA"
        L(hm.outputs[0], mixh.inputs["Factor"])
        L(col, mixh.inputs["A"])
        mixh.inputs["B"].default_value = srgb("#e8eef0")
        col = mixh.outputs["Result"]
    bg_cam = N("ShaderNodeBackground")
    L(col, bg_cam.inputs["Color"])
    bg_cam.inputs["Strength"].default_value = 1.0
    bg_light = N("ShaderNodeBackground")
    bg_light.inputs["Color"].default_value = srgb(light_color)
    bg_light.inputs["Strength"].default_value = light_strength
    lp = N("ShaderNodeLightPath")
    mix = N("ShaderNodeMixShader")
    L(lp.outputs["Is Camera Ray"], mix.inputs["Fac"])
    L(bg_light.outputs[0], mix.inputs[1])
    L(bg_cam.outputs[0], mix.inputs[2])
    L(mix.outputs[0], out.inputs["Surface"])
    return w


def world_volume_haze(sc, density=0.002, color="#dfe8ef", anisotropy=0.3):
    nt = sc.world.node_tree
    out = [n for n in nt.nodes if n.type == "OUTPUT_WORLD"][0]
    v = nt.nodes.new("ShaderNodeVolumePrincipled")
    v.inputs["Density"].default_value = density
    v.inputs["Color"].default_value = srgb(color)
    v.inputs["Anisotropy"].default_value = anisotropy
    nt.links.new(v.outputs[0], out.inputs["Volume"])


def compositor(sc, bloom=0.6, bloom_threshold=0.9, bloom_size=0.6):
    """Bloom on bright cores only. The grade (vignette, black lift, tints) is applied in post (post.py) so stills and
    videos share it exactly."""
    ng = bpy.data.node_groups.new("Comp", "CompositorNodeTree")
    sc.compositing_node_group = ng
    N = ng.nodes.new
    L = ng.links.new
    rl = N("CompositorNodeRLayers")
    try:
        out = N("NodeGroupOutput")
        ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
        dst = out.inputs[0]
    except Exception:
        out = N("CompositorNodeComposite")
        dst = out.inputs["Image"]
    src = rl.outputs["Image"]
    if bloom > 0:
        try:
            gl = N("CompositorNodeGlare")
            for k, v in (("glare_type", "BLOOM"), ("quality", "HIGH")):
                try:
                    setattr(gl, k, v)
                except Exception:
                    pass
            for nm, v in (("Type", "Bloom"), ("Threshold", bloom_threshold), ("Strength", bloom), ("Size", bloom_size),
                          ("Quality", "High")):
                if nm in gl.inputs:
                    try:
                        gl.inputs[nm].default_value = v
                    except Exception:
                        pass
            L(src, gl.inputs["Image"])
            src = gl.outputs["Image"]
        except Exception as ex:
            print("bloom skipped:", ex)
    L(src, dst)
    return ng


def render_still(sc, path):
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
