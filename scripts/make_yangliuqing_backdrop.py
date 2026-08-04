from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageOps


ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "assets" / "references" / "wikimedia"
OUT = ROOT / "media" / "preview" / "yangliuqing_archway_backdrop.png"

W, H = 2048, 1024
canvas = Image.new("RGB", (W, H), (8, 13, 24))

panels = [
    ("yangliuqing-old-town-1.jpg", 0),
    ("yangliuqing-yuhe.jpg", 512),
    ("yangliuqing-old-town-2.jpg", 1024),
    ("yangliuqing-yuhe.jpg", 1536),
]

for filename, x in panels:
    path = SRC / filename
    if not path.exists():
        continue
    image = Image.open(path).convert("RGB")
    crop = ImageOps.fit(image, (660, 650), method=Image.Resampling.LANCZOS, centering=(0.5, 0.44))
    crop = crop.filter(ImageFilter.GaussianBlur(0.25))
    canvas.paste(crop, (x - 74, 90))

# Blend the panel seams so the environment reads as one photographic reference layer.
seam = Image.new("L", (W, H), 0)
mask = ImageDraw.Draw(seam)
for x in (0, 512, 1024, 1536, 2047):
    mask.rectangle((x - 70, 0, x + 70, H), fill=90)
seam = seam.filter(ImageFilter.GaussianBlur(45))
canvas = Image.composite(canvas.filter(ImageFilter.GaussianBlur(2)), canvas, seam)

overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
draw = ImageDraw.Draw(overlay)
for y in range(H):
    top = max(0, int(155 - y * 0.32))
    bottom = max(0, int((y - H * 0.60) * 0.62))
    alpha = min(220, top + bottom)
    if alpha:
        draw.line((0, y, W, y), fill=(4, 9, 20, alpha))

canvas = Image.alpha_composite(canvas.convert("RGBA"), overlay).convert("RGB")
canvas.save(OUT, quality=95)
print(OUT)
