"""Будущие автоматизированные тесты модуля score. Участник №2."""
import unittest
from unittest.mock import patch

from game.score import update_record


class ScoreTests(unittest.TestCase):
    def test_best_score_per_mode(self):
        scores = {"easy": 0, "normal": 50, "hard": 0}
        with patch("game.storage.write_scores") as write, patch(
            "game.storage.read_scores", return_value={"hard": 200}
        ):
            update_record(scores, "scores.json", "normal", 40)
            write.assert_not_called()
            update_record(scores, "scores.json", "normal", 100)
            write.assert_called_once_with("scores.json", scores)
        self.assertEqual(scores, {"easy": 0, "normal": 100, "hard": 200})
