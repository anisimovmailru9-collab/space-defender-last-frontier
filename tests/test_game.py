import unittest

from game.mechanics import BREAKER, DEFENSE_LINE, DIFFICULTIES, Game, Enemy, MAX_ENERGY, Shot, Status, WAVES, WIDTH


class GameTests(unittest.TestCase):
    def setUp(self):
        self.game = Game(DIFFICULTIES[1])

    def advance(self, frames=1, dx=0, dy=0, firing=False):
        for _ in range(frames):
            self.game.update(1 / 120, dx, dy, firing)

    def spawn(self, kind, x=100, y=200):
        enemy = Enemy(kind, x, x, y, kind.health)
        self.game.enemies.append(enemy)
        return enemy

    def test_difficulties(self):
        self.assertEqual([(d.key, d.hull, d.defense) for d in DIFFICULTIES],
                         [("easy", 4, 6), ("normal", 3, 5), ("hard", 3, 4)])

    def test_wave_transition(self):
        self.game.next_enemy = len(WAVES[0].formation)
        self.game.enemy_shots.append(Shot(100, 200, 0, 1))
        self.advance()
        self.assertEqual(self.game.wave_index, 1)
        self.assertFalse(self.game.enemy_shots)
        self.assertGreater(self.game.intermission, 0)
        self.advance(315)
        self.assertEqual(self.game.next_enemy, 1)

    def test_victory_and_freeze(self):
        self.game.wave_index = len(WAVES) - 1
        self.game.next_enemy = len(WAVES[-1].formation)
        self.advance()
        self.assertEqual(self.game.status, Status.WON)
        self.game.energy = MAX_ENERGY
        self.assertFalse(self.game.deploy_pulse())
        self.advance(1, 1, 0, True)
        self.assertEqual(self.game.player_x, WIDTH / 2)
        self.assertFalse(self.game.player_shots)

    def test_final_breach_overrides_victory(self):
        self.game.wave_index = len(WAVES) - 1
        self.game.next_enemy = len(WAVES[-1].formation)
        self.game.defense = 1
        self.spawn(BREAKER, y=DEFENSE_LINE)
        self.advance()
        self.assertEqual(self.game.defense, 0)
        self.assertEqual(self.game.status, Status.LOST)

    def test_defeat_without_input(self):
        self.advance(120 * 30)
        self.assertEqual(self.game.status, Status.LOST)
        self.assertEqual(self.game.defense, 0)
