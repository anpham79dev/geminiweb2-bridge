import bpy

RESOLUTION = 768


def setup_output():
    scene = bpy.context.scene
    scene.render.resolution_x = scene.render.resolution_y = RESOLUTION
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    # Keep colors true to the hex codes in scene JSON
    scene.view_settings.view_transform = "Standard"
