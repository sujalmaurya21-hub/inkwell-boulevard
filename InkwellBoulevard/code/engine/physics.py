# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Mr Miro
"""Real rigid-body physics (Blender/Bullet), baked once per shot before rendering: things that are knocked over, dropped
or spilled fall, bounce, slide and settle for real.

    physics.passive(counter_top)                      # static colliders (mesh shape)
    physics.dynamic(bottle, release=44, push=(0.0, -0.06, 0.02), spin=(0, 0, 0.3))
    ... after the shot is built: physics.bake(sc, a, b)   (render_shot / hires do this automatically)
A dynamic body is kinematic (keyframed, motionless) until `release`; on its last two kinematic keys it moves by `push`
(and turns by `spin`), so Bullet takes that velocity over when it becomes dynamic.
"""
import bpy

_ANY = {"on": False}


def _world(sc):
    if sc.rigidbody_world is None:
        with bpy.context.temp_override(scene=sc):
            bpy.ops.rigidbody.world_add()
    w = sc.rigidbody_world
    w.substeps_per_frame = 20
    w.solver_iterations = 20
    if w.collection is None:
        c = bpy.data.collections.new("RigidBodyWorld")
        w.collection = c
    _ANY["on"] = True
    return w


def _add(ob, kind):
    sc = bpy.context.scene
    _world(sc)
    if ob.name not in sc.rigidbody_world.collection.objects:
        sc.rigidbody_world.collection.objects.link(ob)
    if ob.rigid_body is None:
        with bpy.context.temp_override(object=ob, active_object=ob, selected_objects=[ob]):
            bpy.ops.rigidbody.object_add(type=kind)
    ob.rigid_body.type = kind
    return ob.rigid_body


def passive(ob, shape="MESH", friction=0.6, bounce=0.2):
    rb = _add(ob, "PASSIVE")
    rb.collision_shape = shape
    rb.friction = friction
    rb.restitution = bounce
    rb.collision_margin = 0.002
    return rb


def dynamic(ob, release=0, push=(0, 0, 0), spin=(0, 0, 0), mass=0.4, shape="CONVEX_HULL", friction=0.5, bounce=0.35,
            damping=0.08, ang_damping=0.15):
    rb = _add(ob, "ACTIVE")
    rb.collision_shape = shape
    rb.mass = mass
    rb.friction = friction
    rb.restitution = bounce
    rb.linear_damping = damping
    rb.angular_damping = ang_damping
    rb.collision_margin = 0.002
    if release > 0:
        loc0 = ob.location.copy()
        rot0 = ob.rotation_euler.copy()
        rb.kinematic = True
        ob.keyframe_insert("location", frame=release - 2)
        ob.keyframe_insert("rotation_euler", frame=release - 2)
        rb.keyframe_insert("kinematic", frame=release)
        ob.location = loc0 + __import__("mathutils").Vector(push)
        ob.rotation_euler = (rot0.x + spin[0], rot0.y + spin[1], rot0.z + spin[2])
        ob.keyframe_insert("location", frame=release)
        ob.keyframe_insert("rotation_euler", frame=release)
        rb.kinematic = False
        rb.keyframe_insert("kinematic", frame=release + 1)
        ob.location, ob.rotation_euler = loc0, rot0
    return rb


def bake(sc, a, b):
    """Bake every rigid body of the scene over [a-2, b] (deterministic: hi-res picks and the film agree)."""
    if not _ANY["on"] or sc.rigidbody_world is None:
        return False
    pc = sc.rigidbody_world.point_cache
    pc.frame_start = max(0, int(a) - 2)
    pc.frame_end = int(b) + 1
    sc.frame_start, sc.frame_end = pc.frame_start, pc.frame_end
    with bpy.context.temp_override(scene=sc, point_cache=pc):
        bpy.ops.ptcache.bake(bake=True)
    return True
