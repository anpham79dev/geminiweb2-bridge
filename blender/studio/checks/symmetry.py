"""Check symmetry about the world origin."""

from .finding import warning
from .surface import Surface

MAX_MISMATCH = 0.02


def check_symmetry(objects, spec, tolerance):
    axis = spec["symmetric_axis"]
    if not axis:
        return
    ratio = _mismatch_ratio(Surface(objects), "xyz".index(axis), tolerance)
    if ratio > MAX_MISMATCH:
        yield warning("asymmetry", f"{ratio:.0%} of the surface is not symmetric across the {axis.upper()} axis")


def _mismatch_ratio(surface, axis, tolerance):
    samples = surface.samples()
    return sum(not surface.is_near(_flip(p, axis), tolerance) for p in samples) / len(samples)


def _flip(point, axis):
    flipped = point.copy()
    flipped[axis] = -flipped[axis]
    return flipped
