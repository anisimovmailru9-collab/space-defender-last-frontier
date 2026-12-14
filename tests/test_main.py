"""Будущие автоматизированные тесты модуля main. Участник №2."""

import io
import os
import runpy
import sys
import unittest
from contextlib import redirect_stderr
from pathlib import Path
from unittest.mock import patch

os.environ["SDL_VIDEODRIVER"] = "dummy"

import main


class LaunchTests(unittest.TestCase):
    def test_main_script(self):
        with patch.object(sys, "argv", ["main.py", "--player", "Алекс"]), \
             patch("game.interface.App.run", autospec=True) as run, \
             patch("game.storage.read_scores", return_value={}):
            runpy.run_path(str(Path(main.__file__)), run_name="__main__")
            self.assertEqual(run.call_args.args[0].player, "Алекс")
        self.assertFalse(main.pygame.display.get_init())

    def test_defaults(self):
        args = main.parse_args([])
        self.assertEqual((args.player, args.difficulty), ("Игрок", "normal"))

    def test_invalid_values(self):
        for args in (["--player", "  "], ["--difficulty", "impossible"]):
            with self.subTest(args=args), redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                main.parse_args(args)

    def test_launch_and_cleanup(self):
        with patch("main.App") as app:
            main.main(["--player", " Алекс ", "--difficulty", "easy"])
            app.assert_called_once_with("Алекс", "easy")
            app.return_value.run.assert_called_once()
        self.assertFalse(main.pygame.display.get_init())
