"""A siege: the numbers it's played to, what each dragon does to the knights, and her words."""

from __future__ import annotations

import unittest

from arcadekit.core import Phase
from arcadekit.vector import Vec
from games import GRASS, beside, calm_wave, facing, on, stood

from princesstower import siege as rules
from princesstower import words
from princesstower.dragons import EMBER, FROST, HEARTH, HOARD, MOSS, STORM
from princesstower.princess import Princess
from princesstower.siege import Siege
from princesstower.waves import LAST


class SiegeTests(unittest.TestCase):
    def test_it_waits_ready_until_the_first_wave(self) -> None:
        game = Siege(1)
        self.assertIs(game.phase, Phase.READY)
        self.assertEqual((game.coin, game.lives, game.wave), (650, 100, 0))
        self.assertEqual(game.princess, Princess(1))
        game.send()
        self.assertIs(game.phase, Phase.PLAYING)
        self.assertEqual(game.note, words.WAVE_LINES[0])
        self.assertEqual(Siege(1, "garden").ground.key, "garden")
        self.assertTrue(Siege(1, upright=True).frame.upright)

    def test_two_embers_hold_the_first_wave_which_pays_and_scores(self) -> None:
        game = Siege(2)
        stood(game, EMBER)
        stood(game, EMBER, at=Vec(14.5, 4.5))
        game.send()
        while game.fighting:
            game.step()
        self.assertEqual(game.lives, 100)
        self.assertEqual(game.coin, 650 + 14 + 100 + 1, "a coin a page, and pay")
        self.assertEqual(game.score, 14 + 25)

    def test_a_hoard_pays_its_gold_and_interest_to_a_most(self) -> None:
        for coin, interest in ((750, 37), (90_000, rules.MOST_INTEREST)):
            game = Siege(3, princess=Princess(5))
            game.coin = coin
            stood(game, HOARD, (0, 1))
            calm_wave(game)
            game.step()
            self.assertEqual(game.coin, coin + 100 + 1 + 70 + interest)
        self.assertEqual(rules.MOST_INTEREST, 120)

    def test_holding_the_last_wave_wins_with_patience_scored(self) -> None:
        game = Siege(5)
        game.wave = LAST - 1
        calm_wave(game)
        game.step()
        self.assertTrue(game.won)
        self.assertEqual(game.score, 25 + 100 * 10)
        self.assertEqual(game.note, words.ending(won=True, wave=LAST))

    def test_the_roar_takes_a_layer_off_everyone_and_stuns_them(self) -> None:
        game = Siege(8, princess=Princess(7))
        calm_wave(game)
        game.battle.horde.add("prince", 0.0)
        on(game, 31.9)
        game.use_power()
        self.assertEqual(game.note, words.ROAR_RESTING)
        on(game, 0.2)
        game.battle.horde.add("knight", 5.0)
        game.use_power()
        prince, knight = sorted(game.battle.horde.foes, key=lambda foe: foe.key)
        self.assertEqual((prince.key, prince.health), ("prince", 299))
        self.assertEqual(knight.key, "squire")
        on(game, 1.9)
        self.assertTrue(prince.stunned)
        on(game, 0.2)
        self.assertFalse(prince.stunned, "two seconds")


class DragonTests(unittest.TestCase):
    def test_ember_spits_fire_that_only_white_heat_gets_through_plate(self) -> None:
        for levels, hurt in (((0, 0), False), ((3, 0), False), ((0, 3), True)):
            game, _ember = facing(EMBER, "plate", levels)
            on(game, 0.5)
            with self.subTest(levels):
                self.assertEqual(game.battle.horde.foes[0].health < 4, hurt)

    def test_only_keen_eyes_aim_at_a_troubadour(self) -> None:
        for kind, levels, beaten in ((EMBER, (0, 0), 0), (EMBER, (0, 1), 1), (STORM, (0, 0), 1)):
            game, dragon = facing(kind, "troubadour", levels)
            on(game, 0.3)
            with self.subTest(kind=kind.key, levels=levels):
                self.assertEqual(dragon.beaten, beaten)

    def test_hearth_warms_the_dragons_near_her(self) -> None:
        for levels, beaten in (((0, 1), 0), ((0, 2), 1)):
            game, ember = facing(EMBER, "troubadour")
            hearth = stood(game, HEARTH, levels, ember.position + Vec(-2.2, 0))
            with self.subTest(levels=levels):
                self.assertAlmostEqual(ember.stats.wait, EMBER.base.wait * 0.85)
                on(game, 0.3)
                self.assertEqual(ember.beaten, beaten, "by her lantern Ember sees who hides")
                self.assertEqual(hearth.beaten, 0)

    def test_frost_slows_who_is_near(self) -> None:
        game, _frost = facing(FROST, "plate")
        game.step()
        self.assertTrue(game.battle.horde.foes[0].slowed)
        self.assertEqual(game.battle.horde.foes[0].health, 4, "it doesn't sting yet")

    def test_moss_leaves_brambles_on_the_road(self) -> None:
        game, moss = facing(MOSS, "prince")
        game.step()
        self.assertEqual([trap.by is moss for trap in game.battle.traps], [True])

    def test_storm_s_bolt_leaps_to_four(self) -> None:
        game, storm = facing(STORM, "knight")
        for _ in range(5):
            beside(game, storm, "knight")
        game.step()
        self.assertEqual(storm.beaten, 4)

    def test_a_knight_beaten_near_a_glinting_hoard_pays_double(self) -> None:
        game, _hoard = facing(HOARD, "page", (0, 2))
        game.battle.strike(game.battle.horde.foes[0], 1)
        self.assertEqual(game.battle.takings().coin, 2)


class WordsTests(unittest.TestCase):
    def leak(self, game: Siege) -> str:
        game.battle.horde.add("plate", game.battle.track.length - 0.01)
        game.step()
        return game.note

    def test_knights_at_the_door_cost_patience_until_she_s_rescued(self) -> None:
        game = Siege(4)
        game.send()
        for number in range(1, 5):
            on(game, 3.1)
            said = self.leak(game)
            self.assertEqual(game.lives, 100 - 7 * number, "plate is seven layers")
            self.assertEqual(said, words.LEAK if number <= 3 else "", "then she only sighs")
        game.lives = 3
        self.assertEqual(self.leak(game), "Rescued by a page. I shall never live it down.")
        self.assertTrue(game.over)
        self.assertEqual((game.lives, game.won), (0, False))

    def test_what_she_says_of_what_you_buy_and_place(self) -> None:
        game = Siege(1)
        game.place(STORM, GRASS)
        self.assertEqual(game.note, "That one hasn't hatched yet: level 3.")
        game.place(EMBER, game.battle.track.at(5.0))
        self.assertEqual(game.note, "Not on the road, darling.")
        game.coin = 0
        game.place(EMBER, GRASS)
        self.assertEqual(game.note, words.TOO_DEAR)
        game.picked = stood(game, EMBER, (3, 1))
        game.buy(0)
        self.assertEqual(game.note, words.TOP)
        game.buy(1)
        self.assertEqual(game.note, words.SHUT)
        game.sell_picked()
        self.assertEqual(game.note, "Again to sell, for 1316.")

    def test_on_a_phone_a_tap_shows_and_the_second_places(self) -> None:
        game = Siege(1, upright=True)
        game.pick_kind(EMBER)
        spot = (game.frame.field.x + 4.5, game.frame.field.y + 10.5)
        game.point(*spot)
        self.assertEqual((game.note, len(game.battle.towers)), (words.TAP_AGAIN, 0))
        game.point(*spot)
        self.assertEqual([tower.kind for tower in game.battle.towers], [EMBER])


if __name__ == "__main__":
    unittest.main()
