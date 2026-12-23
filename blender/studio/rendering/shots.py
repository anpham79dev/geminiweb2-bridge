"""List of shots: the fixed views and the close-ups Gemini requests."""

from dataclasses import dataclass

SHEET_VIEWS = ("perspective", "perspective_back", "front", "right", "back", "top")
OVERVIEW_MARGIN = 1.15
CLOSEUP_MARGIN = 1.6


@dataclass
class Shot:
    name: str
    view: str
    targets: list
    margin: float = OVERVIEW_MARGIN
    part_id: str = ""


def plan_shots(objects, view_requests):
    return [Shot(view, view, objects) for view in SHEET_VIEWS] + _closeups(objects, view_requests)


def _closeups(objects, view_requests):
    by_name = {obj.name: obj for obj in objects}
    return [
        Shot(f"closeup_{i}", request["direction"], [by_name[request["part_id"]]], CLOSEUP_MARGIN, request["part_id"])
        for i, request in enumerate(view_requests)
        if request["part_id"] in by_name
    ]
