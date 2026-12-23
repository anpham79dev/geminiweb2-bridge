"""Shading and UV unwrapping."""

import math

import bpy

SHARP_ANGLE = math.radians(35)
UV_ANGLE = math.radians(66)


def shade_smooth(mesh):
    """Smooth curved surfaces, keep sharp angles crisp."""
    mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
    mesh.set_sharp_from_angle(angle=SHARP_ANGLE)


def unwrap(objects):
    if not objects:
        return
    select_only(objects)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=UV_ANGLE, island_margin=0.01)
    bpy.ops.object.mode_set(mode="OBJECT")


def select_only(objects):
    bpy.ops.object.select_all(action="DESELECT")
    for obj in objects:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
