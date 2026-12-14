"""Будущие автоматизированные тесты модуля storage. Участник №2."""
import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from game import storage
from game.mechanics import DIFFICULTIES, Game, Status


class StorageTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "scores.json"

    def test_bad_data(self):
        for raw in ("{", "[]", '{"easy":true,"normal":-1,"hard":"25"}'):
            self.path.write_text(raw, encoding="utf-8")
            self.assertEqual(storage.read_scores(self.path), {"easy": 0, "normal": 0, "hard": 0})

    def test_partial_scores(self):
        self.path.write_text(json.dumps({"hard": 123}), encoding="utf-8")
        self.assertEqual(storage.read_scores(self.path), {"easy": 0, "normal": 0, "hard": 123})

    def test_failed_replace_keeps_previous_scores(self):
        storage.write_scores(self.path, {"normal": 10})
        with patch.object(Path, "replace", side_effect=OSError), self.assertRaises(OSError):
            storage.write_scores(self.path, {"normal": 200})
        self.assertEqual(storage.read_scores(self.path)["normal"], 10)
        self.assertEqual(list(self.path.parent.iterdir()), [self.path])

    def test_cannot_create_temp_file(self):
        with patch("game.storage.NamedTemporaryFile", side_effect=PermissionError), \
             self.assertRaises(PermissionError):
            storage.write_scores(self.path, {"easy": 15})
        self.assertFalse(self.path.exists())

    def test_missing_file(self):
        self.assertEqual(storage.load_records(self.path), {"easy": 0, "normal": 0, "hard": 0})

    def test_reload_scores(self):
        scores = {"easy": 100, "normal": 180, "hard": 20}
        storage.write_scores(self.path, scores)
        self.assertEqual(storage.load_records(self.path), scores)

    def test_session_history(self):
        game = Game(DIFFICULTIES[1])
        game.score = 180
        for status in (Status.PLAYING, Status.LOST, Status.WON):
            game.status = status
            storage.record_session(self.path.parent, "Алекс", game)
        files = list((self.path.parent / "sessions").glob("*.json"))
        self.assertEqual(len(files), 3)
        records = [json.loads(path.read_text(encoding="utf-8")) for path in files]
        self.assertCountEqual([row["outcome"] for row in records], ["aborted", "lost", "won"])
        for row in records:
            self.assertEqual((row["player"], row["score"], row["difficulty"]), ("Алекс", 180, "normal"))
