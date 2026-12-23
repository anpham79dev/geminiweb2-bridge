"""Apply Gemini's revision to the current scene."""

from .replies import RevisionReply
from .scene import Scene


def apply_revision(scene: Scene, reply: RevisionReply, locked: set[str]) -> Scene:
    """Return a new, fully revalidated scene. The old scene is unchanged."""
    _check_locked(reply, locked)
    _check_removed(scene, reply)
    parts = {p.id: p for p in scene.parts if p.id not in reply.remove_parts}
    parts |= {p.id: p for p in reply.set_parts}
    materials = {m.id: m for m in [*scene.materials, *reply.set_materials]}
    result = Scene(name=scene.name, spec=scene.spec, materials=list(materials.values()), parts=list(parts.values()))
    _check_views(result, reply)
    return result


def _check_locked(reply: RevisionReply, locked: set[str]) -> None:
    touched = {p.id for p in reply.set_parts} | set(reply.remove_parts)
    if blocked := sorted(touched & locked):
        raise ValueError(f"locked parts must not be edited: {', '.join(blocked)}")


def _check_removed(scene: Scene, reply: RevisionReply) -> None:
    if unknown := sorted(set(reply.remove_parts) - {p.id for p in scene.parts}):
        raise ValueError(f"remove_parts has ids that do not exist: {', '.join(unknown)}")


def _check_views(scene: Scene, reply: RevisionReply) -> None:
    visible = {p.id for p in scene.parts if not p.cutter}
    if unknown := sorted({v.part_id for v in reply.view_requests} - visible):
        raise ValueError(f"view_requests points to parts that do not exist: {', '.join(unknown)}")
