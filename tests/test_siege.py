"""The game: waves sent and held, patience lost, the end, the speed, Auto and the roar."""

from __future__ import annotations

import unittest

from arcadekit.core import Phase
from arcadekit.vector import Vec
from defensekit.waves import Spawner, Wave

from princesstower import siege as rules
from princesstower.dragon import Dragon
from princesstower.dragons import BY_KEY, EMBER, HOARD
from princesstower.knights import PAGE, PLATE
from princesstower.princess import Princess
from princesstower.siege import Siege
from princesstower.waves import LAST
from princesstower.words import LEAK, ROAR_RESTING, wave_line

GRASS = Vec(10.5, 4.5)  # on the Moat, between two stretches of road


def calm_wave(game: Siege) -> None:
    """Send the next wave, with nobody in it."""
    game.send()
    game.spawner = Spawner(Wave(()))


def until_held(game: Siege, most: int = 120 * 120) -> None:
    for _ in range(most):
        if not game.fighting or game.over:
            return
        game.step()


class SiegeTests(unittest.TestCase):
    def test_it_waits_ready_until_the_first_wave(self) -> None:
        game = Siege(1)
        self.assertIs(game.phase, Phase.READY)
        self.assertEqual((game.coin, game.patience, game.wave), (650, 100, 0))
        self.assertFalse(game.fighting)
        game.send()
        self.assertIs(game.phase, Phase.PLAYING)
        self.assertEqual(game.wave, 1)
        self.assertTrue(game.fighting)
        self.assertEqual(game.words(), wave_line(1))
        game.send()
        self.assertEqual(game.wave, 1, "not while one is on")

    def test_a_wave_held_pays_and_scores(self) -> None:
        game = Siege(2)
        game.battle.add(Dragon(BY_KEY[EMBER], GRASS, 1))
        game.battle.add(Dragon(BY_KEY[EMBER], Vec(14.5, 4.5), 2))
        game.send()
        until_held(game)
        self.assertFalse(game.fighting)
        self.assertEqual(game.patience, rules.PATIENCE, "two embers hold the first wave")
        self.assertEqual(game.coin, 650 + 14 + rules.WAVE_PAY + 1, "a coin a page, and pay")
        self.assertEqual(game.score, 14 + rules.WAVE_SCORE)

    def test_a_hoard_pays_its_gold_and_interest(self) -> None:
        game = Siege(3, princess=Princess(5))
        game.battle.add(Dragon(BY_KEY[HOARD], GRASS, 1, levels=(0, 2)))
        calm_wave(game)
        game.step()
        stats = BY_KEY[HOARD].stats((0, 2))
        interest = min(int(750 * rules.INTEREST), rules.MOST_INTEREST)
        self.assertEqual(game.coin, 750 + rules.WAVE_PAY + 1 + stats.gold + interest)

    def test_knights_at_the_door_cost_patience_until_she_s_rescued(self) -> None:
        game = Siege(4)
        game.send()
        game.battle.horde.add(PLATE, game.battle.track.length - 0.01)
        game.step()
        self.assertEqual(game.patience, rules.PATIENCE - 7, "plate is seven layers")
        self.assertEqual(game.words(), LEAK)
        game.patience = 3
        game.battle.horde.add(PLATE, game.battle.track.length - 0.01)
        game.step()
        self.assertTrue(game.over)
        self.assertFalse(game.won)
        self.assertEqual(game.patience, 0)
        self.assertIn("Rescued", game.words())

    def test_holding_the_last_wave_wins_with_patience_scored(self) -> None:
        game = Siege(5)
        game.wave = LAST - 1
        calm_wave(game)
        game.step()
        self.assertTrue(game.over)
        self.assertTrue(game.won)
        self.assertEqual(game.score, rules.WAVE_SCORE + rules.PATIENCE * rules.PATIENCE_SCORE)
        game.step()
        self.assertEqual(game.wave, LAST)

    def test_fast_plays_two_steps_at_once(self) -> None:
        game = Siege(6)
        game.send()
        game.step()
        self.assertEqual(game.battle.ticks, 1)
        game.fast = True
        game.step()
        self.assertEqual(game.battle.ticks, 3)

    def test_with_auto_the_next_wave_follows_by_itself(self) -> None:
        game = Siege(7)
        game.auto = True
        calm_wave(game)
        game.step()
        self.assertFalse(game.fighting)
        self.assertEqual(game.waiting, rules.AUTO_WAIT)
        for _ in range(rules.AUTO_WAIT):
            game.step()
        self.assertTrue(game.fighting)
        self.assertEqual(game.wave, 2)

    def test_the_roar_needs_her_breath_and_a_wave(self) -> None:
        game = Siege(8)
        game.send()
        game.roar()
        self.assertFalse(game.battle.marks)
        game.roar_charge = game.roar_full
        self.assertTrue(game.roar_ready)
        foe = game.battle.horde.add("knight", 5.0)
        game.roar()
        self.assertEqual(game.roar_charge, 0)
        self.assertNotIn(foe, game.battle.horde.foes)
        self.assertEqual([f.key for f in game.battle.horde.foes], ["squire"])
        self.assertTrue(game.battle.horde.foes[0].stunned, "stunned still")
        self.assertTrue(ROAR_RESTING)

    def test_a_line_fades(self) -> None:
        game = Siege(9)
        game.send()
        game.say("Hm.")
        for _ in range(rules.SAID):
            game.step()
        self.assertEqual(game.words(), "")

    def test_the_same_seed_plays_the_same(self) -> None:
        def play(seed: int) -> tuple[int, int, int]:
            game = Siege(seed)
            game.battle.add(Dragon(BY_KEY["moss"], Vec(10.5, 8.5), 1))
            game.send()
            until_held(game)
            return game.coin, game.patience, game.score

        self.assertEqual(play(11), play(11))
        self.assertEqual(Siege(1, "garden").ground.key, "garden")
        self.assertIsNotNone(PAGE)


if __name__ == "__main__":
    unittest.main()
