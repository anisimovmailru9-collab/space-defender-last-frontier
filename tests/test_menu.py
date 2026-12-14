"""Будущие автоматизированные тесты модуля menu. Участник №2."""
import unittest
from unittest.mock import patch

from .test_interface import InterfaceTestCase
import pygame
from game import mechanics
from game.settings import CYAN


class MenuTests(InterfaceTestCase):
    def test_click_through_preview_and_exit(self):
        with patch.object(mechanics, "Game", None, create=True):
            self.click_button("menu", 0)
            self.assertEqual(self.app.state, "difficulty")
            self.click_button("difficulty", 2)
            self.assertEqual(self.app.difficulty_index, 2)
            self.assertEqual(self.app.state, "playing")
            self.assertIsNone(self.app.game)
            self.app.draw()
        self.press(pygame.K_ESCAPE)
        self.assertEqual(self.app.state, "menu")
        self.click_button("menu", 1)
        self.assertFalse(self.app.running)

    def test_back_button_and_highlight(self):
        self.click_button("menu", 0)
        self.app.draw()
        rect, _, _ = self.app.menus["difficulty"].buttons[1]
        self.assertEqual(self.app.screen.get_at(rect.midtop)[:3], CYAN)
        self.click_button("difficulty", 3)
        self.assertEqual(self.app.state, "menu")
