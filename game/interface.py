"""Графический интерфейс и отображение игровых показателей. Участник №2."""
from __future__ import annotations

from pathlib import Path
from random import Random

import pygame

from . import mechanics
from . import menu, storage
from .score import update_record
from .settings import (
    BACKGROUND, CYAN, DIFFICULTIES, DIFFICULTY_KEYS, DIVIDER, FPS, MUTED,
    ORANGE, PANEL, PINK, PREVIEW_SIZE, VIOLET, WHITE,
)


class App:
    """Управляет меню, игровым циклом, паузой и отображением боя."""

    def __init__(self, player: str = "Игрок", difficulty: str = "normal",
                 data_dir: Path | None = None) -> None:
        self.player = player
        self.data_dir = data_dir if data_dir is not None else Path.home() / ".space_defender"
        pygame.display.set_caption("Space Defender: Last Frontier")
        # Ветка интерфейса запускается и до подключения механики боя.
        size = PREVIEW_SIZE
        if hasattr(mechanics, "Game"):
            size = (mechanics.WIDTH, mechanics.HEIGHT)
        self.screen = pygame.display.set_mode(size)
        self.clock = pygame.time.Clock()
        font_path = pygame.font.match_font("dejavusans,arial,liberationsans")
        self.fonts = {size: pygame.font.Font(font_path, size) for size in (14, 16, 18, 22, 38)}
        self.score_path = self.data_dir / "scores.json"
        self.scores = storage.load_records(self.score_path)
        self.save_error = False
        self.difficulty_index = DIFFICULTY_KEYS.index(difficulty)
        self.game: mechanics.Game | None = None
        self.paused = False
        self.running = True
        self.state = "menu"

        self.menus = menu.build_menus(self.screen)

        self.backdrop = pygame.Surface(size)
        self.backdrop.fill(BACKGROUND)
        rng = Random(21)
        defense_line = getattr(mechanics, "DEFENSE_LINE", size[1] - 80)
        for _ in range(170):
            x = rng.randrange(size[0])
            y = rng.randrange(61, defense_line - 14)
            shade = rng.randrange(34, 96)
            pygame.draw.circle(self.backdrop, (shade, shade + 12, shade + 29), (x, y), rng.choice((1, 1, 2)))
        pygame.draw.ellipse(self.backdrop, (11, 34, 61), (-165, 579, 1290, 620))
        pygame.draw.ellipse(self.backdrop, (36, 89, 123), (-165, 579, 1290, 620), 2)
        self.shade = pygame.Surface(size, pygame.SRCALPHA)
        self.shade.fill((0, 4, 12, 175))

    def start_game(self) -> None:
        """Создать новую игру выбранной сложности."""
        self.state = "playing"
        game_class = getattr(mechanics, "Game", None)
        if game_class is not None:
            key = DIFFICULTY_KEYS[self.difficulty_index]
            difficulty = next(item for item in mechanics.DIFFICULTIES if item.key == key)
            self.game = game_class(difficulty)
        self.save_error = False
        self.paused = False

    def run(self) -> None:
        """Обрабатывать ввод, обновлять игру и показывать кадры до выхода."""
        while self.running:
            dt = self.clock.tick(FPS) / 1000
            for event in pygame.event.get():
                self.handle_event(event)
            if not self.running:
                break
            self.update(dt)
            self.draw()
            pygame.display.flip()

    def handle_event(self, event: pygame.event.Event) -> None:
        """Обработать закрытие окна, потерю фокуса или нажатие клавиши."""
        if event.type == pygame.QUIT:
            if self.running and self.game and self.game.status is mechanics.Status.PLAYING:
                self.record_session()
            self.running = False
            return
        if not self.running:
            return
        if self.state in self.menus:
            menu.handle_menu_event(self, event)
            return
        if event.type == pygame.WINDOWFOCUSLOST and self.game and self.game.status is mechanics.Status.PLAYING:
            self.paused = True
        if event.type != pygame.KEYDOWN:
            return

        key = event.key
        if self.game is None:
            if key == pygame.K_ESCAPE:
                self.state = "menu"
        elif self.game.status is not mechanics.Status.PLAYING:
            if key == pygame.K_RETURN:
                self.start_game()
            elif key in (pygame.K_ESCAPE, pygame.K_m):
                self.game = None
                self.state = "menu"
        elif key in (pygame.K_ESCAPE, pygame.K_p):
            self.paused = not self.paused
        elif self.paused and key == pygame.K_m:
            self.record_session()
            self.game = None
            self.state = "menu"
        elif not self.paused and key == pygame.K_e:
            self.game.deploy_pulse()

    def update(self, dt: float) -> None:
        """Передать состояние клавиатуры в игру и записать исход завершённого боя."""
        game = self.game
        if game is None or self.paused or game.status is not mechanics.Status.PLAYING:
            return
        keys = pygame.key.get_pressed()
        horizontal = int(keys[pygame.K_RIGHT] or keys[pygame.K_d]) - int(keys[pygame.K_LEFT] or keys[pygame.K_a])
        vertical = int(keys[pygame.K_DOWN] or keys[pygame.K_s]) - int(keys[pygame.K_UP] or keys[pygame.K_w])
        game.update(dt, horizontal, vertical, keys[pygame.K_SPACE])
        if game.status is not mechanics.Status.PLAYING:
            self.record_session()
            try:
                update_record(self.scores, self.score_path, game.difficulty.key, game.score)
            except OSError:
                self.save_error = True

    def record_session(self) -> None:
        """Сохранить результат или сообщить об ошибке записи."""
        try:
            storage.record_session(self.data_dir, self.player, self.game)
        except OSError as error:
            self.save_error = True
            print(f"Ошибка сохранения партии: {error}")

    def label(self, value, x, y, size=18, color=WHITE, align="topleft") -> None:
        """Вывести текст с выбранным выравниванием."""
        rendered = self.fonts[size].render(value, True, color)
        rect = rendered.get_rect()
        setattr(rect, align, (x, y))
        self.screen.blit(rendered, rect)

    def draw(self) -> None:
        """Нарисовать текущее состояние приложения."""
        if self.state in self.menus:
            menu.draw_menu(self)
            return
        self.screen.blit(self.backdrop, (0, 0))
        game = self.game
        if game is None:
            key = DIFFICULTY_KEYS[self.difficulty_index]
            center_x, center_y = self.screen.get_rect().center
            message = f"Сложность: {DIFFICULTIES[key]} · Esc — в меню"
            self.label(message, center_x, center_y, 22, CYAN, "center")
            return
        self.draw_battle(game)
        if self.paused:
            menu.draw_dialog(self, "Пауза", "Esc / P — продолжить     M — меню")
        elif game.status is mechanics.Status.WON:
            menu.draw_dialog(self, "Планета защищена", f"Счёт {game.score}    ·    Enter — ещё раз    ·    Esc — меню")
        elif game.status is mechanics.Status.LOST:
            reason = "Корабль потерян" if game.hull == 0 else "Оборона разрушена"
            menu.draw_dialog(self, reason, f"Счёт {game.score}    ·    Enter — ещё раз    ·    Esc — меню")

    def draw_battle(self, game: mechanics.Game) -> None:
        """Отобразить противников, снаряды, щит и игрока."""
        pygame.draw.line(self.screen, DIVIDER, (0, mechanics.PLAYER_MIN_Y - 15), (mechanics.WIDTH, mechanics.PLAYER_MIN_Y - 15))
        pygame.draw.line(self.screen, (47, 105, 127), (0, mechanics.DEFENSE_LINE), (mechanics.WIDTH, mechanics.DEFENSE_LINE), 2)
        for x in range(20, mechanics.WIDTH, 40):
            pygame.draw.line(self.screen, (39, 73, 100), (x, mechanics.DEFENSE_LINE), (x, mechanics.DEFENSE_LINE + 5))

        if game.pulse is not None:
            left = max(0, round(game.pulse.x - mechanics.PULSE_RADIUS))
            right = min(mechanics.WIDTH - 1, round(game.pulse.x + mechanics.PULSE_RADIUS))
            area = pygame.Rect(left, mechanics.DEFENSE_LINE - 7, right - left, 14)
            pygame.draw.rect(self.screen, (27, 105, 137), area, border_radius=5)
            pygame.draw.rect(self.screen, CYAN, area, 2, border_radius=5)

        for shot in game.player_shots:
            x, y = round(shot.x), round(shot.y)
            pygame.draw.line(self.screen, CYAN, (x, y - 9), (x, y + 9), 3)
        for shot in game.enemy_shots:
            pygame.draw.circle(self.screen, ORANGE, (round(shot.x), round(shot.y)), 4)
        for enemy in game.enemies:
            x, y = round(enemy.x), round(enemy.y)
            if enemy.kind is mechanics.SCOUT:
                points = [(x - 15, y - 6), (x - 7, y + 8), (x, y + 3), (x + 7, y + 8), (x + 15, y - 6), (x, y - 3)]
                color = VIOLET
            elif enemy.kind is mechanics.FRIGATE:
                points = [(x - 20, y - 9), (x - 11, y + 12), (x + 11, y + 12), (x + 20, y - 9), (x + 9, y - 13), (x - 9, y - 13)]
                color = ORANGE
            else:
                points = [(x - 13, y - 11), (x, y + 16), (x + 13, y - 11), (x, y - 5)]
                color = PINK
            pygame.draw.polygon(self.screen, PANEL, points)
            pygame.draw.polygon(self.screen, color, points, 2)
            if enemy.kind is mechanics.FRIGATE:
                for index in range(enemy.health):
                    pygame.draw.circle(self.screen, color, (x - 4 + 8 * index, y + 2), 2)

        if game.invulnerability == 0 or int(game.invulnerability * 13) % 2 == 0:
            self.draw_ship(round(game.player_x), round(game.player_y))

        self.draw_hud(game)
        if game.intermission > 0:
            self.label(f"Волна {game.wave_index + 1} через {int(game.intermission) + 1}",
                       mechanics.WIDTH // 2, 255, 22, CYAN, "center")

    def draw_ship(self, x: int, y: int) -> None:
        """Нарисовать корабль в заданной точке."""
        points = [(x, y - 16), (x + 17, y + 13), (x + 7, y + 8),
                  (x, y + 12), (x - 7, y + 8), (x - 17, y + 13)]
        pygame.draw.polygon(self.screen, (22, 72, 94), points)
        pygame.draw.polygon(self.screen, CYAN, points, 2)
        pygame.draw.line(self.screen, WHITE, (x, y - 7), (x, y + 1), 2)

    def draw_hud(self, game: mechanics.Game) -> None:
        """Показать запас прочности, защиту, счёт, волну и заряд щита."""
        pygame.draw.rect(self.screen, PANEL, (0, 0, mechanics.WIDTH, 60))
        pygame.draw.line(self.screen, DIVIDER, (0, 59), (mechanics.WIDTH, 59))
        self.label(f"Корпус {game.hull}/{game.difficulty.hull}", 24, 19, 16)
        self.label(f"Оборона {game.defense}/{game.difficulty.defense}", 152, 19, 16)
        self.label(f"Волна {game.wave_index + 1}/{len(mechanics.WAVES)}", 342, 19, 16, MUTED)
        self.label(f"Счёт {game.score}", 477, 19, 16, MUTED)
        self.label(f"Рекорд {max(self.scores[game.difficulty.key], game.score)}",
                   mechanics.WIDTH - 24, 19, 16, MUTED, "topright")

        pygame.draw.rect(self.screen, PANEL, (0, 593, mechanics.WIDTH, mechanics.HEIGHT - 593))
        self.label(f"Щит [E]  {game.energy}/{mechanics.MAX_ENERGY}", 24, 606, 16, CYAN if game.pulse_ready else MUTED)
        meter = pygame.Rect(174, 612, 138, 8)
        pygame.draw.rect(self.screen, DIVIDER, meter, border_radius=3)
        if game.energy > 0:
            charge = meter.copy()
            charge.width = round(meter.width * game.energy / mechanics.MAX_ENERGY)
            pygame.draw.rect(self.screen, CYAN, charge, border_radius=3)
        marker = meter.left + round(meter.width * mechanics.PULSE_COST / mechanics.MAX_ENERGY)
        pygame.draw.line(self.screen, WHITE, (marker, 610), (marker, 622))
        self.label("Esc — пауза", mechanics.WIDTH - 24, 606, 16, MUTED, "topright")
