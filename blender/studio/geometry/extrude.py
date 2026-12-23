"""Extrude a 2D polygon along the Z axis."""

from .curves import interpolate
from .rings import bridge_rings, counter_clockwise

OUTLINE_STEPS = 6


def extrude(shape):
    outline = interpolate(shape["points"], shape["smooth"], closed=True, steps=OUTLINE_STEPS)
    outline = counter_clockwise(outline)
    half = shape["depth"] / 2
    return bridge_rings([[(x, y, level) for x, y in outline] for level in (-half, half)])
