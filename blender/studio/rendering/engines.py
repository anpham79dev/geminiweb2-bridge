"""Choose the render engine for each image type."""

import colorsys

import bpy

GOLDEN_RATIO = 0.618034


def use_material_engine():
    render = bpy.context.scene.render
    try:
        render.engine = "BLENDER_EEVEE_NEXT"  # 4.2 to 4.5
    except TypeError:
        render.engine = "BLENDER_EEVEE"  # 5.0 and later


def use_id_engine(objects):
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_WORKBENCH"
    shading = scene.display.shading
    shading.light, shading.color_type = "STUDIO", "OBJECT"
    shading.show_cavity, shading.show_object_outline = True, True
    for index, obj in enumerate(objects):
        obj.color = _distinct_color(index)


def _distinct_color(index):
    return (*colorsys.hsv_to_rgb(index * GOLDEN_RATIO % 1, 0.45, 0.9), 1)
