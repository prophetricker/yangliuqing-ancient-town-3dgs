"""Build a room-scale VR scene from the user's multi-view room photos."""

from math import radians
from pathlib import Path
import sys

import bpy
import bmesh
from mathutils import Vector


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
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


SCENE_DIR = ROOT / "assets" / "scene"
PREVIEW_DIR = ROOT / "media" / "preview"
PHOTO_DIR = ROOT / "assets" / "room_photos" / "derived"
SCENE_DIR.mkdir(parents=True, exist_ok=True)
PREVIEW_DIR.mkdir(parents=True, exist_ok=True)


def add_door(collection, mats):
    body = cube("RoomDoor", (-1.75, 2.40, 1.15), (1.05, 0.10, 2.25), mats["white"], collection, 0.025)
    for z, h in ((0.65, 0.35), (1.18, 0.55), (1.85, 0.32)):
        panel = cube(f"RoomDoorPanel_{z}", (-1.75, 2.335, z), (0.66, 0.025, h), mats["trim"], collection, 0.018)
        panel.rotation_euler[1] = radians(0)
    cube("RoomDoorFrameTop", (-1.75, 2.28, 2.34), (1.38, 0.18, 0.12), mats["white"], collection, 0.025)
    cube("RoomDoorFrameLeft", (-2.39, 2.28, 1.2), (0.12, 0.18, 2.28), mats["white"], collection, 0.02)
    cube("RoomDoorFrameRight", (-1.11, 2.28, 1.2), (0.12, 0.18, 2.28), mats["white"], collection, 0.02)
    cylinder("RoomDoorHandle", (-1.39, 2.23, 1.16), 0.07, 0.08, mats["metal"], collection, vertices=20, rotation=(radians(90), 0, 0))


def add_wardrobe(collection, mats):
    cube("WardrobeBody", (0.55, 2.12, 1.22), (2.25, 0.58, 2.35), mats["white"], collection, 0.06)
    cube("WardrobeCrown", (0.55, 1.98, 2.44), (2.55, 0.70, 0.20), mats["trim"], collection, 0.07)
    cube("WardrobeBase", (0.55, 1.98, 0.15), (2.46, 0.68, 0.24), mats["trim"], collection, 0.05)
    for index, x in enumerate((-0.27, 0.42, 1.11)):
        cube(f"WardrobeDoor_{index}", (x, 1.78, 1.22), (0.63, 0.04, 1.88), mats["white"], collection, 0.03)
        torus(f"WardrobeRelief_{index}", (x, 1.74, 1.78), 0.22, 0.035, mats["trim"], collection, rotation=(radians(90), 0, 0))
        cylinder(f"WardrobeHandle_{index}", (x + 0.18, 1.70, 1.15), 0.035, 0.16, mats["metal"], collection, vertices=16, rotation=(radians(90), 0, 0))
    for z in (0.35, 0.62):
        cube(f"WardrobeDrawer_{z}", (0.55, 1.72, z), (1.55, 0.05, 0.18), mats["white"], collection, 0.02)


def add_bed(collection, mats):
    cube("BedBase", (0.10, -0.78, 0.26), (2.65, 2.25, 0.42), mats["white"], collection, 0.06)
    cube("BedMattress", (0.10, -0.72, 0.55), (2.52, 2.12, 0.28), mats["linen"], collection, 0.07)
    cube("BedDuvet", (0.10, -0.25, 0.72), (2.48, 1.55, 0.14), mats["duvet"], collection, 0.08)
    cube("BedHeadboard", (0.10, 0.35, 1.55), (2.80, 0.20, 1.75), mats["white"], collection, 0.09)
    for x in (-0.9, -0.3, 0.3, 0.9):
        for z in (1.22, 1.58, 1.94):
            sphere(f"HeadboardButton_{x}_{z}", (x, 0.20, z), (0.045, 0.025, 0.045), mats["metal"], collection)
    cube("PillowLeft", (-0.58, 0.34, 0.84), (0.78, 0.38, 0.13), mats["pillow"], collection, 0.06)
    cube("PillowRight", (0.45, 0.34, 0.84), (0.78, 0.38, 0.13), mats["pillow"], collection, 0.06)
    cube("FoldedBlanket", (-0.55, -1.35, 0.83), (1.25, 0.48, 0.10), mats["blanket"], collection, 0.05)


def add_window_and_curtains(collection, mats):
    # East wall window, with a simple view invented beyond the glass.
    cube("WindowGlass", (2.92, 0.92, 1.68), (0.04, 1.62, 1.48), mats["night"], collection, 0.01)
    cube("WindowFrameTop", (2.85, 0.92, 2.44), (0.18, 1.78, 0.10), mats["white"], collection, 0.02)
    cube("WindowFrameBottom", (2.85, 0.92, 0.92), (0.18, 1.78, 0.10), mats["white"], collection, 0.02)
    cube("WindowFrameLeft", (2.85, 0.12, 1.68), (0.18, 0.10, 1.62), mats["white"], collection, 0.02)
    cube("WindowFrameRight", (2.85, 1.72, 1.68), (0.18, 0.10, 1.62), mats["white"], collection, 0.02)
    cube("WindowMullion", (2.82, 0.92, 1.68), (0.12, 0.06, 1.48), mats["white"], collection, 0.01)
    cube("CurtainLeft", (2.70, 0.06, 1.55), (0.25, 0.40, 2.22), mats["curtain"], collection, 0.04)
    cube("CurtainRight", (2.70, 1.78, 1.55), (0.25, 0.40, 2.22), mats["curtain"], collection, 0.04)
    for y in (0.12, 1.70):
        torus(f"CurtainTie_{y}", (2.55, y, 1.35), 0.12, 0.025, mats["metal"], collection, rotation=(0, radians(90), 0))


def add_desk_and_chair(collection, mats):
    cube("DeskTop", (1.95, 1.80, 0.92), (1.75, 0.72, 0.12), mats["desk"], collection, 0.04)
    for x in (1.25, 2.62):
        cube(f"DeskLeg_{x}", (x, 1.80, 0.46), (0.10, 0.58, 0.82), mats["desk"], collection, 0.02)
    cube("Monitor", (1.95, 1.67, 1.36), (0.88, 0.08, 0.56), mats["screen"], collection, 0.03)
    cube("MonitorStand", (1.95, 1.67, 1.04), (0.12, 0.10, 0.30), mats["metal"], collection, 0.02)
    cube("Keyboard", (1.95, 1.48, 1.01), (0.58, 0.22, 0.035), mats["black"], collection, 0.015)
    cube("DeskMat", (1.95, 1.53, 0.99), (1.10, 0.40, 0.025), mats["mat"], collection, 0.012)
    cylinder("DeskMug", (2.50, 1.48, 1.13), 0.12, 0.22, mats["mug"], collection, vertices=24)
    cube("DeskBasket", (1.36, 1.98, 0.98), (0.35, 0.28, 0.32), mats["basket"], collection, 0.03)
    cube("ChairSeat", (1.56, 0.96, 0.62), (0.72, 0.72, 0.13), mats["black"], collection, 0.06)
    cube("ChairBack", (1.56, 0.64, 1.27), (0.72, 0.14, 1.15), mats["black"], collection, 0.06)
    cylinder("ChairPost", (1.56, 0.96, 0.30), 0.08, 0.54, mats["metal"], collection, vertices=20)
    cylinder("ChairBase", (1.56, 0.96, 0.05), 0.46, 0.08, mats["metal"], collection, vertices=24)


def add_aircon_and_coatrack(collection, mats):
    cube("AirConditioner", (2.72, -1.18, 2.42), (0.24, 1.45, 0.38), mats["white"], collection, 0.05)
    cube("AirconVent", (2.56, -1.18, 2.32), (0.05, 1.12, 0.07), mats["dark"], collection, 0.01)
    cylinder("CoatRackPost", (-2.36, 1.55, 1.13), 0.05, 2.25, mats["white"], collection, vertices=16)
    for angle in (25, 75, 125, 205, 285):
        x = -2.36 + 0.36 * (0.0 if angle in (75, 285) else 1.0)
        y = 1.55 + 0.36 * (1.0 if angle in (25, 75) else -1.0)
        curve_line(f"CoatRackArm_{angle}", [(-2.36, 1.55, 1.95), (x, y, 2.18)], mats["white"], collection, 0.025)
    cube("CoatBag", (-2.36, 1.52, 0.95), (0.55, 0.24, 0.85), mats["black"], collection, 0.08)


def add_chandelier(collection, mats):
    cylinder("ChandelierStem", (0, 0, 2.78), 0.05, 0.24, mats["metal"], collection, vertices=16)
    sphere("ChandelierHub", (0, 0, 2.58), (0.12, 0.12, 0.12), mats["metal"], collection)
    for angle in range(0, 360, 60):
        from math import cos, sin

        r = radians(angle)
        x, y = 0.55 * cos(r), 0.55 * sin(r)
        curve_line(f"ChandelierArm_{angle}", [(0, 0, 2.58), (x, y, 2.46)], mats["metal"], collection, 0.028)
        sphere(f"ChandelierLamp_{angle}", (x, y, 2.40), (0.10, 0.10, 0.13), mats["lamp"], collection)


def add_room_shell(collection, mats):
    for obj in (
        cube("RoomFloor", (0, 0, -0.08), (6.0, 5.0, 0.16), mats["floor"], collection, 0.01),
        cube("RoomWallNorth", (0, 2.5, 1.4), (6.0, 0.16, 2.8), mats["wall_north"], collection, 0.01),
        cube("RoomWallSouth", (0, -2.5, 1.4), (6.0, 0.16, 2.8), mats["wall_south"], collection, 0.01),
        cube("RoomWallWest", (-3.0, 0, 1.4), (0.16, 5.0, 2.8), mats["wall_west"], collection, 0.01),
        cube("RoomWallEast", (3.0, 0, 1.4), (0.16, 5.0, 2.8), mats["wall_east"], collection, 0.01),
        cube("RoomCeiling", (0, 0, 2.85), (6.0, 5.0, 0.12), mats["ceiling_photo"], collection, 0.01),
    ):
        flip_normals(obj)
    # Recessed ceiling trim approximates the visible stepped cornice.
    for x, y, sx, sy in ((0, 2.33, 5.80, 0.09), (0, -2.33, 5.80, 0.09), (-2.83, 0, 0.09, 4.60), (2.83, 0, 0.09, 4.60)):
        cube(f"CeilingTrim_{x}_{y}", (x, y, 2.70), (sx, sy, 0.12), mats["trim"], collection, 0.02)
    for x in (-1.2, 0.0, 1.2):
        cube(f"WallDecorPanel_{x}", (x, -2.39, 1.50), (0.88, 0.04, 1.80), mats["panel"], collection, 0.02)
        cube(f"WallDecorFrame_{x}", (x, -2.35, 1.50), (0.96, 0.03, 1.88), mats["white"], collection, 0.02)


def add_ambient_emission(mat, color, strength):
    principled = mat.node_tree.nodes.get("Principled BSDF")
    if not principled:
        return
    emission_color = principled.inputs.get("Emission Color") or principled.inputs.get("Emission")
    emission_strength = principled.inputs.get("Emission Strength")
    if emission_color:
        emission_color.default_value = (*color, 1.0)
    if emission_strength:
        emission_strength.default_value = strength


def photo_material(name, fallback_color, photo_name, roughness=0.82):
    """Use a local derived photo when available, with a material-color fallback."""
    mat = material(name, fallback_color, roughness=roughness)
    photo_path = PHOTO_DIR / photo_name
    if not photo_path.exists():
        return mat

    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    principled = nodes.get("Principled BSDF")
    image = bpy.data.images.load(str(photo_path), check_existing=True)
    texture = nodes.new("ShaderNodeTexImage")
    texture.name = f"{name}_PhotoTexture"
    texture.image = image
    texture.interpolation = "Linear"
    links.new(texture.outputs["Color"], principled.inputs["Base Color"])
    return mat


def flip_normals(obj):
    mesh = bmesh.new()
    mesh.from_mesh(obj.data)
    bmesh.ops.reverse_faces(mesh, faces=list(mesh.faces))
    mesh.to_mesh(obj.data)
    mesh.free()


def setup_scene():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    for collection in list(bpy.data.collections):
        if collection.name != "Collection":
            bpy.data.collections.remove(collection)

    root = bpy.context.scene.collection
    room = bpy.data.collections.new("RoomGeometry")
    root.children.link(room)

    mats = {
        "wall": material("RoomWall", (0.70, 0.59, 0.47), roughness=0.82),
        "ceiling": material("RoomCeiling", (0.90, 0.87, 0.81), roughness=0.80),
        "floor": material("RoomWoodFloor", (0.32, 0.12, 0.045), roughness=0.68),
        "white": material("RoomWhiteFurniture", (0.82, 0.80, 0.75), roughness=0.58),
        "trim": material("RoomWhiteTrim", (0.95, 0.93, 0.87), roughness=0.46),
        "metal": material("RoomMetal", (0.48, 0.44, 0.39), roughness=0.32, metallic=0.65),
        "linen": material("RoomLinen", (0.74, 0.78, 0.80), roughness=0.95),
        "duvet": material("RoomDuvet", (0.62, 0.68, 0.72), roughness=0.96),
        "pillow": material("RoomPillow", (0.78, 0.78, 0.74), roughness=0.94),
        "blanket": material("RoomBlanket", (0.22, 0.32, 0.40), roughness=0.96),
        "curtain": material("RoomCurtain", (0.42, 0.34, 0.28), roughness=0.96),
        "night": material("RoomWindowNight", (0.015, 0.025, 0.045), roughness=0.4),
        "desk": material("RoomDesk", (0.045, 0.04, 0.035), roughness=0.66),
        "screen": material("RoomScreen", (0.03, 0.12, 0.28), roughness=0.30, metallic=0.10),
        "black": material("RoomBlack", (0.015, 0.015, 0.018), roughness=0.56),
        "mat": material("RoomDeskMat", (0.015, 0.025, 0.035), roughness=0.88),
        "mug": material("RoomMug", (0.82, 0.70, 0.44), roughness=0.52),
        "basket": material("RoomBasket", (0.76, 0.70, 0.56), roughness=0.96),
        "dark": material("RoomDark", (0.025, 0.025, 0.028), roughness=0.78),
        "lamp": material("RoomLamp", (1.0, 0.67, 0.28), roughness=0.35),
        "panel": material("RoomWallPanel", (0.55, 0.38, 0.22), roughness=0.90),
    }

    mats.update(
        {
            "wall_north": photo_material("RoomWallNorthPhoto", (0.70, 0.59, 0.47), "room_01.jpg"),
            "wall_south": photo_material("RoomWallSouthPhoto", (0.70, 0.59, 0.47), "room_09.jpg"),
            "wall_west": photo_material("RoomWallWestPhoto", (0.70, 0.59, 0.47), "room_11.jpg"),
            "wall_east": photo_material("RoomWallEastPhoto", (0.70, 0.59, 0.47), "room_06.jpg"),
            "ceiling_photo": photo_material("RoomCeilingPhoto", (0.90, 0.87, 0.81), "room_15.jpg"),
        }
    )

    add_ambient_emission(mats["wall"], (0.70, 0.59, 0.47), 0.035)
    add_ambient_emission(mats["ceiling"], (0.90, 0.87, 0.81), 0.045)
    add_ambient_emission(mats["floor"], (0.32, 0.12, 0.045), 0.02)
    add_ambient_emission(mats["white"], (0.82, 0.80, 0.75), 0.035)
    add_ambient_emission(mats["trim"], (0.95, 0.93, 0.87), 0.04)

    add_room_shell(room, mats)
    add_door(room, mats)
    add_wardrobe(room, mats)
    add_bed(room, mats)
    add_window_and_curtains(room, mats)
    add_desk_and_chair(room, mats)
    add_aircon_and_coatrack(room, mats)
    add_chandelier(room, mats)

    world = bpy.context.scene.world or bpy.data.worlds.new("World")
    bpy.context.scene.world = world
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.035, 0.022, 0.015, 1.0)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.20

    def area(name, location, energy, color, size):
        bpy.ops.object.light_add(type="AREA", location=location)
        light = bpy.context.object
        light.name = name
        light.data.energy = energy
        light.data.color = color
        light.data.shape = "DISK"
        light.data.size = size
        point_at(light, (0, 0, 1.1))
        move_to_collection(light, room)

    area("RoomCeilingLight", (0, 0, 2.45), 720, (1.0, 0.74, 0.52), 4.0)
    area("RoomDeskLight", (2.2, 1.0, 2.1), 480, (0.45, 0.65, 1.0), 2.5)
    area("RoomWindowFill", (2.2, 0.5, 1.6), 280, (0.20, 0.30, 0.56), 2.0)
    bpy.ops.object.light_add(type="POINT", location=(0, 0, 1.7))
    ambient = bpy.context.object
    ambient.name = "RoomAmbientPoint"
    ambient.data.energy = 120
    ambient.data.color = (1.0, 0.75, 0.58)
    move_to_collection(ambient, room)

    bpy.ops.object.camera_add(location=(0, 0.70, 1.58))
    camera = bpy.context.object
    camera.name = "RoomPanoramaCamera"
    camera.data.type = "PANO"
    camera.data.panorama_type = "EQUIRECTANGULAR"
    camera.data.lens = 18
    point_at(camera, (0, 1, 1.58))
    move_to_collection(camera, room)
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
    scene.render.filepath = str(PREVIEW_DIR / "my_room_vr_panorama.png")
    scene.frame_set(1)
    bpy.ops.wm.save_as_mainfile(filepath=str(SCENE_DIR / "my_room_vr_scene.blend"))
    bpy.ops.render.render(write_still=True)
    bpy.ops.export_scene.gltf(
        filepath=str(SCENE_DIR / "my_room_quest.glb"),
        export_format="GLB",
        export_apply=True,
        export_cameras=False,
        export_lights=False,
    )


if __name__ == "__main__":
    setup_scene()
