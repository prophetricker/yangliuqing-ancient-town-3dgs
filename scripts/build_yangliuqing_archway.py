"""Build a Yangliuqing archway VR scene using licensed photo references as backdrop."""

from math import radians
from pathlib import Path
import sys

import bpy
from mathutils import Vector


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "scripts"))

from build_shijia_gate import (  # noqa: E402
    assign_material,
    bevel,
    cube,
    cylinder,
    curve_line,
    material,
    move_to_collection,
    point_at,
    sphere,
    torus,
)


SCENE_DIR = PROJECT_ROOT / "assets" / "scene"
PREVIEW_DIR = PROJECT_ROOT / "media" / "preview"
SCENE_DIR.mkdir(parents=True, exist_ok=True)
PREVIEW_DIR.mkdir(parents=True, exist_ok=True)


def add_photo_backdrop(collection):
    path = PREVIEW_DIR / "yangliuqing_archway_backdrop.png"
    if not path.exists():
        raise FileNotFoundError(path)

    bpy.ops.mesh.primitive_uv_sphere_add(segments=128, ring_count=64, radius=28, location=(0, -8, 2.4))
    backdrop = bpy.context.object
    backdrop.name = "LicensedPhotoReferenceBackdrop"
    move_to_collection(backdrop, collection)

    mat = bpy.data.materials.new("PhotoReferenceBackdrop")
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()
    tex = nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(path), check_existing=True)
    tex.interpolation = "Linear"
    emission = nodes.new("ShaderNodeEmission")
    emission.inputs["Strength"].default_value = 0.72
    output = nodes.new("ShaderNodeOutputMaterial")
    links.new(tex.outputs["Color"], emission.inputs["Color"])
    links.new(emission.outputs["Emission"], output.inputs["Surface"])
    backdrop.data.materials.append(mat)
    return backdrop


def add_arch_variant(collection, suffix, stone_mat, trim_mat, wood_mat, accent_mat, distressed=False):
    # Four columns and two openings keep the object recognizable at Quest resolution.
    for x in (-5.3, -1.8, 1.8, 5.3):
        cube(f"ArchColumn{suffix}_{x}", (x, 6.0, 3.35), (0.72, 0.92, 6.7), stone_mat, collection, 0.06)
        cube(f"ArchBase{suffix}_{x}", (x, 6.0, 0.35), (1.2, 1.25, 0.7), stone_mat, collection, 0.08)
        torus(f"ArchCapital{suffix}_{x}", (x, 5.48, 6.65), 0.36, 0.10, trim_mat, collection, rotation=(radians(90), 0, 0))

    cube(f"ArchLowerBeam{suffix}", (0, 6.0, 6.7), (12.0, 0.95, 0.55), trim_mat, collection, 0.05)
    cube(f"ArchPlaqueFrame{suffix}", (0, 5.46, 7.45), (3.9, 0.18, 1.1), trim_mat, collection, 0.04)
    cube(f"ArchPlaque{suffix}", (0, 5.34, 7.45), (3.2, 0.12, 0.72), wood_mat, collection, 0.02)

    cube(f"ArchUpperBeam{suffix}", (0, 6.0, 8.25), (12.8, 1.15, 0.42), stone_mat, collection, 0.05)
    cube(f"ArchRoofBase{suffix}", (0, 6.0, 8.58), (13.8, 1.8, 0.34), trim_mat, collection, 0.06)
    cylinder(f"ArchRoofRidge{suffix}", (0, 6.0, 9.12), 0.18, 13.8, stone_mat, collection, vertices=20, rotation=(0, radians(90), 0))

    for row in range(3):
        z = 8.72 + row * 0.16
        y = 5.35 + row * 0.20
        for i in range(14):
            x = -6.4 + i * 0.98
            tile = cube(f"ArchTile{suffix}_{row}_{i}", (x, y, z), (0.82, 0.42, 0.12), trim_mat, collection, 0.02)
            tile.rotation_euler[1] = radians(-8 + row * 4)

    for x in (-4.8, 4.8):
        sphere(f"ArchLantern{suffix}_{x}", (x, 5.27, 6.05), (0.32, 0.32, 0.55), accent_mat, collection)
        cylinder(f"ArchLanternTop{suffix}_{x}", (x, 5.27, 6.62), 0.09, 0.14, trim_mat, collection)
        for i in range(4):
            curve_line(
                f"ArchTassel{suffix}_{x}_{i}",
                [(x - 0.14 + i * 0.09, 5.27, 5.58), (x - 0.14 + i * 0.09, 5.27, 5.32)],
                accent_mat,
                collection,
                0.014,
            )

    # Decorative panels read well in the equirectangular preview and signal restoration work.
    for x in (-3.65, 3.65):
        for z in (7.18, 7.65):
            torus(f"ArchRelief{suffix}_{x}_{z}", (x, 5.29, z), 0.25, 0.055, accent_mat, collection, rotation=(radians(90), 0, 0))

    if distressed:
        crack_mat = material("YangliuqingCrackInk", (0.015, 0.012, 0.010), roughness=1.0)
        curve_line("YangliuqingCrackLeft", [(-5.05, 5.47, 5.7), (-4.82, 5.46, 5.0), (-5.02, 5.45, 4.2)], crack_mat, collection, 0.036)
        curve_line("YangliuqingCrackRight", [(5.0, 5.47, 6.0), (4.78, 5.46, 5.4), (5.05, 5.45, 4.7)], crack_mat, collection, 0.03)
        cube("YangliuqingFadedPlaque", (0, 5.27, 7.45), (2.45, 0.03, 0.08), crack_mat, collection, 0.01)


def add_title_text(collection, trim_mat):
    font_path = Path("C:/Windows/Fonts/simhei.ttf")
    if not font_path.exists():
        return
    bpy.ops.object.text_add(location=(0, 5.22, 7.46), rotation=(radians(90), 0, 0))
    text = bpy.context.object
    text.name = "YangliuqingPlaqueText"
    text.data.body = "御河故里"
    text.data.align_x = "CENTER"
    text.data.align_y = "CENTER"
    text.data.size = 0.42
    text.data.extrude = 0.014
    text.data.bevel_depth = 0.003
    text.data.font = bpy.data.fonts.load(str(font_path))
    assign_material(text, trim_mat)
    move_to_collection(text, collection)


def add_ground(collection, ground_mat):
    cube("YangliuqingGround", (0, 5.4, -0.14), (24, 18, 0.24), ground_mat, collection, 0.02)
    for x in range(-10, 11, 2):
        for y in range(0, 14, 2):
            tile = cube(f"YangliuqingGroundTile_{x}_{y}", (x, y, 0.02), (1.9, 1.9, 0.05), ground_mat, collection, 0.01)
            tile.rotation_euler[2] = radians(1 if (x + y) % 4 else -1)


def setup_scene():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    for collection in list(bpy.data.collections):
        if collection.name != "Collection":
            bpy.data.collections.remove(collection)

    root = bpy.context.scene.collection
    environment = bpy.data.collections.new("Environment")
    before = bpy.data.collections.new("BeforeState")
    restored = bpy.data.collections.new("RestoredState")
    root.children.link(environment)
    root.children.link(before)
    root.children.link(restored)

    wall_before = material("YangliuqingStoneBefore", (0.18, 0.20, 0.22), roughness=0.93)
    wall_after = material("YangliuqingStoneRestored", (0.65, 0.68, 0.67), roughness=0.70)
    trim_before = material("YangliuqingTrimBefore", (0.24, 0.14, 0.08), roughness=0.92)
    trim_after = material("YangliuqingTrimRestored", (0.05, 0.30, 0.72), roughness=0.54, metallic=0.08)
    wood_before = material("YangliuqingWoodBefore", (0.16, 0.025, 0.018), roughness=0.95)
    wood_after = material("YangliuqingWoodRestored", (0.72, 0.07, 0.025), roughness=0.58)
    accent_before = material("YangliuqingAccentBefore", (0.24, 0.03, 0.02), roughness=0.95)
    accent_after = material("YangliuqingAccentRestored", (0.98, 0.18, 0.03), roughness=0.46)
    ground_mat = material("YangliuqingGroundStone", (0.08, 0.095, 0.11), roughness=0.94)

    add_photo_backdrop(environment)
    add_ground(environment, ground_mat)
    add_arch_variant(before, "Before", wall_before, trim_before, wood_before, accent_before, distressed=True)
    add_arch_variant(restored, "", wall_after, trim_after, wood_after, accent_after, distressed=False)
    add_title_text(restored, trim_after)

    world = bpy.context.scene.world or bpy.data.worlds.new("World")
    bpy.context.scene.world = world
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.004, 0.008, 0.018, 1.0)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.12

    def area(name, location, energy, color, size):
        bpy.ops.object.light_add(type="AREA", location=location)
        light = bpy.context.object
        light.name = name
        light.data.energy = energy
        light.data.color = color
        light.data.shape = "DISK"
        light.data.size = size
        point_at(light, (0, 6, 4))
        move_to_collection(light, environment)

    area("YangliuqingWarmLight", (0, 0, 8), 1100, (1.0, 0.32, 0.12), 7)
    area("YangliuqingCoolLight", (0, 12, 9), 1500, (0.18, 0.42, 1.0), 10)
    area("YangliuqingFrontLight", (0, -5, 5), 850, (1.0, 0.68, 0.42), 6)

    bpy.ops.object.camera_add(location=(0, -8, 2.4))
    camera = bpy.context.object
    camera.name = "YangliuqingPanoramaCamera"
    camera.data.type = "PANO"
    camera.data.panorama_type = "EQUIRECTANGULAR"
    camera.data.lens = 18
    point_at(camera, (0, 6, 4.0))
    move_to_collection(camera, environment)
    bpy.context.scene.camera = camera

    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE_NEXT"
    scene.render.resolution_x = 1024
    scene.render.resolution_y = 512
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.fps = 24
    scene.frame_start = 1
    scene.frame_end = 1
    scene.render.film_transparent = False
    scene.render.filepath = str(PREVIEW_DIR / "yangliuqing_archway_after.png")

    for obj in list(before.objects):
        obj.hide_render = True
    for obj in list(restored.objects):
        obj.hide_render = False

    scene.frame_set(1)
    bpy.ops.wm.save_as_mainfile(filepath=str(SCENE_DIR / "yangliuqing_archway_base.blend"))
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    setup_scene()
