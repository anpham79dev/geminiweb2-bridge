"""Pieces shared between prompts."""

import json

STAGE_GOALS = {
    "blockout": "BLOCKOUT. Get proportions, layout, overall size and all parts right. Primitives are allowed.",
    "form": "FORM. Replace primitives with loft, sweep, lathe or mesh + subdivision for real curves and tapers. "
    "Any part that stays a primitive must state primitive_reason.",
    "detail": "DETAIL. Add beveled edges, gaps, trim lines, joints, screws, seams. Keep correct proportions.",
    "material": "MATERIAL. Adjust color, roughness and metallic to match the concept. Edit shapes only for obvious errors.",
}
ONLY_JSON = (
    "Return exactly one ```json block and write nothing outside it."
    " Write text values in the language of the user's request."
)


def section(title: str, body: str) -> str:
    """Empty sections are dropped entirely instead of leaving a bare heading."""
    body = body.strip()
    return f"# {title}\n{body}" if body else ""


def join_sections(*parts: str) -> str:
    return "\n\n".join(part for part in parts if part)


def dump_json(value) -> str:
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))
