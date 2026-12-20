"""The drawing: the grounds, every knight and dragon, the panel, the card, and the end."""

from __future__ import annotations

import unittest

from arcadekit.vector import Vec
from sketches import Recorder

from princesstower.dragon import Dragon
from princesstower.dragons import BY_KEY, KINDS
from princesstower.drawing.game import draw_game
from princesstower.knights import LADDER
from princesstower.missiles import Fireball, Look, Mark, Pile
from princesstower.princess import Princess
from princesstower.siege import Siege

SPOTS = (Vec(5.5, 4.5), Vec(10.5, 4.5), Vec(14.5, 4.5), Vec(10.5, 8.5), Vec(14.5, 8.5))


def drawn(game: Siege) -> Recorder:
    sketch = Recorder()
    draw_game(sketch, game)  # type: ignore[arg-type]
    return sketch


def busy(*, upright: bool = False) -> Siege:
    """Return a game in the thick of it: every dragon, every knight, and everything flying."""
    game = Siege(1, princess=Princess(5), upright=upright)
    for number, (kind, spot) in enumerate(zip(KINDS, SPOTS, strict=True), 1):
        at = Vec(spot.y, spot.x) if upright else spot
        game.battle.add(Dragon(kind, at, number))
    game.send()
    for n, key in enumerate(LADDER.ranks):
        foe = game.battle.horde.add(key, 2.0 + n * 3)
        if n % 3 == 1:
            foe.slow_down(0.5, 100)
        if n % 3 == 2:
            foe.stun(100)
    battle = game.battle
    battle.fireballs.append(Fireball(Vec(3, 3), Vec(0.1, 0), 4.0, 1, 1, 0.0, 0, False, 1))
    battle.piles.append(Pile(5.0, battle.track.at(5.0), 3, 1, 0.0, 0, False, dragon=3))
    battle.marks += [
        Mark(Look.BOLT, (Vec(1, 1), Vec(2, 2), Vec(3, 1)), made=0),
        Mark(Look.CHILL, (Vec(5, 5),), 2.0, made=0),
        Mark(Look.BURST, (Vec(6, 6),), 1.0, made=0),
        Mark(Look.ROAR, (game.tower,), 30.0, made=0),
    ]
    return game


class DrawingTests(unittest.TestCase):
    def test_ready_it_shows_the_roost_coin_and_the_first_wave(self) -> None:
        words = drawn(Siege(1)).words()
        self.assertIn("650", " ".join(words))
        self.assertIn("Send wave 1", words)
        for kind in KINDS[:3]:
            self.assertIn(kind.name, words)

    def test_in_the_thick_of_it_everything_is_drawn(self) -> None:
        for upright in (False, True):
            with self.subTest(upright=upright):
                game = busy(upright=upright)
                game.roar_charge = game.roar_full
                sketch = drawn(game)
                self.assertGreater(sketch.kinds().count("circle"), 40)
                self.assertIn("Roar", sketch.words())

    def test_a_picked_dragon_shows_its_card(self) -> None:
        for upright in (False, True):
            with self.subTest(upright=upright):
                game = busy(upright=upright)
                game.coin = 0
                game.picked = game.battle.dragons[0]
                game.picked.levels = (3, 1)
                words = " ".join(drawn(game).words())
                self.assertIn("Ember", words)
                self.assertIn("Sell", words)
                self.assertIn("First", words)
                game.picked = game.battle.dragons[4]
                self.assertIn("Hoard", " ".join(drawn(game).words()))

    def test_a_dragon_being_placed_shows_where_and_whether_it_fits(self) -> None:
        for upright in (False, True):
            game = Siege(1, upright=upright)
            game.placing = BY_KEY["ember"]
            for spot in (Vec(10.5, 4.5), game.battle.track.at(3.0)):
                game.ghost = spot
                self.assertTrue(drawn(game).kinds())

    def test_over_her_verdict_is_written_with_the_score(self) -> None:
        game = Siege(1)
        game.send()
        game.score = 1234
        game.patience = 1
        game.battle.horde.add("plate", game.battle.track.length - 0.01)
        game.step()
        words = " ".join(drawn(game).words())
        self.assertIn("1,234", words)
        self.assertIn("Rescued", words)
        game = Siege(1)
        game.won = True
        game.wave = 30
        game.end()
        self.assertIn("peace", " ".join(drawn(game).words()))


if __name__ == "__main__":
    unittest.main()
