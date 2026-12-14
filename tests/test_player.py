import unittest
from math import hypot

from game.mechanics import BREAKER, DEFENSE_LINE, DIFFICULTIES, Game, Enemy, MAX_ENERGY, PLAYER_MAX_Y, PLAYER_MIN_Y, PULSE_COST, PULSE_RADIUS, WIDTH


class PlayerTests(unittest.TestCase):
    def setUp(self):
        self.game = Game(DIFFICULTIES[1])

    def advance(self, frames=1, dx=0, dy=0, firing=False):
        for _ in range(frames):
            self.game.update(1 / 120, dx, dy, firing)

    def spawn(self, kind, x=100, y=200):
        enemy = Enemy(kind, x, x, y, kind.health)
        self.game.enemies.append(enemy)
        return enemy

    def test_speed_at_different_frame_rates(self):
        for fps in (30, 60, 120):
            with self.subTest(fps=fps):
                game = Game(DIFFICULTIES[1])
                for _ in range(fps // 2):
                    game.update(1 / fps, 1, 0, False)
                self.assertAlmostEqual(game.player_x, WIDTH / 2 + 160)

    def test_diagonal(self):
        self.advance(12, -1, -1)
        self.assertAlmostEqual(hypot(self.game.player_x - WIDTH / 2,
                                     self.game.player_y - PLAYER_MAX_Y), 32)

    def test_bounds(self):
        self.advance(180, -1)
        self.advance(50, dy=-1)
        self.assertEqual((self.game.player_x, self.game.player_y), (25, PLAYER_MIN_Y))
        self.advance(360, 1)
        self.advance(50, dy=1)
        self.assertEqual((self.game.player_x, self.game.player_y), (WIDTH - 25, PLAYER_MAX_Y))

    def test_shield_cost_lifetime_and_range(self):
        self.game.energy = PULSE_COST - 1
        self.assertFalse(self.game.deploy_pulse())
        self.game.energy = PULSE_COST
        self.assertTrue(self.game.deploy_pulse())
        self.assertEqual(self.game.energy, 0)
        self.game.energy = MAX_ENERGY
        self.assertFalse(self.game.deploy_pulse())
        self.spawn(BREAKER, WIDTH / 2 + PULSE_RADIUS, DEFENSE_LINE)
        self.spawn(BREAKER, WIDTH / 2 - PULSE_RADIUS - 1, DEFENSE_LINE)
        self.advance(1, dx=1)
        self.assertEqual(self.game.pulse.x, WIDTH / 2)
        self.assertEqual((self.game.defense, self.game.score), (3, 0))
        self.advance(286)
        self.assertIsNotNone(self.game.pulse)
        self.advance(2)
        self.assertIsNone(self.game.pulse)
