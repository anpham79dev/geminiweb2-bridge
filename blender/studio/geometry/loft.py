"""Smoothly join several cross-sections perpendicular to an axis."""

import math

from .curves import interpolate
from .rings import bridge_rings, superellipse

MIN_SIZE = 1e-5
# Loft axis -> the two axes that carry size [a, b]
PLANE_AXES = {"x": (1, 2), "y": (0, 2), "z": (0, 1)}


def loft(shape):
    plane = PLANE_AXES[shape["axis"]]
    keys = [_flatten(section) for section in shape["sections"]]
    samples = interpolate(keys, shape["smooth"])
    return bridge_rings([_section_ring(sample, plane, shape["segments"]) for sample in samples])


def _flatten(section):
    return (*section["center"], *section["size"], section["roundness"], math.radians(section["twist"]))


def _section_ring(sample, plane, segments):
    center, (width, height, exponent, twist) = sample[:3], sample[3:]
    # Interpolation may slightly overshoot the valid range
    outline = superellipse(max(width, MIN_SIZE), max(height, MIN_SIZE), min(max(exponent, 1.0), 20.0), segments)
    c, s = math.cos(twist), math.sin(twist)
    ring = []
    for a, b in outline:
        point = list(center)
        point[plane[0]] += a * c - b * s
        point[plane[1]] += a * s + b * c
        ring.append(tuple(point))
    return ring
