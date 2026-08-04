"""Render a colored sparse PLY as a point-cloud preview in Blender."""

from __future__ import annotations

import sys
from pathlib import Path

import bpy
from mathutils import Vector


def argument_after(name: str) -> str:
    args = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    if name not in args:
        raise SystemExit(f"missing {name}")
    return args[args.index(name) + 1]


def main() -> None:
    ply_path = Path(argument_after("--ply")).resolve()
    output_path = Path(argument_after("--output")).resolve()
    output_path.parent.mkdir(parents=True, exist_ok=True)

    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    bpy.ops.wm.ply_import(filepath=str(ply_path))
    cloud = bpy.context.scene.objects[-1]
    if cloud.type != "MESH" or not cloud.data.vertices:
        raise RuntimeError("PLY did not import as a non-empty mesh")

    material = bpy.data.materials.new("PLY vertex colors")
    material.use_nodes = True
    nodes = material.node_tree.nodes
    links = material.node_tree.links
    nodes.clear()
    output = nodes.new("ShaderNodeOutputMaterial")
    shader = nodes.new("ShaderNodeBsdfPrincipled")
    color = nodes.new("ShaderNodeVertexColor")
    color.layer_name = "Col"
    shader.inputs["Roughness"].default_value = 0.9
    shader.inputs["Metallic"].default_value = 0.0
    links.new(color.outputs["Color"], shader.inputs["Base Color"])
    links.new(color.outputs["Color"], shader.inputs["Emission Color"])
    shader.inputs["Emission Strength"].default_value = 1.5
    links.new(shader.outputs["BSDF"], output.inputs["Surface"])

    group = bpy.data.node_groups.new("Render vertices as points", "GeometryNodeTree")
    group.interface.new_socket(name="Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    group.interface.new_socket(name="Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    nodes = group.nodes
    links = group.links
    group_input = nodes.new("NodeGroupInput")
    group_output = nodes.new("NodeGroupOutput")
    points = nodes.new("GeometryNodeMeshToPoints")
    points.mode = "VERTICES"
    bounds = [cloud.matrix_world @ Vector(corner) for corner in cloud.bound_box]
    low = Vector((min(v[i] for v in bounds) for i in range(3)))
    high = Vector((max(v[i] for v in bounds) for i in range(3)))
    extent = max(high - low)
    points.inputs["Radius"].default_value = max(extent * 0.006, 0.08)
    set_material = nodes.new("GeometryNodeSetMaterial")
    set_material.inputs["Material"].default_value = material
    links.new(group_input.outputs["Geometry"], points.inputs["Mesh"])
    links.new(points.outputs["Points"], set_material.inputs["Geometry"])
    links.new(set_material.outputs["Geometry"], group_output.inputs["Geometry"])
    modifier = cloud.modifiers.new("Point cloud display", "NODES")
    modifier.node_group = group

    center = (low + high) * 0.5
    camera_data = bpy.data.cameras.new("Preview Camera")
    camera = bpy.data.objects.new("Preview Camera", camera_data)
    bpy.context.collection.objects.link(camera)
    camera.location = center + Vector((extent * 1.35, -extent * 1.35, extent * 0.85))
    camera.rotation_euler = (center - camera.location).to_track_quat("-Z", "Y").to_euler()
    camera_data.lens = 52
    bpy.context.scene.camera = camera

    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE_NEXT"
    scene.render.resolution_x = 1000
    scene.render.resolution_y = 760
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = str(output_path)
    scene.world.color = (0.015, 0.02, 0.03)
    scene.render.film_transparent = False
    scene.view_settings.look = "AgX - Medium High Contrast"
    bpy.ops.wm.save_as_mainfile(filepath=str(output_path.with_suffix(".blend")))
    bpy.ops.render.render(write_still=True)
    print(f"Rendered {len(cloud.data.vertices)} points to {output_path}")


if __name__ == "__main__":
    main()
