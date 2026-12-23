import bpy
from mathutils import Vector

# Name, direction from the object to the light, intensity
SUNS = (
    ("key", (-0.6, -1, 1.2), 3.0),
    ("fill", (1, -0.4, 0.6), 1.2),
    ("rim", (0.3, 1, 0.8), 1.5),
)


def setup_lighting():
    for name, direction, energy in SUNS:
        _add_sun(name, direction, energy)
    _add_world()


def _add_sun(name, direction, energy):
    light = bpy.data.lights.new(name, "SUN")
    light.energy, light.angle = energy, 0.3
    obj = bpy.data.objects.new(name, light)
    obj.rotation_euler = (-Vector(direction)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(obj)


def _add_world():
    world = bpy.data.worlds.new("world")
    world.use_nodes = True
    background = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    background.inputs["Color"].default_value = (0.8, 0.82, 0.85, 1)
    background.inputs["Strength"].default_value = 0.6
    bpy.context.scene.world = world
