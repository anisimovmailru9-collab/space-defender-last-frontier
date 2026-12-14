"""Главное меню, пауза и перезапуск. Участник №2."""
import pygame
from . import mechanics
from .settings import CYAN, DIFFICULTIES, DIFFICULTY_KEYS, DIVIDER, MUTED, ORANGE, PANEL, WHITE


class Menu:
    def __init__(self, screen, title, buttons):
        center_x = screen.get_width() // 2
        title_font = pygame.font.SysFont("arial", 48, bold=True)
        self.title = title_font.render(title, True, (236, 245, 255))
        self.title_rect = self.title.get_rect(center=(center_x, 170))

        font = pygame.font.SysFont("arial", 28)
        self.buttons = []
        button_height = 52
        step = 70
        group_height = button_height + step * (len(buttons) - 1)
        first_y = 340 - group_height // 2

        for index, (label, action) in enumerate(buttons):
            rect = pygame.Rect(0, first_y + index * step, 240, button_height)
            rect.centerx = center_x
            text = font.render(label, True, (236, 245, 255))
            self.buttons.append((rect, text, action))

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for rect, _, action in self.buttons:
                if rect.collidepoint(event.pos):
                    return action
        return None

    def draw(self, screen):
        screen.fill((8, 16, 34))
        screen.blit(self.title, self.title_rect)

        mouse_pos = pygame.mouse.get_pos()
        for rect, text, _ in self.buttons:
            color = (44, 100, 158) if rect.collidepoint(mouse_pos) else (26, 52, 88)
            pygame.draw.rect(screen, color, rect, border_radius=9)
            screen.blit(text, text.get_rect(center=rect.center))

def build_menus(screen):
    difficulty_buttons = [(label, code) for code, label in DIFFICULTIES.items()]
    difficulty_buttons.append(("Назад", "menu"))
    main_buttons = [("Играть", "difficulty"), ("Выход", "quit")]
    return {
        "menu": Menu(screen, "Space Defender: Last Frontier", main_buttons),
        "difficulty": Menu(screen, "Выбор сложности", difficulty_buttons),
    }

def handle_menu_event(app, event: pygame.event.Event) -> None:
    """Применить клавишу или действие кнопки текущего меню."""
    action = app.menus[app.state].handle_event(event)
    if action in DIFFICULTIES:
        app.difficulty_index = DIFFICULTY_KEYS.index(action)
        app.start_game()
    elif action == "quit":
        app.running = False
    elif action is not None:
        app.state = action

    if event.type != pygame.KEYDOWN:
        return
    key = event.key
    if key in (pygame.K_LEFT, pygame.K_a, pygame.K_RIGHT, pygame.K_d):
        step = -1 if key in (pygame.K_LEFT, pygame.K_a) else 1
        app.difficulty_index = (app.difficulty_index + step) % len(DIFFICULTY_KEYS)
        app.state = "difficulty"
    elif key == pygame.K_RETURN:
        app.start_game()
    elif key == pygame.K_ESCAPE:
        if app.state == "difficulty":
            app.state = "menu"
        else:
            app.running = False


def draw_menu(app) -> None:
    """Нарисовать существующее меню и выделить выбранную сложность."""
    menu = app.menus[app.state]
    menu.draw(app.screen)
    center_x = app.screen.get_width() // 2
    if app.state == "difficulty":
        rect, _, _ = menu.buttons[app.difficulty_index]
        pygame.draw.rect(app.screen, CYAN, rect, 2, border_radius=9)
        key = DIFFICULTY_KEYS[app.difficulty_index]
        app.label(f"Рекорд {app.scores[key]}", center_x, 498, 16, MUTED, "center")
    else:
        app.label("← / → — сложность     Enter — начать", center_x, 442, 16, MUTED, "center")
        if hasattr(mechanics, "Game"):
            controls = "WASD / стрелки — движение     Пробел — огонь     E — щит"
            app.label(controls, center_x, 475, 16, MUTED, "center")
    if app.save_error:
        app.label("Ошибка сохранения данных", center_x, app.screen.get_height() - 15, 14, ORANGE, "center")


def draw_dialog(app, title: str, hint: str) -> None:
    """Показать сообщение поверх игрового поля."""
    app.screen.blit(app.shade, (0, 0))
    panel = pygame.Rect(214, 233, 532, 174)
    pygame.draw.rect(app.screen, PANEL, panel, border_radius=14)
    pygame.draw.rect(app.screen, DIVIDER, panel, 1, border_radius=14)
    app.label(title, panel.centerx, 284, 38, WHITE, "center")
    app.label(hint, panel.centerx, 345, 16, MUTED, "center")
    if app.save_error:
        app.label("Ошибка сохранения данных", panel.centerx, 378, 14, ORANGE, "center")
