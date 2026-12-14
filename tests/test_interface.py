"""Будущие автоматизированные тесты модуля interface. Участник №2."""

import json
import os
import unittest
from collections import defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"

import pygame

from game import mechanics
from game.interface import App, CYAN, PANEL
from game.storage import read_scores, save_session


class InterfaceTestCase(unittest.TestCase):
    def setUp(self):
        pygame.display.init()
        pygame.font.init()
        self.addCleanup(pygame.quit)
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.directory = Path(directory.name)
        self.app = App("Тест", "normal", self.directory)

    def press(self, key):
        self.app.handle_event(pygame.event.Event(pygame.KEYDOWN, key=key))

    def click_button(self, screen, index):
        rect, _, _ = self.app.menus[screen].buttons[index]
        self.app.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=rect.center))

    def sessions(self):
        return [json.loads(p.read_text(encoding="utf-8"))
                for p in (self.directory / "sessions").glob("*.json")]


@unittest.skipUnless(hasattr(mechanics, "Game"), "Требуется командный модуль механики")
class InterfaceTests(InterfaceTestCase):
    def test_menu_and_start(self):
        self.press(pygame.K_RIGHT)
        self.press(pygame.K_RIGHT)
        self.assertEqual(self.app.difficulty_index, 0)
        self.press(pygame.K_a)
        self.press(pygame.K_RETURN)
        self.assertEqual(self.app.game.difficulty.key, "hard")

    def test_movement_and_fire(self):
        self.app.start_game()
        keys = defaultdict(bool, {pygame.K_d: True, pygame.K_SPACE: True})
        with patch("pygame.key.get_pressed", return_value=keys):
            self.app.update(0.05)
        self.assertAlmostEqual(self.app.game.player_x, mechanics.WIDTH / 2 + 16)
        self.assertEqual(len(self.app.game.player_shots), 1)

    def test_pause_focus_and_shield(self):
        self.app.start_game()
        game = self.app.game
        game.energy = 60
        self.app.handle_event(pygame.event.Event(pygame.WINDOWFOCUSLOST))
        self.app.update(0.1)
        self.press(pygame.K_e)
        self.app.draw()
        self.assertTrue(self.app.paused)
        self.assertEqual(game.spawn_in, 1.4)
        self.assertIsNone(game.pulse)
        self.press(pygame.K_p)
        self.press(pygame.K_e)
        self.assertIsNotNone(game.pulse)

    def test_battle_drawing(self):
        self.app.start_game()
        game = self.app.game
        game.energy = 90
        game.deploy_pulse()
        game.enemies = [mechanics.Enemy(kind, x, x, 200, kind.health)
                        for x, kind in zip((100, 200, 300), (mechanics.SCOUT, mechanics.FRIGATE, mechanics.BREAKER))]
        game.enemy_shots.append(mechanics.Shot(200, 300, 0, 220))
        game.player_shots.append(mechanics.Shot(480, 400, 0, -640))
        self.app.draw()
        self.assertEqual(self.app.screen.get_at((480, 400))[:3], CYAN)
        self.assertEqual(self.app.screen.get_at((2, 2))[:3], PANEL)
        game.intermission = 1
        self.app.draw()

    @unittest.skipUnless(save_session is not None, "Требуется командный модуль результатов")
    def test_play_again_records_each_score_once(self):
        for score in (180, 100, 0):
            self.press(pygame.K_RETURN)
            self.app.game.score = score
            self.app.game.hull = 0
            self.app.update(0.01)
            self.app.update(0.01)
            self.app.draw()
            self.assertEqual(self.app.game.status, mechanics.Status.LOST)
        self.assertEqual(sorted(s["score"] for s in self.sessions()), [0, 100, 180])
        self.assertEqual(read_scores(self.app.score_path)["normal"], 180)
        self.press(pygame.K_ESCAPE)
        self.assertIsNone(self.app.game)
        self.press(pygame.K_ESCAPE)
        self.assertFalse(self.app.running)

    @unittest.skipUnless(save_session is not None, "Требуется командный модуль результатов")
    def test_victory_saved(self):
        self.app.start_game()
        game = self.app.game
        game.wave_index = len(mechanics.WAVES) - 1
        game.next_enemy = len(mechanics.WAVES[-1].formation)
        self.app.update(0.01)
        self.app.draw()
        self.app.handle_event(pygame.event.Event(pygame.QUIT))
        result, = self.sessions()
        self.assertEqual((result["outcome"], result["player"], result["wave"]), ("won", "Тест", 3))

    @unittest.skipUnless(save_session is not None, "Требуется командный модуль результатов")
    def test_abandon_from_pause(self):
        self.app.start_game()
        self.press(pygame.K_ESCAPE)
        self.press(pygame.K_m)
        self.assertIsNone(self.app.game)
        self.assertEqual(self.sessions()[0]["outcome"], "aborted")

    @unittest.skipUnless(save_session is not None, "Требуется командный модуль результатов")
    def test_event_loop_quit(self):
        start = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN)
        close = pygame.event.Event(pygame.QUIT)
        with patch("pygame.event.get", side_effect=[[start], [close, close]]):
            self.app.run()
        self.assertFalse(self.app.running)
        self.assertEqual(len(self.sessions()), 1)

    def test_save_failure(self):
        self.app.start_game()
        self.app.game.defense = 0
        self.app.game.score = 100
        with patch("game.storage.save_session", side_effect=OSError), \
             patch("game.storage.write_scores", side_effect=OSError), patch("builtins.print"):
            self.app.update(0.01)
        self.assertTrue(self.app.save_error)
        self.app.draw()
        self.press(pygame.K_m)
        self.app.draw()

    def test_unassigned_keys_and_blink(self):
        self.press(pygame.K_SPACE)
        self.assertIsNone(self.app.game)
        self.app.start_game()
        self.app.game.invulnerability = 0.1
        self.app.draw()
        self.app.game.status = mechanics.Status.LOST
        self.press(pygame.K_d)
        self.assertEqual(self.app.game.status, mechanics.Status.LOST)

    def test_stopped_loop(self):
        self.app.running = False
        with patch("pygame.event.get") as get_events:
            self.app.run()
            get_events.assert_not_called()
