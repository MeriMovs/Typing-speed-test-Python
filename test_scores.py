"""Tests for saving and checking scores. Run them with:  python3 -m unittest"""

import tempfile
import unittest
from pathlib import Path

from typing_speed.scores import (
    best_score,
    is_valid_score,
    load_scores,
    save_score,
    top_scores,
)


class ScoreTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "scores.json"

    def test_missing_file_means_no_scores(self):
        self.assertEqual(load_scores(self.path), [])

    def test_damaged_file_means_no_scores(self):
        self.path.write_text("not json")
        self.assertEqual(load_scores(self.path), [])

    def test_record_is_reported_per_level(self):
        self.assertTrue(save_score("Easy", 40, 95, self.path))
        self.assertFalse(save_score("Easy", 30, 95, self.path))
        self.assertTrue(save_score("Easy", 50, 95, self.path))
        self.assertTrue(save_score("Hard", 20, 95, self.path))
        self.assertEqual(best_score(load_scores(self.path), "Easy"), 50)

    def test_top_scores_are_sorted_and_limited(self):
        for wpm in (10, 50, 30):
            save_score("Easy", wpm, 90, self.path)
        fastest = top_scores(load_scores(self.path), count=2)
        self.assertEqual([score["wpm"] for score in fastest], [50, 30])


class ScoreValidationTests(unittest.TestCase):
    def test_good_score_is_accepted(self):
        self.assertTrue(is_valid_score("Easy", 40.5, 95))

    def test_bad_scores_are_rejected(self):
        bad_scores = [
            ("Impossible", 40, 95),
            (["Easy"], 40, 95),
            ("Easy", "40", 95),
            ("Easy", True, 95),
            ("Easy", -1, 95),
            ("Easy", 40, 101),
            ("Easy", float("nan"), 95),
            ("Easy", float("inf"), 95),
        ]
        for level, wpm, accuracy in bad_scores:
            self.assertFalse(is_valid_score(level, wpm, accuracy))


if __name__ == "__main__":
    unittest.main()
