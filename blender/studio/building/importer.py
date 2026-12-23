"""Import a GLB from an external source: normalize scale, place on the floor, reduce polygons."""

import bpy
from mathutils import Matrix, Vector

from ..errors import BuildError
from ..measure import bounds, count_triangles
from .finishing import unwrap
from .modifiers import bake


def import_glb(path, target_height, max_triangles):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=path)
    objects = [o for o in bpy.context.scene.objects if o.type == "MESH" and o.data.polygons]
    if not objects:
        raise BuildError("the GLB file contains no mesh")
    _flatten_hierarchy(objects)
    _normalize(objects, target_height)
    _reduce(objects, max_triangles)
    for index, obj in enumerate(objects, 1):
        obj.name = f"mesh_{index}"
    bpy.context.view_layer.update()
    unwrap([o for o in objects if not o.data.uv_layers])
    return objects


def _flatten_hierarchy(objects):
    """Drop parents and armatures while keeping the visible shape."""
    bpy.context.view_layer.update()
    transforms = [obj.matrix_world.copy() for obj in objects]
    bake(objects)
    for obj, transform in zip(objects, transforms):
        obj.parent = None
        obj.data.transform(transform)
        if transform.determinant() < 0:
            obj.data.flip_normals()
        obj.matrix_world = Matrix.Identity(4)
    for obj in list(bpy.context.scene.objects):
        if obj not in objects:
            bpy.data.objects.remove(obj, do_unlink=True)
    bpy.context.view_layer.update()


def _normalize(objects, target_height):
    low, high = bounds(objects)
    height = high.z - low.z
    if height <= 1e-9:
        raise BuildError("the model has zero height")
    base = Vector(((low.x + high.x) / 2, (low.y + high.y) / 2, low.z))
    transform = Matrix.Scale(target_height / height, 4) @ Matrix.Translation(-base)
    for obj in objects:
        obj.data.transform(transform)


def _reduce(objects, max_triangles):
    total = sum(count_triangles(obj) for obj in objects)
    if total <= max_triangles:
        return
    for obj in objects:
        obj.modifiers.new("decimate", "DECIMATE").ratio = max_triangles / total
    bake(objects)
