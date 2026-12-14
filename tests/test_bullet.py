import unittest

from game.mechanics import DIFFICULTIES, Game, Enemy, SCOUT, Shot


class BulletTests(unittest.TestCase):
    def setUp(self):
        self.game = Game(DIFFICULTIES[1])

    def advance(self, frames=1, dx=0, dy=0, firing=False):
        for _ in range(frames):
            self.game.update(1 / 120, dx, dy, firing)

    def spawn(self, kind, x=100, y=200):
        enemy = Enemy(kind, x, x, y, kind.health)
        self.game.enemies.append(enemy)
        return enemy

    def test_fire_rate_and_cleanup(self):
        self.advance(26, firing=True)
        self.assertEqual(len(self.game.player_shots), 1)
        self.advance(2, firing=True)
        self.assertEqual(len(self.game.player_shots), 2)
        self.advance(100)
        self.assertFalse(self.game.player_shots)

    def test_shot_hits_only_nearest(self):
        far = self.spawn(SCOUT, y=190)
        self.spawn(SCOUT, y=205)
        self.game.player_shots.append(Shot(100, 205, 0, -640))
        self.advance()
        self.assertEqual(self.game.enemies, [far])
        self.assertEqual((self.game.score, self.game.energy), (100, 15))
