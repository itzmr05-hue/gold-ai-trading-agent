from PIL import Image, ImageDraw, ImageFont
from io import BytesIO
import base64

COLORS = {"liquidity": (235,65,65), "ob": (65,145,245), "fvg": (245,205,55), "buy": (35,190,105), "sell": (235,65,65), "structure": (240,240,240), "premium": (165,95,220)}

def annotate(raw: bytes, instructions: list):
    image = Image.open(BytesIO(raw)).convert("RGB")
    draw = ImageDraw.Draw(image, "RGBA")
    width, height = image.size
    try:
        font = ImageFont.truetype("DejaVuSans.ttf", max(12, width // 85))
    except Exception:
        font = ImageFont.load_default()
    for item in instructions[:40]:
        kind = str(item.get("type", "structure")).lower()
        color = COLORS.get(kind, COLORS["structure"])
        try:
            x1 = int(max(0, min(1, float(item["x1"]))) * width)
            y1 = int(max(0, min(1, float(item["y1"]))) * height)
            x2 = int(max(0, min(1, float(item["x2"]))) * width)
            y2 = int(max(0, min(1, float(item["y2"]))) * height)
        except (KeyError, TypeError, ValueError):
            continue
        if kind in ("ob", "fvg", "premium"):
            draw.rectangle((x1, y1, x2, y2), outline=color + (255,), fill=color + (45,), width=3)
        else:
            draw.line((x1, y1, x2, y2), fill=color + (255,), width=3)
        label = str(item.get("label", kind.upper()))[:70]
        draw.rectangle((x1, max(0, y1-23), min(width, x1+len(label)*8+12), y1), fill=(0,0,0,190))
        draw.text((x1+5, max(0,y1-21)), label, fill=color, font=font)
    output = BytesIO()
    image.save(output, format="PNG")
    return base64.b64encode(output.getvalue()).decode("ascii")
