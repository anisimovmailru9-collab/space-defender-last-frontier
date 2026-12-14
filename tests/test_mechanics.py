import unittest

from game.mechanics import DIFFICULTIES, Game, Enemy, SCOUT, Shot, WIDTH, overlaps


class MechanicsTests(unittest.TestCase):
    def setUp(self):
        self.game = Game(DIFFICULTIES[1])

    def advance(self, frames=1, dx=0, dy=0, firing=False):
        for _ in range(frames):
            self.game.update(1 / 120, dx, dy, firing)

    def spawn(self, kind, x=100, y=200):
        enemy = Enemy(kind, x, x, y, kind.health)
        self.game.enemies.append(enemy)
        return enemy

    def test_time_limits(self):
        self.game.update(-1, 1, 0, True)
        self.assertFalse(self.game.player_shots)
        self.game.update(4, 1, 0, False)
        self.assertAlmostEqual(self.game.player_x, WIDTH / 2 + 32)

    def test_collision_and_invulnerability(self):
        self.spawn(SCOUT, self.game.player_x, self.game.player_y)
        self.advance()
        self.assertEqual(self.game.hull, 2)
        self.game.enemy_shots.append(Shot(self.game.player_x, self.game.player_y, 0, 0))
        self.advance(140)
        self.assertEqual(self.game.hull, 2)
        self.game.enemy_shots.append(Shot(self.game.player_x, self.game.player_y, 0, 0))
        self.advance()
        self.assertEqual(self.game.hull, 1)

    def test_rectangles_touching(self):
        self.assertTrue(overlaps(0, 0, 5, 5, 10, 10, 5, 5))
        self.assertFalse(overlaps(0, 0, 5, 5, 10, 11, 5, 5))
