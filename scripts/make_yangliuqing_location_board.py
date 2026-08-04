from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps


ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "assets" / "references" / "wikimedia"
OUT = ROOT / "media" / "preview" / "yangliuqing_location_board.png"

font_path = Path("C:/Windows/Fonts/simhei.ttf")
font = ImageFont.truetype(str(font_path), 32) if font_path.exists() else ImageFont.load_default()
small = ImageFont.truetype(str(font_path), 20) if font_path.exists() else ImageFont.load_default()

items = [
    ("yangliuqing-yuhe.jpg", "御河故里牌坊 / CC BY 4.0"),
    ("yangliuqing-old-town-1.jpg", "杨柳青古镇牌坊夜景 / CC BY 4.0"),
    ("yangliuqing-old-town-2.jpg", "古镇主街夜景 / CC BY 4.0"),
    ("yangliuqing-arch.jpg", "古镇牌坊日景 / CC0"),
    ("yangliuqing-west-town.jpg", "古镇日景 / CC BY-SA 4.0"),
    ("anshi-ancestral-hall.jpg", "安氏祠堂备选 / CC BY-SA 2.0"),
]

canvas = Image.new("RGB", (1800, 1120), (17, 22, 30))
draw = ImageDraw.Draw(canvas)
draw.text((52, 26), "杨柳青古镇 VR 点位筛选", font=font, fill=(244, 235, 216))
draw.text((54, 72), "首选：御河故里牌坊 + 主街；照片用于构图与材质依据，缺失方向再做数字补齐", font=small, fill=(185, 195, 208))

card_w, card_h = 520, 430
for index, (filename, caption) in enumerate(items):
    path = SRC / filename
    if not path.exists():
        continue
    image = Image.open(path).convert("RGB")
    fitted = ImageOps.fit(image, (card_w, card_h), method=Image.Resampling.LANCZOS, centering=(0.5, 0.46))
    x = 50 + (index % 3) * 585
    y = 140 + (index // 3) * 475
    canvas.paste(fitted, (x, y))
    draw.rectangle((x, y + card_h - 52, x + card_w, y + card_h), fill=(0, 0, 0))
    draw.text((x + 15, y + card_h - 39), caption, font=small, fill=(255, 255, 255))

canvas.save(OUT, quality=95)
print(OUT)
