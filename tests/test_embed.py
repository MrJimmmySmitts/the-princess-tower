"""Tests for what another app takes (Number Go Up): the game, never the standalone app."""

from __future__ import annotations

import subprocess
import sys
import unittest

STANDALONE = ("princesstower.keeper", "princesstower.save", "princesstower.app",
              "princesstower.desktop", "princesstower.phone", "princesstower.__main__",
              "PySide6", "flet")  # fmt: skip


class EmbedTests(unittest.TestCase):
    def test_the_embedded_game_brings_in_no_toolkit_and_none_of_the_standalone_app(
        self,
    ) -> None:
        script = "import sys; import princesstower.embed; print(' '.join(sorted(sys.modules)))"
        run = subprocess.run(
            [sys.executable, "-c", script], capture_output=True, text=True, check=True
        )
        loaded = set(run.stdout.split())
        pulled = sorted(name for name in loaded if name.startswith(STANDALONE))
        self.assertEqual(pulled, [])
        self.assertIn("princesstower.siege", loaded)

    def test_it_names_what_it_holds(self) -> None:
        from princesstower import embed

        for name in embed.__all__:
            self.assertTrue(hasattr(embed, name), name)
        self.assertEqual(embed.SPEC.name, "The Princess' Tower")
        self.assertEqual(embed.PHONE.key, embed.SPEC.key)
        game = embed.make(1, "garden", embed.Princess(4))
        self.assertIsInstance(game, embed.Siege)
        self.assertEqual(game.princess.level, 4)
        self.assertTrue(embed.make_upright(1, "moat").layout.upright)
        self.assertEqual(embed.VARIANTS[0][0], "moat")


if __name__ == "__main__":
    unittest.main()
