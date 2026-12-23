"""Surfaces in world space, used to detect collisions and distances."""

from mathutils.bvhtree import BVHTree

MAX_SAMPLES = 1500


class Surface:
    def __init__(self, objects):
        self.vertices, polygons = [], []
        for obj in objects:
            base = len(self.vertices)
            self.vertices.extend(obj.matrix_world @ v.co for v in obj.data.vertices)
            polygons.extend(tuple(base + i for i in p.vertices) for p in obj.data.polygons)
        self.tree = BVHTree.FromPolygons(self.vertices, polygons)

    def samples(self):
        """Sample vertices sparsely so dense meshes are still checked quickly."""
        return self.vertices[:: max(1, len(self.vertices) // MAX_SAMPLES)]

    def is_near(self, point, tolerance):
        return self.tree.find_nearest(point, tolerance)[0] is not None

    def touches(self, other, tolerance):
        if self.tree.overlap(other.tree):
            return True
        return any(other.is_near(p, tolerance) for p in self.samples()) or any(
            self.is_near(p, tolerance) for p in other.samples()
        )
