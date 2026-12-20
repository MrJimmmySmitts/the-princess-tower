"""The fight: each kind of dragon at work, fire against plate, disguises, glint and calm."""

from __future__ import annotations

import random
import unittest

from arcadekit.vector import Vec

from princesstower.battle import Battle
from princesstower.dragon import Dragon, road_within
from princesstower.dragons import BY_KEY, EMBER, FROST, HOARD, MOSS, STORM
from princesstower.grounds import MOAT
from princesstower.knights import KNIGHT, PAGE, PLATE, TROUBADOUR
from princesstower.layout import layout_for
from princesstower.missiles import Look

NEAR = Vec(5.5, 4.5)  # two from the Moat's first stretch of road, five along it


def battle() -> Battle:
    layout = layout_for()
    return Battle(MOAT.laid(layout.origin), layout.area, random.Random(1))


def placed(fight: Battle, key: str, levels: tuple[int, int] = (0, 0), at: Vec = NEAR) -> Dragon:
    dragon = Dragon(BY_KEY[key], at, len(fight.dragons) + 1, levels=levels)
    fight.add(dragon)
    return dragon


def fight_for(fight: Battle, steps: int) -> None:
    for _ in range(steps):
        fight.step(fighting=True)


class BattleTests(unittest.TestCase):
    def test_ember_spits_at_a_knight_and_beats_it(self) -> None:
        fight = battle()
        ember = placed(fight, EMBER)
        fight.horde.add(PAGE, 5.0)
        fight.step(fighting=True)
        self.assertEqual(len(fight.fireballs), 1)
        fight_for(fight, 40)
        self.assertTrue(fight.horde.clear)
        self.assertEqual(ember.beaten, 1)
        self.assertEqual(fight.takings(), (1, 1))
        self.assertEqual(fight.takings(), (0, 0), "handed over once")

    def test_dragons_rest_between_waves(self) -> None:
        fight = battle()
        placed(fight, EMBER)
        fight.horde.add(PAGE, 5.0)
        fight.step(fighting=False)
        self.assertFalse(fight.fireballs)

    def test_twin_flame_spits_two(self) -> None:
        fight = battle()
        placed(fight, EMBER, (2, 0))
        fight.horde.add(KNIGHT, 5.0)
        fight.step(fighting=True)
        self.assertEqual(len(fight.fireballs), 2)

    def test_fire_does_nothing_to_plate_but_white_heat_s(self) -> None:
        fight = battle()
        plate = fight.horde.add(PLATE, 5.0)
        self.assertEqual(fight.strike(plate, 3, fire=True), 0)
        self.assertEqual(plate.health, 4)
        self.assertEqual(fight.strike(plate, 1, fire=True, hot=True), 0)
        self.assertEqual(plate.health, 3)
        self.assertEqual(fight.strike(plate, 0), 0)

    def test_only_keen_eyes_aim_at_a_troubadour(self) -> None:
        fight = battle()
        plain = placed(fight, EMBER)
        fight.horde.add(TROUBADOUR, 5.0)
        fight.step(fighting=True)
        self.assertFalse(fight.fireballs)
        fight.remove(plain)
        placed(fight, EMBER, (0, 1))
        fight.step(fighting=True)
        self.assertEqual(len(fight.fireballs), 1)

    def test_a_burst_burns_those_around(self) -> None:
        fight = battle()
        placed(fight, EMBER, (0, 2))
        for distance in (5.0, 5.3, 4.7):
            fight.horde.add(KNIGHT, distance)
        fight_for(fight, 30)
        self.assertTrue(any(mark.look is Look.BURST for mark in fight.marks))
        self.assertGreater(fight.takings()[1], 1, "one fireball, more than one layer")

    def test_frost_slows_all_near_it(self) -> None:
        fight = battle()
        placed(fight, FROST)
        near = [fight.horde.add(PAGE, d) for d in (4.0, 5.0, 6.0)]
        far = fight.horde.add(PAGE, 15.0)
        fight.step(fighting=True)
        self.assertTrue(all(foe.slowed for foe in near))
        self.assertFalse(far.slowed)
        self.assertEqual(fight.marks[-1].look, Look.CHILL)

    def test_deep_freeze_stuns_and_stings(self) -> None:
        fight = battle()
        placed(fight, FROST, (3, 0))
        knight = fight.horde.add(KNIGHT, 5.0)
        fight.step(fighting=True)
        self.assertNotIn(knight, fight.horde.foes, "two layers off")
        self.assertTrue(fight.horde.foes[0].stunned)

    def test_moss_drops_brambles_on_its_road_that_prick(self) -> None:
        fight = battle()
        moss = placed(fight, MOSS)
        self.assertTrue(moss.road)
        self.assertEqual(moss.road, road_within(fight.track, NEAR, moss.stats.reach))
        fight.step(fighting=True)
        self.assertFalse(fight.piles, "nobody to drop them for")
        page = fight.horde.add(PAGE, 0.5)
        fight_for(fight, 7)  # (it looks again in a moment)
        self.assertTrue(fight.piles)
        pile = fight.piles[0]
        page.distance = pile.distance
        fight._prick()  # (the knight walks on; this is the step it's on the pile)
        self.assertNotIn(page, fight.horde.foes)
        fight.remove(moss)
        self.assertFalse(fight.piles, "its brambles go with it")

    def test_storm_s_bolt_leaps_between_knights(self) -> None:
        fight = battle()
        storm = placed(fight, STORM)
        for distance in (5.0, 6.0, 7.0):
            fight.horde.add(PAGE, distance)
        fight.step(fighting=True)
        self.assertEqual(fight.marks[-1].look, Look.BOLT)
        self.assertEqual(len(fight.marks[-1].points), 4, "the dragon, and three knights")
        self.assertTrue(fight.horde.clear)
        self.assertEqual(storm.beaten, 3)

    def test_a_knight_beaten_near_a_glinting_hoard_pays_double(self) -> None:
        fight = battle()
        placed(fight, HOARD, (0, 3))
        page = fight.horde.add(PAGE, 5.0)
        fight.strike(page, 1)
        self.assertEqual(fight.takings(), (2, 1))

    def test_a_hoard_breathes_nothing(self) -> None:
        fight = battle()
        hoard = placed(fight, HOARD)
        fight.horde.add(PAGE, 5.0)
        fight.step(fighting=True)
        self.assertFalse(fight.fireballs or fight.marks)
        self.assertGreater(hoard.wait, 0)

    def test_calm_clears_the_air_and_the_road(self) -> None:
        fight = battle()
        placed(fight, EMBER)
        placed(fight, MOSS, at=Vec(9.5, 4.5))
        fight.horde.add(KNIGHT, 5.0)
        fight.step(fighting=True)
        self.assertTrue(fight.fireballs and fight.piles)
        fight.calm()
        self.assertFalse(fight.fireballs or fight.piles)

    def test_fireballs_fly_out_of_the_grounds_and_are_gone(self) -> None:
        fight = battle()
        placed(fight, EMBER, at=Vec(1.5, 1.2))
        fight.horde.add(PAGE, 0.1)
        fight.step(fighting=True)
        fight.horde.foes.clear()
        fight_for(fight, 120)
        self.assertFalse(fight.fireballs)
        self.assertFalse(fight.marks, "marks fade")


if __name__ == "__main__":
    unittest.main()
