"""3D vector math on tuples."""

import math


def subtract(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def length(a):
    return math.sqrt(dot(a, a))


def normalize(a):
    size = length(a)
    return (a[0] / size, a[1] / size, a[2] / size) if size > 1e-12 else (0.0, 0.0, 0.0)


def rotate(vector, axis, angle):
    """Rotate around a unit axis (Rodrigues' formula)."""
    c, s = math.cos(angle), math.sin(angle)
    k, d = cross(axis, vector), dot(axis, vector) * (1 - c)
    return tuple(vector[i] * c + k[i] * s + axis[i] * d for i in range(3))


def rotate_between(vector, start, end):
    """Rotate a vector by the shortest rotation that takes start to end."""
    axis = cross(start, end)
    size = length(axis)
    if size < 1e-9:
        return vector
    return rotate(vector, normalize(axis), math.atan2(size, dot(start, end)))
