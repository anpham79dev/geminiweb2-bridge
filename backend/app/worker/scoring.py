"""Code-check score of a version."""

from ..domain.shapes import PRIMITIVES

ERROR_PENALTY = 15
WARNING_PENALTY = 3


def score_findings(findings: list[dict]) -> int:
    penalty = sum(ERROR_PENALTY if f["level"] == "error" else WARNING_PENALTY for f in findings)
    return max(0, 100 - penalty)


def find_leftover_primitives(scene: dict | None, stage: str) -> list[dict]:
    """From the form stage onward, any remaining primitive needs a reason."""
    if not scene or stage == "blockout":
        return []
    return [_leftover_warning(part) for part in scene["parts"] if _is_unexplained_primitive(part)]


def _is_unexplained_primitive(part: dict) -> bool:
    return part["shape"]["type"] in PRIMITIVES and not part["cutter"] and not part["primitive_reason"].strip()


def _leftover_warning(part: dict) -> dict:
    return {
        "level": "warning",
        "code": "primitive_left",
        "part_id": part["id"],
        "message": f"'{part['id']}' is still a {part['shape']['type']} primitive with no primitive_reason",
    }
