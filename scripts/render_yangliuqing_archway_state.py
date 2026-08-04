"""Render one visible state from the Yangliuqing archway scene."""

import os
from pathlib import Path

import bpy


ROOT = Path(__file__).resolve().parents[1]
scene_path = ROOT / "assets" / "scene" / "yangliuqing_archway_base.blend"
out_dir = ROOT / "media" / "preview"
state = os.environ.get("YANGLIUQING_STATE", "after").lower()
if state not in {"before", "after"}:
    raise ValueError("YANGLIUQING_STATE must be before or after")

bpy.ops.wm.open_mainfile(filepath=str(scene_path))
before = bpy.data.collections["BeforeState"]
restored = bpy.data.collections["RestoredState"]
for obj in list(before.objects):
    obj.hide_render = state != "before"
for obj in list(restored.objects):
    obj.hide_render = state != "after"

scene = bpy.context.scene
scene.frame_set(1)
scene.render.resolution_x = 1024
scene.render.resolution_y = 512
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.filepath = str(out_dir / f"yangliuqing_archway_{state}.png")
bpy.ops.render.render(write_still=True)
