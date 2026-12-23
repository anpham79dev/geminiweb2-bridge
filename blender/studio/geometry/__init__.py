"""Generate meshes from shape descriptions. Pure Python only, no bpy dependency.

Each builder takes a shape dict and returns (vertices, faces).
"""

from .extrude import extrude
from .lathe import lathe
from .loft import loft
from .primitives import box, cylinder, free_mesh, sphere, torus
from .sweep import sweep

BUILDERS = {
    "box": box,
    "cylinder": cylinder,
    "sphere": sphere,
    "torus": torus,
    "lathe": lathe,
    "loft": loft,
    "sweep": sweep,
    "extrude": extrude,
    "mesh": free_mesh,
}


def build_shape(shape):
    return BUILDERS[shape["type"]](shape)
