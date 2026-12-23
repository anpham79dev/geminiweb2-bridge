"""Attach Blender modifiers as described in scene JSON."""

import math
from dataclasses import dataclass

import bpy

BEVEL_ANGLE = math.radians(35)


@dataclass
class Context:
    objects: dict  # id -> object, so booleans can find their cutter
    origin: object  # empty at the world origin, used as the symmetry center


def add_modifier(obj, spec, context):
    HANDLERS[spec["type"]](obj, spec, context)


def _bevel(obj, spec, _):
    modifier = obj.modifiers.new("bevel", "BEVEL")
    modifier.width, modifier.segments = spec["width"], spec["segments"]
    modifier.limit_method, modifier.angle_limit = "ANGLE", BEVEL_ANGLE


def _subdivision(obj, spec, _):
    modifier = obj.modifiers.new("subdivision", "SUBSURF")
    modifier.levels = modifier.render_levels = spec["levels"]


def _solidify(obj, spec, _):
    modifier = obj.modifiers.new("solidify", "SOLIDIFY")
    modifier.thickness, modifier.offset = spec["thickness"], 0


def _mirror(obj, spec, context):
    modifier = obj.modifiers.new("mirror", "MIRROR")
    modifier.mirror_object = context.origin
    modifier.use_axis = [axis in spec["axes"] for axis in "xyz"]
    modifier.use_mirror_merge, modifier.merge_threshold = True, 1e-4


def _array(obj, spec, _):
    modifier = obj.modifiers.new("array", "ARRAY")
    modifier.count = spec["count"]
    modifier.use_relative_offset, modifier.use_constant_offset = False, True
    modifier.constant_offset_displace = spec["offset"]


def _boolean(obj, spec, context):
    modifier = obj.modifiers.new("boolean", "BOOLEAN")
    modifier.operation, modifier.solver = spec["operation"].upper(), "EXACT"
    modifier.object = context.objects[spec["target"]]


HANDLERS = {
    "bevel": _bevel,
    "subdivision": _subdivision,
    "solidify": _solidify,
    "mirror": _mirror,
    "array": _array,
    "boolean": _boolean,
}


def bake(objects):
    """Evaluate every modifier before replacing any mesh: booleans need their cutters intact."""
    depsgraph = bpy.context.evaluated_depsgraph_get()
    meshes = [bpy.data.meshes.new_from_object(o.evaluated_get(depsgraph), depsgraph=depsgraph) for o in objects]
    for obj, mesh in zip(objects, meshes):
        obj.modifiers.clear()
        obj.data = mesh
        mesh.name = obj.name
