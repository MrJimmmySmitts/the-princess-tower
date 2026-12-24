"""What the player does: placing, picking, buying, aiming, selling, and the keys."""

from __future__ import annotations

import unittest

from arcadekit.core import Control
from arcadekit.vector import Vec
from defensekit.placing import Blocked
from defensekit.targeting import Aim
from hudkit.place import Box

from princesstower import layout as at
from princesstower import orders
from princesstower.dragons import BY_KEY, EMBER, FROST, HOARD, MOSS, STORM
from princesstower.drawing.panel import panel_for
from princesstower.princess import Princess
from princesstower.siege import Siege
from princesstower.words import (
    BLOCKED,
    NOT_HATCHED,
    ROAR_RESTING,
    SHUT,
    TAP_AGAIN,
    TOO_DEAR,
    TOP,
)

GRASS = Vec(10.5, 4.5)
ROAD = Vec(10.5, 2.5)


def click(game: Siege, box: Box | Vec, *, alt: bool = False) -> None:
    x, y = (box.x, box.y) if isinstance(box, Vec) else box.centre
    game.pointed(x, y, alt=alt)


def tap(game: Siege, control: Control) -> None:
    """Press ``control`` and let it go."""
    game.press(control)
    game.release(control)


def panel_box(game: Siege, key: str) -> Box:
    return panel_for(upright=game.layout.upright).box(key, game.layout.screen)


def roost_box(game: Siege, key: str) -> Box:
    return panel_box(game, at.roost_key(key))


class PlacingTests(unittest.TestCase):
    def test_pick_from_the_roost_then_click_the_grass(self) -> None:
        game = Siege(1)
        click(game, roost_box(game, EMBER))
        self.assertIs(game.placing, BY_KEY[EMBER])
        game.aimed(GRASS.x, GRASS.y)
        self.assertEqual(game.ghost, GRASS)
        click(game, GRASS)
        self.assertEqual(len(game.battle.dragons), 1)
        self.assertEqual(game.coin, 650 - 200)
        self.assertIsNone(game.placing)
        self.assertIsNone(game.ghost)

    def test_picked_again_it_is_let_go(self) -> None:
        game = Siege(1)
        click(game, roost_box(game, FROST))
        click(game, roost_box(game, FROST))
        self.assertIsNone(game.placing)
        click(game, roost_box(game, FROST))
        click(game, GRASS, alt=True)
        self.assertIsNone(game.placing)

    def test_not_on_the_road_outside_or_on_another(self) -> None:
        game = Siege(1)
        game.placing = BY_KEY[EMBER]
        self.assertIsNone(orders.place(game, ROAD))
        self.assertIn(game.words(), BLOCKED.values())
        self.assertEqual(orders.where_blocked(game, Vec(0.6, 8.0)), BLOCKED[Blocked.OUTSIDE])
        self.assertTrue(orders.where_blocked(game, game.tower), "nor on the tower")
        orders.place(game, GRASS)
        game.placing = BY_KEY[EMBER]
        self.assertEqual(orders.where_blocked(game, GRASS + Vec(0.5, 0)), BLOCKED[Blocked.CROWDED])

    def test_a_dragon_not_paid_for_or_not_hatched_stays_in_the_roost(self) -> None:
        game = Siege(1)
        game.coin = 100
        game.placing = BY_KEY[EMBER]
        self.assertIsNone(orders.place(game, GRASS))
        self.assertEqual(game.words(), TOO_DEAR)
        self.assertIsNone(orders.place(Siege(1), GRASS), "nothing picked")
        orders.pick_kind(game, BY_KEY[STORM])
        self.assertEqual(game.words(), NOT_HATCHED.format(level=3))
        self.assertIs(game.placing, BY_KEY[EMBER])

    def test_on_a_phone_the_first_tap_shows_and_the_second_places(self) -> None:
        game = Siege(1, upright=True)
        spot = Vec(GRASS.y, GRASS.x)  # (the grounds on their side)
        orders.pick_kind(game, BY_KEY[EMBER])
        game.aimed(spot.x, spot.y)
        self.assertIsNone(game.ghost, "no mouse on a phone")
        click(game, spot)
        self.assertEqual(game.ghost, spot)
        self.assertEqual(game.words(), TAP_AGAIN)
        self.assertFalse(game.battle.dragons)
        click(game, spot + Vec(0.3, 0))
        self.assertEqual(len(game.battle.dragons), 1)
        self.assertEqual(game.battle.dragons[0].position, spot)

    def test_the_mouse_off_the_field_shows_no_ghost(self) -> None:
        game = Siege(1)
        orders.pick_kind(game, BY_KEY[EMBER])
        game.aimed(30.0, 5.0)
        self.assertIsNone(game.ghost)


class CardTests(unittest.TestCase):
    def setUp(self) -> None:
        self.game = Siege(1)
        self.game.coin = 5000  # (4800 once the first is placed)
        self.game.placing = BY_KEY[EMBER]
        dragon = orders.place(self.game, GRASS)
        assert dragon is not None
        self.dragon = dragon
        click(self.game, GRASS)

    def test_clicking_a_dragon_opens_its_card_and_the_grass_closes_it(self) -> None:
        self.assertIs(self.game.picked, self.dragon)
        click(self.game, Vec(14.5, 4.5))
        self.assertIsNone(self.game.picked)

    def test_buying_up_one_path_shuts_the_other_past_its_first(self) -> None:
        game = self.game
        click(game, panel_box(game, at.PATHS[0]))
        click(game, panel_box(game, at.PATHS[0]))
        self.assertEqual(self.dragon.levels, (2, 0))
        self.assertEqual(game.coin, 4800 - 140 - 320)
        click(game, panel_box(game, at.PATHS[1]))
        self.assertEqual(self.dragon.levels, (2, 1))
        click(game, panel_box(game, at.PATHS[1]))
        self.assertEqual(game.words(), SHUT)
        click(game, panel_box(game, at.PATHS[0]))
        click(game, panel_box(game, at.PATHS[0]))
        self.assertEqual(game.words(), TOP)
        game.coin = 0
        tap(game, Control.DOWN)
        self.assertEqual(self.dragon.levels, (3, 1))

    def test_too_dear_an_upgrade_is_not_bought(self) -> None:
        self.game.coin = 10
        tap(self.game, Control.UP)
        self.assertEqual(self.dragon.levels, (0, 0))
        self.assertEqual(self.game.words(), TOO_DEAR)

    def test_the_aim_goes_round(self) -> None:
        click(self.game, panel_box(self.game, at.AIM))
        self.assertIs(self.dragon.aim, Aim.LAST)
        tap(self.game, Control.DASH)
        self.assertIs(self.dragon.aim, Aim.STRONG)

    def test_a_frost_has_no_aim(self) -> None:
        game = self.game
        game.placing = BY_KEY[FROST]
        frost = orders.place(game, Vec(14.5, 4.5))
        game.picked = frost
        orders.change_aim(game)
        assert frost is not None
        self.assertIs(frost.aim, Aim.FIRST)

    def test_selling_asks_twice(self) -> None:
        game = self.game
        click(game, panel_box(game, at.SELL))
        self.assertEqual(len(game.battle.dragons), 1)
        self.assertIn("140", game.words())
        click(game, panel_box(game, at.SELL))
        self.assertFalse(game.battle.dragons)
        self.assertEqual(game.coin, 4800 + 140)
        self.assertIsNone(game.picked)

    def test_with_nothing_picked_the_card_s_keys_do_nothing(self) -> None:
        game = Siege(1)
        for control in (Control.UP, Control.DASH):
            tap(game, control)
        orders.sell(game)
        self.assertEqual(game.coin, 650)


class KeyTests(unittest.TestCase):
    def test_enter_sends_and_then_turns_auto_on_and_off(self) -> None:
        game = Siege(1)
        tap(game, Control.ACTION)
        self.assertEqual(game.wave, 1)
        tap(game, Control.ACTION)
        self.assertTrue(game.auto)
        click(game, panel_box(game, at.SEND))
        self.assertFalse(game.auto)

    def test_the_arrows_go_round_the_roost(self) -> None:
        game = Siege(1, princess=Princess(5))
        tap(game, Control.RIGHT)
        self.assertEqual(game.placing.key if game.placing else "", EMBER)
        tap(game, Control.LEFT)
        self.assertEqual(game.placing.key if game.placing else "", HOARD)
        tap(game, Control.LEFT)
        self.assertEqual(game.placing.key if game.placing else "", STORM)
        tap(game, Control.ALT)
        self.assertIsNone(game.placing)
        tap(game, Control.LEFT)
        self.assertEqual(game.placing.key if game.placing else "", HOARD)
        self.assertIsNotNone(MOSS)

    def test_f_speeds_up_and_r_roars_when_she_can(self) -> None:
        game = Siege(1)
        tap(game, Control.BOOST)
        self.assertTrue(game.fast)
        click(game, panel_box(game, at.SPEED))
        self.assertFalse(game.fast)
        tap(game, Control.USE)
        self.assertEqual(game.words(), ROAR_RESTING)
        game.send()
        game.roar_charge = game.roar_full
        click(game, panel_box(game, at.ROAR))
        self.assertEqual(game.roar_charge, 0)
        tap(game, Control.ITEMS)  # (not one of the game's)


if __name__ == "__main__":
    unittest.main()
