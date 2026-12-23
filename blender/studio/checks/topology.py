"""Check that meshes are closed."""

import bmesh

from .finding import warning


def check_open_meshes(objects, spec):
    for obj in objects:
        if obj.name in spec["open_parts"]:
            continue
        if count := _count_bad_edges(obj.data):
            yield warning("open_mesh", f"'{obj.name}' has {count} open or non-manifold edges", obj.name)


def _count_bad_edges(mesh):
    bm = bmesh.new()
    bm.from_mesh(mesh)
    count = sum(not edge.is_manifold for edge in bm.edges)
    bm.free()
    return count
