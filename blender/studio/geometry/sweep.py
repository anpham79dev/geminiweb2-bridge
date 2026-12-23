"""Sweep a 2D profile along a curve."""

import math

from .curves import interpolate
from .rings import bridge_rings, counter_clockwise, superellipse
from .vectors import cross, dot, normalize, rotate, rotate_between, subtract

MIN_SCALE = 1e-4


def sweep(shape):
    closed = shape["closed"]
    keys = [(*point["position"], point["scale"]) for point in shape["path"]]
    samples = interpolate(keys, shape["smooth"], closed)
    points = [sample[:3] for sample in samples]
    tangents = _tangents(points, closed)
    sides = _transport_sides(tangents, closed)
    outline = _outline(shape["profile"], shape["segments"])
    rings = [
        _place_outline(outline, point, tangent, side, max(sample[3], MIN_SCALE))
        for point, tangent, side, sample in zip(points, tangents, sides, samples)
    ]
    return bridge_rings(rings, closed)


def _outline(profile, segments):
    if profile["type"] == "circle":
        diameter = profile["radius"] * 2
        return superellipse(diameter, diameter, 2, segments)
    if profile["type"] == "rect":
        return superellipse(*profile["size"], profile["roundness"], max(segments, 16))
    return counter_clockwise([tuple(p) for p in profile["points"]])


def _tangents(points, closed):
    last = len(points) - 1
    tangents = []
    for i, point in enumerate(points):
        before = points[i - 1] if closed or i > 0 else point
        after = points[(i + 1) % len(points)] if closed or i < last else point
        tangent = normalize(subtract(after, before))
        # Path reverses by 180 degrees: the two neighboring points coincide
        tangents.append(tangent if any(tangent) else normalize(subtract(after, point)))
    return tangents


def _transport_sides(tangents, closed):
    """Carry the sideways direction along the path so the profile does not twist abruptly."""
    first = tangents[0]
    up = (0.0, 0.0, 1.0) if abs(first[2]) < 0.95 else (0.0, 1.0, 0.0)
    sides = [normalize(cross(first, up))]
    for before, after in zip(tangents, tangents[1:]):
        sides.append(normalize(rotate_between(sides[-1], before, after)))
    return _close_twist(sides, tangents) if closed else sides


def _close_twist(sides, tangents):
    """Spread the leftover twist over the whole loop so the last point matches the first."""
    end = rotate_between(sides[-1], tangents[-1], tangents[0])
    error = math.atan2(dot(cross(end, sides[0]), tangents[0]), dot(end, sides[0]))
    return [rotate(side, tangent, error * i / len(sides)) for i, (side, tangent) in enumerate(zip(sides, tangents))]


def _place_outline(outline, point, tangent, side, scale):
    up = cross(side, tangent)
    return [tuple(point[c] + scale * (a * side[c] + b * up[c]) for c in range(3)) for a, b in outline]
