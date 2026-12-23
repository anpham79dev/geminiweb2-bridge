"""Compare measurements with the object's checklist."""

from .finding import error, warning


def check_dimensions(spec, metrics):
    for axis, want, got in zip("XYZ", spec["dimensions"], metrics["size"]):
        if abs(got - want) > want * spec["dimension_tolerance"]:
            yield error("dimension", f"{axis} size is {got:.3f} m, expected {want:.3f} m")


def check_required_parts(spec, metrics):
    existing = {part["id"] for part in metrics["parts"]}
    for part_id in spec["required_parts"]:
        if part_id not in existing:
            yield error("missing_part", f"missing required part '{part_id}'", part_id)


def check_polycount(spec, metrics):
    count, limit = metrics["triangles"], spec["max_triangles"]
    if count > limit:
        yield warning("polycount", f"{count} triangles, over the limit of {limit}")
