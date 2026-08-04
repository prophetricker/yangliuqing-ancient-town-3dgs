"""Create small, ASCII-named room-photo derivatives for local scene building."""

import json
from pathlib import Path

from PIL import Image, ImageOps


ROOT = Path(__file__).resolve().parents[1]
SOURCE_DIR = ROOT / "我的房间"
DERIVED_DIR = ROOT / "assets" / "room_photos" / "derived"
MANIFEST_PATH = ROOT / "assets" / "room_photos" / "manifest.json"
MAX_EDGE = 1536
QUALITY = 82

ROLES = [
    "door_wardrobe",
    "wardrobe_door",
    "wardrobe_bed",
    "bed_headboard",
    "bed_window",
    "window_desk",
    "window_desk_detail",
    "desk",
    "wall_blank",
    "wall_blank_detail",
    "coat_rack_door",
    "coat_rack_door_detail",
    "ceiling_corner_door",
    "ceiling_bed",
    "ceiling_lamp",
    "ceiling_lamp_detail",
    "ceiling_window",
    "aircon_corner",
    "ceiling_blank",
    "ceiling_door",
    "door_ceiling",
]


def main():
    sources = sorted(SOURCE_DIR.glob("*.jpg"))
    if len(sources) != 21:
        raise RuntimeError(f"Expected 21 room photos, found {len(sources)}")

    DERIVED_DIR.mkdir(parents=True, exist_ok=True)
    photos = []
    for index, source in enumerate(sources, start=1):
        image_id = f"room_{index:02d}"
        derived_name = f"{image_id}.jpg"
        derived_path = DERIVED_DIR / derived_name

        with Image.open(source) as original:
            image = ImageOps.exif_transpose(original).convert("RGB")
            image.thumbnail((MAX_EDGE, MAX_EDGE), Image.Resampling.LANCZOS)
            image.save(derived_path, format="JPEG", quality=QUALITY, optimize=True)
            width, height = image.size
            original_width, original_height = original.size

        photos.append(
            {
                "id": image_id,
                "source": source.relative_to(ROOT).as_posix(),
                "derived": derived_path.relative_to(ROOT).as_posix(),
                "role": ROLES[index - 1],
                "source_size": [original_width, original_height],
                "derived_size": [width, height],
            }
        )

    manifest = {
        "source_count": len(photos),
        "derived_max_edge": MAX_EDGE,
        "jpeg_quality": QUALITY,
        "photos": photos,
    }
    MANIFEST_PATH.parent.mkdir(parents=True, exist_ok=True)
    MANIFEST_PATH.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"Prepared {len(photos)} room photos in {DERIVED_DIR}")
    print(f"Wrote manifest to {MANIFEST_PATH}")


if __name__ == "__main__":
    main()
