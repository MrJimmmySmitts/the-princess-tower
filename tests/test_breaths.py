"""What the dragons do: each breath an action, and any action a dragon could do."""

from __future__ import annotations

import random
import unittest
from unittest import mock

from arcadekit.actions import Load, Shoot
from arcadekit.vector import Vec

from princesstower import breaths
from princesstower.battle import Battle
from princesstower.breaths import BREATHS, Breather
from princesstower.dragon import Dragon
from princesstower.dragons import BY_KEY, EMBER, HOARD
from princesstower.grounds import MOAT
from princesstower.knights import KNIGHT
from princesstower.layout import layout_for
from princesstower.missiles import FIREBALL_SIZE

NEAR = Vec(5.5, 4.5)  # two from the Moat's first stretch of road, five along it


def ember() -> tuple[Battle, Dragon]:
    """Return a battle with an ember dragon in it."""
    layout = layout_for()
    battle = Battle(MOAT.laid(layout.origin), layout.area, random.Random(1))
    dragon = Dragon(BY_KEY[EMBER], NEAR, 1)
    battle.add(dragon)
    return battle, dragon


class BreathTests(unittest.TestCase):
    def test_every_kind_but_the_hoard_has_one(self) -> None:
        self.assertEqual(set(BREATHS), set(BY_KEY) - {HOARD})

    def test_none_is_ready_with_no_knight_about(self) -> None:
        battle, dragon = ember()
        by = Breather(battle, dragon)
        self.assertFalse(any(breath.ready(by) for breath in BREATHS.values()))
        self.assertEqual(by.way, dragon.facing)

    def test_a_dragon_can_do_an_action_not_made_for_it(self) -> None:
        heavy: Shoot[Breather, str] = Shoot(
            key="heavy", name="Heavy", load=Load(damage=2, radius=2, speed=0.5)
        )
        shots = []
        for action in (breaths.SPIT, heavy):
            battle, _dragon = ember()
            battle.horde.add(KNIGHT, 5.0)
            with mock.patch.dict(BREATHS, {EMBER: action}):
                battle.step(fighting=True)
            shots.append(battle.fireballs[0])
        plain, big = shots
        self.assertEqual((plain.size, big.size), (FIREBALL_SIZE, 2 * FIREBALL_SIZE))
        self.assertEqual(big.damage, 2 * plain.damage)
        self.assertAlmostEqual(big.velocity.length, plain.velocity.length / 2)


if __name__ == "__main__":
    unittest.main()
