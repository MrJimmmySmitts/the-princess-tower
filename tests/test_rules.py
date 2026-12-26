"""The game's tables, pinned: the grounds, the knights, the waves, the dragons and the princess."""

from __future__ import annotations

import dataclasses
import unittest

from defensekit.placing import Blocked
from defensekit.towers import Kind

from princesstower import words
from princesstower.dragons import EMBER, FROST, HEARTH, HOARD, KINDS, MOSS, STORM
from princesstower.grounds import ACROSS, DOWN, GROUNDS, KEEP_ROOM, MOAT, ROAD, VARIANTS, ground_of
from princesstower.knights import FIRE, LADDER, PLATE, TROUBADOUR
from princesstower.princess import Princess, roar_seconds, start_coin
from princesstower.siege import CHALLENGES, HARD, NORMAL, UPRIGHT, WIDE, setup_for
from princesstower.spec import PHONE, SPEC
from princesstower.waves import LAST, WAVES


def numbers(kind: Kind, levels: tuple[int, int], *names: str) -> tuple[object, ...]:
    """Return ``kind``'s numbers of these ``names``, with the tiers at ``levels`` bought."""
    stats = dataclasses.asdict(kind.stats(levels))
    return tuple(round(v, 6) if isinstance(v := stats[name], float) else v for name in names)


class GroundTests(unittest.TestCase):
    def test_each_road_runs_from_the_edge_to_a_door_inside_the_grounds(self) -> None:
        for ground in GROUNDS:
            with self.subTest(ground.key):
                field = WIDE.laid(ground.road, ROAD, KEEP_ROOM)
                left, top, right, bottom = field.area
                self.assertEqual((right - left, bottom - top), (ACROSS, DOWN))
                self.assertEqual(field.track.start.x, left, "it comes in from the left edge")
                for spot in field.track.points:
                    self.assertTrue(left <= spot.x <= right and top <= spot.y <= bottom)
                self.assertGreater(field.track.length, 30)

    def test_upright_the_road_is_turned_on_its_side(self) -> None:
        wide = WIDE.laid(MOAT.road, ROAD, KEEP_ROOM)
        upright = UPRIGHT.laid(MOAT.road, ROAD, KEEP_ROOM)
        self.assertAlmostEqual(upright.track.length, wide.track.length)
        self.assertEqual(upright.track.start.y, upright.area[1], "in from the top")

    def test_an_unknown_ground_is_the_moat(self) -> None:
        self.assertIs(ground_of("nowhere"), MOAT)
        self.assertEqual([key for key, _name in VARIANTS], [g.key for g in GROUNDS])


class KnightTests(unittest.TestCase):
    def test_every_rank_is_pinned(self) -> None:
        ranks = {key: (rank.speed, LADDER.harm(key), LADDER.hits(key))
                 for key, rank in LADDER.ranks.items()}  # fmt: skip
        self.assertEqual(ranks, {
            "page": (2.4, 1, 1), "squire": (2.9, 2, 2), "knight": (3.3, 3, 3),
            "cavalier": (4.6, 4, 4), "troubadour": (3.0, 3, 3), "plate": (2.0, 7, 10),
            "baron": (1.5, 16, 58), "duke": (1.2, 33, 216), "prince": (0.9, 67, 732),
        })  # fmt: skip

    def test_only_a_troubadour_hides_and_only_plate_shrugs_off_fire(self) -> None:
        ranks = LADDER.ranks.values()
        self.assertEqual([rank.key for rank in ranks if rank.hidden], [TROUBADOUR])
        self.assertEqual([rank.key for rank in ranks if rank.shrugs], [PLATE])
        self.assertEqual(LADDER.ranks[PLATE].shrugs, {FIRE})


class WaveTests(unittest.TestCase):
    def test_every_wave_s_strength_is_pinned(self) -> None:
        strength = [sum(LADDER.hits(rank) for _at, rank in w.schedule()) for w in WAVES]
        self.assertEqual(strength, [
            14, 24, 28, 44, 48, 60, 90, 60, 104, 76, 78, 102, 122, 170, 148,
            200, 170, 148, 300, 290, 276, 420, 436, 396, 532, 656, 672, 964, 1176, 1364,
        ])  # fmt: skip
        self.assertEqual(LAST, 30)

    def test_and_when_its_last_knight_comes(self) -> None:
        last = [wave.schedule()[-1][0] for wave in WAVES]
        self.assertEqual(last[:5], [1872, 2208, 1632, 1800, 1500], "steps")
        self.assertEqual(last[-5:], [1752, 1656, 1710, 1680, 2592])


class DragonTests(unittest.TestCase):
    def test_the_six_kinds_and_their_prices(self) -> None:
        kept = [(kind.key, kind.cost, kind.level, kind.aims) for kind in KINDS]
        self.assertEqual(kept, [
            ("ember", 200, 1, True), ("frost", 300, 1, False), ("moss", 380, 1, False),
            ("storm", 550, 3, True), ("hearth", 450, 4, False),
            ("hoard", 650, 5, False),
        ])  # fmt: skip
        self.assertEqual(
            [(kind.worth((0, 0)), kind.worth((3, 1)), kind.worth((1, 3))) for kind in KINDS],
            [(140, 1316, 1666), (210, 1603, 1309), (266, 1805, 1470), (385, 2695, 2261),
             (315, 3639, 1994),             (454, 2730, 2079)],
        )  # fmt: skip

    def test_hearth_s_numbers(self) -> None:
        names = ("reach", "damage", "quickens", "lengthens", "sharpens", "reveals")
        self.assertEqual(numbers(HEARTH, (0, 0), *names), (2.4, 0, 0.85, 0.0, 0, False))
        self.assertEqual(numbers(HEARTH, (1, 0), *names), (2.4, 0, 0.77, 0.0, 0, False))
        self.assertEqual(numbers(HEARTH, (3, 1), *names), (3.3, 0, 0.7, 0.0, 1, False))
        self.assertEqual(numbers(HEARTH, (0, 2), *names), (3.3, 0, 0.85, 0.0, 0, True))
        self.assertEqual(numbers(HEARTH, (1, 3), *names), (3.3, 0, 0.77, 1.2, 0, True))

    def test_ember_s_numbers(self) -> None:
        names = ("reach", "wait", "damage", "shots", "pierce", "keen", "harm", "burst",
                 "burst_damage")  # fmt: skip
        self.assertEqual(numbers(EMBER, (0, 0), *names), (3.6, 0.6, 1, 1, 1, False, FIRE, 0.0, 0))
        self.assertEqual(numbers(EMBER, (2, 0), *names), (3.6, 0.42, 1, 2, 1, False, FIRE, 0.0, 0))
        self.assertEqual(numbers(EMBER, (3, 1), *names), (4.6, 0.231, 1, 2, 3, True, FIRE, 0.0, 0))
        self.assertEqual(numbers(EMBER, (0, 2), *names), (4.6, 0.6, 1, 1, 1, True, FIRE, 1.0, 1))
        self.assertEqual(numbers(EMBER, (1, 3), *names), (4.6, 0.42, 2, 1, 1, True, "", 1.6, 2))
        self.assertEqual(numbers(EMBER, (0, 0), "spread"), (12.605071,), "degrees, between twins")

    def test_frost_s_numbers(self) -> None:
        names = ("reach", "wait", "damage", "slow", "slow_for", "stun_for")
        self.assertEqual(numbers(FROST, (0, 0), *names), (2.3, 1.3, 0, 0.55, 1.4, 0.0))
        self.assertEqual(numbers(FROST, (2, 0), *names), (2.3, 1.3, 1, 0.4, 1.4, 0.0))
        self.assertEqual(numbers(FROST, (3, 1), *names), (3.2, 1.3, 2, 0.4, 1.4, 0.9))
        self.assertEqual(numbers(FROST, (0, 2), *names), (3.2, 1.3, 0, 0.55, 3.0, 0.0))
        self.assertEqual(numbers(FROST, (1, 3), *names), (4.4, 0.78, 0, 0.4, 3.0, 0.0))

    def test_moss_s_numbers(self) -> None:
        names = ("reach", "wait", "damage", "foes", "traps", "most", "lasts", "slow", "slow_for")
        base = (3.0, 2.0, 1, 5, 1, 8, 20.0, 1.0, 0.0)
        self.assertEqual(numbers(MOSS, (0, 0), *names), base)
        self.assertEqual(numbers(MOSS, (2, 0), *names), (3.0, 2.0, 2, 7, 1, 8, 20.0, 1.0, 0.0))
        self.assertEqual(numbers(MOSS, (3, 1), *names), (4.5, 1.2, 2, 12, 1, 8, 20.0, 1.0, 0.0))
        self.assertEqual(numbers(MOSS, (0, 2), *names), (4.5, 2.0, 1, 5, 1, 8, 20.0, 0.5, 1.0))
        self.assertEqual(numbers(MOSS, (1, 3), *names), (4.5, 2.0, 1, 7, 2, 8, 0.0, 0.5, 1.0))

    def test_storm_s_numbers(self) -> None:
        names = ("reach", "wait", "damage", "leaps", "leap", "keen", "stun_for")
        self.assertEqual(numbers(STORM, (0, 0), *names), (3.8, 1.4, 1, 3, 1.9, True, 0.0))
        self.assertEqual(numbers(STORM, (2, 0), *names), (3.8, 1.4, 2, 5, 1.9, True, 0.0))
        self.assertEqual(numbers(STORM, (3, 1), *names), (5.3, 0.84, 2, 9, 1.9, True, 0.0))
        self.assertEqual(numbers(STORM, (0, 2), *names), (5.3, 1.4, 1, 3, 1.9, True, 0.35))
        self.assertEqual(numbers(STORM, (1, 3), *names), (5.3, 0.63, 1, 5, 1.9, True, 0.35))

    def test_hoard_s_numbers(self) -> None:
        names = ("reach", "damage", "gold", "interest", "pays", "mends")
        self.assertEqual(numbers(HOARD, (0, 0), *names), (2.6, 0, 70, 0.0, 1, 0))
        self.assertEqual(numbers(HOARD, (2, 0), *names), (2.6, 0, 210, 0.0, 1, 0))
        self.assertEqual(numbers(HOARD, (3, 1), *names), (2.6, 0, 430, 0.05, 1, 0))
        self.assertEqual(numbers(HOARD, (0, 2), *names), (2.6, 0, 70, 0.05, 2, 0))
        self.assertEqual(numbers(HOARD, (1, 3), *names), (2.6, 0, 120, 0.05, 2, 2))


class PrincessTests(unittest.TestCase):
    def test_her_level_hatches_dragons_and_brings_coin_and_a_quicker_roar(self) -> None:
        for level, hatched, coin, seconds in (
            (1, 3, 650, 45.0), (3, 4, 700, 45.0), (4, 5, 725, 45.0), (5, 6, 750, 45.0),
            (6, 6, 775, 45.0), (7, 6, 800, 32.0), (40, 6, 900, 32.0),
        ):  # fmt: skip
            with self.subTest(level):
                setup = setup_for(Princess(level))
                self.assertEqual(sum(setup.open(kind) for kind in KINDS), hatched)
                self.assertEqual(setup.coin, coin)
                self.assertEqual(setup.recharge, seconds)
        self.assertEqual(start_coin(Princess(3)), 700)
        self.assertEqual(roar_seconds(Princess(7)), 32.0)


class ChallengeTests(unittest.TestCase):
    def test_hard_has_faster_knights_and_less_coin(self) -> None:
        normal, hard = (setup_for(Princess(3), each) for each in CHALLENGES)
        self.assertEqual((normal.coin, normal.pay), (700, 100))
        self.assertEqual((hard.coin, hard.pay), (525, 75))
        for key, rank in normal.ladder.ranks.items():
            self.assertAlmostEqual(hard.ladder[key].speed, rank.speed * 1.25)
        self.assertEqual(hard.waves, normal.waves)

    def test_it_is_picked_beside_the_ground_wide_and_upright(self) -> None:
        self.assertEqual(SPEC.modes, (("", "Normal"), ("hard", "Hard")))
        self.assertEqual(SPEC.first_variant(), "moat", "as it was before there was a Hard")
        for spec in (SPEC, PHONE):
            game = spec.make(1, "garden.hard", Princess(1))
            self.assertEqual((game.ground.key, game.challenge, game.coin), ("garden", HARD, 488))
            self.assertIs(spec.make(1, "garden", Princess(1)).challenge, NORMAL)
        self.assertIs(SPEC.make(1, "garden.zzz", None).challenge, NORMAL)


class WordsTests(unittest.TestCase):
    def test_she_has_a_word_for_everything(self) -> None:
        self.assertEqual(set(words.BLOCKED), set(Blocked))
        self.assertEqual(len(words.WAVE_LINES), LAST)
        self.assertEqual(words.wave_line(1), words.WAVE_LINES[0])
        self.assertEqual(words.wave_line(40), words.WAVE_LINES[-1])
        endings = {wave: words.ending(won=False, wave=wave) for wave in (2, 3, 4, 27, 28, 29)} | {
            30: words.ending(won=True, wave=30)
        }
        self.assertEqual(len(set(endings.values())), 4)
        self.assertEqual((endings[3], endings[27]), (endings[2], endings[4]))
        self.assertEqual(endings[28], endings[29])


if __name__ == "__main__":
    unittest.main()
