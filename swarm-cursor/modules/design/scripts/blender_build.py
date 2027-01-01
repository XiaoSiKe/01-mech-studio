"""Run only in a fresh Blender background process. Blender 5.x and 4.x mesh support."""

import sys, math, json
from pathlib import Path
import bpy, bmesh
from mathutils import Vector, Matrix
from mathutils.geometry import tessellate_polygon

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from mechanism import read

if not bpy.app.background or "--" not in sys.argv:
    raise RuntimeError(
        "Use blender --background --factory-startup --python-exit-code 1 --python blender_build.py -- input.json output.blend"
    )
src, dest = map(lambda s: Path(s).resolve(), sys.argv[sys.argv.index("--") + 1 :][:2])
if dest.exists() or dest.suffix.lower() != ".blend":
    raise ValueError("Choose an unused .blend path")
d = read(src)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.use_stamp_filename = False
scene.unit_settings.system = "METRIC"
scene.unit_settings.length_unit = "MILLIMETERS"
scene.render.fps = 30
scene.frame_start = 1
scene.frame_end = 480
scene.render.resolution_x = 1920
scene.render.resolution_y = 1080
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.film_transparent = True
scene.render.filepath = "//renders/frame_"
scene.render.engine = "CYCLES"
scene.cycles.samples = 24
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 6
scene.world = bpy.data.worlds.new("Studio")
if bpy.app.version < (5, 0, 0):
    scene.world.use_nodes = True
scene.world.node_tree.nodes.get("Background").inputs[0].default_value = (0.78, 0.86, 1, 1)
scene.world.node_tree.nodes.get("Background").inputs[1].default_value = 0.42
scene.view_settings.view_transform = "AgX"
try:
    scene.view_settings.look = "AgX - Medium High Contrast"
except:
    pass


def collection(name):
    c = bpy.data.collections.new(name)
    scene.collection.children.link(c)
    return c


def add(c, name, data=None):
    obj = bpy.data.objects.new(name, data)
    c.objects.link(obj)
    return obj


def v(p):
    return Vector(p) * 0.001


def circle(x, y, r):
    return [(x + r * math.cos(i * math.pi / 40), y + r * math.sin(i * math.pi / 40)) for i in range(80)]


def area(points):
    return sum(x * t - y * s for (x, y), (s, t) in zip(points, points[1:] + points[:1])) * 0.5


def mesh(p):
    o = p["outer"]
    loops = [o if isinstance(o, list) else circle(0, 0, o)]
    loops += [circle(*t) for t in p["holes"]]
    if p["void"]:
        loops.append(p["void"])
    curves = []
    points = []
    walls = []
    for k, L in enumerate(loops):
        if (area(L) < 0) == (k == 0):
            L = L[::-1]
        base = len(points)
        curves.append([Vector((x * 0.001, y * 0.001, 0)) for x, y in L])
        points.extend(curves[-1])
        walls.extend((base + i, base + (i + 1) % len(L)) for i in range(len(L)))
    n = len(points)
    height = p["h"] * 0.0005
    faces = [(a, b, b + n, a + n) for a, b in walls]
    caps = tessellate_polygon(curves)
    for tri in caps:
        a, b, c = tri if isinstance(tri[0], int) else [points.index(x) for x in tri]
        if (points[b] - points[a]).cross(points[c] - points[a]).z < 0:
            b, c = c, b
        faces.extend(((a + n, b + n, c + n), (c, b, a)))
    geom = bpy.data.meshes.new(p["key"])
    geom.from_pydata([(t.x, t.y, z) for z in [-height, height] for t in points], [], faces)
    geom.update()
    check = bmesh.new()
    check.from_mesh(geom)
    want = (abs(area(loops[0])) - sum(abs(area(L)) for L in loops[1:])) * p["h"] * 1e-9
    if any(not e.is_manifold for e in check.edges) or not math.isclose(
        want, check.calc_volume(), rel_tol=2e-4
    ):
        raise ValueError("Tessellation error " + p["key"])
    # Clean up long sliver triangles around holes before the live bevel.
    # Keep the result only if its volume and manifold topology are unchanged.
    if len(p["holes"]) > 1:
        bmesh.ops.dissolve_limit(
            check,
            angle_limit=0.0001,
            verts=list(check.verts),
            edges=list(check.edges),
            use_dissolve_boundaries=False,
        )
        check.normal_update()
        if all(e.is_manifold for e in check.edges) and math.isclose(
            want, check.calc_volume(), rel_tol=2e-4
        ):
            check.to_mesh(geom)
            geom.update()
    check.free()
    if isinstance(o, (float, int)) and o > 0:
        for polygon in geom.polygons:
            polygon.use_smooth = abs(polygon.normal.z) < 0.01
    return geom


def linear(x):
    return x / 12.92 if x < 0.04045 else ((x + 0.055) / 1.055) ** 2.4


def material(c):
    rgb = [linear(int(c[i : i + 2], 16) / 255) for i in [1, 3, 5]] + [1]
    mat = bpy.data.materials.new(c)
    if bpy.app.version < (5, 0, 0):
        mat.use_nodes = True
    mat.diffuse_color = rgb
    m = mat.node_tree.nodes.get("Principled BSDF")
    m.inputs["Base Color"].default_value = rgb
    m.inputs["Metallic"].default_value = 0.5 if sum(rgb[:3]) > 0.15 else 0.22
    m.inputs["Roughness"].default_value = 0.34 if sum(rgb[:3]) > 0.12 else 0.49
    return mat


groups = {k: collection("%02d  %s" % (i + 1, g["name"])) for i, (k, g) in enumerate(d["groups"].items())}
rig = collection("运动控制")
studio = collection("摄影棚")
geoms = {}
mats = {}
drivers = {}
parts = []


def insert(obj, key, frame):
    obj.keyframe_insert(data_path=key, frame=frame)


def driven(p):
    k = (p["drive"], tuple(p["spread"]))
    if k in drivers:
        return drivers[k]
    m = d["drives"].get(k[0])
    pivot = v(m["pivot"]) if m and m["kind"] == "rotate" else Vector()
    ctrl = add(rig, "Pivot_%03d_%s" % (len(drivers) + 1, k[0] or "fixed"))
    ctrl.empty_display_size = 0.018
    ctrl.empty_display_type = "PLAIN_AXES"
    drivers[k] = (ctrl, pivot)
    for f, u in [(1, 0), (110, 0), (181, 1), (218, 1), (288, 0), (480, 0)]:
        ctrl.location = pivot + v(p["spread"]) * u
        insert(ctrl, "location", f)
    if m:
        motion = add(rig, "Motion_%03d_%s" % (len(drivers), k[0]))
        motion.parent = ctrl
        motion.empty_display_size = 0.012
        axis = "xyz".index(m["axis"])
        if m["kind"] == "rotate":
            for f in range(1, 481, 1):
                motion.rotation_euler[axis] = (f - 1) / 30 * d["slow"] * m["rpm"] * math.pi / 30
                motion.keyframe_insert(data_path="rotation_euler", index=axis, frame=f)
        else:
            for f in range(1, 481):
                motion.location[axis] = (
                    0.0005
                    * m["stroke"]
                    * (1 - math.cos(math.radians(m["phase"] + (f - 1) / 30 * d["slow"] * 6 * m["cpm"])))
                )
                motion.keyframe_insert(data_path="location", index=axis, frame=f)
        drivers[k] = (motion, pivot)
    return drivers[k]


for p in d["parts"]:
    k = p["key"]
    c = p["color"]
    if c not in mats:
        mats[c] = material(c)
    if k not in geoms:
        geoms[k] = mesh(p)
        geoms[k].materials.append(mats[c])
    ob = add(groups[p["group"]], p["id"] + " " + p["label"], geoms[k])
    ob["partID"] = p["id"]
    ob["group"] = p["group"]
    ob["drawing"] = k
    parent, org = driven(p)
    ob.parent = parent
    ob.location = v(p["p"]) - org
    ob.rotation_mode = "QUATERNION"
    ob.rotation_quaternion = Matrix(p["basis"]).transposed().to_quaternion()
    bevel = ob.modifiers.new("展示倒角", "BEVEL")
    bevel.width = 0.0 if len(p["holes"]) > 1 else min(0.0017, p["h"] * 0.00011)
    bevel.segments = 3
    bevel.harden_normals = False
    bevel.use_clamp_overlap = True
    bevel.limit_method = "ANGLE"
    bevel.angle_limit = 0.38
    parts.append(ob)
scene.frame_set(1)
bpy.context.view_layer.update()
bbox = [o.matrix_world @ Vector(c) for o in parts for c in o.bound_box]
lo = Vector([min(x[i] for x in bbox) for i in range(3)])
hi = Vector([max(x[i] for x in bbox) for i in range(3)])
center = (hi + lo) * 0.5
span = max(hi - lo)


def light(name, delta, size, power, color):
    l = bpy.data.lights.new(name, "AREA")
    l.energy = power * span**2
    l.shape = "DISK"
    l.size = size * span
    l.color = color
    o = add(studio, name, l)
    o.location = center + Vector(delta) * span
    o.rotation_euler = (center - o.location).to_track_quat("-Z", "Y").to_euler()


light("柔光主灯", (-0.85, -1.1, 1.7), 1.5, 100, (1, 0.94, 0.83))
light("冷光补灯", (1.7, -0.6, 0.8), 1, 68, (0.75, 0.86, 1))
light("后轮廓光", (0, 1.15, 1.6), 0.85, 148, (1, 1, 0.98))
camera = add(studio, "结构展示相机", bpy.data.cameras.new("正交镜头"))
scene.camera = camera
camera.data.type = "ORTHO"
camera.data.clip_end = max(200, span * 30)
camera.data.clip_start = span * 0.001
camera.rotation_mode = "QUATERNION"
for f, x, y, z, scale in [
    (1, -0.56, -1, 0.48, 1.24),
    (110, 0.15, -1, 0.24, 1.21),
    (181, -0.63, -1, 0.39, 1.67),
    (218, -0.7, -1, 0.44, 1.67),
    (288, -0.87, -1, 0.35, 1.26),
    (325, -0.7, -1, 0.26, 1.22),
    (406, -0.24, -1, 0.16, 1.17),
    (480, -0.56, -1, 0.48, 1.24),
]:
    target = center + Vector((min(0, x * 0.13), 0, -0.065 if f in (325, 406) else -0.008)) * span
    camera.location = target + Vector((x, y, z)) * span * 3
    camera.rotation_quaternion = (target - camera.location).to_track_quat("-Z", "Y")
    camera.data.ortho_scale = span * scale
    insert(camera, "location", f)
    insert(camera, "rotation_quaternion", f)
    insert(camera.data, "ortho_scale", f)
for ob in parts:
    if d.get("flow") and ob["group"] not in d["flow"]:
        for f, state in [(1, False), (316, True), (411, False)]:
            ob.hide_render = state
            ob.hide_viewport = state
            insert(ob, "hide_render", f)
            insert(ob, "hide_viewport", f)
for name, f in [
    ("整机运行", 1),
    ("分解装配", 110),
    ("展开", 181),
    ("复位", 218),
    ("传动路径", 316),
    ("整机回看", 411),
]:
    scene.timeline_markers.new(name, frame=f)
scene["flow"] = json.dumps(d.get("flow", []))
scene["source"] = d["code"] + " / " + d["rev"]
scene["slow_ratio"] = d["slow"]
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type == "VIEW_3D":
            space = area.spaces.active
            space.overlay.show_overlays = False
            space.shading.color_type = "MATERIAL"
            space.region_3d.view_perspective = "CAMERA"
            space.region_3d.view_camera_zoom = 8
scene.frame_set(1)
bpy.context.view_layer.update()
dest.parent.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(dest), compress=True)
print("mesh instances", len(parts), "definitions", len(geoms), "extent", hi - lo)
