"""Build the scene from scene JSON."""

import math

import bmesh
import bpy

from ..errors import BuildError
from ..geometry import build_shape
from .finishing import shade_smooth, unwrap
from .materials import DEFAULT, create_material, create_materials
from .modifiers import Context, add_modifier, bake

WELD_DISTANCE = 1e-6


def build_scene(scene):
    """Return the objects to export, with modifiers baked into their meshes."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    parts = scene["parts"]
    objects = {part["id"]: _create_object(part) for part in parts}
    _assign_materials(parts, objects, scene["materials"])
    _apply_modifiers(parts, objects)
    visible = _drop_cutters(parts, objects)
    _require_faces(visible)
    for obj in visible:
        shade_smooth(obj.data)
    unwrap(visible)
    return visible


def _create_object(part):
    obj = bpy.data.objects.new(part["id"], _create_mesh(part))
    obj.location = part["location"]
    obj.rotation_euler = [math.radians(angle) for angle in part["rotation"]]
    bpy.context.scene.collection.objects.link(obj)
    return obj


def _create_mesh(part):
    vertices, faces = build_shape(part["shape"])
    mesh = bpy.data.meshes.new(part["id"])
    mesh.from_pydata(vertices, [], faces)
    mesh.validate()
    _clean_mesh(mesh)
    return mesh


def _clean_mesh(mesh):
    """Merge duplicate vertices and point normals outward."""
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=WELD_DISTANCE)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()


def _assign_materials(parts, objects, specs):
    materials = create_materials(specs)
    fallback = create_material(DEFAULT)
    for part in parts:
        objects[part["id"]].data.materials.append(materials.get(part["material"], fallback))


def _apply_modifiers(parts, objects):
    origin = bpy.data.objects.new("mirror_origin", None)
    bpy.context.scene.collection.objects.link(origin)
    context = Context(objects=objects, origin=origin)
    for part in parts:
        for spec in part["modifiers"]:
            add_modifier(objects[part["id"]], spec, context)
    bake(list(objects.values()))
    bpy.data.objects.remove(origin, do_unlink=True)


def _drop_cutters(parts, objects):
    visible = []
    for part in parts:
        obj = objects[part["id"]]
        if part["cutter"]:
            bpy.data.objects.remove(obj, do_unlink=True)
        else:
            visible.append(obj)
    bpy.context.view_layer.update()
    return visible


def _require_faces(objects):
    if empty := [obj.name for obj in objects if not obj.data.polygons]:
        raise BuildError(f"parts have no faces left after building (check booleans): {', '.join(empty)}")
