"""Place the camera so the object fits entirely in frame."""

import math

import bpy
from mathutils import Vector

from ..measure import bounds

FIELD_OF_VIEW = math.radians(35)
# Direction from the object to the camera. The front faces -Y.
DIRECTIONS = {
    "front": (0, -1, 0),
    "back": (0, 1, 0),
    "right": (1, 0, 0),
    "left": (-1, 0, 0),
    "top": (0, 0, 1),
    "bottom": (0, 0, -1),
    "perspective": (-0.75, -1, 0.6),
    "perspective_back": (0.75, 1, 0.6),
}


def create_camera():
    camera = bpy.data.objects.new("camera", bpy.data.cameras.new("camera"))
    bpy.context.scene.collection.objects.link(camera)
    bpy.context.scene.camera = camera
    return camera


def frame(camera, targets, view, margin):
    low, high = bounds(targets)
    radius = max((high - low).length / 2, 1e-3)
    if view.startswith("perspective"):
        distance = _use_perspective(camera.data, radius * margin)
    else:
        distance = _use_orthographic(camera.data, radius, max(high - low) * margin)
    _set_clipping(camera.data, distance, radius)
    direction = Vector(DIRECTIONS[view]).normalized()
    camera.location = (low + high) / 2 + direction * distance
    camera.rotation_euler = (-direction).to_track_quat("-Z", "Y").to_euler()
    bpy.context.view_layer.update()


def _use_perspective(data, radius):
    data.type, data.angle = "PERSP", FIELD_OF_VIEW
    return radius / math.sin(FIELD_OF_VIEW / 2)


def _use_orthographic(data, radius, width):
    data.type, data.ortho_scale = "ORTHO", max(width, 1e-3)
    return radius * 4


def _set_clipping(data, distance, radius):
    """Wide depth range so close-ups still show the rest of the model."""
    data.clip_start = max(distance - radius * 50, distance * 0.01)
    data.clip_end = distance + radius * 50
