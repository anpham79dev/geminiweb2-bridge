"""2D cross-sections and joining them into a mesh."""

import math


def superellipse(width, height, exponent, segments):
    """exponent 2 is an ellipse; larger values approach a rectangle."""
    points = []
    for i in range(segments):
        angle = 2 * math.pi * i / segments
        c, s = math.cos(angle), math.sin(angle)
        radius = (abs(c) ** exponent + abs(s) ** exponent) ** (-1 / exponent)
        points.append((width / 2 * radius * c, height / 2 * radius * s))
    return points


def counter_clockwise(points):
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(points, points[1:] + points[:1]))
    return list(points) if area > 0 else list(reversed(points))


def bridge_rings(rings, closed=False):
    """Join rings with equal point counts, capping both ends unless closed."""
    size, count = len(rings[0]), len(rings)
    vertices = [v for ring in rings for v in ring]
    faces = []
    for r in range(count if closed else count - 1):
        faces.extend(_quad_strip(r * size, ((r + 1) % count) * size, size))
    if not closed:
        faces.append(tuple(reversed(range(size))))
        faces.append(tuple(range((count - 1) * size, count * size)))
    return vertices, faces


def _quad_strip(first, second, size):
    for i in range(size):
        j = (i + 1) % size
        yield first + i, first + j, second + j, second + i
