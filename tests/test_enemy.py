import unittest

from game.mechanics import DEFENSE_LINE, DIFFICULTIES, FRIGATE, Game, Enemy, MAX_ENERGY, Shot


class EnemyTests(unittest.TestCase):
    def setUp(self):
        self.game = Game(DIFFICULTIES[1])

    def advance(self, frames=1, dx=0, dy=0, firing=False):
        for _ in range(frames):
            self.game.update(1 / 120, dx, dy, firing)

    def spawn(self, kind, x=100, y=200):
        enemy = Enemy(kind, x, x, y, kind.health)
        self.game.enemies.append(enemy)
        return enemy

    def test_frigate_needs_two_hits(self):
        enemy = self.spawn(FRIGATE)
        self.game.energy = 95
        for health in (1, 0):
            self.game.player_shots.append(Shot(100, 200, 0, -640))
            self.advance()
            self.assertEqual(enemy.health, health)
            self.assertEqual(self.game.score, 0 if health else 180)
        self.assertEqual(self.game.energy, MAX_ENERGY)
        self.assertFalse(self.game.enemies)

    def test_frigate_aims_and_shots_leave_field(self):
        self.spawn(FRIGATE).fire_in = 0
        self.advance()
        self.assertGreater(self.game.enemy_shots[0].vx, 0)
        self.game.enemy_shots[0].y = DEFENSE_LINE
        self.game.enemy_shots.append(Shot(-1, 300, 0, 0))
        self.advance()
        self.assertFalse(self.game.enemy_shots)
