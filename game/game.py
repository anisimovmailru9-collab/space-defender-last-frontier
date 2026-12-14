"""Правила сложности, состав волн и состояния партии."""
from dataclasses import dataclass
from enum import Enum, auto

from .enemy import BREAKER, FRIGATE, SCOUT, EnemyType

WIDTH, HEIGHT = 960, 640
DEFENSE_LINE = 560


@dataclass(frozen=True)
class Difficulty:
    """Начальная прочность и множители скорости и интервалов."""

    key: str
    name: str
    hull: int
    defense: int
    enemy_speed: float
    spawn_interval: float


DIFFICULTIES = (
    Difficulty("easy", "Лёгкая", 4, 6, 0.85, 1.20),
    Difficulty("normal", "Обычная", 3, 5, 1.00, 1.00),
    Difficulty("hard", "Высокая", 3, 4, 1.10, 0.90),
)


@dataclass(frozen=True)
class Wave:
    """Интервал и последовательность появления противников по полосам."""

    interval: float
    formation: tuple[tuple[int, EnemyType], ...]


# Each pair is a lane number and the type of ship entering that lane.
WAVES = (
    Wave(0.75, ((2, SCOUT), (1, SCOUT), (3, SCOUT), (2, SCOUT),
                (0, SCOUT), (4, SCOUT), (1, FRIGATE), (3, SCOUT))),
    Wave(0.66, ((1, SCOUT), (3, SCOUT), (2, FRIGATE), (0, SCOUT),
                (4, BREAKER), (1, SCOUT), (3, FRIGATE), (4, SCOUT),
                (0, BREAKER), (2, SCOUT), (1, FRIGATE), (3, BREAKER))),
    Wave(0.54, ((2, FRIGATE), (1, BREAKER), (3, SCOUT), (0, BREAKER),
                (4, FRIGATE), (1, SCOUT), (3, BREAKER), (2, SCOUT),
                (0, FRIGATE), (4, BREAKER), (3, SCOUT), (1, FRIGATE),
                (2, BREAKER), (4, SCOUT), (0, BREAKER), (2, FRIGATE))),
)
LANES = (108, 294, 480, 666, 852)


class Status(Enum):
    """Текущий исход боя."""

    PLAYING = auto()
    WON = auto()
    LOST = auto()
