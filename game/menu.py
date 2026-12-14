"""Главное меню, пауза и перезапуск. Участник №2."""
import pygame


class Menu:
    def __init__(self, screen):
        center_x = screen.get_width() // 2
        title_font = pygame.font.SysFont("arial", 48, bold=True)
        self.title = title_font.render(
            "Space Defender: Last Frontier", True, (236, 245, 255)
        )
        self.title_rect = self.title.get_rect(center=(center_x, 170))

        button_font = pygame.font.SysFont("arial", 28)
        self.buttons = []

        for label, action, y in [("Играть", "playing", 280), ("Выход", "quit", 350)]:
            rect = pygame.Rect(0, y, 240, 52)
            rect.centerx = center_x
            text = button_font.render(label, True, (236, 245, 255))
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