"""Движение снарядов игрока и противников."""
from dataclasses import dataclass

SHOT_INTERVAL = 0.22


@dataclass
class Shot:
    """Координаты и скорость снаряда в пикселях и пикселях в секунду."""

    x: float
    y: float
    vx: float
    vy: float

    def move(self, dt: float) -> None:
        """Обновить координаты за dt секунд."""
        self.x += self.vx * dt
        self.y += self.vy * dt
