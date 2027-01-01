"""Render stills from a blender_build.py scene. Never saves over the source file."""

import bpy, sys, json
from pathlib import Path
from mathutils import Vector

if not bpy.app.background or "--" not in sys.argv:
    raise RuntimeError("Background Blender process required")
folder = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
folder.mkdir(parents=True, exist_ok=False)
s = bpy.context.scene
s.render.use_stamp_filename = False
parts = [o for o in s.objects if "partID" in o]
assert parts and s.get("source")
cam = s.camera
# The renderer re-evaluates keyframes. Isolate only the look-development overrides in memory.
cam.animation_data_clear()
cam.data.animation_data_clear()
for o in parts:
    o.animation_data_clear()
    o.hide_viewport = False
    o.hide_render = False
s.render.resolution_x = 1500
s.render.resolution_y = 970
s.cycles.samples = 12


def render(name, frame, view=None, groups=None):
    s.frame_set(frame)
    for o in parts:
        o.hide_render = groups is not None and o["group"] not in groups
    if view:
        cam.rotation_quaternion = (-Vector(view)).to_track_quat("-Z", "Y")
    bpy.context.view_layer.update()
    q = cam.rotation_quaternion.copy()
    proj = q.inverted()
    vv = [proj @ (o.matrix_world @ Vector(b)) for o in parts if not o.hide_render for b in o.bound_box]
    lo = Vector([min(p[i] for p in vv) for i in range(3)])
    hi = Vector([max(p[i] for p in vv) for i in range(3)])
    cam.data.ortho_scale = max(
        (hi.x - lo.x) * 1.045, (hi.y - lo.y) * s.render.resolution_x / s.render.resolution_y * 1.06
    )
    cam.location = q @ ((hi + lo) * 0.5 + Vector((0, 0, cam.data.ortho_scale * 3)))
    s.render.filepath = str(folder / (name + ".png"))
    bpy.ops.render.render(write_still=True)
    print(name, "visible", sum(not o.hide_render for o in parts))


render("assembly", 1, (-0.54, -1, 0.48))
render("exploded", 197, (-0.46, -1, 0.38))
render("power", 350, (-0.66, -1, 0.48), json.loads(s.get("flow", "[]")) or None)
render("front", 90, (0.20, -1, 0.11))
if {"rotor", "hood", "gear", "frame", "wheel", "belt"}.issubset({o["group"] for o in parts}):
    render("blades", 42, (-0.75, -1, 0.29), ["rotor"])
    render("clearance", 65, (-1, -0.045, 0.015), ["rotor", "hood"])
    render("pulley", 87, (-1, -0.3, 0.22), ["belt"])
    render("brace", 28, (-0.86, -1, 0.82), ["frame", "gear", "wheel"])
