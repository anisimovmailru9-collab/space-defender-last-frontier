"""Обновление боя, столкновения и начисление очков."""
from .bullet import SHOT_INTERVAL, Shot
from .enemy import BREAKER, FRIGATE, SCOUT, Enemy, EnemyType
from .game import DEFENSE_LINE, DIFFICULTIES, HEIGHT, LANES, WAVES, WIDTH, Difficulty, Status, Wave
from .player import (
    MAX_ENERGY, PLAYER_HALF_HEIGHT, PLAYER_HALF_WIDTH, PLAYER_MAX_Y, PLAYER_MIN_Y,
    PULSE_COST, PULSE_DURATION, PULSE_RADIUS, Pulse, move_player,
)


def overlaps(x, y, half_width, half_height, other_x, other_y, other_half_width, other_half_height):
    """Проверить пересечение прямоугольников по центрам и полуразмерам."""
    return (
        abs(x - other_x) <= half_width + other_half_width
        and abs(y - other_y) <= half_height + other_half_height
    )


class Game:
    """Хранит состояние боя и обновляет его по командам игрока."""

    def __init__(self, difficulty: Difficulty):
        self.difficulty = difficulty
        self.status = Status.PLAYING
        self.hull = difficulty.hull
        self.defense = difficulty.defense
        self.player_x = WIDTH / 2
        self.player_y = PLAYER_MAX_Y
        self.energy = 0
        self.score = 0
        self.wave_index = 0
        self.next_enemy = 0
        self.spawn_in = 1.4
        self.intermission = 0.0
        self.shot_cooldown = 0.0
        self.invulnerability = 0.0
        self.pulse: Pulse | None = None
        self.enemies: list[Enemy] = []
        self.player_shots: list[Shot] = []
        self.enemy_shots: list[Shot] = []

    @property
    def pulse_ready(self) -> bool:
        """Достаточно ли энергии для нового щита при отсутствии активного."""
        return self.energy >= PULSE_COST and self.pulse is None

    def deploy_pulse(self) -> bool:
        """При достаточном заряде установить щит и вернуть True."""
        if self.status is not Status.PLAYING or not self.pulse_ready:
            return False
        self.energy -= PULSE_COST
        self.pulse = Pulse(self.player_x)
        return True

    def update(self, dt: float, horizontal: int, vertical: int, firing: bool) -> None:
        """Обновить бой за dt секунд. Направления принимают значения −1, 0, 1."""
        if self.status is not Status.PLAYING:
            return

        # A long window or operating-system delay cannot tunnel through hitboxes.
        remaining = min(max(dt, 0.0), 0.1)
        while remaining > 1e-8 and self.status is Status.PLAYING:
            step = min(remaining, 1 / 120)
            self._step(step, horizontal, vertical, firing)
            remaining -= step

    def _step(self, dt: float, horizontal: int, vertical: int, firing: bool) -> None:
        self.player_x, self.player_y = move_player(
            self.player_x, self.player_y, horizontal, vertical, dt
        )

        self.invulnerability = max(0.0, self.invulnerability - dt)
        self.shot_cooldown = max(0.0, self.shot_cooldown - dt)
        if self.pulse is not None:
            self.pulse.remaining -= dt
            if self.pulse.remaining <= 0:
                self.pulse = None

        if firing and self.shot_cooldown <= 1e-8:
            self.player_shots.append(Shot(self.player_x, self.player_y - 19, 0, -640))
            self.shot_cooldown = SHOT_INTERVAL

        wave = WAVES[self.wave_index]
        if self.intermission > 0:
            self.intermission = max(0.0, self.intermission - dt)
        elif self.next_enemy < len(wave.formation):
            self.spawn_in -= dt
            if self.spawn_in <= 0:
                lane, kind = wave.formation[self.next_enemy]
                x = LANES[lane]
                self.enemies.append(Enemy(kind, x, x, 60 - kind.half_height, kind.health))
                self.next_enemy += 1
                self.spawn_in += wave.interval * self.difficulty.spawn_interval

        for enemy in self.enemies:
            enemy.move(dt, self.difficulty.enemy_speed)
            if enemy.kind.fire_interval and enemy.y >= 88:
                enemy.fire_in -= dt
                if enemy.fire_in <= 0:
                    aim = max(-0.75, min(0.75, (self.player_x - enemy.x) / 300))
                    self.enemy_shots.append(Shot(enemy.x, enemy.y + 16, 180 * aim, 220))
                    enemy.fire_in += enemy.kind.fire_interval * self.difficulty.spawn_interval

        self._resolve_player_shots(dt)
        self._resolve_enemies()
        self._resolve_enemy_shots(dt)

        if self.hull <= 0 or self.defense <= 0:
            self.status = Status.LOST
        elif self.next_enemy == len(wave.formation) and not self.enemies:
            self.enemy_shots.clear()
            if self.wave_index == len(WAVES) - 1:
                self.status = Status.WON
            else:
                self.wave_index += 1
                self.next_enemy = 0
                self.spawn_in = 0.0
                self.intermission = 2.6

    def _resolve_player_shots(self, dt: float) -> None:
        remaining_shots = []
        for shot in self.player_shots:
            shot.move(dt)
            if shot.y < 60:
                continue
            # A shot is absorbed by the first target along its upward path.
            target = max((enemy for enemy in self.enemies if overlaps(
                shot.x, shot.y, 3, 9, enemy.x, enemy.y,
                enemy.kind.half_width, enemy.kind.half_height,
            )), key=lambda enemy: enemy.y, default=None)
            if target is None:
                remaining_shots.append(shot)
                continue
            target.health -= 1
            if target.health == 0:
                self.enemies.remove(target)
                self.score += target.kind.score
                self.energy = min(MAX_ENERGY, self.energy + target.kind.energy)
        self.player_shots = remaining_shots

    def _resolve_enemies(self) -> None:
        remaining_enemies = []
        for enemy in self.enemies:
            if enemy.y >= DEFENSE_LINE:
                if self.pulse is None or not self.pulse.covers(enemy.x):
                    self.defense = max(0, self.defense - enemy.kind.breach_damage)
            elif self.invulnerability == 0 and overlaps(
                self.player_x, self.player_y, PLAYER_HALF_WIDTH, PLAYER_HALF_HEIGHT,
                enemy.x, enemy.y, enemy.kind.half_width, enemy.kind.half_height,
            ):
                self._damage_player()
            else:
                remaining_enemies.append(enemy)
        self.enemies = remaining_enemies

    def _resolve_enemy_shots(self, dt: float) -> None:
        remaining_shots = []
        for shot in self.enemy_shots:
            shot.move(dt)
            if shot.y >= DEFENSE_LINE or not (0 <= shot.x <= WIDTH):
                continue
            if overlaps(shot.x, shot.y, 4, 5, self.player_x, self.player_y,
                        PLAYER_HALF_WIDTH, PLAYER_HALF_HEIGHT):
                if self.invulnerability == 0:
                    self._damage_player()
            else:
                remaining_shots.append(shot)
        self.enemy_shots = remaining_shots

    def _damage_player(self) -> None:
        self.hull = max(0, self.hull - 1)
        self.invulnerability = 1.15
