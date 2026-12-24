"""The panel's pieces: what shows is what can be clicked, wide and upright."""

from __future__ import annotations

import unittest

from arcadekit.vector import Vec
from hudkit.place import Box
from sketches import Recorder

from princesstower import layout as at
from princesstower.dragon import Dragon
from princesstower.dragons import BY_KEY, EMBER
from princesstower.drawing import panel
from princesstower.princess import Princess
from princesstower.siege import Siege

CARD_BUTTONS = (*at.PATHS, at.AIM, at.SELL)
ALWAYS = (at.COIN, at.WAVE, at.SEND, at.SPEED, at.ROAR)


def started(*, upright: bool, picked: bool) -> Siege:
    """Return a game with an ember dragon on the field, ``picked`` or not."""
    game = Siege(1, princess=Princess(10), upright=upright)
    dragon = Dragon(BY_KEY[EMBER], Vec(4.5, 5.5) if upright else Vec(5.5, 4.5), 1)
    game.battle.add(dragon)
    game.picked = dragon if picked else None
    return game


def box_of(game: Siege, key: str) -> Box:
    return panel.panel_for(upright=game.layout.upright).box(key, game.layout.screen)


class PanelTests(unittest.TestCase):
    def test_every_place_has_a_piece(self) -> None:
        for upright in (False, True):
            keys = {piece.key for piece in panel.panel_for(upright=upright).pieces}
            self.assertLessEqual(set(at.layout_for(upright=upright).places), keys)

    def test_a_button_is_at_its_middle_only_while_it_shows(self) -> None:
        for upright in (False, True):
            for picked in (False, True):
                game = started(upright=upright, picked=picked)
                shows = {
                    **dict.fromkeys(ALWAYS, True),
                    **dict.fromkeys(CARD_BUTTONS, picked),
                    **dict.fromkeys(at.ROOST, not (upright and picked)),
                }
                for key, shown in shows.items():
                    with self.subTest(key, upright=upright, picked=picked):
                        middle = box_of(game, key).centre
                        found = panel.piece_at(game, Vec(middle.x, middle.y))
                        self.assertEqual(found == key, shown, found)

    def test_a_tap_where_the_roost_was_picks_nothing_from_it(self) -> None:
        game = started(upright=True, picked=True)
        for key in at.ROOST:
            middle = box_of(game, key).centre
            game.pointed(middle.x, middle.y, alt=False)
            self.assertIsNone(game.placing)

    def test_the_card_itself_does_nothing(self) -> None:
        game = started(upright=False, picked=True)
        card = box_of(game, at.CARD)
        game.pointed(card.x + 0.05, card.y + 0.05, alt=False)
        self.assertIsNotNone(game.picked)
        self.assertEqual(game.coin, Siege(1, princess=Princess(10)).coin)

    def test_nothing_is_on_the_field(self) -> None:
        for upright in (False, True):
            game = started(upright=upright, picked=False)
            middle = game.layout.field.centre
            self.assertIsNone(panel.piece_at(game, Vec(middle.x, middle.y)))
            sketch = Recorder()
            panel.drawn(sketch, game)  # type: ignore[arg-type]
            self.assertIn("Ember", sketch.words())


if __name__ == "__main__":
    unittest.main()
