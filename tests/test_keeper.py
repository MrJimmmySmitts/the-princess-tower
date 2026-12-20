"""The save (hostile ones refused) and the keeper: games noted, records and the level."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from recordkit.book import RecordBook
from recordkit.entry import Entry
from savekit.check import DamagedError

from princesstower.keeper import Keeper, held, level_text, record_lines
from princesstower.palette import DARK
from princesstower.save import MOST_BYTES, RANKING, Save, best, load, save_dir, store
from princesstower.siege import Siege
from princesstower.spec import SPEC


class SaveTests(unittest.TestCase):
    def test_it_round_trips(self) -> None:
        records = RecordBook()
        records.note("garden", Entry(1200, 300.0, won=False), RANKING)
        save = Save(xp=12, ground="garden", records=records, played={"garden": 2},
                    won={"moat": 1}, waves=40)  # fmt: skip
        self.assertEqual(Save.from_dict(save.to_dict()), save)
        self.assertEqual(best(save, "garden"), 1200)
        self.assertEqual(best(save, "moat"), 0)

    def test_hostile_saves_are_refused(self) -> None:
        hostile: tuple[object, ...] = (
            [],
            "save",
            {"version": 2},
            {"version": 1, "xp": -1},
            {"version": 1, "xp": 10**13},
            {"version": 1, "xp": True},
            {"version": 1, "ground": "'; DROP TABLE saves; --"},
            {"version": 1, "played": {"the moon": 3}},
            {"version": 1, "won": {"moat": "lots"}},
            {"version": 1, "played": {f"g{n}": 1 for n in range(100)}},
            {"version": 1, "waves": 1.5},
            {"version": 1, "records": {"atlantis": []}},
            {"version": 1, "records": "fast"},
        )
        for data in hostile:
            with self.subTest(data=str(data)[:40]), self.assertRaises(DamagedError):
                Save.from_dict(data)

    def test_a_damaged_file_is_put_aside_and_she_starts_afresh(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "save.json"
            path.write_text("{not json", encoding="utf-8")
            save, why = load(path)
            self.assertEqual(save, Save())
            self.assertIn("damaged", why)
            self.assertTrue((Path(folder) / "save.json.damaged").exists())
            path.write_text(json.dumps({"version": 1, "pad": "x" * MOST_BYTES}), "utf-8")
            self.assertIn("damaged", load(path)[1], "too big")
            store(path, Save(xp=3))
            self.assertEqual(load(path), (Save(xp=3), ""))

    def test_where_it_is_kept(self) -> None:
        self.assertEqual(save_dir({"PRINCESSTOWER_HOME": "/tmp/x"}, "linux"), Path("/tmp/x"))
        self.assertEqual(save_dir({"APPDATA": "C:/A"}, "win32").name, "ThePrincessTower")


class KeeperTests(unittest.TestCase):
    def setUp(self) -> None:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "save.json"
        self.said: list[str] = []
        self.changes: list[bool] = []
        self.keeper = Keeper(self.path, DARK, self.said.append, lambda: self.changes.append(True))

    def lost_at(self, wave: int, score: int) -> Siege:
        game = Siege(1)
        game.start()
        game.wave = wave
        game.score = score
        game.end()
        return game

    def test_a_game_is_noted_and_its_waves_are_experience(self) -> None:
        said = self.keeper.finished(SPEC, self.lost_at(8, 900), "moat")
        self.assertEqual(said, "Held 7 of 30 waves: 900 points, your best yet."
                               " The princess reached level 2.")  # fmt: skip
        self.assertEqual(self.keeper.save.xp, 7)
        self.assertEqual(self.keeper.save.played, {"moat": 1})
        self.assertEqual(self.changes, [True])
        self.assertEqual(load(self.path)[0].xp, 7, "written at once")
        said = self.keeper.finished(SPEC, self.lost_at(1, 10), "moat")
        self.assertEqual(said, "Held 0 of 30 waves: 10 points. Your best is 900.")
        self.assertEqual(len(self.keeper.records(SPEC, "moat").entries), 2)

    def test_a_win_is_counted(self) -> None:
        game = self.lost_at(30, 5000)
        game.won = True
        self.assertEqual(held(game), 30)
        self.keeper.finished(SPEC, game, "garden")
        self.assertEqual(self.keeper.save.won, {"garden": 1})
        self.assertIn("The Rose Garden: best 5,000, won 1 of 1", record_lines(self.keeper))

    def test_other_games_and_grounds_are_not_noted(self) -> None:
        self.assertEqual(self.keeper.finished(SPEC, self.lost_at(3, 1), "atlantis"), "")
        self.assertEqual(self.keeper.save, Save())

    def test_the_ground_picked_is_remembered(self) -> None:
        self.keeper.remember_variant(SPEC, "switchback")
        self.keeper.remember_variant(SPEC, "atlantis")
        self.assertEqual(Keeper(self.path, DARK, print).variant(SPEC), "switchback")

    def test_her_level_and_what_it_brings(self) -> None:
        self.assertEqual(level_text(self.keeper), "Princess 1 · 0/5 waves")
        self.assertEqual(self.keeper.player(SPEC).level, 1)
        self.keeper.save.xp = 10**6
        self.assertEqual(level_text(self.keeper), "Princess 12 · quite grown up")
        self.assertIsNone(self.keeper.prize_earned(SPEC))
        self.keeper.say("Hm.")
        self.assertEqual(self.said, ["Hm."])
        self.assertEqual(record_lines(self.keeper)[-1], "Waves held: 0")

    def test_a_damaged_save_is_told(self) -> None:
        self.path.write_text("[]", encoding="utf-8")
        Keeper(self.path, DARK, self.said.append)
        self.assertIn("damaged", self.said[0])


if __name__ == "__main__":
    unittest.main()
