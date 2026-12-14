"""Будущие автоматизированные тесты модуля settings. Участник №2."""
import unittest

from game.settings import DIFFICULTIES, DIFFICULTY_KEYS


class SettingsTests(unittest.TestCase):
    def test_menu_order(self):
        self.assertEqual(DIFFICULTY_KEYS, ("easy", "normal", "hard"))
        self.assertTrue(all(DIFFICULTIES.values()))
