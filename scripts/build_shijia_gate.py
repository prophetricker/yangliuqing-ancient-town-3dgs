"""Build a compact, stylized Shijia Mansion gate scene for VR previsualization."""

from pathlib import Path
from math import radians

import bpy
from mathutils import Vector


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SCENE_DIR = PROJECT_ROOT / "assets" / "scene"
PREVIEW_DIR = PROJECT_ROOT / "media" / "preview"
SCENE_DIR.mkdir(parents=True, exist_ok=True)
PREVIEW_DIR.mkdir(parents=True, exist_ok=True)


def material(name, color, roughness=0.7, metallic=0.0):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1.0)
    mat.use_nodes = True
    principled = mat.node_tree.nodes.get("Principled BSDF")
    principled.inputs["Base Color"].default_value = (*color, 1.0)
    principled.inputs["Roughness"].default_value = roughness
    principled.inputs["Metallic"].default_value = metallic
    return mat


def add_brick_shader(mat, color1, color2, mortar):
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    principled = nodes.get("Principled BSDF")
    brick = nodes.new("ShaderNodeTexBrick")
    brick.inputs["Color1"].default_value = (*color1, 1.0)
    brick.inputs["Color2"].default_value = (*color2, 1.0)
    brick.inputs["Mortar"].default_value = (*mortar, 1.0)
    brick.inputs["Scale"].default_value = 8.0
    brick.inputs["Mortar Size"].default_value = 0.03
    brick.inputs["Mortar Smooth"].default_value = 0.02
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.22
    bump.inputs["Distance"].default_value = 0.08
    links.new(brick.outputs["Color"], principled.inputs["Base Color"])
    links.new(brick.outputs["Fac"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], principled.inputs["Normal"])


def move_to_collection(obj, collection):
    for current in list(obj.users_collection):
        current.objects.unlink(obj)
    collection.objects.link(obj)


def assign_material(obj, mat):
    obj.data.materials.clear()
    obj.data.materials.append(mat)


def bevel(obj, amount=0.05):
    modifier = obj.modifiers.new(name="SoftEdges", type="BEVEL")
    modifier.width = amount
    modifier.segments = 2


def cube(name, location, dimensions, mat, collection, bevel_amount=0.04):
    bpy.ops.mesh.primitive_cube_add(location=location)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = dimensions
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    assign_material(obj, mat)
    bevel(obj, bevel_amount)
    move_to_collection(obj, collection)
    return obj


def cylinder(name, location, radius, depth, mat, collection, vertices=24, rotation=None):
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=vertices,
        radius=radius,
        depth=depth,
        location=location,
        rotation=rotation or (0, 0, 0),
    )
    obj = bpy.context.object
    obj.name = name
    assign_material(obj, mat)
    bevel(obj, min(radius * 0.14, 0.05))
    move_to_collection(obj, collection)
    return obj


def sphere(name, location, scale, mat, collection):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1.0, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    assign_material(obj, mat)
    move_to_collection(obj, collection)
    return obj


def cone(name, location, radius1, radius2, depth, mat, collection, rotation=None):
    bpy.ops.mesh.primitive_cone_add(
        vertices=20,
        radius1=radius1,
        radius2=radius2,
        depth=depth,
        location=location,
        rotation=rotation or (0, 0, 0),
    )
    obj = bpy.context.object
    obj.name = name
    assign_material(obj, mat)
    bevel(obj, 0.025)
    move_to_collection(obj, collection)
    return obj


def torus(name, location, major_radius, minor_radius, mat, collection, rotation=None):
    bpy.ops.mesh.primitive_torus_add(
        major_radius=major_radius,
        minor_radius=minor_radius,
        major_segments=24,
        minor_segments=8,
        location=location,
        rotation=rotation or (0, 0, 0),
    )
    obj = bpy.context.object
    obj.name = name
    assign_material(obj, mat)
    move_to_collection(obj, collection)
    return obj


def curve_line(name, points, mat, collection, bevel_depth=0.025):
    data = bpy.data.curves.new(name=name, type="CURVE")
    data.dimensions = "3D"
    data.bevel_depth = bevel_depth
    data.bevel_resolution = 2
    spline = data.splines.new("POLY")
    spline.points.add(len(points) - 1)
    for point, coords in zip(spline.points, points):
        point.co = (*coords, 1.0)
    obj = bpy.data.objects.new(name, data)
    collection.objects.link(obj)
    assign_material(obj, mat)
    return obj


def add_lion(prefix, x, collection, stone_mat, accent_mat):
    sphere(prefix, (x, 1.1, 1.0), (0.85, 0.65, 1.1), stone_mat, collection)
    sphere(f"{prefix}_Head", (x, 1.0, 2.15), (0.62, 0.55, 0.62), stone_mat, collection)
    sphere(f"{prefix}_Mane", (x, 0.85, 2.35), (0.74, 0.25, 0.74), stone_mat, collection)
    sphere(f"{prefix}_Snout", (x, 0.45, 2.13), (0.32, 0.25, 0.25), stone_mat, collection)
    sphere(f"{prefix}_Nose", (x, 0.23, 2.18), (0.11, 0.08, 0.08), accent_mat, collection)
    for offset in (-0.3, 0.3):
        sphere(f"{prefix}_Eye_{offset}", (x + offset, 0.48, 2.35), (0.07, 0.05, 0.07), accent_mat, collection)
    for offset in (-0.35, 0.35):
        sphere(f"{prefix}_Paw_{offset}", (x + offset, 0.38, 0.28), (0.3, 0.32, 0.2), stone_mat, collection)
    cone(f"{prefix}_Crown", (x, 0.94, 2.95), 0.23, 0.02, 0.4, accent_mat, collection)


def add_gate_variant(collection, suffix, wall_mat, stone_mat, wood_mat, trim_mat, accent_mat, distressed=False):
    wall = cube(f"GateWall{suffix}", (0, 2.6, 3.2), (18, 0.65, 6.4), wall_mat, collection, 0.08)
    door_frame = cube(f"DoorFrame{suffix}", (0, 2.18, 2.7), (4.8, 0.42, 5.2), trim_mat, collection, 0.04)
    door = cube(f"MainDoor{suffix}", (0, 1.93, 2.45), (3.75, 0.18, 4.55), wood_mat, collection, 0.03)
    for x in (-1.35, -0.45, 0.45, 1.35):
        cylinder(f"DoorStud{suffix}_{x}", (x, 1.81, 2.45), 0.08, 0.08, accent_mat, collection, vertices=16, rotation=(radians(90), 0, 0))
    lintel = cube(f"Lintel{suffix}", (0, 1.9, 5.3), (4.8, 0.25, 0.45), trim_mat, collection, 0.04)

    roof_base = cube(f"RoofTrim{suffix}", (0, 2.55, 6.55), (19.0, 1.2, 0.35), stone_mat, collection, 0.08)
    ridge = cylinder(f"RoofRidge{suffix}", (0, 2.55, 7.12), 0.24, 18.8, stone_mat, collection, vertices=20, rotation=(0, radians(90), 0))
    for row in range(3):
        z = 6.78 + row * 0.16
        y = 2.2 + row * 0.18
        for i in range(15):
            x = -8.4 + i * 1.2
            tile = cube(f"Tile{suffix}_{row}_{i}", (x, y, z), (1.0, 0.42, 0.12), stone_mat, collection, 0.025)
            tile.rotation_euler[1] = radians(-8 + row * 4)

    for i in range(9):
        x = -4.0 + i * 1.0
        torus(f"Relief{suffix}_{i}", (x, 1.78, 5.85), 0.34, 0.08, trim_mat, collection, rotation=(radians(90), 0, 0))

    for x in (-2.2, 2.2):
        sphere(f"LanternBody{suffix}_{x}", (x, 1.35, 4.35), (0.42, 0.42, 0.58), accent_mat, collection)
        cylinder(f"LanternTop{suffix}_{x}", (x, 1.35, 4.98), 0.1, 0.12, trim_mat, collection)
        for i in range(5):
            curve_line(f"Tassel{suffix}_{x}_{i}", [(x - 0.2 + i * 0.1, 1.35, 3.82), (x - 0.2 + i * 0.1, 1.35, 3.48)], accent_mat, collection, 0.018)

    add_lion(f"StoneLionLeft{suffix}", -5.1, collection, stone_mat, accent_mat)
    add_lion(f"StoneLionRight{suffix}", 5.1, collection, stone_mat, accent_mat)

    if distressed:
        crack_mat = material("CrackInk", (0.025, 0.018, 0.015), roughness=1.0)
        curve_line("CrackLeft", [(-5.0, 2.24, 4.8), (-4.75, 2.21, 4.2), (-4.95, 2.20, 3.5), (-4.55, 2.20, 2.8)], crack_mat, collection, 0.035)
        curve_line("CrackRight", [(5.4, 2.22, 5.0), (5.25, 2.21, 4.5), (5.55, 2.20, 3.9)], crack_mat, collection, 0.03)
        cube("FadedPanel", (0, 1.78, 5.31), (2.5, 0.04, 0.16), crack_mat, collection, 0.01)


def add_ground(collection, tile_mat, accent_mat):
    cube("CourtyardGround", (0, -0.5, -0.12), (24, 20, 0.24), tile_mat, collection, 0.02)
    for x in range(-10, 11, 2):
        for y in range(-7, 9, 2):
            tile = cube(f"GroundTile_{x}_{y}", (x, y, 0.02), (1.9, 1.9, 0.05), tile_mat, collection, 0.01)
            tile.rotation_euler[2] = radians(1 if (x + y) % 4 else -1)
    for x in (-9, 9):
        cube(f"SidePillar_{x}", (x, 2.65, 3.8), (0.5, 0.8, 7.6), accent_mat, collection, 0.06)


def point_at(obj, target):
    direction = Vector(target) - obj.location
    obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def setup_scene():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    for collection in list(bpy.data.collections):
        if collection.name != "Collection":
            bpy.data.collections.remove(collection)

    root = bpy.context.scene.collection
    before = bpy.data.collections.new("BeforeState")
    restored = bpy.data.collections.new("RestoredState")
    root.children.link(before)
    root.children.link(restored)

    wall_before = material("StoneBefore", (0.13, 0.15, 0.17), roughness=0.92)
    wall_after = material("StoneRestored", (0.22, 0.24, 0.26), roughness=0.78)
    stone_before = material("CarvingBefore", (0.18, 0.17, 0.16), roughness=0.92)
    stone_after = material("CarvingRestored", (0.5, 0.42, 0.3), roughness=0.68)
    wood_before = material("WoodBefore", (0.18, 0.035, 0.025), roughness=0.95)
    wood_after = material("WoodRestored", (0.5, 0.055, 0.025), roughness=0.64)
    trim_before = material("TrimBefore", (0.24, 0.15, 0.09), roughness=0.92)
    trim_after = material("TrimRestored", (0.78, 0.42, 0.08), roughness=0.55, metallic=0.12)
    accent_before = material("AccentBefore", (0.22, 0.025, 0.015), roughness=0.95)
    accent_after = material("AccentRestored", (0.85, 0.045, 0.018), roughness=0.48)
    ground_mat = material("GroundStone", (0.075, 0.09, 0.105), roughness=0.95)

    add_ground(restored, ground_mat, stone_after)
    add_gate_variant(before, "Before", wall_before, stone_before, wood_before, trim_before, accent_before, distressed=True)
    add_gate_variant(restored, "", wall_after, stone_after, wood_after, trim_after, accent_after, distressed=False)
    add_brick_shader(wall_before, (0.13, 0.14, 0.15), (0.20, 0.21, 0.22), (0.035, 0.032, 0.03))
    add_brick_shader(wall_after, (0.30, 0.32, 0.34), (0.46, 0.48, 0.50), (0.075, 0.068, 0.06))

    font_path = Path("C:/Windows/Fonts/simhei.ttf")
    if font_path.exists():
        bpy.ops.object.text_add(location=(0, 1.72, 5.30), rotation=(radians(90), 0, 0))
        plaque_text = bpy.context.object
        plaque_text.name = "ShijiaPlaqueText"
        plaque_text.data.body = "石家大院"
        plaque_text.data.align_x = "CENTER"
        plaque_text.data.align_y = "CENTER"
        plaque_text.data.size = 0.58
        plaque_text.data.extrude = 0.018
        plaque_text.data.bevel_depth = 0.004
        plaque_text.data.font = bpy.data.fonts.load(str(font_path))
        assign_material(plaque_text, trim_after)
        move_to_collection(plaque_text, restored)

    bpy.ops.object.empty_add(type="PLAIN_AXES", location=(0, 2, 3))
    state_marker = bpy.context.object
    state_marker.name = "RestorationTimeline"
    state_marker.empty_display_size = 0.2
    move_to_collection(state_marker, restored)

    world = bpy.context.scene.world or bpy.data.worlds.new("World")
    bpy.context.scene.world = world
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.008, 0.015, 0.035, 1.0)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.24

    def area(name, location, energy, color, size):
        bpy.ops.object.light_add(type="AREA", location=location)
        light = bpy.context.object
        light.name = name
        light.data.energy = energy
        light.data.color = color
        light.data.shape = "DISK"
        light.data.size = size
        point_at(light, (0, 2.0, 3.0))
        move_to_collection(light, restored)

    area("WarmGateLight", (0, -4, 7), 1200, (1.0, 0.42, 0.16), 8)
    area("CoolRimLight", (0, 8, 8), 1500, (0.2, 0.42, 1.0), 10)
    area("SoftFrontLight", (0, -8, 4), 700, (1.0, 0.72, 0.48), 5)

    bpy.ops.object.camera_add(location=(0, -10.5, 3.1))
    camera = bpy.context.object
    camera.name = "PanoramaCamera"
    camera.data.type = "PANO"
    camera.data.panorama_type = "EQUIRECTANGULAR"
    camera.data.lens = 38
    point_at(camera, (0, 2.2, 3.2))
    move_to_collection(camera, restored)
    bpy.context.scene.camera = camera

    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE_NEXT"
    scene.render.resolution_x = 1024
    scene.render.resolution_y = 512
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.fps = 24
    scene.frame_start = 1
    scene.frame_end = 1440
    scene.render.film_transparent = False
    scene.render.filepath = str(PREVIEW_DIR / "shijia_gate_preview_equirectangular.png")

    for obj in list(before.objects):
        obj.hide_render = True
    for obj in list(restored.objects):
        obj.hide_render = False

    scene.frame_set(90)
    bpy.ops.wm.save_as_mainfile(filepath=str(SCENE_DIR / "shijia_gate_base.blend"))
    bpy.ops.render.render(write_still=True)
    scene.frame_set(1)
    bpy.ops.wm.save_as_mainfile(filepath=str(SCENE_DIR / "shijia_gate_base.blend"))


if __name__ == "__main__":
    setup_scene()
