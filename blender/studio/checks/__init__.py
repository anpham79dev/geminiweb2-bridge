"""Deterministic checks on the built meshes against the scene spec."""

from .contact import check_floating
from .spec import check_dimensions, check_polycount, check_required_parts
from .symmetry import check_symmetry
from .topology import check_open_meshes


def run_checks(objects, spec, metrics):
    tolerance = _gap_tolerance(metrics["size"])
    return [
        *check_dimensions(spec, metrics),
        *check_required_parts(spec, metrics),
        *check_floating(objects, spec, tolerance),
        *check_open_meshes(objects, spec),
        *check_polycount(spec, metrics),
        *check_symmetry(objects, spec, tolerance * 3),
    ]


def _gap_tolerance(size):
    """Allowed gap, proportional to the object size."""
    return max(max(size) * 0.002, 1e-4)
