import unittest

from app.database import AssetVersion
from app.services.progress import loop_progress


def make_versions(*rows: tuple[str, int, int | None]) -> list[AssetVersion]:
    return [
        AssetVersion(id=i, number=i, kind="model", status="ready", stage=stage, score=score, critic_score=critic)
        for i, (stage, score, critic) in enumerate(rows, 1)
    ]


class LoopProgressTest(unittest.TestCase):
    def _best(self, *rows):
        return loop_progress(make_versions(*rows))["best_version_id"]

    def _stalled(self, *rows):
        return loop_progress(make_versions(*rows))["stalled"]

    def test_no_versions(self):
        self.assertEqual(loop_progress([]), {"best_version_id": None, "stalled": False})

    def test_unscored_version_does_not_beat_a_scored_one(self):
        self.assertEqual(self._best(("form", 100, 92), ("form", 100, None)), 1)

    def test_code_score_is_used_before_any_critic_score(self):
        self.assertEqual(self._best(("form", 70, None), ("form", 85, None), ("form", 80, None)), 2)

    def test_earlier_stage_does_not_beat_the_current_one(self):
        self.assertEqual(self._best(("blockout", 100, 95), ("material", 100, 88)), 2)

    def test_equal_scores_pick_the_newer_version(self):
        self.assertEqual(self._best(("form", 100, 80), ("form", 100, 80)), 2)

    def test_stalled_after_three_versions_without_improvement(self):
        same = ("form", 100, 70)
        self.assertFalse(self._stalled(same, same, same))
        self.assertTrue(self._stalled(same, same, same, same))
        self.assertFalse(self._stalled(same, same, same, ("form", 100, 75)))
