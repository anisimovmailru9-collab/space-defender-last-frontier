"""Перемещение игрока и защита линии."""
from dataclasses import dataclass
from math import hypot

from .game import WIDTH

PLAYER_MIN_Y, PLAYER_MAX_Y = 420, 529
MAX_ENERGY = 100
PULSE_COST, PULSE_RADIUS, PULSE_DURATION = 60, 110, 2.4
PLAYER_HALF_WIDTH, PLAYER_HALF_HEIGHT = 18, 15


@dataclass
class Pulse:
    """Неподвижный щит, установленный на линии обороны."""

    x: float
    remaining: float = PULSE_DURATION

    def covers(self, x: float) -> bool:
        """Проверить попадание координаты x в зону щита, включая границы."""
        return abs(x - self.x) <= PULSE_RADIUS


def move_player(x, y, horizontal, vertical, dt):
    """Вернуть новую позицию с ограничением скорости по диагонали и границ поля."""
    if not (horizontal or vertical):
        return x, y
    distance = 320 * dt / hypot(horizontal, vertical)
    x = min(WIDTH - 25, max(25, x + horizontal * distance))
    y = min(PLAYER_MAX_Y, max(PLAYER_MIN_Y, y + vertical * distance))
    return x, y
