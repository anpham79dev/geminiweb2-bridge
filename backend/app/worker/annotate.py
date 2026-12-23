"""Draw view names and part id labels on renders."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

LABEL_FONT = ImageFont.load_default(15)
TITLE_FONT = ImageFont.load_default(24)
PADDING = 4
Rect = tuple[float, float, float, float]


def annotate(folder: Path, info: dict) -> Image.Image:
    with Image.open(folder / info["file"]) as source:
        image = source.convert("RGB")
    draw = ImageDraw.Draw(image)
    _draw_labels(draw, info["labels"], image.size)
    title = f"{info['view']}: {info['part_id']}" if info["part_id"] else info["view"]
    _draw_text(draw, (10, 10), title, TITLE_FONT, "#1d4ed8")
    return image


def _draw_labels(draw: ImageDraw.ImageDraw, labels: list[dict], size: tuple[int, int]) -> None:
    used: list[Rect] = []
    for label in sorted(labels, key=lambda item: item["y"]):
        anchor = (label["x"] * size[0], label["y"] * size[1])
        rect = _place_label(draw, label["id"], anchor, size, used)
        used.append(rect)
        _draw_pointer(draw, anchor, rect)
        _draw_text(draw, (rect[0] + PADDING, rect[1] + PADDING), label["id"], LABEL_FONT, "black")


def _place_label(draw: ImageDraw.ImageDraw, text: str, anchor, size, used: list[Rect]) -> Rect:
    """Place the label next to its anchor, moving it down while it overlaps earlier labels."""
    box = draw.textbbox((0, 0), text, font=LABEL_FONT)
    width, height = box[2] + PADDING * 2, box[3] + PADDING * 2
    x = min(max(anchor[0] + 8, 0), size[0] - width)
    y = min(max(anchor[1] - height / 2, 0), size[1] - height)
    while y < size[1] - height and any(_overlaps((x, y, x + width, y + height), other) for other in used):
        y += height
    return x, y, x + width, y + height


def _overlaps(a: Rect, b: Rect) -> bool:
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


def _draw_pointer(draw: ImageDraw.ImageDraw, anchor, rect: Rect) -> None:
    x, y = anchor
    draw.line((x, y, rect[0], (rect[1] + rect[3]) / 2), fill="black", width=2)
    draw.ellipse((x - 4, y - 4, x + 4, y + 4), fill="red", outline="white")


def _draw_text(draw: ImageDraw.ImageDraw, position, text: str, font, background: str) -> None:
    box = draw.textbbox(position, text, font=font)
    draw.rectangle((box[0] - PADDING, box[1] - PADDING, box[2] + PADDING, box[3] + PADDING), fill=background)
    draw.text(position, text, font=font, fill="white")
