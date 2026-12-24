"""The game's tables: the grounds, the knights, the waves, the dragons and the princess."""

from __future__ import annotations

import itertools
import unittest

from arcadekit.vector import Vec
from defensekit.placing import Blocked

from princesstower import layout as at
from princesstower import words
from princesstower.dragons import BY_KEY, EMBER, FROST, HOARD, KINDS, MOSS, STORM, sale_price
from princesstower.grounds import ACROSS, DOWN, GROUNDS, MOAT, VARIANTS, ground_of
from princesstower.knights import BARON, DISGUISED, FIREPROOF, LADDER, PAGE, PLATE, PRINCE
from princesstower.layout import layout_for
from princesstower.princess import Princess, roar_seconds, start_coin
from princesstower.waves import LAST, WAVES, wave


class GroundTests(unittest.TestCase):
    def test_each_road_runs_from_the_edge_to_a_door_inside_the_grounds(self) -> None:
        for ground in GROUNDS:
            with self.subTest(ground.key):
                road = ground.laid(Vec())
                self.assertEqual(road.start.x, 0.0, "it comes in from the left edge")
                for spot in road.points:
                    self.assertTrue(0 <= spot.x <= ACROSS and 0 <= spot.y <= DOWN)
                self.assertGreater(road.length, 30)

    def test_upright_the_road_is_turned_on_its_side(self) -> None:
        wide = MOAT.laid(Vec())
        upright = MOAT.laid(Vec(1, 1), upright=True)
        self.assertAlmostEqual(upright.length, wide.length)
        self.assertEqual(upright.start, Vec(wide.start.y + 1, wide.start.x + 1))

    def test_an_unknown_ground_is_the_moat(self) -> None:
        self.assertIs(ground_of("nowhere"), MOAT)
        self.assertEqual([key for key, _name in VARIANTS], [g.key for g in GROUNDS])


class KnightTests(unittest.TestCase):
    def test_the_ladder_s_numbers_are_pinned(self) -> None:
        self.assertEqual(LADDER.harm(PAGE), 1)
        self.assertEqual(LADDER.harm(PLATE), 7)
        self.assertEqual(LADDER.hits(PRINCE), 732, "300, and two dukes of 216")
        self.assertIn(FIREPROOF, LADDER.ranks[PLATE].tags)
        self.assertIn(DISGUISED, LADDER.ranks["troubadour"].tags)
        self.assertLess(LADDER.ranks[BARON].speed, LADDER.ranks[PAGE].speed)


class WaveTests(unittest.TestCase):
    def test_thirty_waves_that_grow(self) -> None:
        self.assertEqual(LAST, 30)
        strength = [sum(LADDER.hits(rank) for _at, rank in w.schedule()) for w in WAVES]
        self.assertTrue(strength[0] < strength[9] < strength[19] < strength[29], strength)
        self.assertIs(wave(0), WAVES[0])
        self.assertIs(wave(99), WAVES[-1])
        self.assertEqual(len(words.WAVE_LINES), LAST)


class DragonTests(unittest.TestCase):
    def test_the_five_kinds_and_their_prices(self) -> None:
        self.assertEqual([kind.key for kind in KINDS], [EMBER, FROST, MOSS, STORM, HOARD])
        self.assertEqual([kind.cost for kind in KINDS], [200, 300, 380, 550, 650])
        self.assertEqual([kind.level for kind in KINDS], [1, 1, 1, 3, 5])
        for kind in KINDS:
            self.assertEqual(len(kind.paths.paths), 2, kind.key)
            self.assertTrue(all(len(path) == 3 for path in kind.paths.paths), kind.key)

    def test_a_tier_changes_the_stats_and_selling_gives_back_most(self) -> None:
        ember = BY_KEY[EMBER]
        base = ember.stats((0, 0))
        quick = ember.stats((1, 0))
        self.assertLess(quick.wait, base.wait)
        self.assertEqual(ember.stats((2, 0)).shots, 2)
        keen = ember.stats((0, 1))
        self.assertTrue(keen.keen)
        self.assertGreater(keen.reach, base.reach)
        self.assertTrue(ember.stats((0, 3)).hot)
        self.assertEqual(sale_price(ember, (0, 0)), 140)
        self.assertEqual(sale_price(ember, (1, 0)), int((200 + 140) * 0.7))

    def test_frost_slows_and_hoard_pays(self) -> None:
        self.assertGreater(BY_KEY[FROST].stats((0, 0)).slow, 0)
        self.assertEqual(BY_KEY[FROST].stats((0, 0)).damage, 0)
        self.assertGreater(BY_KEY[HOARD].stats((0, 0)).gold, 0)
        self.assertTrue(BY_KEY[HOARD].stats((0, 2)).interest)


class PrincessTests(unittest.TestCase):
    def test_her_level_hatches_dragons_and_brings_coin_and_a_quicker_roar(self) -> None:
        self.assertEqual(len(Princess(1).roost), 3)
        self.assertEqual(len(Princess(3).roost), 4)
        self.assertEqual(len(Princess(5).roost), 5)
        self.assertEqual(start_coin(Princess(1)), 650)
        self.assertEqual(start_coin(Princess(3)), 700)
        self.assertEqual(start_coin(Princess(40)), 900)
        self.assertEqual(roar_seconds(Princess(6)), 45.0)
        self.assertEqual(roar_seconds(Princess(7)), 32.0)


class LayoutTests(unittest.TestCase):
    def test_the_panel_s_parts_sit_apart_and_inside_the_game(self) -> None:
        for upright in (False, True):
            layout = layout_for(upright=upright)
            screen = layout.screen
            boxes = {key: screen.put(place) for key, place in layout.places.items()}
            three = [boxes[key] for key in (at.SEND, at.SPEED, at.ROAR)]
            with self.subTest(upright=upright):
                for box in (*boxes.values(), layout.field):
                    self.assertLessEqual(box.right, screen.width)
                    self.assertLessEqual(box.bottom, screen.height)
                for box in three:
                    self.assertFalse(layout.field.holds(box.centre))
                for a, b in itertools.pairwise(three):
                    self.assertFalse(a.holds(b.centre))

    def test_upright_is_taller_than_wide(self) -> None:
        wide, upright = layout_for(), layout_for(upright=True)
        self.assertGreater(wide.screen.width, wide.screen.height)
        self.assertGreater(upright.screen.height, upright.screen.width)
        self.assertTrue(upright.upright)


class WordsTests(unittest.TestCase):
    def test_she_has_a_word_for_everything(self) -> None:
        self.assertEqual(set(words.BLOCKED), set(Blocked))
        self.assertEqual(words.wave_line(1), words.WAVE_LINES[0])
        self.assertEqual(words.wave_line(40), words.WAVE_LINES[-1])
        endings = {
            words.ending(won=True, wave=30),
            words.ending(won=False, wave=29),
            words.ending(won=False, wave=2),
            words.ending(won=False, wave=12),
        }
        self.assertEqual(len(endings), 4)


if __name__ == "__main__":
    unittest.main()
