"""Solid of revolution around the Z axis."""

import math

from .curves import interpolate

EPSILON = 1e-6


def lathe(shape):
    return revolve(interpolate(shape["profile"], shape["smooth"]), shape["segments"])


def revolve(profile, segments):
    """Revolve a list of (radius, z). Points on the axis collapse into a single vertex."""
    closed = len(profile) > 3 and math.dist(profile[0], profile[-1]) < EPSILON and profile[0][0] > EPSILON
    if closed:
        profile = profile[:-1]
    vertices, rings = _make_rings(profile, segments)
    pairs = list(zip(rings, rings[1:]))
    if closed:
        pairs.append((rings[-1], rings[0]))
    faces = [face for a, b in pairs for face in _connect(a, b, segments)]
    if not closed:
        faces.extend(_caps(rings))
    return vertices, faces


def _make_rings(profile, segments):
    vertices, rings = [], []
    for radius, z in profile:
        start = len(vertices)
        if radius <= EPSILON:
            vertices.append((0.0, 0.0, z))
        else:
            angles = (2 * math.pi * i / segments for i in range(segments))
            vertices.extend((radius * math.cos(a), radius * math.sin(a), z) for a in angles)
        rings.append(range(start, len(vertices)))
    return vertices, rings


def _connect(a, b, segments):
    for i in range(segments):
        j = (i + 1) % segments
        if len(a) > 1 and len(b) > 1:
            yield a[i], a[j], b[j], b[i]
        elif len(b) > 1:
            yield a[0], b[j], b[i]
        elif len(a) > 1:
            yield a[i], a[j], b[0]


def _caps(rings):
    if len(rings[0]) > 1:
        yield tuple(reversed(rings[0]))
    if len(rings[-1]) > 1:
        yield tuple(rings[-1])
