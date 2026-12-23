"""Combine renders into a few sheets to drag into Gemini in one go."""

from pathlib import Path

from PIL import Image

from .annotate import annotate

COLUMNS = 3


def build_sheets(folder: Path, images: list[dict]) -> list[str]:
    """Return the names of the sheets created."""
    overview = [i for i in images if not i["part_id"]]
    groups = {
        "sheet_material.png": [i for i in overview if i["mode"] == "material"],
        "sheet_ids.png": [i for i in overview if i["mode"] == "ids"],
        "closeups.png": [i for i in images if i["part_id"]],
    }
    created = []
    for filename, group in groups.items():
        if group:
            _save_grid([annotate(folder, info) for info in group], folder / filename)
            created.append(filename)
    return created


def _save_grid(tiles: list[Image.Image], path: Path) -> None:
    columns = min(COLUMNS, len(tiles))
    rows = -(-len(tiles) // columns)
    width, height = tiles[0].size
    grid = Image.new("RGB", (width * columns, height * rows), "white")
    for index, tile in enumerate(tiles):
        grid.paste(tile, (index % columns * width, index // columns * height))
    grid.save(path, optimize=True)
