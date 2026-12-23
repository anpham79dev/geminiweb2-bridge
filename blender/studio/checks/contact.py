"""Find floating parts: those not connected to the group resting on the lowest point."""

from itertools import combinations

from ..measure import bounds
from .finding import error
from .surface import Surface


def check_floating(objects, spec, tolerance):
    boxes = {obj.name: bounds([obj]) for obj in objects}
    links = _contact_graph(objects, boxes, tolerance)
    supported = _reachable(links, _grounded(boxes, tolerance))
    for name in links:
        if name not in supported and name not in spec["detached_parts"]:
            yield error("floating", f"'{name}' is floating, not touching the rest", name)


def _contact_graph(objects, boxes, tolerance):
    surfaces = {obj.name: Surface([obj]) for obj in objects}
    links = {name: set() for name in surfaces}
    for a, b in combinations(surfaces, 2):
        if _boxes_near(boxes[a], boxes[b], tolerance) and surfaces[a].touches(surfaces[b], tolerance):
            links[a].add(b)
            links[b].add(a)
    return links


def _boxes_near(a, b, tolerance):
    return all(a[0][i] - tolerance <= b[1][i] and b[0][i] - tolerance <= a[1][i] for i in range(3))


def _grounded(boxes, tolerance):
    floor = min(low.z for low, _ in boxes.values())
    return {name for name, (low, _) in boxes.items() if low.z <= floor + tolerance}


def _reachable(links, start):
    seen, stack = set(start), list(start)
    while stack:
        fresh = links[stack.pop()] - seen
        seen |= fresh
        stack.extend(fresh)
    return seen
