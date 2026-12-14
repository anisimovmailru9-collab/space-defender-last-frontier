"""Главное меню, пауза и перезапуск. Участник №2."""
import pygame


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