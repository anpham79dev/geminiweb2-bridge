"""Centripetal Catmull-Rom interpolation: passes through every point without self-crossing on short segments."""

import math

STEPS_PER_SEGMENT = 10


def interpolate(points, smooth, closed=False, steps=STEPS_PER_SEGMENT):
    """Points may have any number of dimensions; extra ones (scale, angle) are interpolated along with position."""
    points = [tuple(float(c) for c in p) for p in points]
    if not smooth or len(points) < 3:
        return points
    segments = len(points) if closed else len(points) - 1
    samples = []
    for i in range(segments):
        controls = [_control_point(points, i + offset, closed) for offset in (-1, 0, 1, 2)]
        samples.extend(_sample_segment(controls, steps))
    if not closed:
        samples.append(points[-1])
    return samples


def _control_point(points, index, closed):
    """Control points, extended by one extra point at each end of an open path."""
    if closed:
        return points[index % len(points)]
    if index < 0:
        return _extend(points[0], points[1])
    if index >= len(points):
        return _extend(points[-1], points[-2])
    return points[index]


def _extend(end, neighbour):
    return tuple(2 * a - b for a, b in zip(end, neighbour))


def _sample_segment(p, steps):
    knots = [0.0]
    for a, b in zip(p, p[1:]):
        knots.append(knots[-1] + max(math.dist(a, b) ** 0.5, 1e-6))
    span = knots[2] - knots[1]
    return [_evaluate(p, knots, knots[1] + span * s / steps) for s in range(steps)]


def _evaluate(p, t, u):
    """Barry-Goldman algorithm."""
    a = [_mix(p[i], p[i + 1], t[i], t[i + 1], u) for i in range(3)]
    b = [_mix(a[i], a[i + 1], t[i], t[i + 2], u) for i in range(2)]
    return _mix(b[0], b[1], t[1], t[2], u)


def _mix(a, b, start, end, u):
    return tuple(((end - u) * x + (u - start) * y) / (end - start) for x, y in zip(a, b))
