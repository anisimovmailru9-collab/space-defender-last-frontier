"""Будущие автоматизированные тесты модуля storage. Участник №2."""
import unittest
from pathlib import Path
from unittest.mock import patch

from game import storage


class StorageTests(unittest.TestCase):
    def test_no_backend(self):
        with patch.object(storage, "read_scores", None):
            self.assertEqual(storage.load_records(Path("scores.json")), {"easy": 0, "normal": 0, "hard": 0})

    def test_forward_session(self):
        game = object()
        with patch.object(storage, "save_session") as save:
            storage.record_session(Path("data"), "Игрок", game)
            save.assert_called_once_with(Path("data/sessions"), "Игрок", game)
