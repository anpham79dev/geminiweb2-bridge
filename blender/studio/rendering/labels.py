"""Positions of id labels on the image, in 0-1 coordinates from the top left."""

import bpy
from bpy_extras.object_utils import world_to_camera_view

from ..measure import bounds


def project_labels(camera, objects):
    labels = []
    for obj in objects:
        x, y, _ = world_to_camera_view(bpy.context.scene, camera, _anchor(obj))
        if 0 <= x <= 1 and 0 <= y <= 1:
            labels.append({"id": obj.name, "x": round(x, 4), "y": round(1 - y, 4)})
    return labels


def _anchor(obj):
    """The actual vertex nearest the center, so labels of symmetric parts do not land in the empty middle."""
    low, high = bounds([obj])
    center = (low + high) / 2
    return min((obj.matrix_world @ v.co for v in obj.data.vertices), key=lambda p: (p - center).length_squared)
