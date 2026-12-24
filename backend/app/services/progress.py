"""Assess loop progress: the best version and signs of stalling."""

from ..database import AssetVersion

STALL_WINDOW = 3


def loop_progress(versions: list[AssetVersion]) -> dict:
    candidates = _comparable([v for v in versions if v.kind == "model" and v.status == "ready"])
    if not candidates:
        return {"best_version_id": None, "stalled": False}
    # On equal scores, take the newer version
    best = max(candidates, key=lambda v: (_total_score(v), v.number))
    return {"best_version_id": best.id, "stalled": _is_stalled(candidates)}


def _comparable(ready: list[AssetVersion]) -> list[AssetVersion]:
    """Versions of the current stage. Once one has a critic score, those without one cannot be compared with it."""
    current = [v for v in ready if v.stage == ready[-1].stage]
    return [v for v in current if v.critic_score is not None] or current


def _total_score(version: AssetVersion) -> float:
    """Average of the code score and critic score; code score only if there is no critic score yet."""
    return version.score if version.critic_score is None else (version.score + version.critic_score) / 2


def _is_stalled(candidates: list[AssetVersion]) -> bool:
    """The last three versions are no better than the earlier ones."""
    scores = [_total_score(v) for v in candidates]
    recent, earlier = scores[-STALL_WINDOW:], scores[:-STALL_WINDOW]
    return bool(earlier) and max(recent) <= max(earlier)
