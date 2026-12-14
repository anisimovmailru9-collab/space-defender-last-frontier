import pygame

from game.menu import Menu
from game.settings import DIFFICULTIES


def main():
    pygame.init()
    screen = pygame.display.set_mode((960, 540))
    pygame.display.set_caption("Space Defender: Last Frontier")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("arial", 28)

    difficulty_buttons = [(label, code) for code, label in DIFFICULTIES.items()]
    difficulty_buttons.append(("Назад", "menu"))

    menus = {
        "menu": Menu(
            screen,
            "Space Defender: Last Frontier",
            [("Играть", "difficulty"), ("Выход", "quit")],
        ),
        "difficulty": Menu(screen, "Выбор сложности", difficulty_buttons),
    }
    state = "menu"

    while state != "quit":
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                state = "quit"
                break

            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                if state in ("difficulty", "playing"):
                    state = "menu"
                continue

            menu = menus.get(state)
            if menu is None:
                continue

            action = menu.handle_event(event)
            if action in DIFFICULTIES:
                difficulty = action
                label = DIFFICULTIES[difficulty]
                playing_text = font.render(
                    f"Сложность: {label} · Esc — в меню", True, (236, 245, 255)
                )
                state = "playing"
            elif action is not None:
                state = action

        if state == "quit":
            break

        if state in menus:
            menus[state].draw(screen)
        else:
            screen.fill((8, 16, 34))
            text_rect = playing_text.get_rect(center=screen.get_rect().center)
            screen.blit(playing_text, text_rect)

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()


if __name__ == "__main__":
    main()