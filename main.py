"""Точка входа игры. Участник №2: запуск и параметры argparse."""
import pygame

from game.menu import Menu


def main():
    pygame.init()
    screen = pygame.display.set_mode((960, 540))
    pygame.display.set_caption("Space Defender: Last Frontier")
    clock = pygame.time.Clock()

    menu = Menu(screen)
    font = pygame.font.SysFont("arial", 28)
    hint = font.render("Игровой экран · Esc — в меню", True, (236, 245, 255))
    state = "menu"

    while state != "quit":
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                state = "quit"
                break

            if state == "menu":
                action = menu.handle_event(event)
                if action is not None:
                    state = action
            elif state == "playing" and event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    state = "menu"

        if state == "quit":
            break

        if state == "menu":
            menu.draw(screen)
        else:
            screen.fill((8, 16, 34))
            screen.blit(hint, hint.get_rect(center=screen.get_rect().center))

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()



if __name__ == '__main__':
    main()
