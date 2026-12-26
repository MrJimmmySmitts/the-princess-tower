"""What's kept between games: the princess's level, the records; a hostile save refused."""

from __future__ import annotations

import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from alloengine.keeper import Keeper

from princesstower.app import APP
from princesstower.palette import DARK
from princesstower.siege import Siege
from princesstower.spec import SPEC

OLD = {
    "version": 1,
    "xp": 37,
    "ground": "garden",
    "records": {
        "garden": {
            "ranking": "highest",
            "entries": [
                {"score": 1200, "seconds": 300.0, "won": False,
                 "at": "2026-12-20T10:00:00+00:00"}
            ],
        }
    },
    "played": {"garden": 2, "moat": 1},
    "won": {"moat": 1},
    "waves": 37,
}  # fmt: skip
"""A save as version 0.1.1 wrote it."""


class KeeperTests(unittest.TestCase):
    def setUp(self) -> None:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "save.json"
        self.said: list[str] = []

    def keeper(self) -> Keeper:
        return APP.make_host(self.path, DARK, self.said.append, lambda: None)

    def lost_at(self, wave: int, score: int) -> Siege:
        game = Siege(1)
        game.send()
        game.wave, game.score = wave, score
        game.end()
        return game

    def test_a_game_is_noted_and_its_waves_are_experience(self) -> None:
        said = self.keeper().finished(SPEC, self.lost_at(8, 900), "moat")
        self.assertEqual(said, "Held 7 of 30 waves: 900 points, your best yet."
                               " The princess reached level 2.")  # fmt: skip
        keeper = self.keeper()
        self.assertEqual(keeper.level_text(), "Princess 2 · 2/10 waves", "written at once")
        said = keeper.finished(SPEC, self.lost_at(1, 10), "moat")
        self.assertEqual(said, "Held 0 of 30 waves: 10 points. Your best is 900.")
        self.assertEqual(len(keeper.records(SPEC, "moat").entries), 2)
        self.assertEqual(keeper.lines()[0], "The Moat: best 900, won 0 of 2")
        self.assertEqual(keeper.lines()[-1], "Waves held: 7")

    def test_a_win_is_counted(self) -> None:
        game = self.lost_at(30, 5000)
        game.won, game.spawner = True, None
        keeper = self.keeper()
        keeper.finished(SPEC, game, "garden")
        self.assertIn("The Rose Garden: best 5,000, won 1 of 1", keeper.lines())
        self.assertEqual(keeper.lines()[-1], "Waves held: 30")

    def test_a_ground_that_isn_t_one_is_not_noted(self) -> None:
        self.assertEqual(self.keeper().finished(SPEC, self.lost_at(3, 1), "atlantis"), "")
        self.assertFalse(self.path.exists())

    def test_a_save_from_before_still_opens_and_is_kept_as_it_was(self) -> None:
        self.path.write_text(json.dumps(OLD), "utf-8")
        keeper = self.keeper()
        self.assertEqual(self.said, [])
        self.assertEqual(keeper.level_text(), "Princess 4 · 7/20 waves")
        self.assertEqual(keeper.player(SPEC).level, 4)
        self.assertEqual(keeper.variant(SPEC), "garden")
        self.assertEqual(list(keeper.lines()), [
            "The Moat: best 0, won 1 of 1", "The Rose Garden: best 1,200, won 0 of 2",
            "The Switchback: best 0, won 0 of 0", "Waves held: 37",
        ])  # fmt: skip
        self.assertEqual(keeper.save.to_dict(), OLD)

    def test_hard_has_records_of_its_own_and_the_old_ones_stay(self) -> None:
        self.path.write_text(json.dumps(OLD), "utf-8")
        said = self.keeper().finished(SPEC, self.lost_at(6, 400), "garden.hard")
        self.assertEqual(said, "Held 5 of 30 waves: 400 points, your best yet.")
        keeper = self.keeper()
        self.assertEqual(list(keeper.lines())[1:4], [
            "The Rose Garden: best 1,200, won 0 of 2",
            "The Rose Garden, Hard: best 400, won 0 of 1",
            "The Switchback: best 0, won 0 of 0",
        ])  # fmt: skip
        self.assertEqual(
            keeper.level_text(), "Princess 4 · 12/20 waves", "waves held all the same"
        )
        keeper.remember_variant(SPEC, "garden.hard")
        self.assertEqual(self.keeper().variant(SPEC), "garden.hard")

    def test_the_ground_picked_is_remembered(self) -> None:
        self.keeper().remember_variant(SPEC, "switchback")
        self.keeper().remember_variant(SPEC, "atlantis")
        self.assertEqual(self.keeper().variant(SPEC), "switchback")

    def test_her_last_level(self) -> None:
        self.path.write_text(json.dumps({"version": 1, "xp": 10**6}), "utf-8")
        self.assertEqual(self.keeper().level_text(), "Princess 12 · quite grown up")

    def test_a_hostile_save_is_put_aside_and_the_princess_starts_afresh(self) -> None:
        hostile: tuple[object, ...] = (
            [], "save", {"version": 2}, {"version": 1, "xp": -1}, {"version": 1, "xp": 10**13},
            {"version": 1, "xp": True}, {"version": 1, "ground": "'; DROP TABLE saves; --"},
            {"version": 1, "played": {"the moon": 3}}, {"version": 1, "won": {"moat": "lots"}},
            {"version": 1, "waves": 1.5}, {"version": 1, "records": {"atlantis": []}},
            {"version": 1, "records": "fast"}, {"version": 1, "pad": "x" * 2_000_000},
        )  # fmt: skip
        for bad in hostile:
            with self.subTest(bad=str(bad)[:50]):
                self.said.clear()
                self.path.write_text(json.dumps(bad), "utf-8")
                self.assertEqual(self.keeper().level_text(), "Princess 1 · 0/5 waves")
                self.assertTrue(self.said, "it says so")
                self.assertIn("damaged", self.said[0])
                self.assertTrue(self.said[0].endswith("so the princess starts afresh."))
                self.assertTrue(self.path.with_name("save.json.damaged").exists())

    def test_where_it_is_kept(self) -> None:
        with mock.patch.dict(os.environ, {"PRINCESSTOWER_HOME": "elsewhere"}):
            self.assertEqual(APP.save_path(), Path("elsewhere") / "save.json")


if __name__ == "__main__":
    unittest.main()
