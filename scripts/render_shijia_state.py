"""Render one visible state from the saved Shijia gate scene."""

import os
from pathlib import Path

import bpy


project_root = Path(__file__).resolve().parents[1]
scene_path = project_root / "assets" / "scene" / "shijia_gate_base.blend"
output_dir = project_root / "media" / "preview"
output_dir.mkdir(parents=True, exist_ok=True)
state = os.environ.get("SHIJIA_STATE", "after").lower()
if state not in {"before", "after"}:
    raise ValueError("SHIJIA_STATE must be before or after")

bpy.ops.wm.open_mainfile(filepath=str(scene_path))
before = bpy.data.collections["BeforeState"]
restored = bpy.data.collections["RestoredState"]
for obj in list(before.objects):
    obj.hide_render = state != "before"
for obj in list(restored.objects):
    obj.hide_render = state != "after" and obj.type not in {"CAMERA", "LIGHT"}

scene = bpy.context.scene
scene.frame_set(1)
scene.render.resolution_x = 1024
scene.render.resolution_y = 512
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.filepath = str(output_dir / f"shijia_gate_{state}.png")
bpy.ops.render.render(write_still=True)
