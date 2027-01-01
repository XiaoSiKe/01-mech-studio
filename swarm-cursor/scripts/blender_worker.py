"""Fixed Blender-side readback and export operations. No expression or script arguments."""

from pathlib import Path
import json, sys
import bpy, bmesh
from mathutils import Vector
from math import isfinite

if not bpy.app.background or "--" not in sys.argv:
    raise RuntimeError("Run from blender.py in an isolated Blender process")

task_path = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
job = json.loads(task_path.read_text(encoding="utf8"))
out = task_path.parent
scene = bpy.context.scene


def save_report(data):
    with (out / "result.json").open("x", encoding="utf8") as handle:
        json.dump(data, handle, ensure_ascii=False, allow_nan=False, indent=2)


def geometry_report():
    meshes = [o for o in scene.objects if o.type == "MESH"]
    mesh_data = {o.data.as_pointer(): o.data for o in meshes}
    bad = []
    for g in mesh_data.values():
        bm = bmesh.new()
        try:
            bm.from_mesh(g)
            if not bm.verts or not bm.faces or any(not e.is_manifold for e in bm.edges):
                bad.append(g.name)
        finally:
            bm.free()
    scene.frame_set(scene.frame_start)
    points = [o.matrix_world @ Vector(corner) for o in meshes for corner in o.bound_box]
    dims = (
        [
            round(
                (max(p[i] for p in points) - min(p[i] for p in points))
                * scene.unit_settings.scale_length
                * 1000,
                4,
            )
            for i in range(3)
        ]
        if points
        else None
    )
    ids = sorted(o["partID"] for o in meshes if "partID" in o)
    frames = sorted(
        set(
            [scene.frame_start, scene.frame_end]
            + [
                m.frame
                for m in scene.timeline_markers
                if scene.frame_start <= m.frame <= scene.frame_end
            ]
        )
    )
    readbacks = []
    for f in frames[:32]:
        scene.frame_set(f)
        if not all(isfinite(k) for ob in meshes for row in ob.matrix_world for k in row):
            raise ValueError(f"Non-finite transform at frame {f}")
        readbacks.append({"frame": f, "visible": sum(not o.hide_render for o in meshes)})
    scene.frame_set(scene.frame_start)
    return {
        "file": Path(bpy.data.filepath).name,
        "scene": scene.name,
        "mesh_objects": len(meshes),
        "mesh_data": len(mesh_data),
        "part_ids": ids,
        "dimensions_mm": dims,
        "triangles_before_modifiers": sum(
            max(0, len(f.vertices) - 2) for ob in meshes for f in ob.data.polygons
        ),
        "missing_materials": [
            o.name
            for o in meshes
            if not o.material_slots or all(s.material is None for s in o.material_slots)
        ],
        "non_manifold_base_meshes": bad,
        "frame_range": [scene.frame_start, scene.frame_end],
        "frame_checks": readbacks,
        "source": str(scene.get("source", "")),
        "camera": scene.camera.name if scene.camera else None,
        "materials": len(bpy.data.materials),
        "unpacked_libraries": len(bpy.data.libraries),
        "sample_objects": [o.name for o in meshes[:15]],
    }


def frame_camera(objects, eye):
    cam = scene.camera
    cam.animation_data_clear()
    cam.data.animation_data_clear()
    cam.rotation_mode = "QUATERNION"
    rotation = (-Vector(eye)).to_track_quat("-Z", "Y")
    cam.rotation_quaternion = rotation
    corners = [rotation.inverted() @ (o.matrix_world @ Vector(c)) for o in objects for c in o.bound_box]
    low = Vector(min(v[k] for v in corners) for k in range(3))
    high = Vector(max(v[k] for v in corners) for k in range(3))
    d = high - low
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = max(d.x, d.y * scene.render.resolution_x / scene.render.resolution_y) * 1.115
    cam.location = rotation @ ((high + low) / 2 + Vector((0, 0, cam.data.ortho_scale * 3)))
    cam.data.clip_start = cam.data.ortho_scale * 0.001
    cam.data.clip_end = cam.data.ortho_scale * 20


def preview(folder, frame, name, eye):
    scene.frame_set(frame)
    bpy.context.view_layer.update()
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 9
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 4
    scene.render.resolution_x = 1120
    scene.render.resolution_y = 800
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.film_transparent = False
    scene.render.use_stamp = False
    meshes = [o for o in scene.objects if o.type == "MESH" and not o.hide_render]
    frame_camera(meshes, eye)
    # A dark camera backdrop leaves the actual studio lighting untouched.
    nt = scene.world.node_tree
    nodes = nt.nodes
    old = nodes.get("Background")
    if old and not nodes.get("Workshop background"):
        rays = nodes.new("ShaderNodeLightPath")
        back = nodes.new("ShaderNodeBackground")
        back.name = "Workshop background"
        back.inputs[0].default_value = (0.007, 0.014, 0.026, 1)
        mix = nodes.new("ShaderNodeMixShader")
        nt.links.new(rays.outputs["Is Camera Ray"], mix.inputs[0])
        nt.links.new(old.outputs[0], mix.inputs[1])
        nt.links.new(back.outputs[0], mix.inputs[2])
        output = next(n for n in nodes if n.type == "OUTPUT_WORLD" and n.is_active_output)
        nt.links.new(mix.outputs[0], output.inputs["Surface"])
    scene.render.filepath = str(folder / name)
    bpy.ops.render.render(write_still=True)


def coupling_dimensions(objs):
    from math import hypot, degrees, atan2

    # Read base dimensions from actual mesh coordinates in the two delivered files.
    flange = next(o for o in objs if o.name.startswith("A01-001 "))
    pts = [flange.matrix_world @ v.co for v in flange.data.vertices]
    radial = [hypot(v.y, v.z) * 1000 for v in pts]
    shanks = [o for o in objs if o.name.startswith("D01-")]
    if not shanks:
        raise ValueError("No coupling bolts")
    centers = []
    for o in shanks:
        p = [o.matrix_world @ Vector(v) for v in o.bound_box]
        y = sum(v.y for v in p) / len(p)
        z = sum(v.z for v in p) / len(p)
        centers.append((degrees(atan2(z, y)) % 360, hypot(y, z) * 2000))
    centers.sort()
    return {
        "diameter": round(max(radial) * 2, 4),
        "bore": round(min(radial) * 2, 4),
        "bolts": len(centers),
        "pitch": round(sum(t[1] for t in centers) / len(centers), 4),
        "max_pitch_deviation_mm": round(max(t[1] for t in centers) - min(t[1] for t in centers), 5),
        "max_index_error_deg": round(
            max(
                abs((t[0] - centers[i - 1][0]) % 360 - 360 / len(centers)) for i, t in enumerate(centers)
            ),
            5,
        ),
    }


def run():
    global scene
    data = {
        "blender_version": bpy.app.version_string,
        "mode": "isolated-background",
        "background": bool(bpy.app.background),
    }
    if job["action"] == "probe":
        data.update(
            connected=True,
            scene=scene.name,
            objects=len(scene.objects),
            capabilities=["assembly", "readback", "png", "glb"],
        )
    else:
        bpy.ops.wm.open_mainfile(filepath=job["file"], load_ui=False, use_scripts=False)
        scene = bpy.context.scene
        data.update(geometry_report())
        fc = job.get("coupling") or (
            data["source"].startswith("FC01 / ")
            and "A01-001" in data["part_ids"]
            and "D01-001" in data["part_ids"]
        )
        if fc:
            data["dimensions_blend"] = coupling_dimensions(
                [o for o in scene.objects if o.type == "MESH"]
            )
        if job["action"] == "deliver":
            folder = Path(job["file"]).parent
            if job.get("glb"):
                # Snapshot of frame 1 with evaluated bevels. Keep cameras, actions and lights in the .blend.
                glb = folder / "assembly.glb"
                if glb.exists():
                    raise FileExistsError(str(glb))
                result = bpy.ops.export_scene.gltf(
                    filepath=str(glb),
                    export_format="GLB",
                    export_apply=True,
                    export_animations=False,
                    export_cameras=False,
                    export_lights=False,
                    export_current_frame=True,
                )
                if "FINISHED" not in result or glb.read_bytes()[:4] != b"glTF":
                    raise RuntimeError("GLB export failed")
                data["glb"] = glb.name
            if job.get("preview"):
                c = job.get("coupling", False)
                preview(folder, 1, "assembly.png", (-1.3, -1.16, 0.76) if c else (-0.59, -1, 0.49))
                preview(folder, 181, "exploded.png", (-0.59, -1, 0.52))
                data["previews"] = ["assembly.png", "exploded.png"]
            if job.get("glb"):
                # This process was started just for validation. The saved source is never overwritten.
                bpy.ops.wm.read_factory_settings(use_empty=True)
                imported = bpy.ops.import_scene.gltf(filepath=str(glb))
                if "FINISHED" not in imported:
                    raise RuntimeError("Cannot read exported GLB")
                bpy.context.view_layer.update()
                output = [o for o in bpy.context.scene.objects if o.type == "MESH"]
                data["glb_mesh_objects"] = len(output)
                if fc:
                    data["dimensions_glb"] = coupling_dimensions(output)
    save_report(data)


run()
