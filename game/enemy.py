"""Типы и состояние кораблей противника."""
from dataclasses import dataclass
from math import sin


@dataclass(frozen=True)
class EnemyType:
    """Параметры движения, прочности и награды за уничтожение врага."""

    name: str
    health: int
    speed: float
    half_width: int
    half_height: int
    score: int
    energy: int
    breach_damage: int = 1
    weave: float = 0.0
    fire_interval: float = 0.0


SCOUT = EnemyType("scout", 1, 84, 15, 11, 100, 15, weave=44)
FRIGATE = EnemyType("frigate", 2, 65, 20, 14, 180, 25, fire_interval=2.2)
BREAKER = EnemyType("breaker", 1, 119, 14, 16, 140, 20, breach_damage=2)


@dataclass
class Enemy:
    """Корабль противника, его положение, прочность и таймеры."""

    kind: EnemyType
    lane_x: float
    x: float
    y: float
    health: int
    fire_in: float = 1.0
    age: float = 0.0

    def move(self, dt: float, speed_factor: float) -> None:
        """Сместить корабль с учётом его траектории и сложности."""
        self.age += dt
        self.x = self.lane_x + self.kind.weave * sin(2.1 * self.age)
        self.y += self.kind.speed * speed_factor * dt
