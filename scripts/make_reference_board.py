from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps


root = Path(__file__).resolve().parents[1]
src = root / "assets" / "references" / "wikimedia"
out = root / "media" / "preview" / "shijia_online_reference_board.png"
font_path = Path("C:/Windows/Fonts/simhei.ttf")
font = ImageFont.truetype(str(font_path), 30) if font_path.exists() else ImageFont.load_default()
small_font = ImageFont.truetype(str(font_path), 21) if font_path.exists() else ImageFont.load_default()

items = [
    ("shijia-yard-exterior.jpg", "石家大院外观 / TJArchi-Studio / CC BY-SA 2.0"),
    ("shijia-yard-exterior-1.jpg", "石家大院标牌 / TJArchi-Studio / CC BY-SA 2.0"),
    ("shijia-yard-interior.jpg", "庭院与屋檐 / Jiangshang / CC BY-SA 4.0"),
]

canvas = Image.new("RGB", (1600, 980), (18, 22, 30))
draw = ImageDraw.Draw(canvas)
draw.text((54, 30), "杨柳青石家大院 · 线上实景参考", font=font, fill=(244, 235, 216))
draw.text((56, 76), "素材用于建模参考与数字复原展示，来源和许可证保留在 sources.csv", font=small_font, fill=(177, 188, 202))

card_w, card_h = 470, 780
for index, (filename, caption) in enumerate(items):
    path = src / filename
    if not path.exists():
        continue
    image = Image.open(path).convert("RGB")
    fitted = ImageOps.fit(image, (card_w, card_h), method=Image.Resampling.LANCZOS, centering=(0.5, 0.45))
    x = 55 + index * 510
    y = 145
    canvas.paste(fitted, (x, y))
    draw.rectangle((x, y + card_h - 78, x + card_w, y + card_h), fill=(0, 0, 0, 185))
    draw.text((x + 18, y + card_h - 61), caption, font=small_font, fill=(255, 255, 255))

canvas.save(out, quality=95)
print(out)
