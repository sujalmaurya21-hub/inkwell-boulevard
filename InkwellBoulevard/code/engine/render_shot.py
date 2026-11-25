# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Mr Miro
"""Render one shot of a shot module to a JPEG sequence (global frame numbers).

    blender -b --factory-startup --python-exit-code 1 -P code/engine/render_shot.py -- <module> <shot> <out_dir> [scale%] [samples] [frames]

<module>: a shot module on the path (code/examples/*.py, e.g. ex02_icecream) or "shots07" (the Short 07 example).
[frames]: optional comma list of frames to render instead of the whole shot.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "sets"), os.path.join(HERE, "..", "examples")]
import importlib  # noqa: E402

import bpy  # noqa: E402

import anim  # noqa: E402
import core  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:]
mod_name, sid, out = argv[0], argv[1], os.path.abspath(argv[2])
scale = int(argv[3]) if len(argv) > 3 else 100
samples = int(argv[4]) if len(argv) > 4 else 24
only = [int(x) for x in argv[5].split(",")] if len(argv) > 5 and argv[5] else None
os.makedirs(out, exist_ok=True)
mod = importlib.import_module(mod_name)

sc = core.reset()
if mod_name == "shots07":                       # the film's own module keeps its original interface
    cam = mod.setup(sc, samples, scale)
    build, light, kw = mod.BUILD[sid]
    anim.CAM_SCALE = mod.TIGHT.get(sid, 1.0)
    light(sc, **kw)
    update = build(sc, cam)
    a, b = mod.render_range(sid)
else:
    import shortkit
    cam = shortkit.setup(sc, samples, scale)
    update = mod.BUILD[sid](sc, cam)
    a, b = shortkit.render_range(mod.SHOTS, sid)
anim.install(update)
import physics  # noqa: E402
if physics.bake(sc, a, b):
    print("baked rigid bodies", a, b)
frames = only if only else list(range(a, b))
sc.render.image_settings.file_format = "JPEG"
sc.render.image_settings.quality = 95
for f in frames:
    sc.frame_set(f)
    sc.render.filepath = os.path.join(out, f"f{f:04d}.jpg")
    bpy.ops.render.render(write_still=True)
print("DONE", mod_name, sid, len(frames), "frames ->", out)
