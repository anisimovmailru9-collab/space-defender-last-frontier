"""Запуск Space Defender из командной строки."""

import argparse
import os

os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

import pygame

from game.interface import App
from game.settings import DIFFICULTIES


def parse_args(argv=None) -> argparse.Namespace:
    """Прочитать имя игрока и начальную сложность меню."""
    parser = argparse.ArgumentParser(description="Space Defender: Last Frontier")
    parser.add_argument("--player", default="Игрок", type=str.strip, help="Имя игрока для истории партий")
    parser.add_argument("--difficulty", choices=DIFFICULTIES,
                        default="normal", help="Начальная сложность")
    args = parser.parse_args(argv)
    if not args.player:
        parser.error("Укажите непустое имя игрока")
    return args


def main(argv=None) -> None:
    """Запустить окно и освободить ресурсы Pygame при выходе."""
    args = parse_args(argv)
    try:
        pygame.display.init()
        pygame.font.init()
        App(args.player, args.difficulty).run()
    finally:
        pygame.quit()


if __name__ == "__main__":
    main()
