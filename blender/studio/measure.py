"""Measure dimensions and triangle count."""

from mathutils import Vector


def count_triangles(obj):
    return sum(len(p.vertices) - 2 for p in obj.data.polygons)


def bounds(objects):
    points = [obj.matrix_world @ v.co for obj in objects for v in obj.data.vertices]
    low = Vector([min(p[i] for p in points) for i in range(3)])
    high = Vector([max(p[i] for p in points) for i in range(3)])
    return low, high


def measure(objects):
    parts = [{"id": obj.name, **_describe([obj])} for obj in objects]
    return {**_describe(objects), "parts": parts}


def _describe(objects):
    low, high = bounds(objects)
    return {
        "min": _round(low),
        "max": _round(high),
        "size": _round(high - low),
        "triangles": sum(count_triangles(obj) for obj in objects),
    }


def _round(vector):
    return [round(c, 4) for c in vector]
