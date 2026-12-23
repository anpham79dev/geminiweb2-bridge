"""Primitives and free-form meshes."""

import math

from .lathe import revolve
from .rings import bridge_rings


def box(shape):
    x, y, z = (c / 2 for c in shape["size"])
    outline = [(-x, -y), (x, -y), (x, y), (-x, y)]
    return bridge_rings([[(a, b, level) for a, b in outline] for level in (-z, z)])


def cylinder(shape):
    bottom, top, half = shape["radius"], shape["radius_top"], shape["height"] / 2
    return revolve([(bottom, -half), (bottom if top is None else top, half)], shape["segments"])


def sphere(shape):
    radius, rows = shape["radius"], max(4, shape["segments"] // 2)
    angles = [math.pi * i / rows for i in range(1, rows)]
    middle = [(radius * math.sin(a), -radius * math.cos(a)) for a in angles]
    return revolve([(0.0, -radius), *middle, (0.0, radius)], shape["segments"])


def torus(shape):
    segments = shape["segments"]
    rings = [_torus_ring(shape, 2 * math.pi * i / segments) for i in range(segments)]
    return bridge_rings(rings, closed=True)


def _torus_ring(shape, angle):
    ring, count = [], shape["tube_segments"]
    for i in range(count):
        tube = 2 * math.pi * i / count
        distance = shape["radius"] + shape["tube_radius"] * math.cos(tube)
        ring.append((distance * math.cos(angle), distance * math.sin(angle), shape["tube_radius"] * math.sin(tube)))
    return ring


def free_mesh(shape):
    return [tuple(v) for v in shape["vertices"]], [tuple(f) for f in shape["faces"]]
