"""The desktop window and the phone's screen, opened unseen."""

from __future__ import annotations

import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")


class FrameTests(unittest.TestCase):
    def test_the_window_opens_and_draws(self) -> None:
        from arcadeshell.qt.app import GameWindow
        from PySide6.QtWidgets import QApplication

        from princesstower.app import APP

        QApplication.instance() or QApplication([])
        with tempfile.TemporaryDirectory() as folder:
            window = GameWindow(APP, Path(folder) / "save.json", seed=3)
            window.show()
            self.assertEqual(window.level.text(), "Princess 1 · 0/5 waves")
            self.assertFalse(window.page.view.grab().isNull())
            window.close()

    def test_main_runs_the_window(self) -> None:
        from princesstower.desktop import main as desktop

        with mock.patch.object(desktop, "run", return_value=0) as run:
            self.assertEqual(desktop.main(["--seed", "2"]), 0)
        run.assert_called_once_with(desktop.APP, ["--seed", "2"])

    def test_the_phone_stands_the_grounds_upright(self) -> None:
        import flet as ft

        from princesstower.phone import app as phone
        from princesstower.siege import Siege

        page = mock.Mock()
        page.platform_brightness = ft.Brightness.DARK
        with (
            tempfile.TemporaryDirectory() as folder,
            mock.patch.dict(os.environ, {"PRINCESSTOWER_HOME": folder}),
        ):
            opened = phone.main(page)
            opened.open()
            self.assertIsNone(opened.menu, "no title menu: straight to the grounds")
            screen = opened.screen
            assert screen is not None
            screen.frame(1 / 60)
            game = screen.play.game
            assert isinstance(game, Siege)
            self.assertTrue(game.layout.upright)


if __name__ == "__main__":
    unittest.main()
